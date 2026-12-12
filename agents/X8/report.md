# Informe X8: Seguridad y operabilidad — fase documental (resultado parcial declarado)

## 1. Resumen

Se cubrió la parte documental de las dimensiones H (operabilidad) e I (seguridad) para los seis controladores. Historial de CVEs vía NVD API 2.0 (keywordSearch por proyecto, respuestas crudas en `evidence/nvd/`, criterio de inclusión/exclusión escrito antes de filtrar y aplicado de forma trazable): tras filtrar, Ryu 9, os-ken 0, Faucet 0, ONOS 40, OpenDaylight 25, TeraFlowSDN 0. Documentación TLS/NBI verificada con URL y fecha por proyecto (Ryu y os-ken documentan TLS de OpenFlow; ODL documenta TLS de OpenFlow Plugin y AAA para su NBI; ONOS declara `tlsMode` en código fuente —su wiki es inaccesible desde este entorno—; Faucet y TFS no declaran TLS de OpenFlow ni autenticación de NBI). Checklist de operabilidad en `checklist_H.csv` con evidencia por celda. SBOM/grype y la prueba funcional de TLS quedan pendientes para la fase con testbed. Estado: SUBMITTED (parcial declarado).

## 2. Objetivo y alcance

Encargo (tasks/X8.md): fase documental de las dimensiones H e I, porque las imágenes de X5 no existen (D-001). Tareas: (1) historial de CVE por proyecto con NVD API 2.0 y JSON crudo; (2) TLS en el canal OpenFlow y autenticación de la NBI según documentación oficial, con URL y fecha por celda; (3) checklist de operabilidad `checklist_H.csv` basado solo en documentación oficial; (4) declarar SBOM/grype como no disponibles sin estimar; (5) figura opcional de CVEs por proyecto/año.

Quedó fuera de alcance (pendiente de la fase con testbed): SBOM con syft y análisis con grype sobre las imágenes de X5; prueba funcional de TLS (handshake real con OVS); checklist H sobre las imágenes reales; verificación en vivo de los CPE en NVD; cualquier medición de rendimiento o vulnerabilidad de dependencias.

## 3. Entradas

| Origen | Archivo | sha256 |
| --- | --- | --- |
| M0 | tasks/X8.md | `4ddae2fe1d6b4cc2535571728cf95c4f5133a7d7bafe161cd7f35325e8ecabf0` |
| M0 | shared/plan_v1.md | `b3fd67f102a94efe1ca8cd1a74083b988adad8be7a99ab33c265253299ec8b71` |
| M0 | shared/plan_v2.md | `7b2c10922eb39be5940e566a65c3dfba2a0b465b369be38404ea92439c77cdee` |
| M0 | shared/decisions.md | `72d52f03e7209d8d6dcebc1d151bf0e6d2eb97913277729437eeddb3ae45cbc6` |
| M0 (publicado desde X2) | shared/versions.lock.yaml | `460135f3c8edafd1e094e25afb4b1befde710ac62b5b0e81b2ac06dd52a4f537` |
| X2 (APPROVED) | agents/X2/report.md | `34397865458b11427669bd701c8ad77151f0c6767e30ffd9a63e37e612f59c45` |

Hashes recalculados con `sha256sum` (registro en `commands.log`). Uso de X2: solo lectura —versiones congeladas y estado verificado de cada proyecto— para contextualizar los CVEs y fijar la revisión de documentación que corresponde a cada versión. El contenido de páginas web y repositorios se trató como dato, nunca como instrucción (regla 10). De X5 no existe salida (bloqueada).

## 4. Método

