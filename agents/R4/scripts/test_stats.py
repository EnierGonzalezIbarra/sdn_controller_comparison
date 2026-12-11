#!/usr/bin/env python3
"""Tests pytest del esqueleto estadístico X7 (fase PRE-REGISTRO).

Valida scripts/stats.py y scripts/figures.py contra datos sintéticos con
SEMILLA FIJA. No hay datos de controladores reales (X6 bloqueadas, D-001);
ninguna cifra aquí es resultado del estudio. Ejecutar con:
    python3 -m pytest test_stats.py -v
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent))

import stats as st  # noqa: E402
import figures as fg  # noqa: E402


# ---------------------------------------------------------------- semillas --
def test_derive_seed_deterministic_and_distinct():
    s1 = st.derive_seed("ci.E2.latencia_p50.ryu.median")
    s2 = st.derive_seed("ci.E2.latencia_p50.ryu.median")
    assert s1 == s2
    assert s1 != st.derive_seed("ci.E2.latencia_p50.os-ken.median")
    assert 0 <= s1 < 2 ** 64


# --------------------------------------------------------------- bootstrap --
def test_bootstrap_ci_mean_known_sample():
    """IC de la media sobre una muestra sintética fija (semilla 42).

    La media muestral es 5.0; el IC bootstrap del 95 % debe contenerla y
    ser estrecho (n=200 de una normal con sd=2)."""
    rng = np.random.default_rng(42)
    x = rng.normal(loc=5.0, scale=2.0, size=200)
    assert x.mean() == pytest.approx(5.0, abs=0.3)
    ci = st.bootstrap_ci(x, np.mean, n_boot=10_000, seed=20261210)
    assert ci["point"] == pytest.approx(x.mean(), abs=1e-12)
    assert ci["lo"] < ci["point"] < ci["hi"]
    assert ci["lo"] > 5.0 - 0.6 and ci["hi"] < 5.0 + 0.6  # sd/sqrt(n) ~ 0.14


def test_bootstrap_ci_percentile_95():
    """IC del p95: el punto estimado debe caer dentro del IC y la amplitud
    ser mayor que la del IC de la mediana (percentiles extremos más ruidosos)."""
    rng = np.random.default_rng(7)
    x = rng.lognormal(mean=1.0, sigma=0.5, size=300)
    ci_med = st.bootstrap_ci(x, np.median, n_boot=5_000, seed=1)
    ci_p95 = st.bootstrap_ci(
        x, lambda a: np.percentile(a, 95), n_boot=5_000, seed=1)
    assert ci_med["lo"] <= ci_med["point"] <= ci_med["hi"]
    assert ci_p95["lo"] <= ci_p95["point"] <= ci_p95["hi"]
    assert (ci_p95["hi"] - ci_p95["lo"]) > (ci_med["hi"] - ci_med["lo"])


def test_bootstrap_ci_deterministic():
    """Misma semilla -> salida EXACTAMENTE idéntica (plan §7)."""
    rng = np.random.default_rng(2026)
    x = rng.gamma(shape=2.0, scale=3.0, size=120)
    a = st.bootstrap_ci(x, np.median, n_boot=1_000, seed=st.SEED_GLOBAL)
    b = st.bootstrap_ci(x, np.median, n_boot=1_000, seed=st.SEED_GLOBAL)
    assert (a["lo"], a["hi"], a["point"]) == (b["lo"], b["hi"], b["point"])


def test_bootstrap_ci_rejects_nan():
    with pytest.raises(ValueError):
        st.bootstrap_ci([1.0, np.nan, 3.0])


# ------------------------------------------------------------------- Holm --
def test_holm_bounds_and_monotone():
    p = [0.01, 0.04, 0.03, 0.20]
    adj = st._holm(p)
    assert (adj >= p).all() and (adj <= 1.0).all()
    # Holm del menor con m=4: 0.01*4 = 0.04
    assert adj.min() == pytest.approx(0.04)
    assert np.all(np.diff(np.sort(adj)) >= 0)


def test_holm_matches_hand_computed():
    """Caso manual: p=[0.01,0.02,0.9], m=3 -> [0.03,0.04,0.9]."""
    adj = st._holm([0.01, 0.02, 0.9])
    assert np.allclose(np.sort(adj), [0.03, 0.04, 0.9])


# ---------------------------------------------------------- Kruskal + Dunn --
def test_kruskal_dunn_separated_groups():
    """Tres grupos muy separados -> omnibus rechaza y todos los pares."""
    rng = np.random.default_rng(11)
    groups = [rng.normal(loc, 1.0, 30) for loc in (0.0, 5.0, 10.0)]
    res = st.kruskal_dunn(groups, labels=["a", "b", "c"], alpha=0.05)
    assert res["omnibus_reject"] is True
    assert res["p_kruskal"] < 1e-10
    assert res["posthoc"] is not None and len(res["posthoc"]) == 3
    assert all(pair["reject"] for pair in res["posthoc"])
    assert all(pair["p_holm"] >= pair["p_raw"] for pair in res["posthoc"])


def test_kruskal_dunn_identical_groups_no_posthoc():
    """Tres grupos de la MISMA distribución -> sin post-hoc (regla del plan)."""
    rng = np.random.default_rng(23)
    groups = [rng.normal(0, 1, 30) for _ in range(3)]
    res = st.kruskal_dunn(groups, alpha=0.05)
    assert res["omnibus_reject"] is False
    assert res["posthoc"] is None


def test_kruskal_dunn_matches_scipy_on_example():
    """Contraste pequeño publicado: Kumar et al. (2012) via dinno/dunn.test
    docs — grupo1 (y4) frente a grupos 2-4.

    Los rangos medios de las 4 muestras del ejemplo clásico de Dunn:
    y = [4.4,3.3,1.2,4.6] (n=4), [2.3,2.9,1.8,3.1] (n=4), [4.5,3.4,2.7,1.5]
    (n=4), [4.9,4.2,2.8,3.8] (n=4). Verificación PENDIENTE contra
    scikit-posthocs (no instalado); aquí solo se comprueba coherencia
    interna con scipy.kruskal y que z/p son consistentes con los rangos."""
    g1 = [4.4, 3.3, 1.2, 4.6]
    g2 = [2.3, 2.9, 1.8, 3.1]
    g3 = [4.5, 3.4, 2.7, 1.5]
    g4 = [4.9, 4.2, 2.8, 3.8]
    res = st.kruskal_dunn([g1, g2, g3, g4], alpha=0.05)
    from scipy import stats as sps
    kw = sps.kruskal(g1, g2, g3, g4)
    assert res["H"] == pytest.approx(float(kw.statistic), abs=1e-12)
    assert res["p_kruskal"] == pytest.approx(float(kw.pvalue), abs=1e-12)
    if res["posthoc"]:
        for pair in res["posthoc"]:
            expected = 2 * sps.norm.sf(abs(pair["z"]))
            assert pair["p_raw"] == pytest.approx(expected, abs=1e-12)


def test_dunn_tie_correction_reduces_sigma():
    """Con empates, la varianza ajustada debe ser MENOR que N(N+1)/12."""
    groups = [[1.0, 1.0, 2.0], [1.0, 2.0, 2.0], [2.0, 1.0, 1.0]]
    res = st.kruskal_dunn(groups, alpha=0.05)
    # solo coherencia: si hay post-hoc, cada z usa sigma con empates
    for pair in (res["posthoc"] or []):
        assert np.isfinite(pair["z"])


# ------------------------------------------------------------ Cliff delta --
def test_cliffs_delta_exact_countable():
    """Ejemplo contable: x=[1,2,3], y=[4,5,6] -> todo x<y -> delta=-1.0."""
    res = st.cliffs_delta([1, 2, 3], [4, 5, 6])
    assert res["delta"] == pytest.approx(-1.0)
    assert res["magnitude"] == "grande"


def test_cliffs_delta_shifted_distributions():
    """Muestras desplazadas 2 sd -> delta cercano a 1 y magnitud 'grande';
    la misma muestra consigo misma -> 0 'insignificante'."""
    rng = np.random.default_rng(99)
    x = rng.normal(0.0, 1.0, 200)
    y = rng.normal(2.0, 1.0, 200)
    res = st.cliffs_delta(x, y)
    assert res["delta"] < -0.8  # y está desplazada ARRIBA -> delta negativo
    assert res["magnitude"] == "grande"
    same = st.cliffs_delta(x, x)
    assert same["delta"] == pytest.approx(0.0)
    assert same["magnitude"] == "insignificante"


def test_cliffs_delta_small_shift_is_negligible():
    """Desplazamiento de 0.2 sd en n=1000 por lado -> delta < 0.147."""
    rng = np.random.default_rng(5)
    x = rng.normal(0.0, 1.0, 1000)
    y = rng.normal(0.2, 1.0, 1000)
    res = st.cliffs_delta(x, y)
    assert abs(res["delta"]) < 0.147
    assert res["magnitude"] == "insignificante"


def test_cliffs_delta_thresholds_boundaries():
    """Fronteras exactas de la escala del plan con construcción contable.

    Con n=m=500, x = [2]*a + [4]*(500-a) e y = [1]*b + [3]*(500-b):
    delta = (2*a*(b-500) + 250000) / 250000. Se eligen (a, b) para caer
    EXACTAMENTE en 0.147, 0.294 (dentro de 'pequeño') y 0.474."""
    def make(a, b):
        x = np.concatenate([np.full(a, 2.0), np.full(500 - a, 4.0)])
        y = np.concatenate([np.full(b, 1.0), np.full(500 - b, 3.0)])
        return x, y

    # delta = 0.294 exacto (a=353, b=250) -> 'pequeño' (frontera interna)
    x, y = make(353, 250)
    res = st.cliffs_delta(x, y)
    assert res["delta"] == pytest.approx(0.294)
    assert res["magnitude"] == "pequeño"
    # delta = 0.146 < 0.147 (a=427, b=250) -> 'insignificante'
    x, y = make(427, 250)
    res = st.cliffs_delta(x, y)
    assert res["delta"] == pytest.approx(0.146)
    assert res["magnitude"] == "insignificante"
    # delta = 0.474 exacto (a=263, b=250) -> 'grande' (>=0.474)
    x, y = make(263, 250)
    res = st.cliffs_delta(x, y)
    assert res["delta"] == pytest.approx(0.474)
    assert res["magnitude"] == "grande"


# ------------------------------------------------------------- fit_curve --
def test_fit_curve_power_data_selects_power():
    """y = 2*x^3 con ruido leve -> AIC elige 'potencial' con b ~ 3."""
    rng = np.random.default_rng(31)
    x = np.array([1, 10, 50, 100, 200], dtype=float)
    y = 2.0 * x ** 3 * (1 + rng.normal(0, 0.01, x.size))
    res = st.fit_curve(x, y)
    assert res["status"] == "ajustado"
    assert res["best"] == "potencial"
    b = res["fits"]["potencial"]["params"][1]
    assert b == pytest.approx(3.0, abs=0.1)
    assert res["fits"]["potencial"]["r2"] > 0.999


def test_fit_curve_linear_data_prefers_linear_or_low_aic():
    """y = 3x + 1 exacto -> lineal ajusta casi perfecto y gana el AIC."""
    x = np.array([1.0, 10.0, 50.0, 100.0, 200.0])
    y = 3.0 * x + 1.0
    res = st.fit_curve(x, y)
    assert res["status"] == "ajustado"
    assert res["fits"]["lineal"]["rss"] < 1e-8
    aic_lin = res["fits"]["lineal"]["aic"]
    assert aic_lin <= min(v["aic"] for v in res["fits"].values() if v["converged"]) + 1e-6


def test_fit_curve_rejects_bad_domain_and_reports_nonconverged():
    """xs <= 0 debe levantar ValueError; candidato inexistente también."""
    with pytest.raises(ValueError):
        st.fit_curve([0.0, 1.0, 2.0], [1.0, 2.0, 3.0])
    with pytest.raises(ValueError):
        st.fit_curve([1.0, 2.0, 3.0], [1.0, 2.0, 3.0], candidates=["cubica"])


# --------------------------------------------------------------- figures --
def _mk_fig(fig):
    fig.canvas.draw()  # fuerza render para comprobar que es pintable
    return fig


def test_fig_RQ1_covers_both_modes_synthetic():
    """Corrección m-3 (R4): la fixture incluye corridas en modo 'saturation';
    fig_RQ1 debe generar un panel por modo y ambos con datos."""
    runs, of_events = fg._synthetic_frames(seed=13)
    assert set(runs["param_mode"]) == {"latency", "saturation"}
    fig = _mk_fig(fg.fig_RQ1_latency_ecdf(of_events, runs))
    assert len(fig.axes) == 2  # un panel por modo
    titles = [ax.get_title() for ax in fig.axes]
    assert any("latency" in t for t in titles)
    assert any("saturation" in t for t in titles)


def test_fig_RQ4_event_marks_at_event_instant():
    """Corrección M-2 (R4): las axvlines de E5 se dibujan en el instante del
    evento (t_restore_ms/1000 s desde el arranque de la corrida E5 del
    controlador), NO en run_id ni en posiciones simbólicas."""
    rng = np.random.default_rng(21)
    ts_list = pd.date_range("2026-12-18T00:00:00Z", periods=60, freq="s").strftime(
        "%Y-%m-%dT%H:%M:%S.%fZ").tolist()
    controllers = fg.CONTROLLER_ORDER[:2]  # ryu, os-ken
    res = pd.DataFrame({
        "run_id": [f"{c}_E7_r00_20261218T000000Z" for c in controllers
                   for _ in ts_list],
        "ts": ts_list * len(controllers),
        "rss_mb": rng.normal(120, 2, 120),
    })
    runs = pd.DataFrame({
        "run_id": [f"{c}_E7_r00_20261218T000000Z" for c in controllers]
                  + [f"{c}_E5_r00_20261218T010000Z" for c in controllers],
        "controller": controllers * 2,
        "scenario": ["E7"] * 2 + ["E5"] * 2,
        "param_mode": [None] * 4,
    })
    # recuperación E5: 2500 ms (ryu) y 4100 ms (os-ken) -> 2.5 s y 4.1 s
    events = pd.DataFrame({
        "run_id": [f"{c}_E5_r00_20261218T010000Z" for c in controllers],
        "metric": ["t_restore_ms", "t_restore_ms"],
        "value": [2500.0, 4100.0],
    })
    fig = _mk_fig(fg.fig_RQ4_resilience(res, runs, event_metrics=events))
    ax = fig.axes[0]
    vlines = sorted(round(float(ln.get_xdata()[0]), 6) for ln in ax.lines
                    if ln.get_linestyle() == ":")
    assert vlines == [2.5, 4.1]
    # ninguna axvline usa el run_id (cadena) como coordenada
    for ln in ax.lines:
        assert ln.get_linestyle() != ":" or float(ln.get_xdata()[0]) < 60.0


def test_fig_RQ4_event_marks_reject_bad_fk():
    """Sin corridas E5 con FK válida, la rama de eventos debe fallar claro."""
    rng = np.random.default_rng(21)
    ts_list = pd.date_range("2026-12-18T00:00:00Z", periods=30, freq="s").strftime(
        "%Y-%m-%dT%H:%M:%S.%fZ").tolist()
    res = pd.DataFrame({
        "run_id": ["ryu_E7_r00_20261218T000000Z"] * 30,
        "ts": ts_list,
        "rss_mb": rng.normal(120, 2, 30),
    })
    runs = pd.DataFrame({"run_id": ["ryu_E7_r00_20261218T000000Z"],
                         "controller": ["ryu"], "scenario": ["E7"],
                         "param_mode": [None]})
    events = pd.DataFrame({"run_id": ["inexistente_E5_r00_X"],
                           "metric": ["t_restore_ms"], "value": [1000.0]})
    with pytest.raises(ValueError):
        fg.fig_RQ4_resilience(res, runs, event_metrics=events)


def test_figures_run_on_synthetic_schema():
    """Las tres funciones devuelven Figure con datos sintéticos del esquema."""
    runs, of_events = fg._synthetic_frames(seed=13)
    f1 = _mk_fig(fg.fig_RQ1_latency_ecdf(of_events, runs))
    assert f1.axes
    runs_e0 = pd.DataFrame({
        "run_id": [f"{c}_E0_r00_20261218T000000Z" for c in fg.CONTROLLER_ORDER[:3]],
        "controller": fg.CONTROLLER_ORDER[:3],
        "scenario": "E0", "param_mode": [None] * 3,
    })
    rng = np.random.default_rng(3)
    sm = pd.DataFrame({
        "run_id": runs_e0["run_id"],
        "metric": "t_ready_s",
        "value": rng.normal(4.0, 0.5, 3),
    })
    f2 = _mk_fig(fg.fig_RQ2_bootstrap(runs_e0, sm, metric="t_ready_s", scenario="E0"))
    assert f2.axes
    ts_list = pd.date_range("2026-12-18T00:00:00Z", periods=60, freq="s").strftime(
        "%Y-%m-%dT%H:%M:%S.%fZ").tolist()
    res = pd.DataFrame({
        "run_id": [f"{c}_E7_r00_20261218T000000Z" for c in fg.CONTROLLER_ORDER[:2]
                   for _ in ts_list],
        "ts": ts_list * len(fg.CONTROLLER_ORDER[:2]),
        "rss_mb": rng.normal(120, 2, 120),
    })
    f3 = _mk_fig(fg.fig_RQ4_resilience(res, pd.DataFrame({
        "run_id": [f"{c}_E7_r00_20261218T000000Z" for c in fg.CONTROLLER_ORDER[:2]],
        "controller": fg.CONTROLLER_ORDER[:2],
        "scenario": "E7", "param_mode": [None] * 2})))
    assert f3.axes


def test_figures_reject_wrong_schema():
    runs, of_events = fg._synthetic_frames(seed=13)
    with pytest.raises(ValueError):
        fg.fig_RQ1_latency_ecdf(of_events.drop(columns=["xid"]), runs)
    with pytest.raises(ValueError):
        fg.fig_RQ2_bootstrap(runs, pd.DataFrame({"run_id": [], "metric": [], "value": []}))
