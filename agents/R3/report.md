# Informe R3: revisión de la rúbrica de desarrollabilidad (shared/rubric.md v1.0)

## 1. Resumen

Revisé la rúbrica de desarrollabilidad que M0 escribió para los evaluadores X9a/X9b (C-R3-001). Veredicto: **APROBADO CON CAMBIOS** — 0 bloqueantes, 3 mayores, 4 menores. La rúbrica cubre los 4 elementos de la dimensión G del plan v1, es neutral entre las 4 categorías de controladores en C1/C3/C4, y sus reglas de independencia y «en duda, el nivel inferior» son aplicables. Los mayores: (F-1) la nota de equidad de C2 no cubre ONOS/OpenDaylight (app incluida, posible ausencia de código nuevo); (F-2) los rangos de LOC no definen qué archivos cuentan ni con qué herramienta, riesgo de sesgo entre categorías; (F-3) fronteras difusas entre niveles 2/3 y 3/4 de C1. Propuse texto exacto para cada corrección (v1.1 por M0 antes de que X9 empiece). No pude calibrar las anclas: aún no existe evidencia de X5.

## 2. Objetivo y alcance

**Encargo (Task ID R3):** revisar `shared/rubric.md` (rúbrica de la dimensión G para X9a/X9b) como documento independiente, antes de que los evaluadores empiecen, verificando: cobertura de la dimensión G del plan v1, equidad entre categorías (frameworks Python, Faucet, plataformas Java, TFS), objetividad de las anclas, suficiencia de las reglas de independencia/acuerdo, y consistencia con plan v1/v2. Salidas en `agents/R3/`: revisión formal, archivos de control y validación del directorio.

**Quedó fuera:** revisar `tasks/X9.md` (no existe todavía); calibrar las anclas contra evidencia de X5 (no existe); modificar `shared/rubric.md` (prohibido: propongo texto, aplica M0); revisar la independencia a posteriori de X9a/X9b (se hará cuando entreguen).

## 3. Entradas

| Origen | Archivo | sha256 | Uso |
| --- | --- | --- | --- |
| M0 | shared/rubric.md | a3d050d332934ef095535b64bda78cc421a6733e36271bbd915ccd85e8c62230 | Objeto de la revisión (v1.0 declarada) |
| M0 | shared/plan_v1.md | b3fd67f102a94efe1ca8cd1a74083b988adad8be7a99ab33c265253299ec8b71 | Dimensión G, matriz de aplicabilidad, app de referencia por controlador |
| M0 | shared/plan_v2.md | 7b2c10922eb39be5940e566a65c3dfba2a0b465b369be38404ea92439c77cdee | Sección 7 (reglas de revisores, plantilla), ficha X9a/X9b, reglas comunes |
| M0 | shared/versions.lock.yaml | 460135f3c8edafd1e094e25afb4b1befde710ac62b5b0e81b2ac06dd52a4f537 | Versiones congeladas citadas por la rúbrica |

La lista canónica con hashes está en `inputs.json` y la copia de verificación en `evidence/input_hashes.json`.

## 4. Método

1. Lectura íntegra de `shared/rubric.md` (v1.0) y de la dimensión G + matriz de aplicabilidad del plan v1; cotejo 1 a 1 de los 4 elementos declarados contra los criterios C1–C4.
2. Análisis de equidad por categoría: para cada criterio y cada una de las 4 categorías (Ryu/os-ken, Faucet, ONOS/ODL, TFS) me pregunté si el descriptor y la métrica de apoyo son puntuables con la evidencia que X5 producirá (`install_log.md`, `loc.csv`, `tuning_log.md`, `smoke_test_results/`), buscando el caso que refuta la neutralidad (p. ej. ONOS sin código nuevo en `loc.csv`, YAML vs. LOC, boilerplate Java).
3. Análisis de objetividad: para cada par de anclas vecinas construí el caso límite que cabría en ambos niveles (documentado en F-3 y F-6).
4. Verificación de reglas: independencia (regla 2), inmutabilidad y escalamiento (regla 3), agregación y kappa (regla 4), evidencia faltante (regla 5); cotejo con la ficha X9a/X9b y la sección 7 del plan v2.
5. Verificaciones de terreno: `ls tasks/` (X9.md ausente), ausencia de evidencia de X5, `sha256sum` de las 4 entradas (dos fuentes: sha256sum y registro en JSON).
6. Redacción de la revisión con texto exacto propuesto por hallazgo, sin tocar `shared/rubric.md`.

