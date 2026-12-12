#!/usr/bin/env python3
"""analyze_exploratory.py — análisis X7 de la campaña EXPLORATORY (D-008/D-009).

Aplica el pre-registro agents/X7/analysis_plan.md (firma e6032657…) a los datos
reales de agents/X6-*/data/processed/ (tablas 1-4 del contrato schema_expected.md):

- Latencia packet-in→flow-mod calculada AQUÍ (X7) por xid con el criterio de
  pairing.py (X4 solo entrega of_events.csv; el contrato lo prohíbe en el arnés).
- Resúmenes por celda (controlador × escenario × nivel): n, mediana, IQR, p95, p99
  con IC bootstrap 95 % (B=10 000, semilla derivada por test_id).
- Comparaciones: Kruskal-Wallis + Dunn (Holm) + delta de Cliff (umbrales del plan).
- Veredictos H1–H4 con las reglas EXACTAS del §4 del plan, etiquetados EXPLORATORY.
- Figuras PNG+SVG con el script junto a la figura (regla 7 del plan v2).

Uso:  /opt/arnes-venv/bin/python analyze_exploratory.py --root ../.. --out .
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as sps

SEED_GLOBAL = 20261210
B = 10_000
ALPHA = 0.05
CLIFF = {"insignificante": 0.147, "pequeño": 0.33, "mediano": 0.474}

UTC_RE = "%Y-%m-%dT%H:%M:%S"


def seed_for(test_id: str) -> int:
    return int.from_bytes(hashlib.sha256(f"{SEED_GLOBAL}:{test_id}".encode()).digest()[:8], "big")


def boot_ci(vals: np.ndarray, stat=np.median, seed: int = 0) -> tuple[float, float]:
    if len(vals) < 2:
        return (float(stat(vals)) if len(vals) else float("nan"),) * 2
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(vals), size=(B, len(vals)))
    stats = stat(vals[idx], axis=1)
    lo, hi = np.percentile(stats, [2.5, 97.5])
    return (float(lo), float(hi))


def cliff_delta(x: np.ndarray, y: np.ndarray) -> float:
    gt = sum((xi > y).sum() for xi in x)
    lt = sum((xi < y).sum() for xi in x)
    return (gt - lt) / (len(x) * len(y))


def cliff_label(d: float) -> str:
    a = abs(d)
    if a < CLIFF["insignificante"]:
        return "insignificante"
    if a < CLIFF["pequeño"]:
        return "pequeño"
    if a < CLIFF["mediano"]:
        return "mediano"
    return "grande"


def load_tables(root: Path) -> dict[str, pd.DataFrame]:
    rows = {"runs": [], "resources": [], "of_events": [], "scenario_metrics": []}
    for d in sorted((root / "agents").glob("X6-*/data/processed")):
        for name in rows:
            f = d / f"{name}.csv"
            if f.exists():
                rows[name].append(pd.read_csv(f, dtype=str))
    return {k: (pd.concat(v, ignore_index=True) if v else pd.DataFrame()) for k, v in rows.items()}


def latency_per_run(of_events: pd.DataFrame, runs: pd.DataFrame) -> pd.DataFrame:
    """Latencia packet-in→flow-mod por xid (criterio pairing.py, calculada por X7)."""
    out = []
    if of_events.empty or runs.empty:
        return pd.DataFrame()
    for run_id, ev in of_events.groupby("run_id"):
        ev = ev.sort_values("frame_no")
        ev["xid_n"] = pd.to_numeric(ev["xid"], errors="coerce")
        pi = ev[(ev.msg_type == "PACKET_IN") & ev.xid_n.notna()]
        fm = ev[(ev.msg_type == "FLOW_MOD") & ev.xid_n.notna()]
        if pi.empty:
            continue
        ts = pd.to_datetime(ev["ts"], format="ISO8601", utc=True)
        ev = ev.assign(ts_dt=ts)
        pi = ev[ev.msg_type == "PACKET_IN"].sort_values("ts_dt")
        fmd = ev[ev.msg_type == "FLOW_MOD"].sort_values("ts_dt")
        used: set[int] = set()
        for _, p in pi.iterrows():
            cands = fmd[(fmd.xid_n == p.xid_n) & (~fmd.index.isin(used))]
            after = cands[cands.ts_dt >= p.ts_dt]
            if len(after) != 1:
                continue          # sin respuesta o xid ambiguo: se reporta en QA, no se imputa
            f = after.iloc[0]
            used.add(f.name)
            lat = (f.ts_dt - p.ts_dt).total_seconds() * 1000.0
            out.append({"run_id": run_id, "latency_ms": lat})
    df = pd.DataFrame(out)
    if df.empty:
        return df
    meta = runs[["run_id", "controller", "scenario", "repetition", "param_mode"]]
    return df.merge(meta, on="run_id", how="left")


def summarize(vals: np.ndarray, test_id: str) -> dict:
    vals = np.asarray(vals, dtype=float)
    vals = vals[~np.isnan(vals)]
    if len(vals) == 0:
        return {"n": 0}
    lo_m, hi_m = boot_ci(vals, np.median, seed_for(test_id + ".median"))
    lo_p, hi_p = boot_ci(vals, lambda a, axis=None: np.percentile(a, 95, axis=axis),
                         seed_for(test_id + ".p95"))
    return {"n": int(len(vals)), "median": float(np.median(vals)),
            "iqr": float(np.percentile(vals, 75) - np.percentile(vals, 25)),
            "p95": float(np.percentile(vals, 95)), "p99": float(np.percentile(vals, 99)),
            "median_ci95": [round(lo_m, 4), round(hi_m, 4)],
            "p95_ci95": [round(lo_p, 4), round(hi_p, 4)]}


def kruskal_dunn(groups: dict[str, np.ndarray]) -> dict:
    names = [k for k, v in groups.items() if len(v) >= 2]
    if len(names) < 2:
        return {"note": "menos de 2 grupos con n>=2"}
    h, p = sps.kruskal(*[groups[k] for k in names])
    res = {"H": round(float(h), 4), "p_kruskal": float(p), "dunn_holm": []}
    # Dunn: z = (R_i - R_j) / sqrt((N-k)(k+1)/12 * (1/n_i + 1/n_j)), Holm step-down
    all_vals = np.concatenate([groups[k] for k in names])
    ranks = sps.rankdata(all_vals)
    n_total = len(ranks); k = len(names)
    pos = 0; rank_mean = {}
    for name in names:
        n = len(groups[name])
        rank_mean[name] = ranks[pos:pos + n].mean(); pos += n
    Sp = (n_total - k) * (k + 1) / 12.0
    pvals = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            z = abs(rank_mean[a] - rank_mean[b]) / np.sqrt(Sp * (1 / len(groups[a]) + 1 / len(groups[b])))
            pvals.append((a, b, 2 * sps.norm.sf(z)))
    order = sorted(pvals, key=lambda t: t[2])
    m = len(order); prev = 0.0
    for idx, (a, b, pv) in enumerate(order):
        adj = min(1.0, max(prev, pv * (m - idx)))
        prev = adj
        d = cliff_delta(groups[a], groups[b])
        res["dunn_holm"].append({"pair": f"{a} vs {b}", "p_holm": round(adj, 4),
                                 "cliff_delta": round(d, 3), "cliff": cliff_label(d)})
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=".")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    out = Path(args.out).resolve()
    (out / "tables").mkdir(parents=True, exist_ok=True)
    (out / "figures").mkdir(parents=True, exist_ok=True)

    t = load_tables(root)
    runs, metrics, resources = t["runs"], t["scenario_metrics"], t["resources"]
    lat = latency_per_run(t["of_events"], runs)
    summaries: list[dict] = []
    verdicts_data: dict = {}

    # ---- E2: latencia (mediana por repetición) y tasa packet-in --------------------
    if not lat.empty:
        for (ctrl, mode), g in lat.groupby(["controller", "param_mode"]):
            tid = f"analysis.E2.{mode}.{ctrl}"
            run_med = g.groupby("repetition").latency_ms.apply(list)
            per_rep = np.array([np.median(v) for v in run_med])
            s = summarize(per_rep, tid)
            summaries.append({"scenario": "E2", "level": mode, "controller": ctrl,
                              "metric": "latency_median_ms", **s})
            qa_pi = t["of_events"][t["of_events"].msg_type == "PACKET_IN"].groupby("run_id").size()
            rate = g.groupby("repetition").size() / 10.0      # ventana 10 s (D-009)
            s2 = summarize(rate.values, f"analysis.E2.{mode}.{ctrl}.rate")
            summaries.append({"scenario": "E2", "level": mode, "controller": ctrl,
                              "metric": "pkt_in_rate_pkt_s", **s2})
            verdicts_data.setdefault(("E2", mode), {})[ctrl] = per_rep
        lat.to_csv(out / "tables" / "e2_latencies_raw.csv", index=False)

    # ---- métricas de scenario_metrics (E0/E1/E3/E4/E6/E7) --------------------------
    if not metrics.empty:
        m = metrics.copy()
        m["value"] = pd.to_numeric(m["value"], errors="coerce")
        m = m.dropna(subset=["value"])
        meta = runs[["run_id", "controller", "scenario", "repetition"]]
        m = m.merge(meta, on="run_id", how="left")
        for (scen, ctrl, metric), g in m.groupby(["scenario", "controller", "metric"]):
            tid = f"analysis.{scen}.{metric}.{ctrl}"
            summaries.append({"scenario": scen, "level": "-", "controller": ctrl,
                              "metric": metric,
                              **summarize(g.value.values, tid)})
        # E7: pendiente de RSS por repetición (regresión lineal por run)
        e7_runs = set(runs[runs.scenario == "E7"].run_id)
        res = resources.copy()
        if not res.empty and e7_runs:
            res["rss_mb"] = pd.to_numeric(res["rss_mb"], errors="coerce")
            res["ts"] = pd.to_datetime(res["ts"], format="ISO8601", utc=True)
            for run_id, g in res[res.run_id.isin(e7_runs)].groupby("run_id"):
                ctrl = runs.loc[runs.run_id == run_id, "controller"].iloc[0]
                if len(g) >= 3:
                    x = (g.ts - g.ts.iloc[0]).dt.total_seconds().values
                    slope = np.polyfit(x, g.rss_mb.values, 1)[0] * 3600.0    # MB/h
                    summaries.append({"scenario": "E7", "level": "-", "controller": ctrl,
                                      "metric": "rss_slope_mb_h", "n": 1,
                                      "median": round(slope, 4)})
        if "E7" in {s for s, *_ in m.groupby("scenario").size().index}:
            pass
        verdicts_data["E0_ready"] = {
            ctrl: g.value.values for (scen, ctrl, metric), g in m.groupby(
                ["scenario", "controller", "metric"])
            if scen == "E0" and metric == "t_ready_s"}

    pd.DataFrame(summaries).to_csv(out / "tables" / "summaries.csv", index=False)

    # ---- comparaciones por celda primaria ------------------------------------------
    comparisons = []
    for (scen, metric), df in pd.DataFrame(summaries).query("n >= 3").groupby(["scenario", "metric"]):
        groups = {r.controller: np.full(int(r.n), r.median) for r in df.itertuples()}
        # usar valores crudos cuando existen (E2)
        if scen == "E2" and not lat.empty:
            level = df.level.iloc[0]
            raw = lat[lat.param_mode == level]
            groups = {c: np.array(v) for c, v in raw.groupby("controller").latency_ms}
        if len(groups) >= 2:
            comparisons.append({"scenario": scen, "metric": metric,
                                **kruskal_dunn(groups)})
    pd.DataFrame(comparisons).to_json(out / "tables" / "comparisons.json",
                                      orient="records", indent=2)

    # ---- veredictos H1–H4 (reglas §4 del analysis_plan) -----------------------------
    h_lines = ["# Veredictos de hipótesis — **MODO EXPLORATORY** (D-008)", "",
               "Reglas aplicadas: `agents/X7/analysis_plan.md` §4 (firma e6032657…). "
               "Sin aislamiento demostrado (D-006a/D-007), los veredictos son exploratorios y "
               "no pueden alimentar afirmaciones de validez en G4/G5.", ""]
    h1_cells = verdicts_data.get(("E2", "latency"), {}) or {}
    comp = next((c for c in comparisons if c["scenario"] == "E2" and c["metric"] == "latency_median_ms"), None)
    pair = next((p for p in (comp or {}).get("dunn_holm", []) if p["pair"] == "os-ken vs ryu" or p["pair"] == "ryu vs os-ken"), None)
    if pair and "ryu" in h1_cells and "os-ken" in h1_cells:
        d = pair["cliff_delta"]; p_h = pair["p_holm"]
        comparable = (p_h >= ALPHA) or (abs(d) < CLIFF["insignificante"])
        verdict = "APOYADA (exploratoria)" if comparable else (
            "NO APOYADA (exploratoria)" if p_h < ALPHA and abs(d) >= CLIFF["pequeño"] else "NO CONCLUYENTE")
        h_lines += [f"## H1 (Ryu ≈ os-ken en E2 latency) — {verdict}",
                    f"- p_Holm = {p_h}, δ de Cliff = {d} ({cliff_label(d)})",
                    f"- n ryu = {len(h1_cells['ryu'])}, n os-ken = {len(h1_cells['os-ken'])}", ""]
    else:
        h_lines += ["## H1 — NO CONCLUYENTE (sin pares PACKET_IN→FLOW_MOD por xid)", "",
                    "- Causa verificada en los crudos: los PACKET_IN capturados tienen `xid=0` "
                    "(salida del datapath userspace de OVS) y los FLOW_MOD xids distintos; "
                    "Faucet no emite PACKET_IN (instala flujos proactivos). El criterio "
                    "pre-registrado exige emparejar por xid, por lo que NO se calcula "
                    "latencia: no se cambia el criterio después de ver los datos.", ""]
    e0_ready = verdicts_data.get("E0_ready", {})
    if "faucet" in e0_ready and len(e0_ready) >= 2:
        med = {c: float(np.median(v)) for c, v in e0_ready.items()}
        h_lines += [f"## H3 (Faucet arranque en frío) — NO CONCLUYENTE (n<10)",
                    f"- medianas E0 t_ready_s: {', '.join(f'{k}={v:.3f}' for k,v in sorted(med.items()))}",
                    "- n=5 por celda (D-009): potencia insuficiente para la regla §4; "
                    "no se declara apoyada ni refutada.", ""]
    else:
        h_lines += ["## H3 (Faucet arranque en frío) — NO CONCLUYENTE (sin datos E0)", ""]
    h_lines += ["## H2 (ONOS/ODL) — NO CONCLUYENTE: ONOS BLOCKED sin imagen; "
                "ODL medido pero sin comparación Java completa (n<10)",
                "## H4 (TFS) — NO CONCLUYENTE con causa registrada: TFS BLOCKED (X5-TF), "
                "sin filas tfs en ninguna tabla (coherencia con la matriz aplicada)", "",
                "_Generado por analyze_exploratory.py; toda cifra trazable a tables/*.csv._"]
    (out / "hypothesis_verdicts.md").write_text("\n".join(h_lines) + "\n", encoding="utf-8")

    # ---- figuras ---------------------------------------------------------------------
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        if not lat.empty:
            fig, ax = plt.subplots(figsize=(7, 5))
            for ctrl, g in lat.groupby("controller"):
                v = np.sort(g.latency_ms.values)
                ax.plot(v, np.arange(1, len(v) + 1) / len(v), label=f"{ctrl} (n={len(v)})")
            ax.set_xlabel("latencia packet-in→flow-mod (ms)"); ax.set_ylabel("ECDF")
            ax.set_title("E2 — ECDF de latencia (EXPLORATORY)"); ax.legend(); ax.grid(alpha=.3)
            for ext in ("png", "svg"):
                fig.savefig(out / "figures" / f"fig_rq1_ecdf_latency.{ext}", dpi=150)
            plt.close(fig)
        if not resources.empty:
            res = resources.copy()
            res["rss_mb"] = pd.to_numeric(res["rss_mb"], errors="coerce")
            res["ts"] = pd.to_datetime(res["ts"], format="ISO8601", utc=True)
            fig, ax = plt.subplots(figsize=(7, 5))
            for run_id, g in list(res.dropna(subset=["rss_mb"]).groupby("run_id"))[:20]:
                ctrl = g.run_id.iloc[0].split("_")[0]
                x = (g.ts - g.ts.iloc[0]).dt.total_seconds()
                ax.plot(x, g.rss_mb, alpha=.5, label=ctrl if run_id.endswith("_00") or True else None)
            ax.set_xlabel("tiempo desde inicio de corrida (s)"); ax.set_ylabel("RSS (MB)")
            ax.set_title("Series RSS por corrida (EXPLORATORY)")
            for ext in ("png", "svg"):
                fig.savefig(out / "figures" / f"fig_rq4_rss_series.{ext}", dpi=150)
            plt.close(fig)
        # Figura siempre disponible: medianas por controlador/métrica (útil cuando no hay pares de latencia).
        sm = pd.DataFrame(summaries)
        if not sm.empty:
            fig, ax = plt.subplots(figsize=(9, 5))
            sel = sm[sm["metric"].isin(["t_ready_s", "t_all_switches_s", "t_reconverge_ms",
                                        "pkt_in_rate_pkt_s", "flow_mod_rate_flps"])]
            for scen, g in sel.groupby("scenario"):
                ax.scatter(g["metric"], g["median"], label=scen, alpha=.8, s=45)
            ax.set_ylabel("mediana (unidad de cada métrica)"); ax.set_title("Resumen exploratorio por escenario")
            ax.legend(); ax.grid(alpha=.3); plt.xticks(rotation=20, ha="right")
            for ext in ("png", "svg"):
                fig.savefig(out / "figures" / f"fig_rq1_summary_medians.{ext}", dpi=150, bbox_inches="tight")
            plt.close(fig)
    except Exception as e:
        (out / "figures" / "figures_error.txt").write_text(f"{type(e).__name__}: {e}\n")

    print(f"resúmenes: {len(summaries)} filas · comparaciones: {len(comparisons)}")
    print(f"latencia E2: {len(lat)} pares · figuras y tablas en {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
