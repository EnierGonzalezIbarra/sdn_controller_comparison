# smoke_test_results/ — Plan de humo de Faucet 1.10.12 (lo ejecutará M0)

## Estado de ESTA entrega (X5-FA)

Esta carpeta **no contiene resultados todavía** porque el humo con Mininet requiere el
testbed (OVS/Mininet, sin módulo kernel → `datapath_type=netdev`, D-006b) y compite por
`hw.lease`. En su lugar, X5-FA dejó verificado el ciclo **sin Mininet**: instalación desde
cero, arranque del controlador y escucha en 6653 (evidencia en `agents/X5-faucet/evidence/`).

## Plan de humo que ejecutará M0 (3 veces seguidas, criterio de aceptación X5)

Precondiciones: `./bootstrap.sh` ejecutado tras el último reinicio (D-010), OVS con
`datapath_type=netdev` activo, `hw.lease` vigente, imagen `sdn-cmp/faucet:1.10.12`
presente (o reconstruida con `scripts/build_faucet_image.py`).

```bash
# 1. Arrancar el controlador (red host; un solo perfil activo a la vez)
cd agents/X5-faucet
docker compose --profile faucet up -d
docker ps --format '{{.Names}} {{.Image}}'      # faucet sdn-cmp/faucet:1.10.12
docker logs faucet | tail -5                    # debe mostrar Faucet 1.10.12 sin errores

# 2. Humo Mininet: dos hosts en ping (CPU de datos/carga en CPU 1)
cd ../../testbed/harness
sudo taskset -c 2-5 mn --controller=remote,ip=127.0.0.1,port=6653 \
    --switch ovsk,protocols=OpenFlow13 --topo linear,2
# (en esta máquina de 2 vCPU, taskset -c 1 — D-006a; el comando exacto lo fija el arnés)
mininet> pingall      # debe ser 0 % de pérdida
mininet> exit

# 3. E0 y E1 con pocos switches, sin calentamiento (3 repeticiones seguidas)
python3 run_scenario.py --controller faucet --scenario E0 --repetition 0 --no-warmup \
    n_switches=2 container_name=faucet
python3 run_scenario.py --controller faucet --scenario E1 --repetition 0 --no-warmup \
    n_switches=5 container_name=faucet    # E1: dpN por switch → scripts/gen_faucet_config.py
```

## Criterios

- Repetición 0/1/2: `pingall` con **0 % de pérdida** y scenario `status=PASS` tres veces
  seguidas; un solo fallo ⇒ revisar antes de avanzar (no se improvisa).
- Si falla 3 veces: STATUS=BLOCKED con la causa (RB-06 §2).
- Resultados y sus hashes se guardan aquí mismo (`<UTC>_smoke_E0_r<N>.*`).

## Qué quedó verificado en esta entrega (sin Mininet)

| Comprobación | Evidencia |
| --- | --- |
| Instalación desde cero (pip en contenedor, versión exacta) | `evidence/faucet_pip_show.txt`, `evidence/faucet_version.txt` |
| `check_faucet_config` oficial valida la config de referencia | `evidence/faucet_check_config.txt` |
| Arranque del contenedor y log de Faucet sin errores | `evidence/faucet_startup_log.txt` |
| Escucha OpenFlow en 6653 (dentro del contenedor y desde el host) | `evidence/faucet_port_6653.txt` |
| Imagen construida, digest real | `evidence/image_digest.txt` |
