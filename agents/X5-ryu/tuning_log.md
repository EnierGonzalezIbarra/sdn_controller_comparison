# tuning_log.md — Afinación del controlador Ryu 4.34 (X5-RY)

**Resultado: SIN AJUSTES de afinación.**

Motivo:

1. **Presupuesto y equidad.** El plan v1 da un presupuesto máximo de 4 h de afinación,
   igual para todos los controladores, y el plan v2 exige documentar cada cambio aquí;
   lo que no está en este log no existió. No se realizó ningún ajuste de rendimiento
   (heap, GC, sysctl, parámetros del hub, hilos), de modo que el presupuesto queda intacto
   y ninguna decisión de afinación discrimina a favor de Ryu frente al resto (paridad que
   revisa R3).
2. **Sin síntomas que afinar.** El controlador en reposo consume 39.48 MiB y CPU 0 %
   (`evidence/logs/docker_stats.out`); la medición real corresponde a X6-C con el arnés
   de X4 bajo `hw.lease`. Afinar a ciegas, sin la campaña delante, sería optimizar contra
   nada.
3. **Lo que sí se cambió no es afinación, es instalabilidad.** Los pins del Dockerfile
   (`setuptools==59.8.0`, `pbr==5.11.1`, `eventlet==0.30.1`, `greenlet==0.4.17`) y la
   corrección de una línea en la app (`ryu.lib.packet.ether_types`) no alteran el
   comportamiento ni el rendimiento del controlador: hacen posible **arrancar** la versión
   congelada en 2026. Quedan documentados como fricción de instalación (dimensión J) en
   `install_log.md` §4, con sus fallos reales y su evidencia; NO como afinación.
4. **H1 se respeta sin tocar nada.** El hub eventlet exigido para Ryu (RB-06 §1) es el
   comportamiento por defecto (`RYU_HUB_TYPE=eventlet` en el compose, dentro de la imagen);
   no se cambió el hub ni ningún parámetro de eventlet.

Cuando X6-C ejecute la campaña, cualquier cambio posterior de afinación deberá añadirse
aquí con motivo, diff y hash, y quedar fuera del alcance tras G3.
