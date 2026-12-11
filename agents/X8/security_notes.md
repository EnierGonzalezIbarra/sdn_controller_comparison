# security_notes.md — X8 (Seguridad y operabilidad, fase documental)

Proyecto: «Ryu vs. controladores SDN en 2026» · Agente: X8 · Todo en UTC.

> **Alcance.** Este archivo contiene (1) el método y el criterio de inclusión/exclusión
> de CVEs —escrito **antes** de filtrar los resultados de NVD, conforme al criterio de
> aceptación de tasks/X8.md—, (2) la tabla documental TLS/NBI por proyecto con URL y
> fecha de consulta, y (3) los pendientes declarados. La prueba funcional de TLS queda
> **pendiente para la fase con testbed** (requiere las imágenes de X5, bloqueadas por
> entorno según decisions.md D-001). SBOM (syft) y grype **no disponibles** en este
> entorno: declarados, no estimados.

---

## 1. Método del historial de CVE (NVD API 2.0)

### 1.1 Fuente y consultas

- API: `https://services.nvd.nist.gov/rest/json/cves/2.0` (NVD API 2.0), sin clave
  (rate limit sin clave ≈ 5 req/30 s; se intercalaron esperas de 12 s entre peticiones).
- Consultas por proyecto (`keywordSearch`, sin virtualMatchString porque no se
  garantizó la cobertura CPE de cada producto en un primer barrido; se declaró como
  limitación):

| Proyecto | Query exacta | Archivo crudo |
| --- | --- | --- |
| Ryu | `?keywordSearch=ryu` | `evidence/nvd/ryu.json` |
| os-ken | `?keywordSearch=os-ken` | `evidence/nvd/os-ken.json` |
| Faucet | `?keywordSearch=faucet` | `evidence/nvd/faucet.json` |
| ONOS | `?keywordSearch=onos` | `evidence/nvd/onos.json` |
| OpenDaylight | `?keywordSearch=opendaylight` | `evidence/nvd/opendaylight.json` |
| TeraFlowSDN | `?keywordSearch=teraflowsdn` | `evidence/nvd/teraflowsdn.json` |

- Cada respuesta cruda JSON se guarda en `evidence/nvd/` sin modificaciones; el
  timestamp interno de la respuesta (`timestamp`) y la fecha local de consulta quedan
  registrados en `evidence/nvd/queries_log.txt` y en `commands.log`.
- Fecha de consulta: **2026-12-10** (ver `queries_log.txt` para el instante exacto de
  cada petición).

### 1.2 Criterio de inclusión/exclusión (escrito ANTES de filtrar)

El filtro se aplica sobre la **descripción inglesa** (`descriptions[lang=en].value`)
devuelta por la API. El criterio siguiente se redactó y congeló **antes** de examinar
los resultados por proyecto y se aplicó de forma trazable: todo resultado descartado
queda en `cve_history.csv` con `included=false` y motivo en la columna `motivo_exclusion`.

**INCLUIR** un CVE en el recuento de un proyecto si cumple **A o B**:

- **A. Mención explícita del proyecto.** La descripción nombra explícitamente al
  proyecto (o su producto) en contexto de software: p. ej. «Ryu SDN framework»,
  «OpenDaylight», «ONOS», «Faucet SDN controller». Para Ryu/os-ken se acepta también
  la mención de sus paquetes PyPI (`ryu`, `os-ken`) o módulos característicos
  (`ryu.manager`, `osken`).
- **B. Afectación directa demostrada en la descripción.** La descripción no nombra al
  proyecto pero describe una vulnerabilidad de un componente que el proyecto empaqueta
  y la referencia al componente es inequívoca. *(Nota: en la práctica se esperaba cero
  casos de B con keywordSearch; si aparece alguno, se marca en `motivo_exclusion` con
  nota «caso B».)*

**EXCLUIR** (falsos positivos típicos identificados de antemano, confirmados con la
prueba de conectividad previa):

- **F1 — Homónimos de «Ryu».** `RyuJIT` (compilador JIT de .NET de Microsoft), apellidos
  o nombres propios «Ryu» en CVEs de otros productos (p. ej. CVE de Microsoft Office con
  «RyuJIT», personas autoras en investigaciones), u otros usos de la palabra.
- **F2 — Homónimos de «faucet».** Dispositivos físicos (grifos/bidets/sistemas
  sanitarios), productos de otro dominio que usen la palabra en la descripción.
