# Informe R4: Revisión de X7 — pre-registro del análisis estadístico (sin datos)

## 1. Resumen

R4 revisó la entrega pre-registro de X7 reproduciendo, no confiando: recalculó la firma SHA-256 de `analysis_plan.md` (coincide bajo la regla declarada: contenido excluyendo línea 1), reejecutó los 20 tests de pytest en un directorio limpio 3 veces (20 passed; salidas idénticas salvo la línea de duración), re-implementó `cliffs_delta` de forma independiente y la comparó con la de X7 y con una referencia Mann-Whitney en 12 casos de semilla fija (12/12 idénticos, tol 1e-12), recalculó los 14 hashes del manifest de X7 (íntegros) y reejecutó el validador (OK). Los criterios H1–H4 son operativamente exactos y la matriz de aplicabilidad se respeta. **Veredicto: APROBADO CON CAMBIOS** (2 mayores, 3 menores). No hay datos: nada numérico de controladores fue verificable.

## 2. Objetivo y alcance

Encargo (R4, FASE PRE-REGISTRO de X7): verificar firma del plan, exactitud de los criterios H1–H4, reproducibilidad y determinismo del código, coherencia de `schema_expected.md` con E0–E8 y la instrumentación (tshark canal OF, psutil 1 Hz), control (validador, claims, manifest, STATUS) y la declaración de scikit-posthocs. Fuera de alcance: análisis con datos (no existen; D-001), re-implementación de bootstrap_ci/kruskal_dunn/fit_curve (el encargo pedía UNA función), verificación web de fuentes (sin acceso garantizado).

## 3. Entradas

| Origen | Archivo | sha256 |
| --- | --- | --- |
| M0 | tasks/X7.md | eee644a9cd418fe00ad73043db6fba0d2b8bdaa380e0e9a70c6f7c57bb11b677 |
| M0 | shared/plan_v1.md | b3fd67f102a94efe1ca8cd1a74083b988adad8be7a99ab33c265253299ec8b71 |
| M0 | shared/plan_v2.md | 7b2c10922eb39be5940e566a65c3dfba2a0b465b369be38404ea92439c77cdee |
| X2/M0 | shared/versions.lock.yaml | 460135f3c8edafd1e094e25afb4b1befde710ac62b5b0e81b2ac06dd52a4f537 |
| M0 | shared/decisions.md (versión actual) | 26aa5b016d9f69246bb2fcb67c66d104e4679c919360841461e869645f841f7d |
| X7 | todos los archivos de agents/X7/ | 21 archivos con hash real en `inputs.json` de R4 |

Ningún archivo ajeno fue modificado (escrituras solo en `agents/R4/`).

## 4. Método

1. Lectura del encargo (`tasks/X7.md`), plan v1 (hipótesis, escenarios, matriz de aplicabilidad, estadística), plan v2 §3–4 y §7 (reglas de revisores), `shared/decisions.md` (D-001) y toda la entrega de X7.
2. **Firma del plan:** script propio (`scripts/r4_verify_hashes.py`) — SHA-256 del contenido excluyendo línea 1 → coincide con el declarado (`e6032657…b2f83`).
3. **Reproducción:** copia limpia de los scripts de X7 en `agents/R4/scripts/` y `pytest -v` × 3; comparación byte a byte de salidas (y normalizada, excluida la duración de pytest); comparación de la lista de tests contra `evidence/logs/pytest_output.txt` de X7 (20/20, mismo orden).
4. **Re-implementación:** `scripts/r4_cliffs_delta.py` (conteo por búsqueda binaria, algoritmo distinto al broadcasting de X7) + `scripts/r4_compare_cliffs.py`: 12 casos sintéticos de semilla fija (fronteras exactas 0,146/0,294/0,474, empates, muestras idénticas, tamaños 25–500) vs X7 y vs referencia `δ = 2U/(n_x·n_y) − 1` de scipy.mannwhitneyu.
5. **Control:** recalculo de los 14 hashes del manifest de X7, inventario completo, validador `validate_agent_dir.py` sobre agents/X7, revisión cruzada §1 del plan vs tablas del esquema, sonda funcional de la rama `event_metrics` de `fig_RQ4_resilience`.

## 5. Resultados

