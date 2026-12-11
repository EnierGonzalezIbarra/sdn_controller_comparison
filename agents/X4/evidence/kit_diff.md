# Diff documentado sobre el kit de M0 (X4 → testbed/harness)

Registro de correcciones aplicadas por X4 al kit (D-005: el kit es INPUT; toda corrección
se documenta con diff y motivo). Fecha: 2026-12-11 (UTC).

## 1. `topology.py` — forzar datapath userspace (D-006b)

- **Síntoma real:** sin módulo kernel `openvswitch` (núcleo 6.18.65+ de Cloud Shell, sin
  `/lib/modules`), los bridges que `mn` crea con `datapath_type=system` fallan
  (`failed to open datapath of type system`) y NO hay tráfico OpenFlow capturable.
  `ovs-ofctl show s1` → «s1 is not a bridge or a socket».
- **Corrección:** `_force_netdev_datapath()` en `Mininet.__init__`: en cuanto `ovs-vsctl
  list-br` muestra cada bridge, se fuerza `set bridge sN datapath_type=netdev`; el ofproto
  se reabre y ovs-vswitchd reintenta la conexión con el controlador.
- **Verificación M0/X4:** con controlador sintético en 6653, una corrida E4 termina
  `status=ok` con `capture_qa.json.frames_openflow_kept > 0` (eventos HELLO reales en
  `of_events.csv`); antes de la corrección era 0.

## 2. `scenarios.py` — e1 leía stdin en vez de stdout

- **Síntoma real:** `mn.p.stdin.readline()` sobre un stream de solo escritura →
  `UnsupportedOperation: not readable`; TODA corrida E1 moría como `uninduced_crash`.
- **Corrección:** `mn.p.stdout.readline()`.

## 3. `scenarios.py` — RSS de contenedor ausente no debe tumbar la corrida

- **Síntoma real:** en humo sin contenedor real, `controller_pid(None)` lanzaba
  `TypeError` y la corrida terminaba `crashed` aunque la topología y la captura fueran válidas.
- **Corrección:** el bloque psutil/RSS de `e0`/`e1` va en try/except y registra
  `ctx.notes["rss_rest_mb_error"]`; la métrica se omite (no se simula) cuando no hay contenedor.

## 4. `collect_env.py` (provision) — fingerprint inmutable

- **Síntoma real:** `fingerprint()` incluía `collected_at_utc`, `load_avg_1m` y
  `temperature_c`; como cambian SIEMPRE dentro de una corrida, `orchestrator.run_one`
  descartaba todas las corridas como `off_protocol`.
- **Corrección:** el fingerprint canónico solo incluye campos inmutables del protocolo
  (kernel, OS, CPU, versiones de OVS/tshark/mn, digests de imágenes Docker); el reloj y
  la carga siguen en `env_before.json`/`env_after.json` para el control de contaminación.

## 5. `hw_lease.sh` (campaign) — no truncar el lease ocupado

- `exec 9>"$LEASE"` truncaba el archivo antes de comprobar `flock`, borrando el mensaje
  del titular vigente; ahora `exec 9>>"$LEASE"`.
