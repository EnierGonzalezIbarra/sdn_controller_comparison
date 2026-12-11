# Revisión R3: rúbrica de desarrollabilidad (shared/rubric.md v1.0)

- **Veredicto: APROBADO CON CAMBIOS** (0 bloqueantes, 3 mayores, 4 menores).
- **Archivo revisado:** `shared/rubric.md`, versión declarada 1.0 (fecha 2026-12-10 UTC, autor M0).
- **sha256:** `a3d050d332934ef095535b64bda78cc421a6733e36271bbd915ccd85e8c62230`
- **Entradas usadas:** `shared/plan_v1.md` (b3fd67f1…), `shared/plan_v2.md` (7b2c1092…), `shared/versions.lock.yaml` (460135f3…) — hashes completos en `inputs.json`.
- **Estado de tasks/X9.md:** no existe todavía (verificado); la rúbrica se revisa como documento independiente, como corresponde.

## Comprobaciones

| # | Comprobación | Resultado | Justificación |
| --- | --- | --- | --- |
| 1 | Cobertura de los 4 elementos de la dimensión G (plan v1) | **Cumple** | C1 = «comandos y dependencias para instalar»; C2 = «LOC de la app de referencia»; C3 = «calidad y vigencia de la documentación»; C4 = «facilidad de depuración». Nada esencial falta ni sobra; la escala 1–5 y el doble evaluador coinciden con la fila G del plan v1 («rúbrica de 1–5 con dos evaluadores»). |
| 2 | Equidad entre las 4 categorías de controladores | **Cumple con reservas** | No se detecta sesgo a favor de frameworks Python ni de plataformas Java en C1/C3/C4 (los descriptores hablan de «guía oficial», «documentación», «logs», neutrales de lenguaje). En C2 la nota de equidad cubre Faucet (YAML) y TFS (API), pero NO a ONOS/OpenDaylight (hallazgo F-1) y los rangos de LOC no definen qué archivos cuentan (F-2). Corregido eso, la rúbrica es aplicable a las 4 categorías. |
| 3 | Anclas medibles con la evidencia que producirá X5 | **Cumple con reservas** | C1 ← `install_log.md` (comandos fuera de la doc: contable); C2 ← `loc.csv` (contable, sujeto a F-2); C3 ← documentación citada + fecha vs. versión congelada; C4 ← `smoke_test_results/` y `tuning_log.md`. Reserva: la métrica de apoyo de C4 es indefinida si el humo no produce incidencias (F-6). |
| 4 | Objetividad: descriptores distinguibles entre vecinos | **Cumple con reservas** | C2 (rangos numéricos), C3 (4→5 exige tutorial + referencia de API + ejemplo sin modificaciones) y C4 (2: «leer código fuente» vs 3: «niveles configurables» vs 5: «herramientas adicionales») son distinguibles. Reserva en la frontera 2/3 y 3/4 de C1 (F-3). |
| 5 | Reglas de independencia y acuerdo computable | **Cumple con reservas** | Regla 2 (trabajo a ciegas + marcas de tiempo) y regla 3 (sin modificar la rúbrica, escalar a M0) bastan para el blinded review; la regla «en duda, el nivel inferior» está bien especificada (se asigna y se justifica). Reserva: «kappa ponderado» sin esquema de pesos ni tratamiento de pares PENDIENTE (F-4). |
| 6 | Consistencia con plan v1/v2 | **Cumple** | Sin contradicciones. La reutilización de la bitácora de la dimensión J para C1 es coherente (G incluye «comandos y dependencias para instalar»). El conteo de 24 puntuaciones (6×4) por evaluador es correcto. La regla 1 coincide con plan v2 X9 («cada puntuación tiene evidencia»). |

## Hallazgos

### F-1 (MAYOR) — C2: la nota de equidad no cubre ONOS/OpenDaylight