| Verificación | Resultado | Claim |
| --- | --- | --- |
| Firma del plan (excl. línea 1) | coincide: e6032657…b2f83 | C-R4-001 |
| pytest en dir. limpio (×3) | 20 passed ×3; hash normalizado idéntico dca34eed… | C-R4-002 |
| Re-implementación cliffs_delta | 12/12 match X7 (|Δ|=0) y 12/12 vs Mann-Whitney | C-R4-003 |
| Manifest de X7 (recalculado) | 14/14 sin discrepancias | C-R4-004 |
| scikit-posthocs en entorno | NO instalado (ambos nombres de import) | C-R4-005 |
| Validador sobre agents/X7 | OK | C-R4-010 |
| Criterios H1–H4 | EXACTOS (umbrales, tres veredictos, exhaustivos) | C-R4-006 |
| Matriz de aplicabilidad | respetada (TFS solo E0,E1,E3,E5,E8; sin tfs+E2) | C-R4-007 |

**Ciclo 2 — re-verificación puntual de X7 v1.1 (R4-on-X7-v2):** las 5 correcciones del ciclo 1 verificadas por reproducción y el veredicto final pasó a **APROBADO**. Detalle:

| Verificación | Resultado | Claim |
| --- | --- | --- |
| M-1: 4 métricas secundarias en schema_expected v1.1 (`install_steps`, `install_success`, `pkts_lost_reconverge`, `log_errors_*`) con definición, unidades, fuente y validación nº 6 | CUMPLE (operativas para X6) | C-R4-011 |
| M-2: fig_RQ4 dibuja axvline en `t_restore_ms/1000` s; sin `axvline(run_id)`; sonda independiente de R4: marca en x=7,3 s exacto con valor sintético propio | CUMPLE | C-R4-012 |
| pytest reejecutado por R4 ×2 sobre agents/X7: **23 passed** ×2, hash normalizado idéntico (`07d1531d…`); 3 tests nuevos presentes, incl. colocación exacta 2,5/4,1 s y rechazo de FK inválida | CUMPLE | C-R4-013 |
| **analysis_plan.md INTACTO:** firma recalculada = `e6032657…b2f83` (idéntica al ciclo 1; archivo completo `164eb9fc…` sin cambio) | CUMPLE | C-R4-014 |
| m-1/m-2/m-3: skpost_check.txt con import correcto; inputs.json con hash actual de decisions.md (`26aa5b01…`); fixture con `saturation` | CUMPLE | C-R4-015 |
| Regresión: validador sobre X7 v1.1 → OK; manifest 15/15 recalculado sin discrepancias | CUMPLE | C-R4-016 |

Hallazgos residuales (menores, sin ciclo nuevo exigido): o-1 (la definición de `install_steps` depende del formato de la bitácora que X6 adopte — fijar una línea por comando antes de la campaña) y o-2 (description desactualizada «20 passed» en el manifest de X7 para la evidencia pytest, ahora 23 passed; hash correcto).

**Hallazgos del ciclo 1 (CERRADOS en v1.1, verificados en el ciclo 2):** M-1 (mayor): el contrato de esquema no definía métricas para 4 secundarias declaradas en analysis_plan §1. M-2 (mayor): `fig_RQ4_resilience` dibujaba las marcas E5 en el run_id (cadena), no en el instante relativo del evento; rama sin test. m-1 (menor): verificación de scikit-posthocs con import erróneo (`skpost`). m-2 (menor): hash de decisions.md desactualizado en inputs.json de X7. m-3 (menor): datos sintéticos de figuras sin modo `saturation`. Detalle completo y correcciones pedidas en `reviews/R4-on-X7-v1.md`; cierre en `reviews/R4-on-X7-v2.md`.

## 6. Evidencia

