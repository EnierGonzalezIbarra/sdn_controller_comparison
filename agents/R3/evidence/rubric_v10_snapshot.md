# Rúbrica de desarrollabilidad (dimensión G) — escrita por M0, versión 1.0

Fecha: 2026-12-10 (UTC). Autor: M0. Revisión requerida: R3 (debe aprobarse ANTES de que X9a y X9b empiecen). Cambios posteriores solo por enmienda en decisions.md con nueva versión.

## Propósito y uso

Esta rúbrica operationaliza la dimensión G del plan v1 («Desarrollabilidad») para que **X9a y X9b** la apliquen de forma independiente y comparable. Los dos evaluadores puntúan cada controlador en cada criterio con una justificación de 1–2 frases y la ruta de evidencia; después M0 les da acceso cruzado y un script calcula el acuerdo (kappa ponderado con IC). Puntúan SOLO con esta rúbrica y la evidencia de X5 (bitácoras de instalación, código de la app de referencia, `tuning_log.md`, `loc.csv`, documentación citada). No usan su criterio personal ni fuentes no incluidas en la evidencia.

**Escala común 1–5** (todos los criterios; 5 = mejor desarrollabilidad observada en el conjunto, 1 = peor). Los descriptores son anclas: la puntuación se asigna al nivel cuyo descriptor se cumple; si hay dudas entre dos niveles, se asigna el inferior y se justifica. La puntuación se basa en la experiencia documentada de instalación y uso del controlador C en la versión congelada de `versions.lock.yaml`, no en generalidades del proyecto.

## Criterios y anclas

### C1. Esfuerzo de instalación (bitácora de X5-C, dimensión J)

| Nivel | Descriptor (ancla operativa) |
| --- | --- |
| 1 | Instalación no reproducible: la documentación oficial no bastó, se necesitaron soluciones no documentadas y el entorno final difiere de lo que la guía describe |
| 2 | Instalación posible pero con múltiples desvíos de la guía oficial (≥5 comandos fuera de la documentación o dependencias resueltas a mano) |
| 3 | Instalación con la guía oficial y desvíos menores (1–4 comandos extra, p. ej. fijar versiones de dependencias) |
| 4 | Instalación fluida: la guía oficial bastó con ≤2 ajustes triviales (variables de entorno) |
| 5 | Instalación en un solo flujo documentado (comando o secuencia oficial que funciona tal cual, sin ajustes) |

Métrica de apoyo: nº de comandos ejecutados fuera de la documentación oficial (de `install_log.md`); tiempo hasta el primer arranque.

### C2. Código de la aplicación de referencia (loc.csv + lectura del código)

| Nivel | Descriptor |
| --- | --- |
| 1 | La lógica equivalente requiere código extenso o complejo sin abstracciones de apoyo; partes críticas (emparejamiento, instalación de flujos) requieren APIs de bajo nivel no documentadas |
| 2 | Código extenso (>150 LOC) o con duplicación notable para lograr el simple_switch_13 equivalente |
| 3 | Código moderado (aprox. 50–150 LOC) con claridad aceptable |
| 4 | Código conciso (<50 LOC) y legible, con APIs de nivel adecuado |
| 5 | Código mínimo y expresivo (<50 LOC) con las abstracciones correctas; una persona que lee la guía lo entiende sin fuentes adicionales |

Nota de equidad (regla R3): Faucet no implementa la app como código sino como configuración YAML — se puntúa la configuración equivalente con las mismas anclas (tamaño y claridad del YAML vs. LOC). TeraFlowSDN aprovisiona el servicio por API: se puntúa la secuencia de llamadas/documento equivalente. El evaluador no penaliza el estilo del lenguaje, solo tamaño, claridad y nivel de API.

### C3. Calidad y vigencia de la documentación oficial (documentación citada en la evidencia)

| Nivel | Descriptor |
| --- | --- |
| 1 | Documentación inexistente, desactualizada respecto a la versión congelada, o con instrucciones que no funcionan |
| 2 | Documentación presente pero con lagunas críticas para la tarea (faltan pasos o ejemplos esenciales) o visiblemente obsoleta |
| 3 | Documentación suficiente para la tarea de referencia, con secciones desactualizadas menores |
| 4 | Documentación completa, actualizada y con ejemplos ejecutables para la tarea de referencia |
| 5 | Documentación completa y actualizada, con tutoriales, referencia de API y ejemplos que reproducen el escenario de referencia sin modificaciones |

Métrica de apoyo: fecha de la documentación consultada vs. versión congelada; existencia de ejemplo del escenario equivalente.

### C4. Facilidad de depuración (experiencia documentada en el humo y bitácoras)

| Nivel | Descriptor |
| --- | --- |
| 1 | Sin logs útiles ni mensajes de error comprensibles; diagnosticar el humo requirió fuentes externas |
| 2 | Logs presentes pero escasos o confusos; depurar exigó leer código fuente |
| 3 | Logs razonables con niveles configurables; errores comunes identificables |
| 4 | Logs claros por componente, niveles documentados, errores comunes con mensajes accionables |
| 5 | Logs claros + herramientas adicionales documentadas (modo verbose, inspector de flujos, API de diagnóstico, métricas de depuración) |

Métrica de apoyo: nº de incidencias del humo resueltas con logs vs. con fuentes externas (de `smoke_test_results/`).

## Reglas de aplicación

1. Cada puntuación lleva: nivel, justificación de 1–2 frases, ruta de evidencia en agents/X5-C/ (o «evidencia pendiente de X5» si esta fase aún no corrió — en ese caso NO se puntúa, queda PENDIENTE).
2. X9a y X9b trabajan por separado, sin ver el trabajo del otro hasta entregar; registran su hora de inicio/fin para que R3 compruebe la independencia.
3. La rúbrica no se modifica durante la evaluación; dudas de interpretación se escalan a M0 y se anotan en el informe sin cambiar los descriptores.
4. La puntuación final de la dimensión G por controlador es la mediana de los 4 criterios; el acuerdo se calcula con kappa ponderado sobre las 24 puntuaciones (6 controladores × 4 criterios) por evaluador.
5. Un criterio sin evidencia no se puntúa y reduce la completitud declarada del evaluador (se reporta, no se imputa).
