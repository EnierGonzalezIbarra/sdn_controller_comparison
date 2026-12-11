# Revisión R1 · X1 «Literatura y trabajos relacionados» (v1)

**Veredicto: APROBADO CON CAMBIOS** · Revisado: 2026-12-10 (UTC) · Revisor: R1 · Método: «reproduce, no confíes».

## Versiones y hashes revisados

| Entregable | sha256 |
| --- | --- |
| agents/X1/report.md | `06647eb883f58dd27a8b50ff52c40463fa034aa874b520d3c3d57bcbaba2c1ac` |
| agents/X1/references.bib | `eb7f32e837481c9dbf0aa38793098e89ffcf205439a2e01bcb1d6671ac22182c` |
| agents/X1/claims.csv | `5a117792fec034a4aa6fcafb67b166e74081654cb6cdfea98b6c17a81b60626f` |
| agents/X1/gap_statement.md | `7917414abdd53c708f2413408ab83174185750da3af7ca1ec84f1ceeb4fc85d0` |
| agents/X1/related_work_matrix.csv | `e53567d48714730753aed7f5e8359345b83672e65660c4db60463207597a1450` |
| agents/X1/search_log.csv | `ce7753ca5a83d2219dfdc1f90ff4f9047211f3eb4c5a44420bfb741916faffbb` |
| agents/X1/manifest.json | `ef40c4ddef411328b19e973f372740131da7a917f31100e490b1bf9a43145c1c` |

## Comprobaciones (cumple / no cumple / no comprobable)

| # | Comprobación | Resultado | Evidencia (agents/R1/) |
| --- | --- | --- | --- |
| 1 | 9/9 referencias semilla resuelven y coinciden (título, autores, año) | **Cumple** (con 1 observación de forma, ver F-4) | data/processed/r1_refs_verification.json; evidence/crossref_redownload/ |
| 2 | Lantz 10.1145/1868447.1868466, Berde 10.1145/2620728.2620744, Gupta 10.3390/electronics11172715, Hoefler 10.1145/2807591.2807644, Georges 10.1145/1297027.1297033, Kreutz 10.1109/JPROC.2014.2371999, Zhu 10.1145/3421764, RFC 8456, arXiv 2609.35585 | Cumple: re-descarga en vivo Crossref/arXiv/rfc-editor | evidence/crossref_redownload/r1_crossref_*.json, r1_arxiv_2609_35585.xml, r1_rfc8456_header.txt |
| 3 | Muestra ≥25 % de las 25 entradas con random.seed(7) | Cumple: 7 no-semillas (ajmas2026, arbettu2016, bailey2016, jesi2026, manso2020, pfaff2015, zhu2019) + 9 semillas = 16; las 9 restantes también re-descargadas para cerrar el 100 % | r1_refs_verification.json (seed registrada) + r1_refs_rest.json |
| 4 | Cifras de Chakkour (RTT 0.131±0.014/0.159±0.014/15.98±8.41 ms; flujos 441±115/393±56/355±54; memoria ~un orden de magnitud; topología 500 hosts/19 switches/10 corridas/ping+iperf) respaldadas en la evidencia cruda | **Cumple** — literales localizados en arxiv_html_2609.35585.html (§1, §4.4, §5, Fig. 7, Tabla 3) | X1/evidence/sources/arxiv_html_2609.35585.html (verificado por R1) |
| 5 | Límites de CBench/PktBlaster de Zhu (34 controladores, 9 medidos, CBench OF 1.0/1.3 con problemas de compatibilidad, Tabla IV «Supports only OpenFlow 1.0», PktBlaster gratuito 16 switches/64 MAC, lista de 9 evaluados, os-ken ausente, Faucet solo cualitativo) | **Cumple** — literales en arxiv_html_1902.04491.html | X1/evidence/sources/arxiv_html_1902.04491.html |
| 6 | Brecha: ningún estudio cubre los seis; os-ken 0 en Q5/Q13; TFS 0 en arXiv Q14 | **Cumple** — Q5 totalResults=0, Q14 totalResults=0, Q13 = 10 falsos positivos, Q10 = 1 estudio Faucet; verifico también que ningún estudio identificado cubre los seis | evidence/crossref_redownload + X1/evidence/sources/arxiv_search_Q{5,10,14,16}.xml |
| 7 | x-tier: ninguna afirmación factual solo con nivel 4 | **Cumple** — references.bib solo tiene tier 1 (18) y tier 2 (7); paywall marcado NO VERIFICADO en la matriz (21/24 filas) | X1/references.bib, X1/related_work_matrix.csv |
| 8 | claims.csv ↔ evidencia: evidence_path existen | **Cumple** — 35/35 rutas existen; manifest 63/63 íntegro (recalculado) | script r1_verify_refs.py; auditoría de hashes |
| 9 | claims.csv ↔ evidencia: contenido sostiene los claims «verified» de brecha y cifras clave (más muestra completa) | **Cumple** — 35/35 «sostenido» (claims_audit.csv) | claims_audit.csv |
| 10 | Figura: reejecutar plot_studies_by_year.py desde copia limpia | **Cumple** — regenera sin error; PNG byte-idéntico (c7e98ac28ade…) | evidence/r1_x1_figure_rerun.log |
| 11 | Semantic Scholar inaccesible (429) | **Cumple (confirmado por R1)** — reprobe en vivo: HTTP 429 | evidence/crossref_redownload/r1_semanticscholar_probe.json |

