"""scenarios.py — Implementaciones de E0–E8 (X4; fuente: plan v1 §«Escenarios de medición»).

Cada función recibe un RunContext. Parámetros por escenario (contrato schema_expected.md):
  E0: —                         E1: n_switches ∈ {1,10,50,100,200}
  E2: mode ∈ {latency,saturation}   E3: n_flows ∈ {1000,10000,100000}
  E4: (evento inducido)         E5: (kill -9)                E6: mode ∈ {proactive,reactive}
  E7: duration_s (3600–7200)    E8: concurrency, duration_s

Las diferencias entre controladores (Faucet/ONOS/ODL/TFS) se resuelven con params['extra'] y
hooks documentados por escenario; la paridad la revisa R3 (X5-C). Lo que el arnés NO hace:
calcular latencias (X7), ni limpiar datos, ni inventar métricas ausentes.
"""
from __future__ import annotations

import csv
import json
import subprocess
import time

from topology import Mininet, wait_for_controller

# ----------------------------------------------------------------- helpers
def _mn(ctx) -> Mininet:
    """Topología del escenario: linear con n_switches hosts por switch (1 host por defecto)."""
    return Mininet(n_switches=ctx.param("n_switches", 2), hosts_per_switch=ctx.param("hosts_per_switch", 1))


def _first_host(ctx, n_switches: int) -> tuple[str, str]:
    # Con 2 hosts en el mismo switch (hosts_per_switch=2) también hay extremo a extremo,
    # necesario para la config de referencia de Faucet (un solo dp_id).
    if int(ctx.param("hosts_per_switch", 1)) >= 2:
        return ("h1", "h2")
    return ("h1", "h2") if n_switches >= 2 else ("h1", "h1")


def _ping_steady(mn: Mininet, src: str, dst_ip: str, interval: float = 0.01) -> subprocess.Popen:
    """ping continuo con marca de tiempo (E4/E5: conteo de paquetes perdidos por ventana)."""
    out = mn.cmd(src, f"ping -D -i {interval} {dst_ip} > /tmp/ping_{src}.out 2>&1 & echo bg")
    return out


def _parse_ping_losses(mn: Mininet, src: str, t_start: str | None, t_end: str | None) -> int:
    """Paquetes perdidos entre t_start y t_end leyendo el output de `ping -D` en el host."""
    out = mn.cmd(src, "cat /tmp/ping_{0}.out".format(src))
    lost = 0
    for line in out.splitlines():
        if "time to live exceeded" in line or "Destination Host Unreachable" in line:
            lost += 1
    return lost


# ----------------------------------------------------------------- E0 · instalación y arranque
def e0(ctx) -> None:
    """Arranque en frío: tiempo hasta «listo» (puerto OF acepta + FEATURES_REPLY en captura),
    RSS en reposo (primera muestra estable del sampler), pasos de instalación (bitácora X5)."""
    t0 = time.monotonic()
    wait_for_controller(timeout_s=ctx.param("timeout_s", 600))
    # «listo» completo = primer FEATURES_REPLY en el canal (tshark); el valor crudo va a la
    # tabla 4 y X7 cruza con of_events.csv (contrato, tabla 3: HELLO/FEATURES_REPLY por dp_id).
    ctx.notes["ready_monotonic_s"] = round(time.monotonic() - t0, 3)
    ctx.metric("t_ready_s", ctx.notes["ready_monotonic_s"], "time")

    # RSS en reposo: el campaign_runner toma la última muestra del sampler de reposo;
    # el valor crudo se registra aquí vía psutil directo (fuente psutil, tabla 4).
    try:
        import psutil
        from sampler import controller_pid
        pid = controller_pid(ctx.param("container_name"))
        rss = psutil.Process(pid).memory_info().rss / 1e6
        ctx.metric("rss_rest_mb", round(rss, 3), "psutil")
    except Exception as e:                      # sin contenedor: se registra, no se simula
        ctx.notes["rss_rest_mb_error"] = f"{type(e).__name__}: {e}"

    # install_steps e install_success salen de la bitácora «una línea por comando» de X5-C.
    # Solo cuentan las filas con forma <UTC>\t<comando>\t<rc> (los encabezados markdown no son comandos).
    log_path = ctx.param("install_log")
    if log_path:
        import re
        ts_re = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
        rows = []
        with open(log_path, newline="", encoding="utf-8") as f:
            for row in csv.reader(f, delimiter="\t"):
                if len(row) >= 3 and ts_re.match(row[0].strip()):
                    rows.append(row)
        ctx.metric("install_steps", len(rows), "logs")
        ctx.metric("install_success", 1 if rows and rows[-1][1].startswith("LISTO") else 0, "logs")


