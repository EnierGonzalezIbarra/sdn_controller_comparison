#!/usr/bin/env python3
"""Implementación INDEPENDIENTE de R4 del delta de Cliff (re-implementación
de revisión, no una copia de scripts/stats.py de X7).

Definición: delta = (#(x > y) - #(x < y)) / (n_x * n_y), en [-1, 1].

Método propio: en vez del broadcasting de diferencias por pares de X7,
cuenta con búsqueda binaria sobre y ordenado (np.searchsorted):
  #(x > y) = sum_i searchsorted(y_ordenado, x_i, side="left")
  #(x < y) = n_x*n_y - sum_i searchsorted(y_ordenado, x_i, side="right")
(pues side="right" cuenta y <= x). Los empates se tratan igual que en la
definición por pares. Complejidad O((n_x + n_y) log n_y).

Escala (idéntica a la fijada en analysis_plan.md §2, decisión del plan):
insignificante < 0.147 <= pequeño < 0.33 <= mediano < 0.474 <= grande.
"""
from __future__ import annotations

from typing import Sequence

import numpy as np

CLIFF_NEG = 0.147
CLIFF_SMALL = 0.33
CLIFF_LARGE = 0.474


def r4_cliffs_delta(x: Sequence[float], y: Sequence[float]) -> dict:
    """Delta de Cliff por conteo con búsqueda binaria (implementación R4)."""
    a = np.asarray(x, dtype=float)
    b = np.asarray(y, dtype=float)
    if a.ndim != 1 or b.ndim != 1 or a.size == 0 or b.size == 0:
        raise ValueError("x e y deben ser arrays 1-D no vacíos")
    if not (np.isfinite(a).all() and np.isfinite(b).all()):
        raise ValueError("x o y contienen NaN/inf")

    b_sorted = np.sort(b)
    n = a.size * b.size
    # #(x > y): para cada x_i, cuántos y son ESTRICTAMENTE menores que x_i
    greater = int(np.searchsorted(b_sorted, a, side="left").sum())
    # #(y >= x) contado con side="right"; #(x < y) = n - #(y >= x)
    less = n - int(np.searchsorted(b_sorted, a, side="right").sum())
    delta = (greater - less) / n

    ad = abs(delta)
    if ad < CLIFF_NEG:
        magnitude = "insignificante"
    elif ad < CLIFF_SMALL:
        magnitude = "pequeño"
    elif ad < CLIFF_LARGE:
        magnitude = "mediano"
    else:
        magnitude = "grande"
    return {"delta": delta, "magnitude": magnitude,
            "n_x": int(a.size), "n_y": int(b.size),
            "greater": greater, "less": less}
