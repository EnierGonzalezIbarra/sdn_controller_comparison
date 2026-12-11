# Revisión R1 · X2 «Auditoría de proyectos y congelación de versiones» (v1)

**Veredicto: APROBADO CON CAMBIOS** · Revisado: 2026-12-10 (UTC) · Revisor: R1 · Método: «reproduce, no confíes».

## Versiones y hashes revisados

| Entregable | sha256 |
| --- | --- |
| agents/X2/report.md | `ef6a126c86668334ae0ca8444fe125ad75e93876fb94367831250a3fb293cf5e` |
| agents/X2/projects_audit.csv | `51d2d8bc839092671ab77d95a92a6ea0a212e12bac68afcec2a748aeebc0c9f7` |
| agents/X2/claims.csv | `2b7ffae9d6d3a1f8f1e004ccb055a0df391fca1901ba41c766bee8b138b6ba6e` |
| agents/X2/versions.lock.yaml.propuesta | `60855985067d5cc379bf9a90d2cacc98340c37975ab3e640ebc51039807326dc` |
| agents/X2/protocols_matrix.csv | `46375fdb1fbd55e7bca941104bcf5b29ddcff828d6885faa9beb435a504077f6` |
| agents/X2/manifest.json | `d5b725ae2bb9361b2467b905db97c4947c402ce0848bade0ccba0327a360e057` |

## Comprobaciones (cumple / no cumple / no comprobable)

Muestra con semilla fija (misma sesión, ≥8 cifras clave; en total se re-abrieron en vivo ~25 fuentes primarias):

