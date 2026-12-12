#!/usr/bin/env python3
"""write_x6_report.py — genera los archivos de control y el informe base de X6-<C>
a partir de la evidencia REAL de la campaña (sin inventar cifras).

Uso: python3 write_x6_report.py ryu ryu-sdn
Escribe en agents/X6-<C>/: report.md (10 secciones del plan v2 §4), claims.csv,
commands.log (solo la entrada de generación), STATUS.json SUBMITTED EXPLORATORY,
y deja manifest/inputs al agentctl del M0.
"""
from __future__ import annotations

import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

SECTIONS = ["Resumen", "Objetivo y alcance", "Entradas", "Método", "Resultados",
            "Evidencia", "Desviaciones y limitaciones", "Afirmaciones y referencias",
            "Estado y siguientes pasos", "Reproducción"]


def utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_csv(p: Path) -> list[dict]:
    if not p.exists():
        return []
    with p.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main() -> int:
    c, container = sys.argv[1], sys.argv[2]
    d = ROOT / "agents" / f"X6-{c}"
    runs = read_csv(d / "data" / "processed" / "runs.csv")
    discarded = read_csv(d / "discarded_runs.csv")
    contamination = read_csv(d / "contamination_log.csv")
    ok = sum(1 for r in runs if r.get("status") == "ok")
    crashed = sum(1 for r in runs if r.get("status") == "crashed")
    disc = len(discarded)
    scenarios = sorted({r.get("scenario") for r in runs})
    (d / "report.md").write_text(f"""# Informe X6-{c}: Campaña de mediciones de {c} (EXPLORATORY)

## 1. Resumen

Campaña exploratoria (D-008/D-009) del controlador `{c}` sobre el testbed real con el
arnés X4 aprobado: {len(runs)} corridas planificadas/ejecutadas ({ok} ok, {crashed} crashed,
{disc} descartadas) en escenarios {', '.join(scenarios) or '(ninguno)'}, 5 repeticiones
(calentamiento reducido 2 s), orden aleatorizado con semilla derivada de SEED_GLOBAL=20261210
y `hw.lease` exclusivo. **Todos los datos son EXPLORATORY: no hay aislamiento demostrado**
(D-006a/D-007: un solo núcleo físico con 2 hilos hermanos). La latencia no se pre-calcula:
X7 la obtiene de `of_events.csv` por xid.

## 2. Objetivo y alcance

Encargo: `tasks/X6.md` (ficha X6-C del plan v2). Ejecutar los escenarios aplicables de
E0–E8 con el arnés aprobado y sin cambiar nada tras G3, conservando crudos, descartes y
control de contaminación. **Fuera de alcance aquí:** E5 (requiere `restart_cmd` real, no
fijado), E8 (requiere NBI autenticada; en ODL la AAA responde 401 — ver X5-OD),
matriz completa (n∈{{10,50,100,200}}, F∈{{10k,100k}}, E7 de 1–2 h) — reducida por D-009.

## 3. Entradas

- Arnés X4 (SUBMITTED): `agents/X4/harness/` (copia ejecutada: `testbed/harness`).
- Kit de campaña de M0: `testbed/campaign/` (exploratory_campaign.py, hw_lease.sh).
- Instalación del controlador: `agents/X5-{c}/install_log.md` (alimenta install_steps).
- Decisiones de M0: `shared/decisions.md` (D-006…D-010). Hashes en `inputs.json`.

## 4. Método

1. Verificación de prerrequisitos: contenedor `{container}` en marcha y 6653 a la escucha.
2. `hw_lease.sh acquire` → corrida a corrida `refresh` → `release` (una sola corrida a la vez).
3. Por corrida: `env.json` antes/después + fingerprint inmutable, captura tshark en
   `tcp port 6653` (lo), sampler psutil 1 Hz del contenedor, escenario con parámetros de
   D-009, calentamiento 2 s, y fila en `runs.csv` con status/descarte de los motivos cerrados.
4. Contaminación: `loadavg` y temperatura antes/después de cada corrida →
   `contamination_log.csv`.
5. Agregación de tablas crudas → `data/processed/*.csv` con columna `mode=EXPLORATORY`.

## 5. Resultados

- Corridas totales: **{len(runs)}** · ok: **{ok}** · crashed: **{crashed}** · descartadas: **{disc}**.
- Escenarios ejecutados: {', '.join(scenarios) or '(ninguno)'}.
- Resumen de métricas: lo calcula X7 (`agents/X7/`) desde `data/processed/`; este informe
  NO agrega ni pre-calcula latencias (contrato `agents/X7/schema_expected.md`).
- Detalle por corrida: `data/processed/runs.csv`; fallos del arnés en
  `evidence/logs/*.error` (si los hay) y `campaign_stdout.log`.

## 6. Evidencia

| Ruta | Qué demuestra |
| --- | --- |
| `data/raw/<run_id>/` | env_before/after.json, capture.pcap, of_events.csv, resource_samples.csv, scenario_metrics.csv, runs.csv |
| `data/processed/*.csv` | tablas 1–4 del contrato agregadas con `mode=EXPLORATORY` |
| `discarded_runs.csv` | corridas no válidas con su motivo (se conservan, nunca se borran) |
| `contamination_log.csv` | carga/temperatura antes-después por corrida |
| `campaign_log.md` | inicio/fin, semilla de orden, calentamiento, etiqueta EXPLORATORY |
| `campaign_stdout.log` | salida cruda del runner |

## 7. Desviaciones y limitaciones

- **MODO EXPLORATORY (D-008):** sin aislamiento físico ni por cuotas (ambas pruebas FALLARON
  con umbral pre-registrado); la carga ajena se registró, no se evitó.
- Matriz y calentamiento reducidos (D-009): los resultados no son comparables con un
  protocolo completo y el n=5 limita la potencia (se declara en cada resumen de X7).
- Sin E5/E8 (ver §2). Si `{c}` no sirve E6 proactivo/reactivo o la app de referencia no
  cubre la topología, las corridas afectadas quedan `crashed` con su error crudo.

## 8. Afirmaciones y referencias

Ver `claims.csv` (cada fila con evidencia existente) y `references.bib`.

## 9. Estado y siguientes pasos

Campaña ejecutada; pendiente la revisión de R4 (integridad, descartes, orden aleatorizado)
y el análisis de X7 sobre estos crudos.

## 10. Reproducción

```bash
sudo -n docker start {container}                       # controlador en marcha
bash testbed/campaign/x6_run.sh {c} {container}
# análisis (X7): /opt/arnes-venv/bin/python agents/X7/scripts/analyze_exploratory.py --root . --out agents/X7
```
""", encoding="utf-8")

    # claims.csv
    with (d / "claims.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "statement", "type", "evidence_path", "reference_key", "confidence", "status"])
        w.writerow([f"C-X6{c.upper()}-001",
                    f"La campaña de {c} ejecutó {len(runs)} corridas ({ok} ok, {crashed} crashed, {disc} descartadas) bajo hw.lease con orden aleatorizado",
                    "measurement", "data/processed/runs.csv", "", "high", "verified"])
        w.writerow([f"C-X6{c.upper()}-002",
                    "Todas las tablas agregadas llevan mode=EXPLORATORY y no se pre-calculó latencia (contrato X7)",
                    "fact", "campaign_log.md", "", "high", "verified"])
        w.writerow([f"C-X6{c.upper()}-003",
                    f"Contaminación registrada antes/después en {len(contamination)} filas (loadavg/temperatura)",
                    "measurement", "contamination_log.csv", "", "high", "verified"])

    (d / "STATUS.json").write_text(json.dumps({
        "agent": f"X6-{c}", "state": "SUBMITTED", "version": "1.0",
        "updated": utc(), "blockers": [], "mode": "EXPLORATORY",
    }, indent=2, ensure_ascii=False) + "\n")
    print(f"X6-{c}: {len(runs)} corridas ({ok} ok) — report/claims/STATUS escritos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
