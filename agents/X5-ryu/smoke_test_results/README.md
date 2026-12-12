# smoke_test_results/ — Plan de prueba de humo (a ejecutar por M0)

**Estado: SIN RESULTADOS.** Esta carpeta la prepara X5-RY y la ejecuta M0 (la tarea de X5-RY
excluye explícitamente Mininet y campañas). Cuando M0 la ejecute, depositará aquí las salidas
reales (una carpeta o archivos por repetición) y actualizará `install_log.md`/STATUS según
el contrato de X7.

## Imagen bajo prueba

- Imagen construida por X5-RY: `ryu-sdn:4.34`
- Digest real (`docker image inspect --format '{{.Id}}'`):
  `sha256:97e428e3bcef1d72d09a0128da10fb72dd49d34a29ac7e74048dde784178b289`
  (copiado en `agents/X5-ryu/evidence/image_digest.txt`)
- Base: `python:3.7-slim@sha256:b53f496ca43e5af6994f8e316cf03af31050bf7944e0e4a308ad86c001cf028b`
  (digest observado en `evidence/logs/docker_build.log`, no inventado)
- Arranque verificado por X5-RY (TCP + handshake OpenFlow 1.3 HELLO; sin Mininet):
  `evidence/logs/port_check.out`, `evidence/logs/docker_run_container.log`.

## 1. Arrancar el controlador (RB-06 §1)

```bash
cd agents/X5-ryu
docker compose build                 # reconstruye desde cero si se quiere validar repetibilidad
docker compose up -d ryu-sdn         # publica 6653:6653; límites 2 CPU / 4 GB
docker ps --format '{{.Names}} {{.Image}} {{.Ports}}'
```

Nota para M0: durante la preparación de X5-RY el puerto 6653 del host estuvo ocupado por
otros procesos del arnés/otros X5-C (sintético de X4 y contenedor `odl-x5`); si sigue ocupado,
liberarlo antes de `docker compose up` o ajustar SOLO el puerto publicado del host
(el puerto interno del controlador es 6653 y no se cambia).

## 2. Humo Mininet: dos hosts, pingall — 3 veces seguidas sin fallo

```bash
cd testbed/harness
sudo taskset -c 2-5 mn --controller=remote,ip=127.0.0.1,port=6653 \
     --switch ovsk,protocols=OpenFlow13 --topo linear,2
mininet> pingall          # criterio: 0 % de pérdida
mininet> exit
```

Repetir el ciclo (levantar Mininet → pingall → salir) **3 veces seguidas**; si falla en
cualquiera de las 3, STATUS de X5-ryu vuelve a revisión con la causa (RB-06 §2: no se improvisa).
En esta máquina sin módulo kernel de OVS, el switch usa datapath userspace
(`datapath_type=netdev`, D-006b).

## 3. E0 y E1 con pocos switches (arnés de X4, sin calentamiento)

```bash
cd testbed/harness
sudo taskset -c 2-5 python run_scenario.py --controller ryu --scenario E0 --repetition 0 --no-warmup
sudo taskset -c 2-5 python run_scenario.py --controller ryu --scenario E1 --repetition 0 --no-warmup
```

Con `hw.lease` vigente y `env.json` antes/después de cada corrida (D-009). Los resultados
de E0/E1 de esta fase son de comprobación, no de la campaña (esa es X6-C tras G3).

## 4. Lo que M0 debe encontrar si todo va bien

- Contenedor `ryu-sdn` Up con imagen `ryu-sdn:4.34`; `docker logs ryu-sdn` muestra
  `loading app /app/simple_switch_13.py` y `instantiating app ... of SimpleSwitch13`.
- `pingall` = 0 % de pérdida en las 3 repeticiones.
- Las PACKET_IN del humo quedan en el canal OpenFlow; el emparejamiento
  `ts(FLOW_MOD) − ts(PACKET_IN)` por `xid` lo calcula X7 a partir de `of_events.csv`
  (el arnés no emite latencias).

## 5. Cierre

Tras el humo, M0 registra el resultado en `smoke_test_results/` (p. ej. `smoke_<UTC>.log`
con la salida de pingall) y, si pasa 3×, la fila `LISTO` de `install_log.md` queda
confirmada para `install_success=1` del contrato de X7.
