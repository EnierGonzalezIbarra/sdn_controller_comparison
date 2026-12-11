# Re-verificación R3: rúbrica de desarrollabilidad v1.1 (tras enmienda de M0)

- **Veredicto final de la rúbrica: APROBADO** (0 bloqueantes, 0 mayores; 1 menor residual cosmético, anotado).
- **Hashes:**
  - v1.0 revisada (2026-12-10): `a3d050d332934ef095535b64bda78cc421a6733e36271bbd915ccd85e8c62230`
  - v1.1 verificada (esta revisión): `77be21dd802759e921924867019b144eae61785462257798912d2be57ea3d034`
- **Método de control de regresiones:** reconstruí la v1.0 byte-exacta en `evidence/rubric_v10_snapshot.md` (su sha256 coincide con el de la v1.0 original registrada en mi primera revisión — comprobado antes del diff) y comparé con `diff -u`. El diff es así exhaustivo: toda diferencia entre v1.0 y v1.1 está inventariada abajo y ninguna queda fuera de los hallazgos F-1…F-7.
- **Enmienda:** registrada en `shared/decisions.md` («2026-12-11T00:05Z — Enmienda de la rúbrica a v1.1»), como exige el encabezado de la propia rúbrica. ✓

## Comprobación hallazgo por hallazgo

| Hallazgo | Resultado | Evidencia en v1.1 |
| --- | --- | --- |
| F-1 (mayor) nota de equidad extendida a ONOS/ODL | **Aplicado — texto exacto propuesto** | C2, nota: «ONOS y OpenDaylight puntúan la aplicación de referencia que la evidencia de X5 use realmente (aplicación incluida o app escrita)… si X5 no creó ni modificó código y usó una aplicación incluida sin personalizar, se puntúa el código fuente de esa aplicación incluida en el repositorio congelado y la justificación lo declara» — verbatim de mi propuesta. |
| F-2 (mayor) conteo único con cloc | **Aplicado — texto exacto propuesto** | C2, nota, primeras dos frases: «Conteo único para los 6 controladores: líneas no vacías y no comentario de TODOS los archivos que la app de referencia añade o modifica… (cloc, según el plan v1); los rangos de las anclas se aplican a ese total. La justificación… desglosa el total por tipo de archivo…» — verbatim. |
| F-3 (mayor) anclas 2–4 de C1 sin solapamientos | **Aplicado — texto exacto propuesto** | Niveles 2, 3 y 4 de C1 con mis tres redacciones («…o alguna dependencia instalada o resuelta fuera de la guía (la guía no la menciona…)»; «…1–4 comandos extra que la guía permite o anticipa…»; «cero comandos fuera de la documentación y como mucho 2 ajustes que no son comandos…»). Los niveles 1 y 5 quedaron intactos. Los tres casos límite que motivaron F-3 ahora caen en un único nivel cada uno. |
| F-4 (menor) kappa con pesos y parejas completas | **Aplicado — texto exacto propuesto** | Regla 4: «kappa ponderado con pesos lineales sobre las 24 puntuaciones… calculado solo sobre las parejas completas (sin PENDIENTE) y reportando n de parejas usadas junto al κ y su IC» — verbatim. |
| F-5 (menor) ruta agents/X5-\<C\>/ | **Aplicado — texto exacto propuesto** | Regla 1: «ruta de evidencia en agents/X5-\<C\>/ (p. ej. agents/X5-RY/install_log.md)» — verbatim. Además se corrigió la misma notación en el encabezado de C1 («bitácora de X5-\<C\>»), cambio coherente con F-5 que no estaba pedido expresamente y lo acepto (corrige la misma ambigüedad donde también aparecía). |
| F-6 (menor) caso 0 incidencias en C4 | **Aplicado — texto exacto propuesto** | C4, métrica de apoyo: «Si el humo no produce incidencias, la métrica no aplica: se puntúa por los descriptores con la evidencia de logs disponibles y la justificación lo declara» — verbatim. |
| F-7 (menor) título «Nota de equidad:» | **Aplicado** | El encabezado «Nota de equidad (regla R3):» pasó a «Nota de equidad:». La reescritura de la nota (F-1/F-2) quedó integrada de forma coherente: conteo único → Faucet/TFS → ONOS/ODL → regla de no penalización del lenguaje. |

## Control de regresiones (inventario completo del diff v1.0 → v1.1)

1. Título: «versión 1.0» → «versión 1.1» (metadato de versión). Esperado.
2. Párrafo de changelog v1.1 añadido tras la línea de fecha. Esperado y fiel a lo aplicado.
3. Encabezado C1: «X5-C» → «X5-\<C\>». Aceptado (extensión coherente de F-5).
4. Anclas 2–4 de C1 reescritas (F-3). Anclas 1 y 5 sin cambios.
5. Nota de equidad de C2 reescrita e integrada (F-7 + F-2 + F-1), conservando íntegras las frases originales de Faucet, TFS y la de no penalización del estilo del lenguaje.
6. Métrica de apoyo de C4: frase añadida (F-6). Anclas de C4 sin cambios.
7. Regla 1 (F-5), regla 4 (F-4). Reglas 2, 3 y 5 sin cambios.
8. **Todo lo demás es idéntico byte a byte** (diff -u sobre snapshot con hash idéntico al v1.0 original): propósito y uso, escala común, anclas de C2 y C3 completas, métricas de apoyo de C1 y C3, y reglas 2/3/5. **Sin regresiones.**

## Hallazgos residuales

- **R-1 (menor, cosmético, anotado — no bloquea):** en la regla 1 quedaron dos paréntesis consecutivos: «…agents/X5-\<C\>/ (p. ej. agents/X5-RY/install_log.md) (o «evidencia pendiente de X5»…)». Es inequívoco pero de lectura incómoda; si M0 toca la rúbrica por otra causa, puede fusionarlos («…agents/X5-\<C\>/ (p. ej. agents/X5-RY/install_log.md), o „evidencia pendiente de X5"…»). No justifica una enmienda por sí solo.
- **Condición registrada (ya constaba en la v1 y en decisions.md):** tras el primer X5-C con evidencia entregada, R3 re-leerá la rúbrica contra esa evidencia para calibrar los cortes (≥5 comandos; >150/50–150/<50 LOC) y decidir si hace falta enmienda, sin cambiar descriptores por fuera del procedimiento de decisions.md.

## Lo que NO pude comprobar

1. **Calibración empírica de las anclas:** sigue sin existir evidencia de X5 (NO VERIFICADO); esta re-verificación es documental y de regresión, no de aplicación práctica.
2. **`tasks/X9.md`:** sigue sin existir; cuando M0 la escriba, conviene que replique las reglas de la v1.1 (regla 1 con la ruta corregida y regla 4 con los pesos).
3. **Script de acuerdo** (`agreement.py`): no existe aún; los pesos lineales y el reporte de n quedan como especificación vinculante para X9.

## Decisión

La rúbrica v1.1 aplica los 7 hallazgos con el texto exacto propuesto, sin regresiones y con la enmienda debidamente registrada. **La rúbrica queda APROBADA: X9a y X9b pueden empezar.** Condición vigente: recalibración de R3 tras el primer X5-C con evidencia.
