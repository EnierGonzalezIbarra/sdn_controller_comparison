# Informe X5-ryu: Preparación del controlador Ryu y su app de referencia

**Modo: EXPLORATORY** (D-008; etiqueta aplicada a todo entregable de medición del proyecto).

## 1. Resumen

Ryu 4.34 (congelado en `shared/versions.lock.yaml`, commit `c776e4cb…`) queda preparado para
medir: imagen Docker `ryu-sdn:4.34` construida sobre `python:3.7-slim`, app de referencia
`simple_switch_13` (OF1.3) embebida, configuración y compose con límites 2 CPU/4 GB y puerto
6653. El arranque se verificó sin Mininet: el contenedor carga `SimpleSwitch13`, escucha en
6653 y responde un handshake OpenFlow 1.3 HELLO. La instalación destapó **tres fallos reales
de fricción (dimensión J)**: (J1) Ryu 4.34 no se instala en Python 3.12; (J2) con la
resolución por defecto de pip, `ryu-manager` no arranca porque `eventlet≥0.31` eliminó
`ALREADY_HANDLED` que `ryu/app/wsgi.py` importa; (J3) la app del kit usa la import moderna
`ryu.lib.ether_types`, inexistente en el sdist 4.34 (corregida con diff documentado).
Sin ajustes de afinación (presupuesto de 4 h intacto). Humo Mininet pendiente de M0.
Estado: **SUBMITTED**.

## 2. Objetivo y alcance

Encargo (`tasks/X5.md`, instancia RY del plan v2 §6 «X5-C»): instalación limpia del
controlador con la versión congelada y bitácora «una línea por comando»; app de referencia
del plan v1; prueba de humo (2 hosts pingall + E0/E1 con pocos switches); LOC con `cloc`
(dimensión G); afinación con presupuesto de 4 h; `configs/`, Dockerfile y compose con
digests. Caso especial RY: PyPI declara Ryu 4.34 hasta Python 3.7; el fallo en el Python
del sistema se reporta como resultado de la dimensión J.

Quedó **fuera del alcance** de esta entrega (asignado a M0/X6-C): el humo con Mininet y las
corridas E0/E1 (ver plan en `smoke_test_results/README.md`), las campañas de medición
(X6-C bajo `hw.lease`), el cálculo de latencias por emparejamiento xid (X7) y la paridad
con os-ken (R3).

## 3. Entradas

Todas las ajenas, en solo lectura, declaradas en `inputs.json` con su sha256
(`from=M0` en todos los casos):

| Archivo | sha256 (corto) | Uso |
| --- | --- | --- |
| `tasks/X5.md` | `96e2d7c9…` | encargo |
| `shared/versions.lock.yaml` | `460135f3…` | versión congelada ryu 4.34, commit c776e4cb… |
| `shared/plan_v2.md` | `7b2c1092…` | §3 reglas, §4 plantillas, ficha X5-C |
| `shared/decisions.md` | `9e5eb148…` | D-006…D-010 (entorno, modo exploratorio, efimeridad) |
| `testbed/controllers/ryu_app/simple_switch_13.py` | `68c42d61…` | app de referencia del kit (copiada byte a byte y luego corregida; diff documentado) |
| `testbed/runbooks/RB-06_preparacion_controladores_X5.md` | `86e48e90…` | runbook: bitácora, humo, LOC, afinación |

Otras entradas externas citadas en `references.bib`: sdist oficial de PyPI
(`sha256 a31041eb…`, `C-X5RY-013`), imagen base `python:3.7-slim` (digest observado en el
build, `C-X5RY-014`), wheels de eventlet y changelog NEWS, `cloc` 1.98.

## 4. Método

1. **App de referencia.** Copia byte a byte de `testbed/controllers/ryu_app/simple_switch_13.py`
   a `reference_app/` (sha256 idéntico verificado). Durante la verificación se detectó que
   su import `from ryu.lib import ether_types` no existe en el sdist 4.34
   (`C-X5RY-005`); se corrigió a `ryu.lib.packet.ether_types` (1 línea de código + 4 de
   comentario). Diff exacto: `evidence/app_diff_vs_kit.patch`. El módulo corregido se
   importa y registra handlers correctamente dentro de la imagen final (evidencia de arranque).
