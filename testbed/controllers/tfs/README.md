# TeraFlowSDN v8.0.0 — el caso especial (no contenedor)

TeraFlowSDN **no corre en el docker-compose** de este kit: su guía oficial exige MicroK8s v1.29.15
en una máquina con 4 núcleos y 8 GB de RAM (plan v1 §«Preparación del testbed»), por lo que el
plan lo mide en una **VM aparte**. El runbook completo está en `runbooks/RB-04_vm_tfs.md`.

## App de referencia (plan v1)
- **Aprovisionamiento de un servicio L2 mediante su API**, con Ryu como backend OpenFlow
  (el driver `src/device/service/drivers/ryu` está en master; versions.lock.yaml).
- Matriz de aplicabilidad: TFS solo en **E0, E1, E3 (servicio), E5 y E8**; **E2/E4/E6/E7 no se
  miden por diseño** (no implementa learning switch reactivo; hipótesis H4 del plan v1).

## Versiones
- Tag congelado `v8.0.0` (GitLab, commit `05ecc5eb…`), creado 2026-11-11 (versions.lock.yaml).
- Desplegar EXACTAMENTE ese tag (`git checkout v8.0.0` en el clon de la VM), no `master`.

## Métricas E8 para TFS
- La NBI de TFS es gRPC/REST de su propia API de contexto: para E8 se usa su endpoint REST de
  context (`/context`) con `wrk`/`hey` igual que para los demás controladores, y se anota en
  `param_extra=endpoint=/context;` (contrato schema_expected.md, tabla 1).
