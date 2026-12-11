# Kit de testbed — «Ryu vs. controladores SDN en 2026»

Preparado por M0 como **input** para las tareas X3–X6 (fases F2–F4, bloqueadas en el entorno de
orquestación según `shared/decisions.md` D-001). Todo el contenido de este directorio es una
**especificación ejecutable**: los agentes X3 (testbed), X4 (arnés), X5-C (controladores) y
X6-C (campañas) deben **validarlo, adaptarlo y ejecutarlo en el testbed real**, y someter sus
propios entregables a la cadena de revisión (R2/R3/R4) del plan v2. Ningún script aquí sustituye
a un entregable aprobado.

## Fuentes de verdad que este kit respeta

| Fuente | Uso en el kit |
| --- | --- |
| `shared/plan_v1.md` | Escenarios E0–E8, dimensiones C–F, testbed de un escritorio, protocolo estadístico |
| `shared/versions.lock.yaml` (2026-12-10) | Versiones congeladas: Ryu 4.34, os-ken 5.0.0, Faucet 1.10.12, ONOS 2.7.0, ODL Chromium, TFS v8.0.0 |
| `agents/X7/schema_expected.md` (firma `e6032657…`) | Contrato de datos: 4 tablas CSV, unidades, rótulos cerrados, matriz de aplicabilidad |
| `agents/X7/analysis_plan.md` (pre-registro) | Descartes §5 (motivos cerrados), calentamiento 30 s, repeticiones, umbrales |
| `shared/rubric.md` v1.1 | Bitácora de instalación «una línea por comando» para `install_steps` (requisito o-1 de R4) |

## Orden de ejecución en el testbed

```
RB-01 → RB-02 → RB-03 ┐
RB-04 (VM TFS, en paralelo)          X3 → revisión R2
RB-05 (validación del arnés)         X4 → revisión R2
RB-06 (preparación controladores)    X5-C → revisión R3
        [puerta G2: M0 confirma humo E0/E1 + aislamiento]
        [puerta G3: HUMANO — piloto 5 reps, nº de repeticiones final]
RB-07 (campaña E0–E8)                X6-C → revisión R4
RB-08 (análisis X7 + seguridad X8)   X7, X8 funcional
```

## Contenido

```
testbed/
├── provision/
│   ├── 00_bootstrap.sh          Instalación desde cero (Ubuntu 22.04): Mininet, OVS, tshark, docker, iperf3…
│   ├── collect_env.py           Genera env.json + env_fingerprint (sha256) por corrida
│   └── isolation_test.py        Demuestra el aislamiento núcleos 0–1 vs 2–5 con umbral escrito antes de medir
├── controllers/
│   ├── docker-compose.yml       Un controlador a la vez (profiles), cpuset 0–1, 2 CPU, 4 GB, red host
│   ├── Dockerfile.{ryu,osken,faucet,onos,opendaylight}
│   ├── ryu_app/simple_switch_13.py        App de referencia (OpenFlow 1.3)
│   ├── osken_app/simple_switch_13.py      Misma app sobre os-ken (hub native)
│   ├── faucet/faucet.yaml                 Config YAML de referencia (1 VLAN)
│   ├── odl/README.md  · onos/README.md    Notas de heap fijo y apps de referencia
│   └── tfs/README.md                      El caso especial: VM aparte con MicroK8s, no contenedor
├── harness/                     Arnés X4 (módulos según plan v2 §3 X4)
│   ├── schema.py                Contrato de datos de schema_expected.md (validadores + escritores CSV)
│   ├── capture.py               tshark sobre el canal OpenFlow (pcap → of_events.csv)
│   ├── sampler.py               psutil a 1 Hz → resource_samples.csv (detección de huecos >10 %)
│   ├── pairing.py               Criterio de emparejamiento PACKET_IN→FLOW_MOD por xid (QA, NO emite latencias)
│   ├── orchestrator.py          Ciclo de vida de una corrida (env.json antes/después, status, descartes)
│   ├── scenarios/               E0.py … E8.py (implementaciones parametrizadas por controlador)
│   ├── topology.py              Wrapper de Mininet (`mn --controller=remote … --switch ovsk,protocols=OpenFlow13`)
│   ├── synthetic_controller.py  Controlador OpenFlow sintético con retardo conocido (validación X4)
│   ├── synthetic_switch.py      Switch sintético que dispara PACKET_IN (compañero del anterior)
│   ├── run_scenario.py          CLI de una corrida
│   ├── validate_synthetic.py    Experimento de validación: retardo conocido vs medido, IC del error
│   ├── requirements.txt
│   └── tests/test_harness.py    pytest (corre en cualquier Python 3.10+, sin Mininet)
├── campaign/
│   ├── hw_lease.sh              Adquisición/liberación exclusiva de shared/locks/hw.lease
│   ├── campaign_runner.py       Matriz de corridas por controlador: orden aleatorizado (semilla), calentamiento 30 s, repeticiones, descartes
│   └── contamination.py         Monitor de contaminación (carga ajena, temperatura, reloj) → contamination_log.csv
└── runbooks/
    ├── RB-01_provisionamiento.md
    ├── RB-02_caracterizacion_aislamiento.md
    ├── RB-03_decision_generador_carga.md
    ├── RB-04_vm_tfs.md
    ├── RB-05_validacion_arnes.md
    ├── RB-06_preparacion_controladores_X5.md
    ├── RB-07_campana_E0_E8_X6.md
    └── RB-08_analisis_y_seguridad.md
```

## Reglas que el kit ya fija (no renegociar en el testbed sin enmienda)

1. **Latencia packet-in→flow-mod NO se pre-calcula en el arnés.** El arnés entrega `of_events.csv`
   (tabla 3 del contrato); la latencia la calcula X7 con `ts(FLOW_MOD) − ts(PACKET_IN)` por `xid`.
   `pairing.py` solo produce métricas de QA de emparejamiento para el `validation_report`.
2. **Descartes** solo con los cinco motivos cerrados de `analysis_plan.md` §5, conservando la fila
   `discarded` y el motivo; nunca por valores extremos del resultado.
3. **Aplicabilidad:** `tfs` solo en E0, E1, E3 (servicio), E5 y E8; sin filas `tfs`+`E2`.
4. **Reloj único:** todas las tablas en UTC ISO 8601 con `Z` y microsegundos; `started_at ≤ ts ≤ ended_at`.
5. **Una corrida a la vez** bajo `hw.lease` exclusivo; el arnés se niega a arrancar sin lease vigente.
6. **Imágenes por digest** y cgroup límites idénticos (2 CPU, 4 GB, cpuset 0–1) para todos los
   controladores; heap JVM fijo (`-Xms = -Xmx`) para ONOS y OpenDaylight.
