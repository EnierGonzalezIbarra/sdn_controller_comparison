# smoke_test_results — plan que ejecutará M0 (NO ejecutado por X5-ON)

X5-ON **no ejecuta Mininet ni campañas**: M0 serializa el hardware bajo `hw.lease`
(D-005) y el proyecto está en modo exploratorio (D-008). Este directorio contiene el
plan exacto; los resultados se añadirán aquí cuando M0 ejecute el humo. Estado actual:
**PENDIENTE de ejecución por M0**.

## Plan de humo (3 veces seguidas, sin fallo)

1. Adquirir `shared/locks/hw.lease` (M0). Arrancar OVS a mano con
   `datapath_type=netdev` (D-006b) y el contenedor `onos` fijado por digest.
2. Verificar que el canal OpenFlow escucha en `127.0.0.1:6653` y que las apps están
   `ACTIVE` (`docker exec onos onos app list`).
3. Por repetición `i ∈ {0,1,2}`:

   ```bash
   cd testbed/harness
   taskset -c 1 mn --controller=remote,ip=127.0.0.1,port=6653 \
       --switch ovsk,protocols=OpenFlow13 --topo linear,2
   # mininet> pingall     -> 0 % de pérdida
   # mininet> exit
   python3 run_scenario.py --controller onos --scenario E0 --repetition "$i" --no-warmup ...
   python3 run_scenario.py --controller onos --scenario E1 --repetition "$i" --no-warmup ...
   ```

   Nota: D-006a/D-007 sustituyen `taskset -c 2-5` del RB-06 por CPU 1 (plano de datos)
   frente a CPU 0 (controlador). No hay núcleos 2–5 en esta máquina.
4. Registrar por repetición: salida de `pingall`, `ovs-ofctl dump-flows` (para comparar
   con R3), timestamp UTC, rc, y hashes de los ficheros generados. Si falla 3 veces,
   M0 declara `BLOCKED` y escala; no se improvisa.
5. Verificar que el digest del contenedor en ejecución coincide con el fijado en
   `agents/X5-onos/evidence/image_digest.txt`.

## Criterio de aceptación

- `pingall` con 0 % de pérdida en 3/3 repeticiones.
- E0 y E1 completan sin excepción con `--no-warmup`.
- Ningún parámetro cambiado respecto a `tuning_log.md`.

## Resultados

| Repetición | UTC | pingall | E0 | E1 | Evidencia |
| --- | --- | --- | --- | --- | --- |
| 0 | — | PENDIENTE | PENDIENTE | PENDIENTE | — |
| 1 | — | PENDIENTE | PENDIENTE | PENDIENTE | — |
| 2 | — | PENDIENTE | PENDIENTE | PENDIENTE | — |

Etiqueta obligatoria en todo resultado: **EXPLORATORIO (D-008)**; sin afirmación de
validez de medición.