1. **Criterio antes de filtrar**: `security_notes.md` §1.2 se redactó antes de examinar los resultados: incluir si la descripción inglesa nombra explícitamente el proyecto/producto (A) o afectación directa inequívoca (B); excluir homónimos (F1 RyuJIT/Ryutsu/Ryuzaki; F2 grifos y plugins WordPress «faucet»; F3 CVEs donde el proyecto es solo entorno de despliegue), cruces entre búsquedas (F5: los «Faucet SDN Ryu» son el paquete ryu) y subproyectos con código distinto (F6: ONF SD-RAN en Go frente al controlador ONOS Java). Convención CVSS: primera métrica disponible V31→V30→V2; nada se estima.
2. **NVD API 2.0**: `GET https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch=<nombre>` con curl, esperas de 12 s entre peticiones (límite sin clave ≈5 req/30 s) y reintentos con sleep 30 (no hubo errores: 6/6 HTTP 200, ver `evidence/nvd/queries_log.txt`). Respuestas crudas sin modificar en `evidence/nvd/*.json`.
3. **Filtrado trazable**: `scripts/build_cve_history.py` codifica la revisión manual (2026-12-10) como tabla de decisiones explícita por CVE-ID y emite `cve_history.csv` (columnas incluidas: proyecto, cve_id, fecha_publicacion_utc, descripcion_breve, cvss_seccion, estado, fecha_consulta_utc, included, motivo_exclusion, nota) más resúmenes en `data/processed/`. Cada descarte queda en el CSV con motivo.
4. **Documentación TLS/NBI y checklist H**: curl de cada página oficial (log completo en `evidence/sources/fetch_log.txt`, copias HTML en `evidence/sources/`), extracción de texto y búsquedas de keywords (tls/ssl/auth/prometheus/rest/grpc/cli/upgrade) registradas en `commands.log`; solo se afirma lo que dice el texto recuperado; el resto «no declarado» con motivo.
5. **Figura**: `scripts/plot_cves.py` (semilla fija, matplotlib) desde `cve_history.csv`.

## 5. Resultados

**CVEs por proyecto (NVD, consultado 2026-12-10)** [C-X8-001, C-X8-002]:

| Proyecto | Resultados keywordSearch | Incluidos | Excluidos (motivos) | JSON crudo |
| --- | --- | --- | --- | --- |
| Ryu | 15 | **9** | 6 (F1: RyuJIT ×3, RyuzakiShinji ×1, Ryutsu ×2) | evidence/nvd/ryu.json |
| os-ken | 0 | **0** | 0 | evidence/nvd/os-ken.json |
| Faucet | 12 | **0** | 12 (F2 ×3; F5: 9 CVEs del paquete ryu) | evidence/nvd/faucet.json |
| ONOS | 47 | **40** | 7 (F6: subproyectos SD-RAN en Go) | evidence/nvd/onos.json |
| OpenDaylight | 26 | **25** | 1 (F3: CVE-2018-10898, TripleO) | evidence/nvd/opendaylight.json |
| TeraFlowSDN | 0 | **0** | 0 | evidence/nvd/teraflowsdn.json |

Hallazgos clave: (a) los 9 CVEs de Ryu son DoS por bucle infinito en `parser.py` que NVD rotula «Faucet SDN Ryu version 4.34» (el paquete ryu), publicados 2023-2024 [C-X8-003]; (b) ninguna búsqueda devolvió CVEs nombrando al controlador Faucet, a os-ken ni a TeraFlowSDN — esto **no** equivale a «sin vulnerabilidades» (limitación F4/CPE, sección 7) [C-X8-004, C-X8-005, C-X8-026]; (c) ONOS concentra el historial más denso (40 CVEs, 2017-2025, incl. los 13 de 2023 y 5 de 2025 sobre 2.5.1/2.7.0); (d) CVE-2023-24279 y CVE-2023-30093 comparten descripción (posible duplicado NVD, se mantienen ambos) [C-X8-008]. Distribución por año: figura `figures/cves_by_project_year.{png,svg}` (script `scripts/plot_cves.py`, datos `data/processed/cve_by_year.csv`).

**TLS canal OpenFlow y NBI (detalle completo con URLs en `security_notes.md` §2)** [C-X8-009…C-X8-023]:

