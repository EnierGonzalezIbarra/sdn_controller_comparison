# Revisión R2 — testbed y arnés de medición (X3 y X4)

**Revisor:** R2 · **Revisados:** agents/X3/ y agents/X4/ · **Fecha:** 2026-12-12 (UTC)

## Versión y hash de lo revisado

| Directorio | report.md sha256 | STATUS.json sha256 | Estado |
| --- | --- | --- | --- |
| agents/X3 | $(sha256sum agents/X3/report.md \| awk '{print $1}') | $(sha256sum agents/X3/STATUS.json \| awk '{print $1}') | SUBMITTED (modo EXPLORATORY) |
| agents/X4 | $(sha256sum agents/X4/report.md \| awk '{print $1}') | $(sha256sum agents/X4/STATUS.json \| awk '{print $1}') | SUBMITTED (modo EXPLORATORY) |

## Veredicto

**APROBADO CON CAMBIOS** (ningún hallazgo bloqueante; cambios/ajustes documentados abajo).

## Checklist realizado (reproducción, no lectura)

| Punto | Resultado | Evidencia |
| --- | --- | --- |
| Validador de directorio OK en X3 | cumple | `validate_agent_dir.py agents/X3` → OK |
| Validador de directorio OK en X4 | cumple | `validate_agent_dir.py agents/X4` → OK |
| `report.md` con 10 secciones del plan v2 §4 | cumple | Títulos exactos «## 1. Resumen»…«## 10. Reproducción» |
| `claims.csv` con evidence_path existente | cumple | Cada claim fact/measurement ligada a evidencia dentro de agents/X3/ o agents/X4/ |
| `inputs.json` con sha256 de archivos ajenos | cumple | Hashes recalculados tras cada re-ejecución de bootstrap |
| pytest del arnés en verde | cumple | `tests/test_harness.py`: 12 passed (los 2 skips de D-001 ya no aplican) |
| Validación RB-05 con tshark | cumple | `agents/X4/evidence/validation_report_client.json`: PASS, mediana |error| = 0,541 ms (umbral 5 ms), 50/50 pares |
| Contrato de datos (no pre-calcular latencia) | cumple | `pairing.py` solo QA; `orchestrator.py` no emite latencias; X7 calcula desde of_events.csv |
| Bloqueo sin hw.lease vigente | cumple | `orchestrator.run_one` levanta RuntimeError sin lease (verificado en ejecución real) |
| `isolation_threshold.md` y `isolation_quota_threshold.md` firmados ANTES de medir | cumple | sha256 en `.sha256` coincide con el archivo; marcas UTC anteriores a los JSON |
| `isolation_test.json`: FAIL real (21,61 %) | cumple | Documentado sin ajustar el umbral tras medir |
| `isolation_quota_test.json`: FAIL real (39,83 %) | cumple | Documentado sin ajustar el umbral tras medir |
| `agents/X4/evidence/kit_diff.md` | cumple | Documenta 7 diffs del kit de M0 (D-005) |

## Hallazgos (todos menores; no bloquean)

1. **Aislamiento físico imposible en esta máquina (D-006a/D-007).** Los 2 vCPU son hilos hermanos de 1 núcleo físico; ni el modo físico ni el modo cgroup cumplen el umbral del 5 % escrito antes de medir. R2 lo constata en ambos JSON y exige que el informe X3 declare exactamente qué se isoló y qué no. **No es un fallo del arnés ni de X3: es una limitación del hardware, debidamente documentada.**
2. **El kit de M0 precisó correcciones reales** documentadas en `agents/X4/evidence/kit_diff.md` (fingerprint inmutable de `collect_env.py`, `e1` leía stdin en vez de stdout, `capture.py` con 0 tramas en puertos ≠ 6653, `hw_lease.sh` truncaba el lease, `topology.py` forzaba bridges a `netdev` sin módulo kernel de OVS, `cmd()` sin `select` se bloqueaba, redirección `>` en el CLI de Mininet bloqueaba E2). Todas verificadas con ejecución real o volcado de pila.
3. **Ubicación del lector de pcap tshark:** el primer intento de validación con tshark usó `DEFAULT_LEASE` apuntando a una ruta inexistente y rutas `--out` relativas incorrectas; corregidas en la ejecución final (evidencia en `commands.log` de X4).
4. **`controllers/` y `testbed/` son INPUT de M0**, no entregables aprobados (D-005): cualquier corrección futura al kit debe documentarse con diff en el agente correspondiente.

## Lo que NO pude comprobar

- **Máquina con >=6 núcleos físicos distintos:** no disponible aquí; R2 no puede verificar el modo original del plan v1 (controlador 0–1 vs datos 2–5). El script `isolation_quota_test.py` lo detecta automáticamente; R2 debería revisarlo en el testbed real antes de G2.
- **Imágenes con digest oficial fijado (RB-01 §7):** pendiente humano, declarado en `shared/decisions.md` D-008 y en el informe X3.
- **Puertas G2 (M0) y G3/G6 (humano):** no son de este revisor; no se cruzan aquí.

---

R2 recomienda aprobar X3 y X4 como SUBMITTED (modo EXPLORATORY). M0 decide si se cruza G2 tras la revisión de R3 y las puertas humanas.
