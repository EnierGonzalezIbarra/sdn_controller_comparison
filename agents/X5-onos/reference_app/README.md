# App de referencia — ONOS 2.7.0 (X5-ON)

## Decisión

Se usa la **app de reenvío reactiva incluida en la distribución oficial** de ONOS 2.7.0
(`org.onosproject.fwd`, Reactive Forwarding), tal como prescribe el plan v1 (tabla de
apps: «ONOS | Aplicación de reenvío reactivo incluida, o intents proactivos») y el kit
`testbed/controllers/onos/README.md`. No se compila una app propia: la imagen oficial
`onosproject/onos:2.7.0` ya contiene `fwd` junto con `openflow-base`, `host` y `lldp`.
Esto maximiza la paridad funcional con `simple_switch_13` de Ryu/os-ken (misma semántica:
`PACKET_IN` → instalación reactiva de flujos OpenFlow 1.3).

## Activación

La activación se hace en el arranque mediante la variable `ONOS_APPS` del compose
(`ONOS_APPS=drivers,openflow-base,host,lldp,fwd`) y, de forma redundante y reproducible,
mediante el script `activate_apps.sh` (CLI Karaf en `127.0.0.1:8101`). El orden de
activación es el del kit: `openflow-base` → `host` → `lldp` → `fwd`.

```bash
# desde el contenedor onos (CLI onos/karaf)
app activate org.onosproject.openflow-base
app activate org.onosproject.host
app activate org.onosproject.lldp
app activate org.onosproject.fwd
```

`ONOS_APPS` usa los nombres cortos que la distribución resuelve a esos mismos
identificadores. La verificación se hace con `app list` (estado `ACTIVE`).

## Alternativa (NO ejecutada; documentada para el plan)

Si el humo reactivo fallara tres veces seguidas, la alternativa prevista en el plan v1
es instalar flujos proactivos mediante la API de intents (`IntentService`) con una app
propia. **No se ha activado**: el humo lo ejecutará M0 (D-008, modo exploratorio).
Cualquier cambio de app después de la puerta G3 exigiría enmienda de M0.

## Puertos (para X6 y E8)

| Servicio | Puerto | Uso |
| --- | --- | --- |
| OpenFlow | 6653 | canal de control, red host |
| REST NBI | 8181 | `http://127.0.0.1:8181/onos/v1/devices` (auth `onos`/`rocks`, `-a` de wrk) |
| CLI Karaf | 8101 | activación de apps y diagnóstico |

## Fuentes

- Kit de M0: `testbed/controllers/onos/README.md` (sha256 en `inputs.json`).
- ONOS 2.7.0: repositorio oficial `https://github.com/opennetworkinglab/onos` a
  commit `a821487ebbac55f2d7703e9dc36839ae60800288` (congelado en `versions.lock.yaml`).
