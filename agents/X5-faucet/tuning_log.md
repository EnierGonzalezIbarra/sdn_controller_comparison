# tuning_log.md — Afinación de Faucet 1.10.12 (X5-FA)

Formato: cada cambio con su motivo y su hash de diff. «Lo que no está en este archivo
no existió» (RB-06 §5). Presupuesto: 4 h máximo, igual para todos (plan v1).

## Resultado: SIN AJUSTES

No se aplicó ninguna afinación. Motivos:

1. **La instalación por defecto ya cumple el contrato del experimento.** Faucet 1.10.12
   arranca con su configuración oficial por defecto (hub de os-ken, puerto OpenFlow 6653,
   log por defecto); no se cambió ningún parámetro del hub, GC, sysctl ni límite.
2. **Equidad (revisión R3).** Los demás X5-C parten también de valores por defecto;
   cualquier cambio aquí obligaría a un equivalente documentado en el resto, y no existe
   evidencia piloto que justifique uno (G3 no ha producido datos de Faucet aún).
3. **Regla de oro del runbook.** RB-06: sin afinación adicional tras G3 y todo cambio
   documentado con diff; a la fecha no hay medida de campaña de Faucet que motive uno.
4. Las dos variables de entorno fijadas en el Dockerfile (`FAUCET_CONFIG`,
   `FAUCET_LOG`/`FAUCET_EXCEPTION_LOG` con sus rutas por defecto documentadas) **no son
   afinación**: son la forma declarada de apuntar a las rutas que el contenedor ya usa por
   defecto, para que la verificación y la campaña usen exactamente la configuración de
   referencia. Los valores reproducen los defaults de la tabla «Environment variables» de
   la documentación oficial.

## Presupuesto usado

0 h de las 4 h disponibles.

## Si M0/R3 ordenaran afinar

Cada cambio entraría aquí con: `<UTC> <qué> <por qué> <diff sha256>` y su re-verificación
de humo antes de la campaña. Nada fuera de este archivo.
