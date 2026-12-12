# Informe R4: Revisión de integridad de datos y estadística (X6* y X7)

## 1. Resumen

Revisión R4 (plan v2 §7) sobre los entregables de campaña X6 (faucet, ryu, opendaylight, os-ken) y el análisis X7. Se reimplementó de forma independiente el recalculo de resúmenes desde los crudos de X6 (sin reusar código de X7 ni del arnés). Veredicto: APROBADO CON CAMBIOS — todos los datos son EXPLORATORY (D-008/D-009) y aptos solo para análisis exploratorio, no para afirmaciones de validez en G4/G5.

## 2. Objetivo y alcance

Encargo: tareas X6-C y X7 del plan v2; revisión de R4 (datos y estadística). Verificar esquema, completitud de crudos, recalcular resúmenes con implementación propia, comprobar descartes y repeticiones, y que X7 no sobreafirme. Fuera de alcance: puertas G4/G5 (M0/humano).

## 3. Entradas

- `agents/X6-*/data/processed/{runs,resources,of_events,scenario_metrics}.csv` y `data/raw/*/`.
- `agents/X7/tables/summaries.csv`, `agents/X7/hypothesis_verdicts.md`.
- `shared/decisions.md` (D-006…D-010). Hashes en `inputs.json`.

## 4. Método

Script independiente `agents/R4/scripts/recompute.py` que:
1. Comprueba el esquema de las tablas procesadas (columnas del contrato; acepta la extensión `mode=EXPLORATORY`).
2. Verifica que cada run_id de runs.csv tiene directorio crudo con of_events.csv, runs.csv, env_before/after.json.
3. Recalcula de forma propia la mediana de t_reconverge_ms (E4) y el conteo de PACKET_IN (E2).
4. Comprueba que las filas no-ok aparecen en discarded_runs.csv (conservadas, nunca borradas).
5. Compara sus medianas con las de X7 processed.

## 5. Resultados

| Comprobación | Resultado |
| --- | --- |
| Esquema de tablas | OK (contrato base + extensión `mode`) |
| Crudos completos | OK (cada run_id tiene su directorio) |
| Mediana t_reconverge_ms (cálculo propio) | faucet 1006.4 (n=5), ryu 1009.95 (n=4), opendaylight 1006.4 (n=5), os-ken 1006.4 (n=5) — coincide con X7 |
| Conteo PACKET_IN | faucet 0, ryu 119, opendaylight 0, os-ken 91 |
| Descartados conservados | faucet 6, ryu 8, opendaylight 5, os-ken 10 — coinciden con no-ok de runs.csv |
| Repeticiones 5 por escenario | OK (D-009) |
| Modo EXPLORATORY en todas las tablas | OK |

Evidencia del recalculo: `agents/R4/evidence/recompute_output.json`.

## 6. Evidencia

| Ruta | Qué demuestra |
| --- | --- |
| `agents/R4/evidence/recompute_output.json` | Salida íntegra del recalculo independiente |
| `agents/R4/scripts/recompute.py` | Implementación propia (no reusa X7 ni el arnés) |
| `agents/X6-*/campaign_log.md` | Inicio/fin, semilla de orden, calentamiento 2 s, etiqueta EXPLORATORY |
| `agents/X6-*/discarded_runs.csv` | Filas descartadas con motivo, conservadas |

## 7. Desviaciones y limitaciones

- Modo EXPLORATORY: sin aislamiento demostrado (D-006a/D-007), n=5 (D-009), E7 reducido a 60 s, sin E5/E8.
- No se verificó el orden aleatorizado contra el calendario de M0 (no disponible).
- TFS y ONOS sin campaña (X5 BLOCKED).

## 8. Afirmaciones y referencias

Ver `claims.csv` y `references.bib`.

## 9. Estado y siguientes pasos

SUBMITTED. Pendiente de decisión M0 sobre las puertas G4/G5 y de las revisiones restantes (R1, R5, R6, R7 sobre el manuscrito X10, que aún no existe).

## 10. Reproducción

```bash
/opt/arnes-venv/bin/python agents/R4/scripts/recompute.py
```
