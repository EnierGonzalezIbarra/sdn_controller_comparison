# Informe X6-opendaylight: Campaña de mediciones de opendaylight (EXPLORATORY)

## 1. Resumen

Campaña exploratoria (D-008/D-009) del controlador `opendaylight` sobre el testbed real con el
arnés X4 aprobado: 50 corridas planificadas/ejecutadas (45 ok, 5 crashed,
5 descartadas) en escenarios E0, E1, E2, E3, E4, E6, E7, 5 repeticiones
(calentamiento reducido 2 s), orden aleatorizado con semilla derivada de SEED_GLOBAL=20261210
y `hw.lease` exclusivo. **Todos los datos son EXPLORATORY: no hay aislamiento demostrado**
(D-006a/D-007: un solo núcleo físico con 2 hilos hermanos). La latencia no se pre-calcula:
X7 la obtiene de `of_events.csv` por xid.

## 2. Objetivo y alcance

Encargo: `tasks/X6.md` (ficha X6-C del plan v2). Ejecutar los escenarios aplicables de
E0–E8 con el arnés aprobado y sin cambiar nada tras G3, conservando crudos, descartes y
control de contaminación. **Fuera de alcance aquí:** E5 (requiere `restart_cmd` real, no
fijado), E8 (requiere NBI autenticada; en ODL la AAA responde 401 — ver X5-OD),
matriz completa (n∈{10,50,100,200}, F∈{10k,100k}, E7 de 1–2 h) — reducida por D-009.

## 3. Entradas

- Arnés X4 (SUBMITTED): `agents/X4/harness/` (copia ejecutada: `testbed/harness`).
- Kit de campaña de M0: `testbed/campaign/` (exploratory_campaign.py, hw_lease.sh).
- Instalación del controlador: `agents/X5-opendaylight/install_log.md` (alimenta install_steps).
- Decisiones de M0: `shared/decisions.md` (D-006…D-010). Hashes en `inputs.json`.

## 4. Método

1. Verificación de prerrequisitos: contenedor `odl-x5` en marcha y 6653 a la escucha.
2. `hw_lease.sh acquire` → corrida a corrida `refresh` → `release` (una sola corrida a la vez).
3. Por corrida: `env.json` antes/después + fingerprint inmutable, captura tshark en
   `tcp port 6653` (lo), sampler psutil 1 Hz del contenedor, escenario con parámetros de
   D-009, calentamiento 2 s, y fila en `runs.csv` con status/descarte de los motivos cerrados.
4. Contaminación: `loadavg` y temperatura antes/después de cada corrida →
   `contamination_log.csv`.
5. Agregación de tablas crudas → `data/processed/*.csv` con columna `mode=EXPLORATORY`.

## 5. Resultados

- Corridas totales: **50** · ok: **45** · crashed: **5** · descartadas: **5**.
- Escenarios ejecutados: E0, E1, E2, E3, E4, E6, E7.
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
- Sin E5/E8 (ver §2). Si `opendaylight` no sirve E6 proactivo/reactivo o la app de referencia no
  cubre la topología, las corridas afectadas quedan `crashed` con su error crudo.

## 8. Afirmaciones y referencias

Ver `claims.csv` (cada fila con evidencia existente) y `references.bib`.

## 9. Estado y siguientes pasos

Campaña ejecutada; pendiente la revisión de R4 (integridad, descartes, orden aleatorizado)
y el análisis de X7 sobre estos crudos.

## 10. Reproducción

```bash
sudo -n docker start odl-x5                       # controlador en marcha
bash testbed/campaign/x6_run.sh opendaylight odl-x5
# análisis (X7): /opt/arnes-venv/bin/python agents/X7/scripts/analyze_exploratory.py --root . --out agents/X7
```