2. **Instalación congelada.** `Dockerfile` desde `python:3.7-slim` con build reproducible:
   `setuptools==59.8.0` + `pbr==5.11.1` y `pip install --no-build-isolation ryu==4.34
   eventlet==0.30.1 greenlet==0.4.17`. Los pins no son afinación sino las versiones que
   hacen arrancable el sdist congelado en 2026 (fallos y solución en `install_log.md` §4).
   `configs/ryu.conf` fija escucha 0.0.0.0:6653; `ENV RYU_HUB_TYPE=eventlet` (H1, RB-06 §1).
3. **Compose y límites.** `docker-compose.yml` con `container_name: ryu-sdn`, puerto
   `6653:6653`, límites `cpus: 2` y `memory: 4G`, validados con `docker compose config`
   (`C-X5RY-009`).
4. **Verificación de arranque sin Mininet.** `docker run -d --name ryu-sdn … ryu-sdn:4.34`;
   comprobación con `scripts/check_port.py` (TCP a puerto mapeado y a la IP del contenedor,
   y handshake OF1.3 HELLO real) → `evidence/logs/port_check.out` (`C-X5RY-008`). Teardown
   con `docker rm -f ryu-sdn` conservando la imagen para M0.
5. **Dimensión J.** Intento real de `pip install ryu==4.34` en venv con el Python del
   sistema (3.12.3) → fallo rc=1 documentado (`C-X5RY-001`); repros de los fallos de
   eventlet y del import de la app con comandos reales (`C-X5RY-003`, `C-X5RY-005`).
6. **LOC.** `cloc 1.98` (apt, bitácora en `evidence/logs/cloc_install.log`) sobre
   `reference_app/` → `loc.csv` (`C-X5RY-010`); comando documentado aquí y en §10.
7. **Trazabilidad.** Cada comando relevante queda en `commands.log` (`<UTC>\t<comando>\t<rc>`)
   y cada afirmación con ID en `claims.csv`.

## 5. Resultados

| # | Resultado | Claim | Evidencia |
| --- | --- | --- | --- |
| 1 | Imagen `ryu-sdn:4.34` construida; digest real `sha256:97e428e3bcef1d72d09a0128da10fb72dd49d34a29ac7e74048dde784178b289` | C-X5RY-006 | `evidence/image_digest.txt` |
| 2 | Base `python:3.7-slim@sha256:b53f496c…` (observada, no inventada) | C-X5RY-014 | `evidence/logs/docker_build.log` |
| 3 | App cargada en arranque: `SimpleSwitch13` + OFPHandler; proceso `ryu-manager --config-file /app/ryu.conf /app/simple_switch_13.py` | C-X5RY-007 | `evidence/logs/docker_run_container.log`, `docker_top.out` |
| 4 | Escucha OF1.3 verificada: TCP OK ×2 y HELLO respondido (version=0x04, type=0, xid propio de Ryu) | C-X5RY-008 | `evidence/logs/port_check.out` |
| 5 | Límites 2 CPU / 4 GB validados en compose | C-X5RY-009 | `evidence/logs/compose_config.out` |
| 6 | LOC app de referencia: **49** código (13 comentarios, 13 blank) con cloc 1.98 | C-X5RY-010 | `loc.csv` |
| 7 | J1: `pip install ryu==4.34` falla en Python 3.12.3 (rc=1, `get_script_args`) | C-X5RY-001 | `evidence/logs/j_py312_pip_install.log` |
| 8 | J2: pip resolvería hoy eventlet 0.38.2 incluso en py3.7; `ryu-manager` no arranca (`ALREADY_HANDLED` eliminado en eventlet ≥0.31) | C-X5RY-002/003/004 | `evidence/eventlet_default_resolution_py37.txt`, `evidence/logs/j_eventlet_0382_import_error.log`, `evidence/eventlet_already_handled_check.txt` |
| 9 | J3: import de la app del kit roto en 4.34; corregido con diff documentado | C-X5RY-005 | `evidence/logs/j_ether_types_import_error.log`, `evidence/app_diff_vs_kit.patch` |
| 10 | Reposo: 39.48 MiB, CPU 0.00 % | C-X5RY-016 | `evidence/logs/docker_stats.out` |
| 11 | Humo Mininet 3×: **NO VERIFICADO** (no ejecutado; plan para M0) | C-X5RY-012 | `smoke_test_results/README.md` |

No se generaron figuras (no hay mediciones de campaña en esta entrega).

## 6. Evidencia