## 5. Resultados

- **Cobertura dimensión G: 4/4 elementos cubiertos** (C1 instalación→«comandos y dependencias»; C2→LOC; C3→documentación; C4→depuración); nada sobra (C-R3-002).
- **Primera revisión (v1.0, sha256 a3d050d3…):** 0 bloqueantes; 3 mayores — F-1 nota de equidad sin cobertura para ONOS/ODL (C-R3-003), F-2 definición de conteo LOC ausente (C-R3-004), F-3 solapamientos de anclas de C1 (C-R3-005); 4 menores — F-4 kappa sin pesos (C-R3-006), F-5 ruta «agents/X5-C/» inexistente (C-R3-007), F-6 métrica de C4 indefinida sin incidencias (C-R3-008), F-7 «regla R3» ambigua (C-R3-009). Veredicto: APROBADO CON CAMBIOS.
- **Re-verificación puntual (v1.1, sha256 77be21dd…):** los 7 hallazgos quedaron aplicados con el texto exacto propuesto (C-R3-014); control de regresiones por `diff -u` contra snapshot byte-exacto de la v1.0 (hash del snapshot = hash real de la v1.0, comprobado antes del diff: C-R3-015) — todo cambio queda dentro de F-1…F-7 más el encabezado de versión/changelog y la notación «X5-\<C\>» en el encabezado de C1 (extensión coherente de F-5); **sin regresiones** (C-R3-016). Enmienda registrada en `shared/decisions.md` (2026-12-11T00:05Z) (C-R3-017).
- **Veredicto final de la rúbrica: APROBADO** — X9a/X9b pueden empezar (C-R3-018). Residual: R-1 menor cosmético (doble paréntesis en la regla 1 de la v1.1), anotado, no bloquea.
- **Sesgo detectado:** ninguno explícito a favor de Python o Java; el riesgo original (método de conteo de C2) queda cerrado con el conteo único cloc de la v1.1 (C-R3-011).

## 6. Evidencia

| Ruta | Qué demuestra | sha256 |
| --- | --- | --- |
| reviews/R3-on-rubric-v1.md | Veredicto, comprobaciones, hallazgos con texto exacto propuesto, límites | (en manifest.json) |
| reviews/R3-on-rubric-v2.md | Re-verificación de la v1.1: F-1…F-7 aplicados, sin regresiones, APROBADO | (en manifest.json) |
| evidence/input_hashes.json | Hashes reales de las entradas y comprobaciones de existencia (X9.md, evidencia X5) | (en manifest.json) |
| evidence/rubric_v10_snapshot.md | Snapshot byte-exacto de la v1.0 (hash = hash real de la v1.0) | (en manifest.json) |
| evidence/rubric_v11_diff.txt | Diff completo v1.0 → v1.1 (inventario de regresiones) | (en manifest.json) |
| evidence/decisions_enmienda_extract.txt | Enmienda de la v1.1 registrada por M0 en decisions.md | (en manifest.json) |
| evidence/logs/validator_output.txt | Salida del validador del directorio R3 | (en manifest.json) |
| inputs.json | Declaración de entradas ajenas con hash | (en manifest.json) |

## 7. Desviaciones y limitaciones

