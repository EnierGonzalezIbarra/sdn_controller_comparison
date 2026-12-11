# Informe R1: Revisión de referencias y hechos (X1 y X2)

## 1. Resumen

Revisé las entregas X1 (literatura) y X2 (auditoría de proyectos) aplicando «reproduce, no confíes». Para X1 re-descargué en vivo **25/25** referencias (9 semillas + muestra `random.seed(7)` de 7 + las 9 restantes), verifiqué los literales de Chakkour y Zhu en la evidencia cruda, la brecha (Q5/Q14 = 0; Q13 = falsos positivos) y regeneré la figura en copia limpia (PNG byte-idéntico). Para X2 re-abrí ~25 fuentes primarias (PyPI, GitHub API, Maven, GitLab ETSI, docs ODL/TFS, `git ls-remote`, LICENSE), recalculé el bus factor con código propio y reproduje en vivo el conteo de 12 meses de TFS (1111/15). Veredictos: **X1 APROBADO CON CAMBIOS** (3 mayores de metadatos de bibliografía, 2 menores); **X2 APROBADO CON CAMBIOS** (1 mayor: autores de TFS sin normalizar; 4 menores). Ninguna cifra clave resultó contradictoria con su fuente.

## 2. Objetivo y alcance

Encargo (plan v2 §7 y su descripción): comprobar cada referencia de X1 (DOI resuelve y metadatos coinciden, muestra ≥25 % con semilla fija), el respaldo de las afirmaciones que alimentarán el artículo, la regla de `x-tier`, la consistencia claims↔evidencia y la reproducción de la figura; y para X2 una muestra ≥8 de cifras clave contra fuentes primarias, el contraste con los hechos del plan v1 (21/22-nov-2026), la coherencia de `versions.lock.yaml.propuesta`, el bus factor recalculado con código propio y 2 proyectos de `protocols_matrix.csv`.

Quedó fuera: el contenido completo de las 19 referencias de X1 tras paywall (NO VERIFICADO, declarado por X1), la reejecución íntegra en vivo de `audit.py` de X2 (cupo de api.github.com agotado dos veces durante la sesión), opendev.org y Gerrit de ONOS.

## 3. Entradas

| Origen | Archivo | sha256 (primeros 16) |
| --- | --- | --- |
| M0 | tasks/X1.md · tasks/X2.md · shared/plan_v1.md · shared/plan_v2.md · shared/decisions.md | `faf7bb301c25ab11` · `12b395f7307a112c` · `b3fd67f102a94efe` · `7b2c10922eb39be5` · `07896f7ca66cc996` |
| X1 | report.md · references.bib · claims.csv · gap_statement.md · related_work_matrix.csv · search_log.csv · manifest.json | `06647eb883f58dd2` · `eb7f32e837481c9d` · `5a117792fec034a4` · `7917414abdd53c70` · `e53567d487147307` · `ce7753ca5a83d221` · `ef40c4ddef411328` |
| X2 | report.md · projects_audit.csv · claims.csv · versions.lock.yaml.propuesta · protocols_matrix.csv · manifest.json | `ef6a126c86668334` · `51d2d8bc83909267` · `2b7ffae9d6d3a1f8` · `60855985067d5cc3` · `46375fdb1fbd55e7` · `d5b725ae2bb9361b` |
| X2 | data/raw/commits_{os-ken,faucet,tfs,odl}_clean.json (para el recálculo del bus factor) | `9164186bbd4b2156` · `0c3dd7a39b6409f0` · `5cb7bba4c445c1da` · `21eb9b44ad1efd58` |
| X1/X2 | evidencia cruda citada por los claims (Chakkour/Zhu HTML, Q5/Q10/Q13/Q14, osken_eventlet, pom ONOS) | ver inputs.json |

Lista completa con hashes en `inputs.json`. No modifiqué ningún archivo de `agents/X1/` ni `agents/X2/`; la figura de X1 se regeneró en `/tmp/r1_repro_x1`.

## 4. Método

