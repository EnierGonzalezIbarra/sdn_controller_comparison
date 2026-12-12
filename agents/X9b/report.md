# Informe X9b: Evaluación desarrollabilidad B

**Modo: EXPLORATORY** (D-008/D-009). Evaluador independiente X9b. Sin acceso a `agents/X9a/`.

## 1. Resumen

Apliqué la rúbrica de desarrollabilidad `shared/rubric.md` v1.1 (4 criterios C1–C4, anclas 1–5)
a la evidencia real de X5 para cuatro controladores: Ryu 4.34, os-ken 5.0.0, Faucet 1.10.12 y
OpenDaylight Chromium SR1. Entregué **16 puntuaciones** (4 × 4) en `scores.csv`, con justificación
de 1–2 frases y ruta concreta en `justifications.md`. No puntué ONOS (X5-onos `PENDING`, informe
esqueleto) ni TeraFlowSDN (X5-tfs `BLOCKED`), por falta de evidencia (regla 5 de la rúbrica).
Mediana de los 4 criterios por controlador: Ryu 1,5; os-ken 2; Faucet 4,5; OpenDaylight 3
(informativa; el acuerdo inter-evaluador lo calcula M0). Estado: **SUBMITTED**, sin bloqueos.

## 2. Objetivo y alcance

Encargo: evaluar de forma independiente la dimensión G (desarrollabilidad) con las anclas exactas
de la rúbrica v1.1 y la evidencia de X5, sin criterio personal ni fuentes no incluidas en esa
evidencia, y registrar hora de inicio/fin para que R3 verifique la independencia. Alcance: los
criterios C1 (esfuerzo de instalación), C2 (código/configuración de la app de referencia), C3
(documentación oficial) y C4 (facilidad de depuración). Fuera de alcance: puntuar a X9a o recibir
su trabajo, ejecutar campañas, medir rendimiento, modificar la rúbrica o los directorios ajenos.

## 3. Entradas

Solo lectura; cada archivo ajeno usado se declara con su sha256 en `inputs.json` (generado con
`agentctl.py input`). Fuentes principales:

| Entrada | Uso |
| --- | --- |
| `shared/rubric.md` (v1.1) | anclas C1–C4 y reglas de aplicación |
| `shared/decisions.md` (D-006…D-010) | modo EXPLORATORY, máquina efímera, MTBF de red |
| `agents/X5-ryu/{install_log.md,loc.csv,reference_app/,tuning_log.md,smoke_test_results/README.md,report.md,references.bib}` | C1–C4 de Ryu |
| `agents/X5-osken/{install_log.md,loc.csv,reference_app/,tuning_log.md,smoke_test_results/README.md,report.md,references.bib}` | C1–C4 de os-ken |
| `agents/X5-faucet/{install_log.md,loc.csv,reference_app/,tuning_log.md,smoke_test_results/README.md,report.md,references.bib,Dockerfile}` | C1–C4 de Faucet |
| `agents/X5-opendaylight/{install_log.md,loc.csv,reference_app/,tuning_log.md,smoke_test_results/README.md,report.md,references.bib}` | C1–C4 de OpenDaylight |
| `agents/X5-onos/STATUS.json`, `agents/X5-onos/report.md`, `agents/X5-onos/loc.csv` | justificación de no puntuar ONOS |
| `agents/X5-tfs/STATUS.json`, `agents/X5-tfs/install_log.md` | justificación de no puntuar TFS |

No se leyó ni se escribió `agents/X9a/` (independencia exigida por la rúbrica y la rúbrica de
evaluación). Las copias de documentación oficial están en `evidence/sources/` de cada X5; no las
re-verifiqué en la web: se puntúa con la evidencia entregada, no con fuentes nuevas.

## 4. Método

