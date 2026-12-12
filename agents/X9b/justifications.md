# justifications.md — X9b (evaluación de desarrollabilidad B)

Rúbrica aplicada: `shared/rubric.md` v1.1 (4 criterios C1–C4, anclas 1–5). Todas las rutas
son relativas a la raíz del repositorio. Puntuaciones: 16 (4 controladores × 4 criterios).

## ryu — Ryu 4.34

- **C1 = 1.** El comando oficial `pip install ryu==4.34` falla en Python 3.12 (`get_script_args`) y en Python 3.7 resuelve hoy `eventlet 0.38.2`, incompatible; hubo que fijar `setuptools`/`pbr`/`eventlet`/`greenlet` y parchear un import de la app (`agents/X5-ryu/install_log.md` §§2–4; `agents/X5-ryu/evidence/logs/j_py312_pip_install.log`). La documentación no bastó, se necesitaron soluciones no documentadas y el entorno final difiere de la guía → ancla 1.
- **C2 = 4.** `agents/X5-ryu/loc.csv`: 49 líneas de código en 1 archivo Python (<50), con API de alto nivel (`RyuApp`, `set_ev_cls`, `OFPMatch`) y legible; no 5 porque el import `ryu.lib.packet.ether_types` tuvo que verificarse contra el sdist —el ejemplo del kit no importaba en 4.34 (`agents/X5-ryu/evidence/app_diff_vs_kit.patch`)→ una persona que solo lee la guía no lo escribiría bien.
- **C3 = 1.** Las fuentes citadas (PyPI 4.34, GitHub v4.34, sdist; `agents/X5-ryu/references.bib`) no describen el techo de Python ni los pins y su app de ejemplo importa un módulo inexistente en la versión congelada (`agents/X5-ryu/install_log.md` §4). Instrucciones que no funcionan → ancla 1.
- **C4 = 2.** Sin incidencias de humo (`agents/X5-ryu/smoke_test_results/README.md`: «SIN RESULTADOS»), la métrica no aplica y se puntúa por descriptores: hay log de arranque, pero diagnosticar los tres fallos exigió leer el sdist y los wheels de eventlet (`agents/X5-ryu/install_log.md` §4; `agents/X5-ryu/evidence/eventlet_already_handled_check.txt`) → ancla 2.

## os-ken — os-ken 5.0.0

- **C1 = 2.** El paquete `os-ken==5.0.0` se instala, pero la bitácora acumula ≥5 desvíos: dos fallos de `docker pull`, dos chequeos de versión fallidos por el prefijo `os_ken` y un lanzador propio `scripts/osken_launch.py` porque `osken.cmd.manager` no existe en 5.0.0 (`agents/X5-osken/install_log.md` líneas 2–14; `agents/X5-osken/report.md` §4.3). No es 1: la instalación del paquete en sí funcionó y no hubo que parchear el sdist.
- **C2 = 4.** `agents/X5-osken/loc.csv`: 49 líneas de código en `reference_app/simple_switch_13.py` (el total 147 del CSV suma dos copias del kit usadas solo en la comprobación de paridad, no código añadido), con las mismas abstracciones de Ryu y renombrados verificados contra el wheel (`agents/X5-osken/evidence/parity_normalized_check.txt`) → ancla 4, no 5 por la misma dependencia de inspección de la fuente.
- **C3 = 2.** Las fuentes citadas (PyPI 5.0.0 y tag OpenDev en `agents/X5-osken/references.bib`) no documentan el prefijo `os_ken`, el renombrado `OSKenApp`, el traslado de `ether_types` ni la desaparición de `osken.cmd.manager`; el agente lo dedujo empíricamente (`agents/X5-osken/report.md` §§4.3 y 7; `agents/X5-osken/install_log.md` líneas 8 y 12) → laguna crítica, ancla 2.
- **C4 = 2.** Sin humo de red (0 incidencias; `agents/X5-osken/smoke_test_results/README.md`), métrica N/A: existen `evidence/controller_log.txt` y `evidence/smoke_controller.txt`, pero depurar los renombrados exigió leer el wheel (`agents/X5-osken/install_log.md` líneas 8–12) → ancla 2.

## faucet — Faucet 1.10.12

