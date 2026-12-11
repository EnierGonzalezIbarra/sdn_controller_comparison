# Plan de investigación: Ryu vs. controladores SDN en 2026

Nov 21, 2026 · @Enier González Ibarra

## Resumen

El artículo propuesto mide, con una metodología reproducible en un solo escritorio Linux, qué se gana y qué se pierde al elegir Ryu en 2026 frente a os-ken, Faucet, ONOS, OpenDaylight y TeraFlowSDN.

**Tesis candidata:** Ryu sigue siendo la referencia didáctica y de prototipado del ecosistema, pero su propio README declara que el proyecto no tiene mantenimiento activo y recomienda os-ken; la pregunta empírica es cuánto cambia el rendimiento, el costo de desarrollo y el riesgo operativo al migrar o al elegir una plataforma de otra categoría.

**Advertencia de diseño:** los seis proyectos no son equivalentes. Se agrupan así para no comparar manzanas con naranjas:

- **Frameworks de aplicaciones OpenFlow (Python):** Ryu, os-ken.
- **Controlador con aplicación fija y configuración declarativa:** Faucet.
- **Plataformas de sistema operativo de red (Java):** ONOS, OpenDaylight.
- **Controlador/orquestador multi-capa cloud-native:** TeraFlowSDN (que desde su Release 5 usa Ryu como backend para dominios OpenFlow).

Por eso el plan define una aplicación de referencia común, una matriz de aplicabilidad por escenario y mediciones de control-plane, no de data-plane.

## Estado de los seis proyectos (verificado el 21-nov-2026)

Verificado en fuentes primarias (repositorios, PyPI, Maven Central, documentación y anuncios de cada proyecto): Ryu está declarado sin mantenimiento; os-ken, Faucet, OpenDaylight y TeraFlowSDN tienen versiones de 2026; ONOS no tiene en Maven Central ninguna versión posterior a la 2.7.0 de 2022.