| Ruta | Qué demuestra | sha256 (ver `manifest.json` para el completo) |
| --- | --- | --- |
| `evidence/image_digest.txt` | digest REAL de la imagen entregada | en `manifest.json` |
| `evidence/logs/docker_build.log` | build completo con FROM por digest y «Successfully installed … eventlet-0.30.1 …» | en `manifest.json` |
| `evidence/logs/docker_run_container.log` | arranque de ryu-manager y carga de la app | en `manifest.json` |
| `evidence/logs/port_check.out` | TCP + handshake OF1.3 HELLO OK | en `manifest.json` |
| `evidence/logs/docker_top.out`, `docker_stats.out`, `docker_ps.out`, `docker_run.out`, `compose_config.out`, `docker_logs_final.out` | proceso, consumo, estado y límites | en `manifest.json` |
| `evidence/logs/j_py312_pip_install.log` | fallo J1 (Python 3.12) | en `manifest.json` |
| `evidence/logs/j_eventlet_0382_import_error.log` | fallo J2 reproducido | en `manifest.json` |
| `evidence/logs/j_ether_types_import_error.log` | fallo J3 reproducido | en `manifest.json` |
| `evidence/eventlet_already_handled_check.txt` | frontera 0.30.1/0.31.1 de `ALREADY_HANDLED` | en `manifest.json` |
| `evidence/eventlet_default_resolution_py37.txt` | eventlet 0.38.2 es lo que pip elegiría hoy en py3.7 | en `manifest.json` |
| `evidence/ryu_434_requires.txt`, `evidence/ryu_434_sdist_sha256.txt` | dependencias declaradas por el sdist y su sha256 | en `manifest.json` |
| `evidence/app_diff_vs_kit.patch` | diff exacto de la corrección a la app del kit | en `manifest.json` |
| `evidence/logs/cloc_install.log`, `cloc_version.out`, `cloc_kit_input.csv` | instalación y ejecución de cloc | en `manifest.json` |
| `scripts/check_port.py` | script reproducible de la verificación de escucha | en `manifest.json` |
| `loc.csv` | LOC de la app de referencia | en `manifest.json` |

## 7. Desviaciones y limitaciones

1. **Humo no ejecutado (limitación principal).** La tarea de esta entrega excluye Mininet y
   campañas; el humo 3× y E0/E1 los ejecuta M0 según `smoke_test_results/README.md`. La fila
   `LISTO` de `install_log.md` significa «instalación completa y controlador verificado en
   escucha», y `install_success=1` queda supeditado a que M0 pase el humo.
2. **Puerto host 6653 ocupado durante la verificación (desviación puntual, justificada).**
   Primero lo tenía el controlador sintético del arnés de X4 y luego el contenedor `odl-x5`
   de X5-OD (procesos ajenos, no tocados). La verificación se realizó publicando
   `127.0.0.2:16653→6653` y conectando directamente a la IP del contenedor; el puerto
   interno del controlador es 6653 y el compose de M0 publica 6653:6653 (`C-X5RY-015`).
   La corrida exacta `docker run -d --name ryu-sdn -p 6653:6653 …` falló con rc=125
   (documentada) y se deja como paso de M0 cuando el puerto esté libre.
3. **Corrección al kit (D-005).** La app del kit `testbed/controllers/ryu_app/` no arranca
   con Ryu 4.34 (import roto). No edito `testbed/` (solo lectura): corregí mi copia
   entregada y documenté el diff; toca a M0 decidir si incorpora el parche al kit y a R3
   comprobar la paridad con `osken_app/` (la misma corrección con imports `osken`).
4. **Marcas UTC de `commands.log`.** Se registran al momento de anotar (lotes); los tiempos
   de ejecución reales constan en los logs de evidencia (p. ej. los relojes de docker build).
5. **Entorno efímero (D-010).** Los paquetes apt (cloc) se pierden con cada reinicio de la
   máquina; la instalación del controlador NO depende de apt porque vive dentro de la imagen
   (reconstruible con el Dockerfile). La evidencia de esta sesión es válida como archivos del
   repo.
6. **Modo EXPLORATORY (D-008).** No hay mediciones de campaña en esta entrega; los únicos
   datos numéricos (LOC, memoria en reposo) son de preparación, no de rendimiento.
7. **No verificado.** El humo Mininet 3× (`C-X5RY-012`); el comportamiento de la app ante
   paquetes reales (requiere Mininet, M0); versión de Java u otros campos ajenos a Ryu.

## 8. Afirmaciones y referencias

