# Informe R5: revisión de X8 (seguridad, licencias y reproducibilidad) — fase documental

## 1. Resumen

Se revisó la entrega v1.0 de X8 (fase documental de las dimensiones H e I, parcial por D-001) re-produciendo, no confiando: recálculo de los 61 hashes del manifest (61/61 OK), muestra aleatoria con semilla fija de 15 CVEs re-verificados contra la API 2.0 de NVD (15/15 coinciden en fecha, estado, severidad y descripción), re-ejecución de keywordSearch=ryu (mismos 15 IDs y tamaño idéntico), re-apertura de 6 URLs documentales (byte-idénticas a las copias de X8), regeneración del CSV y la figura en copia limpia (idénticos), y validador OK. El caso singular «Faucet SDN Ryu version 4.34» está bien tratado y trazable. Veredicto: APROBADO, con 2 hallazgos menores.

## 2. Objetivo y alcance

Encargo de R5: revisar la entrega de X8 en su fase documental verificando (1) CVEs contra NVD, (2) reproducibilidad de las consultas, (3) TLS/NBI documental, (4) checklist_H.csv, (5) honestidad de los pendientes, (6) control (validador, hashes, claims, STATUS) y (7) figura. Regla central: «reproduce, no confíes». Todo lo revisado está en modo solo lectura; R5 escribe solo en agents/R5/.

## 3. Entradas

| Origen | Archivo | sha256 (recalculado) |
| --- | --- | --- |
| M0 | tasks/X8.md | `4ddae2fe1d6b4cc2535571728cf95c4f5133a7d7bafe161cd7f35325e8ecabf0` |
| M0 | shared/plan_v1.md | `b3fd67f102a94efe1ca8cd1a74083b988adad8be7a99ab33c265253299ec8b71` |
| M0 | shared/plan_v2.md | `7b2c10922eb39be5940e566a65c3dfba2a0b465b369be38404ea92439c77cdee` |
| M0 | shared/decisions.md | `72d52f03e7209d8d6dcebc1d151bf0e6d2eb97913277729437eeddb3ae45cbc6` |
| X8 (entrega) | report.md, security_notes.md, cve_history.csv, checklist_H.csv, claims.csv, manifest.json, scripts, JSON NVD, fuentes HTML | listado completo con hashes reales en `inputs.json` |

## 4. Método

1. **Semilla fija 20261210**: muestreo aleatorio de 15 filas de cve_history.csv (12 included=true + 5 included=false; incluye 4 CVEs del caso «Faucet SDN Ryu 4.34» y exclusiones F1/F3/F5/F6). Registro en `evidence/logs/sample_selection.txt`.
2. **Re-descarga NVD por CVE** (`?cveId=`): JSON crudo en `evidence/nvd/CVE-*.json`; comparación programática (fecha, estado, severidad V31→V30→V2, descripción) con `scripts/recheck_nvd.py` → `data/processed/nvd_recheck_summary.csv`.
3. **Reproducibilidad keywordSearch**: re-ejecución de `?keywordSearch=ryu` (2026-12-11) y comparación de totalResults, IDs y bytes contra el JSON crudo de X8 (2026-12-10).
4. **TLS/NBI**: re-apertura de 6 URLs citadas (Ryu TLS, ODL OpenFlow Plugin, ODL AAA, ONOS Controller.java, Faucet configuration, TFS NBIs), comparación sha256 con las copias de X8 y greps de las frases clave (`evidence/logs/url_recheck.txt`).
5. **Checklist y control**: greps sobre las copias locales de X8 para 6 celdas; recálculo de hashes (`scripts/verify_x8_manifest.py`); verificación de rutas de evidencia de claims.csv; validador compartido sobre X8; regeneración de CSV y figura en copia limpia (`/tmp/r5_clean`).

## 5. Resultados de la revisión

**Muestra NVD (15/15 COINCIDE).** Sin discrepancias en fecha de publicación, `vulnStatus`, score/severidad (incluida la convención de métrica V31→V30→V2 y Primary/Secondary) ni descripción. Caso singular «Faucet SDN Ryu version 4.34»: NVD rotula así al paquete ryu 4.34 (descripciones «parser.py in Faucet SDN Ryu 4.34» confirmadas re-descargando 6 de los 9); X8 los incluye bajo ryu con nota explicativa por fila y los excluye bajo faucet con motivo F5 y «cruce con ryu» — criterio aplicado sin contradicciones y trazable. Exclusiones muestreadas correctas: CVE-2026-92862 (F1, app Android «Ticket Ryutsu Center»), CVE-2024-48809 (F6, sdran-in-a-box/onos-a1t en Go), CVE-2018-10898 (F3, tripleo-heat-templates con ODL solo como entorno).

**Reproducibilidad.** `keywordSearch=ryu` re-ejecutado: 15 resultados, mismos IDs, respuesta de 38795 B idéntica en tamaño; la entrega es reproducible tal cual. Copia limpia: `build_cve_history.py` reproduce cve_history.csv y los dos CSV procesados byte-idénticos; `plot_cves.py` reproduce la figura (PNG byte-idéntico; el SVG difiere solo en `dc:date` y el id de clip-path de matplotlib).

**TLS/NBI.** Las 6 URLs re-abiertas devolvieron HTTP 200 y son **byte-idénticas** a las copias de X8; el contenido respalda cada celda muestreada (Ryu TLS sí; ODL TLS sí y AAA sí; ONOS TlsMode en código; Faucet «no declarado» — única mención TLS es EAP 802.1X; TFS NBI REST+gRPC sin auth).