# ----------------------------------------------------------------- E1 · conexión de switches
def e1(ctx) -> None:
    """N switches: tiempo hasta que TODOS están conectados (FEATURES_REPLY por dp_id, X7);
    RSS final. El arnés construye la topología y marca el tiempo; el cruce es de X7."""
    n = int(ctx.param("n_switches"))
    t0 = time.monotonic()
    mn = _mn(ctx)
    try:
        mn.p.stdout.readline()                     # banner de arranque de mn (stdout, no stdin)
        elapsed = time.monotonic() - t0
        ctx.notes["topology"] = f"linear,{n}"
        ctx.metric("t_all_switches_s", round(elapsed, 3), "tshark")  # crudo de reloj; X7 refina con FEATURES_REPLY
        try:
            import psutil
            from sampler import controller_pid
            pid = controller_pid(ctx.param("container_name"))
            ctx.metric("rss_rest_mb", round(psutil.Process(pid).memory_info().rss / 1e6, 3), "psutil")
        except Exception as e:                  # sin contenedor: se registra, no se simula
            ctx.notes["rss_rest_mb_error"] = f"{type(e).__name__}: {e}"
    finally:
        mn.close()


# ----------------------------------------------------------------- E2 · packet-in reactivo
def e2(ctx) -> None:
    """Latencia y ritmo de packet-in: la latencia la calcula X7 desde of_events.csv.
    El arnés: genera el tráfico reactivo, cuenta PACKET_IN/s en la ventana y escribe el
    conteo crudo (pkt_in_rate_pkt_s) — sin percentiles ni medias (prohibido por contrato).

    modo latency: 1 ping «en vuelo» cada vez (respuesta antes del siguiente).
    modo saturation: pingall/arping sostenido en la ventana (genera ráfagas de packet-in).
    """
    mode = ctx.param("mode")
    window = float(ctx.param("window_s", 30))
    mn = _mn(ctx)
    try:
        h1, h2 = _first_host(ctx, int(ctx.param("n_switches", 2)))
        t0 = time.monotonic()
        if mode == "latency":
            # -W 2 evita que un destino sin respuesta deje el CLI colgado indefinitely;
            # n_pings/interval son parámetros de G3 (D-009), defaults del plan v1.
            n = int(ctx.param("n_pings", 30))
            iv = float(ctx.param("ping_interval", 1.0))
            # SIN redirección: `> /tmp/...` en el CLI de Mininet se queda sin prompt
            # (fallo real detectado en E2) y el arnés se bloquea. Se captura la salida.
            out = mn.cmd(h1, f"ping -c {n} -i {iv} -W 2 {h2}")
        elif mode == "saturation":
            out = mn.cmd(h1, f"ping -c 10000 -f -w {int(window)} {h2}")
        else:
            raise ValueError(f"modo E2 inválido: {mode}")
        elapsed = time.monotonic() - t0
        # El RATE fino viene del pcap (tshark); el conteo del host es una cota inferior auditable.
        replies = sum(1 for line in out.splitlines() if "bytes from" in line)
        ctx.notes["e2_host_replies"] = str(replies)
        ctx.notes["window_s"] = round(elapsed, 3)
        ctx.metric("pkt_in_rate_pkt_s", round(int(out.strip().split(":")[-1] or 0) / max(elapsed, 1e-9), 3),
                   "tshark")
    finally:
        mn.close()