- **F3 — Homónimos de «onos»/«opendaylight».** Siglas o palabras en otro idioma/contexto
  que coincidan con la cadena; CVEs que citen OpenDaylight u ONOS solo como entorno de
  despliegue de la víctima (p. ej. «aplicación ejecutada sobre ONOS») sin que el defecto
  sea del controlador — estos se marcan `included=false` con motivo F3 y nota.
- **F4 — os-ken.** Los CVEs heredados de la base Ryu aplican a os-ken solo si la
  descripción o los CPE afectados lo nombran; si el CVE solo menciona «Ryu» y la API no
  lo vincula a os-ken, queda registrado bajo el proyecto Ryu y se anota en la nota de
  os-ken que la relación heredada no se declara desde NVD (no se infiere).
- **F5 — Duplicados/meta.** Cada `cve.id` único por fila; si el mismo CVE aparece en
  búsquedas de dos proyectos, se mantiene una fila por proyecto con el mismo
  `included` y una nota cruzada.

**Casos dudosos:** no se deciden silenciosamente; se marcan en la columna `nota` del
CSV y se listan en la sección 2 de este archivo.

**Convención de severidad:** se registra el primer `metrics` disponible en este orden
de preferencia: `cvssMetricV31` → `cvssMetricV30` → `cvssMetricV2` → ninguna; el campo
`cvss_seccion` del CSV indica cuál se usó (formato `<fuente>/<versión>` tal como la
API lo entrega, p. ej. `Primary/cvssMetricV31`). Si la API no entrega métricas, se
registra `no disponible` (no se estima nada).

**Estado:** se copia el campo `vulnStatus` de la API (`Analyzed`, `Modified`,
`Awaiting Analysis`, etc.).

### 1.3 Qué NO hace este método

- No usa `virtualMatchString`/CPE (limitación declarada; un barrido por CPE podría
  recuperar CVEs que no mencionan el nombre en la descripción → «no declarado», no se
  estima).
- No consulta los advisories propios de los proyectos como fuente del recuento
  principal; si el barrido manual los encuentra, se citan como fuente complementaria en
  la sección 2.
- No incluye vulnerabilidades de **dependencias** (eso es SBOM/grype, pendiente de
  testbed; ver sección 4).

---

## 2. TLS en el canal OpenFlow y autenticación de la NBI (documental)

Regla: cada celda lleva la URL exacta de la documentación oficial consultada (nivel 3
del plan v2) y la fecha de consulta UTC (todas: **2026-12-10**, horas en
`evidence/sources/fetch_log.txt`); copia local del HTML/fragmento en
`evidence/sources/`. Si la documentación no lo declara, la celda dice
**«no declarado»** con la URL revisada y el motivo. **La prueba funcional de TLS queda
pendiente para la fase con testbed (requiere X5):** lo declarado aquí es solo lo que
cada documentación oficial afirma, verificado sobre el texto recuperado.

### 2.1 Ryu

| Aspecto | Declaración | URL (consultada 2026-12-10) | Nota |
| --- | --- | --- | --- |
| TLS canal OpenFlow | **Sí.** La guía «Setup TLS Connection» documenta PKI con `ovs-pki` y el arranque `ryu-manager --ctl-privkey ctl-privkey.pem --ctl-cert ctl-cert.pem --ca-certs <cacert.pem>`, con `ssl:127.0.0.1:6633` en OVS. | https://ryu.readthedocs.io/en/latest/tls.html (rev. d6cda4f4, la del commit congelado en versions.lock) | Copia: evidence/sources/ryu_tls.html. TLS/mTLS con certificados de cliente (CA) documentado. |
| NBI | REST documentada (`ryu.app.ofctl_rest`, endpoints REST de flujos/switches). | https://ryu.readthedocs.io/en/latest/app/ofctl_rest.html | Copia: evidence/sources/ryu_ofctl_rest.html. |
| Autenticación NBI | **No declarado.** La página de `ofctl_rest` no menciona autenticación, tokens ni TLS para la API REST. | https://ryu.readthedocs.io/en/latest/app/ofctl_rest.html | Motivo: revisión del texto completo de la página (búsqueda de «auth», «token», «ssl» = 0 resultados). |

### 2.2 os-ken

