# reference_app/ — App de referencia de Faucet (X5-FA)

Faucet no recibe una aplicación externa: su lógica de reenvío L2 (aprendizaje de MAC,
tabla `src_table`/`flood_table`) es interna del controlador (módulo `valve`) y se
comporta según un **archivo de configuración declarativa YAML**. La «app de referencia»
del plan v1 («configuración YAML con una VLAN y aprendizaje de MAC propio») es por tanto
este `faucet.yaml`: configuración idéntica línea a línea a la del kit de M0
(`testbed/controllers/faucet/faucet.yaml`, declarado en `inputs.json`); la única
diferencia de bytes es el bloque de comentarios de trazabilidad que encabeza el archivo.

## Qué contiene

| Archivo | Papel |
| --- | --- |
| `faucet.yaml` | Configuración de referencia: una VLAN (`vid 100`), un datapath de plantilla con 4 interfaces en `native_vlan`. |
| `README.md` | Estas notas. |

## Validación contra la documentación oficial

Claves usadas, todas documentadas en https://docs.faucet.nz/en/latest/configuration.html
(copia en `evidence/sources/configuration_rst_1.10.12.txt`, extraída del tag congelado
1.10.12) y en el ejemplo oficial `etc/faucet/faucet.yaml` del mismo tag
(`evidence/sources/faucet_yaml_example_1.10.12.txt`):

- `version` — entero, valor por defecto 2; «2 is the only supported version» (nivel superior).
- `vlans.<nombre>.vid` — «The vid for the vlan» (nivel VLAN).
- `dps.<nombre>.dp_id` — «The OFP datapath-id»; «may be specified as an integer or hex
  string (beginning with 0x)» → `0x0000000000000001` es válida.
- `dps.<nombre>.hardware` — por defecto «Open vSwitch»; se fija explícito.
- `dps.<nombre>.interfaces.<puerto>.name` y `.native_vlan` — nivel interfaz.

La verificación funcional la ejecuta el **validador oficial** `check_faucet_config` 1.10.12
dentro del contenedor (evidencia: `evidence/faucet_check_config.txt`).

## Notas de la app fija (para R3 y X6)

1. **Sin código añadido.** No hay ningún archivo Python propio: la paridad con
   `simple_switch_13` de Ryu/os-ken se establece por funcionalidad (una VLAN, aprendizaje
   L2, inundación), no por líneas de código equivalentes. Esto es lo que el plan v1 fija
   para Faucet y así lo revisa R3.
2. **dp_id por switch (E1).** El comentario del kit («X5-FA genera un dp_id por switch»)
   se cumple con `scripts/gen_faucet_config.py`: genera `data/processed/faucet_dp<N>.yaml`
   replicando el bloque `dps` con `dp_id: 0x…000N` y nombre `dpN`, sin tocar el resto.
   El kit central se monta read-only en `/etc/faucet` y M0 elige el archivo por corrida.
3. **Puertos.** OpenFlow 6653 (por defecto de Ryu/os-ken, ver `etc/faucet/ryu.conf` del
   tag: «ofp-tcp-listen-port=6653» comentado = valor por defecto); Prometheus 9302
   (`FAUCET_PROMETHEUS_PORT`, documentado). El kit hace `EXPOSE 6653 9497`: 9497 no es
   ningún puerto por defecto documentado de Faucet 1.10.12 (diff documentado en el
   Dockerfile de este directorio, que usa 6653 y 9302).
4. **NBI para E8 (RB-06 §6).** Faucet 1.10.12 no expone REST: su única interfaz norte por
   defecto es **Prometheus** (`:9302/metrics`, sólo lectura de métricas), que no sirve para
   el escenario E8 (escritura por NBI). La celda E8 de Faucet se reporta «no aplica»,
   tal como prevé RB-06 («si no exponen REST, la celda se reporta "no aplica"»).
5. **Recarga de configuración.** Faucet aplica cambios de `faucet.yaml` por señal HUP sin
   reiniciar (documentación «Applying configuration updates»); no se usa en las campañas.