- **C1 = 3.** La instalación sigue el patrón del Dockerfile oficial, pero añade un comando que la guía no menciona: instalar y purgar `gcc`/`libc6-dev` para compilar el sdist sin ruedas de `pytricia` (`agents/X5-faucet/Dockerfile` líneas 24–39; `agents/X5-faucet/evidence/pip_pytricia_diagnostico.txt`), además de tres variables de entorno documentadas (`agents/X5-faucet/install_log.md`). Es un desvío menor (1 comando extra) → ancla 3; no 4 porque no son cero comandos fuera de la documentación.
- **C2 = 5.** La «app» es configuración declarativa: `agents/X5-faucet/reference_app/faucet.yaml` tiene 23 líneas de código YAML (las 38 de `agents/X5-faucet/loc.csv` corresponden a 2 ficheros, el segundo generado para E1); cada clave está en la `configuration.rst` del tag congelado y validada por `check_faucet_config` (`agents/X5-faucet/reference_app/README.md` §§2–3) → mínima, expresiva y comprensible con la guía, ancla 5.
- **C3 = 4.** Documentación completa y anclada al tag 1.10.12 (`configuration.rst`, ejemplo oficial `faucet.yaml`, `setup.cfg`, `Dockerfile.faucet`, tabla de variables de entorno; `agents/X5-faucet/references.bib` y copias en `agents/X5-faucet/evidence/sources/`). No hay evidencia de un tutorial que reproduzca el escenario sin modificaciones → duda entre 4 y 5, se asigna el inferior: ancla 4.
- **C4 = 5.** Cero incidencias de humo (`agents/X5-faucet/smoke_test_results/README.md`), métrica N/A: logs separados `FAUCET_LOG`/`FAUCET_EXCEPTION_LOG` (`agents/X5-faucet/tuning_log.md` §4), validador oficial `check_faucet_config` y métricas Prometheus documentadas en 9302 (`agents/X5-faucet/reference_app/README.md` §3) → logs claros más herramientas de diagnóstico documentadas, ancla 5.

## opendaylight — OpenDaylight Chromium SR1

- **C1 = 2.** No existe imagen oficial con tag Chromium (última 0.18.2 de 2023) y hubo que elegir la base `eclipse-temurin:21-jre` y construir desde el tarball del nexus, reanudar una descarga cortada y usar `docker exec -t` para la consola Karaf (`agents/X5-opendaylight/install_log.md`; `agents/X5-opendaylight/report.md` §7.1–7.4) → múltiples desvíos y versión resuelta a mano, ancla 2.
- **C2 = 4.** X5 usó la app incluida L2Switch 4.0.2 sin personalizarla: 0 líneas propias, activada con `feature:install odl-l2switch-switch` más los defaults del módulo (`agents/X5-opendaylight/reference_app/README.md` §§2 y 6; `agents/X5-opendaylight/loc.csv`). El código Java de esa app incluida no está en el bundle de evidencia de X5, así que aplico el ancla con cautela a lo realmente usado en lugar de afirmar 5 → ancla 4 (duda → inferior); limitación declarada en `report.md` §7.
- **C3 = 2.** La imagen oficial está visiblemente obsoleta para la versión congelada y faltan pasos esenciales para la tarea: el TTY de `bin/client`, unas credenciales RESTCONF que no funcionan y la confirmación del módulo YANG dentro del jar (`agents/X5-opendaylight/report.md` §7; `agents/X5-opendaylight/references.bib`, entradas `odl_dockerhub` y `karaf_client`) → ancla 2.
- **C4 = 4.** Cero incidencias de humo de red (fuera de alcance; `agents/X5-opendaylight/smoke_test_results/README.md` §2), métrica N/A: logs por componente con mensajes accionables (`evidence/karaf_boot.log`, `evidence/karaf_l2switch_init_log.txt`) y herramientas `feature:list`/RESTCONF documentadas (`agents/X5-opendaylight/report.md` §6) → ancla 4; duda con 5, se asigna el inferior.

## No puntuados

- **onos:** `agents/X5-onos/STATUS.json` = `PENDING` y `agents/X5-onos/report.md` es un esqueleto («(pendiente)» en las 10 secciones); no hay `install_log.md` ni código de app (solo `reference_app/README.md` y `activate_apps.sh`, 8 líneas de código en `loc.csv`). Sin evidencia de instalación, app, documentación ni humo → no se puntúa (regla 5 de la rúbrica).
- **tfs:** `agents/X5-tfs/STATUS.json` = `BLOCKED`; la fila final de `agents/X5-tfs/install_log.md` es `BLOQUEADO` (MicroK8s no se instaló sin systemd/`snapd` estable ni `/dev/kvm`, D-007). Sin instalación ni app de referencia → no se puntúa (regla 5 de la rúbrica).

## Declaración de independencia y criterio

No consulté `agents/X9a/` en ningún momento, ni antes ni después de fijar estas puntuaciones,
y no busqué coincidir con otro evaluador. Apliqué exclusivamente las anclas literales de
`shared/rubric.md` v1.1 a la evidencia real de X5; no usé criterio personal, fuentes ajenas
a esa evidencia ni resultados de la campaña. Ante dudas entre dos niveles asigné el inferior,
según la regla general de la rúbrica. Hora de inicio: 2026-12-11T18:25:52Z; hora de fin:
se registra en `agents/X9b/report.md` §9.
