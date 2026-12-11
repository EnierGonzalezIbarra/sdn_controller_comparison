#!/usr/bin/env python3
"""Funciones estadísticas puras y deterministas del pre-registro X7.

Módulo de esqueleto (fase PRE-REGISTRO): implementado y testado contra
datos sintéticos con semilla fija (scripts/test_stats.py), pero SIN datos
de medición todavía (campañas X6 bloqueadas, ver shared/decisions.md D-001).

Convenciones fijadas en analysis_plan.md y respetadas aquí:

- Semilla global ``SEED_GLOBAL = 20261210``; cada prueba recibe una semilla
  derivada de forma determinista de su identificador (``derive_seed``).
- IC por percentiles al 95 %, B = 10 000 remuestreos por defecto.
- alpha = 0,05; corrección de Holm dentro de cada familia de pares.
- Umbrales del delta de Cliff (decisión del plan, no una convención
  citada de terceros): |delta| < 0.147 insignificante, < 0.33 pequeño,
  < 0.474 mediano, >= 0.474 grande.

NOTA DE IMPLEMENTACIÓN (Dunn): scikit-posthocs NO está instalado en este
entorno (verificado el 2026-12-11 con el nombre de import correcto,
``import scikit_posthocs`` — ModuleNotFoundError; también con ``skpost``
por completitud; salida en evidence/logs/skpost_check.txt). La prueba de
Dunn se implementa aquí de forma propia según la formulación estándar
descrita a continuación, y la verificación externa contra scikit-posthocs
queda PENDIENTE (declarado, no silencioso). Ver ``test_stats.py`` para el
contraste con un ejemplo pequeño.
"""
from __future__ import annotations

import hashlib
from typing import Callable, Sequence

import numpy as np
from scipy import stats as sps

SEED_GLOBAL = 20261210  # fecha de congelación de versiones (versions.lock.yaml)
N_BOOT = 10_000
ALPHA = 0.05

CLIFF_NEG = 0.147
CLIFF_SMALL = 0.33
CLIFF_LARGE = 0.474

CLIFF_LABELS = {
    "insignificante": (0.0, CLIFF_NEG),
    "pequeño": (CLIFF_NEG, CLIFF_SMALL),
    "mediano": (CLIFF_SMALL, CLIFF_LARGE),
    "grande": (CLIFF_LARGE, float("inf")),
}


def derive_seed(test_id: str, global_seed: int = SEED_GLOBAL) -> int:
    """Deriva una semilla determinista de 64 bits a partir de ``test_id``.

    ``seed = int.from_bytes(sha256(f"{global_seed}:{test_id}")[:8], "big")``,
    según la política de semillas del analysis_plan.md §7. Dos llamadas con
    el mismo ``test_id`` producen siempre la misma semilla.
    """
    payload = f"{global_seed}:{test_id}".encode("utf-8")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "big")


def _rng(seed: int | None) -> np.random.Generator:
    """Generador PCG64 de numpy; determinista si ``seed`` no es None."""
    return np.random.default_rng(seed)


