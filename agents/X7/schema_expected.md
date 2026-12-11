# Esquema esperado de entrada (contrato X7 ← X6/arnés X4)

Contrato que M0 entregará a X4. X7 no calcula nada hasta recibir datos con ESTE esquema. Coherente con E0–E8 del plan v1: latencia medida fuera del controlador con **tshark en el canal OpenFlow** (delta `PACKET_IN`→`FLOW_MOD`/`PACKET_OUT` por `xid`) y recursos muestreados con **psutil a 1 Hz**. Formato de entrega: CSV UTF-8 (opcionalmente Parquet, misma columna de nombres y tipos).

## Convenciones globales

- **Zona horaria:** todas las marcas de tiempo en UTC, ISO 8601 con microsegundos, sufijo `Z` (p. ej. `2026-12-18T09:30:00.123456Z`).
- **Unidades** (implícitas en el nombre de columna): `_ms` milisegundos, `_s` segundos, `_mb` megabytes (10^6 bytes), `_pct` porcentaje, `_mbps` megabits/s, `_flps` flujos/s, `_pkt_s` paquetes/s. Los CONTEOS (nº de pasos, paquetes perdidos, errores de log) y los BINARIOS (`install_success`) van sin sufijo y como enteros (0/1 para el binario).
- **Faltantes:** celda vacía, nunca `NaN`, `NA`, `-1` ni `0` como centinela.
- **Rótulos cerrados:** `controller` ∈ {`ryu`, `os-ken`, `faucet`, `onos`, `opendaylight`, `tfs`} (versiones congeladas en `versions.lock.yaml`); `scenario` ∈ {`E0`…`E8`}; `repetition` ∈ 0–29 (entero).

## Tabla 1 — `runs.csv` (una fila por corrida)

| Columna | Tipo | Descripción |
| --- | --- | --- |
| `run_id` | texto | Identificador único de corrida: `{controller}_{scenario}_r{repetition:02d}_{yyyymmddThhmmssZ}` |
| `controller` | texto | Rótulo cerrado (arriba) |
| `scenario` | texto | `E0`–`E8` |
| `repetition` | entero | 0–29 |
| `param_n_switches` | entero | Solo E1 (1/10/50/100/200); vacío en otros |
| `param_n_flows` | entero | Solo E3 (1000/10000/100000); vacío en otros |
| `param_mode` | texto | Solo E2 (`latency` \| `saturation`); vacío en otros |
| `param_extra` | texto | Pares `k=v;` con parámetros restantes (p. ej. `hub=eventlet;`), sin espacios |
| `started_at` / `ended_at` | texto ISO | Inicio y fin de la ventana de medición (UTC) |
| `warmup_s` | número | Calentamiento aplicado (plan v1: 30 s), en segundos |
| `status` | texto | `ok` \| `discarded` \| `crashed` |
| `discard_reason` | texto | Vacío si `ok`; si no, uno de: `throttling`, `foreign_load`, `incomplete_capture`, `uninduced_crash`, `off_protocol` (criterios en analysis_plan.md §5) |
| `env_fingerprint` | texto | SHA-256 del `collect_env.sh` de la corrida (CPU, kernel, OVS, digests de imágenes) |

Reglas: si `status` ≠ `ok`, la fila SE CONSERVA (no se borra) y sus filas hijas pueden existir o no; X7 decide según §5 del analysis_plan. `controller` y `scenario` combinados con la matriz de aplicabilidad del plan v1 definen qué celdas existen (p. ej. NO debe haber filas `tfs`+`E2`).

## Tabla 2 — `resource_samples.csv` (psutil a 1 Hz, una fila por muestra)

| Columna | Tipo | Descripción |
| --- | --- | --- |
| `run_id` | texto | FK a `runs.csv` |
| `ts` | texto ISO | Marca de tiempo UTC de la muestra (muestreo a 1 Hz, jitter tolerado ≤ 0,1 s; huecos > 10 % activan descarte por `incomplete_capture`) |
| `rss_mb` | número | RSS del proceso del controlador (MB) |
| `cpu_pct` | número | CPU del proceso (%) |
| `threads` | entero | Nº de hilos |
| `fds` | entero | Descriptores de fichero abiertos |

## Tabla 3 — `of_events.csv` (tshark en el canal OpenFlow, una fila por mensaje)

| Columna | Tipo | Descripción |
| --- | --- | --- |
| `run_id` | texto | FK a `runs.csv` |
| `ts` | texto ISO | Marca de tiempo de la trama capturada (reloj del host capturador, UTC, µs) |
| `frame_no` | entero | Nº de trama en el pcap de la corrida |
| `msg_type` | texto | `PACKET_IN` \| `FLOW_MOD` \| `PACKET_OUT` \| `HELLO` \| `FEATURES_REPLY` \| `ERROR` |
| `xid` | entero | `xid` de OpenFlow; ES LA CLAVE DE EMPAREJAMIENTO para calcular latencias |
| `dp_id` | texto | Datapath ID del switch (hex) |

