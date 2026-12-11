# Revisión R4-on-X7-v1 · Pre-registro del análisis estadístico (sin datos)

**Fecha:** 2026-12-11 (UTC) · **Revisor:** R4 (Datos y estadística) · **Revisado:** entrega de X7 en `agents/X7/`, fase PRE-REGISTRO (campañas X6 bloqueadas, `shared/decisions.md` D-001).

## Veredicto: **APROBADO CON CAMBIOS**

Sin hallazgos bloqueantes. Dos hallazgos mayores (contrato de esquema incompleto frente a analysis_plan §1; rama de fig_RQ4 que no sitúa las marcas E5 en el instante del evento) y tres menores. Ninguno invalida el pre-registro ni sus umbrales; los mayores deben corregirse antes de que M0 entregue `schema_expected.md` a X4 (puerta G3).

## Versión y hashes de lo revisado

Regla de fijación: la revisión cubre el estado de `agents/X7/` con los SHA-256 siguientes (recalculados por R4; si algún archivo cambia después, esta revisión caduca para ese archivo).

| Archivo | sha256 |
| --- | --- |
| analysis_plan.md | 164eb9fc40dfaacc5fd48a864fe4c54a28030b599c3a25b26834968d80da3ebd (completo) · firma línea 1 e6032657c8fab48215fb29a6e98a99eca68e4ffd85b47d0feb6e92168bab2f83 (contenido excl. línea 1) |
| schema_expected.md | dec7ad58e4ed078e1a0887c7c165c40d576e97ed171340614eb5b6af420b8537 |
| scripts/stats.py | 84712c7a44a20903196463fd1542cc88f45c03d911bea9e6e416506babf0bc5f |
| scripts/figures.py | d3bc215a56ded47926a3d4b869f75dc56f603a2dcffa117955188a98b3e178a1 |
| scripts/test_stats.py | 06f94f6255c8280e15533a17c60cbf44daba472a0ec60e1a613873b37e3820b1 |
| scripts/requirements.txt | 2e53da2f03ba0dcf8c8baf3cad1f99f59310dce66c3c36cab784e5f93e23491f |
| scripts/build_manifest.py | dac4728052bb17ef36a1678bbe247516a22675299f416f2a133a9536c44bead2 |
| report.md | 913376d1adb31c56f59bee407bae81c0f7d971fabe9ff23cf6bcac5953ae41ce |
| claims.csv / references.bib / inputs.json / manifest.json / STATUS.json / commands.log | ver `agents/R4/inputs.json` (todos los hashes recalculados) |
| evidence/logs/pytest_output.txt | fd5d311ca0f849ab74893b1b1fe27220a1cd78a9fce4b023d9b53eb17e61b3d9 |

## Comprobaciones (cumple / no cumple / no comprobable)