- **Ubicación:** criterio C2, «Nota de equidad», párrafo tras la tabla.
- **Problema:** el plan v1 (sección «Aplicación de referencia y aplicabilidad») asigna a ONOS «aplicación de reenvío reactivo incluida, o intents proactivos» y a OpenDaylight «aplicación L2 equivalente» — es decir, puede NO haber código escrito por X5 para contar en `loc.csv`. La nota solo da regla para Faucet (YAML) y TFS (API). Sin regla, un evaluador podría marcar C2 como PENDIENTE (regla 5), lo que reduciría injustamente la mediana de G de ONOS/ODL, o puntuarla a ojo contra el código incluido del proyecto. Garantiza desacuerdo entre X9a/X9b.
- **Corrección pedida (texto exacto, añadir al final de la nota de equidad):**
  > ONOS y OpenDaylight puntúan la aplicación de referencia que la evidencia de X5 use realmente (aplicación incluida o app escrita): se lee y cuenta el código de esa aplicación tal como está en la versión congelada (no el de la plataforma completa), y se aplica la misma tabla de niveles; si X5 no creó ni modificó código y usó una aplicación incluida sin personalizar, se puntúa el código fuente de esa aplicación incluida en el repositorio congelado y la justificación lo declara.

### F-2 (MAYOR) — C2: los rangos de LOC no definen qué archivos cuentan ni con qué método

- **Ubicación:** criterio C2, anclas 2–4 (>150 / 50–150 / <50 LOC).
- **Problema:** los rangos fueron calibrados para código Python de una app (simple_switch_13 ≈ 100–150 LOC), pero se aplican a un YAML declarativo (Faucet) y a llamadas API (TFS), y conviven con código Java que arrastra boilerplate (pom.xml, app.xml, features.xml en ONOS; XML de blueprint en ODL). Sin regla de conteo, «50–150» no es comparable entre categorías: cloc puede clasificar YAML/XML como datos y excluirlos, o contarlos, cambiando el nivel. Es el mayor riesgo de sesgo sistemático de la rúbrica.
- **Corrección pedida (texto exacto, sustituir la primera frase de la nota de equidad):**
  > Conteo único para los 6 controladores: líneas no vacías y no comentario de TODOS los archivos que la app de referencia añade o modifica para el escenario (código, YAML, XML de configuración y de despliegue), contados con la misma herramienta y configuración (cloc, según el plan v1); los rangos de las anclas se aplican a ese total. La justificación del evaluador desglosa el total por tipo de archivo para que la comparación entre categorías sea auditable.

  (Alternativa válida: excluir manifiestos de build empaquetado y contarlos aparte, pero debe elegirse UNA regla antes de que X9 empiece; la propuesta la prefiere porque trata a las 4 categorías con la misma vara.)

### F-3 (MAYOR) — C1: fronteras difusas entre los niveles 2/3 y 3/4

- **Ubicación:** criterio C1, anclas 2, 3 y 4.
- **Problema (dos solapamientos):**
  1. El nivel 2 incluye «dependencias resueltas a mano» y el nivel 3 da como ejemplo «fijar versiones de dependencias»; la misma acción (p. ej. `pip install pkg==x.y` ejecutada a mano porque la guía no lo decía) cabe en ambos.
  2. El nivel 3 admite «1–4 comandos extra» y el nivel 4 «≤2 ajustes triviales»; un caso con 1–2 comandos extra triviales cabe en ambos niveles si el evaluador los llama «ajustes» en vez de «comandos».
- **Corrección pedida (texto exacto):**
  - Nivel 2, sustituir por: «Instalación posible pero con múltiples desvíos de la guía oficial (≥5 comandos fuera de la documentación) o alguna dependencia instalada o resuelta fuera de la guía (la guía no la menciona y hubo que instalarla, compilarla o elegir versión a mano)»
  - Nivel 3, sustituir por: «Instalación con la guía oficial y desvíos menores (1–4 comandos extra que la guía permite o anticipa, p. ej. fijar la versión de una dependencia que la propia guía nombra sin fijar)»
  - Nivel 4, sustituir por: «Instalación fluida: cero comandos fuera de la documentación y como mucho 2 ajustes que no son comandos (variables de entorno, flags de arranque documentados)»

### F-4 (MENOR) — Regla 4: kappa ponderado sin esquema de pesos ni tratamiento de PENDIENTE