def bootstrap_ci(
    values: Sequence[float],
    statistic: Callable[[np.ndarray], float] = np.median,
    n_boot: int = N_BOOT,
    seed: int | None = None,
    alpha: float = ALPHA,
) -> dict:
    """IC bootstrap por percentiles para ``statistic(values)``.

    Parámetros
    ----------
    values : secuencia numérica (sin NaN; se validan).
    statistic : callable que reduce un array a un escalar (p. ej. np.median,
        np.percentile con ``args``; el IC del p95 se obtiene con
        ``statistic=lambda a: np.percentile(a, 95)``).
    n_boot : nº de remuestreos (B = 10 000 por defecto, fijado en el plan).
    seed : semilla entera; None solo está permitido fuera del análisis
        registrado (los veredictos usan seeds derivadas con derive_seed).
    alpha : nivel; IC = percentiles [100*alpha/2, 100*(1-alpha/2)].

    Devuelve dict con ``point``, ``lo``, ``hi``, ``n``, ``n_boot``, ``seed``,
    ``method="percentile"`` y ``level=1-alpha``. Determinista si ``seed`` es
    fija: mismas entradas -> mismas salidas exactas.
    """
    x = np.asarray(values, dtype=float)
    if x.ndim != 1 or x.size == 0:
        raise ValueError("values debe ser un array 1-D no vacío")
    if not np.isfinite(x).all():
        raise ValueError("values contiene NaN/inf; limpiar antes de llamar")
    if n_boot < 1:
        raise ValueError("n_boot debe ser >= 1")
    rng = _rng(seed)
    n = x.size
    point = float(statistic(x))
    idx = rng.integers(0, n, size=(n_boot, n))
    stats_boot = np.apply_along_axis(statistic, 1, x[idx])
    lo, hi = np.percentile(stats_boot, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return {
        "point": point,
        "lo": float(lo),
        "hi": float(hi),
        "n": n,
        "n_boot": int(n_boot),
        "seed": seed,
        "method": "percentile",
        "level": 1 - alpha,
    }


def _holm(pvals: Sequence[float]) -> np.ndarray:
    """Ajuste de Holm (step-down) de una familia de p-valores.

    Ordena los p ascendente, multiplica por (m - rango + 1), impone
    monotonía no decreciente y recorta a 1.0. Es la corrección exigida por
    el analysis_plan.md §7. Implementación propia (no hay dependencia
    externa; statsmodels tampoco está garantizado en este entorno).
    """
    p = np.asarray(pvals, dtype=float)
    if p.ndim != 1 or p.size == 0 or not np.isfinite(p).all() or (p < 0).any():
        raise ValueError("pvals debe ser 1-D, finito y no negativo")
    m = p.size
    order = np.argsort(p, kind="stable")
    adj_sorted = np.minimum(1.0, (m - np.arange(m)) * p[order])
    adj_sorted = np.maximum.accumulate(adj_sorted)
    adj = np.empty(m, dtype=float)
    adj[order] = adj_sorted
    return adj


def cliffs_delta(x: Sequence[float], y: Sequence[float]) -> dict:
    """Delta de Cliff entre dos muestras independientes.

    delta = (# x > y - # x < y) / (n_x * n_y), en [-1, 1]; positivo significa
    que los valores de ``x`` tienden a ser mayores. Implementado con
    comparaciones por pares vectorizadas ( broadcasting), equivalente a la
    definición por pares y verificada con un ejemplo contable en los tests.

    La magnitud se etiqueta con los umbrales del analysis_plan.md §2
    (decisión del plan): insignificante < 0.147 <= pequeño < 0.33 <=
    mediano < 0.474 <= grande. Devuelve ``delta``, ``magnitude`` y los
    tamaños de muestra.
    """
    a = np.asarray(x, dtype=float)
    b = np.asarray(y, dtype=float)
    if a.ndim != 1 or b.ndim != 1 or a.size == 0 or b.size == 0:
        raise ValueError("x e y deben ser arrays 1-D no vacíos")
    if not (np.isfinite(a).all() and np.isfinite(b).all()):
        raise ValueError("x o y contienen NaN/inf")
    diff = a[:, None] - b[None, :]
    n = a.size * b.size
    delta = (float(np.sum(diff > 0)) - float(np.sum(diff < 0))) / n
    ad = abs(delta)
    magnitude = "insignificante"
    for label, (lo, hi) in CLIFF_LABELS.items():
        if lo <= ad < hi or (label == "grande" and ad >= hi):
            magnitude = label
            break
    return {"delta": delta, "magnitude": magnitude, "n_x": a.size, "n_y": b.size}


def kruskal_dunn(
    groups: Sequence[Sequence[float]],
    labels: Sequence[str] | None = None,
    alpha: float = ALPHA,
) -> dict:
    """Kruskal-Wallis omnibus + post-hoc de Dunn por pares con Holm.

    Omnibus: scipy.stats.kruskal (incluye corrección de empates).
    Post-hoc (implementación PROPIA; scikit-posthocs no disponible en este
    entorno, ver docstring del módulo). Formulación de Dunn (1964) sobre
    rangos medios con empates promediados:

        H = sum_i R_i^2 / n_i - 3(N + 1) / 4   con rangos medios
        sigma2_T = (N(N + 1) / 12 - sum_t (t^3 - t) / (12(N - 1)))
        z_ij = (Rbar_i - Rbar_j) / sqrt(sigma2_T * (1 / n_i + 1 / n_j))
        p_ij = 2 * (1 - Phi(|z_ij|))

    Los p por par se ajustan con Holm dentro de la familia de TODOS los
    pares (analysis_plan.md §2 y §7). Si el p omnibus >= alpha, no se
    ejecutan post-hoc (regla del plan §2) y se devuelve ``posthoc=None``.

    Devuelve dict con ``H``, ``p_kruskal``, ``alpha``, ``omnibus_reject``,
    ``labels``, ``posthoc`` (lista de dicts: i, j, rbar_i, rbar_j, z, p_raw,
    p_holm, reject) o None.
    """
    arrs = [np.asarray(g, dtype=float) for g in groups]
    if len(arrs) < 2:
        raise ValueError("se requieren >= 2 grupos")
    if any(g.ndim != 1 or g.size == 0 for g in arrs):
        raise ValueError("todos los grupos deben ser 1-D no vacíos")
    if not all(np.isfinite(g).all() for g in arrs):
        raise ValueError("los grupos contienen NaN/inf")
    if labels is not None and len(labels) != len(arrs):
        raise ValueError("labels debe tener la misma longitud que groups")

    kw = sps.kruskal(*arrs)
    out = {
        "H": float(kw.statistic),
        "p_kruskal": float(kw.pvalue),
        "alpha": alpha,
        "omnibus_reject": bool(kw.pvalue < alpha),
        "labels": list(labels) if labels else [f"g{i}" for i in range(len(arrs))],
        "posthoc": None,
    }
    if not out["omnibus_reject"]:
        return out

    allv = np.concatenate(arrs)
    n_all = allv.size
    ranks = sps.rankdata(allv)  # rangos medios para empates
    sizes = [g.size for g in arrs]
    bounds = np.cumsum([0] + sizes)
    rbar = [
        float(ranks[bounds[i]:bounds[i + 1]].mean()) for i in range(len(arrs))
    ]
    _, counts = np.unique(allv, return_counts=True)
    tie_term = float(np.sum(counts ** 3 - counts)) / (12.0 * (n_all - 1)) if n_all > 1 else 0.0
    sigma2_tie = n_all * (n_all + 1) / 12.0 - tie_term

    pairs, pz = [], []
    for i in range(len(arrs)):
        for j in range(i + 1, len(arrs)):
            se = np.sqrt(sigma2_tie * (1 / sizes[i] + 1 / sizes[j]))
            z = (rbar[i] - rbar[j]) / se
            p = 2 * sps.norm.sf(abs(z))
            pairs.append((i, j))
            pz.append(float(p))
    padj = _holm(pz) if pz else np.array([])
    posthoc = [
        {
            "i": pairs[k][0],
            "j": pairs[k][1],
            "i_label": out["labels"][pairs[k][0]],
            "j_label": out["labels"][pairs[k][1]],
            "rbar_i": rbar[pairs[k][0]],
            "rbar_j": rbar[pairs[k][1]],
            "z": float((rbar[pairs[k][0]] - rbar[pairs[k][1]]) / np.sqrt(
                sigma2_tie * (1 / sizes[pairs[k][0]] + 1 / sizes[pairs[k][1]]))),
            "p_raw": pz[k],
            "p_holm": float(padj[k]),
            "reject": bool(padj[k] < alpha),
        }
        for k in range(len(pairs))
    ]
    out["posthoc"] = posthoc
    return out


def _aic(rss: float, n: int, k_params: int) -> float:
    """AIC clásico para MCO: n*ln(RSS/n) + 2*k (k incluye la varianza)."""
    return float(n * np.log(rss / n) + 2 * k_params)


# Candidatas declaradas en analysis_plan.md §3: (nombre, función, nº params)
_MODELS: dict[str, Callable[[np.ndarray], np.ndarray]] = {
    "lineal": lambda x: np.column_stack([x, np.ones_like(x)]),
    "cuadratica": lambda x: np.column_stack([x ** 2, x, np.ones_like(x)]),
    "logaritmica": lambda x: np.column_stack([np.log(x), np.ones_like(x)]),
}
_NONLIN = {"potencial": (lambda x, a, b: a * x ** b, (1.0, 1.0)),
           "exponencial": (lambda x, a, b: a * np.exp(b * x), (1.0, 0.01))}


def fit_curve(
    xs: Sequence[float],
    ys: Sequence[float],
    candidates: Sequence[str] | None = None,
    alpha: float = ALPHA,
) -> dict:
    """Ajusta las formas candidatas del plan y elige la de menor AIC.

    Candidatas (analysis_plan.md §3): lineal, potencial, logaritmica,
    exponencial, cuadratica. Los modelos lineales-en-parámetros se resuelven
    con MCO exacto (np.linalg.lstsq, determinista); potencial y exponencial
    con scipy.optimize.curve_fit y condiciones iniciales FIJAS declaradas
    aquí (misma para todos los controladores). Criterio de selección:
    menor AIC = n*ln(RSS/n) + 2k; regla de preferencia reportada: el
    ganador debe mejorar el AIC del segundo en >= 2 (delta_AIC >= 2).

    Requisitos de dominio: xs > 0 (logaritmica/potencial/exponencial) y
    ys >= 0. Un modelo que no converja (curve_fit lanza) o produzca
    parámetros fuera de dominio (p. ej. potencial con b < 0 para un tiempo
    que crece NO se descarta automáticamente: se anota como ``anomaly``) se
    excluye y se anota; si NINGUNO converge, ``best`` es None y ``status``
    es ``sin_ajuste`` (el plan §3 fija qué reportar entonces: puntos crudos
    con IC bootstrap y comparación en el nivel máximo).

    Devuelve dict con ``status``, ``best`` (nombre o None), ``delta_aic``,
    y ``fits``: por modelo {params, rss, aic, converged, r2}.
    """
    x = np.asarray(xs, dtype=float)
    y = np.asarray(ys, dtype=float)
    if x.ndim != 1 or y.ndim != 1 or x.size != y.size or x.size < 3:
        raise ValueError("xs/ys deben ser 1-D, misma longitud y >= 3 puntos")
    if not (np.isfinite(x).all() and np.isfinite(y).all()):
        raise ValueError("xs/ys contienen NaN/inf")
    if (x <= 0).any() or (y < 0).any():
        raise ValueError("requiere xs > 0 y ys >= 0 (dominio de los modelos)")

    names = list(candidates) if candidates else list(_MODELS) + list(_NONLIN)
    unknown = set(names) - (set(_MODELS) | set(_NONLIN))
    if unknown:
        raise ValueError(f"candidatas desconocidas: {sorted(unknown)}")

    n = x.size
    fits: dict[str, dict] = {}
    for name in names:
        entry: dict = {"converged": False, "params": None, "rss": None,
                       "aic": None, "r2": None, "anomaly": None}
        try:
            if name in _MODELS:
                X = _MODELS[name](x)
                beta, *_ = np.linalg.lstsq(X, y, rcond=None)
                pred = X @ beta
                params = tuple(float(v) for v in beta)
            else:
                fn, p0 = _NONLIN[name]
                from scipy.optimize import curve_fit
                beta, _ = curve_fit(fn, x, y, p0=p0, maxfev=20_000)
                pred = fn(x, *beta)
                params = tuple(float(v) for v in beta)
            rss = float(np.sum((y - pred) ** 2))
            k = len(params) + 1  # + varianza residual
            entry.update(converged=True, params=params, rss=rss,
                         aic=_aic(rss, n, k),
                         r2=float(1 - rss / np.sum((y - y.mean()) ** 2)))
            if name == "potencial" and params[1] < 0:
                entry["anomaly"] = "exponente_potencial_negativo"
        except Exception:  # no convergido: se excluye y se anota
            pass
        fits[name] = entry

    conv = {k: v for k, v in fits.items() if v["converged"]}
    if not conv:
        return {"status": "sin_ajuste", "best": None, "delta_aic": None,
                "fits": fits, "note": "ningún modelo convergió; reportar puntos "
                "crudos con IC bootstrap y comparación en el nivel máximo (plan §3)"}
    best = min(conv, key=lambda k: conv[k]["aic"])
    others = [v["aic"] for k, v in conv.items() if k != best]
    delta_aic = float(min(others) - conv[best]["aic"]) if others else None
    return {"status": "ajustado", "best": best, "delta_aic": delta_aic,
            "fits": fits,
            "preferencia": "ganador si delta_aic >= 2 (regla del plan §3)"}
