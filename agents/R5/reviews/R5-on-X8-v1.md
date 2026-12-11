# Revisión R5 sobre X8 v1 — Seguridad, licencias y reproducibilidad (fase documental)

**Revisor:** R5 · **Fecha:** 2026-12-11 · **Objeto:** entrega v1.0 de `agents/X8/` (STATUS: SUBMITTED, parcial declarado conforme a D-001).

## Veredicto: **APROBADO**

La entrega es reproducible, trazable y honesta sobre sus límites. No se encontró ningún hallazgo bloqueante ni mayor; quedan dos hallazgos menores anotados (M-1, M-2) que no requieren re-entrega.

## Versión y hashes de lo revisado

- X8 STATUS.json: `state=SUBMITTED, version=1.0, updated=2026-12-10T23:53:30Z`.
- Hashes reales recalculados por R5 en `inputs.json` (18 archivos revisados, incluidos report.md, security_notes.md, cve_history.csv, checklist_H.csv, claims.csv, manifest.json y JSON crudos de NVD).
- Verificación del manifest de X8: **61/61 archivos OK, 0 mismatches, 0 missing** (`evidence/logs/manifest_recheck.log`).

## Comprobaciones

| # | Comprobación | Resultado | Evidencia |
| --- | --- | --- | --- |
| 1 | Muestra aleatoria de CVEs (semilla fija 20261210), ≥8 filas, con included=true y false | **CUMPLE** — 15 filas (12 true + 5 false); fecha, estado, severidad y descripción coinciden con NVD re-descargado en 15/15 | `data/processed/nvd_recheck_summary.csv`, `evidence/logs/nvd_cve_recheck.log`, JSON en `evidence/nvd/CVE-*.json` |
| 2 | Caso singular «Faucet SDN Ryu version 4.34» (9 CVEs) | **CUMPLE** — NVD rotula así al paquete ryu 4.34 (verificado re-abriendo 6 de los 9: 2020-35139, 2024-28732, 2024-34483/86/87/89); X8 los incluye bajo ryu con nota explicativa por fila y los excluye bajo faucet con motivo F5 y «cruce con ryu». Tratamiento documentado y trazable | `cve_history.csv` (columna nota), `data/processed/nvd_recheck_summary.csv` |
| 3 | Criterio de inclusión/exclusión pre-escrito y aplicado sin contradicciones | **CUMPLE** — F1 (CVE-2026-92862 = app Android «Ticket Ryutsu Center», correcto), F5 (cruces ryu/faucet), F6 (CVE-2024-48809 = sdran-in-a-box/onos-a1t en Go, correcto), F3 (CVE-2018-10898 = tripleo-heat-templates, ODL solo entorno, correcto). Ninguna exclusión contradice el criterio §1.2 de security_notes.md | `evidence/logs/nvd_cve_recheck.log` |
| 4 | Reproducibilidad NVD (re-ejecutar 1 keywordSearch) | **CUMPLE** — `keywordSearch=ryu` re-ejecutado el 2026-12-11: HTTP 200, 15 resultados, mismos 15 IDs, mismo tamaño (38795 B) que la respuesta de X8 del 2026-12-10. Query exacta, fecha y JSON crudo registrados por X8 | `evidence/nvd/reeval_ryu.json`, `evidence/nvd/CVE-*.json` |
| 5 | TLS/NBI: re-abrir URLs de ≥3 proyectos | **CUMPLE** — 6 URLs re-abiertas (Ryu, ODL ×2, ONOS, Faucet, TFS): las 6 HTTP 200 y **byte-idénticas** (mismo sha256) a las copias de X8. Contenido respalda cada celda: Ryu TLS sí (--ctl-privkey/--ctl-cert/--ca-certs, ovs-vsctl set-ssl); ODL TLS sí («Configuring OpenFlow TLS», PKCS12) y AAA sí (TokenAuthRealm/LDAP/Keystone/JWT/CLI); ONOS TlsMode {DISABLED,ENABLED,STRICT} en Controller.java; Faucet «no declarado» correcto (única mención TLS = EAP 802.1X); TFS NBI REST+gRPC sin auth declarada | `evidence/logs/url_recheck.txt`, copias en `evidence/sources/` |
| 6 | checklist_H.csv sin celdas vacías ni sin evidencia | **CUMPLE** — 30 celdas, todas con valor y evidencia; spot-check de 6 celdas coherente con las fuentes locales (Faucet Prometheus 9302, os-ken CLI «removed completely», ODL upgrade Chromium/Vanadium, TFS prometheus/Grafana, ONOS PrometheusTelemetry en tree.json, ONOS REST/CLI onos/rocks) | `checklist_H.csv`, greps en `commands.log` de R5 |
| 7 | Honestidad de pendientes | **CUMPLE** — SBOM/grype declarados no ejecutados y no estimados (C-X8-024); prueba funcional de TLS pendiente (C-X8-025); report.md §7 lista 5 pendientes para la fase con testbed | `report.md` §7, `security_notes.md` §4 |
| 8 | Control: validador, claims, STATUS | **CUMPLE** — validador sobre X8: OK (re-ejecutado por R5); 26 claims, 0 evidencias rotas; STATUS SUBMITTED coherente con parcial declarado | `evidence/logs/validator_X8_output.txt`, `evidence/logs/manifest_recheck.log` |
| 9 | Figura regenerable desde cve_history.csv en copia limpia | **CUMPLE** — `build_cve_history.py` regenera cve_history.csv y ambos CSV byte-idénticos; `plot_cves.py` regenera la figura con PNG byte-idéntico (el SVG difiere solo en `dc:date` y el id de clip-path aleatorio de matplotlib — metadatos, no datos) | `evidence/logs/clean_rebuild.log` |

## Hallazgos

- **Bloqueantes:** ninguno.
- **Mayores:** ninguno.
- **Menores:**
  - **M-1** (`security_notes.md` §1.1): referencia `evidence/nvd/queries_log.json`, que no existe; el log real es `queries_log.txt`. Puntero colgado en la descripción del método; el dato subyacente sí está.
  - **M-2** (`manifest.json`): descripciones plantilla/genéricas para varios archivos (p. ej. `queries_log.txt` descrito como «respuesta cruda NVD API 2.0»; 24 archivos de `evidence/sources/` comparten descripción). Los hashes son correctos; solo empaña la legibilidad del manifiesto.
  - **Nota** (sin severidad): el SVG de la figura no es bit-idéntico al regenerarlo por metadatos de matplotlib; la reproducibilidad de datos queda garantizada por el PNG y los CSV.

## Lo que R5 NO pudo comprobar

- El contenido de `wiki.onosproject.org` y `web.archive.org` (timeouts también desde el entorno de R5 no probados exhaustivamente; X8 los declaró inaccesibles y usó el código fuente como alternativa — procedimiento correcto). No se re-intentó la wiki.
- Las 6 consultas keywordSearch restantes (os-ken, faucet, onos, opendaylight, teraflowsdn) no fueron re-ejecutadas una a una (se re-ejecutó ryu, la más densa; las de 0 resultados se validaron contra sus JSON crudos: totalResults=0 confirmado en os-ken y teraflowsdn).
- La exactitud de las 74 filas included no muestreadas (cobertura de la muestra: 15/100 filas, 15 CVEs únicos re-verificados contra NVD).
- La corrección operativa de TLS (handshake real) — declarada pendiente por el propio X8, fuera de la fase documental.

## Conclusión

APROBADO sin cambios obligatorios. M-1 y M-2 se anotan para la siguiente iteración del entregable (fase con testbed), donde X8 deberá corregir el puntero a queries_log y afinar las descripciones del manifest.
