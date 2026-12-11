# tuning_log.md — X5-osken (os-ken 5.0.0)

Fecha: 2026-12-11 (UTC). Presupuesto de afinación del plan v1: máx. 4 h, igual para todos.

## Resultado: SIN AJUSTES

No se modificó ningún parámetro del controlador, del contenedor ni del sistema. Motivo:

1. **Límites ya fijados por M0.** El compose del kit (replicado en `agents/X5-osken/docker-compose.yml`)
   impone los límites idénticos del plan v1: 2 CPU (`cpuset: 0-1`, `cpus: 2.0`), 4 GB de RAM
   (`memory: 4g`, `memswap_limit: 4g`), red host y `restart: "no"`. Afinar cuotas fuera de esos
   límites rompería la equidad entre controladores (dimensión E, revisa R3).
2. **Hub ya fijado por el kit.** `OSKEN_HUB_TYPE=native` (hub por defecto de os-ken desde 3.0.0).
   En 5.0.0 eventlet fue eliminado del release (decisión G1 de `shared/decisions.md`), por lo que
   no existe alternativa eventlet que afinar: el contraste H1 con hub eventlet requeriría la
   comparación secundaria con os-ken 4.2.2 (`Dockerfile.osken --build-arg OSKEN_VERSION=4.2.2`),
   FUERA DEL ALCANCE de X5-OK y sujeta a enmienda de M0.
3. **Sin heap ni GC que fijar.** El heap fijo `-Xms = -Xmx` es requisito de las plataformas Java
   (ONOS/OpenDaylight); os-ken es CPython y no expone un parámetro equivalente relevante para el
   plan v1. No se tocaron sysctl, NIC ni sintonización de librerías.
4. **Regla de oro.** Lo que no está en este log no existió: hasta la fecha, ningún cambio de
   afinación fue aplicado a os-ken en esta preparación. Cualquier ajuste futuro (antes de G3 o de
   campaña) debe añadirse AQUÍ primero, con fecha, motivo y hash del diff; nada fuera del log.

## Registro de cambios

| # | Fecha UTC | Cambio | Motivo | Hash diff |
| - | --------- | ------ | ------ | --------- |
| — | —         | (ninguno) | —  | —         |
