#!/usr/bin/env python3
"""X8: figura de barras de CVEs incluidos por proyecto y año de publicación (NVD).

Solo usa los datos de cve_history.csv (incluidos=true) generados por
build_cve_history.py. Sin estimaciones. Semilla fija (no aplica aleatoriedad, se
declara por regla del plan v2).
Salidas: figures/cves_by_project_year.png y .svg
"""
import csv
import random
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

random.seed(20261210)

BASE = Path(__file__).resolve().parent.parent
CSV = BASE / "cve_history.csv"
FIGS = BASE / "figures"
FIGS.mkdir(exist_ok=True)

by_proj_year = defaultdict(lambda: defaultdict(int))
with CSV.open(newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        if row["included"] == "true":
            year = row["fecha_publicacion_utc"][:4]
            if year:
                by_proj_year[row["proyecto"]][year] += 1

projects = ["ryu", "os-ken", "faucet", "onos", "opendaylight", "teraflowsdn"]
years = sorted({y for p in by_proj_year for y in by_proj_year[p]})
totals = {p: sum(by_proj_year[p].values()) for p in projects}
print("Totales incluidos:", totals)

fig, ax = plt.subplots(figsize=(10, 5))
width = 0.8 / max(len(years), 1)
x = range(len(projects))
for i, year in enumerate(years):
    vals = [by_proj_year[p].get(year, 0) for p in projects]
    ax.bar([xi + i * width - 0.4 + width / 2 for xi in x], vals, width, label=year)
for xi, p in enumerate(projects):
    if totals[p]:
        ax.text(xi, 0.15, f"n={totals[p]}", ha="center", fontsize=9)
ax.set_xticks(list(x))
ax.set_xticklabels([p.capitalize() if p != "os-ken" else "os-ken" for p in projects])
ax.set_ylabel("CVEs incluidos (NVD, año de publicación)")
ax.set_title("CVEs por controlador y año (NVD keywordSearch + revisión manual, consultado 2026-12-10)")
ax.legend(title="Año publicación", fontsize=8, ncol=2)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
fig.tight_layout()
fig.savefig(FIGS / "cves_by_project_year.png", dpi=150)
fig.savefig(FIGS / "cves_by_project_year.svg")
print("OK -> figures/cves_by_project_year.{png,svg}")
