# Informe X7: Análisis estadístico y figuras — FASE PRE-REGISTRO (sin datos)

## 1. Resumen

Se redactó y firmó con hash el pre-registro del análisis (`analysis_plan.md`, sha256 del contenido excl. línea 1: `e6032657c8fab48215fb29a6e98a99eca68e4ffd85b47d0feb6e92168bab2f83`), que fija ANTES de ver datos: métricas y resúmenes por escenario E0–E8 (mediana, IQR, p95/p99 con IC bootstrap 95 %, B=10 000, semilla global 20261210), comparaciones Kruskal-Wallis + Dunn con Holm + delta de Cliff con umbrales declarados como decisión del plan, ajuste de curvas por AIC para E1/E3, reglas operativas EXACTAS de veredicto para H1–H4, reglas de descarte y sensibilidad, y una figura por RQ. Además se entregó el contrato de esquema (`schema_expected.md`), el esqueleto de scripts (`stats.py`, `figures.py`) y 20 tests de pytest en verde. Estado: SUBMITTED; alcance «pre-registro completo; análisis pendiente de datos» (X6 bloqueadas, D-001). No se calculó ningún resultado de controladores.

## 2. Objetivo y alcance

Encargo (tasks/X7.md): producir el documento de pre-registro exigido por el plan v2 («Antes de ver los datos finales escribe y firma con hash analysis_plan.md») y el esqueleto de código, sin datos (campañas X6 bloqueadas por entorno, `shared/decisions.md` D-001). Incluido: analysis_plan.md firmado, schema_expected.md, scripts + tests en verde, archivos de control. Fuera de alcance (registrado, no decidido por X7): ejecutar el análisis con datos, generar figuras con datos reales, instalar scikit-posthocs, y cualquier decisión sobre el testbed.

## 3. Entradas

| Origen | Archivo | sha256 |
| --- | --- | --- |
| M0 | tasks/X7.md | eee644a9cd418fe00ad73043db6fba0d2b8bdaa380e0e9a70c6f7c57bb11b677 |
| M0 | shared/plan_v1.md | b3fd67f102a94efe1ca8cd1a74083b988adad8be7a99ab33c265253299ec8b71 |
| M0 | shared/plan_v2.md | 7b2c10922eb39be5940e566a65c3dfba2a0b465b369be38404ea92439c77cdee |
| X2/M0 | shared/versions.lock.yaml | 460135f3c8edafd1e094e25afb4b1befde710ac62b5b0e81b2ac06dd52a4f537 |
| M0 | shared/decisions.md | 72d52f03e7209d8d6dcebc1d151bf0e6d2eb97913277729437eeddb3ae45cbc6 |

Ningún directorio de otro agente se modificó (regla 1 del plan v2).

## 4. Método

1. Lectura del encargo, del protocolo estadístico del plan v1, de las reglas §3–4 del plan v2 y de las versiones congeladas; confirmación de D-001 (sin datos).
2. Redacción de `analysis_plan.md` con los 7 apartados exigidos; decisión explícita de que toda convención no verificable (escala del delta de Cliff) se declara como decisión del plan (C-X7-005), sin atribución externa.
3. `schema_expected.md`: cuatro tablas (runs, resource_samples a 1 Hz psutil, of_events de tshark, scenario_metrics) con unidades y validaciones; latencia derivada por X7 desde tshark por xid (una sola fuente de verdad).
4. `scripts/stats.py`: bootstrap por percentiles, Holm propio, Dunn propio (rangos medios con corrección de empates; documentado porque scikit-posthocs NO está instalado, C-X7-004), delta de Cliff por pares vectorizados, ajuste de curvas con AIC y condiciones iniciales fijas.
5. `scripts/test_stats.py` (20 tests, semilla fija) + `figures.py` (3 funciones, backend Agg). Primera corrida: 17 passed / 3 failed; los tres fallos eran errores de los propios tests (signo del delta, frontera mal construida, límite de bits de la semilla), no de las funciones; se corrigieron y re-ejecutó: 20 passed.

## 5. Resultados

- **Firma del plan:** sha256 (contenido excl. línea 1) = `e6032657c8fab48215fb29a6e98a99eca68e4ffd85b47d0feb6e92168bab2f83`, registrado en la línea 1 del propio archivo y aquí (C-X7-002).
- **Criterios H1–H4 fijados (extracto; texto completo en analysis_plan.md §4):**
  - H1 (Ryu≈os-ken con mismo hub): «comparable» = p_Holm ≥ 0,05 o p<0,05 con |δ|<0,147, e IC de δ que incluye 0 o |δ|<0,147, en las 4 métricas primarias (E0 t_listo, E0 RSS reposo, E2 latencia p50, E2 packet-in/s). Apoyada si las 4 son comparables; no apoyada si alguna tiene p<0,05 y |δ|≥0,33 con IC sin 0; no concluyente en caso intermedio.
  - H2 (ONOS/ODL: más coste fijo, mejor escalabilidad): (a) E0 con p<0,05 y |δ|≥0,474 vs ryu y os-ken; (b) exponente potencial de E1/E3 menor (tiempo) o mayor (flow_mod/s) con IC de b no solapados; apoyada solo si (a) y (b) se cumplen para ambos controladores Java.
  - H3 (Faucet arranque en frío): mediana E0 estrictamente menor que cada otro controlador con p<0,05 y |δ|≥0,33 en todas las comparaciones.
  - H4 (TFS): apoyada como hipótesis de diseño si respeta la matriz (sin filas tfs+E2) y aporta ≥20 repeticiones válidas en E3/E8; si se midiera E2 en TFS, regla estadística con p99 y |δ|≥0,33 vs frameworks Python.
