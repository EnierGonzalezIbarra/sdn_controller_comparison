# Informe X5-faucet: Preparación de Faucet 1.10.12 y su app de referencia

## 1. Resumen

Instalación limpia de Faucet **1.10.12** (versiones congeladas 2026-12-10) en contenedor
Docker sobre `python:3.11-slim`, sin Mininet ni campañas, según el encargo de esta
entrega. La imagen `sdn-cmp/faucet:1.10.12` se construyó desde cero, la configuración de
referencia (una VLAN) la validó el **validador oficial `check_faucet_config` 1.10.12** y
el controlador **arrancó y quedó a la escucha de OpenFlow en el puerto 6653** (comprobado
dentro del contenedor y desde el host). La instalación es repetible desde cero con
`scripts/build_faucet_image.py`, que produce la bitácora `install_log.md` en el formato
o-1 de R4 con fila final `LISTO`. Se corrigieron con diff documentado dos defectos del
kit de M0 (`CMD` inválido y `EXPOSE` 9497). Sin afinación (0/4 h). El humo Mininet
(3× pingall + E0/E1) queda especificado para M0 en `smoke_test_results/README.md`.
Estado: **SUBMITTED**, modo EXPLORATORY.

## 2. Objetivo y alcance

Encargo (M0, subagente X5-FA): «Faucet 1.10.12 (Python >=3.11, imagen `python:3.11-slim`),
versión congelada»: (1) instalar en contenedor y verificar arranque + puerto 6653 sin
Mininet ni campañas; (2) `install_log.md` con el formato o-1 de R4; (3) `reference_app/`
con `faucet.yaml` de una VLAN validado contra la documentación oficial y notas de la app
fija; (4) `tuning_log.md`, `loc.csv` con `cloc`, `Dockerfile` + `docker-compose.yml`
(2 CPU/4 GB, 6653) y digest REAL; (5) plan de humo para M0; (6) controles del plan v2 §4
y validador OK antes de SUBMITTED.

**Quedó fuera** (y por qué): el humo con Mininet y los escenarios E0/E1 requieren el
testbed (OVS/Mininet con `datapath_type=netdev`, D-006b) y `hw.lease` exclusivo; aquí solo
se dejó el plan y las configs por switch. La fija de `FAUCET_DIGEST` en
`testbed/controllers/.env` (RB-01 §7) es paso humano: se entregan los valores reales para
que M0 los copie. La paridad entre controladores la revisa R3.

## 3. Entradas

Todas de M0, en solo lectura, declaradas con sha256 en `inputs.json`:

| Archivo | Papel |
| --- | --- |
| `tasks/X5.md` | Encargo de la tarea. |
| `shared/plan_v1.md` / `shared/plan_v2.md` | Protocolo científico y operativo (§3/§4). |
| `shared/versions.lock.yaml` | Versión congelada: faucet 1.10.12, commit 29b167bd… |
| `shared/decisions.md` | D-006…D-010 (entorno, modo EXPLORATORY, máquina efímera). |
| `testbed/controllers/faucet/faucet.yaml` | Config de referencia del kit (INPUT validado). |
| `testbed/controllers/Dockerfile.faucet` y `docker-compose.yml` | Kit central (INPUT; diffs documentados). |
| `testbed/runbooks/RB-06_preparacion_controladores_X5.md` | Runbook de esta tarea. |
| `shared/tools/agentctl.py` / `validate_agent_dir.py` | Controles y validación. |

## 4. Método

1. **Fuentes oficiales ancladas al tag congelado** (regla 8, plan v2): PyPI 1.10.12, API
   GitHub del tag, y de `raw.githubusercontent.com` en `1.10.12`: `docs/configuration.rst`,
   `etc/faucet/faucet.yaml` (ejemplo), `setup.py`, `setup.cfg`, `faucet/__main__.py`,
   `Dockerfile.faucet`, `etc/faucet/ryu.conf`, `requirements.txt` — copias con sha256 en
   `evidence/sources/`.
2. **Validación del config de referencia**: `reference_app/faucet.yaml` es la config del
   kit (idéntica salvo comentarios de trazabilidad); se comprobó clave a clave contra la
   documentación oficial y luego con `check_faucet_config` 1.10.12 dentro del contenedor.
3. **Instalación repetible** con `scripts/build_faucet_image.py` (regla 7: docker invocado
   desde Python): pull de la base con reintentos (la red efímera corta conexiones),
   fijación del RepoDigest real de la base en el `FROM`, `docker build`, `docker image
   inspect` (digest real), `check_faucet_config`, arranque del contenedor (límites 2 CPU/
   4 GB/cpuset 0-1, red host, nombre `faucet`), `pip show`, `faucet -V`, log de arranque y
   prueba de conexión a 6653 dentro y fuera del contenedor. Bitácora `<UTC>\t<comando>\t<rc>`
   en `install_log.md` con fila final `LISTO`.
