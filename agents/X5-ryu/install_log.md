# install_log.md — Bitácora de instalación del controlador Ryu 4.34 (X5-RY)

Formato fijado por M0 (RB-06, requisito o-1 de R4): `<UTC ISO>\t<comando>\t<código de salida>`,
separadores TAB, una línea por comando. La cuenta de filas alimenta `install_steps` y la fila
final `LISTO` activa `install_success` (contrato `agents/X7/schema_expected.md`, tabla 4).

Nota de trazabilidad: las marcas UTC son del momento de REGISTRO en `commands.log`
(`agentctl.py log`); los tiempos de ejecución reales constan en los logs de evidencia citados
(en particular `evidence/logs/docker_build.log`, con relojes internos de docker build).
Los pasos internos de `pip` del build se reproducen aquí desde ese log.

## 1. Preparación del entorno (host)

```
2026-12-11T14:16:03Z	mkdir -p agents/X5-ryu/{reference_app,configs,smoke_test_results} && cp testbed/controllers/ryu_app/simple_switch_13.py agents/X5-ryu/reference_app/simple_switch_13.py && sha256sum testbed/controllers/ryu_app/simple_switch_13.py agents/X5-ryu/reference_app/simple_switch_13.py	0
2026-12-11T14:16:03Z	sudo apt-get update -qq > agents/X5-ryu/evidence/logs/cloc_install.log	0
2026-12-11T14:16:03Z	sudo apt-get install -y cloc >> agents/X5-ryu/evidence/logs/cloc_install.log	0
2026-12-11T14:16:03Z	cloc --version	0
```

## 2. Dimensión J — intento en el Python del sistema (3.12) y diagnóstico del ecosistema

```
2026-12-11T14:16:03Z	python3 -m venv /tmp/opencode/venv-j312	0
2026-12-11T14:16:03Z	/tmp/opencode/venv-j312/bin/pip install --no-cache-dir --upgrade pip > agents/X5-ryu/evidence/logs/j_py312_pip_install.log	0
2026-12-11T14:16:03Z	/tmp/opencode/venv-j312/bin/pip install --no-cache-dir ryu==4.34 >> agents/X5-ryu/evidence/logs/j_py312_pip_install.log	1
2026-12-11T16:22:50Z	pip download --no-deps -q --python-version 37 --only-binary :all: -d /tmp/opencode/evsrc-default eventlet	0
```

Resultado del intento (Python 3.12.3): **FALLO en la fase de build del sdist**, rc=1:
`AttributeError: 'types.SimpleNamespace' object has no attribute 'get_script_args'`
en `ryu/hooks.py:36` (el hook pbr de Ryu parchea `setuptools.command.easy_install`,
que ya no expone esa API en setuptools modernos). Salida completa:
`evidence/logs/j_py312_pip_install.log`. Conclusión J: **Ryu 4.34 no es instalable en
Python ≥ 3.12** con pip actual → se usa la imagen congelada `python:3.7-slim`
(última versión que PyPI declara para Ryu 4.34), tal como prevé la tarea X5-C.

Además, la resolución por defecto de dependencias está rota también en Python 3.7
(hoy pip elegiría `eventlet 0.38.2`, `evidence/eventlet_default_resolution_py37.txt`),
documentada en §4.

## 3. Construcción de la imagen congelada (Dockerfile + compose)

```
2026-12-11T16:22:50Z	docker build --pull -t ryu-sdn:4.34 agents/X5-ryu  # build 1: deps por defecto (eventlet 0.38.2)	0
2026-12-11T16:22:50Z	docker run -d --name ryu-sdn -p 6653:6653 ryu-sdn:4.34	125
2026-12-11T16:22:50Z	docker rm -f ryu-sdn	0
2026-12-11T16:22:50Z	docker run -d --name ryu-sdn -p 127.0.0.2:6653:6653 ryu-sdn:4.34	0
2026-12-11T16:22:50Z	docker build --pull -t ryu-sdn:4.34 agents/X5-ryu  # build 2: pins eventlet==0.30.1 greenlet==0.4.17	0
2026-12-11T16:22:50Z	docker run -d --name ryu-sdn -p 127.0.0.2:6653:6653 ryu-sdn:4.34	125
2026-12-11T16:22:50Z	docker rm -f ryu-sdn	0
2026-12-11T16:22:50Z	docker run -d --name ryu-sdn -p 127.0.0.2:6653:6653 ryu-sdn:4.34  # falla import ether_types de la app del kit	0
2026-12-11T16:22:50Z	diff -u testbed/controllers/ryu_app/simple_switch_13.py agents/X5-ryu/reference_app/simple_switch_13.py > agents/X5-ryu/evidence/app_diff_vs_kit.patch	1
2026-12-11T16:22:50Z	docker build -t ryu-sdn:4.34 agents/X5-ryu  # build 3: app corregida (cache)	0
```

Dentro del build 2 (capa `pip install`, extraída de `evidence/logs/docker_build.log`):