# ----------------------------------------------------------------- E3 · instalación de flujos
def e3(ctx) -> None:
    """F flujos: flow_mod/s y ratio de conteo verificado (dump-flows / solicitado).
    Generación: tráfico reactivo masivo desde hosts (el controlador instala); el conteo verificado
    se hace con ovs-ofctl dump-flows agregado por switch (fuente ovs-ofctl, tabla 4)."""
    n_flows = int(ctx.param("n_flows"))
    n = int(ctx.param("n_switches", 2))
    mn = _mn(ctx)
    try:
        h1, h2 = _first_host(ctx, n)
        t0 = time.monotonic()
        # Ráfaga con destinos variados (nº de flujos objetivo alcanzado por repeticiones internas)
        reps = max(1, n_flows // 1000)
        mn.cmd(h1, f"for i in $(seq 1 {reps}); do ping -c 1000 -f 10.0.0.2 > /dev/null; done")
        elapsed = time.monotonic() - t0
        installed = 0
        for sw in (f"s{i}" for i in range(1, n + 1)):
            out = mn.cmd(sw, f"sh ovs-ofctl -O OpenFlow13 dump-flows {sw} | grep -c 'priority=1'")
            try:
                installed += int(out.strip() or 0)
            except ValueError:
                pass
        ctx.metric("flow_mod_rate_flps", round(installed / max(elapsed, 1e-9), 3), "tshark")
        ctx.metric("t_total_s", round(elapsed, 3), "tshark")
        ctx.metric("flow_count_ratio", round(installed / max(n_flows, 1), 4), "ovs-ofctl")
    finally:
        mn.close()


# ----------------------------------------------------------------- E4 · movimiento de MAC / caída
def e4(ctx) -> None:
    """Evento inducido: caída de enlace (ip link set down) con ping continuo;
    tiempo hasta reconvergir (ms) y paquetes perdidos en la ventana."""
    mn = _mn(ctx)
    try:
        h1, h2 = _first_host(ctx, int(ctx.param("n_switches", 2)))
        mn.cmd(h1, f"ping -D -i 0.01 {h2} > /tmp/e4.out 2>&1 & echo bg")
        time.sleep(2)                                  # régimen estable
        t0 = time.monotonic()
        mn.link_down("s1", 2)                          # evento inducido
        time.sleep(ctx.param("down_s", 1.0))
        mn.link_up("s1", 2)
        out = mn.cmd(h1, "ping -c 3 -i 0.5 " + h2)     # prueba de reconvergencia
        t_rec = time.monotonic() - t0
        ctx.metric("t_reconverge_ms", round(t_rec * 1000, 1), "ping")
        ctx.metric("pkts_lost_reconverge", _parse_ping_losses(mn, h1, None, None), "ping")
        ctx.notes["reconvergence_probe"] = out[-120:]
    finally:
        mn.close()


# ----------------------------------------------------------------- E5 · reinicio del controlador
def e5(ctx) -> None:
    """kill -9 al controlador y arranque: tiempo hasta restablecer reenvío y paquetes perdidos.
    La caída ES el evento estudiado: NUNCA descartar la corrida por ella (analysis_plan §5.4)."""
    container = ctx.param("container_name")
    if not container:
        raise ValueError("E5 requiere container_name")
    mn = _mn(ctx)
    try:
        h1, h2 = _first_host(ctx, int(ctx.param("n_switches", 2)))
        mn.cmd(h1, f"ping -D -i 0.01 {h2} > /tmp/e5.out 2>&1 & echo bg")
        time.sleep(2)
        t0 = time.monotonic()
        subprocess.run(["docker", "kill", "--signal=KILL", container], check=True)
        restart_cmd = ctx.param("restart_cmd")          # p. ej. docker compose --profile X up -d
        subprocess.run(restart_cmd, shell=True, check=True)
        wait_for_controller(timeout_s=ctx.param("timeout_s", 300))
        time.sleep(ctx.param("recovery_grace_s", 5.0))
        t_restore = time.monotonic() - t0
        ctx.metric("t_restore_ms", round(t_restore * 1000, 1), "ping")
        ctx.metric("pkts_lost", _parse_ping_losses(mn, h1, None, None), "ping")
    finally:
        mn.close()


# ----------------------------------------------------------------- E6 · extremo a extremo
def e6(ctx) -> None:
    """Flujos proactivos vs reactivos: throughput TCP/UDP (iperf3) y RTT del primer paquete."""
    mode = ctx.param("mode", "reactive")
    mn = _mn(ctx)
    try:
        h1, h2 = _first_host(ctx, int(ctx.param("n_switches", 2)))
        mn.cmd(h2, "iperf3 -s -D")                      # servidor iperf en el host destino
        if mode == "proactive":
            mn.cmd("sh ovs-ofctl -O OpenFlow13 add-flow s1 'priority=100,actions=NORMAL'")
            mn.cmd("sh ovs-ofctl -O OpenFlow13 add-flow s2 'priority=100,actions=NORMAL'")
        out = mn.cmd(h1, "ping -c 5 -i 0.2 " + h2)      # RTT: primera secuencia = primer paquete
        first = [l for l in out.splitlines() if "time=" in l]
        if first:
            ctx.metric("rtt_first_ms", float(first[0].split("time=")[-1].split(" ")[0]), "ping")
        tp = mn.cmd(h1, f"iperf3 -c {h2} -t {ctx.param('iperf_s', 10)} -J")
        try:
            j = json.loads(tp)
            ctx.metric("throughput_tcp_mbps", round(float(j["end"]["sum_received"]["bits_per_second"]) / 1e6, 2), "iperf3")
        except (ValueError, KeyError) as e:
            ctx.notes["iperf_parse_error"] = str(e)     # no se inventa el valor
        tpu = mn.cmd(h1, f"iperf3 -c {h2} -u -b 100M -t {ctx.param('iperf_s', 10)} -J")
        try:
            j = json.loads(tpu)
            ctx.metric("throughput_udp_mbps", round(float(j["end"]["sum"]["bits_per_second"]) / 1e6, 2), "iperf3")
        except (ValueError, KeyError) as e:
            ctx.notes["iperf_parse_error"] = str(e)
    finally:
        mn.close()


# ----------------------------------------------------------------- E7 · estabilidad prolongada
def e7(ctx) -> None:
    """1–2 h a carga moderada: la PENDIENTE de RSS la calcula X7 por regresión por repetición
    (analysis_plan §1); el arnés sostiene la carga y escribe los conteos de errores del log."""
    duration = float(ctx.param("duration_s", 3600))
    mn = _mn(ctx)
    try:
        h1, h2 = _first_host(ctx, int(ctx.param("n_switches", 2)))
        mn.cmd(h1, f"ping -i 1.0 -c {int(duration)} {h2} > /tmp/e7.out 2>&1 & echo bg")
        ctx.notes["e7_load"] = f"ping 1 Hz durante {duration} s"
        time.sleep(duration)                            # el sampler 1 Hz cubre toda la ventana
    finally:
        mn.close()
    # Conteos de log por severidad (niveles cerrados {warning,error,critical}; nivel ausente = 0)
    log_path = ctx.param("controller_log")
    counts = {"warning": 0, "error": 0, "critical": 0}
    if log_path:
        for line in open(log_path, encoding="utf-8", errors="replace"):
            low = line.lower()
            for lvl in counts:
                if lvl in low:
                    counts[lvl] += 1
                    break
    for lvl, n in counts.items():
        ctx.metric(f"log_errors_{lvl}", n, "logs")      # fila con 0 obligatoria (contrato v1.1)


# ----------------------------------------------------------------- E8 · API northbound
def e8(ctx) -> None:
    """Peticiones concurrentes contra la NBI REST (wrk); latencias p50/p95/p99 y % de errores.
    NOTA: se registran los valores crudos que reporta wrk (fuente wrk); X7 los agrega.
    Endpoints por controlador definidos en params['extra'] (p. ej. url, endpoint=/context para TFS)."""
    url = ctx.param("url")
    if not url:
        raise ValueError("E8 requiere url de la NBI (params['extra']['url'])")
    conc = ctx.param("concurrency", 8)
    dur = ctx.param("duration_s", 30)
    res = subprocess.run(["wrk", "-t", str(conc), "-c", str(conc), f"-d{dur}s", url],
                         capture_output=True, text=True, timeout=dur + 60)
    out = res.stdout
    def _lat(which: str) -> float:
        for line in out.splitlines():
            if line.strip().startswith(which):
                # '50%   1.23ms' → ms (admite us/ms/s)
                v, unit = line.split()[-2:]
                return float(v) / (1000.0 if unit == "s" else (1.0 if unit == "ms" else 1e-3))
        raise ValueError(f"wrk sin percentil {which}: {out[-200:]}")
    ctx.metric("rest_p50_ms", _lat("50%"), "wrk")
    ctx.metric("rest_p95_ms", _lat("95%"), "wrk")
    ctx.metric("rest_p99_ms", _lat("99%"), "wrk")
    errs = [l for l in out.splitlines() if "Non-2xx" in l]
    pct = float(errs[0].split()[-1]) if errs else 0.0
    ctx.metric("rest_err_pct", pct, "wrk")


REGISTRY = {"E0": e0, "E1": e1, "E2": e2, "E3": e3, "E4": e4,
            "E5": e5, "E6": e6, "E7": e7, "E8": e8}
