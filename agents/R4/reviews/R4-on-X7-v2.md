# Re-revisión R4-on-X7-v2 · Re-verificación puntual de X7 v1.1

**Fecha:** 2026-12-11 (UTC) · **Revisor:** R4 · **Alcance (regla 7 del plan v2):** SOLO lo cambiado desde R4-on-X7-v1 (M-1, M-2, m-1, m-2, m-3) más una muestra de regresión (firma del plan, manifest, validador, pytest completo). La revisión base sigue en `R4-on-X7-v1.md` (APROBADO CON CAMBIOS).

## Veredicto final: **APROBADO**

Las 5 correcciones fueron aplicadas y verificadas por reproducción. Sin hallazgos bloqueantes ni mayores abiertos. Quedan 2 observaciones menores residuales, ninguna de las cuales exige un nuevo ciclo de X7 antes de G3 (se anotan para la fase con datos).

## Versión y hashes de lo revisado (v1.1)

| Archivo | sha256 (recalculado por R4) | Cambio vs ciclo 1 |
| --- | --- | --- |
| **analysis_plan.md** | firma línea 1 = `e6032657c8fab48215fb29a6e98a99eca68e4ffd85b47d0feb6e92168bab2f83` (recalculada: idéntica) · archivo completo `164eb9fc40dfaacc5fd48a864fe4c54a28030b599c3a25b26834968d80da3ebd` | **INTACTO** |
| schema_expected.md | 5c21f83ac5ea3992… (7790 bytes) | M-1 |
| scripts/figures.py | c2e344c2eaa4f23d… (11113 bytes) | M-2, m-3 |
| scripts/test_stats.py | b0807dae3027104e… (14676 bytes) | +3 tests (M-2, m-3) |
| scripts/stats.py | 1b6b4b711db58e16… (14769 bytes) | m-1 (docstring) |
| evidence/logs/pytest_output.txt | 712845aec6fc3297… | regenerada: 23 passed |
| evidence/logs/skpost_check.txt | (ver inputs.json de R4) | m-1 |
| inputs.json, manifest.json, STATUS.json, commands.log, claims.csv, report.md | hashes reales en `agents/R4/inputs.json` | m-2 y control |

## Comprobaciones

| # | Comprobación | Resultado | Evidencia |
| --- | --- | --- | --- |
| 1 | **M-1 · 4 métricas secundarias definidas en la tabla 4** con nombre, escenario, unidad, fuente y definición exacta: `install_steps` (E0, entero, `source=logs`: comandos de la bitácora desde inicio hasta «listo»), `install_success` (E0, 0/1, con consecuencia declarada: 0 ⇒ corrida `crashed`/`discarded` según §5), `pkts_lost_reconverge` (E4, entero, `source=ping`: ventana entre inducción y reconvergencia; distinguida explícitamente de `pkts_lost` de E5), `log_errors_warning/error/critical` (E7, niveles CERRADOS, fila con 0 obligatoria) | **CUMPLE** | `schema_expected.md` tabla 4 + definiciones v1.1 |
| 2 | **M-1 · Operatividad para X6 sin ambigüedad:** regla de validación nº 6 añadida (escenario de cada métrica, dominio 0/1, niveles cerrados, fila-0 obligatoria) + convención global actualizada (conteos y binarios sin sufijo, enteros) | **CUMPLE** (con observación o-1) | `schema_expected.md` |
| 3 | **M-2 · fig_RQ4_resilience:** usa `event_metrics` (`metric='t_restore_ms'`), fusiona con corridas E5 por FK, falla con ValueError claro si no hay FK válida, y dibuja `ax.axvline(value/1000)` — el instante del evento, coloreado por controlador; **no queda ningún `axvline(run_id)`** | **CUMPLE** | `figures.py` §fig_RQ4 (v1.1) |
| 4 | **M-2 · Sonda independiente de R4** (datos sintéticos propios, t_restore=7300 ms): axvline en x=7.3 s exacto; sin marcas simbólicas | **CUMPLE** | `evidence/logs/rereview_probe_figRQ4.txt` |
| 5 | **M-2 · Tests nuevos:** 3 tests añadidos y presentes en la colección (`test_fig_RQ4_event_marks_at_event_instant` — coloca 2,5 s y 4,1 s exactos contra líneas del canvas, y prohíbe coordenadas simbólicas; `test_fig_RQ4_event_marks_reject_bad_fk`; `test_fig_RQ1_covers_both_modes_synthetic` — m-3) | **CUMPLE** | `evidence/logs/pytest_rereview_run1.txt` |
| 6 | **pytest completo reejecutado por R4 (2 corridas):** **23 passed** ×2, hash normalizado idéntico (`07d1531d…`) → determinismo mantenido | **CUMPLE** | `pytest_rereview_run{1,2}.txt` |
| 7 | **Confirmación crítica · analysis_plan.md INTACTO:** firma recalculada por R4 (contenido excl. línea 1) = `e6032657…b2f83`, idéntica a la verificada en el ciclo 1; hash completo sin cambio (`164eb9fc…`) → **ninguna enmienda encubierta** | **CUMPLE** | `evidence/logs/rereview_hash_verification.txt` |
| 8 | **m-1:** comprobación de scikit-posthocs repetida con el import correcto (`scikit_posthocs`) y con `skpost`, salida archivada en `evidence/logs/skpost_check.txt` (ambos ModuleNotFoundError); docstring de stats.py corregido | **CUMPLE** | `skpost_check.txt`, `stats.py` |
| 9 | **m-2:** inputs.json de X7 registra el hash ACTUAL de decisions.md (`26aa5b01…`, verificado por R4 contra el archivo en disco) | **CUMPLE** | `agents/X7/inputs.json` |
| 10 | **m-3:** fixture `_synthetic_frames` alterna `latency`/`saturation`; test exige 2 paneles con títulos correctos | **CUMPLE** | `test_stats.py`, `pytest_rereview_run1.txt` |
| 11 | **Regresión · validador del plan v2 sobre agents/X7 v1.1:** OK | **CUMPLE** | `evidence/logs/validator_on_X7_rereview.txt` |
| 12 | **Regresión · manifest de X7 v1.1 recalculado íntegro por R4:** 15/15 entradas OK (incluida la nueva `skpost_check.txt`), inventario completo sin huecos; claims C-X7-011…015 añadidas y coherentes; STATUS v1.1 coherente («sin tocar analysis_plan.md» — cierto) | **CUMPLE** | `evidence/logs/rereview_hash_verification.txt` |

## Hallazgos residuales (menores, anotados — no exigen ciclo nuevo)

- **o-1 (menor):** la definición de `install_steps` («nº de comandos registrados en la bitácora») depende de la convención de la bitácora que X6 adopte (qué cuenta como comando). Suficiente para el contrato actual; conviene que X6/arnés fije el formato de la bitácora (una línea por comando) antes de la campaña, o la cifra no será comparable entre controladores.
- **o-2 (menor, cosmético):** en `manifest.json` de X7, la `description` de `evidence/logs/pytest_output.txt` sigue diciendo «Salida de pytest: 20 passed» aunque la evidencia archivada es la de 23 passed (v1.1). El hash es correcto; solo el texto está desactualizado.

## Lo que R4 NO pudo comprobar

1. Que X4/X6 produzcan las 4 métricas nuevas sin fricción en el testbed real (no existe todavía; por eso o-1 queda anotado).
2. La verificación externa de Dunn contra scikit-posthocs (sigue PENDIENTE por diseño, sin cambio respecto al ciclo 1).
3. Resultados numéricos de controladores (no hay datos, D-001).
