# score_evidence_index.md — índice de evidencia leída por X9a

Este archivo es un **índice de lectura**, no una copia modificada de evidencia ajena. Cada ruta
apunta al original en `agents/X5-<C>/` (declarado con su sha256 en `inputs.json`). Las citas
entre comillas son literales de esos originales. No se consultó `agents/X9b/`.

## ryu (4.34)

| Criterio | Puntuación | Evidencia original (ruta) | Dato literal observado |
| --- | --- | --- | --- |
| C1 | 2 | `agents/X5-ryu/install_log.md` §§2–4; `agents/X5-ryu/evidence/app_diff_vs_kit.patch` | «pip install --no-cache-dir ryu==4.34 … rc=1» en Python 3.12; pins `setuptools==59.8.0`, `pbr==5.11.1`, `eventlet==0.30.1`, `greenlet==0.4.17`; 3 fallos J1–J3; fila final `LISTO`. |
| C2 | 4 | `agents/X5-ryu/loc.csv`; `agents/X5-ryu/reference_app/simple_switch_13.py` | `1,SUM,13,13,49` → 49 líneas de código Python, un único archivo; usa `@set_ev_cls` y `OFPMatch`/`OFPFlowMod`. |
| C3 | 2 | `agents/X5-ryu/references.bib`; `agents/X5-ryu/evidence/eventlet_default_resolution_py37.txt` | Fuentes tier 3 (PyPI, GitHub v4.34) con clasificadores hasta Python 3.7; la resolución por defecto elegiría eventlet 0.38.2, incompatible con `ALREADY_HANDLED`. |
| C4 | 3 | `agents/X5-ryu/evidence/logs/docker_run_container.log`; `agents/X5-ryu/evidence/logs/j_ether_types_import_error.log`; `agents/X5-ryu/evidence/logs/docker_stats.out` | «loading app /app/simple_switch_13.py» e «instantiating app … SimpleSwitch13»; error `cannot import name 'ether_types'` identificable; 39,48 MiB en reposo; 0 incidencias de humo Mininet. |

## os-ken (5.0.0)

| Criterio | Puntuación | Evidencia original (ruta) | Dato literal observado |
| --- | --- | --- | --- |
| C1 | 2 | `agents/X5-osken/install_log.md`; `agents/X5-osken/scripts/osken_launch.py` | 26 filas, dos fallos de `docker pull`, tres rebuilds, verificación `rc=1` del módulo `osken.cmd.manager`, lanzador propio con `AppManager.run_apps`; fila final `LISTO`. |
| C2 | 4 | `agents/X5-osken/loc.csv`; `agents/X5-osken/evidence/parity_normalized_check.txt` | `Python,agents/X5-osken/reference_app/simple_switch_13.py,13,9,49`; las otras dos filas de 49 son copias de `testbed/` (excluidas); paridad normalizada verificada. |
| C3 | 2 | `agents/X5-osken/references.bib`; `agents/X5-osken/report.md` §4.3; `agents/X5-osken/evidence/version_check_failed_oskencmd.txt` | Solo PyPI/tag OpenDev y la app de Ryu como guía; no hay guía/tutorial de os-ken citado; el punto de entrada del kit no existe en 5.0.0. |
| C4 | 2 | `agents/X5-osken/evidence/controller_log.txt`; `agents/X5-osken/evidence/smoke_controller.txt` | `controller_log.txt` tiene 0 líneas; la verificación es de la sonda propia: «smoke_controlador: PASS (handshake OF1.3 … table-miss instalado)»; diagnosis por inspección del paquete. |

## faucet (1.10.12)

