# Informe X2: Auditoría de proyectos y congelación de versiones (v1.1)

> **v1.1 (ciclo de corrección 2, tras revisión R1 «APROBADO CON CAMBIOS»)**: aplica los hallazgos F-1 a F-4 de `agents/R1/reviews/R1-on-X2-v1.md`: normalización de autores de TFS por email (F-1), declaración de la semántica de fechas (F-2) y separación tag\_object\_sha / commit\_sha en versions.lock (F-3, F-4). Sin cambios en el resto.

## 1. Resumen

Se auditó la madurez de los seis controladores SDN (Ryu, os-ken, Faucet, ONOS, OpenDaylight, TeraFlowSDN) consultando fuentes primarias (GitHub REST API, PyPI JSON API, Maven Central, GitLab de ETSI, documentación oficial, `git ls-remote`) y se congeló una versión por proyecto. Todo proyecto tiene datos de último commit, última versión/tag, commits y autores de 12 meses, bus factor y licencia SPDX; solo quedó NO VERIFICADO el requisito de Java de ONOS. Resultados clave: Ryu sigue congelado (0 commits en 12 meses); os-ken ya publica 5.0.0 (18-nov-2026) con eventlet eliminado; Faucet activo con bus factor 1; OpenDaylight suma 3.352 commits en 6 mirrors con bus factor 1; TFS tiene ya el tag v8.0.0 en GitLab. Estado: SUBMITTED.

## 2. Objetivo y alcance

Encargo (tasks/X2.md): localizar el repositorio canónico de los seis proyectos, calcular con APIs web último commit, último tag/release, commits y autores de 12 meses y bus factor; leer licencia (SPDX), requisitos de Python/Java y dependencias; tabular protocolos declarados por la documentación oficial en `protocols_matrix.csv`; y escribir la propuesta de congelación `versions.lock.yaml.propuesta` (X2 no puede escribir en `shared/`; desviación operativa registrada en decisions.md D-003).

Quedó fuera del alcance: clonar repositorios o usar PyDriller (no garantizado en este entorno); probar instalaciones; verificar CVEs o issues abiertos/cerrados (dimensiones de otros agentes); cualquier desarrollo 3.x de ONOS fuera de GitHub/Maven que requiera explorar Gerrit a mano.

## 3. Entradas

| Origen | Archivo | sha256 |
| --- | --- | --- |
| M0 | tasks/X2.md | `12b395f7307a112cfe6129fb009b9f3c62079446381d71b00b58591b371839c5` |
| M0 | shared/plan_v1.md | `b3fd67f102a94efe1ca8cd1a74083b988adad8be7a99ab33c265253299ec8b71` |
| M0 | shared/plan_v2.md | `7b2c10922eb39be5940e566a65c3dfba2a0b465b369be38404ea92439c77cdee` |
| R1 (v1.1) | agents/R1/reviews/R1-on-X2-v1.md | `1a7615eabe8c4a6c528a00a6aeefcba2f2feb8b5ba4e4afffd217c42f71433aa` |
| R1 (v1.1) | agents/R1/evidence/live/onos_lastcommit_github_api.json | `38d2c4041fc2d7eafa3aa26e0a4cee8a3530bc5ede57f02df86dd6b7b5cfa909` |
| R1 (v1.1) | agents/R1/evidence/live/r1_lsremote_onos.txt | `73880028e0d49b97aa5f75af7dee10fcf598442e61ea6428d7ff1a99a323a31a` |

Los hashes fueron recalculados con `sha256sum` y coinciden con `inputs.json`. La evidencia en vivo de R1 usada en v1.1 se copió a `evidence/imported_from_R1/` con atribución. No se usaron salidas de otros agentes ejecutores. El contenido de repositorios y páginas web se trató como dato, nunca como instrucción.

## 4. Método