| # | Comprobación | Resultado | Evidencia |
| --- | --- | --- | --- |
| 1 | **Firma del plan:** SHA-256 del contenido excluyendo línea 1 = `e6032657…b2f83`, recalculado por R4 con script propio → **coincide** | CUMPLE | `evidence/logs/hash_verification.txt` |
| 2 | **Tests de X7 reejecutados por R4 en directorio limpio:** 20 passed, 3 corridas; salidas idénticas byte a byte salvo la línea de duración de pytest (`3.42s`/`3.63s`), hash normalizado `dca34eed…` en las 3 | CUMPLE | `evidence/logs/pytest_run{1,2,3}.txt` |
| 3 | **Re-implementación independiente de `cliffs_delta` (R4)** y comparación con la de X7 en 12 casos sintéticos de semilla fija: 12/12 idénticos (|Δ| = 0 ≤ tol 1e-12) y 12/12 contra una tercera referencia independiente (identidad Mann-Whitney `δ = 2U/(n_x·n_y) − 1`) | CUMPLE | `data/processed/cliffs_delta_comparison.csv`, `evidence/logs/cliffs_comparison_output.txt` |
| 4 | **Criterios H1–H4 operativamente EXACTOS:** regla con umbrales numéricos (α=0,05, |δ| 0,147/0,33/0,474), casos de apoyada/no apoyada/no concluyente exhaustivos por negación de las condiciones; regla común de n<10 degrada a NO CONCLUYENTE | CUMPLE | análisis de `analysis_plan.md` §4 |
| 5 | **Cada hipótesis del plan v1 (H1–H4) tiene veredicto de tres vías** y los umbrales se fijan antes de ver datos (pre-registro con hash), con el mismo α y la misma corrección (Holm por familia) y el mismo método de IC (bootstrap percentil, B=10 000) en todo el documento | CUMPLE | `analysis_plan.md` §0, §2, §4, §7 |
| 6 | **Matriz de aplicabilidad:** el plan respeta la del plan v1: TFS solo en E0, E1, E3 (servicio), E5, E8; sin filas tfs+E2/E4/E6/E7; `schema_expected.md` lo codifica como validación («NO debe haber filas tfs+E2») | CUMPLE | plan v1 §«Aplicabilidad»; `schema_expected.md` |
| 7 | **Esquema esperado vs E0–E8 e instrumentación** (tshark en canal OF con emparejamiento por xid, psutil a 1 Hz con tolerancia de huecos): métricas PRINCIPALES de E0–E8 todas cubiertas con unidades y validaciones | CUMPLE (principal) | `schema_expected.md` |
| 8 | **Cobertura de métricas SECUNDARIAS declaradas en analysis_plan §1** en el contrato: faltan nombres de métrica para E0 (nº pasos de instalación; éxito/fracaso binario), E4 (paquetes perdidos en reconvergencia) y E7 (nº errores en logs) | **NO CUMPLE → M-1** | análisis cruzado §1 vs tablas 1–4 |
| 9 | **Determinismo de las funciones:** semillas derivadas de `sha256("20261210:"+test_id)` tal como declara el plan; test de determinismo exacto en pytest | CUMPLE | `scripts/stats.py::derive_seed`, `test_stats.py::test_bootstrap_ci_deterministic` |
| 10 | **manifest.json de X7 íntegro:** 14/14 entradas con SHA-256 y bytes recalculados por R4 sin discrepancias; inventario completo (nada fuera del manifest) | CUMPLE | `evidence/logs/hash_verification.txt` |
| 11 | **claims.csv de X7:** 10 afirmaciones, todas con `evidence_path` existente y coherentes con la evidencia; ninguna cifra de controladores | CUMPLE | revisión directa |
| 12 | **STATUS.json coherente:** SUBMITTED con alcance «pre-registro completo; análisis pendiente de datos» — coincide con el encargo y D-001 | CUMPLE | `STATUS.json` |
| 13 | **Validador del plan v2 sobre agents/X7 reejecutado por R4:** OK | CUMPLE | `evidence/logs/validator_on_X7_output.txt` |
| 14 | **scikit-posthocs:** ausencia declarada de forma EXPLÍCITA (docstring del módulo, plan §0/§2, C-X7-004, requirements.txt comentado); verificación externa marcada PENDIENTE, no resuelta a mano | CUMPLE | revisión directa |
| 15 | **Registro de la ausencia de scikit-posthocs:** la evidencia usó `import skpost` (nombre de import equivocado; el correcto es `scikit_posthocs`). La conclusión es correcta (R4 verificó ambos nombres: no instalado), pero el comando registrado no prueba el nombre correcto | PARCIAL → m-1 | `commands.log` línea 3 |
| 16 | **fig_RQ4_resilience con `event_metrics`:** valida el parámetro pero no lo usa; dibuja `axvline(row["run_id"])` (cadena, no el instante relativo del reinicio); rama sin cobertura de test (el test pasa `event_metrics=None`); contradice lo declarado en plan §6 («marcas… en su instante relativo») | **NO CUMPLE → M-2** | `scripts/figures.py` líneas 158–164; sonda reproducida por R4 |
| 17 | **Evidencia pytest de X7 vs. corrida de R4:** mismos 20 tests y mismo orden, mismo resultado | CUMPLE | comparación en `report.md` §5 |
| 18 | **Hash de `shared/decisions.md` en inputs.json de X7** (72d52f03…) vs. archivo actual (26aa5b01…): el archivo creció (entradas 00:05Z–00:06Z) después de que X7 lo registrara; la instantánea exacta de X7 no es reconstruible | NO COMPROBABLE → m-2 | `evidence/logs/hash_verification.txt` |

## Hallazgos

### Mayores

