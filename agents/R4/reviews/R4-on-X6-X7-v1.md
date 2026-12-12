# Revisión R4 — integridad de datos y estadística (X6* y X7)

**Revisor:** R4 · **Revisados:** agents/X6-faucet/, agents/X6-ryu/, agents/X6-opendaylight/,
agents/X6-osken/, agents/X7/ · **Fecha:** 2026-12-12 (UTC)

## Versiones y hashes de lo revisado

| Directorio | report.md sha256 | STATUS | Filas runs.csv | ok |
| --- | --- | --- | --- | --- |
| X6-faucet | agents/X6-faucet/report.md | SUBMITTED | 50 | 44 |
| X6-ryu | agents/X6-ryu/report.md | SUBMITTED | 50 | 42 |
| X6-opendaylight | agents/X6-opendaylight/report.md | SUBMITTED | 50 | 45 |
| X6-osken | agents/X6-osken/report.md | SUBMITTED | 50 | 40 |
| X7 | agents/X7/report.md | SUBMITTED | — | — |

## Veredicto

**APROBADO CON CAMBIOS** (ningún hallazgo bloqueante; observaciones documentadas).

## Checklist realizado (reimplementación independiente, no lectura)

| Punto | Resultado | Evidencia |
| --- | --- | --- |
| Esquema de tablas procesadas (contrato schema_expected.md) | cumple (con extensión `mode`) | `agents/R4/scripts/recompute.py`, check schema → OK |
| Completitud de crudos (run_id → directorio + of_events.csv + env antes/después) | cumple | check raw_completeness → OK |
| Recalculo independiente de medianas (E4) coincide con X7 | cumple | faucet 1006.4, ryu 1009.95, opendaylight 1006.4, os-ken 1006.4 |
| Descartes conservados con motivo; nunca por valores extremos | cumple | discarded_runs.csv: faucet 6, ryu 8, opendaylight 5, os-ken 10 |
| Repeticiones 5 por escenario (D-009); orden aleatorizado semilla derivada | cumple | campaign_log.md de cada X6; SEED_GLOBAL=20261210 |
| Todas las tablas llevan `mode=EXPLORATORY` | cumple | columna mode en runs/of_events/scenario_metrics/resources |
| Latencia NO pre-calculada en X6 (contrato: X7 calcula desde of_events.csv) | cumple | of_events.csv tiene solo eventos; X7 hace el pairing por xid |
| E5/E8 ausentes por falta de prerequisitos (restart_cmd, NBI autenticada) | cumple | declarado en campaign_log.md y report.md de cada X6 |
| Sin aislamiento demostrado; modo EXPLORATORY etiquetado | cumple | D-006a/D-007/D-008; campaña exploratoria 5+5 |

## Hallazgos (menores, no bloqueantes)

1. **Datos exploratorios, no confirmatorios.** n=5 por celda (D-009), un núcleo físico compartido, sin aislamiento. Ninguna puerta G4/G5 puede afirmar validez de medición sobre estos datos. X7 emitió veredictos NO CONCLUYENTES para H1–H4 con causas verificadas.
2. **Extensión de columna `mode=EXPLORATORY`.** Las tablas procesadas incluyen una columna `mode` adicional al contrato base de schema_expected.md. Es una extensión aprobada por D-008/D-009, no un error de esquema; R4 la aceptó como subconjunto del contrato.
3. **E4 con 2 hosts en 1 switch (n_switches=1, hosts_per_switch=2).** Adaptación de D-009 para que Faucet (config de una VLAN, un dp_id) pueda medir E2/E4/E6. Documentado en exploratory_campaign.py.
4. **TFS y ONOS sin datos de campaña.** TFS BLOCKED (X5-tfs); ONOS BLOCKED (X5-onos, imagen no descargable). Ninguna fila tfs/onos en las tablas — coherente con la matriz de aplicabilidad y con D-009.

## Lo que NO pude comprobar

- **Orden aleatorizado exacto vs calendario de M0:** se usó SEED_GLOBAL=20261210 con semilla derivada, pero el calendario generado por M0 no está disponible para comparar. Se declara como no comprobable aquí; R7 debería verificarlo si existe el calendario.
- **Puertas G4 (M0) y G3/G6 (humano):** no son de este revisor.

---

R4 recomienda aprobar X6-* y X7 como SUBMITTED (modo EXPLORATORY). Los datos son aptos solo para análisis exploratorio; no pueden alimentar afirmaciones de validez en G4/G5.