- **NO VERIFICADO — calibración de anclas:** no existe aún evidencia de X5 (`install_log.md`, `loc.csv`, `tuning_log.md`, `smoke_test_results/`), así que los cortes numéricos (≥5 comandos; >150/50–150/<50 LOC) no pudieron contrastarse contra datos reales; los mayores F-1/F-2/F-3 se derivan del texto y de la matriz del plan v1, no de la aplicación práctica.
- **NO VERIFICADO — tasks/X9.md:** no existe; no pude comprobar que la asignación futura de X9a/X9b replique las reglas de la rúbrica.
- **NO VERIFICADO — agreement.py:** el script de acuerdo es salida de X9 y no existe; la exigencia de pesos lineales (F-4) es especificación, no verificación.
- Limitación de rol: no modifiqué `shared/rubric.md`; si M0 no aplica los cambios mayores, la rúbrica arrancará con riesgo de desacuerdo garantizado entre X9a/X9b en C1 y C2.

## 8. Afirmaciones y referencias

Ver `claims.csv` (C-R3-001 … C-R3-018). Fuentes citadas: `shared/rubric.md` (v1.0, hash a3d050d3…; v1.1, hash 77be21dd…), `shared/plan_v1.md` (dimensión G y matriz de aplicabilidad, hash b3fd67f1…), `shared/plan_v2.md` (sección 7 y ficha X9a/X9b, hash 7b2c1092…), `shared/versions.lock.yaml` (hash 460135f3…) y `shared/decisions.md` (enmienda de la v1.1, extracto en `evidence/decisions_enmienda_extract.txt`); todos son archivos internos del espacio de trabajo acreditados por hash en `evidence/input_hashes.json` y en `references.bib` (entradas @misc con url interna y x-verified-by R3). No usé fuentes web externas: la revisión es documental.

## 9. Estado y siguientes pasos

**Estado: completado** (revisión v1.0 entregada; re-verificación de la v1.1 entregada; rúbrica APROBADA; directorio validado).

Siguientes pasos:
1. ~~M0 aplica los textos propuestos~~ **Hecho:** `shared/rubric.md` v1.1 (sha256 77be21dd…) con enmienda en `decisions.md`; re-verificación en `reviews/R3-on-rubric-v2.md`.
2. ~~R3 re-verifica la v1.1~~ **Hecho:** 7/7 hallazgos aplicados, sin regresiones, veredicto APROBADO.
3. **Pendiente (condición registrada):** tras el primer `X5-C` con evidencia, R3 contrasta las anclas (≥5 comandos; >150/50–150/<50 LOC) contra `install_log.md`/`loc.csv` reales y decide si hace falta enmienda.
4. **Pendiente:** cuando M0 escriba `tasks/X9.md`, comprobar que replica las reglas de la v1.1; cuando X9a/X9b entreguen, R3 comprueba independencia (marcas de tiempo, ausencia de lectura cruzada).
5. **Pendiente (menor R-1):** cosmético de la regla 1 (doble paréntesis); solo si M0 toca la rúbrica por otra causa.

## 10. Reproducción

Desde un directorio limpio, con el mismo espacio de trabajo:

```bash
cd /home/z/my-project/download/workspace
# 1) Hashes de las entradas revisadas (comparar contra evidence/input_hashes.json)
sha256sum shared/rubric.md shared/plan_v1.md shared/plan_v2.md shared/versions.lock.yaml
# 2) Verificar que X9.md y la evidencia de X5 no existen (condiciones declaradas)
ls tasks/          # sin X9.md
ls agents/X5-RY agents/X5-OK agents/X5-FA agents/X5-ON agents/X5-OD agents/X5-TF 2>&1  # inexistentes
# 3) Leer la revisión y contrastar cada hallazgo con el texto de la rúbrica v1.0
less shared/rubric.md agents/R3/reviews/R3-on-rubric-v1.md
# 4) Validar este directorio de agente (debe imprimir OK)
python3 -I shared/tools/validate_agent_dir.py agents/R3
```

Todo el trabajo fue de lectura y redacción; no se ejecutaron mediciones ni descargas externas.
