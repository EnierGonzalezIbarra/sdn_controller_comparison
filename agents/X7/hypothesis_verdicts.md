# Veredictos de hipótesis — **MODO EXPLORATORY** (D-008)

Reglas aplicadas: `agents/X7/analysis_plan.md` §4 (firma e6032657…). Sin aislamiento demostrado (D-006a/D-007), los veredictos son exploratorios y no pueden alimentar afirmaciones de validez en G4/G5.

## H1 — NO CONCLUYENTE (sin pares PACKET_IN→FLOW_MOD por xid)

- Causa verificada en los crudos: los PACKET_IN capturados tienen `xid=0` (salida del datapath userspace de OVS) y los FLOW_MOD xids distintos; Faucet no emite PACKET_IN (instala flujos proactivos). El criterio pre-registrado exige emparejar por xid, por lo que NO se calcula latencia: no se cambia el criterio después de ver los datos.

## H3 (Faucet arranque en frío) — NO CONCLUYENTE (n<10)
- medianas E0 t_ready_s: faucet=0.001, opendaylight=0.001, os-ken=0.001, ryu=0.001
- n=5 por celda (D-009): potencia insuficiente para la regla §4; no se declara apoyada ni refutada.

## H2 (ONOS/ODL) — NO CONCLUYENTE: ONOS BLOCKED sin imagen; ODL medido pero sin comparación Java completa (n<10)
## H4 (TFS) — NO CONCLUYENTE con causa registrada: TFS BLOCKED (X5-TF), sin filas tfs en ninguna tabla (coherencia con la matriz aplicada)

_Generado por analyze_exploratory.py; toda cifra trazable a tables/*.csv._
