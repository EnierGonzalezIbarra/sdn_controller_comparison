#!/usr/bin/env python3
"""X2 · Figura: commits por mes (últimos 12 meses) para los 6 proyectos SDN.

Lee data/processed/commits_monthly.csv (emitido por scripts/audit.py a partir
de las respuestas crudas de API en data/raw/ y evidence/) y regenera la figura
figures/commits_by_month.png y .svg.

Ejecución no interactiva; sin aleatoriedad (semilla fija 20261210 por convención).
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SEED = 20261210          # convención del proyecto; no hay aleatoriedad en la figura
BASE = Path(__file__).resolve().parent.parent
CSV_IN = BASE / "data" / "processed" / "commits_monthly.csv"
FIG = BASE / "figures"
FIG.mkdir(exist_ok=True)

with CSV_IN.open(newline="") as f:
    rows = list(csv.DictReader(f))

months = [k for k in rows[0] if k != "project"]
series = {r["project"]: [int(r[m]) for m in months] for r in rows}

order = ["ryu", "os-ken", "faucet", "onos", "opendaylight", "tfs"]
colors = {"ryu": "#888888", "os-ken": "#1f77b4", "faucet": "#2ca02c",
          "onos": "#d62728", "opendaylight": "#9467bd", "tfs": "#ff7f0e"}

plt.rcParams.update({"figure.figsize": (11, 5.5), "axes.grid": True,
                     "axes.axisbelow": True})
xs = list(range(len(months)))
width = 0.13
fig, ax = plt.subplots()
for i, key in enumerate(order):
    vals = series[key]
    ax.bar([x + (i - 2.5) * width for x in xs], vals, width,
           label=f"{key} (12m={sum(vals)})", color=colors[key])
ax.set_xticks(xs)
ax.set_xticklabels(months, rotation=45, ha="right")
ax.set_ylabel("commits en la rama principal (mes)")
ax.set_xlabel("mes (UTC)")
ax.set_title("Commits por mes, últimos 12 meses (ventana dic-2025 → dic-2026, UTC). "
             "ODL = suma de 6 mirrors Gerrit (controller, openflowplugin, netconf, "
             "ovsdb, bgpcep, yangtools); ONOS y os-ken = rama master del espejo GitHub; "
             "TFS = rama develop del GitLab de ETSI.")
ax.legend(ncol=6, fontsize=8)
fig.tight_layout()
fig.savefig(FIG / "commits_by_month.png", dpi=150)
fig.savefig(FIG / "commits_by_month.svg")
print(f"[plot] figura escrita en {FIG}/commits_by_month.png y .svg")
for key in order:
    print(f"[plot] {key:12s} commits 12m = {sum(series[key])}")