| # | Cifra / hecho de X2 | Re-verificación de R1 (fuente primaria en vivo) | Resultado | Evidencia |
| --- | --- | --- | --- | --- |
| 1 | Ryu PyPI 4.34 (2020-05-27T21:45:25Z) | PyPI JSON: idéntico | Cumple | evidence/live/ryu_pypi.json |
| 2 | Ryu último commit master d6cda4f427ff 2022-06-09T23:09:40Z «Merge PR #170» | API GitHub: idéntico (author=committer) | Cumple | evidence/live/ryu_lastcommit_github_api.json |
| 3 | Ryu licencia Apache-2.0; tag v4.34 (objeto c776e4cb6860…) | API GitHub + `git ls-remote`: idéntico | Cumple | evidence/live/ryu_repo_github_api.json, r1_lsremote_ryu.txt |
| 4 | os-ken PyPI 5.0.0 (2026-11-18T19:01:33Z, requires_python >=3.10) | PyPI JSON: idéntico | Cumple | evidence/live/osken_pypi.json |
| 5 | os-ken último commit 0315d97ea2cc 2026-11-25T13:48:51Z | API GitHub: idéntico | Cumple | evidence/live/osken_lastcommit_github_api.json |
| 6 | os-ken tag 5.0.0 → commit 1f6cf5221c69… | `git ls-remote` (^{}): idéntico | Cumple | evidence/live/r1_lsremote_osken.txt |
| 7 | os-ken 47 commits / 12 autores / bus factor 2 | Recalculado por R1 con código propio sobre data/raw: 47/12/bf=2 (Zuul 17, brianphaley 7); sin bots (Zuul): 30 commits, bf=3 | Cumple | data/processed/r1_bus_factor_recalc.json |
| 8 | Faucet último commit f01f62bb18ad 2026-12-09T20:41:35Z; release 1.10.12 (2026-03-05T01:17:57Z) | API GitHub: idéntico | Cumple | evidence/live/faucet_lastcommit_github_api.json, faucet_releases_github_api.json |
| 9 | Faucet 214 commits / 5 autores / bf=1 (gizmoguy 130 = 61 %) | Recalculado por R1: idéntico | Cumple | r1_bus_factor_recalc.json |
| 10 | Faucet requirements `os_ken==3.1.0` + `eventlet>=0.34.3`; setup.py `>=3.11` | raw.githubusercontent.com: idéntico | Cumple | evidence/live/faucet_requirements.txt, faucet_setup.txt |
| 11 | ONOS Maven onos-api 2.7.0, lastUpdated 20220729160713, sin 3.x | repo1.maven.org: idéntico; sin tags 3.x en ls-remote | Cumple | evidence/live/r1_onos_maven_metadata.xml, r1_lsremote_onos.txt |
| 12 | ONOS HEAD dd5172e5a6e1 2022-08-23T00:19:05Z | API GitHub: mismo SHA; **committer** 2022-08-23, **author** 2022-03-04 (ver F-2) | Cumple con observación | evidence/live/onos_lastcommit_github_api.json |
| 13 | ODL Chromium GA 29-jul-2026, SR1 24-oct-2026; Java 21/JDK 21, Maven ≥3.9.5 | docs.opendaylight.org (downloads + release notes): idéntico | Cumple | evidence/live/odl_downloads.html, odl_release_notes.html |
| 14 | ODL 3.352 commits / 17 autores / bf=1 (rovarga 2451 = 73 %) | Recalculado por R1 sobre data/raw: idéntico | Cumple | r1_bus_factor_recalc.json |
| 15 | TFS tag v8.0.0 (2026-11-11T19:33:32Z, commit 05ecc5eb…) | GitLab v4: idéntico (título «Release TeraFlowSDN Controller 8.0») | Cumple | evidence/live/r1_tfs_tags.json |
| 16 | TFS 1.111 commits / 15 autores en 12 m (develop) | **Reproducido en vivo** por R1 con API GitLab paginada y la ventana exacta de X2: 1111/15 (gifrerenom 625) | Cumple | data/processed/r1_tfs_live_count_window.json |
| 17 | TFS último commit develop 7a93061d 2026-12-09T18:36:52Z; Python 91.89 %; licencia Apache-2.0; driver «ryu» en master | GitLab v4: idéntico (lenguajes exactos; LICENSE «Apache License»; tree incluye ryu) | Cumple | evidence/live/r1_tfs_lastcommit_develop.json, r1_tfs_languages.json, tfs_license_master.txt, r1_tfs_drivers_master_tree.json |
| 18 | Ryu clasificadores Python 3.5–3.9 sin python_requires; README «NOT CURRENTLY MAINTAINED» | raw.githubusercontent.com: idéntico | Cumple | evidence/live/ryu_setup_cfg.txt, ryu_readme.txt |
| 19 | Contraste con plan v1 (6 puntos) | Todos correctos: os-ken 4.2.2→5.0.0 (PyPI) y merge eventlet 18-nov (no 16-nov); TFS v8.0.0 ya tiene tag (v7.0.0 sigue listado); Faucet main avanzó a 2026-12-09; Ryu/ONOS/ODL sin cambios | Cumple | evidencias de las filas 1–18 |
| 20 | versions.lock.yaml.propuesta | Coherente con la evidencia: fija versión + tag/commit + fuente para los 6; SHAs verificados por ls-remote/GitLab | Cumple (observaciones F-3/F-4) | versions.lock.yaml.propuesta |
| 21 | protocols_matrix.csv (2+ proyectos) | Ryu: README declara OpenFlow 1.0/1.2–1.5+Nicira, Netconf, OF-config, BGP — celdas correctas. TFS: SBIs v8.0.0 = NetConf OpenConfig/gNMI/P4, **sin** OpenFlow/OVSDB/BGP; NBIs = gRPC/REST con L2SM/L3SM/RFC8345 — celdas correctas. ODL (extra): release notes listan OpenFlow Plugin/OVSDB/NETCONF/gNMI/BGP-PCEP y no P4Runtime — correcto. ONOS (extra): README declara OpenFlow/P4Runtime, REST+CLI, BGP/SDN-IP — correcto | Cumple | evidence/live/{ryu_readme.txt, tfs_sbis.html, tfs_nbis.html, odl_release_notes.html, onos_readme.txt} |
| 22 | Figura (C-X2-067): sumas mensuales < ventana móvil | Recalculado desde commits_monthly.csv: TFS 1.041 vs 1.111 (diferencia exacta de la claim); Faucet 208 vs 214; ODL 3.275 vs 3.352 | Cumple | data/processed/commits_monthly.csv (X2) |
| 23 | ONOS: requisito Java NO VERIFICADO | Confirmado: el pom de onos-api 2.7.0 no declara versión de Java; README solo fija Bazel ≥1.0.0 | Cumple (declaración correcta) | X2/evidence/onos-api-2.7.0.pom |

