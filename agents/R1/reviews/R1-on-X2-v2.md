# Re-revisión R1 · X2 «Auditoría de proyectos y congelación de versiones» (v1.1, ciclo 2)

**Veredicto final: APROBADO** (con 2 hallazgos menores residuales, no bloqueantes) · Revisado: 2026-12-10 (UTC) · Revisor: R1 · Método: «reproduce, no confíes».

## Versiones y hashes revisados (v1.1)

| Entregable | sha256 |
| --- | --- |
| agents/X2/report.md | `34397865458b11427669bd701c8ad77151f0c6767e30ffd9a63e37e612f59c45` |
| agents/X2/projects_audit.csv | `678ca8cc8e104e74f61eb5a31e620c508ee534afe60064998472da544de0c6b3` |
| agents/X2/claims.csv | `a1ee8cbd1fc20b5f8e136e0e4715442d1c62b66fa1ee992b3171b61c5d711ae9` |
| agents/X2/versions.lock.yaml.propuesta | `460135f3c8edafd1e094e25afb4b1befde710ac62b5b0e81b2ac06dd52a4f537` |

## Verificación de cada corrección (F-1…F-4)

| ID | Corrección | Re-verificación de R1 | Resultado |
| --- | --- | --- | --- |
| F-1 | Autores TFS normalizados por email: 15 → **9 personas**, 1111 commits, bus factor 1, gifrerenom 714/1111 = 64,3 % | Recalculado con **código propio** sobre el raw actualizado (`data/raw/commits_tfs_clean.json`, campo canónico): 9 autores, gifrerenom 714 (64,3 %), wakbar 164, armingol 91, Katsikas 47, rahhal 47, sgambelluri 42, Natalino 4, velazquez 1, BabisChat 1 → **bf = 1**. ✔ reproducción exacta. Además verifiqué en vivo la **justificación por email** de cada fusión con la API GitLab (`evidence/live/r1_v2_tfs_emails_probe.json`): «Lluis Gifre Renom» → author_email `lluis.gifre@cttc.es` (commit 7a93061d) = mismo email que `gifrerenom`; «mansoca» → author_email `wakbar@cttc.es` (commit 427d7ccc) — la fusión por email es correcta y está documentada; «velazquez» → `j.velamar@telefonica.com`, persona distinta, sin fusionar ✔ | ✔ Corregido (ver menores R-1, R-2) |
| F-2 | Columna `last_commit_date_semantics` | Añadida en projects_audit.csv: «committer date (GitHub API: commit.committer.date; GitLab API: created_at); no author date» — declara exactamente la semántica que R1 identificó en el ciclo 1 | ✔ Corregido |
| F-3 | Ryu: tag ligero, commit_sha = c776e4cb6860… | Coincide con mi `git ls-remote` del ciclo 1 (una sola línea, sin `^{}`); `tag_object_sha: null` con justificación | ✔ Corregido |
| F-4 | Campos `tag_object_sha` vs `commit_sha` separados | os-ken: objeto `584eae20b756…`, commit `1f6cf5221c69…`; onos: objeto `c8f380d5e137…`, commit `a821487ebbac…` — **ambos pares coinciden exactamente con mi ls-remote en vivo del ciclo 1** (`agents/R1/evidence/live/r1_lsremote_{osken,onos}.txt`); faucet: tag ligero 29b167bd ✔; TFS: `tag_object_sha` declarado NO_VERIFICADO honestamente (requeriría ls-remote del repo ETSI) | ✔ Corregido |

La claim nueva **C-X2-070** existe, su `evidence_path` existe y el mapa `TFS_AUTHOR_CANON` en `scripts/audit.py` refleja exactamente las fusiones justificadas por email.

## Regresión (lo no cambiado)

| Comprobación | Resultado |
| --- | --- |
| Validador `validate_agent_dir.py agents/X2` | ✔ OK (exit 0) |
| Manifiesto X2 íntegro (hashes recalculados) | ✔ 174/174 |
| claims.csv v1.1: `evidence_path` existen | ✔ 45/45 |
| Cifras del ciclo 1 no tocadas (ryu/os-ken/faucet/onos/ODL: últimos commits, tags, licencias, requisitos) | ✔ Sin cambios respecto a lo verificado en vivo en el ciclo 1 (los valores de projects_audit.csv v1.1 coinciden con mis fuentes primarias del ciclo 1) |
| Contraste con plan v1 | Sin cambios; sigue correcto |

## Hallazgos residuales

| ID | Severidad | Hallazgo | Ubicación |
| --- | --- | --- | --- |
| R-1 | Menor | **Los conteos de `evidence/tfs_author_emails.json` no coinciden con el raw final**: el archivo atribuye 705 commits a la identidad Gifre (625+80), Natalino 10, Katsikas 48, rahhal 48, velazquez 2 (suma 1111), mientras el raw final y la claim C-X2-051 dan gifrerenom 714, Natalino 4, Katsikas 47, rahhal 47, velazquez 1 (también 1111). La cifra reclamada (714/1111 = 64,3 %) es correcta contra el raw —que R1 reprodujo—, pero quien audite solo el JSON de emails calcularía 705 (63,5 %). Origen probable: dos capturas con filtrado de ventana distinto (author vs committer date). Regenerar el archivo desde el raw final o anotar la diferencia de procedencia. | evidence/tfs_author_emails.json vs C-X2-051 |
| R-2 | Menor | **La fusión de «Georgios P. Katsikas» es por nombre, no por email**: el mismo author_name aparece con dos emails (`gkatsikas@ubitech.eu` y `91-katsikasg@users.noreply.labs.etsi.org`). Muy probablemente la misma persona (el noreply corresponde al usuario `katsikasg` de labs.etsi.org), pero el método declarado («canonizar por author_email idéntico») no la cubre. No cambia el resultado (el nombre ya era una sola cadena en el raw). | TFS_AUTHOR_CANON; tfs_author_emails.json |
| R-3 | Nota | «mansoca» → wakbar: la fusión está justificada por email (verificado en vivo) y documentada, pero el nombre de usuario sugiere la cuenta de Carlos Manso con git mal configurado; vale la pena una nota de una línea en el informe para el artículo. | audit.py comentario F-1 |

Ninguno bloqueante; no afectan al bus factor (1), al total de commits (1111) ni a la propuesta de congelación.

## Lo que NO pude comprobar

- `tag_object_sha` del tag v8.0.0 de TFS: requeriría `git ls-remote` del repositorio ETSI (X2 lo declara NO_VERIFICADO; el commit dereferenciado sí está verificado por la API GitLab).
- El re-intento de verificar cada fusión TFS email-por-email para los 1111 commits: verifiqué sondas en vivo de una commit por identidad ambigua (Lluis Gifre Renom, mansoca, Katsikas, velazquez, Natalino); las fusiones restantes (wakbar/Waleed Akbar, armingol/Pablo Armingol, rahhal/Mohamad Rahhal, sgambelluri) usan emails idénticos en el propio archivo de pares, que es internamente consistente en la asignación aunque no en los conteos (R-1).

## Conclusión

Las cuatro correcciones se implementan y se sostienen: la canonización TFS es correcta (verificada con código propio y sondas de email en vivo), la semántica de fechas queda declarada y el lock ahora distingue objeto-tag vs commit con SHAs que coinciden con mi evidencia en vivo. **X2 v1.1: APROBADO**; con R-1 y R-2 como anotaciones menores para el artículo o una futura pasada de limpieza. M0 puede publicar `shared/versions.lock.yaml`.