- **Ubicación:** regla 4 de «Reglas de aplicación».
- **Problema:** «kappa ponderado» no dice si los pesos son lineales o cuadráticos; dos scripts de X9a/X9b podrían elegir distinto y el acuerdo no sería reproducible. Tampoco dice cómo se tratan las parejas con un PENDIENTE (regla 5).
- **Corrección pedida (texto exacto, añadir a la regla 4):** «…kappa ponderado con pesos lineales sobre las 24 puntuaciones por evaluador, calculado solo sobre las parejas completas (sin PENDIENTE) y reportando n de parejas usadas junto al κ y su IC.»

### F-5 (MENOR) — Regla 1: la ruta «agents/X5-C/» no existe

- **Ubicación:** regla 1 de «Reglas de aplicación».
- **Problema:** X5 se instancia por controlador (plan v2: X5-RY, X5-OK, X5-FA, X5-ON, X5-OD, X5-TF); no hay un directorio literal «X5-C». Un evaluador podría escribir rutas inválidas o buscar una carpeta inexistente.
- **Corrección pedida (texto exacto):** sustituir «ruta de evidencia en agents/X5-C/» por «ruta de evidencia en agents/X5-\<C\>/ (p. ej. agents/X5-RY/install_log.md)».

### F-6 (MENOR) — C4: métrica de apoyo indefinida si el humo no produce incidencias

- **Ubicación:** criterio C4, «Métrica de apoyo».
- **Problema:** si el humo de un controlador corre sin incidencias, el cociente «resueltas con logs vs. con fuentes externas» es 0/0 y la ancla habría de decidirse solo por los descriptores cualitativos, con riesgo de desacuerdo.
- **Corrección pedida (texto exacto, añadir):** «Si el humo no produce incidencias, la métrica no aplica: se puntúa por los descriptores con la evidencia de logs disponibles y la justificación lo declara.»

### F-7 (MENOR) — C2: «Nota de equidad (regla R3)» es una referencia interna confusa

- **Ubicación:** criterio C2, encabezado de la nota.
- **Problema:** «regla R3» parece numerar una regla inexistente o aludir al revisor; no hay reglas numeradas con ese nombre en el documento ni en el plan v2.
- **Corrección pedida:** dejar simplemente «Nota de equidad:» (el cambio es cosmético y puede agruparse con F-1/F-2, que ya reescriben esa nota).

## Lo que NO pude comprobar

1. **Calibración empírica de las anclas:** todavía no existe evidencia de X5 (no hay `install_log.md`, `loc.csv`, `tuning_log.md` ni `smoke_test_results/` en el espacio de trabajo), así que NO VERIFICADO que los cortes (≥5 comandos, 50–150 LOC, etc.) separen a los 6 controladores en niveles distintos sin saturarse en 3. Recomiendo que, tras el primer X5-C entregado, R3 re-lea la rúbrica contra esa evidencia antes de liberar a X9a/X9b (sin cambiar descriptores salvo enmienda).
2. **`tasks/X9.md` no existe:** no pude comprobar que la asignación a X9a/X9b repita exactamente las reglas de la rúbrica; la revisión cubre solo `shared/rubric.md`.
3. **Distribución esperada de LOC de la app de referencia:** el rango «50–150 LOC» del nivel 3 supone que simple_switch_13 y sus equivalentes caen ahí; eso depende de lo que X5 escriba y no es comprobable hoy.
4. **El texto del script de acuerdo** (`agreement.py`, salida de X9) no existe aún; la exigencia de pesos lineales (F-4) es una especificación, no una verificación.

## Decisión y siguiente paso

No hay hallazgos bloqueantes: la rúbrica ES aplicable a las 4 categorías y no contradice el plan v1. Los 3 mayores (F-1, F-2, F-3) deben corregirse antes de que X9a/X9b empiecen (el plan v2 exige que los mayores se corrijan o se justifiquen por escrito en `decisions.md`). M0 debe aplicar los textos propuestos como versión 1.1 de `shared/rubric.md` (enmienda en `decisions.md`), tras lo cual esta revisión queda satisfecha sin necesidad de segunda vuelta completa: los cambios son aditivos o de sustitución textual señalada, y una re-verificación puntual de R3 sobre la v1.1 bastará.
