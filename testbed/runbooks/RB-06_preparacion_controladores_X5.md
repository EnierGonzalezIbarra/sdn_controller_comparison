# RB-06 · Preparación de cada controlador y su app de referencia (X5-C)

Por controlador C ∈ {ryu, os-ken, faucet, onos, opendaylight, tfs}. Toda la instalación es
desde cero, SOLO con documentación oficial, con bitácora «una línea por comando»
(requisito o-1 de R4 — formato fijado por M0 y NO cambiable tras G3):

```
<UTC ISO>	<comando>	<código de salida>
```

(fila final `LISTO` cuando el humo pasa: la cuenta de filas es `install_steps` y `LISTO`
final activa `install_success=1` — contrato schema_expected tabla 4).

## 1. Arrancar el controlador (red host, núcleos 0–1)

```bash
cd testbed/controllers
docker compose --profile ryu up -d          # ejemplo; perfil por controlador
docker ps --format '{{.Names}} {{.Image}}'  # verificar imagen=digest de RB-01 §7
```

Ryu 4.34 arranca con `RYU_HUB_TYPE=eventlet` (variable controlada de H1). os-ken 5.0.0 con
`OSKEN_HUB_TYPE=native`. Si el arranque de os-ken por módulo (`python -m osken.cmd.manager`)
falla, probar el punto de entrada documentado por OpenStack y anotar la corrección en la
bitácora — NUNCA cambiar de versión sin enmienda de M0.

## 2. Humo (tres veces seguidas, sin fallo — criterio de aceptación X5)

```bash
cd testbed/harness
sudo taskset -c 2-5 mn --controller=remote,ip=127.0.0.1,port=6653 --switch ovsk,protocols=OpenFlow13 --topo linear,2
mininet> pingall            # debe ser 0 % de pérdida
mininet> exit
```

Si el humo falla 3 veces: STATUS=BLOCKED con la causa (no se improvisa).

## 3. Apps de referencia (paridad obligatoria, revisa R3)

| C | App | Fuente en el kit |
| --- | --- | --- |
| Ryu | `simple_switch_13` OF1.3 | `controllers/ryu_app/` |
| os-ken | la MISMA app, imports `osken` | `controllers/osken_app/` |
| Faucet | YAML 1 VLAN | `controllers/faucet/faucet.yaml` (X5-FA replica `dp_id` por switch para E1) |
| ONOS | `org.onosproject.fwd` reactivo | `controllers/onos/README.md` |
| ODL | L2Switch, CONFIRMAR en Chromium | `controllers/odl/README.md` |
| TFS | servicio L2 por API (VM aparte) | `controllers/tfs/README.md` + RB-04 |

## 4. LOC y fricción (dimensión G, insumo de X9)

```bash
cloc controllers/ryu_app/ controllers/osken_app/ --csv > loc.csv   # por agente X5-C
```

## 5. Afinación: presupuesto MÁXIMO de 4 h, igual para todos (plan v1)

Cada cambio (heap, GC, sysctl, parámetros del hub) va a `tuning_log.md` con su motivo y su
hash de diff. Lo que no está en `tuning_log.md` no existió. Sin afinación adicional tras G3.

## 6. E8: definir la URL de la NBI de cada controlador

Registrar en el config de campaña de X6-C, p. ej.:
- ONOS: `http://127.0.0.1:8181/onos/v1/devices` (auth: onos/rocks — usar `-a` de wrk, anotado)
- ODL: `http://127.0.0.1:8181/rests/data/network-topology:network-topology`
- TFS: `http://<vm>:8181/context` (anotado en `param_extra=endpoint=/context;`)
- Ryu/os-ken/faucet: la NBI que expongan por defecto; si no exponen REST, la celda se
  reporta «no aplica» (no se inventa una API).

## 7. Criterios de salida por controlador
- [ ] `install_log.md` (formato de arriba) → `install_steps`
- [ ] instalación repetible desde cero con un script (el Dockerfile + compose lo son)
- [ ] humo 3× sin fallo; E0 y E1 con pocos switches vía `run_scenario.py --no-warmup`
- [ ] `loc.csv`, `tuning_log.md`, configs y digests
