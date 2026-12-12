#!/usr/bin/env python3
"""exploratory_campaign.py — campaña reducida en MODO EXPLORATORIO (D-008, G3).

NO sustituye a campaign_runner.py (protocolo completo): reduce la matriz y el
calentamiento por decisión de G3 en un testbed de 1 núcleo físico, y etiqueta
cada tabla como EXPLORATORY. El orden se aleatoriza con semilla derivada de
SEED_GLOBAL; nadie lo reordena a mano. Una sola corrida a la vez bajo hw.lease.

Uso:
  /opt/arnes-venv/bin/python exploratory_campaign.py --controller ryu \
      --container ryu-sdn --out ../../agents/X6-ryu \
      --scenarios E0,E1,E2,E3,E4,E6,E7 --repetitions 5 --warmup-s 2
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE.parent / "harness"))

from orchestrator import run_one                       # noqa: E402
from schema import APPLICABILITY                       # noqa: E402
import scenarios as sc_mod                             # noqa: E402

SEED_GLOBAL = 20261210
LEASE = ROOT / "shared" / "locks" / "hw.lease"
LEASE_SH = HERE / "hw_lease.sh"

# Matriz reducida aprobada en G3 (D-009). Parámetros del plan v1 escalados a 1 núcleo físico.
EXPLORATORY_PARAMS = {
    "E0": [{}],
    "E1": [{"n_switches": 1}, {"n_switches": 5}],
    "E2": [{"mode": "latency", "window_s": 10, "n_pings": 10, "ping_interval": 0.3, "n_switches": 1, "hosts_per_switch": 2},
           {"mode": "saturation", "window_s": 10, "n_switches": 1, "hosts_per_switch": 2}],
    "E3": [{"n_flows": 1000, "n_switches": 1, "hosts_per_switch": 2}],
    "E4": [{"n_switches": 1, "hosts_per_switch": 2, "down_s": 1.0}],
    "E5": [{"n_switches": 1, "hosts_per_switch": 2}],          # requiere restart_cmd; se omite si no se da
    "E6": [{"mode": "reactive", "n_switches": 1, "hosts_per_switch": 2},
           {"mode": "proactive", "n_switches": 1, "hosts_per_switch": 2}],
    "E7": [{"duration_s": 60, "n_switches": 1, "hosts_per_switch": 2}],
    "E8": [{"concurrency": 4, "duration_s": 10}],   # requiere --e8-url
}


def utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def derive_seed(controller: str) -> int:
    return int.from_bytes(hashlib.sha256(f"{SEED_GLOBAL}:campaign.order.{controller}".encode()).digest()[:8], "big")


def lease(action: str, holder: str) -> None:
    subprocess.run(["bash", str(LEASE_SH), action, holder], check=True,
                   env={**dict(__import__("os").environ), "LEASE": str(LEASE)})


def contamination() -> dict:
    load = Path("/proc/loadavg").read_text().split()[:3]
    temp = None
    for p in Path("/sys/class/thermal").glob("thermal_zone*/temp"):
        try:
            temp = int(p.read_text().strip()) / 1000.0
            break
        except OSError:
            pass
    return {"ts": utc(), "load_1m": float(load[0]), "load_5m": float(load[1]),
            "load_15m": float(load[2]), "temp_c": temp}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--controller", required=True, choices=APPLICABILITY)
    ap.add_argument("--container", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--repetitions", type=int, default=5)
    ap.add_argument("--warmup-s", type=int, default=2)
    ap.add_argument("--scenarios", default="E0,E1,E2,E3,E4,E6,E7")
    ap.add_argument("--e8-url", default=None)
    ap.add_argument("--restart-cmd", default=None)
    ap.add_argument("--install-log", default=None)
    args = ap.parse_args()

    out = Path(args.out)
    (out / "data" / "raw").mkdir(parents=True, exist_ok=True)
    holder = f"X6-{args.controller}"
    lease("acquire", holder)

    scenarios = [s for s in args.scenarios.split(",") if s in APPLICABILITY[args.controller]]
    plan: list[tuple[str, int, dict]] = []
    for s in scenarios:
        for rep in range(args.repetitions):
            for base in EXPLORATORY_PARAMS[s]:
                p = dict(base)
                p["container_name"] = args.container
                if s == "E8" and args.e8_url:
                    p["url"] = args.e8_url
                if s == "E5" and args.restart_cmd:
                    p["restart_cmd"] = args.restart_cmd
                if s == "E0" and args.install_log:
                    p["install_log"] = args.install_log
                plan.append((s, rep, p))
    rng = random.Random(derive_seed(args.controller))
    rng.shuffle(plan)

    started = utc()
    rows: list[dict] = []
    contamination_rows: list[dict] = []
    try:
        for i, (scenario, rep, params) in enumerate(plan, 1):
            lease("refresh", holder)
            before = contamination()
            before.update({"run_id": f"{args.controller}_{scenario}_r{rep:02d}", "phase": "before"})
            contamination_rows.append(before)
            t0 = time.monotonic()
            try:
                row = run_one(sc_mod.REGISTRY[scenario], args.controller, scenario, rep, params,
                              out / "data", container_name=args.container,
                              lease_path=LEASE, warmup_s=args.warmup_s)
                status, reason = row["status"], row["discard_reason"]
            except Exception as e:                       # fallo del arnés: se registra, no se oculta
                status, reason = "crashed", f"harness_error:{type(e).__name__}"
                (out / "data" / "raw").mkdir(parents=True, exist_ok=True)
                (out / "evidence" / "logs").mkdir(parents=True, exist_ok=True)
                (out / "evidence" / "logs" / f"{args.controller}_{scenario}_r{rep:02d}.error").write_text(
                    f"{type(e).__name__}: {e}\n")
            duration = round(time.monotonic() - t0, 1)
            after = contamination()
            after.update({"run_id": before["run_id"], "phase": "after"})
            contamination_rows.append(after)
            rec = {"i": i, "scenario": scenario, "repetition": rep,
                   "run_id": before["run_id"], "status": status,
                   "discard_reason": reason, "duration_s": duration}
            rows.append(rec)
            print(json.dumps(rec, ensure_ascii=False), flush=True)
    finally:
        lease("release", holder)

    processed = out / "data" / "processed"
    processed.mkdir(parents=True, exist_ok=True)
    cols = {
        "runs": ["run_id", "controller", "scenario", "repetition", "param_n_switches",
                 "param_n_flows", "param_mode", "param_extra", "started_at", "ended_at",
                 "warmup_s", "status", "discard_reason", "env_fingerprint"],
        "resources": ["run_id", "ts", "rss_mb", "cpu_pct", "threads", "fds"],
        "of_events": ["run_id", "ts", "frame_no", "msg_type", "xid", "dp_id"],
        "scenario_metrics": ["run_id", "metric", "value", "source"],
    }
    for name, header in cols.items():
        with (processed / f"{name}.csv").open("w", newline="", encoding="utf-8") as fo:
            w = csv.writer(fo)
            w.writerow(header + ["mode"])
            for f in sorted((out / "data" / "raw").glob(f"*/{name}.csv")):
                with f.open(newline="", encoding="utf-8") as fi:
                    for r in list(csv.reader(fi))[1:]:
                        w.writerow(r + ["EXPLORATORY"])
    with (out / "discarded_runs.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["run_id", "scenario", "repetition", "status",
                                          "discard_reason", "duration_s"])
        w.writeheader()
        w.writerows([{k: r[k] for k in w.fieldnames} for r in rows if r["status"] != "ok"])
    with (out / "contamination_log.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["run_id", "phase", "ts", "load_1m", "load_5m",
                                          "load_15m", "temp_c"])
        w.writeheader(); w.writerows(contamination_rows)
    (out / "campaign_log.md").write_text(
        f"# Campaña X6-{args.controller} — **EXPLORATORY** (D-008)\n\n"
        f"- inicio: {started} · fin: {utc()}\n"
        f"- repeticiones: {args.repetitions} · calentamiento: {args.warmup_s} s (reducido, D-009)\n"
        f"- escenarios: {scenarios} · corridas: {len(rows)} · descartadas: "
        f"{sum(1 for r in rows if r['status'] != 'ok')}\n"
        f"- semilla de orden: {derive_seed(args.controller)} (SEED_GLOBAL={SEED_GLOBAL})\n"
        f"- contenedor: {args.container}\n"
        "- NOTA: sin aislamiento demostrado (D-006a/D-007/D-008). Los datos son exploratorios; "
        "la latencia la calcula X7 desde of_events.csv (contrato firmado).\n", encoding="utf-8")
    print(f"campaña {args.controller}: {len(rows)} corridas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