**Checklist H.** 30 celdas, ninguna sin valor ni sin evidencia; spot-check de 6 celdas coherente con las fuentes.

**Control.** Validador sobre X8: OK. Manifest de X8: 61/61 hashes correctos. Claims: 0 evidencias rotas. STATUS SUBMITTED coherente con parcial declarado; report.md §7 lista 5 pendientes para la fase con testbed; SBOM/grype y prueba TLS declarados pendientes, no estimados.

## 6. Evidencia

| Ruta | Qué demuestra | sha256 (en manifest.json propio) |
| --- | --- | --- |
| evidence/nvd/CVE-*.json (15) | Respuestas crudas NVD por CVE re-descargadas | (manifest) |
| evidence/nvd/reeval_ryu.json | keywordSearch=ryu re-ejecutado por R5 | (manifest) |
| data/processed/nvd_recheck_summary.csv | Comparación 15/15 COINCIDE | (manifest) |
| evidence/logs/sample_selection.txt | Muestra con semilla 20261210 | (manifest) |
| evidence/logs/nvd_cve_recheck.log | Log de re-verificación NVD | (manifest) |
| evidence/logs/url_recheck.txt | 6 URLs re-abiertas, idénticas, con frases clave | (manifest) |
| evidence/logs/clean_rebuild.log | Regeneración en copia limpia idéntica | (manifest) |
| evidence/logs/manifest_recheck.log | 61/61 hashes de X8 OK; claims sin rutas rotas | (manifest) |
| evidence/logs/validator_X8_output.txt | Validador sobre X8 = OK | (manifest) |
| scripts/recheck_nvd.py, scripts/verify_x8_manifest.py | Scripts de verificación de R5 | (manifest) |
| reviews/R5-on-X8-v1.md | Informe de revisión con veredicto | (manifest) |

## 7. Desviaciones de la revisión (hallazgos)

**Veredicto: APROBADO.** Hallazgos: **bloqueantes 0; mayores 0; menores 2**:
- **M-1 (menor)** `security_notes.md` §1.1 de X8 referencia `evidence/nvd/queries_log.json`, que no existe (el log real es `queries_log.txt`). Puntero colgado; el dato subyacente está y es correcto.
- **M-2 (menor)** `manifest.json` de X8 usa descripciones plantilla para varios archivos (p. ej. `queries_log.txt` descrito como «respuesta cruda NVD API 2.0»; 24 archivos de fuentes comparten descripción). Los hashes son correctos; afecta solo la legibilidad.

Nota sin severidad: el SVG de la figura no es bit-idéntico al regenerarlo (metadatos de matplotlib); el PNG sí, y la reproducibilidad de datos queda garantizada.

Desviaciones de la revisión: ninguna respecto al protocolo; la wiki de ONOS no se re-intentó (X8 la declaró inaccesible y sustituyó por código fuente oficial, procedimiento correcto).

## 8. Afirmaciones y referencias

14 claims (C-R5-001…C-R5-014) en `claims.csv`, todas `verified` con evidencia local. Referencias re-abiertas por R5 en `references.bib` con `x-tier`, `x-retrieved` y `x-method`: NVD API 2.0 (nivel 2) y 6 fuentes oficiales nivel 3 (Ryu readthedocs, OpenDaylight OpenFlow Plugin y AAA, ONOS Controller.java en GitHub, Faucet docs, TFS NBIs).

## 9. Estado y siguientes pasos

Estado: **SUBMITTED**. Veredicto registrado en `reviews/R5-on-X8-v1.md`: APROBADO, sin cambios obligatorios. Siguientes pasos sugeridos: (1) X8 corrige M-1 y M-2 en la siguiente iteración (fase con testbed); (2) la fase con testbed debe cerrar los 5 pendientes que X8 declaró (SBOM/grype, prueba funcional TLS, checklist sobre imágenes, barrido NVD por CPE, duplicado CVE-2023-24279/CVE-2023-30093); (3) no se requiere re-entrega documental de X8.

## 10. Reproducción

Desde la raíz del workspace (`workspace/`), Python ≥3.10 y curl (respetar el rate limit de NVD sin clave: ~5 req/30 s; los scripts intercalan esperas):

```bash
cd agents/R5
# 1) Recalcular los hashes del manifest de X8 y comprobar las evidencias de sus claims
python3 -I scripts/verify_x8_manifest.py
# 2) Re-verificar la muestra de CVEs contra NVD (15 peticiones cveId; JSON en evidence/nvd/)
python3 -I scripts/recheck_nvd.py        # semilla fija 20261210 (muestra en evidence/logs/sample_selection.txt)
# 3) Re-ejecutar una keywordSearch y comparar
curl -sS -m 60 -o evidence/nvd/reeval_ryu.json \
  "https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch=ryu"
# 4) Regenerar la entrega CVE de X8 en copia limpia y comparar (ver evidence/logs/clean_rebuild.log)
# 5) Validar este directorio
python3 -I /home/z/my-project/download/workspace/shared/tools/validate_agent_dir.py \
        /home/z/my-project/download/workspace/agents/R5
```

La comparación de las URLs documentales se reproduce con las copias en `evidence/sources/` y el resumen en `evidence/logs/url_recheck.txt`. La selección de la muestra es determinista con `random.seed(20261210)`.