| Ruta | Qué demuestra | sha256 |
| --- | --- | --- |
| reviews/R4-on-X7-v1.md | Revisión con veredicto y hallazgos | (ver manifest.json) |
| evidence/logs/hash_verification.txt | Firma del plan + manifest de X7 recalculados | (ver manifest.json) |
| evidence/logs/pytest_run1.txt / run2 / run3 | 20 passed ×3 en directorio limpio | (ver manifest.json) |
| data/processed/cliffs_delta_comparison.csv | Comparación X7 vs R4 vs Mann-Whitney (12 casos) | (ver manifest.json) |
| evidence/logs/cliffs_comparison_output.txt | Resumen de la comparación | (ver manifest.json) |
| evidence/logs/validator_on_X7_output.txt | Validador sobre agents/X7 → OK | (ver manifest.json) |
| scripts/r4_cliffs_delta.py | Implementación independiente de R4 | (ver manifest.json) |
| reviews/R4-on-X7-v2.md | Re-revisión del ciclo 2: APROBADO (cierre de M-1/M-2/m-1/m-2/m-3) | (ver manifest.json) |
| evidence/logs/pytest_rereview_run1.txt / run2 | pytest de X7 v1.1: 23 passed ×2, determinismo | (ver manifest.json) |
| evidence/logs/rereview_probe_figRQ4.txt | Sonda independiente: axvline E5 en el instante del evento (7,3 s) | (ver manifest.json) |
| evidence/logs/rereview_hash_verification.txt | Firma del plan INTACTA + manifest X7 v1.1 (15/15) | (ver manifest.json) |
| evidence/logs/validator_on_X7_rereview.txt | Validador sobre agents/X7 v1.1 → OK | (ver manifest.json) |

## 7. Desviaciones y limitaciones

- No existe el testbed: no se pudo comprobar ningún resultado de medición ni el comportamiento de X4 frente al contrato.
- La verificación externa de Dunn (scikit-posthocs) sigue PENDIENTE por diseño de la fase (paquete ausente, declarado explícitamente por X7 y confirmado por R4).
- La instantánea de `shared/decisions.md` con el hash registrado por X7 (72d52f03…) no es reconstruible: el archivo creció (00:05Z–00:06Z) después del registro; el contenido que X7 usa (D-001) está intacto en la versión actual.
- La re-implementación cubrió solo `cliffs_delta` (el encargo pedía una función crítica); bootstrap_ci, kruskal_dunn y fit_curve se verificaron por lectura y por sus propios tests.
- R4 no tuvo acceso web para verificar Romano et al. (2006); X7 lo declara NO VERIFICADO y fija la escala como decisión del plan, que es lo exigible en pre-registro.

## 8. Afirmaciones y referencias

claims.csv: C-R4-001…C-R4-016 (ciclo 1: 001–010; ciclo 2, cierre de v1.1: 011–016; tipos: fact ×7, measurement ×3, inference ×6; todas verified). references.bib: copias congeladas locales (plan v1, plan v2, decisions.md, versions.lock.yaml) y el registro estándar de SciPy; ninguna fuente externa presentada como verificada.

## 9. Estado y siguientes pasos

Estado: **SUBMITTED** (v1.1: ciclo 1 APROBADO CON CAMBIOS; ciclo 2 de re-verificación: **APROBADO**, sin mayores abiertos). Los 5 hallazgos del ciclo 1 quedaron CERRADOS y verificados por reproducción (23 passed, sonda independiente, firma del plan intacta). Siguientes pasos: (1) M0 registra el hash del plan en decisions.md en la puerta G3; (2) observaciones residuales o-1 (formato de bitácora para `install_steps`) y o-2 (description cosmética en manifest de X7) quedan anotadas para la fase con testbed, sin exigir ciclo nuevo; (3) con datos reales, R4 re-revisará el análisis, la sensibilidad con/sin descartes y la re-verificación de Dunn contra scikit-posthocs (PENDIENTE).

## 10. Reproducción

```bash
cd /home/z/my-project/download/workspace/agents/R4
# firma del plan y manifest de X7 (script propio):
python3 scripts/r4_verify_hashes.py                 # COINCIDE: True; 14/14 OK
# tests de X7 en directorio limpio (copia fiel en scripts/):
python3 -m pytest scripts/test_stats.py -v          # 20 passed
python3 -m pytest scripts/test_stats.py -v          # reejecutar: salida idéntica salvo duración
# re-implementación independiente vs X7 vs Mann-Whitney:
python3 scripts/r4_compare_cliffs.py                # 12/12 match (tol 1e-12)
# validador del plan v2 sobre la entrega revisada:
python3 -I ../shared/tools/validate_agent_dir.py ../X7   # OK
# validador sobre el propio directorio de R4:
python3 -I ../shared/tools/validate_agent_dir.py .       # OK
```