- **Tests:** 20 passed, 0 failed (C-X7-003); determinismo verificado semilla-a-semilla.
- **Semillas:** global 20261210; derivación `int.from_bytes(sha256("20261210:"+test_id)[:8],"big")` (64 bits).
- No hay cifras de controladores: no existen datos (C-X7-009).

## 6. Evidencia

| Ruta | Qué demuestra | sha256 |
| --- | --- | --- |
| analysis_plan.md | Pre-registro firmado con umbrales H1–H4 | 164eb9fc40dfaacc5fd48a864fe4c54a28030b599c3a25b26834968d80da3ebd (archivo completo) |
| schema_expected.md | Contrato de esquema X6/X4 | (ver manifest.json) |
| evidence/logs/pytest_output.txt | 20 tests en verde, versiones del entorno | (ver manifest.json) |
| scripts/stats.py, scripts/figures.py, scripts/test_stats.py | Esqueleto determinista y sus tests | (ver manifest.json) |
| evidence/logs/validator_output.txt | Validador del directorio → OK | (ver manifest.json) |

Todos los hashes de cada archivo están en manifest.json.

## 7. Desviaciones y limitaciones

**Nota v1.1 (ciclo de corrección 2, sobre la revisión R4-on-X7-v1, veredicto APROBADO CON CAMBIOS).** Se aplicaron las 5 correcciones pedidas sin tocar `analysis_plan.md` (firma intacta): M-1 → `schema_expected.md` v1.1 añade `install_steps`/`install_success` (E0), `pkts_lost_reconverge` (E4) y `log_errors_warning/error/critical` (E7) con definiciones exactas y regla de validación 6 (C-X7-011); M-2 → `fig_RQ4_resilience` sitúa ahora las marcas E5 en el instante del evento (`t_restore_ms/1000` s desde el arranque de la corrida E5, desde `event_metrics`) con 2 tests nuevos de la rama (C-X7-012); m-1 → verificación de scikit-posthocs repetida con el import correcto `scikit_posthocs` (y `skpost`), salida archivada (C-X7-013); m-2 → hash actual de `decisions.md` en inputs.json (C-X7-014); m-3 → fixture sintética con ambos modos E2 (C-X7-015). Durante el ciclo se detectó y corrigió además un NameError real introducido en la fixture (`r` fuera de alcance en la comprensión), visible en los tests. Detalle de lo NO comprobable según R4 (Dunn externo, convención de Cliff, instantánea antigua de decisions.md) sigue vigente.

**Desviaciones del ciclo v1.0 (histórico, se mantiene):**

- **Sin datos ni resultados:** las campañas X6 están bloqueadas por entorno (D-001); el análisis numérico y las figuras con datos quedan pendientes para la fase con testbed. Es desviación de alcance del proyecto, no de X7.
- **Dunn propio:** scikit-posthocs no instalable aquí; la verificación externa de la implementación propia queda PENDIENTE declarada (C-X7-004, C-X7-010). El test del «ejemplo pequeño publicado» se limita a coherencia interna con scipy, no a un contraste independiente.
- **Convenio del delta de Cliff sin fuente abierta:** sin acceso web en esta fase, los umbrales se declaran como decisión del plan, NO como cita de Romano et al. 2006 (NO VERIFICADO).
- **Descartes:** el criterio de X6/M0 aún no existe; analysis_plan.md §5 fija un mínimo provisional aplicable salvo enmienda.
- La primera corrida de pytest tuvo 3 fallos corregidos (ver §4); la salida archivada es la final.

## 8. Afirmaciones y referencias

- claims.csv: C-X7-001 … C-X7-015 (todas verified; tipos: fact ×4, measurement ×4, inference ×7; C-X7-011…015 documentan el ciclo de corrección v1.1 sobre R4-on-X7-v1).
- references.bib: solo fuentes verificadas localmente (copias congeladas plan v1, plan v2, versions.lock.yaml, decisions.md) y el registro estándar de SciPy (DOI no abierto en esta fase, declarado en el campo note/x-method). Ninguna convención estadística citada como fuente verificada.

## 9. Estado y siguientes pasos

Estado: **SUBMITTED** (parcial por diseño del proyecto: fase pre-registro completa). Siguientes pasos: (1) R4 revisa analysis_plan.md y los umbrales; (2) M0 registra el hash del plan en decisions.md en la puerta G3; (3) cuando el testbed real ejecute X6, X4 entrega datos según schema_expected.md y X7 ejecuta el análisis con scripts/stats.py sin cambiar umbrales (cualquier cambio = enmienda con nuevo hash).

## 10. Reproducción

Desde un entorno limpio con Python 3.12 y las dependencias de scripts/requirements.txt:

```bash
cd agents/X7
python3 -m venv .venv && . .venv/bin/activate
pip install -r scripts/requirements.txt
cd scripts
python3 -m pytest test_stats.py -v          # 20 passed (semillas fijas)
python3 -c "import stats; print(stats.SEED_GLOBAL)"   # 20261210
cd ..
# verificación de la firma del plan:
tail -n +2 analysis_plan.md | sha256sum      # e6032657c8fab48215fb29a6e98a99eca68e4ffd85b47d0feb6e92168bab2f83
# validación del directorio:
python3 -I ../shared/tools/validate_agent_dir.py agents/X7   # OK
```

Nota: la ejecución del análisis con datos reales exige los CSV de X6 en el esquema de schema_expected.md; sin ellos las funciones de figures.py/statistics no producen resultados del estudio.