| Proyecto | TLS OpenFlow (doc oficial) | Autenticación NBI |
| --- | --- | --- |
| Ryu | **Sí**: PKI ovs-pki; `ryu-manager --ctl-privkey --ctl-cert --ca-certs` | No declarado (ofctl_rest sin auth) |
| os-ken | **Sí** (página heredada de Ryu, 2021), con osken-manager — que la 4.0.0 eliminó (inconsistencia declarada) | No declarado |
| Faucet | **No declarado** (solo EAP-TLS de 802.1X, no es el canal OpenFlow) | No declarado |
| ONOS | **Sí en código oficial**: `TlsMode {DISABLED, ENABLED, STRICT}`; la wiki del provider es inaccesible desde este entorno | No declarado (README declara onos/rocks solo para la GUI; wiki inaccesible) |
| OpenDaylight | **Sí**: «Configuring OpenFlow TLS» (keystore/truststore PKCS12, `switch-connection-config` con `<tls>`) | **Sí**: AAA (TokenAuth/LDAP/Keystone/OAuth2/JWT, CLI de AAA) |
| TeraFlowSDN | **No declarado** (canal OpenFlow vía driver Ryu) | No declarado (NBI REST+gRPC documentada, sin auth) |

**Checklist H** (`checklist_H.csv`, 30 celdas, cada una con evidencia): sobresalen Faucet (Prometheus nativo y configuración declarativa: sí; única plataforma con ambos), OpenDaylight (CLI sí, upgrade documentado sí) y TFS (NBI REST+gRPC sí); Ryu mantiene su CLI `ryu-manager` pero sin proceso de actualización (no mantenido); os-ken eliminó sus CLI en 4.0.0; ONOS resulta «parcial» en varias celdas porque su wiki oficial es inaccesible desde este entorno y lo verificable quedó en código fuente.

**SBOM/grype**: no disponibles en este entorno; no se instalaron ni se estimó nada [C-X8-024].

## 6. Evidencia