1. Leí la rúbrica v1.1 y registré la hora de inicio (2026-12-11T18:25:52Z).
2. Para cada controlador, contrasté el descriptor de cada ancla contra: `install_log.md`
   (C1: comandos fuera de la guía y tiempo hasta el arranque), `loc.csv` + `reference_app/`
   (C2: conteo con cloc 1.98 y desglose por tipo de archivo, aplicando la nota de equidad),
   documentación citada en `references.bib` y `evidence/sources/` (C3) y bitácoras de humo
   (C4). `tuning_log.md` se usó para separar afinación de instalabilidad.
3. Apliqué la regla «si hay dudas entre dos niveles, se asigna el inferior» y la regla 5
   (criterio sin evidencia → no se puntúa y se reporta).
4. Escribí `scores.csv`, `justifications.md`, `claims.csv` y `references.bib`; generé
   `inputs.json` con `agentctl.py input` y registré los comandos en `commands.log`.
5. STATUS → `SUBMITTED` (estado propio del ejecutor) y validación con
   `python3 -I shared/tools/validate_agent_dir.py agents/X9b` tras regenerar el manifiesto.

No consulté resultados de X9a ni sprays de puntuación de otros agentes. Hora de inicio:
2026-12-11T18:25:52Z. Hora de fin: 2026-12-11T18:26:29Z (antes del sellado del manifiesto).

## 5. Resultados

| Controlador | C1 | C2 | C3 | C4 | Mediana | Evidencia principal |
| --- | --- | --- | --- | --- | --- | --- |
| ryu | 1 | 4 | 1 | 2 | 1,5 | `agents/X5-ryu/install_log.md` §4 (J1–J3), `loc.csv` (49 LOC) |
| os-ken | 2 | 4 | 2 | 2 | 2 | `agents/X5-osken/install_log.md` (lanzador propio), `loc.csv` (49 LOC) |
| faucet | 3 | 5 | 4 | 5 | 4,5 | `agents/X5-faucet/Dockerfile` (toolchain), `reference_app/faucet.yaml` (23 líneas) |
| opendaylight | 2 | 4 | 2 | 4 | 3 | `agents/X5-opendaylight/install_log.md` (imagen no disponible), `reference_app/README.md` (0 LOC propias) |
| onos | — | — | — | — | — | `agents/X5-onos/STATUS.json` = PENDING; sin evidencia |
| tfs | — | — | — | — | — | `agents/X5-tfs/STATUS.json` = BLOCKED; sin evidencia |

Recuento: 16 puntuaciones, 0 PENDIENTE entre los cuatro controladores puntuados, 2 controladores
excluidos por falta de evidencia. Detalle de cada nivel y su justificación: `justifications.md`.

## 6. Evidencia

| Ruta (en `agents/X9b/`) | Qué contiene |
| --- | --- |
| `scores.csv` | las 16 puntuaciones (cabecera `controller,criterion,score`) |
| `justifications.md` | 16 justificaciones con ruta de evidencia de X5 y declaración de independencia |
| `claims.csv` | 21 afirmaciones enlazadas a evidencia local o claves de `references.bib` |
| `references.bib` | 8 entradas con `doi`/`url` y `x-tier`, `x-retrieved`, `x-method`, `x-verified-by` |
| `inputs.json` | 40 entradas ajenas declaradas con sha256 vía `agentctl.py input` |
| `commands.log` | comandos ejecutados con marca UTC, comando y código de salida |
| `manifest.json` | sha256 y bytes de todos los archivos anteriores |

Las evidencias de X5 citadas en las justificaciones se listan en `inputs.json` con su hash;
no se copiaron dentro de este directorio para no duplicarlas.

## 7. Desviaciones y limitaciones

1. **ONOS y TFS no puntuados.** ONOS está `PENDING` con informe esqueleto y sin `install_log.md`
   ni app con código; TFS está `BLOCKED` sin instalación completada. Se aplica la regla 5 de la
   rúbrica: no se imputa puntuación y se reduce la completitud declarada (16 de 24 celdas).
2. **C4 sin incidencias de humo.** Ningún X5 ejecutó el humo de red con Mininet (todos dejaron
   `smoke_test_results/README.md` como plan para M0). La métrica de apoyo «incidencias resueltas
   con logs vs. fuentes externas» no aplica (0 incidencias): se puntúa por los descriptores con
   los logs disponibles y cada justificación lo declara, según la métrica de C4 de la rúbrica.
