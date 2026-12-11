#!/usr/bin/env python3
"""X1 · Figura: estudios por año y controladores cubiertos (Ryu, os-ken, Faucet, ONOS, ODL, TFS).

Barras apiladas por año. Cada estudio suma 1 en la pila de cada controlador que cubre
(verificado por título/abstract/texto completo; ver related_work_matrix.csv).
Los segmentos de cobertura solo cualitativa (no medida) van con rayado.
Salida: figures/studies_by_year.png (300 dpi) y figures/studies_by_year.svg.
Semilla fija (np.random.seed) aunque la figura no usa azar, por convención del plan.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

np.random.seed(42)

BASE = Path(__file__).resolve().parent.parent
OUT_PNG = BASE / "figures" / "studies_by_year.png"
OUT_SVG = BASE / "figures" / "studies_by_year.svg"
OUT_JSON = BASE / "data" / "processed" / "figure_data.json"

CONTROLLERS = ["Ryu", "os-ken", "Faucet", "ONOS", "ODL", "TFS"]
COLORS = {"Ryu": "#e05263", "os-ken": "#8f4bd1", "Faucet": "#2f9e8f",
          "ONOS": "#3b74d1", "ODL": "#e3a02f", "TFS": "#5aa469"}

# (año, study_id, {controlador: "medida"|"cualitativa"})
# Solo se incluyen los estudios cuya cobertura de controladores está verificada
# por título/abstract/texto completo (NO VERIFICADO se excluye).
STUDIES = [
    (2007, "S04 georges2007", {}),
    (2010, "S02 lantz2010", {}),
    (2013, "S18 rfc7047", {}),
    (2014, "S03 berde2014", {"ONOS": "medida"}),
    (2014, "S10 khattak2014", {"ODL": "medida"}),
    (2015, "S01 kreutz2015", {}),
    (2015, "S05 hoefler2015", {}),
    (2015, "S17 pfaff2015", {}),
    (2016, "S11 bailey2016", {"Faucet": "medida"}),
    (2016, "S12 bailey2016b", {"Faucet": "medida"}),
    (2016, "S13 arbettu2016", {"Ryu": "medida", "ONOS": "medida", "ODL": "medida"}),
    (2018, "S06 rfc8456", {}),
    (2018, "S14 vilchez2018", {"ONOS": "medida", "ODL": "medida"}),
    (2020, "S15 manso2020", {"TFS": "cualitativa"}),
    (2021, "S07 zhu2021", {"Ryu": "medida", "ONOS": "medida", "ODL": "medida", "Faucet": "cualitativa"}),
    (2021, "S19 gordon2021", {"Faucet": "medida"}),
    (2022, "S08 gupta2022", {"Ryu": "cualitativa", "ODL": "medida", "ONOS": "cualitativa"}),
    (2022, "S20 singh2022", {"ODL": "medida", "ONOS": "medida"}),
    (2022, "S16 gifre2022", {"TFS": "medida"}),
    (2025, "S21 montazerolghaem2025", {"Ryu": "medida"}),
    (2025, "S22 springer2025", {"Ryu": "medida", "ONOS": "medida", "ODL": "medida"}),
    (2026, "S09 chakkour2026", {"Ryu": "medida", "ODL": "medida", "ONOS": "medida"}),
    (2026, "S23 jesi2026", {"Ryu": "medida", "ODL": "medida"}),
    (2026, "S24 ajmas2026", {"Ryu": "medida", "ODL": "medida"}),
]

# No hay ningún estudio con os-ken verificado: es parte del resultado (brecha).
assert not any("os-ken" in s[2] for s in STUDIES), "cambia esto si encontras uno"


def main():
    years = sorted({s[0] for s in STUDIES})
    counts = {c: defaultdict(int) for c in CONTROLLERS}
    qual = {c: defaultdict(int) for c in CONTROLLERS}
    for year, _sid, cov in STUDIES:
        for ctrl, kind in cov.items():
            counts[ctrl][year] += 1
            if kind == "cualitativa":
                qual[ctrl][year] += 1

    (BASE / "data" / "processed").mkdir(exist_ok=True)
    OUT_JSON.write_text(json.dumps(
        {"studies": [{"year": y, "study_id": s, "coverage": c} for y, s, c in STUDIES],
         "counts": {c: {str(y): counts[c][y] for y in years if counts[c][y]} for c in CONTROLLERS}},
        indent=2, ensure_ascii=False), encoding="utf-8")

    fig, ax = plt.subplots(figsize=(11, 5.2), dpi=300)
    bottom_pos = np.zeros(len(years))
    for ctrl in CONTROLLERS:
        vals = np.array([counts[ctrl][y] for y in years], dtype=float)
        qvals = np.array([qual[ctrl][y] for y in years], dtype=float)
        solid = vals - qvals
        # segmentos sólidos (cobertura medida) y rayados (solo cualitativa)
        ax.bar(years, solid, bottom=bottom_pos, color=COLORS[ctrl], width=0.72,
               label=ctrl, edgecolor="white", linewidth=0.4)
        ax.bar(years, qvals, bottom=bottom_pos + solid, color=COLORS[ctrl], width=0.72,
               hatch="///", edgecolor="white", linewidth=0.4, alpha=0.85)
        bottom_pos += vals

    ax.set_xticks(years)
    ax.set_xticklabels([str(y) for y in years], rotation=45, ha="right")
    ax.set_ylabel("número de estudios que cubren el controlador")
    ax.set_xlabel("año de publicación")
    ax.set_title("Estudios revisados por año y controladores cubiertos\n"
                 "(rayado = cobertura solo cualitativa; os-ken: 0 estudios)")
    ax.set_axisbelow(True)
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(ncol=6, fontsize=9, loc="upper left", frameon=False)
    fig.tight_layout()
    OUT_PNG.parent.mkdir(exist_ok=True)
    fig.savefig(OUT_PNG, bbox_inches="tight")
    fig.savefig(OUT_SVG, bbox_inches="tight")
    print(f"OK -> {OUT_PNG.name} y {OUT_SVG.name}")


if __name__ == "__main__":
    main()
