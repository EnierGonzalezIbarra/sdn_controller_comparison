"""campaign_runner.py — Matriz de corridas de una campaña X6-C (plan v2 §3 X6).

Protocolo fijado (no renegociable sin enmienda tras G3):
- hw.lease exclusivo: acquire → refresh por corrida → release.
- env.json antes y después de cada corrida (orchestrator.run_one lo hace).
- calentamiento 30 s por corrida (plan v1 «Repetición»).
- repeticiones: 30 (piloto: 5, hasta que G3 fije el número final).
- orden aleatorizado entre controladores/condiciones con semilla derivada de SEED_GLOBAL.
- matriz de aplicabilidad: TFS solo E0, E1, E3(servicio), E5, E8.
- descartes: solo los 5 motivos cerrados; las filas descartadas SE CONSERVAN.
- la campaña agrega las tablas por corrida a data/processed/runs.csv (+ resources/of_events/
  metrics), y escribe discarded_runs.csv, contamination_log.csv y campaign_log.md mínimo.

Uso (ejemplo piloto Ryu):
    python3 campaign_runner.py --controller ryu --repetitions 5 --profile ryu \
        --container ryu --out data --seed 20261210
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import random
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "harness"))

from orchestrator import run_one                  # noqa: E402
from schema import APPLICABILITY, SCENARIOS       # noqa: E402

SEED_GLOBAL = 20261210
TFS_SCENARIOS = APPLICABILITY["tfs"]

# Parámetros fijos por escenario (analysis_plan §1; G3 puede ajustar REPETITIONS, nada más)
SCENARIO_PARAMS = {
    "E0": [{}],
    "E1": [{"n_switches": n} for n in (1, 10, 50, 100, 200)],
    "E2": [{"mode": "latency", "window_s": 30}, {"mode": "saturation", "window_s": 30}],
    "E3": [{"n_flows": f} for f in (1000, 10000, 100000)],
    "E4": [{}],
    "E5": [{}],
    "E6": [{"mode": "proactive"}, {"mode": "reactive"}],
    "E7": [{"duration_s": 3600}],
    "E8": [{"url": None, "concurrency": 8, "duration_s": 30}],   # url por controlador (X5-C)
}


def derive_seed(test_id: str) -> int:
    return int.from_bytes(hashlib.sha256(f"{SEED_GLOBAL}:{test_id}".encode()).digest()[:8], "big")


def controller_scenarios(controller: str) -> list[str]:
    return [s for s in SCENARIOS if s in APPLICABILITY[controller]]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--controller", required=True, choices=APPLICABILITY)
    ap.add_argument("--repetitions", type=int, default=30, help="piloto: 5; final: 30 (G3)")
    ap.add_argument("--container", required=True, help="nombre del contenedor docker del controlador")
    ap.add_argument("--profile", required=True, help="perfil compose del controlador")
    ap.add_argument("--compose-dir", default=str(Path(__file__).resolve().parent.parent / "controllers"))
    ap.add_argument("--e8-url", default=None, help="URL NBI para E8 (p. ej. http://127.0.0.1:8181/onos/v1/devices)")
    ap.add_argument("--out", default="data")
    ap.add_argument("--seed", type=int, default=SEED_GLOBAL)
    ap.add_argument("--scenarios", default="", help="subconjunto p. ej. E0,E1 (vacío = todos aplicables)")
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    lease = HERE.parent.parent / "shared" / "locks" / "hw.lease"

    # ---------------------------------------------------------- lease exclusivo
    subprocess.run(["bash", str(HERE / "hw_lease.sh"), "acquire", f"X6-{args.controller}"],
                   env={**dict(__import__("os").environ), "LEASE": str(lease)}, check=True)

    scenarios = (args.scenarios.split(",") if args.scenarios else controller_scenarios(args.controller))
    plan: list[tuple[str, int, dict]] = []
    for s in scenarios:
        params_list = [dict(p) for p in SCENARIO_PARAMS[s]]
        for p in params_list:
            if s == "E8" and not p.get("url"):
                p["url"] = args.e8_url
        for rep in range(args.repetitions):
            for p in params_list:
                plan.append((s, rep, p))
    rng = random.Random(derive_seed(f"campaign.order.{args.controller}"))
    rng.shuffle(plan)                                 # orden aleatorizado (plan v1 «Repetición»)

    profile_env = f"{args.profile.upper().replace('-', '')}_IMAGE"
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log_rows: list[dict] = []
    for (scenario, rep, params) in plan:
        subprocess.run(["bash", str(HERE / "hw_lease.sh"), "refresh", f"X6-{args.controller}"],
                       env={**dict(__import__("os").environ), "LEASE": str(lease)}, check=True)
        params["container_name"] = args.container
        import scenarios as sc_mod
        t0 = time.monotonic()
        row = run_one(sc_mod.REGISTRY[scenario], args.controller, scenario, rep, params,
                      out, container_name=args.container, lease_path=lease)
        log_rows.append({"scenario": scenario, "repetition": rep, "status": row["status"],
                         "discard_reason": row["discard_reason"],
                         "duration_s": round(time.monotonic() - t0, 1)})
        print(json.dumps(log_rows[-1], ensure_ascii=False))

    subprocess.run(["bash", str(HERE / "hw_lease.sh"), "release"],
                   env={**dict(__import__("os").environ), "LEASE": str(lease)}, check=True)

    # ---------------------------------------------------------- agregación de tablas (raw → processed)
    processed = out / "processed"
    processed.mkdir(parents=True, exist_ok=True)
    cols = {
        "runs": ["run_id", "controller", "scenario", "repetition", "param_n_switches",
                 "param_n_flows", "param_mode", "param_extra", "started_at", "ended_at",
                 "warmup_s", "status", "discard_reason", "env_fingerprint"],
        "resources": ["run_id", "ts", "rss_mb", "cpu_pct", "threads", "fds"],
        "of_events": ["run_id", "ts", "frame_no", "msg_type", "xid", "dp_id"],
        "metrics": ["run_id", "metric", "value", "source"],
    }
    for name, header_row in cols.items():
        with (processed / f"{name}.csv").open("w", newline="", encoding="utf-8") as fo:
            w = csv.writer(fo)
            w.writerow(header_row)
            for f in sorted((out / "raw").glob("*/" + name + ".csv")):
                with f.open(newline="", encoding="utf-8") as fi:
                    for r in list(csv.reader(fi))[1:]:
                        w.writerow(r)
    discarded = [r for r in log_rows if r["status"] != "ok"]
    with (out / "discarded_runs.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["scenario", "repetition", "status", "discard_reason", "duration_s"])
        w.writeheader(); w.writerows(discarded)
    (out / "campaign_log.md").write_text(
        f"# Campaña X6-{args.controller}\n\n- inicio: {started} · fin: {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\n"
        f"- repeticiones planificadas: {args.repetitions} · condiciones: {scenarios}\n"
        f"- corridas: {len(log_rows)} · descartadas: {len(discarded)} (motivos en discarded_runs.csv)\n"
        f"- semilla de orden: {derive_seed(f'campaign.order.{args.controller}')}\n"
        f"- contenedor: {args.container} · perfil: {args.profile} · imagen fijada por digest ({profile_env})\n"
        f"- NOTA: la latencia E2 la calcula X7 desde processed/of_events.csv (contrato).\n", encoding="utf-8")
    print(f"campaña terminada: {len(log_rows)} corridas, {len(discarded)} descartadas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