- **M-1 · Contrato de esquema incompleto frente a analysis_plan §1** (`agents/X7/schema_expected.md`, tablas 1–4). analysis_plan §1 declara como métricas secundarias: E0 «nº de pasos de instalación» y «éxito/fracaso de instalación (binario)», E4 «paquetes perdidos durante la reconvergencia», E7 «nº de errores en logs» (y «RSS final − RSS inicial», esta derivable de la tabla 2). La tabla 4 no define `metric` para ellas (solo hay `t_reconverge_ms` en E4; nada para pasos de instalación ni errores de log) y la tabla 1 no tiene campo para el binario de instalación. Si X4 no las registra, §1 no podrá reportarse completo y habría que negociar a posteriori (riesgo de enmienda de esquema con datos ya tomados). **Corrección pedida:** añadir nombres de métrica/campos para esas cuatro cifras (o declarar en el propio esquema que se derivan de `logs`/`param_extra` con formato exacto) ANTES de que M0 entregue el contrato a X4.
- **M-2 · `fig_RQ4_resilience` no sitúa las marcas E5 en el instante del evento** (`agents/X7/scripts/figures.py`, líneas ~158–164). La función valida `event_metrics` y luego no lo usa; dibuja `ax.axvline(row["run_id"])` — el run_id (cadena) como coordenada x — y no el instante relativo del reinicio ni la recuperación, como exige analysis_plan §6. La rama no está testeada (el test pasa `event_metrics=None`). R4 reprodujo la ejecución: renderiza pero sin significado posicional. **Corrección pedida:** usar los valores de `event_metrics` (p. ej. `t_restore_ms` mapeado al tiempo relativo de la corrida E5 análoga) y añadir un test de la rama.

### Menores

- **m-1 · Registro de verificación de scikit-posthocs con import incorrecto** (`agents/X7/commands.log` línea 3; docstring de `stats.py` «import skpost»). El nombre correcto es `scikit_posthocs`. La conclusión no cambia (R4 verificó ambos: no instalado); corregir la línea del docstring/comando o repetir la comprobación con el import correcto y archivar la salida.
- **m-2 · Hash desactualizado de `decisions.md` en inputs.json de X7.** El archivo fue ampliado (00:05Z–00:06Z, rúbrica v1.1 y despacho de revisiones) tras el registro de X7; la instantánea no es reconstruible. El contenido que X7 usa (D-001) está presente e intacto en la versión actual. Informativo; no exige corrección de X7.
- **m-3 · Datos sintéticos de figuras solo cubren `param_mode="latency"`** (`_synthetic_frames`): el panel de saturación de fig_RQ1 nunca se ejercita en los tests. Añadir corridas con `saturation` al fixture.

### No bloqueantes (constataciones positivas)

- La escala del delta de Cliff se declara como DECISIÓN DEL PLAN con la atribución a Romano et al. (2006) marcada NO VERIFICADO — exactamente lo que exige el encargo (nada de convenciones no verificables presentadas como cita).
- La regla «p_Holm ≥ 0,05 ≠ iguales» y la exigencia de tamaños de efecto para refutar igualdad están bien planteadas (§2 y §4 son consistentes entre sí).

## Lo que R4 NO pudo comprobar

1. **Verificación externa de Dunn contra scikit-posthocs:** el paquete no está instalado en este entorno (verificado por R4 con ambos nombres de import); X7 lo declara PENDIENTE. Queda para el testbed real.
2. **La atribución de la escala de Cliff a Romano et al. (2006):** declarada NO VERIFICADO por X7; R4 tampoco tuvo acceso a la fuente en esta fase.
3. **Todo resultado numérico de controladores:** no existen datos (X6 bloqueadas, D-001); ninguna cifra del análisis final fue verificable.
4. **La instantánea de `decisions.md` con el hash que X7 registró** (72d52f03…): el archivo mutó después; no reconstruible (ver m-2).
5. **Re-implementación completa de bootstrap_ci, kruskal_dunn y fit_curve:** el encargo de R4 pedía UNA función crítica; se re-implementó `cliffs_delta` con una vía algorítmica distinta (búsqueda binaria) más una referencia matemática independiente (Mann-Whitney). El resto del esqueleto se verificó solo por sus propios tests y lectura.
6. **El comportamiento del arnés X4 real** frente al contrato (no existe todavía).