1. **Integridad previa:** recalculé los sha256 de los manifiestos de X1 (63/63) y X2 (171/171) y verifiqué la existencia de los 78 `evidence_path`.
2. **Referencias (X1):** `scripts/r1_verify_refs.py` con parser BibTeX propio, `random.seed(7)` → muestra de 7 no-semillas (ajmas2026, arbettu2016, bailey2016, jesi2026, manso2020, pfaff2015, zhu2019) más las 9 semillas; comparación automática de título/apellidos/año contra Crossref/arXiv/rfc-editor/USENIX y copia cruda en `evidence/crossref_redownload/`. Las 9 restantes se cerraron con re-descargas ante HTTP 429 (backoff) → `r1_refs_rest.json`.
3. **Respaldo (X1):** búsquedas de literales en la evidencia cruda (RTT/flujos/memoria de Chakkour; CBench/PktBlaster/lista de Zhu), totales `totalResults` de Q5/Q10/Q14/Q16, los 10 ítems de Q13, y verificación de `x-tier` y `evidence_path` de los 35 claims.
4. **Figura (X1):** copia limpia a `/tmp/r1_repro_x1`, reejecución y comparación de sha256 del PNG.
5. **Hechos (X2):** `scripts/r1_verify_x2_live.py` + curl + `git ls-remote` (código propio, no el de X2): PyPI JSON, GitHub API (endpoints clave), Maven Central, GitLab v4 de ETSI, docs ODL/TFS, README/setup/requirements en raw, LICENSE; salidas crudas en `evidence/live/`.
6. **Bus factor:** `scripts/r1_bus_factor.py` recalcula os-ken/faucet/tfs/odl desde `agents/X2/data/raw/` con definición de C-X2-060 más contraprueba sin bots (dependabot/renovate/zuul); y conteo en vivo de TFS con la API GitLab paginada usando la ventana exacta de X2.
7. **Salidas:** reviews de X1 y X2, `link_check.csv` (62), `claims_audit.csv` (78), `claims.csv` (17), `evidence/`, archivos de control y validación final.

## 5. Resultados

**Ciclo 2 (re-revisión de las v1.1, 2026-12-10): X1 — APROBADO; X2 — APROBADO (2 menores residuales).** Las cinco correcciones de X1 se reproducen contra re-descargas independientes de Crossref: khattak2014 «Iqbal, Adnan», singh2022 con 3 autoras, gifre2022 con 20/20 autores en el orden del registro, apellidos normalizados (kreutz2015, arbettu2016, vilchez2018, ajmas2026) y nota de zhu2021 mantenida [C-R1-018]. En X2, la canonización TFS por email es correcta: mi recálculo propio sobre el raw actualizado da **9 autores, gifrerenom 714/1111 = 64,3 %, bus factor 1**, y sondas en vivo de la API GitLab confirman los emails de las fusiones («Lluis Gifre Renom»→lluis.gifre@cttc.es; «mansoca»→wakbar@cttc.es) [C-R1-019]; los nuevos SHAs del lock (os-ken objeto 584eae20/commit 1f6cf522; onos objeto c8f380d5/commit a821487e; ryu ligero c776e4cb) coinciden con mi ls-remote del ciclo 1 [C-R1-020]; la columna de semántica de fechas declara committer-date como identifiqué. Regresión limpia: validadores OK en ambos, manifiestos íntegros (X1 71/71, X2 174/174), 9/9 semillas sin cambios, evidence_path 36/36 y 45/45. Hallazgos residuales en X2 (menores): R-1 los conteos de `tfs_author_emails.json` difieren del raw final (705 vs 714 para Gifre; ambos suman 1111 — anotar procedencia o regenerar) [C-R1-021]; R-2 la fusión de Katsikas es por nombre, no por email (no cambia el resultado) [C-R1-022]. Detalle completo en `reviews/R1-on-X1-v2.md` y `reviews/R1-on-X2-v2.md`.

**Ciclo 1 — X1 — APROBADO CON CAMBIOS.** 25/25 referencias resuelven y coinciden con el registro vivo; 9/9 semillas correctas (zhu2021: Crossref `issued` 2020-12-06, `published-print` 2021-11-30; el año 2021 de la bib va con nota — correcto). Las cifras de Chakkour (0.131±0.014/0.159±0.014/15.98±8.41 ms; 441±115/393±56/355±54 fl/s; memoria ~un orden de magnitud) y los límites de CBench/PktBlaster de Zhu están sostenidos por literales en la evidencia cruda [C-R1-005]. La brecha está respaldada [C-R1-006]; Semantic Scholar sigue en 429 (reproducido) [C-R1-007]. La figura regenera byte-idéntica [C-R1-008]. Sin claim factual solo con nivel 4; manifiesto íntegro. Hallazgos: **3 mayores** — `khattak2014` con autor erróneo (bib «Iqbal, Muhammad» vs Crossref «Iqbal, Adnan») [C-R1-003], `singh2022` sin la tercera autora (Kaur, Harpreet) y `gifre2022` con 2 de 20 autores [C-R1-004]; 2 menores (formas de apellido; nota zhu2021).

