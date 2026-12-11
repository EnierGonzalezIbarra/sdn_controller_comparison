#!/usr/bin/env python3
"""Figuras del pre-registro X7 (esqueleto, fase sin datos).

Funciones que reciben DataFrames con el esquema de schema_expected.md y
devuelven objetos ``matplotlib.figure.Figure`` (no las guardan en disco;
el notebook de análisis final decidirá el guardado). Formato fijado en
analysis_plan.md §6: matplotlib 3.9.2, paleta tab10, sin estilos externos,
una figura por pregunta de investigación:

- ``fig_RQ1_latency_ecdf``: ECDF de latencias E2 (paneles por modo).
- ``fig_RQ2_bootstrap``: barras con IC bootstrap 95 % de medianas E0.
- ``fig_RQ4_resilience``: series de RSS E7 con marcas de eventos E5.

En esta fase NO se generan figuras de datos (no existen); los tests
pytest usan datos sintéticos con el mismo esquema (funciones ``_*synthetic``).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")  # backend no interactivo (regla 7 del plan v2)
import matplotlib.pyplot as plt  # noqa: E402

from stats import bootstrap_ci, derive_seed  # noqa: E402

CONTROLLER_ORDER = ["ryu", "os-ken", "faucet", "onos", "opendaylight", "tfs"]
DPI = 300


def _validate(df: pd.DataFrame, cols: list[str]) -> None:
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise ValueError(f"DataFrame sin columnas del esquema: {missing}")


def _axes_for(controllers: pd.Series) -> tuple[list[str], dict[str, int]]:
    """Orden y colores fijos por controlador (paleta tab10)."""
    present = [c for c in CONTROLLER_ORDER if c in set(controllers)]
    extra = sorted(set(controllers) - set(present))
    allc = present + extra
    cmap = plt.get_cmap("tab10")
    color = {c: cmap(i % 10) for i, c in enumerate(allc)}
    return allc, color


def fig_RQ1_latency_ecdf(of_events: pd.DataFrame, runs: pd.DataFrame) -> plt.Figure:
    """Fig RQ1: ECDF de latencias packet-in→flow-mod (E2), panel por modo.

    ``of_events``: tabla 3 del esquema (run_id, ts, msg_type, xid...).
    ``runs``: tabla 1 (para conocer el modo de cada corrida). La latencia se
    calcula aquí por xid emparejado PACKET_IN→FLOW_MOD dentro de cada
    corrida, según el contrato del esquema (una sola fuente de verdad).
    """
    _validate(of_events, ["run_id", "ts", "msg_type", "xid"])
    _validate(runs, ["run_id", "scenario", "param_mode"])
    e = of_events[of_events["msg_type"].isin(["PACKET_IN", "FLOW_MOD"])].copy()
    e["ts"] = pd.to_datetime(e["ts"], format="ISO8601", utc=True)
    e = e.sort_values(["run_id", "ts"])
    lat = []
    for run_id, g in e.groupby("run_id", sort=False):
        pin = g[g["msg_type"] == "PACKET_IN"].set_index("xid")["ts"]
        fmod = g[g["msg_type"] == "FLOW_MOD"].set_index("xid")["ts"]
        common = pin.index.intersection(fmod.index)
        d = (fmod.loc[common] - pin.loc[common]).dt.total_seconds() * 1000.0
        ctrl = runs.loc[runs["run_id"] == run_id, "controller"]
        mode = runs.loc[runs["run_id"] == run_id, "param_mode"]
        lat.append(pd.DataFrame({
            "run_id": run_id, "controller": ctrl.iloc[0] if len(ctrl) else None,
            "mode": mode.iloc[0] if len(mode) else None, "latency_ms": d.values}))
    if not lat:
        raise ValueError("sin emparejamientos PACKET_IN→FLOW_MOD")
    data = pd.concat(lat, ignore_index=True).dropna(subset=["controller"])

    modes = [m for m in ["latency", "saturation"] if m in set(data["mode"])]
    fig, axes = plt.subplots(1, max(1, len(modes)), figsize=(6 * len(modes), 4.5),
                             squeeze=False, sharey=True)
    for ax, mode in zip(axes[0], modes or [""]):
        sub = data[data["mode"] == mode] if mode else data
        controllers, color = _axes_for(sub["controller"])
        for c in controllers:
            v = np.sort(sub.loc[sub["controller"] == c, "latency_ms"].values)
            if v.size:
                ax.ecdf(v, color=color[c], label=f"{c} (n={v.size})")
        ax.set_xlabel("Latencia packet-in→flow-mod (ms)")
        ax.set_title(f"E2 modo {mode}" if mode else "ECDF latencias")
        ax.legend(frameon=False, fontsize=9)
    axes[0][0].set_ylabel("ECDF")
    fig.suptitle("RQ1 · Latencia en el canal OpenFlow (tshark), E0–E8: celda E2",
                 fontsize=11)
    fig.tight_layout()
    return fig


def fig_RQ2_bootstrap(runs: pd.DataFrame, scenario_metrics: pd.DataFrame,
                      metric: str = "t_ready_s", n_boot: int = 10_000,
                      scenario: str = "E0") -> plt.Figure:
    """Fig RQ2: barras con IC bootstrap 95 % de la mediana por controlador.

    ``scenario_metrics``: tabla 4 del esquema (run_id, metric, value).
    Semillas derivadas por controlador con ``derive_seed`` (plan §7).
    """
    _validate(scenario_metrics, ["run_id", "metric", "value"])
    _validate(runs, ["run_id", "controller", "scenario"])
    sub = scenario_metrics[scenario_metrics["metric"] == metric].merge(
        runs[runs["scenario"] == scenario][["run_id", "controller"]],
        on="run_id", how="inner")
    if sub.empty:
        raise ValueError(f"sin datos de {metric} en {scenario}")
    controllers, color = _axes_for(sub["controller"])
    stats_out = []
    for c in controllers:
        v = sub.loc[sub["controller"] == c, "value"].to_numpy()
        ci = bootstrap_ci(v, np.median, n_boot=n_boot,
                          seed=derive_seed(f"ci.{scenario}.{metric}.{c}.median"))
        ci["controller"] = c
        ci["n"] = v.size
        stats_out.append(ci)
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    xs = np.arange(len(stats_out))
    y = [s["point"] for s in stats_out]
    err = [[s["point"] - s["lo"] for s in stats_out],
           [s["hi"] - s["point"] for s in stats_out]]
    ax.bar(xs, y, color=[color[s["controller"]] for s in stats_out],
           yerr=err, capsize=4)
    for x, s in zip(xs, stats_out):
        ax.annotate(f"n={s['n']}", (x, s["hi"]), ha="center", fontsize=8)
    ax.set_xticks(xs, [s["controller"] for s in stats_out])
    ax.set_ylabel(f"Mediana de {metric}")
    ax.set_title(f"RQ2 · {scenario}: mediana con IC bootstrap 95 % (B={n_boot})")
    fig.tight_layout()
    return fig


def fig_RQ4_resilience(resource: pd.DataFrame, runs: pd.DataFrame,
                       event_metrics: pd.DataFrame | None = None) -> plt.Figure:
    """Fig RQ4: series temporales de RSS (E7, psutil 1 Hz) + marcas E5.

    ``resource``: tabla 2 del esquema. ``event_metrics``: filas de la tabla
    4 con ``metric='t_restore_ms'`` de corridas E5 (fuente `ping`); cada
    reinicio ``kill -9`` se marca con una línea vertical punteada en el
    INSTANTE DEL EVENTO: `t_restore_ms / 1000` segundos medidos desde el
    arranque de su propia corrida E5 (tiempo relativo, como exige
    analysis_plan.md §6), coloreada según el controlador de la corrida.
    Nota declarada: la marca sitúa la recuperación E5 en la escala de
    tiempo relativa de esa corrida E5 (las series E7 también se dibujan en
    tiempo relativo desde su arranque), no en un eje absoluto.
    """
    _validate(resource, ["run_id", "ts", "rss_mb"])
    _validate(runs, ["run_id", "controller", "scenario"])
    e7 = resource.merge(runs[runs["scenario"] == "E7"][["run_id", "controller"]],
                        on="run_id", how="inner")
    if e7.empty:
        raise ValueError("sin series RSS de E7")
    e7["ts"] = pd.to_datetime(e7["ts"], format="ISO8601", utc=True)
    controllers, color = _axes_for(e7["controller"])
    events = None
    if event_metrics is not None:
        _validate(event_metrics, ["run_id", "metric", "value"])
        e5_runs = runs[runs["scenario"] == "E5"][["run_id", "controller"]]
        ev = event_metrics[event_metrics["metric"] == "t_restore_ms"].merge(
            e5_runs, on="run_id", how="inner")
        if ev.empty:
            raise ValueError("event_metrics sin filas t_restore_ms de corridas "
                             "E5 con FK válida a runs.csv (scenario=E5)")
        extra = set(ev["controller"]) - set(controllers)
        if extra:
            cmap = plt.get_cmap("tab10")
            for i, c in enumerate(sorted(extra), start=len(controllers)):
                color[c] = cmap(i % 10)
            controllers = controllers + sorted(extra)
        events = ev
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for c in controllers:
        g = e7[e7["controller"] == c].sort_values("ts")
        if g.empty:
            continue
        t0 = g["ts"].min()
        rel = (g["ts"] - t0).dt.total_seconds()
        ax.plot(rel, g["rss_mb"], color=color[c], lw=0.9,
                label=f"{c} (E7, {len(g)} muestras)")
    if events is not None:
        labeled: set[str] = set()
        for _, row in events.iterrows():
            t_rel = float(row["value"]) / 1000.0  # ms -> s desde el arranque E5
            c = row["controller"]
            label = (f"E5 {c}: kill−9→recuperación (t={t_rel:.2f} s)"
                     if c not in labeled else None)
            labeled.add(c)
            ax.axvline(t_rel, color=color.get(c, "grey"), ls=":", lw=1.0,
                       label=label)
    ax.set_xlabel("Tiempo relativo desde el arranque de cada corrida (s); "
                  "líneas punteadas: instantes de recuperación E5 (kill −9)")
    ax.set_ylabel("RSS (MB)")
    ax.set_title("RQ4 · Estabilidad (E7, psutil 1 Hz) y eventos de reinicio (E5)")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    return fig


# --- Datos sintéticos para los tests de figuras (mismo esquema) -------------
def _synthetic_frames(n_runs: int = 3, n_events: int = 200, seed: int = 7) -> tuple:
    """Genera DataFrames mínimos con el esquema de schema_expected.md.

    Solo para tests (NO son datos de controladores reales; se declaran como
    sintéticos en cualquier salida). Semilla fija -> determinista.
    """
    rng = np.random.default_rng(seed)
    controllers = ["ryu", "os-ken", "faucet"]
    # modos alternados por repetición para ejercitar AMBOS paneles de fig_RQ1
    # (corrección m-3 de R4: la fixture original solo cubría 'latency')
    modes = ["latency", "saturation"]
    param_mode: list[str] = []
    for r in range(n_runs):
        param_mode.extend([modes[r % len(modes)]] * len(controllers))
    runs = pd.DataFrame({
        "run_id": [f"{c}_E2_r{r:02d}_20261218T000000Z"
                   for r in range(n_runs) for c in controllers],
        "controller": [c for _ in range(n_runs) for c in controllers],
        "scenario": "E2",
        "param_mode": param_mode,
    })
    rows = []
    for run_id, mode in zip(runs["run_id"], runs["param_mode"]):
        t0 = pd.Timestamp("2026-12-18T00:00:00Z")
        for k in range(n_events):
            xid = k
            tin = t0 + pd.Timedelta(seconds=k)
            tmod = tin + pd.Timedelta(milliseconds=float(
                rng.lognormal(mean=np.log(2.0), sigma=0.3)))
            rows.append((run_id, tin.isoformat(), "PACKET_IN", xid))
            rows.append((run_id, tmod.isoformat(), "FLOW_MOD", xid))
    of_events = pd.DataFrame(rows, columns=["run_id", "ts", "msg_type", "xid"])
    return runs, of_events
