# Informe X9a: Evaluación desarrollabilidad A

**Modo: EXPLORATORY** (D-008, D-009). Dimensiones evaluadas: G (desarrollabilidad), rúbrica v1.1.
**Inicio: 2026-12-11T18:23:31Z · Fin: 2026-12-11T18:29:30Z (UTC).**

## 1. Resumen

X9a aplicó la rúbrica `shared/rubric.md` v1.1 a la evidencia disponible de X5 y produjo **16
puntuaciones** (4 criterios × 4 controladores: ryu, os-ken, faucet y opendaylight). ONOS y
TeraFlowSDN **no se puntúan**: X5-onos está `PENDING` sin bitácora de instalación ni humo, y X5-tfs
está `BLOCKED` sin instalación, app ni evidencia de depuración (regla 5 de la rúbrica: no se imputa).
La mediana descriptiva de los cuatro criterios de esta entrega es 2,5 (ryu), 2 (os-ken), 4 (faucet)
y 3 (opendaylight); no es un veredicto de M0 ni un resultado de acuerdo inter-evaluador.
**Declaración de independencia: no consulté `agents/X9b/` ni apliqué criterio personal**; cada nivel
sigue el descriptor de la rúbrica y las dudas se resolvieron hacia el nivel inferior.

## 2. Objetivo y alcance

Objetivo: puntuar C1 (esfuerzo de instalación), C2 (código de la app de referencia), C3
(calidad/vigencia de la documentación oficial) y C4 (facilidad de depuración) con las anclas exactas
1–5 de la rúbrica v1.1, usando únicamente la evidencia de X5: `install_log.md`, `loc.csv`,
`reference_app/`, `tuning_log.md`, `smoke_test_results/README.md` y la documentación citada en los
`references.bib` de X5. Quedan fuera de alcance: la medición de rendimiento, las hipótesis H1–H4,
la campaña X6, el cálculo del kappa (requiere X9b y lo hace M0 tras el acceso cruzado) y cualquier
fuente no incluida en la evidencia de X5 (regla 9/10 del plan v2).

## 3. Entradas

Todas las entradas ajenas se declaran en `inputs.json` con su sha256 calculado por
`agentctl.py input`:

| Procedencia | Archivos principales | Uso en la evaluación |
| --- | --- | --- |
| M0 / `shared` | `shared/rubric.md` v1.1, `shared/decisions.md` (D-006…D-010), `AGENTS.md`, `shared/tools/agentctl.py`, `shared/tools/validate_agent_dir.py` | anclas, reglas, modo EXPLORATORY, formato de control |
| X5-ryu | `install_log.md`, `loc.csv`, `reference_app/simple_switch_13.py`, `configs/ryu.conf`, `tuning_log.md`, `smoke_test_results/README.md`, `report.md`, `references.bib` y 8 salidas en `evidence/` | C1–C4 de ryu |
| X5-osken | `install_log.md`, `loc.csv`, `reference_app/simple_switch_13.py`, `scripts/osken_launch.py`, `smoke_test_results/README.md`, `tuning_log.md`, `report.md`, `references.bib`, `evidence/controller_log.txt`, `evidence/smoke_controller.txt` | C1–C4 de os-ken |
| X5-faucet | `install_log.md`, `loc.csv`, `reference_app/faucet.yaml`, `reference_app/README.md`, `Dockerfile`, `smoke_test_results/README.md`, `tuning_log.md`, `report.md`, `references.bib`, `evidence/pip_pytricia_diagnostico.txt`, `evidence/faucet_startup_log.txt`, `evidence/faucet_check_config.txt`, `evidence/sources/*` | C1–C4 de faucet |
| X5-opendaylight | `install_log.md`, `loc.csv`, `reference_app/README.md`, `reference_app/04-l2switch.xml.template`, `smoke_test_results/README.md`, `tuning_log.md`, `report.md`, `references.bib`, `evidence/karaf_*.log`, `evidence/restconf_nbi_check.txt`, `evidence/sources/*` | C1–C4 de opendaylight |
| X5-onos, X5-tfs | `STATUS.json`, `report.md`, `loc.csv`, `reference_app/activate_apps.sh`, `install_log.md` | comprobación de que no hay evidencia suficiente (sin puntuación) |

El índice de lectura con datos literales y rutas es `evidence/score_evidence_index.md`.

## 4. Método

1. Leer la rúbrica v1.1 y la bitácora de decisiones antes de puntuar; confirmar que la máquina está
   en modo EXPLORATORY (D-008/D-009) y que las bitácoras de X5 son de la versión congelada.
2. Para cada controlador y criterio, buscar el descriptor de ancla satisfecho por la evidencia;
   si hay duda entre dos niveles, asignar el inferior. Ninguna puntuación se apoya en impresiones
   personales: `justifications.md` da 1–2 frases y una ruta concreta por puntuación.
3. C2: conteo único con los `cloc 1.98` de X5. Se cuentan los archivos que la app añade/modifica
   para el escenario y se excluyen copias de `testbed/`, scripts auxiliares de verificación y
   `README.md`; la justificación desglosa el total por tipo de archivo. Faucet se puntúa sobre YAML
   y ODL sobre la activación de la app incluida, con limitación declarada.
4. C4: los humos de red no se ejecutaron en X5 (0 incidencias), por lo que se aplica la regla F-6:
   se puntúa por descriptores con los logs disponibles y se declara el hecho en cada justificación.
5. Criterios sin evidencia: no se puntúan (ONOS, TFS) y se reporta la completitud reducida.
6. No se tocó ningún directorio ajeno a `agents/X9a/`. No se leyó `agents/X9b/`. No se calcularon
   medias, percentiles ni kappa (este último exige el acceso cruzado posterior de M0).

