# Informe X1: Literatura y trabajos relacionados

## 1. Resumen

Se ejecutó una búsqueda reproducible de 16 consultas (Crossref, arXiv, Semantic Scholar) y se verificaron las 9 referencias semilla del encargo más 16 referencias adicionales (Faucet, OpenDaylight, Open vSwitch, TFS y comparativas recientes), cada una con evidencia cruda en `evidence/sources/`. Resultado: 25/25 referencias verificadas a nivel de metadato (DOI/URL resuelve); el contenido completo solo pudo comprobarse en las de acceso abierto (RFC 8456, arXiv 1902.04491 y 2609.35585, arXiv 2104.00296, USENIX NSDI'15). La matriz de trabajos relacionados tiene 24 estudios. La búsqueda respalda declarar la brecha: ningún estudio encontrado cubre los seis controladores (Ryu, os-ken, Faucet, ONOS, OpenDaylight, TeraFlowSDN); os-ken no aparece en ningún estudio medido y TeraFlowSDN solo en literatura del propio consorcio. Estado: SUBMITTED. (145 palabras)

## 2. Objetivo y alcance

Encargo (tasks/X1.md): construir los antecedentes con búsqueda reproducible; construir `related_work_matrix.csv`; verificar las referencias semilla (Lantz, Berde, Gupta, Hoefler, Georges, Kreutz, Zhu, Chakkour, RFC 8456); buscar referencias verificables de Faucet, OpenDaylight y Open vSwitch; confirmar o refutar que algún estudio cubra los seis controladores; producir `references.bib`, la figura `figures/studies_by_year.png` y los archivos de control.

Quedó fuera: cualquier medición propia (es de X3/X4), la versión de OpenFlow exacta de estudios con paywall, y el acceso a texto completo de IEEE Xplore/ACM DL/ScienceDirect (bloqueados por paywall; se usaron los registros de Crossref como evidencia alternativa, como permite el encargo).

## 3. Entradas

| Origen | Archivo | sha256 |
| --- | --- | --- |
| M0 | tasks/X1.md | faf7bb301c25ab11581727593a032513897e32ca89398f5bd59739d1e049a052 |
| M0 | shared/plan_v1.md | b3fd67f102a94efe1ca8cd1a74083b988adad8be7a99ab33c265253299ec8b71 |
| M0 | shared/plan_v2.md | 7b2c10922eb39be5940e566a65c3dfba2a0b465b369be38404ea92439c77cdee |

No se usaron salidas de otros agentes (X2 no fue consultado). Las fuentes externas (Crossref, arXiv, rfc-editor, USENIX) se registran como evidencia propia en `evidence/sources/`, no como entradas.

## 4. Método

1. **Verificación de semillas.** `scripts/verify_seeds.py` resolvió cada DOI contra `https://api.crossref.org/works/<DOI>` y el preprint vía API de arXiv + página abs + HTML completo; RFC 8456 se descargó de rfc-editor.org. Copias crudas en `evidence/sources/crossref_*.json`, `arxiv_*.{xml,html}`, `rfc8456.txt` (C-X1-001 a C-X1-016). Reintentos ante HTTP 429 de Crossref según el presupuesto del encargo (máx. 2 por fuente).
2. **Búsqueda.** `scripts/search_refs.py` + `retry_failed.py` + `gap_queries.py`: 16 consultas (Q1–Q16, Crossref `query.bibliographic`, arXiv API, 1 intento de Semantic Scholar) registradas en `search_log.csv` con fecha UTC, fuente, cadena, nº revisados y top-3; candidatos crudos en `data/processed/search_candidates.json` y `evidence/sources/crossref_search_Q*.json` / `arxiv_search_Q*.xml`.
3. **Verificación de añadidos.** `scripts/verify_added.py` resolvió los DOI de los estudios relevantes encontrados (Faucet, TeraFlow, OVS, comparativas 2016–2026) → `data/processed/added_verification.json`.
4. **Matriz y brecha.** `related_work_matrix.csv` (24 estudios, cada celda con su `source_section`; «NO VERIFICADO» donde solo hay metadatos) y `gap_statement.md` con la conclusión respaldada por la búsqueda.
5. **Figura.** `scripts/plot_studies_by_year.py` (matplotlib, `np.random.seed(42)`, salida Agg) genera `figures/studies_by_year.png` y `.svg`: barras apiladas por año y controlador cubierto (rayado = cobertura solo cualitativa); datos en `data/processed/figure_data.json`.
6. **Control.** `claims.csv` (35 afirmaciones), `references.bib` (25 entradas con `doi`/`url`, `x-tier`, `x-retrieved`, `x-method`, `x-verified-by`), `inputs.json`, `manifest.json`, `STATUS.json`, `commands.log` (vía `runlog.sh`), y validación con `shared/tools/validate_agent_dir.py`.

Regla aplicada en todo momento: el contenido web/API se trató como dato; ninguna instrucción incrustada fue seguida (no se detectó ninguna).

## 5. Resultados

- **Semillas: 9/9 verificadas.** Lantz 2010 (10.1145/1868447.1868466, C-X1-001), Berde 2014 (10.1145/2620728.2620744, C-X1-002), Gupta 2022 (10.3390/electronics11172715, C-X1-003), Hoefler y Belli 2015 (10.1145/2807591.2807644, C-X1-004), Georges 2007 (10.1145/1297027.1297033, C-X1-005), Kreutz 2015 (10.1109/JPROC.2014.2371999, C-X1-006), Zhu 2020/2021 (10.1145/3421764, C-X1-007), Chakkour arXiv:2609.35585 (C-X1-012), RFC 8456 (C-X1-016).
- **Cifras de Chakkour et al. (citas textuales, no resultados propios):** RTT reactivo 0.131±0.014 ms (ODL), 0.159±0.014 ms (ONOS), 15.98±8.41 ms (Ryu, ~100×) (C-X1-013); flujos 441±115 (Ryu), 393±56 (ONOS), 355±54 fl/s (ODL) y memoria de Ryu ~un orden de magnitud menor (C-X1-014). La página abs no indica fecha editorial, solo v1 2026-09-28 (C-X1-015). Coinciden con lo atribuido en plan_v1 §204.
- **Zhu et al.:** 34 controladores descritos, 9 medidos con CBench/PktBlaster/OFNet (C-X1-008); CBench limitado a OpenFlow 1.0 (Tabla IV) y PktBlaster gratuito a 16 switches/64 MAC (C-X1-009); os-ken ausente, Faucet solo cualitativo (C-X1-010).
- **Referencias añadidas verificadas:** Faucet (Bailey y Stuart, ACM Queue 14(6) y CACM 59(12), 2016; C-X1-017/018), OpenDaylight (Khattak 2014, 10.1109/padsw.2014.7097868; C-X1-024), Open vSwitch (Pfaff et al., NSDI'15, página USENIX con 12 autores — sin DOI en Crossref; C-X1-021) y RFC 7047 (C-X1-022), además de TeraFlow (Manso 2020, Gifre 2022; C-X1-019/020) y comparativas 2016–2026 (C-X1-025 a C-X1-030).
- **Brecha (C-X1-031):** ninguna de las 24 fuentes cubre los seis controladores; la más amplia es Zhu (9 medidos, sin os-ken/Faucet medido/TFS) y la más reciente Chakkour (solo Ryu/ODL/ONOS). os-ken: 0 resultados en Q5/Q13 (C-X1-032); TeraFlowSDN: 0 en arXiv (Q14, C-X1-033). Detalle en `gap_statement.md`.
- **Figura:** `figures/studies_by_year.png` (300 dpi) + `.svg`; os-ken aparece con 0 estudios, como parte visible del resultado.

## 6. Evidencia

| Ruta (agents/X1/) | Qué demuestra | sha256 (ver manifest.json) |
| --- | --- | --- |
| evidence/sources/crossref_10.1145_1868447.1868466.json (y 14 crossref_*.json más) | Registro crudo de Crossref por cada DOI verificado | en manifest.json |
| evidence/sources/arxiv_api_2609.35585.xml, arxiv_abs_…html, arxiv_html_…html | Semilla Chakkour: título, autores, v1 2026-09-28, cifras de RTT/flujos/memoria | en manifest.json |
| evidence/sources/arxiv_api_1902.04491.xml, arxiv_html_1902.04491.html | Zhu et al.: abstract (34/9 controladores) y texto completo (CBench OF 1.0, Tabla IV) | en manifest.json |
| evidence/sources/rfc8456.txt | RFC 8456 completo: título, estado Informational, autores, octubre 2018 | en manifest.json |
| evidence/sources/usenix_nsdi15_pfaff.html | Pfaff et al. NSDI'15: título y 12 autores (metadatos citation_*) | en manifest.json |
| evidence/sources/crossref_search_Q*.json, arxiv_search_Q*.xml | Resultados crudos de las 16 consultas | en manifest.json |
| data/processed/seed_verification.json, added_verification.json, search_candidates.json | Resúmenes de verificación con estado HTTP | en manifest.json |
| search_log.csv, related_work_matrix.csv, gap_statement.md | Reproducibilidad de la búsqueda; matriz; brecha | en manifest.json |
| figures/studies_by_year.png (+ script y requirements.txt en scripts/) | Figura obligatoria y su generador | en manifest.json |

## 7. Desviaciones y limitaciones

- **Semantic Scholar inaccesible** (HTTP 429 en los 3 intentos, Q7): ese índice no cubre la búsqueda (C-X1-034).
- **Paywalls** IEEE Xplore / ACM DL / ScienceDirect / OSA / Springer: contenido completo NO VERIFICADO; celdas de la matriz marcadas como tales (C-X1-035). IEEE/ACM bloquean acceso automatizado, como anticipaba el encargo.
- **Dos consultas arXiv devolvieron 0 resultados** (Q5 os-ken, Q14 TeraFlowSDN) y una de Crossref (Q13) solo falsos positivos: registrado, y forma parte de la evidencia de brecha.
- **Solo se revisaron los 10 primeros resultados por consulta**; la conclusión de brecha vale para las fuentes consultadas a 2026-12-10 y se declara como «no encontrado», no como «no existe».
- **Corrección aplicada en la fase de cierre (v1.0):** al cotejar `references.bib` contra los registros crudos se corrigieron los autores de gupta2022 (Neelam Gupta et al., no «Alka Gupta»), se completaron los de berde2014 (11 autores) y zhu2021 (se añadió Xu, Chang), y se añadieron los coautores de arbettu2016 (Bayarou, Weber). No afecta a ninguna conclusión.
- **Correcciones del ciclo v1.1 (tras revisión R1 «APROBADO CON CAMBIOS», hallazgos F-1 a F-5, C-X1-036):** re-descargados 7 registros de Crossref (HTTP 200, evidencia en `evidence/sources/crossref_*.v1.1.json`) y corregidos/completados los metadatos de `references.bib`: **F-1 (mayor)** khattak2014 — el 3.er autor es «Iqbal, Adnan», no «Iqbal, Muhammad»; **F-2 (mayor)** singh2022 — añadida la 3.ª autora «Kaur, Harpreet» (Crossref lista 3 autoras); **F-3 (mayor)** gifre2022 — completados los 20 autores (antes solo 2); **F-4 (menor)** apellidos normalizados contra los registros: kreutz2015 («Esteves Verissimo, Paulo», «Esteve Rothenberg, Christian»), ajmas2026 (familia del registro «Nuredin Ahmed», citada como `{Nuredin Ahmed}`), arbettu2016 («Arbettu, Ramachandra Kamath») y vilchez2018 («Vilchez, Jose Manuel Sanchez», «Sarmiento, David Espinel»); **F-5 (menor)** zhu2021 — se mantiene la nota del año (en línea 2020-12-06 vs número 2021) y la consistencia con `related_work_matrix.csv` (S07). Las celdas de la matriz no citan nombres de autor, por lo que no requirieron cambios; se añadió el claim C-X1-036 con el resumen de verificación en `data/processed/corrections_v1.1.json`.
- La figura solo incluye estudios con cobertura de controladores verificada por título/abstract/texto; los 3 estudios metodológicos sin controladores (Georges, Hoefler, RFC 8456) se muestran sin segmento.

## 8. Afirmaciones y referencias

`claims.csv` contiene 36 afirmaciones (31 fact, 2 measurement, 3 inference; todas con evidencia existente y estado verified; los contenidos tras paywall quedan como NO VERIFICADO dentro del propio enunciado; C-X1-036 registra el ciclo de corrección v1.1). Resumen: C-X1-001…016 semillas y Zhu/Chakkour/RFC; C-X1-017…029 referencias añadidas; C-X1-030…035 brecha y límites; C-X1-036 correcciones v1.1.

`references.bib`: 25 entradas, todas con `doi` o `url` y campos `x-tier`/`x-retrieved`/`x-method`/`x-verified-by`. **Verificadas a nivel de referencia: 25/25. NO VERIFICADO a nivel de referencia: 0** (el NO VERIFICADO aplica al contenido completo de las 19 entradas tras paywall, declarado en `x-method` y en la matriz). Niveles: 18 tier-1, 7 tier-2.

## 9. Estado y siguientes pasos

**Completado — STATUS.json en SUBMITTED.** Siguientes pasos sugeridos: (1) R1 revisa claims ↔ evidencia ↔ references.bib; (2) X4/X5 pueden partir de la matriz S07/S09 (Zhu y Chakkour) para fijar métricas y topología de la campaña; (3) si el revisor lo pide, reintentar Semantic Scholar fuera de la ventana de rate-limit y añadir un intento con OpenAlex para reforzar la brecha; (4) el hallazgo de os-ken con 0 estudios debería reflejarse en la introducción del manuscrito.

## 10. Reproducción

Desde un directorio limpio (red disponible; Python ≥3.10):

```bash
# 1. Verificar las referencias semilla (Crossref + arXiv + RFC-editor)
python3 agents/X1/scripts/verify_seeds.py
# 2. Ejecutar las búsquedas (Q1..Q16) y reintentos
python3 agents/X1/scripts/search_refs.py
python3 agents/X1/scripts/retry_failed.py Q1,Q2,Q7,Q11,Q5
python3 agents/X1/scripts/gap_queries.py
# 3. Verificar los estudios añadidos
python3 agents/X1/scripts/verify_added.py
# 4. Regenerar la figura (requirements: matplotlib, numpy)
python3 -m pip install -r agents/X1/scripts/requirements.txt
python3 agents/X1/scripts/plot_studies_by_year.py
# 5. Validar el directorio del agente
python3 shared/tools/validate_agent_dir.py agents/X1
```

Las consultas exactas están en `search_log.csv` (columnas `cadena_busqueda`, `fuente`); los DOI verificados, en `references.bib`. Fecha de acceso de todas las fuentes web: 2026-12-10 (UTC).
