# App de referencia de OpenDaylight (X5-OD) — L2Switch 4.0.2 en Chromium SR1

## Identificación

- **App de referencia (plan v1, tabla del kit):** proyecto **L2Switch** de OpenDaylight, feature
  Karaf `odl-l2switch-switch`.
- **Fuente de la app:** NO es código propio ni de terceros descargado aparte: viene **empaquetada
  dentro de la distribución oficial Chromium SR1** (`karaf-0.24.1.tar.gz`,
  sha256 `ae04baa2…9524`), en `system/org/opendaylight/l2switch/…` versión **4.0.2**.
- **Confirmación de disponibilidad (estática, previa al arranque):**
  - Listado del tarball: 78 entradas `l2switch` → `evidence/sources/tarball_l2switch_files.txt`.
  - Feature repo `features-l2switch-4.0.2-features.xml` que declara los 8 features:
    `odl-l2switch-switch`, `odl-l2switch-switch-rest`, `odl-l2switch-switch-ui`,
    `odl-l2switch-hosttracker`, `odl-l2switch-addresstracker`, `odl-l2switch-arphandler`,
    `odl-l2switch-loopremover`, `odl-l2switch-packethandler`
    → copia completa en `evidence/sources/features_l2switch_402.xml`.
  - Confirmación en runtime con `feature:list`/`feature:install` dentro del contenedor:
    ver `evidence/feature_list_l2switch.txt` y `evidence/feature_install_l2switch.txt`.

## Cómo se activa (equivalente a «la app L2» de los otros controladores)

Los controladores Python (Ryu/os-ken) reciben un fichero Python propio; ODL activa su app L2
instalando el feature Karaf dentro del contenedor en marcha:

```
/opt/opendaylight/bin/client feature:install odl-l2switch-switch
```

El instalador persiste el feature en `etc/org.apache.karaf.features.cfg` (arranques siguientes
lo cargan como boot feature). Para una instalación limpia reproducible, el Dockerfile del
artefacto deja la distribución intacta y la instalación del feature queda registrada como paso
de `install_log.md` (RB-06 §3: «ODL: L2Switch, CONFIRMAR en Chromium»).

## Configuración inicial (`04-l2switch.xml`) — decisión documentada

El kit monta `./odl/04-l2switch.xml:/opt/opendaylight/etc/opendaylight/datastore/initial/config/04-l2switch.xml`
y pide crear el XML «solo tras confirmar el nombre del módulo L2Switch en Chromium; si no
aplica, eliminar el volumen y registrar el motivo».

- **Módulo confirmado en el jar** `main-impl-4.0.2.jar`: YANG `l2switch-config@2014-05-28.yang`,
  namespace `urn:opendaylight:l2switch:l2switch-config`, container `l2switch-config`, con
  defaults `is-install-dropall-flow=true` (tabla 0, prioridad 0) — exactamente el comportamiento
  reactivo que la prueba de humo necesita (plantilla en `04-l2switch.xml.template`).
- **Decisión:** el compose de X5-OP **NO monta** el XML inicial. Motivo: el módulo tiene defaults
  correctos y el blueprint `l2switch-impl.xml` arranca sin config pre-cargada; inyectar un XML
  sin poder validar la humo de red (Mininet queda serializado por M0 y fuera de esta tarea)
  arriesga romper el arranque por un formato equivocado. La plantilla queda documentada para
  la fase de campaña, **solo si** la humo de M0 la requiere.
- Si en la humo de campaña se decide usar la plantilla, se monta como volumen y se anota el
  diff en `tuning_log.md` de X6-OD.

## Puerto y NBI

- OpenFlow 1.3: **6653** (verificado con sonda OFPT_HELLO → `evidence/of13_hello_probe.json`).
- RESTCONF/NBI para E8 (RB-06 §6): `http://127.0.0.1:8181/rests/data/network-topology:network-topology`.
- Consola Karaf: 8101 (cliente `bin/client` local dentro del contenedor).

## LOC (dimensión G)

La «app de referencia» de ODL es software de la distribución (upstream L2Switch 4.0.2): **la
fricción medida para ODL en la dimensión G es 0 líneas de código propio** — la paridad con la
app Python de Ryu (simple_switch_13) se logra con `feature:install` + defaults del módulo.
`../loc.csv` cuenta con cloc los ficheros que el agente añade/modifica respecto de la
distribución original (solo documentación y plantilla de config, separados en la tabla).
