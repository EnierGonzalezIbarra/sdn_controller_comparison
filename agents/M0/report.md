# Informe M0: Fase 0 y Fase 1 del protocolo multiagente

## 1. Resumen

M0 ejecutó la Fase 0 completa (espacio de trabajo, planes v1/v2 congelados con SHA-256, validador instalado, herramientas verificadas, tareas de Fase 1 escritas) y el bucle de despacho de la Fase 1: X1 (literatura) y X2 (auditoría de proyectos) ejecutaron en paralelo, entregaron en SUBMITTED, pasaron el validador, fueron revisados por R1 en dos ciclos (APROBADO CON CAMBIOS → correcciones → **APROBADO**) y quedaron en APPROVED. M0 publicó `shared/versions.lock.yaml` y cruzó la puerta **G1**. Resultado científico clave: la brecha se mantiene (ningún estudio cubre los seis controladores) y el plan v1 queda actualizado en dos puntos (os-ken 5.0.0 sin eventlet en release; TFS v8.0.0 confirmada en GitLab). Las fases de medición (F2–F4) quedan BLOQUEADAS por entorno (D-001): este sandbox no tiene docker, Mininet, OVS ni tshark.

## 2. Objetivo y alcance

Encargo del supervisor humano: «Sigue el plan multiagente» (plan v2), con el plan de investigación (v1) como fuente de verdad científica. Alcance de esta sesión: Fase 0 completa, Fase 1 completa con su revisión, evaluación de las puertas G0 y G1, y especificación de condiciones para la Fase 2. Quedó fuera: X3–X6 (medición, requiere testbed), X7 análisis con datos, X8 escaneos (syft/grype no instalados), X9 rúbrica (puede ejecutarse aquí como siguiente paso), X10–X11 (dependen de datos).

## 3. Entradas

| Origen | Archivo | sha256 |
| --- | --- | --- |
| Supervisor humano | upload/Plan de investigación…md (→ shared/plan_v1.md) | b3fd67f102a94efe1ca8cd1a74083b988adad8be7a99ab33c265253299ec8b71 |
| Supervisor humano | upload/Plan multiagente…md (→ shared/plan_v2.md) | 7b2c10922eb39be5940e566a65c3dfba2a0b465b369be38404ea92439c77cdee |
| M0 | tasks/X1.md | faf7bb301c25ab11581727593a032513897e32ca89398f5bd59739d1e049a052 |
| M0 | tasks/X2.md | 12b395f7307a112cfe6129fb009b9f3c62079446381d71b00b58591b371839c5 |
| X1 v1.1, X2 v1.1, R1 | report.md de cada agente | ver reviews/ e inputs.json de R1 |

## 4. Método

1. **Fase 0:** creación de `workspace/` con la estructura del plan v2 sección 4; copia y congelación de los planes con SHA-256; instalación de `shared/tools/validate_agent_dir.py` (el script del plan v2); verificación de herramientas (Python 3.12.16, git 2.47.3, pandas/scipy/matplotlib/psutil; docker/Mininet/OVS/tshark ausentes); escritura de `tasks/X1.md` y `tasks/X2.md` con el prompt base.
2. **Despacho:** X1 y X2 en paralelo (no usan hardware, no compiten por `hw.lease`). Dos fallos de infraestructura del gateway al lanzar agentes (no de los agentes) se registraron y se reintentaron conforme al presupuesto de reintentos.
3. **Validación:** al llegar cada entrega a SUBMITTED, M0 ejecutó el validador (OK en X1, X2 y R1) y cambió el estado a IN_REVIEW.
4. **Revisión:** R1 (independiente, recibió solo las versiones con hash) revisó X1 y X2 con método «reproduce, no confíes»: 25/25 referencias re-descargadas, ~25 fuentes primarias re-abiertas, bus factor recalculado con código propio. Ciclo 1: APROBADO CON CAMBIOS (4 mayores). Ciclo 2: correcciones aplicadas por X1/X2 y re-verificadas por R1 → **APROBADO** ambos.
5. **Cierre de fase:** publicación de `shared/versions.lock.yaml` desde la propuesta aprobada de X2; estados a APPROVED (D-004); registro de G0 y G1 cruzadas en `decisions.md`.

## 5. Resultados

- **Puerta G0: CRUZADA** (planes congelados, herramientas verificadas, tareas escritas).
- **Puerta G1: CRUZADA** (versions.lock.yaml aprobado; matriz de trabajos relacionados y auditoría aprobadas por R1).
- **X1 (APPROVED):** 25 referencias verificadas (9 semillas + 16 añadidas), 24 estudios en `related_work_matrix.csv`, 16 consultas reproducibles en `search_log.csv`, figura reproducible. **Brecha respaldada:** ningún estudio encontrado cubre los seis controladores (C-X1-031); os-ken: 0 resultados en las búsquedas dirigidas; TFS solo en literatura del consorcio.
- **X2 (APPROVED):** auditoría de 6 proyectos con evidencia cruda; congelación publicada. Resumen: Ryu 4.34 (sin commits desde 2022-06-09, bus factor n/a); os-ken **5.0.0** (18-nov-2026, eventlet eliminado en release, bus factor 2); Faucet 1.10.12 (activo, bus factor 1); ONOS 2.7.0 (sin commits desde 2022-08-23); ODL Chromium (activo, 3.352 commits/12m en 6 mirrors, bus factor 1); TFS **v8.0.0** (tag confirmado en GitLab, 1.111 commits/12m, bus factor 1). Dos datos NO VERIFICADO declarados (Java de ONOS; SPDX agregado de ODL).
- **Actualizaciones al plan v1 registradas:** os-ken 5.0.0 supera la 4.2.2 y la eliminación de eventlet ya está en release (afecta a X5-OK: si H1 exige eventlet, fijar 4.2.2 como comparación secundaria); TFS R8 ya tiene tag (ya no solo «anunciada»).
- **Desviaciones operativas:** D-001 (fases de medición bloqueadas por entorno), D-002 (hw.lease vacío), D-003 (flujo versions.lock), D-004 (transiciones de estado por M0).