4. **Diffs del kit documentados** (kit = INPUT, D-005) en el encabezado del `Dockerfile`:
   `CMD ["faucet"]` (el script oficial no acepta `--config`; la config la selecciona
   `FAUCET_CONFIG`, ya por defecto `/etc/faucet/faucet.yaml`) y `EXPOSE 6653 9302`
   (9497 del kit no es puerto documentado de Faucet; 9302 es `FAUCET_PROMETHEUS_PORT`).
5. **LOC (dimensión G)**: `cloc --csv` (v 1.98) sobre los archivos añadidos por la
   entrega → `loc.csv`.
6. **Configs por switch (E1)**: `scripts/gen_faucet_config.py` genera `faucet_dp1..5.yaml`
   con `dp_id: 0x…000N` determinista (hashes en `evidence/dp_configs_hashes.txt`).

## 5. Resultados

| # | Resultado | Claim |
| --- | --- | --- |
| 1 | Faucet 1.10.12 instalado por pip en `python:3.11-slim`; `pip show` = 1.10.12; `faucet -V` = «Faucet 1.10.12» | C-X5-FA-004 |
| 2 | `check_faucet_config` oficial valida `reference_app/faucet.yaml` sin errores | C-X5-FA-005 |
| 3 | Contenedor arranca y escucha OpenFlow en **6653** (connect_ex=0 dentro y desde el host) | C-X5-FA-006 |
| 4 | Digest REAL de la imagen: `sha256:7b4e639bd7ebe84f7e441d207b3eff020e5b6f230d82313d06dbc784dc10ccf0` (en `evidence/image_digest.txt`) | C-X5-FA-007 |
| 5 | Base fijada por RepoDigest real: `python:3.11-slim@sha256:7032841967d07aa3353905945dc186901c89b6b319c61425f4439f677a4a8a34` (Python 3.11.18) | C-X5-FA-007 |
| 6 | LOC añadidos: **241** líneas de código en 6 archivos (Python 145; Markdown 46; YAML 38; Dockerfile 12) | C-X5-FA-010 |
| 7 | Afinación: **sin ajustes** (0/4 h); todo por defecto documentado | C-X5-FA-011 |
| 8 | Humo Mininet: **no ejecutado aquí** (testbed/hw.lease); plan entregado a M0 | C-X5-FA-012 |
| 9 | E8 (NBI REST): **«no aplica»** para Faucet (solo Prometheus :9302 de lectura) | C-X5-FA-013 |

Notas para las dimensiones E0/J (X9): la instalación son 2 pasos efectivos (toolchain C
para `pytricia` + `pip install faucet==1.10.12`), punto de entrada por consola `faucet`
(setup.cfg), sin parches; la versión congelada se instala desde el sdist de PyPI. En el
log de arranque os_ken 3.1.0 (fork de Ryu fijado por Faucet) importa `eventlet`
(aviso de deprecación en `os_ken/lib/hub.py`); el hub efectivo de Faucet no se modificó.
Los avisos `CryptographyDeprecationWarning` (DSA) de `ncclient`/`dnspython` son benignos
y no afectan al plano OpenFlow.

## 6. Evidencia

| Ruta | Qué demuestra | sha256 (ver manifest.json) |
| --- | --- | --- |
| `install_log.md` | Bitácora o-1 de R4 de la instalación repetible, fila final LISTO | (manifest) |
| `evidence/image_digest.txt` | Digest REAL (Id) de `sdn-cmp/faucet:1.10.12` | (manifest) |
| `evidence/base_image_inspect.txt` | RepoDigest REAL de la base `python:3.11-slim` | (manifest) |
| `evidence/faucet_pip_show.txt` / `evidence/faucet_version.txt` | Versión exacta 1.10.12 instalada | (manifest) |
| `evidence/faucet_check_config.txt` | Validador oficial acepta la config de referencia | (manifest) |
| `evidence/faucet_startup_log.txt` | Log de arranque del controlador sin errores | (manifest) |
| `evidence/faucet_port_6653.txt` | Escucha OpenFlow 6653 dentro y desde el host | (manifest) |
| `evidence/docker_build_output.txt` | Salida completa del build desde cero | (manifest) |
| `evidence/pip_pytricia_diagnostico.txt` | Error real de compilación de pytricia (fricción J) | (manifest) |
| `evidence/docker_compose_config.txt` | Límites resueltos del compose (2 CPU, 4 GiB, host, faucet) | (manifest) |
| `evidence/sources/*.txt, *.json` | Fuentes oficiales ancladas al tag 1.10.12 con sha256 | (manifest) |
| `evidence/dp_configs_hashes.txt` | sha256 de las configs dpN para E1 | (manifest) |
| `loc.csv` | Conteo cloc 1.98 de los archivos añadidos | (manifest) |

## 7. Desviaciones y limitaciones