Integridad del manifiesto de X2: **171/171 archivos íntegros** (hashes recalculados). claims.csv: 43/43 `evidence_path` existen; auditoría en claims_audit.csv (41 sostenido, 2 sostenido_parcial).

## Hallazgos

| ID | Severidad | Hallazgo | Ubicación |
| --- | --- | --- | --- |
| F-1 | **Mayor** | **Autores de TFS sin normalizar**: la API GitLab devuelta como «15 autores» mezcla identidades duplicadas — `gifrerenom` (624/625) y `Lluis Gifre Renom` (80–90) son la misma persona, y `wakbar` (51) y `Waleed Akbar` (106) también. Normalizando, los autores serían ~13 (gifrerenom acumularía 714/1111 ≈ 64 %). El **bus factor sigue siendo 1** y el total de commits (1111) es exacto, pero la columna `n_authors_12m` de projects_audit está sobreestimada y debe corregirse o anotarse. | projects_audit.csv fila tfs; C-X2-051 |
| F-2 | Menor | **Semántica de fechas del «último commit» no declarada**: los valores reportados son `committer date` (o `created_at` en GitLab), no `author date`. No contradice ninguna fuente citada (Atom y GitLab exponen committer), y en Ryu/Faucet/os-ken ambas coinciden, pero en ONOS difieren en meses (author 2022-03-04 vs committer 2022-08-23) y en ODL-yangtools en 27 min (07:59:27 vs 08:26:53). Declarar la semántica en projects_audit o en el informe. | projects_audit.csv filas onos/opendaylight |
| F-3 | Menor | versions.lock (ryu): `commit_sha: null` con la nota «NO_VERIFICADO: requeriría clonar» es incorrecto: `git ls-remote` muestra una sola línea para v4.34 (sin `^{}`), es decir, es un tag ligero y c776e4cb6860… **ya es el commit**. Se puede cerrar sin clonar. | versions.lock.yaml.propuesta, bloque ryu |
| F-4 | Menor | versions.lock (onos/faucet): el campo `tag_sha` de onos contiene el **commit** dereferenciado (a821487…; el objeto del tag anotado es c8f380d5…) y en os-ken se usa `commit_sha` para el dereferenciado. Renombrar/clarificar los campos para evitar ambigüedad objeto-tag vs commit. | versions.lock.yaml.propuesta |
| F-5 | Menor | El repo canónico de os-ken declarado (opendev.org/openstack/os-ken) no fue re-abierto en vivo por R1 (todas las comprobaciones se hicieron contra el espejo GitHub y PyPI, que coinciden entre sí); marcado no comprobable aquí. | versions.lock.yaml.propuesta, projects_audit.csv |

Ningún hallazgo bloqueante: ninguna cifra clave contradice su fuente primaria; los conteos, SHAs, tags, licencias y requisitos se reproducen exactamente; el contraste con el plan v1 es correcto en los 6 puntos.

## Lo que NO pude comprobar

- La **reejecución completa en vivo de `audit.py`** de X2: el cupo anónimo de api.github.com se agotó dos veces durante la sesión (60 req/h por IP, compartida); las comprobaciones de GitHub se hicieron con un presupuesto mínimo de endpoints clave y el resto con fuentes primarias equivalentes (Atom, ls-remote, raw, PyPI, Maven, GitLab, docs).
- Conteos de 12 meses **desde la API** para os-ken, Faucet y ODL (se recalcularon desde los datos crudos de X2, con resultados idénticos); solo el de TFS se reprodujo en vivo (API GitLab).
- Bus factor «sin bots» definitivo: mi contraprueba usa los autores normalizados por nombre del JSON crudo; una verificación por commit (author email vs committer) requeriría la API o un clon.
- opendev.org y Gerrit de ONOS (ver F-5 y limitación ya declarada por X2).
- La figura `commits_by_month.png` no se regeneró en copia limpia (el script requiere datos que dependen de la API); se validó su dato subyacente (C-X2-067) desde commits_monthly.csv.

## Conclusión

La auditoría de X2 es correcta y reproducible: ~25 cifras/hechos re-verificados contra fuentes primarias sin una sola contradicción, bus factor reproducido con código propio, propuesta de congelación coherente y publicable tras corregir F-1 (y deseablemente F-2…F-5) en una v2 menor.