| Criterio | Puntuación | Evidencia original (ruta) | Dato literal observado |
| --- | --- | --- | --- |
| C1 | 2 | `agents/X5-faucet/evidence/pip_pytricia_diagnostico.txt`; `agents/X5-faucet/Dockerfile`; `agents/X5-faucet/install_log.md` | «fatal error: assert.h: No such file or directory» → `apt-get install -y --no-install-recommends gcc libc6-dev` y purga en la misma capa; diffs de `CMD`/`EXPOSE` frente al kit; fila final `LISTO`. |
| C2 | 4 | `agents/X5-faucet/loc.csv`; `agents/X5-faucet/reference_app/faucet.yaml`; `agents/X5-faucet/evidence/faucet_check_config.txt` | `2,YAML,4,22,38` (config de referencia + réplica E1), sin código Python propio en la app; validador oficial `check_faucet_config` con rc=0. Se excluyen 145 líneas de scripts, 46 de README y 12 de Dockerfile. |
| C3 | 4 | `agents/X5-faucet/references.bib`; `agents/X5-faucet/evidence/sources/configuration_rst_1.10.12.txt`; `agents/X5-faucet/reference_app/README.md` | Documentación y ejemplo anclados al tag 1.10.12; claves `version`, `vlans`, `dps`, `native_vlan` documentadas literalmente; no se cita tutorial/API reference del escenario. |
| C4 | 5 | `agents/X5-faucet/evidence/faucet_startup_log.txt`; `agents/X5-faucet/evidence/faucet_check_config.txt`; `agents/X5-faucet/reference_app/README.md` §§4–5 | «loading app faucet.faucet» y avisos comprensibles; validador oficial ejecutado; `-v` y Prometheus `:9302/metrics` documentados; 0 incidencias de humo Mininet. |

## opendaylight (Chromium SR1)

| Criterio | Puntuación | Evidencia original (ruta) | Dato literal observado |
| --- | --- | --- | --- |
| C1 | 2 | `agents/X5-opendaylight/install_log.md`; `agents/X5-opendaylight/evidence/sources/dockerhub_opendaylight_tags.json`; `agents/X5-opendaylight/report.md` §7 | `curl … rc 143` + reanudación `-C -`; `docker pull` fallido y reintentado; `docker exec -t` para Karaf; `feature:install odl-l2switch-switch`; sin tag Chromium en la imagen oficial; fila final `LISTO`. |
| C2 | 4 | `agents/X5-opendaylight/reference_app/README.md` §§«Cómo se activa»/«LOC»; `agents/X5-opendaylight/reference_app/04-l2switch.xml.template`; `agents/X5-opendaylight/loc.csv` | «0 líneas de código propio»; app incluida L2Switch 4.0.2 activada con `feature:install`; plantilla XML de 18 líneas no montada; `1,XML,0,8,18`. El fuente de la app incluida no está en la evidencia (limitación declarada). |
| C3 | 2 | `agents/X5-opendaylight/references.bib`; `agents/X5-opendaylight/report.md` §7.4–7.5; `agents/X5-opendaylight/evidence/restconf_nbi_check.txt` | Fuentes tier 3 (downloads, release notes, Karaf) pero sin guía oficial citada para activar L2Switch ni ejemplo del escenario; `bin/client` sin TTY → «Closed»; `HTTP=401`. |
| C4 | 4 | `agents/X5-opendaylight/evidence/karaf_l2switch_init_log.txt`; `agents/X5-opendaylight/evidence/karaf_log_full.txt`; `agents/X5-opendaylight/evidence/restconf_nbi_check.txt` | Líneas `INFO` por bundle/proveedor (p. ej. «L2Switch will react to network traffic and install flows»); consola Karaf documentada en `references.bib`; el TTY y el 401 se resolverían fuera de los logs; 0 incidencias de humo Mininet. |

## No puntuados

- ONOS: `agents/X5-onos/STATUS.json` (`PENDING`), `agents/X5-onos/report.md` (todo «(pendiente)»), sin `install_log.md` ni evidencia de arranque/humo; `agents/X5-onos/loc.csv` y `agents/X5-onos/reference_app/activate_apps.sh` existen pero no sustituyen al código fuente de la app incluida exigido por la nota de equidad de C2.
- TFS: `agents/X5-tfs/STATUS.json` (`BLOCKED`, MicroK8s no instalado; sin `/dev/kvm`, sin systemd, 2 vCPU/7,8 GB), `agents/X5-tfs/install_log.md` (fila final `BLOQUEADO`), sin `loc.csv`, app ni humo; D-009 lo excluyó de la campaña.

## Alcance común

- Los humos de red con Mininet (3× pingall y E0/E1) no los ejecutó X5: los cinco `smoke_test_results/README.md` lo declaran y lo delegan en M0. Por la regla F-6 de la rúbrica v1.1, C4 se puntúa por descriptores con 0 incidencias y se declara en cada justificación; no se inventan resultados de red.
- Modo EXPLORATORY por D-008/D-009; esta evaluación no emite mediciones de rendimiento ni veredictos de hipótesis.
