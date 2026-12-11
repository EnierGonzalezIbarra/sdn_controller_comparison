# smoke_test_results/ — plan de humo de os-ken 5.0.0 (ejecuta M0)

Este directorio queda PREPARADO y VACÍO de resultados: el humo de RED completo lo ejecuta M0
(cada corrida con `shared/locks/hw.lease` exclusivo y `env.json` antes/después; las campañas y
el arnés quedan serializados por M0 — el ejecutor X5 no toca el arnés). X5-OK ya verificó el
humo de CONTROLADOR (arranque + puerto 6653 + handshake OpenFlow) con evidencia en
`agents/X5-osken/evidence/` (`controller_log.txt`, `smoke_controller.txt`).

## Precondiciones (D-010: máquina efímera)

1. Tras cada reinicio: `./bootstrap.sh` desde la raíz (idempotente; reinstala cloc, tshark,
   Mininet, OVS, venv del arnés). Docker sobrevive al reinicio, las imágenes NO.
2. `mkdir -p shared/locks` y lease vigente en `shared/locks/hw.lease` (el arnés se niega a
   arrancar sin él).
3. Imagen por digest (RB-01 §7, paso humano): `docker image inspect --format '{{.Id}}' x5-osken:5.0.0`
   → registrar en `.env`/`env.json` de la corrida (la de esta sesión queda en
   `agents/X5-osken/evidence/image_digest.txt`).
4. Sin resto del stack de otro controlador activo: un solo perfil a la vez.

## Humo 1 — arranque del controlador (ya ejecutado por X5-OK, evidencia en evidence/)

```bash
docker build -t x5-osken:5.0.0 -f agents/X5-osken/Dockerfile agents/X5-osken
docker compose -f agents/X5-osken/docker-compose.yml up -d
ss -ltn | grep 6653                                   # LISTEN esperado
python3 agents/X5-osken/scripts/of_hello_probe.py     # HELLO + FEATURES_REPLY OF1.3 → PASS
docker compose -f agents/X5-osken/docker-compose.yml logs osken > smoke_1_controller.log
docker compose -f agents/X5-osken/docker-compose.yml down
```

## Humo 2 — dos hosts en ping (Mininet, 3 veces seguidas sin fallo)

```bash
cd testbed/harness
sudo taskset -c 0-1 mn --controller=remote,ip=127.0.0.1,port=6653 \
     --switch ovsk,protocols=OpenFlow13 --topo linear,2
mininet> pingall      # 0 % de pérdida esperado; repetir 3 veces (salir y re-entrar)
```

Nota D-006a: esta máquina solo tiene CPUs 0-1 → `taskset -c 0-1` (el kit docu­menta `2-5`
para el testbed con 6 núcleos; aquí se adapta y se declara en el informe de campaña).

## Humo 3 — E0 y E1 con pocos switches (3 repeticiones, sin calentamiento)

```bash
cd testbed/harness
python3 run_scenario.py --controller osken --scenario E0 --repetition 0 --no-warmup <salida>
python3 run_scenario.py --controller osken --scenario E1 --repetition 0 --no-warmup <salida>
```

## Criterio de éxito y registro

- Cero fallos en 3 repeticiones consecutivas de Humo 2 y Humo 3.
- Cada corrida deja aquí: `smoke_<n>_<qué>.log`, `env.json` de antes/después y el digest de
  imagen usado. Toda cifra producida por M0 entra en el `claims.csv` de M0 (X5-OK no reclama
  resultados de red que no ejecutó).
- Si el humo falla 3 veces: `STATUS.json` del responsable → `BLOCKED` con la causa; no se improvisa.