1. **Metadatos de repositorio**: `GET https://api.github.com/repos/{owner}/{repo}` (pushed_at, default_branch, license.spdx_id, language) → `evidence/{proyecto}_repo.json`. TeraFlowSDN vía `https://labs.etsi.org/rep/api/v4/projects/tfs%2Fcontroller`.
2. **Último commit**: `GET /commits?per_page=1` por proyecto; para ONOS, ante el agotamiento del rate limit de la API (60 req/h sin autenticar, compartida por IP), respaldo con el feed Atom primario `github.com/opennetworkinglab/onos/commits/master.atom`.
3. **Commits de 12 meses**: `GET /commits?per_page=100&page=N&since=<cutoff UTC>` (y para os-ken, paginación desde HEAD con filtro local de fecha; GitLab: `repository/commits?ref_name=develop&since=...`). Las páginas crudas quedan en `data/raw/`. El recuento final se filtra por fecha de autor ≥ inicio de ventana para no contar commits fuera de la ventana que traen las páginas sin `since`.
4. **Tags/releases**: `/tags` y `/releases` de la API de GitHub, `maven-metadata.xml` de Maven Central, `repository/tags` de GitLab y `git ls-remote --tags` (registrado; salidas crudas en `evidence/*_tags_lsremote.txt`), imprescindible porque la API `/tags` de GitHub no ordena por fecha.
5. **Versiones Python**: PyPI JSON API (`pypi.org/pypi/{ryu,os-ken}/json`), `setup.py`/`setup.cfg` en raw.githubusercontent.com. **Java**: release notes de ODL; pom de `onos-api-2.7.0.pom` en Maven Central.
6. **Bus factor**: autores ordenados por número de commits de la rama principal en la ventana de 12 meses; bus factor = mínimo número de autores que acumulan ≥ 50 % de esos commits (C-X2-060). Sin autenticación, sin aleatoriedad; fechas en UTC.
7. **Script único**: `scripts/audit.py` consulta las APIs y emite `data/processed/projects_audit.csv` (copiado a la raíz), `data/processed/commits_monthly.csv` y la figura; `scripts/plot_commits.py` regenera la figura desde el CSV. Modo `--cache` reutiliza la evidencia cruda ya descargada para regenerar los cálculos sin red.

## 5. Resultados

**Tabla maestra** (consulta final 2026-12-10T22:04:33Z; ventana 12 meses desde 2025-12-10; fuente: `projects_audit.csv`, `data/processed/audit_results.json`):

| Proyecto | Repo canónico | Último commit (rama ppal.) | Última versión/tag | Commits 12m | Autores 12m | Bus factor | Licencia SPDX |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ryu | github.com/faucetsdn/ryu | 2022-06-09 (d6cda4f427ff) [C-X2-002] | PyPI 4.34 (27-may-2020); tag v4.34 [C-X2-001, C-X2-005] | 0 [C-X2-003] | 0 | n/a (sin commits) | Apache-2.0 [C-X2-004] |
| os-ken | opendev.org/openstack/os-ken (espejo GitHub) | 2026-11-25 (0315d97ea2cc) [C-X2-011] | PyPI 5.0.0 (18-nov-2026); tag 5.0.0 [C-X2-010, C-X2-013] | 47 [C-X2-012] | 12 | 2 | Apache-2.0 |
| Faucet | github.com/faucetsdn/faucet | 2026-12-09 (f01f62bb18ad) [C-X2-021] | release 1.10.12 (5-mar-2026) [C-X2-020] | 214 [C-X2-022] | 5 | 1 | Apache-2.0 |
| ONOS | github.com/opennetworkinglab/onos (espejo de Gerrit) | 2022-08-23 (dd5172e5a6e1) [C-X2-031] | Maven onos-api 2.7.0 (2022) [C-X2-030] | 0 [C-X2-033] | 0 | n/a (sin commits) | Apache-2.0 |
| OpenDaylight | git.opendaylight.org/gerrit (6 mirrors en GitHub) | 2026-12-10 (yangtools 3c8d5fb26184) [C-X2-044] | Chromium GA 29-jul-2026; SR1 24-oct-2026 [C-X2-040] | 3.352 [C-X2-042] | 17 | 1 (rovarga 73 %) | EPL-1.0 (controller) [C-X2-043] |
| TeraFlowSDN | labs.etsi.org/rep/tfs/controller | 2026-12-09 (7a93061d, develop) [C-X2-055] | tag v8.0.0 (11-nov-2026, 05ecc5eb…) [C-X2-050] | 1.111 (develop) [C-X2-051] | 9 (normalizados, F-1) | 1 (gifrerenom 64,3 %) | Apache-2.0 [C-X2-052] |