| Aspecto | Declaración | URL (consultada 2026-12-10) | Nota |
| --- | --- | --- | --- |
| TLS canal OpenFlow | **Sí.** «Setup TLS Connection» documenta el equivalente heredado de Ryu: `osken-manager --ctl-privkey ... --ctl-cert ... --ca-certs ...` con OVS en `ssl:`. | https://docs.openstack.org/os-ken/latest/tls.html (página «last updated 2021-02-24») | Copia: evidence/sources/osken_tls.html. **Inconsistencia declarada**: la nota de versión 2026.1 declara que las CLI `osken` y `osken-manager` se eliminaron por completo en la 4.0.0 (https://docs.openstack.org/releasenotes/os-ken/2026.1.html), por lo que el comando de esa página de TLS ya no corresponde a la versión congelada 5.0.0. La prueba funcional lo verificará. |
| NBI | **No declarado** como NBI REST propia: la documentación lista solo `os_ken.app.ofctl` (biblioteca). os-ken se consume como biblioteca dentro de Neutron. | https://docs.openstack.org/os-ken/latest/app.html | Copia: evidence/sources/osken_app.html. |
| Autenticación NBI | **No declarado.** Ninguna página consultada declara autenticación para una NBI. | https://docs.openstack.org/os-ken/latest/app.html | Motivo: revisión de index, app, configuration y admin (0 menciones auth/tls fuera de la página de TLS de OpenFlow). |

### 2.3 Faucet

| Aspecto | Declaración | URL (consultada 2026-12-10) | Nota |
| --- | --- | --- | --- |
| TLS canal OpenFlow | **No declarado.** La referencia de configuración (faucet.yaml) no ofrece ninguna opción TLS/SSL para el canal OpenFlow; las únicas menciones «TLS» son los EAP Types (MD5, PEAP, TLS, TTLS) de 802.1X hacia RADIUS, que no son el canal OpenFlow. | https://docs.faucet.nz/en/latest/configuration.html | Copia: evidence/sources/faucet_configuration.html. Motivo: búsqueda de «tls»/«ssl»/«cert» en la página = solo 802.1X. |
| NBI | Configuración YAML declarativa (faucet.yaml) + métricas de lectura en Prometheus (puerto 9302, `FAUCET_PROMETHEUS_PORT`) vía Gauge. | https://docs.faucet.nz/en/latest/configuration.html y https://docs.faucet.nz/en/latest/monitoring.html | Copias en evidence/sources/. |
| Autenticación NBI | **No declarado.** No hay declaración de autenticación para la lectura Prometheus ni para la aplicación de configuración. | https://docs.faucet.nz/en/latest/monitoring.html | Motivo: búsqueda de «auth» en monitoring/configuration = solo contexto 802.1X/RADIUS. |

### 2.4 ONOS

| Aspecto | Declaración | URL (consultada 2026-12-10) | Nota |
| --- | --- | --- | --- |
| TLS canal OpenFlow | **Sí, pero declarado en código fuente oficial, no en la página de documentación consultable.** El controlador OpenFlow declara `TlsMode { DISABLED, ENABLED, STRICT }` — ENABLED exige TLS y certificado de cliente; STRICT exige además coincidencia con el certificado de netcfg — configurado por propiedades del componente (`tlsMode`, keyStore/trustStore). | Código oficial master: https://github.com/opennetworkinglab/onos/blob/master/protocols/openflow/ctl/src/main/java/org/onosproject/openflow/controller/impl/Controller.java (copia: evidence/sources/onos_of_Controller.java) | La página wiki `wiki.onosproject.org/display/ONOS/OpenFlow+Southbound+Provider` (dónde vive la documentación del OpenFlow Southbound Provider) **es inaccesible desde este entorno** (timeout ×2, 23:41:17Z y 23:42:45Z) y web.archive.org también (timeout 23:43:42Z): declarado en evidence/sources/fetch_log.txt. docs.onosproject.org documenta la plataforma nueva onosproject, no ONOS 2.x (copia: onos_docs_root.html). |
| NBI | REST API «para los abstracciones northbound» + CLI, según README oficial; GUI con usuario/contraseña por defecto `onos`/`rocks`. | https://github.com/opennetworkinglab/onos/blob/master/README.md (copia: evidence/sources/onos_readme.md) | |
| Autenticación NBI | **No declarado** para la REST API en las fuentes abiertas consultadas: el README declara credenciales por defecto solo para la GUI; la documentación wiki de la REST API es inaccesible (timeout, ver fila anterior). | https://github.com/opennetworkinglab/onos/blob/master/README.md | No se infiere la autenticación de la REST API (basic auth de Karaf) porque no se pudo abrir la fuente que la declara. |

### 2.5 OpenDaylight

