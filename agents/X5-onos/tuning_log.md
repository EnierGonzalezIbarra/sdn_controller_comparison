# tuning_log.md — X5-ON (ONOS 2.7.0)

Presupuesto de afinación: **máximo 4 h, igual para todos los controladores** (plan v1,
RB-06 §5). Tiempo efectivo dedicado: **≈35 min** de configuración y verificación de
arranque (dentro del presupuesto). Todo cambio está aquí; lo que no está aquí no existió.

| # | UTC | Parámetro | Valor elegido | Motivo (escrito antes de aplicarlo) | Resultado |
| --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-11T02:20Z | Heap JVM (`JAVA_OPTS`) | `-Xms2g -Xmx2g` | Obligatorio para ON y OD: heap fijo evita medir el redimensionado del heap (plan v1 §Aislamiento; kit `onos/README.md`). 2 GB caben en el límite de 4 GB del contenedor. | Declarado en `docker-compose.yml` y `Dockerfile`; NO verificado en el proceso porque la imagen no se descargó (BLOCKED). |
| 2 | 2026-12-11T02:22Z | Límites de contenedor | `cpus: 2`, `mem_limit: 4g`, `cpuset: "0-1"` | Límites idénticos a los demás controladores (2 CPU / 4 GB; D-006a: núcleos 0–1 disponibles). | Aplicado en `docker-compose.yml`. |
| 3 | 2026-12-11T02:24Z | Apps activadas | `openflow-base,host,lldp,fwd` | App de referencia del plan v1 (reenvío reactivo); mínimo necesario para `PACKET_IN`/`FLOW_MOD`. | Pendiente de verificación por M0 en el humo (no ejecuto Mininet: D-008). |

**No se han aplicado** otros ajustes: ni GC alternativo, ni sysctl, ni flags de JVM
adicionales, ni calentamiento previo, ni cachés, ni cambio de versión. La versión
permanece congelada en 2.7.0 (commit `a821487e`). No se afinará nada más tras G3.