> **Nota v1.1 (F-1, mayor)**: la fila de TFS corrige los autores del v1 (15 → **9**): la evidencia por `author_email` en las páginas crudas de GitLab demuestra que `gifrerenom` = `Lluis Gifre Renom`, `wakbar` = `Waleed Akbar` = `mansoca`, `armingol` = `Pablo Armingol`, `rahhal` = `Mohamad Rahhal` y `sgambelluri` = `andrea sgambelluri` [C-X2-070, evidence/tfs_author_emails.json]. El recuento de commits (1.111) y el bus factor (1, gifrerenom 714/1111 = 64,3 %) son consistentes con lo verificado por R1.
>
> **Nota v1.1 (F-2, menor)**: todas las fechas de «último commit» son **committer date** (GitHub API `commit.committer.date`; GitLab API `created_at`), no author date; la columna `last_commit_date_semantics` de `projects_audit.csv` lo declara por fila. La discrepancia visible es ONOS: dd5172e5a6e1 tiene author date 2022-03-04T15:03:35Z y committer date 2022-08-23T00:19:05Z (verificado en vivo por R1; copia en `evidence/imported_from_R1/onos_lastcommit_github_api.json`) [C-X2-071]; en ODL-yangtools la diferencia es de 27 minutos. En Ryu, Faucet y os-ken ambas fechas coinciden.

**Requisitos de runtime**: Ryu sin `python_requires` (clasificadores 3.5–3.9 en master; PyPI hasta 3.7) [C-X2-006]; os-ken ≥3.10 [C-X2-010]; Faucet ≥3.11, con `os_ken==3.1.0` y `eventlet>=0.34.3` solo en Python ≥3.12 [C-X2-023, C-X2-024]; ONOS: Java NO VERIFICADO [C-X2-034, C-X2-069]; ODL Java 21/JDK 21 [C-X2-041]; TFS: MicroK8s v1.29.15, Python 91.89 % del repo [C-X2-053].

**Figura**: `figures/commits_by_month.png` (+ .svg), script `scripts/plot_commits.py`, datos `data/processed/commits_monthly.csv`. Las sumas por mes calendario (p. ej. TFS 1.041) son menores que los totales de 12 meses (1.111) porque la ventana móvil incluye días de dic-2025 [C-X2-067]. La figura solo usa fechas, no autores, por lo que la normalización F-1 no la afecta.

**Matriz de protocolos** (`protocols_matrix.csv`, una URL de documentación por celda afirmativa): Ryu declara OpenFlow 1.0/1.2–1.5 + Nicira, NETCONF/OF-config, OVSDB (app rest_vtep), BGP, NBI REST; os-ken hereda OpenFlow y BGP de su base Ryu; Faucet declara OpenFlow 1.3 multi-tabla y BGP, NBI YAML declarativa + Prometheus; ONOS declara southbound OpenFlow/P4Runtime, BGP/SDN-IP, NBI REST+CLI (OVSDB/NETCONF/gNMI no verificados en README); ODL declara OpenFlow Plugin, OVSDB, NETCONF/YANG, gNMI, BGP-PCEP, NBI REST/RESTCONF; TFS declara NETCONF OpenConfig, gNMI, P4, NBI REST+gRPC (sin OpenFlow directo, pero mantiene driver Ryu en master [C-X2-054]).

## 6. Evidencia

