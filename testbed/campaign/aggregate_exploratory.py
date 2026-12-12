#!/usr/bin/env python3
"""aggregate_exploratory.py — agrega tablas crudas de una campaña ya ejecutada.

Se usa cuando el runner terminó las corridas pero falló al agregar (bug real del
primerun de Faucet). Reconstruye también contamination_log.csv desde los env_before/
env_after.json de cada corrida (load_avg y temperatura).

Uso: python3 aggregate_exploratory.py agents/X6-faucet faucet stdout.log
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COLS = {
    "runs": ["run_id", "controller", "scenario", "repetition", "param_n_switches",
             "param_n_flows", "param_mode", "param_extra", "started_at", "ended_at",
             "warmup_s", "status", "discard_reason", "env_fingerprint"],
    "resources": ["run_id", "ts", "rss_mb", "cpu_pct", "threads", "fds"],
    "of_events": ["run_id", "ts", "frame_no", "msg_type", "xid", "dp_id"],
    "scenario_metrics": ["run_id", "metric", "value", "source"],
}


def main() -> int:
    d = ROOT / sys.argv[1]
    controller = sys.argv[2]
    raw = d / "data" / "raw"
    proc = d / "data" / "processed"
    proc.mkdir(parents=True, exist_ok=True)
    counts = {}
    runs_all = []
    for name, header in COLS.items():
        rows = []
        for f in sorted(raw.glob(f"*/{name}.csv")):
            with f.open(newline="", encoding="utf-8") as fi:
                rows.extend(list(csv.reader(fi))[1:])
        counts[name] = len(rows)
        with (proc / f"{name}.csv").open("w", newline="", encoding="utf-8") as fo:
            w = csv.writer(fo); w.writerow(header + ["mode"])
            w.writerows([r + ["EXPLORATORY"] for r in rows])
        if name == "runs":
            runs_all = [dict(zip(header + ["mode"], r + ["EXPLORATORY"])) for r in rows]

    with (d / "discarded_runs.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["run_id", "scenario", "repetition", "status",
                                          "discard_reason", "duration_s"])
        w.writeheader()
        for r in runs_all:
            if r["status"] != "ok":
                w.writerow({k: r.get(k, "") for k in w.fieldnames})

    # contaminación reconstruida de env_before/after (campos reales, sin inventar)
    cont = []
    for run_dir in sorted(raw.iterdir()):
        if not run_dir.is_dir():
            continue
        for phase, name in (("before", "env_before.json"), ("after", "env_after.json")):
            p = run_dir / name
            if p.exists():
                e = json.loads(p.read_text())
                cont.append({"run_id": run_dir.name, "phase": phase,
                             "ts": e.get("collected_at_utc", ""),
                             "load_1m": e.get("load_avg_1m", ""),
                             "load_5m": "", "load_15m": "",
                             "temp_c": e.get("temperature_c", "NO_DISPONIBLE")})
    with (d / "contamination_log.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["run_id", "phase", "ts", "load_1m", "load_5m",
                                          "load_15m", "temp_c"])
        w.writeheader(); w.writerows(cont)

    ok = sum(1 for r in runs_all if r["status"] == "ok")
    scenarios = sorted({r["scenario"] for r in runs_all})
    (d / "campaign_log.md").write_text(
        f"# Campaña X6-{controller} — **EXPLORATORY** (D-008)\n\n"
        f"- corridas en `data/raw/`: {len(list(x for x in raw.iterdir() if x.is_dir()))} · "
        f"filas runs.csv: {len(runs_all)} · ok: {ok} · descartadas/crashed: {len(runs_all)-ok}\n"
        f"- escenarios: {', '.join(scenarios)}\n"
        f"- calentamiento 2 s · repeticiones 5 · semilla derivada de SEED_GLOBAL=20261210\n"
        f"- tablas agregadas desde crudos (`aggregate_exploratory.py`); "
        f"contaminación reconstruida de env_before/after.json\n"
        f"- NOTA: sin aislamiento demostrado (D-006a/D-007/D-008); datos EXPLORATORY. "
        f"La latencia la calcula X7 desde of_events.csv.\n", encoding="utf-8")
    print(f"{controller}: {counts} · ok={ok} · contaminación={len(cont)} filas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