La latencia packet-in→flow-mod la calcula X7 como `ts(FLOW_MOD con xid X) − ts(PACKET_IN con xid X)`; X4 NO la pre-calcula (una sola fuente de verdad y el mismo reloj para todos los controladores). Para E0/E1/E5/E8, los eventos `HELLO`/`FEATURES_REPLY` por `dp_id` permiten derivar «tiempo hasta que todos están conectados» y «tiempo hasta listo».

## Tabla 4 — `scenario_metrics.csv` (métricas crudas de escenario, una fila por repetición y métrica)

Para las métricas que no salen de las tablas 2–3 (throughput iperf3, ping, wrk/hey, conteos `ovs-ofctl`):

| Columna | Tipo | Descripción |
| --- | --- | --- |
| `run_id` | texto | FK a `runs.csv` |
| `metric` | texto | `t_ready_s` (E0), `rss_rest_mb` (E0), `install_steps` (E0), `install_success` (E0), `t_all_switches_s` (E1), `latency_ms` (E2, una fila por emparejamiento xid), `pkt_in_rate_pkt_s` (E2), `flow_mod_rate_flps` (E3), `t_total_s` (E3), `flow_count_ratio` (E3), `t_reconverge_ms` (E4), `pkts_lost_reconverge` (E4), `t_restore_ms` (E5), `pkts_lost` (E5), `throughput_tcp_mbps` / `throughput_udp_mbps` / `rtt_first_ms` (E6), `log_errors_warning` / `log_errors_error` / `log_errors_critical` (E7), `rest_p50_ms` / `rest_p95_ms` / `rest_p99_ms` / `rest_err_pct` (E8) |
| `value` | número | Valor crudo en la unidad de la métrica; entero para las métricas de conteo y 0/1 para `install_success` |
| `source` | texto | Herramienta de origen: `tshark` \| `psutil` \| `iperf3` \| `ping` \| `wrk` \| `ovs-ofctl` \| `time` \| `logs` |

Definiciones exactas de las métricas de conteo y del binario (coherentes con analysis_plan.md §1; añadidas en v1.1 por hallazgo M-1 de R4):

- `install_steps` (E0, enteros, `source=logs`): nº de comandos registrados en la bitácora de instalación desde el inicio hasta la marca «listo» del controlador.
- `install_success` (E0, 0/1, `source=logs`): 1 si la instalación alcanza «listo» dentro del presupuesto de la corrida, 0 si fracasa; en 0, la corrida se marca `crashed`/`discarded` según §5 del plan y sus otras métricas E0 pueden faltar.
- `pkts_lost_reconverge` (E4, entero, `source=ping`): nº de paquetes perdidos durante la ventana de reconvergencia (pérdida sobre `ping` continuo con marca de tiempo, entre la inducción del evento y la reconvergencia). Distinto de `pkts_lost` de E5 (ventana de reinicio).
- `log_errors_warning` / `log_errors_error` / `log_errors_critical` (E7, enteros, `source=logs`): conteo de entradas del log del controlador por nivel de severidad dentro de la ventana de la corrida; niveles cerrados {`warning`, `error`, `critical`}, una fila por corrida y nivel (nivel ausente = fila con 0, no vacío, porque son conteos observables).

## Validaciones que X7 ejecuta al recibir (y que X4 debería respetar)

1. `run_id` únicos; toda fila de tablas 2–4 tiene FK válida a `runs.csv`.
2. Sin filas fuera de la matriz de aplicabilidad (plan v1); `repetition` en 0–29.
3. `of_events.csv`: para cada `PACKET_IN` con `xid` existe a lo sumo un `FLOW_MOD` con el mismo `xid` en la misma corrida; xids repetidos dentro de una corrida se reportan (no se silencian).
4. Monotonía temporal dentro de cada `run_id`; `started_at` ≤ `ts` ≤ `ended_at` en todas las tablas hijas.
5. `resource_samples.csv`: ≈ 1 fila/s por corrida; huecos > 10 % señalados en el informe de X4.
6. Métricas de conteo y binario (v1.1): `install_steps`/`install_success` solo en E0, `pkts_lost_reconverge` solo en E4, `log_errors_*` solo en E7; `install_success` ∈ {0, 1}; los niveles de `log_errors_*` son cerrados y la fila con valor 0 debe existir (conteo observable), no omitirse.

**Qué NO debe entregar X4 a X7:** medias, percentiles, ICs o cualquier agregado; gráficas; datos «limpiados» (descartes como filas borradas). El análisis y los agregados se calculan solo en X7 con `scripts/stats.py`, y los descartes se declaran (no se eliminan) en `runs.csv`.