1. **Red inestable (máquina efímera, D-010).** `docker pull python:3.11-slim` falló dos
   veces con «connection reset by peer» y una con timeout de 900 s (pulls concurrentes de
   otros agentes en la misma máquina); se resolvió con reintentos en
   `build_faucet_image.py`. El intento fallido quedó conservado en
   `evidence/docker_pull_python311slim.txt`. C-X5-FA-015.
2. **Fricción de instalación real (dimensión J).** `pytricia>=1.0.0` (dependencia de
   Faucet) solo publica sdist en PyPI (sin ruedas cp311) y es una extensión C: en
   `python:3.11-slim` la compilación falla sin `gcc` y sin `libc6-dev` (error real:
   «fatal error: assert.h: No such file or directory», capturado en
   `evidence/pip_pytricia_diagnostico.txt`). El Dockerfile instala ambos y los purga en
   la misma capa. Cuatro intentos documentados en `commands.log`. C-X5-FA-017.
3. **Diffs al kit de M0** (documentados, no enmiendas): `CMD` y `EXPOSE` del
   `Dockerfile.faucet` del kit son incorrectos para 1.10.12 (C-X5-FA-008/009); además el
   compose central usa la clave `memory:` que `docker compose config` de Docker 29.x
   rechaza (en este compose se usa `mem_limit:` con el mismo límite efectivo). No se
   modificó ningún archivo del kit: las correcciones viven en los archivos de este
   directorio con su justificación.
4. **python_requires.** El release 1.10.12 declara `>=3.10` (setup.py del tag y PyPI);
   `versions.lock.yaml` cita `>=3.11` de main. No es conflicto: `python:3.11-slim`
   (Python 3.11.18) cumple ambas. Registrado como dato, no como enmienda (C-X5-FA-003).
5. **Sin humo de red aquí.** La verificación de esta entrega es de proceso (arranque +
   6653); el humo funcional (pingall, E0/E1) lo ejecutará M0 en el testbed. No se
   simularon resultados (regla de honestidad).
6. **EXPLORATORY (D-008).** Todo lo derivado de campañas futuras se etiquetará
   exploratorio; esta entrega no emite mediciones de rendimiento.

## 8. Afirmaciones y referencias

17 claims en `claims.csv` (15 fact, 2 measurement), todos `verified`, cada uno con
`evidence_path` existente o `reference_key` en `references.bib`. Fuentes (todas tier 3,
enlace permanente al tag o registro oficial): PyPI faucet 1.10.12; API GitHub del tag;
`docs.faucet.nz` configuration (y su `.rst` del tag); `setup.py`/`setup.cfg`/`__main__.py`/
`Dockerfile.faucet`/`ryu.conf`/`requirements.txt` del tag 1.10.12; `versions.lock.yaml` de
M0. Los hashes sha256 de cada copia local están en el archivo y en el manifest.

## 9. Estado y siguientes pasos

**Estado: SUBMITTED** (v1.1, modo EXPLORATORY). Validador `validate_agent_dir.py`: OK.

Siguientes pasos (para M0):
1. Copiar el digest real a `testbed/controllers/.env` (`FAUCET_IMAGE=sdn-cmp/faucet:1.10.12`,
   `FAUCET_DIGEST=@sha256:…` de `evidence/image_digest.txt`) — RB-01 §7, paso humano.
2. Ejecutar el humo de `smoke_test_results/README.md` (3×) tras bootstrap y `hw.lease`.
3. Despachar R3 (equidad/paridad) sobre esta entrega; los diffs del kit van resumidos en
   la sección 7 para su verificación.

## 10. Reproducción

Desde un checkout limpio del repositorio, en Ubuntu 24.04 con Docker (máquina efímera:
ejecutar antes `./bootstrap.sh`, D-010):

```bash
# 1) instalación repetible desde cero (pull + build + verificación completa);
#    escribe install_log.md y toda la evidencia (≈5-10 min con red estable)
python3 agents/X5-faucet/scripts/build_faucet_image.py

# 2) (opcional) ver el controlador en marcha y su puerto
cd agents/X5-faucet && docker compose --profile faucet up -d
docker logs faucet | tail -5
python3 -c "import socket; s=socket.socket(); print(s.connect_ex(('127.0.0.1',6653)))"  # 0

# 3) configs por switch para E1 (determinista)
python3 agents/X5-faucet/scripts/gen_faucet_config.py --n 5 --out agents/X5-faucet/data/processed --verify

# 4) humo completo de red (lo ejecuta M0 en el testbed: ver smoke_test_results/README.md)

# 5) validación de la entrega
python3 -I shared/tools/validate_agent_dir.py agents/X5-faucet
```

Versiones y semillas: Faucet 1.10.12 (PyPI, sdist sha256 794401e8…), imagen base
`python:3.11-slim` fijada por RepoDigest real en el `FROM` (RB-01 §7 lo replica),
cloc 1.98, Docker 29.10.1. El orden de campaña no aplica a esta entrega.