**X2 — APROBADO CON CAMBIOS.** ~25 cifras/hechos re-verificados en vivo, ninguno contradice su fuente [C-R1-010]: PyPI 4.34 y 5.0.0 con fechas exactas, últimos commits (ryu/faucet/os-ken/onos), release 1.10.12, Maven 2.7.0 (lastUpdated 20220729160713, sin 3.x), tags por ls-remote (v4.34, 5.0.0→1f6cf52, 1.10.12, 2.7.0→a821487), licencias Apache-2.0 y EPL-1.0, ODL Chromium GA/SR1 y Java 21, TFS v8.0.0 (tag+commit+fecha), lenguajes (91.89 % Python) y driver «ryu» en master. Bus factor recalculado: os-ken 47/12/2, faucet 214/5/1, tfs 1111/15/1, odl 3352/17/1 — idéntico a X2; sin bots os-ken sería 3 [C-R1-011]. Conteo TFS 12m reproducido en vivo: 1111/15 [C-R1-012]. Contraste con plan v1 correcto en los 6 puntos [C-R1-014]; `versions.lock.propuesta` coherente [C-R1-015]; matriz de protocolos correcta para Ryu/TFS/ODL/ONOS [C-R1-016]. Hallazgos: **1 mayor** — autores de TFS sin normalizar (gifrerenom/Lluis Gifre Renom; wakbar/Waleed Akbar): `n_authors_12m` 15→~13, bus factor sigue 1 [C-R1-013]; 4 menores (semántica committer/author de fechas sin declarar; v4.34 es tag ligero; campos tag_sha/commit_sha; opendev no re-abierto).

## 6. Evidencia

| Ruta (agents/R1/) | Qué demuestra | sha256 (en manifest.json) |
| --- | --- | --- |
| evidence/crossref_redownload/ (27 JSON/XML/TXT) | Re-descarga en vivo de las 25 referencias de X1 + sonda Semantic Scholar | en manifest.json |
| data/processed/r1_refs_verification.json · r1_refs_rest.json | Comparación título/autores/año con seed(7) registrada; resto de DOI | en manifest.json |
| evidence/r1_x1_figure_rerun.log | Figura de X1 regenerada sin error; PNG idéntico | en manifest.json |
| evidence/live/ (33 archivos) | Fuentes primarias de X2 re-abiertas en vivo (PyPI, GitHub API, ls-remote, Maven, GitLab, docs, raw, LICENSE) | en manifest.json |
| data/processed/r1_x2_live_checks.json | Resumen de cada comprobación en vivo de X2 | en manifest.json |
| data/processed/r1_bus_factor_recalc.json · r1_tfs_live_count_window.json | Bus factor recalculado (4 proyectos + sin bots) y conteo TFS 12m en vivo (1111/15) | en manifest.json |
| reviews/R1-on-X1-v1.md · R1-on-X2-v1.md | Veredictos con hallazgos por severidad | en manifest.json |
| evidence/live/r1_v2_tfs_emails_probe.json | Sondas en vivo de author_email por identidad TFS ambigua (justificación de la canonización) | en manifest.json |
| data/processed/r1_refs_v2_recheck.json + evidence/crossref_redownload/r1_v2_crossref_*.json | Re-descarga independiente de 7 registros Crossref para las correcciones de X1 v1.1 | en manifest.json |
| reviews/R1-on-X1-v2.md · R1-on-X2-v2.md | Veredictos finales del ciclo 2 con hallazgos y regresión | en manifest.json |
| link_check.csv (62) · claims_audit.csv (78) · claims.csv (17) | Trazabilidad de la revisión | en manifest.json |

## 7. Desviaciones y limitaciones