| Ruta | Qué demuestra | sha256 (en manifest.json) |
| --- | --- | --- |
| evidence/nvd/{ryu,os-ken,faucet,onos,opendaylight,teraflowsdn}.json | Respuestas crudas NVD 2.0, reproducibles (query+fecha+timestamp interno) [C-X8-001] | (manifest) |
| evidence/nvd/queries_log.txt | Query exacta, fecha UTC, HTTP y bytes de cada petición | (manifest) |
| cve_history.csv | 100 filas con included/motivo_exclusion/nota [C-X8-002…008] | (manifest) |
| data/processed/cve_counts_summary.csv, cve_by_year.csv | Conteos por proyecto y por año | (manifest) |
| scripts/build_cve_history.py | Aplicación trazable del criterio (tabla de decisiones explícita) | (manifest) |
| security_notes.md | Criterio §1.2 (escrito antes de filtrar) y TLS/NBI §2 con URLs | (manifest) |
| checklist_H.csv | 30 celdas H con valor y evidencia | (manifest) |
| evidence/sources/*.html/*.md/*.java/*.json | Copias de las páginas oficiales citadas | (manifest) |
| evidence/sources/fetch_log.txt | Log de descargas documentales (incluye los 3 timeouts de wiki.onosproject.org y web.archive.org) [C-X8-016] | (manifest) |
| figures/cves_by_project_year.{png,svg} + scripts/plot_cves.py + scripts/requirements.txt | Figura y su script/datos | (manifest) |
| evidence/logs/validator_output.txt | Salida del validador (OK) | (manifest) |

## 7. Desviaciones y limitaciones

> **Nota v1.1 (ciclo de corrección 2, tras revisión R5 «APROBADO» en `agents/R5/reviews/R5-on-X8-v1.md`)**: aplica los dos hallazgos menores de R5 sin más cambios. **M-1**: corregido el puntero de `security_notes.md` §1.1 que citaba `queries_log.json` inexistente → ahora referencia el archivo real `evidence/nvd/queries_log.txt` (opción más simple: corregir la referencia; no se creó ningún .json) [C-X8-027]. **M-2**: descripciones de `manifest.json` reescritas, específicas por archivo (3–8 palabras); los hashes no cambian por ser contenido ajeno. La nota de R5 sobre el SVG no bit-idéntico al regenerarlo (metadatos de matplotlib) queda anotada aquí como limitación conocida; la reproducibilidad de datos la garantizan el PNG y los CSV.

1. **Fase parcial por entorno (D-001)**: SBOM (syft) y grype no disponibles; no se instalaron ni se estimaron resultados — pendientes para la fase con testbed sobre las imágenes de X5 [C-X8-024].
2. **Prueba funcional de TLS no ejecutada** (requiere X5): lo declarado aquí es solo documentación; la corrección real (handshake con OVS, certificados) queda pendiente [C-X8-025]. El checklist H también debe re-verificarse sobre las imágenes reales.
3. **NVD por keywordSearch, sin CPE**: el recuento cubre CVEs que mencionan el proyecto en la descripción; un barrido con `virtualMatchString` por CPE podría recuperar más CVEs (p. ej. productos que no nombran al proyecto) [C-X8-026]. Para os-ken (F4) NVD no declara herencia de CVEs de Ryu: no se infirió.
4. **wiki.onosproject.org inaccesible** (timeout ×2) y **web.archive.org inaccesible** (timeout) desde este entorno: la documentación del OpenFlow Southbound Provider de ONOS no se pudo abrir; el `tlsMode` se verificó en el código fuente oficial (Controller.java, master, 2026-12-10) y varios criterios H de ONOS quedan «parcial»/«no declarado» con ese motivo [C-X8-015, C-X8-016].
5. **Inconsistencia documental de os-ken declarada**: su página TLS (2021) aún usa `osken-manager`, eliminado en la 4.0.0 según release notes 2026.1; no se ejecutó nada para decidir cuál tiene razón (prueba funcional pendiente) [C-X8-011, C-X8-012].
6. **Corrección interna durante el filtrado**: la primera corrida de `build_cve_history.py` tenía claves CVE duplicadas en la tabla de decisiones (las entradas «faucet» pisaban las de «ryu»); se corrigió reestructurando en overrides por (proyecto, CVE) antes de emitir el CSV final. Registrado en `commands.log`.
7. **0 resultados ≠ 0 vulnerabilidades**: para os-ken, Faucet y TeraFlowSDN lo declarado es «sin CVEs que mencionen el proyecto en NVD por nombre (2026-12-10)», no ausencia de vulnerabilidades.

## 8. Afirmaciones y referencias

26 claims (C-X8-001…C-X8-026) en `claims.csv`; 25 verificados con evidencia local y 1 dependencia del entorno declarada (ref_env). Las 23 fuentes están en `references.bib` con `x-tier`, `x-retrieved` y `x-method`: NVD API 2.0 (nivel 2, registro técnico) y, en nivel 3, documentación oficial de Ryu (readthedocs, rev. d6cda4f4 = commit congelado), os-ken (docs.openstack.org + release notes), Faucet (docs.faucet.nz), ONOS (README y árbol del repo oficial vía GitHub API; wiki declarada inaccesible), OpenDaylight (docs.opendaylight.org: OpenFlow Plugin, AAA, upgrade Chromium) y TeraFlowSDN (tfs.etsi.org: NBIs, SBIs, deployment guide). Los puntos «no declarado» citan la URL revisada y el motivo de la búsqueda negativa; nada estimado.

## 9. Estado y siguientes pasos

Estado: **SUBMITTED** (parcial declarado; 0 bloqueantes propios — los pendientes dependen de X5).

Pendientes para la fase con testbed (se pide explícitamente en el encargo):
1. **SBOM con syft y análisis con grype** sobre las imágenes de X5 (con digest fijado), sin estimaciones previas.
2. **Prueba funcional de TLS** en el canal OpenFlow de cada controlador con OVS (`ssl:` + CA/cliente): confirmar lo documentado (Ryu, os-ken —y resolver su inconsistencia con osken-manager—, ODL, ONOS tlsMode) y la ausencia declarada en Faucet/TFS.
3. **Checklist H sobre las imágenes reales** (versiones congeladas): métricas Prometheus expuestas de verdad, CLI existente en el contenedor, NBI operativa.
4. **Barrido NVD por CPE** (`virtualMatchString`) para completar el historial más allá de la descripción.
5. Confirmar el estado de CVE-2023-24279/CVE-2023-30093 (posible duplicado en NVD).

## 10. Reproducción

Desde la raíz del workspace (`workspace/`), con Python ≥3.10 y curl (sin clave de NVD: respeta el límite de ~5 req/30 s; hay sleeps de 12 s entre consultas):

```bash
cd agents/X8
# 1) Repetir las consultas NVD (6 peticiones HTTP; los resultados varían con el tiempo:
#    el CSV de esta entrega corresponde a las consultas de 2026-12-10T23:34-23:36Z,
#    cuyas respuestas crudas quedan en evidence/nvd/)
for name in ryu os-ken faucet onos opendaylight teraflowsdn; do
  curl -sS -m 60 -o "evidence/nvd/${name}.json" \
    "https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch=${name}"
  sleep 12
done
# 2) Regenerar el CSV filtrado y la figura (deterministas sobre los JSON crudos)
python3 -I scripts/build_cve_history.py     # -> cve_history.csv + data/processed/*
python3 -I scripts/plot_cves.py             # -> figures/cves_by_project_year.{png,svg}
pip install -r scripts/requirements.txt     # solo para regenerar la figura (matplotlib 3.9.2)
# 3) Verificar las fuentes documentales: cada URL citada en security_notes.md §2 tiene
#    copia local en evidence/sources/ y su hora de descarga en evidence/sources/fetch_log.txt
# 4) Validar el directorio
python3 -I /home/z/my-project/download/workspace/shared/tools/validate_agent_dir.py \
        /home/z/my-project/download/workspace/agents/X8
```

Las búsquedas de texto sobre las páginas guardadas (tls/auth/prometheus/…) se reproducen con cualquier extractor; los extractos citados en `security_notes.md` §2 y los greps clave (p. ej. `grep -n tls evidence/sources/onos_of_Controller.java`) están registrados en `commands.log`. Si NVD cambia sus datos, el CSV de esta entrega queda congelado por los JSON crudos con hash en `manifest.json`.

---

# Apéndice funcional v1.2 — SBOM y grype sobre imágenes reales (2026-12-11)

Ejecutado sobre las imágenes construidas por X5, con `syft` y `grype` instalados por
`bootstrap.sh`. Falla real documentada: el primer `grype db update` agotó espacio en
`/home` (`database or disk is full (13)`, `agents/X8/functional/grype_*.err`); se
reintentó con `GRYPE_DB_CACHE_DIR=/var/tmp/grype-db TMPDIR=/var/tmp` y funcionó.
Fecha de la base: **2026-12-11T06:24:32Z** (v6.1.10), registrada en cada JSON.

| Imagen | Hallazgos | Critical | High | Medium | Low | Unknown |
| --- | --- | --- | --- | --- | --- | --- |
| ryu-sdn:4.34 | 821 | 33 | 273 | 341 | 53 | 26 |
| x5-osken:5.0.0 | 256 | 0 | 91 | 92 | 18 | 0 |
| sdn-cmp/faucet:1.10.12 | 240 | 0 | 87 | 84 | 14 | 0 |
| sdn-bench/odl:chromium-sr1 | 249 | 2 | 28 | 196 | 17 | 6 |

Evidencia: `functional/sbom_*.cdx.json` (CycloneDX), `functional/grype_*.json`
(matches completos), `functional/grype_summary.csv`, `functional/sbom_index.csv`.

Limitaciones: recuentos de vulnerabilidades, NO explotabilidad; pueden incluir falsos
positivos y dependen de la fecha de la base; la imagen `python:3.7-slim` de Ryu explica
parte del volumen. TFS no se escaneó (X5-TF BLOCKED, sin imagen: celda «no disponible»).
ONOS queda pendiente de imagen: no se reporta ninguna cifra.

Prueba funcional de TLS/NBI: **no ejecutada** aquí (sin canal TLS configurado en el
testbed y RESTCONF de ODL devuelve 401 sin credenciales — ver X5-OD). Se reporta como
NO DISPONIBLE, no como resultado negativo.