## Hallazgos

| ID | Severidad | Hallazgo | Ubicación |
| --- | --- | --- | --- |
| F-1 | **Mayor** | Metadato incorrecto en `khattak2014`: la bib registra «Iqbal, Muhammad» y el registro de Crossref declara «Iqbal, Adnan» (10.1109/padsw.2014.7097868). El `x-method` ya declaraba autores no verificados, pero el campo `author` es erróneo y migraría al manuscrito. | references.bib, entrada khattak2014 |
| F-2 | **Mayor** | Metadatos incompletos en `singh2022`: Crossref lista 3 autores (Singh, Kaur Navjot, **Kaur Harpreet**); la bib solo registra 2. | references.bib, entrada singh2022 |
| F-3 | **Mayor** | Metadatos incompletos en `gifre2022`: Crossref lista 20 autores; la bib solo registra 2 (Gifre, Natalino). | references.bib, entrada gifre2022 |
| F-4 | Menor | Formas de apellido que difieren del registro (no bloquean, pero conviene normalizar en el manuscrito): kreutz2015 «Verissimo, Paulo» vs Crossref «Esteves Verissimo, Paulo» y «Rothenberg, Christian Esteve» vs «Esteve Rothenberg, Christian»; ajmas2026 «Ahmed, Nuredin» vs familia «Nuredin Ahmed»; arbettu2016 «Kamath Arbettu, Ramachandra» vs «Arbettu, Ramachandra Kamath»; vilchez2018 orden de apellidos compuestos. | references.bib |
| F-5 | Menor | `zhu2021`: Crossref `issued` = 2020-12-06 y `published-print` = 2021-11-30; la bib usa 2021 **con nota explicativa** — correcto, solo pedir consistencia al citar (año de número vs en línea). | references.bib, entrada zhu2021 |

Ningún hallazgo bloqueante: las 9 semillas resuelven y coinciden; las cifras clave están sostenidas por la evidencia cruda; la brecha está respaldada por las consultas reproducibles.

## Lo que NO pude comprobar

- El **contenido completo** de las 19 referencias tras paywall (IEEE Xplore, ACM DL, ScienceDirect, Springer, OSA): solo se contrastaron los registros de Crossref, tal como declaró X1 (queda NO VERIFICADO, no afecta a claims factuales).
- El texto completo de Semantic Scholar como índice de búsqueda: sigue en HTTP 429 (confirmado por R1 con su propia sonda).
- La corrección de F-1…F-3 queda pendiente de una v2 de `references.bib` (no la edito: el revisor no modifica la entrega).

## Conclusión

Los resultados centrales de X1 (verificación de semillas, cifras citadas de Chakkour y Zhu, brecha, figura reproducible) se reproducen y se sostienen. Los tres hallazgos mayores son metadatos de bibliografía (no semillas, no cifras del artículo) y se corrigen en una pasada menor antes de G5.
