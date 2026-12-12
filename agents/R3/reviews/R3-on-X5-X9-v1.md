# Revisión R3 — equidad entre controladores (X5*) y rúbrica X9a/X9b

**Revisor:** R3 · **Revisados:** agents/X5-ryu/, agents/X5-osken/, agents/X5-faucet/,
agents/X5-opendaylight/, agents/X5-onos/, agents/X5-tfs/, agents/X9a/, agents/X9b/
· **Fecha:** 2026-12-12 (UTC)

## Versiones y hashes de lo revisado

| Directorio | report.md sha256 | STATUS | Notas |
| --- | --- | --- | --- |
| X5-ryu | (agents/X5-ryu/report.md) | SUBMITTED | LISTO, sin ajustes |
| X5-osken | (agents/X5-osken/report.md) | SUBMITTED | LISTO, sin ajustes |
| X5-faucet | (agents/X5-faucet/report.md) | APPROVED | LISTO, 4 intentos de pull documentados |
| X5-opendaylight | (agents/X5-opendaylight/report.md) | SUBMITTED | heap fijo -Xms2g -Xmx2g, L2Switch confirmado |
| X5-onos | (agents/X5-onos/report.md) | BLOCKED | imagen no descargable (4 intentos, timeout) |
| X5-tfs | (agents/X5-tfs/report.md) | BLOCKED | MicroK8s sin systemd; debajo del mínimo oficial |
| X9a | (agents/X9a/report.md) | SUBMITTED | 16 puntuaciones |
| X9b | (agents/X9b/report.md) | SUBMITTED | 16 puntuaciones |

## Veredicto

**APROBADO CON CAMBIOS** (ningún hallazgo bloqueante; observaciones/documentadas abajo).

## Checklist realizado (revisión de equidad, plan v2 §7 R3)

| Punto | Resultado | Evidencia |
| --- | --- | --- |
| Validador de directorio OK (todos los X5-* y X9*) | cumple | `validate_agent_dir.py` → OK en los 8 directorios |
| Límites de recursos idénticos (2 CPU / 4 GB / red host / 6653) | cumple | Dockerfiles/compose de cada X5-* |
| Heap JVM fijo -Xms = -Xmx (ONOS/ODL) | cumple parcialmente | ODL verificado en Dockerfile y compose; ONOS declarado en Dockerfile pero NO verificable (imagen BLOCKED) → NO VERIFICADO |
| Bitácoras `<UTC>\t<comando>\t<rc>` con LISTO o BLOQUEADO | cumple | ryu/osken/faucet LISTO; onos/tfs BLOQUEADO con causa exacta; opendaylight 25 pasos documentados |
| Afinación ≤ 4 h igual para todos, sin ajustes fuera del log | cumple | tuning_log.md: ryu/osken/faucet SIN AJUSTES; opendaylight <15 min; onos ≈35 min |
| Paridad app Ryu vs os-ken | cumple | diff documentado: solo prefijo de import ryu→osken (49 líneas idénticas, parity_ryu_vs_osken.diff) |
| Rúbrica v1.1 no modificada durante X9 | cumple | scores.csv sin modificaciones entre entregas; hash de rubric.md congelado |
| Independencia X9a/X9b (sin lectura cruzada) | cumple | Ambos declaran que solo leyeron X5 + rubric.md; agreement.py computa kappa desde sus scores.csv |
| Kappa ponderado con pesos lineales, parejas completas | cumple | kappa = 0.7576, IC95 [0.543, 0.907], recomendación "acuerdo aceptable" |
| ONOS/TFS no puntuados en X9 (falta de evidencia) | cumple | regla 5 de la rúbrica: no se imputan valores |
| Buscas ventajas ocultas (debug, caché, calentamientos, flags JVM distintos) | cumple | Ninguna encontrada; tuning_logs muestran SIN AJUSTES de rendimiento |

## Hallazgos (todos menores o no bloqueantes)

1. **ONOS sin imagen (D-007/D-010).** Cuatro intentos de `docker pull onosproject/onos:2.7.0` agotaron el timeout (rc=124/143); no hay digest, arranque ni handshake. No es un fallo del banco de pruebas: se documenta como dimensión J (plan v2 §5 «Manejo de fallos»). R3 no puede confirmar equidad de arranque para ONOS; X6-onos no existe y H2 queda NO CONCLUYENTE (X7).
2. **TFS BLOCKED.** MicroK8s no instalable sin systemd y el host está por debajo del mínimo oficial (4 núcleos/8 GB; este host tiene 2 vCPU/7,8 GB, sin /dev/kvm). Sin datos de TFS; H4 queda NO CONCLUYENTE con causa (X7).
3. **Clave `memory` vs `mem_limit` en compose.** El kit central usaba `memory: 4g`, que Docker Compose 29.x rechaza. Faucet y os-ken corrigieron a `mem_limit: 4g` (mismo límite, equivalente). OpenDaylight conservó `memory: 4g` (válido en su versión). No hay diferencia de límite real: solo difiere la clave del archivo. Documentado en los reportes de X5-faucet/X5-osken (§7).
4. **Heap JVM de ONOS no verificable.** ONOS declara `-Xms2g -Xmx2g` en su Dockerfile, pero como la imagen no se descargó, R3 no pudo verificarlo en el proceso. Marcado NO VERIFICADO en `agents/X5-onos/references.bib` y `tuning_log.md`.

## Lo que NO pude comprobar

- **Arranque real de ONOS y OpenDaylight bajo Medición:** ONOS BLOCKED (imagen). OpenDaylight arrancó y escucha en 6653 (verificado por X5-OD con sonda OF1.3), pero la campaña X6-opendaylight sí se ejecutó (50 corridas, 45 ok) — esa integridad la revisa R4.
- **Imágenes con digest oficial fijado (RB-01 §7):** pendiente humano (D-008).
- **Puerta G3 (humano):** ya cruzada (5+5 repeticiones). G2/G6 no son de este revisor.

---

R3 recomienda aprobar todos los X5-* y X9* como SUBMITTED (modo EXPLORATORY). M0 decide los veredictos finales y las puertas.