- **Cupo de api.github.com agotado dos veces durante la sesión** (60 req/h por IP compartida; headers mostraron `remaining: 0` y, al reintentar, `used: 8`). Consecuencias: no reejecuté `audit.py` en vivo; los conteos 12m de os-ken/faucet/ODL se recalcularon desde los datos crudos de X2 (idénticos) y solo TFS se reprodujo desde la API; quedaron por abrir en vivo os-ken `repo`, `languages` de TFS se resolvió por otra ruta y `maven-metadata` requirió 2 reintentos por 429. Todo lo demás quedó cubierto por fuentes primarias equivalentes.
- No reabrí el contenido tras paywall de 19 referencias de X1 (ya NO VERIFICADO por X1) ni Gerrit de ONOS/opendev.org.
- Nota operativa: en `agents/R1/evidence/` existían restos de una pasada previa del propio R1; los moví a `evidence/prior_run_baseline/` para que la evidencia viva de esta sesión quede separada y trazable.
- El bus factor «sin bots» usa nombres normalizados por cadena; una verificación por email requeriría API/clone.

## 8. Afirmaciones y referencias

22 claims (C-R1-001…C-R1-022; 17 del ciclo 1 + 5 del ciclo 2) en `claims.csv`, todos `verified` con evidencia en `agents/R1/`. Auditoría por claim: X1 35/35 «sostenido», X2 41/43 «sostenido» y 2 «sostenido_parcial» (C-X2-014 fechas de eventlet leídas en la evidencia de X2 sin re-apertura en vivo; C-X2-068 orden de la API /tags no reproducido) — 78 filas en `claims_audit.csv`. `references.bib` registra solo las fuentes de mi re-verificación (10 entradas, tier 3, con `x-retrieved`/`x-method`/`x-verified-by`); no introduzco referencias nuevas para el artículo. Auditoría de URL/DOI en `link_check.csv` (62 filas).

## 9. Estado y siguientes pasos

Estado: **SUBMITTED** (ciclos 1 y 2 completos). Veredictos finales tras el ciclo 2: **X1 v1.1 APROBADO** (sin hallazgos residuales mayores; solo una observación de escapes BibTeX) y **X2 v1.1 APROBADO** (2 menores residuales: R-1 procedencia de los conteos de `tfs_author_emails.json`; R-2 fusión de Katsikas por nombre). Siguientes pasos: (1) X2 puede regenerar/anotar `tfs_author_emails.json` desde el raw final y añadir la nota del caso «mansoca» (git mal configurado) en la próxima pasada documental; opcionalmente cerrar `tag_object_sha` de TFS con `git ls-remote` del repo ETSI; (2) M0 puede publicar `shared/versions.lock.yaml`; (3) en G5, R1 re-ejecuta este protocolo sobre las referencias del manuscrito.

## 10. Reproducción

```bash
cd /home/z/my-project/download/workspace/agents/R1
python3 scripts/r1_verify_refs.py        # re-descarga en vivo de references.bib de X1 (seed 7)
python3 scripts/r1_verify_x2_live.py     # re-apertura en vivo de fuentes primarias de X2
python3 scripts/r1_bus_factor.py         # recálculo propio del bus factor desde data/raw de X2
python3 scripts/r1_make_audits.py        # regenera link_check.csv y claims_audit.csv
# figura de X1 en copia limpia (sin escribir en agents/X1):
rm -rf /tmp/r1_repro_x1 && cp -r ../X1/{scripts,data,figures} /tmp/r1_repro_x1/ \
  && cd /tmp/r1_repro_x1 && python3 scripts/plot_studies_by_year.py
# conteo en vivo de TFS 12m (ventana exacta de X2): bloque GitLab paginado documentado en
# r1_bus_factor.py y resultado en data/processed/r1_tfs_live_count_window.json
python3 /home/z/my-project/download/workspace/shared/tools/validate_agent_dir.py \
        /home/z/my-project/download/workspace/agents/R1
```

Requiere red (Crossref, arXiv, PyPI, Maven, GitLab ETSI, docs ODL/TFS, github.com) y Python ≥3.10 sin dependencias externas. El cupo de api.github.com es 60 req/h por IP: si está agotado, sustituir por feeds Atom, `git ls-remote`, raw.githubusercontent.com y PyPI/Maven/GitLab como en esta revisión. Semilla de muestreo: `random.seed(7)`.