Resumen de `claims.csv` (16 claims; `type` fact/measurement/inference; la única
`unverified` es la del humo pendiente de M0):

- **Instalabilidad (J):** C-X5RY-001, 002, 003, 004, 005 (fallos reales y frontera
  `ALREADY_HANDLED` 0.30.1/0.31.1).
- **Artefacto:** C-X5RY-006 (digest real de la imagen), 013 (sha256 del sdist), 014
  (digest de la base), 009 (límites compose).
- **Verificación funcional:** C-X5RY-007 (arranque y carga de app), 008 (escucha OF1.3
  HELLO), 016 (consumo en reposo).
- **Dimensiones G y proceso:** C-X5RY-010 (LOC 49), 011 (sin afinación), 012 (bitácora +
  humo NO VERIFICADO), 015 (conflicto de puerto documentado).

Fuentes (todas con `x-tier`, `x-retrieved`, `x-method`, `x-verified-by` en `references.bib`):
PyPI ryu 4.34, GitHub faucetsdn/ryu v4.34, sdist oficial de PyPI (hasheado), Docker Hub
python, PyPI/GitHub de eventlet (wheels y NEWS), cloc. Todas de nivel 3 (documentación y
repositorios oficiales); se abrieron/verificaron el 2026-12-11.

## 9. Estado y siguientes pasos

**Estado: SUBMITTED** (v1.0, modo EXPLORATORY). Validador `validate_agent_dir.py` OK antes
de la transición.

Siguientes pasos:
1. **M0:** ejecutar el humo de `smoke_test_results/README.md` (imagen conservada
   `ryu-sdn:4.34`, digest `sha256:97e428e3…`, nombre de contenedor `ryu-sdn`) cuando el
   puerto 6653 del host esté libre; con humo 3× OK, confirmar `install_success=1`.
2. **M0 (D-005):** decidir si incorpora al kit el parche de
   `evidence/app_diff_vs_kit.patch` (y su gemelo para os-ken).
3. **R3 (revisión):** paridad Ryu/os-ken y rúbrica; **R2:** reproducibilidad del build.
4. **X6-C:** campañas E0–E8 bajo `hw.lease` con esta imagen y sin cambios posteriores a G3.

## 10. Reproducción

Desde un directorio limpio con Docker (en la raíz del repo; los paquetes apt como cloc se
reinstalan tras cada reinicio, D-010):

```bash
# 1) Construir la imagen (instalación congelada, ~1 min; sin caché usa --pull)
docker build --pull -t ryu-sdn:4.34 agents/X5-ryu

# 2) Digest real de la imagen construida
docker image inspect --format '{{.Id}}' ryu-sdn:4.34
#   esperado: sha256:97e428e3bcef1d72d09a0128da10fb72dd49d34a29ac7e74048dde784178b289

# 3) Arrancar (M0; requiere puerto 6653 libre en el host)
cd agents/X5-ryu && docker compose up -d ryu-sdn
#   equivalente: docker run -d --name ryu-sdn -p 6653:6653 ryu-sdn:4.34

# 4) Verificar que escucha (sin Mininet)
CIP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' ryu-sdn)
python3 agents/X5-ryu/scripts/check_port.py 127.0.0.1 6653 "$CIP"

# 5) LOC de la app de referencia (dimensión G)
sudo apt-get install -y cloc   # cloc 1.98 en Ubuntu 24.04
cloc --csv --quiet agents/X5-ryu/reference_app/ > agents/X5-ryu/loc.csv

# 6) Repros de la dimensión J (fallos reales)
python3 -m venv /tmp/venv-j && /tmp/venv-j/bin/pip install "ryu==4.34"   # rc=1 (J1)
docker run --rm python:3.7-slim sh -c "pip install -q --no-cache-dir ryu==4.34 2>/dev/null; python -c 'import ryu.app.wsgi'"   # rc=1 (J2)
docker run --rm ryu-sdn:4.34 python -c "from ryu.lib import ether_types" # rc=1 (J3)

# 7) Humo de M0 (Mininet; ver smoke_test_results/README.md para el protocolo completo)
docker rm -f ryu-sdn   # al terminar la verificación, conservando la imagen
```

Notas: los tres rc=1 del paso 6 son los resultados esperados de la dimensión J. La imagen
conservada para M0 es `ryu-sdn:4.34` (digest `sha256:97e428e3…`) y el nombre de contenedor
acordado es `ryu-sdn`.
