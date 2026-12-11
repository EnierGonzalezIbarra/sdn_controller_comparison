#!/usr/bin/env python3
"""agreement.py — acuerdo kappa ponderado (pesos lineales) entre X9a y X9b (rúbrica v1.1, regla 4).

Uso:
  python3 shared/tools/agreement.py agents/X9a/scores.csv agents/X9b/scores.csv \
      --out agents/X9a/agreement_report.json

Reglas implementadas:
- Solo parejas completas: controladores presentes en AMBOS ficheros, mismas filas.
- Kappa ponderado con pesos lineales |i-j|/(k-1) sobre la escala 1-5.
- IC del 95 % por bootstrap con semilla derivada (SEED_GLOBAL=20261210).
- Si el acuerdo es bajo (kappa < 0.6), se recomienda una tercera evaluación (plan v2 X9).
"""
from __future__ import annotations

import argparse
import csv
import json
import random
from pathlib import Path

SEED = 20261210
SCALE = (1, 2, 3, 4, 5)


def load_scores(path: str) -> dict[tuple[str, str], int]:
    out: dict[tuple[str, str], int] = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            out[(row["controller"].strip(), row["criterion"].strip())] = int(row["score"])
    return out


def linear_kappa(pairs: list[tuple[int, int]]) -> float:
    k = len(SCALE)
    w = [[abs(i - j) / (k - 1) for j in range(k)] for i in range(k)]
    idx = {v: n for n, v in enumerate(SCALE)}
    obs = sum(w[idx[a]][idx[b]] for a, b in pairs) / len(pairs)
    marg_a = [0] * k
    marg_b = [0] * k
    for a, b in pairs:
        marg_a[idx[a]] += 1
        marg_b[idx[b]] += 1
    exp = sum(w[i][j] * marg_a[i] * marg_b[j] for i in range(k) for j in range(k)) / (len(pairs) ** 2)
    return 1 - obs / exp if exp else float("nan")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("scores_a")
    ap.add_argument("scores_b")
    ap.add_argument("--out", required=True)
    ap.add_argument("--boot", type=int, default=10000)
    args = ap.parse_args()

    a, b = load_scores(args.scores_a), load_scores(args.scores_b)
    common = sorted(set(a) & set(b))
    only_a = sorted(set(a) - set(b))
    only_b = sorted(set(b) - set(a))
    pairs = [(a[k], b[k]) for k in common]
    kappa = linear_kappa(pairs) if pairs else float("nan")

    rng = random.Random(SEED)
    boots = []
    if pairs:
        for _ in range(args.boot):
            sample = [pairs[rng.randrange(len(pairs))] for _ in pairs]
            try:
                boots.append(linear_kappa(sample))
            except ZeroDivisionError:
                continue
    boots.sort()
    ci = (boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots))]) if boots else (None, None)

    out = {
        "schema": "agreement/1.0", "seed": SEED, "n_pairs": len(pairs),
        "criteria_rubric": sorted({c for _, c in common}),
        "controllers": sorted({c for c, _ in common}),
        "only_in_a": only_a, "only_in_b": only_b,
        "weighted_kappa_linear": round(kappa, 4) if pairs == pairs else None,
        "ci95": [round(ci[0], 4) if ci[0] is not None else None,
                 round(ci[1], 4) if ci[1] is not None else None],
        "recommendation": ("acuerdo aceptable" if (pairs and kappa >= 0.6)
                           else "kappa < 0.6: pedir una tercera evaluación independiente"),
    }
    Path(args.out).write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