3. **C2 de OpenDaylight con cautela.** La nota de equidad pide puntuar el código fuente de la app
   incluida cuando X5 no crea ni modifica código; el bundle de X5 contiene el XML de features, el
   YANG de defaults y la plantilla inactiva, pero no el código Java de L2Switch 4.0.2. Puntué la
   activación realmente usada (`feature:install` + defaults) y bajé de 5 a 4 por la duda; así lo
   declara `justifications.md`. No introduje fuentes externas para subsanarlo.
4. **Conteo C2 con scopes desiguales en X5.** `loc.csv` de Ryu/os-ken cuenta solo `reference_app/`
   (49 LOC), mientras el de Faucet/ODL cuenta todos los archivos añadidos; apliqué la nota de
   equidad desglosando por tipo de archivo en cada justificación y comparando la configuración
   equivalente de Faucet, sin recontar con otra herramienta. R3 debe revisar este desglose.
5. **Independencia.** No hubo acceso cruzado con X9a antes de entregar; no se aplicó criterio
   personal ni se ajustaron las puntuaciones para coincidir con otro evaluador.
6. **Modo EXPLORATORY (D-008/D-010).** Esta evaluación es documental; no produce mediciones de
   rendimiento y depende de artefactos ya generados, válidos aunque la máquina sea efímera.

## 8. Afirmaciones y referencias

`claims.csv` (21 filas) enlaza cada afirmación a un archivo existente en este directorio y/o a una
clave de `references.bib`; las de tipo `fact`/`measurement` cumplen el contrato del validador.
`references.bib` registra 8 fuentes con `x-tier` (3), `x-retrieved` (2026-12-11), `x-method` y
`x-verified-by`: la rúbrica v1.1, los cinco bundles de X5, los estados de X5-onos/X5-tfs y la
bitácora de decisiones D-006…D-010. Todas son documentos del espacio de trabajo o copias ya
verificadas por X5; no se añadieron fuentes web nuevas.

## 9. Estado y siguientes pasos

**Estado: SUBMITTED** (v1.0, modo EXPLORATORY, sin bloqueos), fijado por X9b en `STATUS.json`.
Comienzo 2026-12-11T18:25:52Z; fin 2026-12-11T18:26:29Z. Siguientes pasos (no ejecutados por X9b):
M0 da acceso cruzado a X9a y calcula el acuerdo (κ ponderado con pesos lineales, solo parejas
completas, con n y IC); R3 revisa independencia y aplicación de las anclas; M0 controla la
transición `SUBMITTED→IN_REVIEW→APPROVED` (D-004).

## 10. Reproducción

Desde la raíz del repositorio, con la máquina ya arrancada (D-010: `./bootstrap.sh` si hiciera
falta, aunque esta evaluación no necesita paquetes apt):

```bash
# 1) esqueleto (si no existiera; idempotente solo en la creación)
python3 shared/tools/agentctl.py init X9b "Evaluación desarrollabilidad B" --mode EXPLORATORY

# 2) entradas ajenas declaradas con su sha256 (una por archivo; ejemplo)
python3 shared/tools/agentctl.py input X9b X5-ryu agents/X5-ryu/install_log.md
python3 shared/tools/agentctl.py input X9b X5-faucet agents/X5-faucet/loc.csv

# 3) estado propio y manifiesto
python3 shared/tools/agentctl.py status X9b SUBMITTED
python3 shared/tools/agentctl.py manifest X9b

# 4) validación de control de calidad
python3 -I shared/tools/validate_agent_dir.py agents/X9b

# 5) inspección de las puntuaciones
column -s, -t agents/X9b/scores.csv
```

Nota: el manifiesto se regenera después de escribir cualquier archivo (incluido `commands.log`),
porque `STATUS.json` y `manifest.json` son los únicos excluidos del hash.
