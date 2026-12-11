#!/usr/bin/env python3
"""Comparación R4: mi implementación independiente del delta de Cliff
(scripts/r4_cliffs_delta.py) contra la de X7 (scripts/stats.py::cliffs_delta)
sobre datos sintéticos con semilla fija, más una tercera referencia
independiente derivada de scipy.stats.mannwhitneyu.

Identidad usada como referencia externa: si U es el estadístico U de
Mann-Whitney (#(x>y) + 0.5·empates), entonces
    delta = (2U - n_x·n_y) / (n_x·n_y).

Tolerancia de coincidencia declarada: |Δdelta| <= 1e-12 (conteo exacto
de pares: las dos implementaciones deben coincidir hasta precisión de
coma flotante) y etiqueta de magnitud idéntica.

Salida: data/processed/cliffs_delta_comparison.csv y resumen en stdout.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np
from scipy import stats as sps

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "X7" / "scripts")) if False else None
# X7 stats.py copiado en este directorio limpio (scripts/stats.py)
import stats as x7  # noqa: E402  (copia fiel de agents/X7/scripts/stats.py)
import r4_cliffs_delta as r4  # noqa: E402

TOL = 1e-12
OUT = HERE.parent / "data" / "processed" / "cliffs_delta_comparison.csv"


def reference_mwu(x: np.ndarray, y: np.ndarray) -> float:
    """delta vía scipy.stats.mannwhitneyu (tercera referencia)."""
    nx, ny = x.size, y.size
    u = float(sps.mannwhitneyu(x, y, alternative="two-sided", method="asymptotic").statistic)
    return (2.0 * u - nx * ny) / (nx * ny)


def cases() -> list[tuple[str, np.ndarray, np.ndarray]]:
    """Casos sintéticos con semilla fija (incluye fronteras y empates)."""
    out: list[tuple[str, np.ndarray, np.ndarray]] = []

    def make(a: int, b: int, n: int = 500) -> tuple[np.ndarray, np.ndarray]:
        x = np.concatenate([np.full(a, 2.0), np.full(n - a, 4.0)])
        y = np.concatenate([np.full(b, 1.0), np.full(n - b, 3.0)])
        return x, y

    # Fronteras exactas de la escala del plan (construcciones contables)
    out.append(("frontera_delta=0.146", *make(427, 250)))
    out.append(("frontera_delta=0.294", *make(353, 250)))
    out.append(("frontera_delta=0.474", *make(263, 250)))
    out.append(("todo_x_menor_que_y", np.arange(1.0, 4.0), np.arange(4.0, 7.0)))
    out.append(("todo_x_igual_y", np.full(50, 1.0), np.full(30, 1.0)))

    # Pares normales desplazados, semillas fijas, tamaños variados
    for i, (n1, n2, mu, sd, seed) in enumerate([
        (30, 30, 0.0, 1.0, 20261210),
        (100, 100, 0.5, 2.0, 20261211),
        (500, 500, 0.0, 1.0, 20261212),
        (30, 500, 1.5, 0.7, 20261213),
        (25, 25, 0.0, 1.0, 20261214),
    ]):
        rng = np.random.default_rng(seed)
        x = rng.normal(mu, sd, n1)
        y = rng.normal(0.0, 1.0, n2)
        out.append((f"normal_seed{seed}", x, y))

    # Muestras con muchos empates (redondeo a enteros)
    rng = np.random.default_rng(20261215)
    x = np.round(rng.normal(0, 1, 200))
    y = np.round(rng.normal(0.4, 1, 300))
    out.append(("empates_redondeo", x, y))

    # Misma muestra consigo misma (delta esperado 0)
    rng = np.random.default_rng(20261216)
    x = rng.gamma(2.0, 3.0, 120)
    out.append(("misma_muestra", x, x))
    return out


def main() -> int:
    rows = []
    n_ok = 0
    for name, x, y in cases():
        r7 = x7.cliffs_delta(x, y)
        r4r = r4.r4_cliffs_delta(x, y)
        ref = reference_mwu(np.asarray(x, float), np.asarray(y, float))
        diff_x7 = abs(r7["delta"] - r4r["delta"])
        diff_ref = abs(r4r["delta"] - ref)
        ok = diff_x7 <= TOL and r7["magnitude"] == r4r["magnitude"] and diff_ref <= TOL
        n_ok += ok
        rows.append({
            "caso": name, "n_x": r4r["n_x"], "n_y": r4r["n_y"],
            "delta_X7": r7["delta"], "delta_R4": r4r["delta"],
            "delta_ref_mwu": ref,
            "abs_diff_X7_vs_R4": diff_x7,
            "abs_diff_R4_vs_ref": diff_ref,
            "mag_X7": r7["magnitude"], "mag_R4": r4r["magnitude"],
            "match": ok,
        })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f"{r['caso']:>24}  dX7={r['delta_X7']:+.6f}  dR4={r['delta_R4']:+.6f}  "
              f"dref={r['delta_ref_mwu']:+.6f}  diff={r['abs_diff_X7_vs_R4']:.2e}  "
              f"mag={r['mag_X7']}/{r['mag_R4']}  match={r['match']}")
    print(f"\nTOTAL: {n_ok}/{len(rows)} casos coinciden (tol {TOL:g}); CSV en {OUT}")
    return 0 if n_ok == len(rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