```
pip install --no-cache-dir setuptools==59.8.0 pbr==5.11.1	0
pip install --no-cache-dir --no-build-isolation ryu==4.34 eventlet==0.30.1 greenlet==0.4.17	0
  → Successfully installed PyYAML-6.0.1 certifi-2026.11.20 charset-normalizer-3.5.3
    debtcollector-2.5.0 dnspython-1.16.0 eventlet-0.30.1 greenlet-0.4.17 idna-3.10
    importlib-metadata-6.7.0 msgpack-1.0.5 netaddr-1.3.0 oslo.config-8.8.1 oslo.i18n-5.1.0
    ovs-4.0.0 repoze.lru-0.7 requests-2.31.0 rfc3986-2.0.0 routes-2.5.1 ryu-4.34 six-1.17.0
    sortedcontainers-2.4.0 stevedore-3.5.2 tinyrpc-1.1.7 typing-extensions-4.7.1
    urllib3-2.0.7 webob-1.8.11 wrapt-1.16.0 zipp-3.15.0	0
```

## 4. Fallos reales encontrados y soluciones (fricción de instalación, dimensión J)

| # | Fallo (evidencia) | Causa raíz | Solución aplicada |
| --- | --- | --- | --- |
| J1 | `pip install ryu==4.34` rc=1 en Python 3.12: `'types.SimpleNamespace' object has no attribute 'get_script_args'` (`evidence/logs/j_py312_pip_install.log`) | `ryu/hooks.py` parchea `setuptools.command.easy_install`, API eliminada en setuptools modernos | Imagen base `python:3.7-slim` + build con `setuptools==59.8.0`/`pbr==5.11.1` y `--no-build-isolation` |
| J2 | `ryu-manager` rc=1 al importar: `cannot import name 'ALREADY_HANDLED' from 'eventlet.wsgi'` (`evidence/logs/j_eventlet_0382_import_error.log`) | `ryu/app/wsgi.py:111` importa `eventlet.wsgi.ALREADY_HANDLED`; el sdist de Ryu 4.34 declara `eventlet>=0.18.2` sin cota superior y pip resuelve hoy eventlet 0.38.2 (verificado: `evidence/eventlet_default_resolution_py37.txt`); la constante desapareció en eventlet 0.31.0 (wheels 0.30.1 PRESENTE / 0.31.1 AUSENTE: `evidence/eventlet_already_handled_check.txt`) | Pin `eventlet==0.30.1` + `greenlet==0.4.17` (par contemporáneo a Ryu 4.34, wheels cp37 en PyPI) |
| J3 | Contenedor rc=1: `cannot import name 'ether_types' from 'ryu.lib'` (`evidence/logs/j_ether_types_import_error.log`) | La app del kit usa la import moderna `ryu.lib.ether_types`; en el sdist 4.34 el módulo es `ryu.lib.packet.ether_types` (verificado contra el sdist) | Corrección de 1 línea en la app entregada; diff en `evidence/app_diff_vs_kit.patch` (paridad con os-ken a revisar por R3) |

## 5. Arranque y verificación de escucha (sin Mininet, sin campañas)

```
2026-12-11T16:22:50Z	docker run -d --name ryu-sdn -p 127.0.0.2:16653:6653 ryu-sdn:4.34	0
2026-12-11T16:22:50Z	python3 agents/X5-ryu/scripts/check_port.py 127.0.0.2 16653 172.17.0.2  # primer HELLO: criterio xid incorrecto	1
2026-12-11T16:22:50Z	python3 agents/X5-ryu/scripts/check_port.py 127.0.0.2 16653 172.17.0.2  # HELLO OF1.3 OK	0
2026-12-11T16:22:50Z	docker compose config  # valida límites cpus=2 memory=4G	0
2026-12-11T16:22:50Z	docker top ryu-sdn > agents/X5-ryu/evidence/logs/docker_top.out	0
2026-12-11T16:22:50Z	docker stats --no-stream --format '{{.Name}} | CPU {{.CPUPerc}} | MEM {{.MemUsage}}' ryu-sdn > agents/X5-ryu/evidence/logs/docker_stats.out	0
2026-12-11T16:22:50Z	docker rm -f ryu-sdn  # teardown; imagen ryu-sdn:4.34 conservada para M0	0
```

Salida de la verificación (`evidence/logs/port_check.out`):
TCP OK 127.0.0.2:16653 · TCP OK 172.17.0.2:6653 · OFP HELLO OF1.3 OK
(version=0x04, type=0, xid propio de Ryu). Proceso dentro del contenedor
(`evidence/logs/docker_top.out`): `ryu-manager --config-file /app/ryu.conf /app/simple_switch_13.py`.
Memoria residente en reposo: 39.48 MiB (`evidence/logs/docker_stats.out`).

## 6. LOC (dimensión G)

```
2026-12-11T16:22:50Z	cloc --csv --quiet agents/X5-ryu/reference_app/ > agents/X5-ryu/loc.csv	0
```

`cloc 1.98` (instalación en §1): 1 archivo Python, 49 líneas de código, 13 comentarios,
13 líneas en blanco. Salida completa en `loc.csv`; copia de referencia del kit de M0 en
`evidence/logs/cloc_kit_input.csv` (49 código también: la corrección solo añade comentarios).

---

`LISTO` (fila final) = instalación completa y controlador verificado en escucha; el humo
Mininet (2 hosts pingall ×3, E0/E1 con pocos switches) corresponde a M0 según el plan
registrado en `smoke_test_results/README.md` (sin resultados en esta entrega).

LISTO
