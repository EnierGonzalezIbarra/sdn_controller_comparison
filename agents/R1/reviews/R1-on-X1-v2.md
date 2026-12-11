# Re-revisión R1 · X1 «Literatura y trabajos relacionados» (v1.1, ciclo 2)

**Veredicto final: APROBADO** · Revisado: 2026-12-10 (UTC) · Revisor: R1 · Método: «reproduce, no confíes».

## Versiones y hashes revisados (v1.1)

| Entregable | sha256 |
| --- | --- |
| agents/X1/report.md | `acd82d2e2bb16ba576b9a79e7da5e73b1f3feeafed5535c9347e3ba3ce3c53b1` |
| agents/X1/references.bib | `f781fd2859e268f4c189470c30605e27aa2a1c7e77c8a2b81bc89a7b3a67bd49` |
| agents/X1/claims.csv | `f44cf46b3e6412d942669093fdec8190990c279cccaeb90a131e46a38681234c` |

## Verificación de cada corrección (F-1…F-5)

| ID | Corrección de X2→X1 | Re-verificación de R1 (re-descarga independiente de Crossref) | Resultado |
| --- | --- | --- | --- |
| F-1 | khattak2014 → «Iqbal, Adnan» | Registro 10.1109/padsw.2014.7097868: «Iqbal, Adnan» — la bib v1.1 coincide | ✔ Corregido |
| F-2 | singh2022 + «Kaur, Harpreet» | Registro 10.1016/j.micpro.2022.104715: Singh, Kaur Navjot, Kaur Harpreet — bib v1.1 con 3 autoras | ✔ Corregido |
| F-3 | gifre2022 20 autores | Registro 10.1364/ofc.2022.m3z.15: 20 autores; bib v1.1 con 20/20 en el mismo orden (comparación normalizada incl. `{de Dios}`, `Mu{\~n}oz`) | ✔ Corregido |
| F-4 | Apellidos normalizados (kreutz2015, arbettu2016, vilchez2018, ajmas2026) | kreutz2015 «Esteves Verissimo, Paulo» / «Esteve Rothenberg, Christian»; arbettu2016 «Arbettu, Ramachandra Kamath»; vilchez2018 «Vilchez, Jose Manuel Sanchez» / «Sarmiento, David Espinel»; ajmas2026 familia «Nuredin Ahmed» — todos coinciden con Crossref | ✔ Corregido |
| F-5 | Nota de zhu2021 mantenida | La nota «Publicación en línea el 6 de diciembre de 2020» sigue en la bib; Crossref issued 2020-12-06 / published-print 2021-11-30 | ✔ Correcto |

Evidencia de R1: `data/processed/r1_refs_v2_recheck.json` + re-descargas crudas en `evidence/crossref_redownload/r1_v2_crossref_*.json`. La claim nueva **C-X1-036** existe, su `evidence_path` (`data/processed/corrections_v1.1.json`) existe y su contenido describe exactamente las correcciones que R1 reprodujo; los 7 archivos `evidence/sources/*.v1.1.json` de X1 existen.

## Regresión (lo no cambiado)

| Comprobación | Resultado |
| --- | --- |
| 9 semillas en la bib v1.1 (título, año, DOI/URL) | ✔ 9/9 correctas e inalteradas (kreutz2015 solo cambió a la forma correcta de Crossref) |
| Validador `validate_agent_dir.py agents/X1` | ✔ OK (exit 0) |
| Manifiesto X1 íntegro (hashes recalculados) | ✔ 71/71 |
| claims.csv v1.1: `evidence_path` existen | ✔ 36/36 |
| claims_audit del ciclo 1 (35 claims) | Sin cambios relevantes; la brecha y las cifras clave no se tocaron |

## Hallazgos

Ninguno residual de severidad mayor o bloqueante. Observación menor: la comparación normalizada de gifre2022 requiere deshacer escapes BibTeX (`{de Dios}`, `Mu{\~n}oz`) — presentacional, no un error.

## Lo que NO pude comprobar

- El contenido tras paywall de las 19 referencias (sin cambios: NO VERIFICADO declarado, ya aceptado en el ciclo 1).
- Semantic Scholar sigue en 429 (no reintentado en este ciclo; no afecta).

## Conclusión

Las cinco correcciones se implementan correctamente y se sostienen en re-descargas independientes de Crossref; las semillas y la integridad del manifiesto no sufrieron regresión. **X1 v1.1: APROBADO.**