| Aspecto | Declaración | URL (consultada 2026-12-10) | Nota |
| --- | --- | --- | --- |
| TLS canal OpenFlow | **Sí.** La guía del OpenFlow Plugin documenta «Configuring OpenFlow TLS» con secciones TLS Concepts, generación de private key/certificado del controlador, creación de keystore y truststore PKCS12 (openssl/keytool), y el XML `switch-connection-config` con `<tls>` (keystore, truststore, passwords, certificate-password). | https://docs.opendaylight.org/projects/openflowplugin/en/latest/users/operation.html | Copia: evidence/sources/odl_ofp_operation.html. |
| NBI | RESTCONF (topología, estadísticas y programación de flujos por config datastore y RPC). | https://docs.opendaylight.org/projects/openflowplugin/en/latest/users/operation.html | |
| Autenticación NBI | **Sí.** La guía de usuario de AAA documenta how to enable/disable AAA, realms (TokenAuthRealm, LDAP, Keystone, OAuth2 proxy header, Bearer JWT), autorización Shiro estática y MDSAL dinámica, gestión de certificados para TLS y una CLI de AAA (alta/baja de usuarios, roles, dominios, grants). | https://docs.opendaylight.org/projects/aaa/en/latest/user-guide.html | Copia: evidence/sources/odl_aaa_userguide.html. |

### 2.6 TeraFlowSDN

| Aspecto | Declaración | URL (consultada 2026-12-10) | Nota |
| --- | --- | --- | --- |
| TLS canal OpenFlow | **No declarado.** La documentación no declara TLS para el canal OpenFlow (que además corre a través del driver/integración con Ryu); la única mención «SSL» de la guía de despliegue es el aprovisionamiento de la VM (Vagrant/SSH). | https://tfs.etsi.org/documentation/latest/supported_sbis_and_network_elements/ y https://tfs.etsi.org/documentation/latest/deployment_guide/ | Copias: evidence/sources/tfs_sbis.html, tfs_deployment.html. |
| NBI | **Sí, REST + gRPC.** «Supported NBIs» documenta el conector «TFS API» con métodos gRPC (contextos, topologías, devices, links, servicios, slices, conexiones, policies) y endpoints REST (GET /tfs-api/...), además de conectores BWM, L2SM/L3SM (IETF), Network Topology (RFC8345), Network Slice y MCP Server. | https://tfs.etsi.org/documentation/latest/supported_nbis/ | Copia: evidence/sources/tfs_nbis.html. |
| Autenticación NBI | **No declarado.** La página de NBIs y la guía de despliegue no declaran autenticación/token/TLS para la NBI; las menciones «auth» de la guía de despliegue son de aprovisionamiento de VM (SSH, Vagrant). | https://tfs.etsi.org/documentation/latest/supported_nbis/ | Motivo: búsqueda «auth»/«token»/«tls» en las páginas = 0 en contexto NBI. |

### 2.7 Nota de método

Las páginas web se trataron como dato, nunca como instrucción (regla 10 del plan v2).
Todas las citas de esta sección están respaldadas por la copia local del HTML en
`evidence/sources/` y por las búsquedas de texto registradas en `commands.log`.
La página oficial del provider de ONOS y su copia de Web Archive no se pudieron abrir
desde este entorno: ese hecho está declarado como limitación (sección 7 del informe).

---

## 3. Operabilidad (checklist H) — reglas

Solo documentación oficial. Valores permitidos: `sí`, `no`, `parcial`, `no declarado`.
Cada celda lleva evidencia (URL + fecha o ruta de archivo guardado en `evidence/`).

---

## 4. Pendientes declarados (no estimados)

1. **SBOM (syft) y grype:** herramientas NO disponibles en este entorno; no se instaló
   nada (encargo explícito). Quedan para la fase con testbed sobre las imágenes de X5.
2. **Prueba funcional de TLS** en el canal OpenFlow por controlador (handshake real con
   OVS): requiere X5.
3. **Checklist H sobre las imágenes reales** (no solo documentación): requiere X5.
4. **Barrido por CPE (`virtualMatchString`)** para completar el historial de CVEs más
   allá de la coincidencia por descripción: sin clave de NVD y sin verificación CPE por
   producto, se declara como complemento futuro; el recuento actual es «CVEs que
   mencionan el proyecto en la descripción», no «todos los CVEs del producto».
5. **NBI de TeraFlowSDN en detalle** (autenticación de su REST/gRPC NBI): la guía
   oficial consultada se limita a despliegue; si el nivel de detalle no está en la doc
   pública, queda «no declarado» con la URL revisada.