| Proyecto | Lenguaje | Estado verificado en fuentes primarias | Pendiente de confirmar |
| --- | --- | --- | --- |
| [Ryu](https://github.com/faucetsdn/ryu) | Python | [PyPI](https://pypi.org/project/ryu/): la última versión es la 4.34, del 27-may-2020, con clasificadores hasta Python 3.7. El README declara «NOT CURRENTLY MAINTAINED», pide nuevos mantenedores y remite a os-ken; soporta OpenFlow 1.0, 1.2–1.5 y extensiones Nicira. | Verificado en el [repositorio](https://github.com/faucetsdn/ryu): el último commit de master es del 9-jun-2022 (merge del PR #170). Su hub usa eventlet por defecto (`RYU_HUB_TYPE=eventlet`; `tools/pip-requires` fija `eventlet==0.31.1`). Pendiente: probar si funciona en Python 3.10 o superior (se mide en RQ2). |
| [os-ken](https://pypi.org/project/os-ken/) | Python | Fork de Ryu para OpenStack Neutron. PyPI: 4.2.2 (20-ago-2026), requiere Python 3.10 o superior (clasificadores 3.10–3.13). Las notas de versión registran el hub «native» sin eventlet desde la 3.0.0 (`OSKEN_HUB_TYPE=native`, serie [2025.1](https://docs.openstack.org/releasenotes/os-ken/2025.1.html)), la eliminación completa de las CLI `osken` y `osken-manager` en la 4.0.0 y la selección del hub según `HUB_TYPE` en la 4.1.2 (serie [2026.1](https://docs.openstack.org/releasenotes/os-ken/2026.1.html)). | Verificado en el código: en la 4.2.2 el hub por defecto es «native» (`OSKEN_HUB_TYPE`, valor por defecto `native`) y eventlet es opcional. En master, el commit «Remove eventlet support» (16-nov-2026) lo elimina por completo; no se comprobó que ya esté en una release. Su estabilidad bajo carga queda para medir. |
| [Faucet](https://github.com/faucetsdn/faucet/releases) | Python | La versión más reciente listada es la 1.10.12, publicada el 5-mar-2026 (fecha del tag en el repositorio). El [requirements.txt](https://raw.githubusercontent.com/faucetsdn/faucet/main/requirements.txt) de la rama main fija `os_ken==3.1.0` (no depende de Ryu) y pide eventlet 0.34.3 o superior solo con Python 3.12 o superior. Controlador OpenFlow 1.3 multi-tabla. | Verificado: el último commit de main es del 19-nov-2026 (proyecto activo). Cadencia de releases en 2025–2026 sin revisar. |
| [ONOS](https://github.com/opennetworkinglab/onos) | Java | En Maven Central la última versión de [onos-api](https://repo1.maven.org/maven2/org/onosproject/onos-api/maven-metadata.xml) es la 2.7.0 (metadatos actualizados el 29-jul-2022); no hay ninguna 3.x publicada ahí. La 2.7.0 se anunció en ene-2022 como [LTS y última de la línea 2.x](https://opennetworking.org/news-and-events/blog/onos-v2-7-0-lts-release-adds-features-and-optimization-enhancements/); la 3.0.0 se planteó con clúster solo en Kubernetes/Helm. GitHub es un espejo de Gerrit y su README no indica versión. | Verificado: el último commit de master en GitHub es del 23-ago-2022 y los tags más recientes que se ven son 2.7.0 y sus rc; no se observó ningún tag 3.x. Queda por confirmar si hay desarrollo de la 3.x en otra rama o en Gerrit. |
| [OpenDaylight](https://docs.opendaylight.org/en/latest/downloads.html) | Java | La página oficial de descargas marca Chromium como versión actual (GA 29-jul-2026, SR1 24-oct-2026, paquete karaf 0.24.1) y Titanium-SR3 como versión LTS soportada hasta marzo de 2028 (karaf 0.22.3). Las [notas de versión](https://docs.opendaylight.org/en/latest/release-notes/index.html) exigen Java 21 y Maven 3.9.5 o superior para desarrollo, y documentan OpenFlow Plugin, OVSDB, NETCONF, gNMI, BGP-PCEP y L2Switch. | La plataforma se rotula «2026.03 Chromium» pero el GA es de julio; citar ambos datos o confirmarlo con el anuncio oficial. |
| [TeraFlowSDN](https://tfs.etsi.org/documentation/latest/) | Microservicios sobre Kubernetes (MicroK8s) | La documentación oficial presenta la Release 8.0, lanzada el 11-nov-2026; la [Release 7](https://tfs.etsi.org/news/release-7/) se anunció en mayo de 2026 y la [Release 5](https://tfs.etsi.org/news/release-5/) integra Ryu mediante su REST API para dominios OpenFlow. Licencia Apache 2.0 en el [repositorio](https://labs.etsi.org/rep/tfs/controller). Requisitos de su guía: 4 núcleos, 8 GB de RAM, Ubuntu 24.04.5, 22.04.5 o 20.04.6 y MicroK8s v1.29.15. | Lenguaje (API de GitLab): Python 91,9 %, Java 2,8 %, Jupyter 1,7 %, Shell 1,3 %, Go 0,7 %. La rama develop incluye `src/device/service/drivers/ryu` (RyuApiClient.py, RyuDriver.py), así que Ryu sigue como backend OpenFlow. Pendiente: la lista de releases de GitLab muestra v7.0.0 (6-may-2026) como la última, no la R8 que anuncia la documentación. |

**Contexto de runtime:** [eventlet](https://github.com/eventlet/eventlet), base del hub de concurrencia de os-ken (su modo «native» lo reemplaza con bibliotecas estándar de Python), declara en su README que sus nuevos usos están muy desaconsejados, que solo recibe mantenimiento de estabilidad y que su objetivo es planificar su retiro. Esto convierte la compatibilidad de runtime en una dimensión de comparación por derecho propio. Verificado en el código: Ryu usa eventlet por defecto; os-ken 4.2.2 usa «native» por defecto, y el master de os-ken eliminó eventlet el 16-nov-2026.

## Preguntas de investigación e hipótesis

Cinco preguntas guían el estudio; las hipótesis son puntos de partida a refutar, no resultados esperados.

1. **RQ1 – Rendimiento:** ¿cuánto difieren latencia packet-in→flow-mod, throughput y consumo de recursos entre los controladores en un escenario OpenFlow 1.3 equivalente?
2. **RQ2 – Viabilidad de Ryu:** ¿qué tan instalable, estable y seguro es Ryu en un Python actual frente a os-ken, y qué cuesta migrar?
3. **RQ3 – Costo de desarrollo:** ¿cuánto código, tiempo de arranque y fricción exige implementar la misma aplicación en cada plataforma?
4. **RQ4 – Resiliencia:** ¿cuánto tarda cada uno en recuperar el estado del plano de datos tras reiniciarse o perder un enlace?
5. **RQ5 – Alcance funcional:** ¿qué protocolos y APIs (OpenFlow, OVSDB, NETCONF/YANG, gNMI, P4Runtime, REST/gRPC) cubre cada uno de forma nativa?

**Hipótesis:**

- **H1:** Ryu y os-ken rinden igual con el mismo hub de concurrencia, porque comparten base de código; la diferencia aparece solo con el modo «native» de os-ken.
- **H2:** ONOS y OpenDaylight tienen mayor tiempo de arranque y memoria en reposo, pero escalan mejor en número de switches y flujos.
- **H3:** Faucet converge más rápido en arranque en frío porque su pipeline es proactivo y su configuración declarativa.
- **H4:** TeraFlowSDN no es competitivo en latencia reactiva (no es su propósito) y se evalúa por cobertura funcional y aprovisionamiento de servicios.

## Dimensiones y métricas de comparación

Diez dimensiones, cada una con métricas objetivas y la fuente de la medida; la dimensión G es parcialmente subjetiva y se mitiga con una rúbrica y dos evaluadores.

| Dimensión | Métricas objetivas | Cómo se obtienen |
| --- | --- | --- |
| A. Madurez y sostenibilidad | Fecha del último release; commits y contribuidores activos en 12 meses; issues abiertos vs. cerrados; bus factor; licencia | API de GitHub/Gerrit y PyDriller; calendario de releases |
| B. Protocolos y capacidades | Versiones OpenFlow soportadas; OVSDB, NETCONF/YANG, gNMI, P4Runtime, BGP; tipo de NBI (REST, gRPC) | Documentación + prueba funcional mínima por capacidad |
| C. Rendimiento del plano de control | Latencia packet-in→flow-mod (p50/p95/p99); packet-in/s sostenidos; flow\_mod/s; tiempo de arranque en frío hasta «listo» | Captura en el canal OpenFlow con tshark (independiente de los logs del controlador) |
| D. Consumo de recursos | RSS (MB), CPU (%), hilos, descriptores abiertos; en reposo y bajo carga | `pidstat`, `psutil` a 1 Hz, cgroups |
| E. Escalabilidad | Tiempo y memoria vs. número de switches (1→200), de flujos (1k→100k) y de hosts | Barridos paramétricos, ajuste de curva |
| F. Resiliencia | Tiempo de reconexión y reprogramación tras `kill -9`; paquetes perdidos durante la recuperación; failover en clúster (ONOS, ODL, TFS) | `ping`/`iperf3` continuo + marcas de tiempo |
| G. Desarrollabilidad | LOC de la aplicación de referencia; comandos y dependencias para instalar; calidad y vigencia de la documentación; facilidad de depuración | Conteo con `cloc`, bitácora de instalación, rúbrica de 1–5 con dos evaluadores |
| H. Operabilidad y observabilidad | Métricas Prometheus nativas; configuración declarativa; CLI/REST; proceso de actualización | Checklist verificable |
| I. Seguridad | TLS en el canal OpenFlow; autenticación de la NBI; historial de CVE; vulnerabilidades en dependencias | NVD, SBOM con `syft`, análisis con `grype` |
| J. Instalabilidad en 2026 | Éxito de instalación en el sistema base elegido; versiones de Python/Java exigidas; tiempo hasta el primer «hello switch» | Instalación limpia en contenedor con versiones fijadas |

**Matriz de aplicabilidad:** cada controlador se mide solo donde el escenario tiene sentido para su categoría, y se reporta explícitamente como «no aplica» en lugar de forzar una comparación inválida (p. ej. TeraFlowSDN no implementa un *learning switch* reactivo).

## Plan de mediciones en un escritorio Linux

Todas las mediciones corren en una sola máquina con núcleos separados para controlador, plano de datos y generador de carga, de modo que el resultado dependa del software y no de la contención.

### 1. Preparación del testbed

- **Hardware:** anotar CPU, núcleos, RAM, kernel y versión de Open vSwitch; usar al menos 8 hilos lógicos y 16 GB de RAM.
- **Sistema base:** Ubuntu 22.04 LTS, que documentan tanto el [README de Mininet](https://github.com/mininet/mininet) (22.04 y 20.04) como la [guía de TeraFlowSDN](https://tfs.etsi.org/documentation/latest/) (24.04.5, 22.04.5 y 20.04.6). TeraFlowSDN pide como mínimo 4 núcleos, 8 GB de RAM y MicroK8s v1.29.15, por lo que se mide en una VM aparte con esos recursos; OpenDaylight Chromium necesita JDK 21.
- **Ruido:** gobernador `performance`, swap desactivado, sin otras cargas ni escritorio gráfico pesado, registro de temperatura para detectar *throttling*.
- **Aislamiento por controlador:** un contenedor por controlador con imagen fijada por *digest*, límites de cgroup idénticos (p. ej. 2 CPU y 4 GB) y red `host`; ONOS y OpenDaylight con heap JVM fijo (`-Xms`=`-Xmx`) para no medir el redimensionado.
- Plano de datos y carga: Open vSwitch y Mininet. Para estresar el canal OpenFlow, [Zhu et al.](https://arxiv.org/abs/1902.04491) usaron CBench (en su comparación solo OpenFlow 1.0, con problemas de compatibilidad en 1.3), PktBlaster (propietario; la edición gratuita se limita a 16 switches) y OFNet, y citan HCprobe y OFCProbe como alternativas. Un estudio de 2026 con Ryu, OpenDaylight y ONOS ([Chakkour et al., arXiv:2609.35585](https://arxiv.org/abs/2609.35585)) evitó el problema: usó ping e iperf sobre Mininet (19 switches, 500 hosts, 10 repeticiones, pidstat). Este plan adopta ese enfoque como línea base y deja un generador OpenFlow 1.3 dedicado (a elegir y validar antes de la semana 3) como complemento.

&#91;embedded content: testbed · núcleos separados, instrumentación y VM de TeraFlowSDN\]

Cada controlador se prueba solo en los núcleos 0–1; Mininet, Open vSwitch y la carga usan los núcleos 2–5, y tshark mide el canal OpenFlow sin depender de los logs del controlador. TeraFlowSDN va en una VM aparte con Ryu como backend OpenFlow.

```bash
sudo cpupower frequency-set -g performance
sudo swapoff -a
# controlador en los núcleos 0-1 con límites idénticos
docker run --rm --network host --cpuset-cpus=0-1 --cpus=2 --memory=4g \
  --name ctl <imagen@sha256:...> <comando-del-controlador>
# plano de datos y carga en los núcleos 2-5
sudo taskset -c 2-5 mn --controller=remote,ip=127.0.0.1,port=6653 --topo linear,10 --switch ovsk,protocols=OpenFlow13
```

### 2. Aplicación de referencia y aplicabilidad

| Controlador | Aplicación de referencia | Escenarios aplicables |
| --- | --- | --- |
| Ryu y os-ken | `simple_switch_13` (learning switch OpenFlow 1.3) idéntico en ambos | E0–E8 |
| Faucet | Configuración YAML con una VLAN y aprendizaje de MAC propio | E0–E8 (la lógica es la del controlador, no la app) |
| ONOS | Aplicación de reenvío reactivo incluida, o intents proactivos | E0–E8 |
| OpenDaylight | Aplicación L2 equivalente; el proyecto L2Switch figura en las notas de la versión Chromium; confirmar que funciona en la versión elegida | E0–E8 |
| TeraFlowSDN | Aprovisionamiento de un servicio L2 mediante su API, con Ryu como backend OpenFlow | E0, E1, E3 (servicio), E5, E8 |

### 3. Escenarios de medición

| ID | Escenario | Variable independiente | Métrica principal | Herramienta |
| --- | --- | --- | --- | --- |
| E0 | Instalación y arranque en frío | Controlador | Tiempo hasta «listo»; RSS en reposo; pasos de instalación | `time`, `docker stats`, bitácora |
| E1 | Conexión de switches | 1, 10, 50, 100, 200 switches | Tiempo hasta que todos están conectados; RSS | Generador de switches, `ovs-vsctl show` |
| E2 | *Packet-in* reactivo | Modo latencia (1 en vuelo) y modo saturación | Latencia p50/p95/p99; packet-in/s | tshark en el canal, generador de tráfico |
| E3 | Instalación de flujos | 1k, 10k, 100k flujos | flow\_mod/s; tiempo total; conteo verificado | `ovs-ofctl dump-flows`, scripts |
| E4 | Movimiento de MAC y caída de enlace | Evento inducido | Tiempo hasta reconvergir | `ip link set down`, `ping` continuo |
| E5 | Reinicio del controlador | `kill -9` y arranque | Tiempo hasta restablecer reenvío; paquetes perdidos | `iperf3`, `ping -i 0.01` |
| E6 | Plano de datos de extremo a extremo | Flujos proactivos vs. reactivos | Rendimiento TCP/UDP y RTT del primer paquete | `iperf3`, `ping` |
| E7 | Estabilidad prolongada | 1–2 h a carga moderada | Pendiente de RSS (fuga de memoria); errores | `psutil`, logs |
| E8 | API northbound | Peticiones concurrentes | Latencia y errores de consulta REST | `wrk` o `hey` |

### 4. Instrumentación y protocolo

- **Latencia de control medida fuera del controlador:** capturar el tráfico OpenFlow con tshark y calcular el delta entre `OFPT_PACKET_IN` y el `FLOW_MOD`/`PACKET_OUT` correspondiente; así todos se miden con el mismo reloj.
- **Recursos:** muestrear CPU, RSS, hilos y descriptores a 1 Hz con `psutil`/`pidstat` y exportar a Prometheus para las gráficas.
- **Equidad de ajuste:** mismo presupuesto de afinación por controlador (por ejemplo 4 h), con cada ajuste documentado en el repositorio.
- **Repetición:** calentamiento de 30 s, 30 repeticiones por condición, orden aleatorizado entre controladores y pausa de enfriamiento; separar arranque en frío de régimen estable (la JVM calienta distinto).
- **Automatización:** repositorio con `Makefile`, arnés en Python, datos crudos en CSV/Parquet y un `collect_env.sh` que guarda `lscpu`, `uname -a`, versión de OVS y *digests* de las imágenes.

**Caso especial de Ryu:** PyPI declara compatibilidad de Ryu 4.34 solo hasta Python 3.7. Si no instala en el Python del sistema, usar una imagen con una versión compatible (una imagen de curso de terceros, scc365/base-images, fija Python 3.9; dato de un resultado de búsqueda que no se abrió) y reportar esa limitación como resultado de la dimensión J, no como un fallo del banco de pruebas.

## Análisis estadístico, reproducibilidad y amenazas a la validez

**Estadística:**

- Reportar mediana, rango intercuartílico y percentiles p95/p99 con intervalos de confianza bootstrap al 95 %, no solo medias.
- Comparar controladores con Kruskal-Wallis y post-hoc de Dunn con corrección de Holm; tamaño de efecto con delta de Cliff.
- Para escalabilidad, ajustar curvas (tiempo y memoria vs. número de switches o flujos) en lugar de comparar puntos aislados.
- Gráficas: ECDF de latencias, series temporales de RSS y barras con intervalos; una sola figura por pregunta de investigación.

**Reproducibilidad:** publicar repositorio con scripts, imágenes por *digest*, datos crudos y manifiesto del entorno, y archivarlo con DOI (por ejemplo en Zenodo). Apuntar a las insignias de artefactos de ACM (disponible, evaluado, reproducido).

**Amenazas a la validez:**

- **Interna:** la aplicación de referencia puede favorecer a un controlador; mitigar con el mismo presupuesto de ajuste, revisión cruzada y publicación de las configuraciones.
- **Constructo:** la latencia interna de cada controlador no es comparable; por eso se mide en el canal con tshark. El hub de eventlet frente al modo «native» de os-ken se trata como variable controlada.
- **Externa:** un escritorio con Mininet no representa un clúster de producción; los resultados describen el régimen de laboratorio y se declaran como tal.
- **Sesgo temporal:** las versiones evolucionan; fijar y citar versión exacta de cada proyecto y la fecha de medición.

## Estructura propuesta del artículo

Formato IEEE/ACM de 8–12 páginas, redactado en inglés para revistas y congresos internacionales (el plan y las notas pueden mantenerse en español).

1. **Introducción:** el problema (Ryu sin mantenimiento, ecosistema fragmentado), preguntas RQ1–RQ5 y contribuciones.
2. **Antecedentes y trabajos relacionados:** taxonomía de controladores y estudios comparativos previos. Referencias verificadas en sus registros: Kreutz et al., *Software-Defined Networking: A Comprehensive Survey* (Proc. IEEE 103(1), 14–76, 2015; [DOI 10.1109/JPROC.2014.2371999](https://doi.org/10.1109/JPROC.2014.2371999)); Zhu et al., *SDN Controllers: A Comprehensive Analysis and Performance Evaluation Study* (ACM Computing Surveys 53(6), art. 133, 2020; [DOI 10.1145/3421764](https://doi.org/10.1145/3421764)), que clasifica 34 controladores y mide 9 (entre ellos Ryu, OpenDaylight y ONOS) con CBench, PktBlaster y OFNet; Gupta et al., *A Comparative Study of Software Defined Networking Controllers Using Mininet* (Electronics, 2022; [DOI 10.3390/electronics11172715](https://doi.org/10.3390/electronics11172715)). La tabla de 34 controladores de Zhu et al. no incluye os-ken ni TeraFlowSDN; falta confirmar con una búsqueda sistemática que ningún estudio posterior cubre el conjunto.
3. **Metodología:** categorías de controladores, aplicación de referencia, testbed, escenarios y protocolo estadístico.
4. **Resultados:** una subsección por dimensión (A–J), con las figuras y tablas clave.
5. **Discusión:** guía de decisión («cuándo elegir cuál»), ruta de migración Ryu→os-ken y lecciones sobre eventlet.
6. **Amenazas a la validez y limitaciones.**
7. **Conclusiones y trabajo futuro:** hardware real, tráfico realista, comparación en Kubernetes.
8. **Apéndice de artefactos:** enlace y DOI del repositorio.

**Posibles venues (confirmar plazos):** IEEE NetSoft, IEEE/IFIP NOMS, CNSM, IEEE TNSM, Computer Networks (Elsevier); a nivel regional, CLEI y la Revista Cubana de Ciencias Informáticas.

## Cronograma y riesgos

Doce semanas desde el 23-nov-2026, con las mediciones completas concentradas en las semanas 6 a 8.

| Semanas | Actividad | Entregable |
| --- | --- | --- |
| 1–2 | Protocolo, revisión bibliográfica y re-verificación de versiones | Documento de protocolo y tabla de versiones fijadas |
| 3–4 | Testbed, arnés de automatización, aplicación de referencia en cada controlador | Repositorio con E0 y E1 funcionando |
| 5 | Piloto con 5 repeticiones para estimar varianza y ajustar parámetros | Informe del piloto y número final de repeticiones |
| 6–8 | Campaña completa E0–E8 | Datos crudos versionados |
| 9 | Análisis estadístico y figuras | Notebook de análisis y figuras finales |
| 10–11 | Redacción del artículo | Borrador completo |
| 12 | Revisión interna, empaquetado del artefacto y envío | Versión para someter y DOI del repositorio |

**Riesgos principales:**

- **Instalación pesada de ONOS y OpenDaylight:** reservar tiempo de las semanas 3–4 y empezar por E0 y E1.
- **Ryu puede no instalar en Python moderno (PyPI declara hasta Python 3.7):** usar una imagen con Python compatible y documentarlo como resultado.
- **Asimetría de TeraFlowSDN:** mantenerlo en la matriz de aplicabilidad y no forzar escenarios reactivos.
- **Ruido de medición en el escritorio:** monitorear temperatura y carga ajena, y descartar corridas contaminadas con criterio predefinido.
- **Versiones que cambian durante el estudio:** congelar versiones en la semana 2 y declarar la fecha de congelación.

## Fuentes consultadas

Páginas abiertas y leídas el 21-nov-2026, de preferencia fuentes primarias de cada proyecto. Lo que no se pudo confirmar se marca en el texto y se resume al final.

- Ryu: [PyPI](https://pypi.org/project/ryu/) y [repositorio](https://github.com/faucetsdn/ryu)
- os-ken: [PyPI](https://pypi.org/project/os-ken/), notas de versión de las series [2025.1](https://docs.openstack.org/releasenotes/os-ken/2025.1.html), [2025.2](https://docs.openstack.org/releasenotes/os-ken/2025.2.html) y [2026.1](https://docs.openstack.org/releasenotes/os-ken/2026.1.html), y [documentación](https://docs.openstack.org/os-ken/latest/)
- Faucet: [releases](https://github.com/faucetsdn/faucet/releases) y [requirements.txt](https://raw.githubusercontent.com/faucetsdn/faucet/main/requirements.txt)
- ONOS: [README en GitHub](https://github.com/opennetworkinglab/onos), [metadatos de Maven Central](https://repo1.maven.org/maven2/org/onosproject/onos-api/maven-metadata.xml) y [anuncio de la 2.7.0](https://opennetworking.org/news-and-events/blog/onos-v2-7-0-lts-release-adds-features-and-optimization-enhancements/)
- OpenDaylight: [descargas](https://docs.opendaylight.org/en/latest/downloads.html), [notas de versión](https://docs.opendaylight.org/en/latest/release-notes/index.html) y [guía de actualización a Chromium](https://docs.opendaylight.org/en/latest/release-notes/upgrade-process.html)
- TeraFlowSDN: [documentación](https://tfs.etsi.org/documentation/latest/), [Release 5](https://tfs.etsi.org/news/release-5/), [Release 7](https://tfs.etsi.org/news/release-7/) y [repositorio del controlador](https://labs.etsi.org/rep/tfs/controller)
- [eventlet (GitHub)](https://github.com/eventlet/eventlet) y [Mininet (GitHub)](https://github.com/mininet/mininet)
- Bibliografía: [Kreutz et al.](https://arxiv.org/abs/1406.0440) (preprint), [Zhu et al.](https://arxiv.org/abs/1902.04491) (preprint) y los DOI citados en la estructura del artículo

**Sigue pendiente tras la segunda revisión (22-nov-2026):**

- Estabilidad del hub «native» de os-ken bajo carga y si la eliminación de eventlet de master ya está en una release publicada.
- Si Ryu 4.34 instala y funciona en Python 3.10 o superior, y si hay desarrollo de ONOS 3.x fuera de GitHub.
- Si la Release 8 de TeraFlowSDN mantiene Ryu como backend OpenFlow: el driver existe en develop, pero GitLab lista v7.0.0 como última release.
- El detalle del artículo de Gupta et al. (solo se vio su registro). Se añadió el estudio de Chakkour et al. (arXiv:2609.35585; la página no indica fecha): en su topología emulada, Ryu tuvo un RTT reactivo de unos 16 ms frente a 0,13–0,16 ms de OpenDaylight y ONOS, pero el mayor ritmo de flujos (≈441/s) y casi 10 veces menos memoria; son cifras de otro autor, no se han reproducido. Se retiró la referencia de Salman et al. por no poder confirmarla.
- Los comandos y herramientas estándar del plan (Open vSwitch, tshark, iperf3, pidstat, taskset, cpupower) no se contrastaron con su documentación.
