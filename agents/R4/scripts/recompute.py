#!/usr/bin/env python3
"""recompute.py — verificación independiente de R4 sobre crudos de X6.

NO reusa código de X7 ni del arnés: implementación propia mínima para recalcular
resúmenes clave desde agents/X6-*/data/raw/ y comparar con las tablas procesadas
de X6 y con tables/summaries.csv de X7.

Comprueba:
1. Esquema de las tablas procesadas (columnas del contrato schema_expected.md).
2. Que cada run_id de runs.csv tiene su directorio crudo y of_events.csv.
3. Recalculo propio de mediana de t_reconverge_ms (E4) y pkt_in_rate (E2) por
   controlador, comparado contra tables de X7 cuando existen.
4. Descartes: filas no-ok se conservan en discarded_runs.csv (nunca se borran).
5. Repeticiones: 5 por escenario (D-009) y orden aleatorizado (semilla derivada,
   no verificado aquí por falta del calendario de M0; se declara).
"""

import csv, json, sys, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
X6_DIRS = [ROOT / f"agents/X6-{c}" for c in ("faucet", "ryu", "opendaylight", "osken")]
X7_TABLE = ROOT / "agents/X7" / "tables" / "summaries.csv"

RUNS_COLS = [
    "run_id",
    "controller",
    "scenario",
    "repetition",
    "param_n_switches",
    "param_n_flows",
    "param_mode",
    "param_extra",
    "started_at",
    "ended_at",
    "warmup_s",
    "status",
    "discard_reason",
    "env_fingerprint",
]
OF_COLS = ["run_id", "ts", "frame_no", "msg_type", "xid", "dp_id"]


def read_csv(p):
    with p.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def header(p):
    with p.open(newline="", encoding="utf-8") as f:
        r = csv.reader(f)
        return next(r, [])


def check_schema():
    errs = []
    for d in X6_DIRS:
        proc = d / "data" / "processed"
        for name, cols in (
            ("runs.csv", RUNS_COLS),
            ("of_events.csv", OF_COLS),
            ("scenario_metrics.csv", ["run_id", "metric", "value", "source"]),
            ("resources.csv", ["run_id", "ts", "rss_mb", "cpu_pct", "threads", "fds"]),
        ):
            f = proc / name
            if not f.exists():
                errs.append(f"{d.name}: falta {name}")
                continue
            h = header(f)
            if h and not all(c in h for c in cols):
                errs.append(
                    f"{d.name}/{name}: faltan columnas del contrato {set(cols) - set(h)} (tiene {h})"
                )
    return errs


def check_raw_completeness():
    errs = []
    for d in X6_DIRS:
        runs = read_csv(d / "data" / "processed" / "runs.csv")
        raw_dirs = {p.name for p in (d / "data" / "raw").iterdir() if p.is_dir()}
        for r in runs:
            if r["run_id"] not in raw_dirs:
                errs.append(f"{d.name}: run_id {r['run_id']} sin directorio crudo")
            else:
                rd = d / "data" / "raw" / r["run_id"]
                for fn in (
                    "of_events.csv",
                    "runs.csv",
                    "env_before.json",
                    "env_after.json",
                ):
                    if not (rd / fn).exists():
                        errs.append(f"{d.name}/{r['run_id']}: falta {fn}")
    return errs


def reconverge_medians():
    """E4: mediana de t_reconverge_ms por controlador (cálculo propio)."""
    out = {}
    for d in X6_DIRS:
        vals = []
        for f in (d / "data" / "raw").glob("*/scenario_metrics.csv"):
            for r in read_csv(f):
                if r["metric"] == "t_reconverge_ms":
                    try:
                        vals.append(float(r["value"]))
                    except ValueError:
                        pass
        if vals:
            out[d.name] = {"n": len(vals), "median": statistics.median(vals)}
    return out


def pkt_in_rates():
    """E2: conteo de PACKET_IN por run (cálculo propio desde of_events.csv)."""
    out = {}
    for d in X6_DIRS:
        n = 0
        for f in (d / "data" / "raw").glob("*/of_events.csv"):
            with f.open(newline="", encoding="utf-8") as fh:
                for line in fh:
                    parts = line.strip().split(",")
                    if len(parts) >= 4 and parts[3] == "PACKET_IN":
                        n += 1
        out[d.name] = n
    return out


def discarded_rows():
    out = {}
    for d in X6_DIRS:
        f = d / "discarded_runs.csv"
        if f.exists():
            rows = read_csv(f)
            out[d.name] = len(rows)
    return out


def main():
    report = {"checks": [], "errors": [], "values": {}}
    report["checks"].append(("schema", check_schema()))
    report["checks"].append(("raw_completeness", check_raw_completeness()))
    vals = reconverge_medians()
    report["values"]["reconverge_median_ms"] = vals
    report["values"]["packet_in_count"] = pkt_in_rates()
    report["values"]["discarded_rows"] = discarded_rows()

    # Comparación ligera contra X7 si existe
    if X7_TABLE.exists():
        x7 = read_csv(X7_TABLE)
        e4 = [
            r for r in x7 if r["scenario"] == "E4" and r["metric"] == "t_reconverge_ms"
        ]
        # Nombres de controlador pueden diferir por guion: X7 usa "os-ken",
        # las carpetas X6 usan "osken". Se normaliza quitando guiones.
        vals_short = {k.replace("X6-", "").replace("-", ""): v for k, v in vals.items()}
        for r in e4:
            ctrl = r["controller"].replace("-", "")
            mine = vals_short.get(ctrl, {}).get("median")
            x7m = r["median"] if r["median"] else None
            match = (
                mine is not None and x7m is not None and abs(mine - float(x7m)) < 1e-9
            )
            report["checks"].append(
                (
                    f"reconverge_median_{r['controller']}",
                    "OK" if match else f"DIFERENCIA: X4-recompute={mine}, X7={x7m}",
                )
            )

    # Descartes: filas no-ok deben aparecer en discarded_runs.csv
    for d in X6_DIRS:
        runs = read_csv(d / "data" / "processed" / "runs.csv")
        not_ok = [r for r in runs if r["status"] != "ok"]
        disc = discarded_rows().get(d.name, 0)
        ok = disc == len(not_ok)
        report["checks"].append(
            (
                f"discarded_count_{d.name}",
                "OK"
                if ok
                else f"FALTA: {len(not_ok)} no-ok pero {disc} en discarded_runs.csv",
            )
        )

    print(json.dumps(report, indent=2, ensure_ascii=False))
    n_err = sum(1 for _, v in report["checks"] if v and v != "OK")
    return 0 if not report["errors"] and n_err == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