## 6. Evidencia

| Ruta | Qué demuestra | sha256 |
| --- | --- | --- |
| shared/plan_v1.md, plan_v2.md | Fuente de verdad congelada | b3fd67f1… / 7b2c1092… |
| shared/versions.lock.yaml | Congelación aprobada y publicada | 460135f3c8edafd1e094e25afb4b1befde710ac62b5b0e81b2ac06dd52a4f537 |
| agents/X1/STATUS.json, X2/STATUS.json | APPROVED (M0, 2026-12-10T23:12:42Z) | en manifest.json de cada agente |
| agents/R1/reviews/R1-on-X1-v2.md, R1-on-X2-v2.md | Veredictos finales APROBADO | en agents/R1/manifest.json |
| agents/R1/reviews/R1-on-X1-v1.md, R1-on-X2-v1.md | Ciclo 1: APROBADO CON CAMBIOS con hallazgos | en agents/R1/manifest.json |
| agents/*/evidence/logs/validator_output.txt | Validador OK por agente | por agente |

## 7. Desviaciones y limitaciones

1. **Entorno sin testbed (D-001):** esta sesión no puede ejecutar X3–X6 ni los escaneos de X8 (syft/grype ausentes). No es un fallo del banco de pruebas: es una condición del entorno, documentada para que la Fase 2 arranque en la máquina del testbed real.
2. **Fallos de infraestructura:** 3 timeouts del gateway al despachar subagentes (2 en X2, 1 en R1), resueltos con reintentos dentro del presupuesto. No afectaron a los datos.
3. **Cupo anónimo de api.github.com** (60 req/h por IP) se agotó dos veces durante X2 y R1; los datos se recuperaron con fuentes primarias equivalentes (feed Atom, git ls-remote, PyPI, Maven, GitLab), quedando declarado en los informes.
4. **Hallazgos menores residuales** de R1 (R-1, R-2 sobre conteos de evidencia de TFS y fusión por nombre de Katsikas): anotados, no bloquean; pendiente de una pasada menor antes de G5.

## 8. Afirmaciones y referencias

Afirmaciones de esta sesión en `claims.csv` (C-M0-001…C-M0-006). Fuentes: los informes aprobados de X1 y X2 y sus evidencias (agents/X1/, agents/X2/, agents/R1/); los planes congelados; las revisiones de R1. Ninguna afirmación de esta sesión descansa en fuente de nivel 4.

## 9. Estado y siguientes pasos

Estado: **Fase 0 y Fase 1 completadas (G0, G1 cruzadas); Fase 2 documental completada y aprobada.** En la Fase 2 documental: X7 entregó y firmó el pre-registro estadístico (`analysis_plan.md`, firma sha256 e6032657…b2f83, intacta tras revisión R4), X8 cubrió la parte documental de H/I (74 CVEs con criterio pre-escrito, TLS/NBI documental, checklist de operabilidad; SBOM/grype y prueba funcional TLS pendientes del testbed), y la rúbrica de desarrollabilidad quedó APROBADA por R3 (v1.1), liberando a X9a/X9b. Todos los agentes (X1, X2, X7, X8, R1, R3, R4, R5) terminan en APPROVED. Siguientes pasos: (1) en el testbed real (docker + Mininet + OVS + tshark): X3 y X4 → puerta G2, luego X5-\* → G3 (decisión humana, con el pre-registro ya firme); (2) requisito o-1 de R4 heredado a X5/X6: fijar el formato «una línea por comando» de la bitácora de instalación antes de la campaña; (3) X9a/X9b y X10–X11 tras las campañas.

## 10. Reproducción

```bash
cd /home/z/my-project/download/workspace
# 1. Verificar congelación de planes y de la rúbrica
sha256sum shared/plan_v1.md shared/plan_v2.md shared/versions.lock.yaml shared/rubric.md
# 2. Verificar la firma del plan de análisis pre-registrado (debe coincidir con decisions.md)
tail -n +2 agents/X7/analysis_plan.md | sha256sum
# 3. Validar cada agente (esperar "OK" y exit 0)
for a in X1 X2 X7 X8 R1 R3 R4 R5 M0; do python3 -I shared/tools/validate_agent_dir.py agents/$a; done
# 4. Reproducir tests del pre-registro estadístico
python3 -m pytest agents/X7/scripts/test_stats.py -v
# 5. Regenerar figuras aprobadas
python3 agents/X1/scripts/plot_studies_by_year.py
python3 agents/X2/scripts/plot_commits.py   # modo --cache para evitar la API
# 6. Recalcular auditoría sin red (reutiliza evidencia cruda)
python3 agents/X2/scripts/audit.py --cache
```