| Ruta | Qué demuestra | sha256 (en manifest.json) |
| --- | --- | --- |
| evidence/ryu_pypi.json | 4.34, fecha y classifiers (C-X2-001) | (manifest) |
| evidence/ryu_lastcommit.json + ryu_lastcommit_summary.json | último commit master 2022-06-09 (C-X2-002) | (manifest) |
| evidence/ryu_repo.json, odl_license.json, faucet_repo.json, onos_repo.json, osken_repo.json | licencias y metadatos (C-X2-004, C-X2-043) | (manifest) |
| evidence/*_tags_lsremote.txt | tags v4.34, 5.0.0, 1.10.12 vía git ls-remote (C-X2-005, 013, 025) | (manifest) |
| evidence/osken_eventlet_commits.txt | fechas del parche y merge «Remove eventlet support» (C-X2-014) | (manifest) |
| evidence/os-ken_pypi.json | 5.0.0, requires_python (C-X2-010) | (manifest) |
| evidence/faucet_releases.json, faucet_lastcommit.json | release 1.10.12 y actividad de main (C-X2-020, 021) | (manifest) |
| evidence/onos_maven_metadata.xml, onos_master.atom, onos_tags.json, onos-api-2.7.0.pom | ONOS 2.7.0, HEAD 2022, sin tags 3.x (C-X2-030…032, 034) | (manifest) |
| evidence/sources/odl_downloads.html, odl_release_notes_index.html | Chromium GA/SR1 y Java 21 (C-X2-040, 041) | (manifest) |
| data/raw/commits_*_pNN.json + commits_*_clean.json | commits de 12 meses por proyecto (C-X2-003, 012, 022, 033, 042, 051) | (manifest) |
| evidence/tfs_tags.json, tfs_license_api.json, tfs_languages.json, tfs_author_emails.json, tfs_drivers_master_tree.json, tfs_lastcommit_develop.json | TFS v8.0.0, licencia, lenguajes, canonización de autores (F-1), driver Ryu (C-X2-050, 052…055, 070) | (manifest) |
| evidence/imported_from_R1/onos_lastcommit_github_api.json | ONOS: author date 2022-03-04 vs committer date 2022-08-23 (F-2, evidencia en vivo de R1 importada; hash en inputs.json) | (manifest) |
| evidence/logs/audit_run_*.log, fetch_missing_run.log, plot_commits.log, validator_output.txt | bitácora de ejecución y validador | (manifest) |

## 7. Desviaciones y limitaciones

- **Rate limit de api.github.com (60 req/h por IP sin autenticar, compartida)**: la primera pasada agotó el cupo (varios HTTP 403/429) y hubo que hacer una segunda pasada tras el reset (`scripts/fetch_missing.py`). En la tercera pasada el cupo volvió a agotarse y los «último commit» se recuperaron con fuentes primarias alternativas: página 1 cacheada de commits (os-ken) y feed Atom (ONOS). Los extremos afectados quedan registrados en `audit_results.json._meta.unverified`.
- **API `/tags` de GitHub sin orden cronológico**: para Ryu y os-ken la primera entrada no es la versión más reciente (C-X2-068); se resolvió con `git ls-remote` + PyPI/releases.
- **Bus factor con bots**: dependabot/renovate cuentan como autores; se reportan tal cual y el detalle por autor está en `audit_results.json` para que el revisor recalcule sin ellos si lo estima.
- **ODL no es un repositorio único**: se suman 6 mirrors Gerrit→GitHub; los proyectos AAA/L2Switch/TransportAPI quedan fuera del recuento (subestima el total agregado).
- **TFS**: el recuento usa la rama develop (la de despliegue documentado); master se usó para el último commit alternativamente en la pasada 1; ambos quedaron en evidencia.
- **NO VERIFICADO (2)**: requisito de Java de ONOS (C-X2-069) y, por extensión, cualquier SPDX agregado único de la distribución ODL (la licencia se verificó por proyecto: EPL-1.0 en controller).
- **Correcciones v1.1 (hallazgos de R1)**:
  - **F-1 (mayor, corregido)**: autores de TFS sin normalizar. En el v1 se reportaban 15 autores; la evidencia por `author_email` demuestra 5 fusiones (gifrerenom = Lluis Gifre Renom; wakbar = Waleed Akbar = mansoca; armingol = Pablo Armingol; rahhal = Mohamad Rahhal; sgambelluri = andrea sgambelluri) → **9 autores**, bus factor 1 (gifrerenom 714/1111 = 64,3 %). R1 estimaba ~13 solo con los dos pares visibles en su top-10; el análisis por email (evidence/tfs_author_emails.json, derivado de las páginas crudas de GitLab, sin nuevas llamadas de red) encontró tres pares adicionales. La normalización vive en `scripts/audit.py` (TFS_AUTHOR_CANON) y los CSV se recalcularon con ella. En os-ken, Faucet y ODL no se detectaron duplicados equivalentes (todos son logins de GitHub y R1 reprodujo sus recuentos: 12, 5 y 17).
  - **F-2 (menor, corregido)**: semántica de fechas declarada (columna `last_commit_date_semantics` en projects_audit.csv y nota en la sección 5); discrepancia de ONOS (author 2022-03-04 vs committer 2022-08-23) documentada con la evidencia en vivo de R1 importada.
  - **F-3 (menor, corregido)**: versions.lock (ryu): v4.34 es un tag ligero (una sola línea en git ls-remote, sin `^{}`), luego `commit_sha = c776e4cb…`; eliminada la nota «requeriría clonar».
  - **F-4 (menor, corregido)**: versions.lock: campos separados y documentados `tag_object_sha` (objeto del tag anotado) y `commit_sha` (commit dereferenciado) en los 6 proyectos; onos 2.7.0 corregido (tag_object_sha c8f380d5… según ls-remote de R1; commit_sha a821487…).
  - **F-5 (menor, registrado, no corregible por X2)**: R1 no pudo re-abrir en vivo opendev.org (repo canónico de os-ken); queda «no comprobable» en su revisión. X2 no introduce cambios al respecto.

## 8. Afirmaciones y referencias

45 claims verificados (C-X2-001…C-X2-071) en `claims.csv`, incluidas las correcciones v1.1 (C-X2-070 normalización de TFS, C-X2-071 semántica de fechas); 2 puntos NO VERIFICADO (requisito Java de ONOS; SPDX agregado de ODL). Las 47 fuentes, todas de nivel 3 (repositorios y documentación oficial) con `x-tier`, `x-retrieved` y `x-method`, están en `references.bib`: PyPI JSON API, GitHub REST API (repos, commits, tags, releases, license), feed Atom de ONOS, Maven Central (metadata + pom), GitLab v4 de ETSI (proyecto, tags, commits, languages, LICENSE, tree), `git ls-remote`, raw.githubusercontent.com (README, setup.py/cfg, requirements.txt) y documentación oficial (readthedocs de Ryu, docs.faucet.nz, docs.opendaylight.org, tfs.etsi.org, docs.openstack.org).

**Contraste con el plan v1 (hechos del 21/22-nov-2026, re-verificados el 10-dic-2026)**:

| Hecho plan v1 | Re-verificación X2 | Diferencia |
| --- | --- | --- |
| Ryu 4.34 (27-may-2020); último commit master 9-jun-2022 (PR #170); README «NOT CURRENTLY MAINTAINED»; hub eventlet | PyPI 4.34 [C-X2-001]; d6cda4f427ff 2022-06-09T23:09:40Z «Merge pull request #170» [C-X2-002]; 0 commits en 12 meses [C-X2-003] | **Sin cambios** |
| os-ken 4.2.2 (20-ago-2026); eliminación de eventlet en master 16-nov-2026 sin release | PyPI **5.0.0** (18-nov-2026) [C-X2-010]; parche «Remove eventlet support» 2026-10-21, merge 2026-11-18 [C-X2-014]; 5.0.0 publicada 2026-11-18T19:01Z, tras el merge | **Cambios**: nueva versión 5.0.0 y eventlet ya eliminado en una release publicada (fecha del merge: 18-nov, no 16-nov) |
| Faucet 1.10.12 (5-mar-2026); requirements fija os_ken==3.1.0; último commit main 19-nov-2026 | 1.10.12 sigue siendo la última release [C-X2-020]; os_ken==3.1.0 confirmado [C-X2-023]; último commit main **2026-12-09** [C-X2-021] | **Sin cambios de versión**; main avanzó (fecha de último commit más reciente) |
| ONOS: Maven 2.7.0 (2022); último commit master 23-ago-2022; sin tags 3.x | Maven 2.7.0 (lastUpdated 20220729) [C-X2-030]; HEAD dd5172e5a6e1 2022-08-23 [C-X2-031]; sin tags 3.x [C-X2-032] | **Sin cambios** |
| ODL Chromium GA 29-jul-2026 (SR1 24-oct-2026); Titanium-SR3 LTS hasta mar-2028; Java 21 | Confirmado en downloads.html y release notes [C-X2-040, C-X2-041] | **Sin cambios** |
| TFS R8 anunciada (11-nov-2026) pero GitLab listaba v7.0.0 como última; driver Ryu en develop | GitLab ya lista **v8.0.0** creado 2026-11-11T19:33:32Z (commit 05ecc5eb…) [C-X2-050]; driver «ryu» en master [C-X2-054] | **Cambios**: la R8 ya tiene tag en GitLab (el plan v1 solo la tenía como anuncio) |

## 9. Estado y siguientes pasos

Estado: **SUBMITTED** (completado; 2 puntos NO VERIFICADO documentados, no bloqueantes).

Siguientes pasos sugeridos: (1) R1 revisa y M0 publica `versions.lock.yaml` en `shared/` (D-003); (2) el agente de instalabilidad (dimensión J) puede apoyarse en los requisitos de runtime aquí verificados; para ONOS conviene fijar la versión de Java en una imagen oficial (p. ej. la documentación de la 2.7.0 o su Dockerfile) para cerrar C-X2-069; (3) el análisis del bus factor puede recalcularse excluyendo bots con `data/processed/audit_results.json.bus_factor_detail`; (4) para la dimensión A, un conteo de issues y releases por año complementaría esta auditoría.

## 10. Reproducción

Desde un directorio limpio con Python ≥3.10 (`pip install -r agents/X2/scripts/requirements.txt`; requests, matplotlib):

```bash
cd agents/X2
# 1) corrida en vivo (~60-90 peticiones; el cupo anónimo de api.github.com es 60/h por IP)
python3 scripts/audit.py            # genera evidence/, data/raw/, data/processed/ y figures/
python3 scripts/plot_commits.py     # regenera figures/commits_by_month.png y .svg desde el CSV
# 2) corrida offline sobre la evidencia ya descargada (sin red, salvo GitLab si falta algo)
python3 scripts/audit.py --cache
# 3) tags verificados con git (comandos registrados en commands.log):
git ls-remote --tags https://github.com/faucetsdn/ryu        # evidence/ryu_tags_lsremote.txt
git ls-remote --tags https://github.com/openstack/os-ken     # evidence/osken_tags_lsremote.txt
git ls-remote --tags https://github.com/faucetsdn/faucet     # evidence/faucet_tags_lsremote.txt
# 4) validación del directorio
python3 /home/z/my-project/download/workspace/shared/tools/validate_agent_dir.py \
        /home/z/my-project/download/workspace/agents/X2
```

Cifras y endpoints exactos: ver sección 4, `commands.log` y `data/processed/audit_results.json`. Si el cupo de la API se agota a mitad de corrida, reintentar al siguiente reset horario (los 403/429 quedan en `evidence/logs/`).
