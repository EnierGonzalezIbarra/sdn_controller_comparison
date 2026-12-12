"""topology.py — Wrapper de Mininet para el plano de datos (X4).

Lanza `mn` como subproceso (los switches OVSK con protocols=OpenFlow13 apuntan al controlador
remoto en 127.0.0.1:6653, según plan v1) y ejecuta comandos por host vía el CLI interactivo.
Los núcleos 2–5 se fijan con taskset externo (RB-01 §6) — aquí no se re-aplica.
"""
from __future__ import annotations

import shlex
import subprocess
import time


class Mininet:
    def __init__(self, controller_ip: str = "127.0.0.1", port: int = 6653,
                 n_switches: int = 1, hosts_per_switch: int = 1) -> None:
        topo = f"linear,{n_switches},{hosts_per_switch}"
        self.n_switches = n_switches
        self._cleanup_stale()          # veths huérfanas de corridas abortadas rompen mn
        self.p = subprocess.Popen(
            ["mn", f"--controller=remote,ip={controller_ip},port={port}",
             "--switch", "ovsk,protocols=OpenFlow13", "--topo", topo],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, bufsize=1)
        self._force_netdev_datapath()

    @staticmethod
    def _cleanup_stale() -> None:
        """Elimina veths y bridges de una topología anterior abortada (RTNETLINK File exists).
        Se ejecuta ANTES de `mn`: solo toca nombres que Mininet usa (hN-ethM, sN-ethM, sN)."""
        import re
        import subprocess as sp
        out = sp.run(["sudo", "-n", "ip", "-o", "link", "show"], capture_output=True, text=True).stdout
        names = [m.group(1) for line in out.splitlines()
                 for m in [re.match(r"^\d+:\s+([hs]\d+-eth\d+)", line.strip())] if m]
        for name in names:
            sp.run(["sudo", "-n", "ip", "link", "del", name], capture_output=True)
        brs = sp.run(["sudo", "-n", "ovs-vsctl", "list-br"], capture_output=True, text=True).stdout
        for br in brs.split():
            if re.fullmatch(r"s\d+", br):
                sp.run(["sudo", "-n", "ovs-vsctl", "--if-exists", "del-br", br], capture_output=True)

    def _force_netdev_datapath(self) -> None:
        """Sin módulo kernel de OVS (D-006b): los bridges que `mn` crea con datapath system
        fallan. En cuanto existan, se fuerzan a `netdev`; ovs-vswitchd reabre el ofproto y
        reintenta la conexión con el controlador. No simula nada: si no funciona, los
        eventos OpenFlow no aparecen y el corrida lo mostrará en of_events.csv."""
        import subprocess as sp
        deadline = time.monotonic() + 10.0
        seen: set[str] = set()
        while time.monotonic() < deadline and len(seen) < self.n_switches:
            out = sp.run(["sudo", "-n", "ovs-vsctl", "list-br"], capture_output=True, text=True)
            for i in range(1, self.n_switches + 1):
                br = f"s{i}"
                if br in out.stdout.split() and br not in seen:
                    seen.add(br)
                    sp.run(["sudo", "-n", "ovs-vsctl", "set", "bridge", br,
                            "datapath_type=netdev"], capture_output=True)
                    # dp_id determinista 1..N (plan v1: rótulos cerrados; X7 cruza por dp_id
                    # y Faucet/X5-FA configura DPs por dp_id fijo)
                    sp.run(["sudo", "-n", "ovs-vsctl", "set", "bridge", br,
                            f"other_config:datapath-id=000000000000000{i:02d}"[:32]],
                           capture_output=True)
            if len(seen) < self.n_switches:
                time.sleep(0.1)

    def cmd(self, node: str, command: str, timeout: float = 60.0) -> str:
        """Ejecuta un comando en el nodo del CLI de Mininet y devuelve la salida."""
        self.p.stdin.write(f"{node} {command}\n")
        self.p.stdin.flush()
        # El CLI imprime un prompt 'mininet>' al terminar; se lee hasta verlo.
        import select
        buf: list[str] = []
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            # readline() bloquea indefinidamente si el comando no devuelve prompt:
            # select() convierte el deadline en un límite real (fallo de E2 detectado).
            ready, _, _ = select.select([self.p.stdout], [], [], min(0.5, max(0.0, deadline - time.monotonic())))
            if not ready:
                continue
            line = self.p.stdout.readline()
            if not line:
                break
            if line.startswith("mininet>"):
                break
            buf.append(line)
        else:
            raise TimeoutError(f"mininet no respondió en {timeout}s a: {node} {command}")
        return "".join(buf)

    def cmd_all(self, node: str, command: str, timeout: float = 60.0) -> str:
        return self.cmd(node, command, timeout)

    def ping_all(self) -> str:
        return self.cmd(" ", "pingall")

    def close(self) -> None:
        try:
            self.p.stdin.write("exit\n")
            self.p.stdin.flush()
            self.p.wait(timeout=30)
        except Exception:
            self.p.kill()

    # ---------------------------------------------------------------- eventos de red (E4/E5)
    def link_down(self, switch: str, port: int) -> str:
        return self.cmd(switch, f"sh ip link set {switch}-eth{port} down")

    def link_up(self, switch: str, port: int) -> str:
        return self.cmd(switch, f"sh ip link set {switch}-eth{port} up")

    def ofctl(self, switch: str, args: str) -> str:
        return self.cmd(switch, f"sh ovs-ofctl -O OpenFlow13 {shlex.quote(args)} {switch}")


def wait_for_controller(port: int = 6653, host: str = "127.0.0.1",
                        timeout_s: float = 60.0) -> float:
    """Segundos hasta que el puerto OpenFlow acepta conexiones (insumo de E0 «tiempo hasta listo»).

    Devuelve el tiempo transcurrido; TimeoutError si no llega. El criterio COMPLETO de «listo»
    de E0 exige además FEATURES_REPLY capturado por tshark (scenarios.py e0).
    """
    import socket
    t0 = time.monotonic()
    while True:
        if time.monotonic() - t0 > timeout_s:
            raise TimeoutError(f"controlador no aceptó conexión en {host}:{port} en {timeout_s} s")
        try:
            with socket.create_connection((host, port), timeout=1.0):
                return time.monotonic() - t0
        except OSError:
            time.sleep(0.1)