## 5. Resultados

| Controlador | C1 | C2 | C3 | C4 | Mediana (descriptiva) |
| --- | --- | --- | --- | --- | --- |
| ryu | 2 | 4 | 2 | 3 | 2,5 |
| os-ken | 2 | 4 | 2 | 2 | 2 |
| faucet | 2 | 4 | 4 | 5 | 4 |
| opendaylight | 2 | 4 | 2 | 4 | 3 |
| onos | — | — | — | — | sin puntuar (PENDIENTE) |
| tfs | — | — | — | — | sin puntuar (BLOCKED) |

El detalle de las 16 puntuaciones está en `scores.csv` y las justificaciones en `justifications.md`.

## 6. Evidencia

| Archivo de X9a | Contenido |
| --- | --- |
| `scores.csv` | 16 puntuaciones (cabecera `controller,criterion,score`) |
| `justifications.md` | justificación de 1–2 frases y ruta de evidencia por puntuación; regla de conteo; exclusiones |
| `evidence/score_evidence_index.md` | citas literales y rutas originales de X5 consultadas |
| `claims.csv` | 26 afirmaciones, cada una con `evidence_path` existente o `reference_key` |
| `references.bib` | 15 entradas (todas tier 3 salvo la rúbrica interna, tier 4) con `x-tier`, `x-retrieved`, `x-method`, `x-verified-by` |
| `inputs.json` | sha256 de cada archivo ajeno leído |
| `commands.log` | UTC, comando y código de salida |
| `manifest.json`, `STATUS.json` | hashes y estado (`SUBMITTED`, modo EXPLORATORY) |

Las copias de las fuentes oficiales están en los directorios `evidence/sources/` de X5, no aquí;
X9a solo las leyó y registró sus hashes como entradas.

## 7. Desviaciones y limitaciones

1. **Sin humo de red:** X5 no ejecutó Mininet ni E0/E1 (lo delega en M0); la métrica de apoyo de C4
   no aplica (0 incidencias) y se puntúa por descriptores, sin inventar resultados de red.
2. **ONOS y TFS sin puntuar:** no se imputan valores; la completitud de X9a es 16/24 puntuaciones
   posibles (4/6 controladores). X5-onos está `PENDING` y X5-tfs `BLOCKED` (D-007, D-009).
3. **C2 de ODL:** la app incluida (L2Switch 4.0.2) no tiene su código fuente en la evidencia de X5;
   se puntúa la configuración de activación (`feature:install` + plantilla XML de 18 líneas) y se
   declara la limitación con confianza `medium`.
4. **Conteo C2:** los `loc.csv` de X5 no son homogéneos en alcance (X5-osken incluye dos copias del
   kit; X5-faucet y X5-opendaylight incluyen scripts/README); se aplicó una regla de exclusión
   explícita y auditable a todos los controladores, sin modificar los originales.
5. **Documentación:** C3 se basa solo en la documentación citada en los `references.bib` de X5;
   X9a no reconsultó las URL. Para os-ken y ODL no se cita una guía/tutorial del escenario en la
   evidencia, lo que se refleja en la puntuación (2).
6. **Modo EXPLORATORY:** esta entrega no afirma validez de medición ni resultados de campaña; la
   amenaza a la validez de D-008 se hereda sin sobreafirmar.
7. **Acuerdo inter-evaluador:** no se calcula κ ni su IC; M0 lo hará con las parejas completas tras
   el acceso cruzado a X9b. No se conoce ni se ha inferido la puntuación de X9b.

## 8. Afirmaciones y referencias

`claims.csv` contiene 26 afirmaciones (todas `fact`, 1 con confianza `medium`); cada una lleva
`evidence_path` existente dentro de `agents/X9a/` o `reference_key` presente en `references.bib`.
Las referencias son las citadas por X5 (tier 3: PyPI, GitHub/OpenDev, docs de Faucet, docs de ODL,
Apache Karaf, cloc) más la rúbrica interna (tier 4), con `x-method` declarando que se releyeron de
los `references.bib` de X5 y no se reconsultaron las URL.

## 9. Estado y siguientes pasos

`STATUS.json`: **SUBMITTED**, versión 1.0, modo EXPLORATORY, sin bloqueos. Validación local con
`python3 -I shared/tools/validate_agent_dir.py agents/X9a` → OK. Siguientes pasos (no ejecutados por
X9a): R3 revisa la aplicación de la rúbrica y la equidad del conteo C2; M0 da acceso cruzado a X9b y
calcula el kappa ponderado con pesos lineales sobre las parejas completas; la transición a
`IN_REVIEW`/`APPROVED` la hace M0 (D-004).

## 10. Reproducción

Desde la raíz del proyecto, en la máquina efímera (D-010):

```bash
# 1) estado y hashes de esta entrega
python3 shared/tools/agentctl.py manifest X9a
python3 -I shared/tools/validate_agent_dir.py agents/X9a

# 2) recalcular el conteo único de C2 sobre las mismas copias de X5 (cloc 1.98)
cloc --csv --quiet agents/X5-ryu/reference_app/
cloc --csv --quiet agents/X5-osken/reference_app/
cloc --csv --quiet agents/X5-faucet/reference_app/faucet.yaml
cloc --csv --quiet agents/X5-opendaylight/reference_app/04-l2switch.xml.template

# 3) comprobar la independencia (R3): No hay lectura/escritura de agents/X9b en commands.log
grep -c 'X9b' agents/X9a/commands.log   # 0 esperado
```

Las puntuaciones se reconstruyen leyendo `scores.csv` junto con `justifications.md` y
`evidence/score_evidence_index.md`; los hashes de los originales leídos están en `inputs.json`.
