<!-- sha256: e6032657c8fab48215fb29a6e98a99eca68e4ffd85b47d0feb6e92168bab2f83 -->
# Plan de análisis (pre-registro) — Agente X7

Proyecto: «Ryu vs. controladores SDN en 2026» · Fase: PRE-REGISTRO (sin datos)
Fecha de fijación: 2026-12-11 (UTC) · Estado: firmado con hash (ver línea 1)
Fuente científica: `shared/plan_v1.md` (sección «Análisis estadístico, reproducibilidad y amenazas a la validez») · Protocolo operativo: `shared/plan_v2.md` §3–4 · Versiones congeladas: `shared/versions.lock.yaml` (2026-12-10).

**Firma y verificación del hash.** El hash SHA-256 en la línea 1 (`<!-- sha256: … -->`) se calcula sobre el contenido íntegro de ESTE archivo **excluyendo la línea 1** (el comentario de firma). Cualquier verificador puede recomputarlo eliminando la primera línea y aplicando `sha256sum`. Cualquier cambio posterior al texto es una **enmienda** con nuevo hash y fecha, registrada en `shared/decisions.md` por M0.

**Naturaleza de este documento.** Es un pre-registro: se redacta ANTES de ver cualquier dato de medición (las campañas X6 están bloqueadas por entorno, ver `shared/decisions.md` D-001). No contiene resultados; solo pruebas, reglas operativas, umbrales y formatos. Los umbrales de las secciones 4, 5 y 7 se declaran aquí por primera vez y no cambian sin enmienda.

---

## 0. Convenciones globales fijadas ahora

| Parámetro | Valor fijado |
| --- | --- |
| Nivel de significación global (familia) | α = 0,05 (bilaterales salvo indicación) |
| Método de IC | bootstrap por percentiles al 95 % (percentile bootstrap) |
| Nº de remuestreos | B = 10 000 por IC |
| Semilla global | `SEED_GLOBAL = 20261210` (fecha de congelación de versiones) |
| Derivación de semillas por prueba | `seed = int.from_bytes(sha256(f"{SEED_GLOBAL}:{test_id}".encode())[:8], "big")`, con `test_id` de la forma `<analisis>.<escenario>.<metrica>.<objetivo>` (ver §7) |
| Generador aleatorio | `numpy.random.Generator(PCG64(seed))` (implementación en `scripts/stats.py`) |
| Repeticiones por condición | 30 (plan v1, «Repetición»), menos descartes según §5 |
| Controladores (rótulos exactos) | `ryu`, `os-ken`, `faucet`, `onos`, `opendaylight`, `tfs` (según `versions.lock.yaml`: Ryu 4.34, os-ken 5.0.0, Faucet 1.10.12, ONOS 2.7.0, OpenDaylight Chromium, TFS v8.0.0) |
| Unidades | latencia ms; tiempos s; RSS MB; CPU %; throughput Mbps; flujos fl/s |
| Software de análisis | Python 3.12, pandas 2.2.3, scipy 1.14.1, numpy 2.1.3, matplotlib 3.9.2 (todas verificadas en este entorno); scikit-posthocs NO disponible en este entorno → implementación propia de Dunn documentada en `scripts/stats.py` |

**Sobre las convenciones citadas.** Los umbrales del delta de Cliff (§2) y la corrección de Holm (§7) se adoptan aquí como **decisión del plan**. La atribución habitual de la escala del delta de Cliff a Romano, Kromrey, Coraggio y Skowron (2006) NO fue verificable en este entorno (sin acceso a la fuente); por ello el plan la declara como elección propia: la escala exacta es la declarada abajo, y es la que vale, con o sin convenio externo. La función `kruskal_dunn` de scipy (KW) sí se usa tal cual (scipy 1.14.1, verificada); la parte de Dunn es implementación propia descrita y testeada.

---

## 1. Métricas y resúmenes por escenario E0–E8

Para cada escenario, cada controlador y cada repetición válida se calcula la métrica principal (y las secundarias). El resumen por celda (controlador × escenario × [nivel de variable independiente si aplica]) es:

- **n** (repeticiones válidas tras §5), **mediana**, **IQR** (Q3−Q1), **p95**, **p99**;
- **IC bootstrap 95 %** (percentil 2,5 y 97,5 de la distribución bootstrap, B = 10 000, semilla derivada) para cada uno de los cuatro estadísticos;
- siempre se reporta **n junto al estadístico** y se marca «no aplica» según la matriz de aplicabilidad del plan v1 (p. ej. TFS en E2 no se mide por diseño).

La latencia packet-in→flow-mod NO se mide dentro del controlador: se calcula desde los eventos de tshark en el canal OpenFlow (delta entre `PACKET_IN` y el `FLOW_MOD`/`PACKET_OUT` correspondiente por `xid`, mismo reloj para todos los controladores), según el contrato de `schema_expected.md`. Los recursos se muestrean a 1 Hz con psutil (plan v1, dimensión D).

| Escenario | Variable independiente | Métrica principal | Métricas secundarias |
| --- | --- | --- | --- |
| E0 · Instalación y arranque en frío | controlador | tiempo hasta «listo» (s) | RSS en reposo (MB); nº de pasos de instalación; éxito/fracaso de instalación (binario) |
| E1 · Conexión de switches | N ∈ {1, 10, 50, 100, 200} | tiempo hasta que todos los switches están conectados (s) | RSS final (MB) |
| E2 · Packet-in reactivo | modo ∈ {latencia (1 en vuelo), saturación} | latencia packet-in→flow-mod: mediana, p95, p99 (ms) | packet-in/s sostenido |
| E3 · Instalación de flujos | F ∈ {1k, 10k, 100k} | flow_mod/s | tiempo total (s); ratio de conteo verificado (flujos instalados / solicitados) |
| E4 · Movimiento de MAC y caída de enlace | evento inducido | tiempo hasta reconvergir (ms) | paquetes perdidos durante la reconvergencia |
| E5 · Reinicio del controlador | `kill -9` | tiempo hasta restablecer reenvío (ms) | paquetes perdidos (n, con `ping -i 0.01`) |
| E6 · Extremo a extremo | proactive vs reactivo | throughput TCP/UDP (Mbps) | RTT del primer paquete (ms) |
| E7 · Estabilidad prolongada | 1–2 h a carga moderada | pendiente de RSS (MB/h), por regresión lineal por repetición | nº de errores en logs; RSS final − RSS inicial |
| E8 · API northbound | peticiones concurrentes | latencia REST p95 (ms) | tasa de errores (%); latencia p50, p99 |

Se reporta la tabla completa de resúmenes por escenario en el análisis final; ninguna celda se reporta con n < 10 sin advertencia explícita de potencia insuficiente.

---

## 2. Comparaciones entre controladores

**Familia de pruebas.** Dentro de cada escenario (y nivel de variable independiente, si aplica), la familia es el conjunto de **todos los pares de controladores medidos** en esa celda (p. ej. 6 controladores → 15 pares). Cada familia se ajusta por separado (ver §7).

**Prueba omnibus.** Kruskal-Wallis (scipy `kruskal`, corrección de empates incluida) sobre las repeticiones válidas de la métrica principal de la celda. Si el p omnibus ≥ 0,05, no se ejecutan los post-hoc de esa familia y se reporta «sin diferencias detectadas a este nivel» (esto NO equivale a «iguales»; el veredicto de hipótesis exige además los tamaños de efecto, §4).

**Post-hoc.** Prueba de Dunn (1964) por pares sobre rangos medios, con corrección de empates sobre la varianza y ajuste de Holm sobre los p-valores de la familia (implementación propia en `scripts/stats.py::kruskal_dunn`, documentada y testeada contra un ejemplo pequeño; verificación externa contra scikit-posthocs queda PENDIENTE porque el paquete no está en este entorno). Se reporta: p bruto, p ajustado (Holm), decisión a α = 0,05.

**Tamaño de efecto.** Delta de Cliff δ(x, y) = (# x>y − # x<y)/(n_x·n_y) para cada par, con IC bootstrap 95 % (B = 10 000, semilla derivada por par). Escala de interpretación fijada AHORA como decisión del plan:

| |δ| | Magnitud |
| --- | --- |
| < 0,147 | insignificante |
| 0,147 – 0,33 | pequeño |
| 0,33 – 0,474 | mediano |
| ≥ 0,474 | grande |

(Escala declarada como decisión propia del plan; la atribución habitual a Romano et al. 2006 queda NO VERIFICADA en este entorno, ver §0.)

**Regla de reporte.** Cada comparación se reporta como: `p_Holm`, δ con su IC, magnitud, y medianas con IQR de ambos lados. Un resultado con p_Holm < 0,05 pero δ insignificante se reporta como «diferencia estadística de magnitud insignificante» y NO se usa por sí solo para refutar igualdad (§4).

---

## 3. Escalabilidad (E1, E3): ajuste de curvas

**Candidatas de forma funcional** (tiempo o memoria y vs. N switches en E1 o F flujos en E3), todas con 2 o 3 parámetros:

1. Lineal: y = a·x + b
2. Potencial: y = a·x^b
3. Logarítmica: y = a + b·ln(x)
4. Exponencial: y = a·e^(b·x)
5. Cuadrática: y = a·x² + b·x + c

**Criterio de selección: AIC** (AIC = n·ln(RSS/n) + 2k, k = nº de parámetros + 1 por la varianza implícita en RSS; se compara con ΔAIC ≥ 2 como regla de preferencia). El ajuste usa mínimos cuadrados no lineales (scipy `curve_fit`) con semilla fija para cualquier inicialización aleatoria y las mismas condiciones iniciales por modelo para todos los controladores. Se reporta: modelo ganador por controlador, parámetros con IC bootstrap 95 % (B = 10 000), AIC, R², y la gráfica de residuos.

**Si el ajuste no converge** (o converge con parámetros fuera de dominio, p. ej. b potencial negativo para un tiempo que crece): se reporta «ajuste no convergido», se descarta el modelo y se selecciona entre los convergidos; si NINGUNO converge, se reportan los puntos crudos con IC bootstrap y la comparación de escalabilidad se limita a la diferencia de medianas en el nivel más alto (N = 200 / F = 100k) con δ y p_Holm — se declara explícitamente que no se puede afirmar la forma funcional. Nunca se interpola fuera del rango medido.

---

## 4. Criterios de decisión EXACTOS por hipótesis (H1–H4)

Estas reglas se fijan antes de ver datos y son la única vía al veredicto «apoyada / no apoyada / no concluyente». En todas ellas: p se refiere al p ajustado por Holm dentro de su familia; δ al delta de Cliff con su IC bootstrap; y «diferencia de medianas relativa» = |med_A − med_B| / min(med_A, med_B), con las medianas de la celda.

### H1 — «Ryu y os-ken rinden igual con el mismo hub de concurrencia»

Condiciones de evaluación: E0 (tiempo hasta «listo», RSS en reposo) y E2 (latencia p50 en modo latencia; packet-in/s en modo saturación), siempre que ambos controladores corran con el MISMO hub (eventlet; si os-ken 5.0.0 ya no soporta eventlet, la comparación se hace en modo equivalente disponible y se registra como desviación). Métricas primarias: las cuatro citadas.

Regla operativa por métrica m: H1 es «comparable en m» si se cumplen (a) p_Holm ≥ 0,05 para el par (ryu, os-ken) **o** p_Holm < 0,05 con |δ| < 0,147 (diferencia insignificante), y (b) el IC del 95 % de δ incluye el 0 **o** |δ| < 0,147.

- **H1 APOYADA** en una condición si las 4 métricas primarias resultan «comparables».
- **H1 NO APOYADA** en una condición si al menos una métrica tiene p_Holm < 0,05 **y** |δ| ≥ 0,33 (mediano o grande) con IC de δ que no cruza 0.
- **NO CONCLUYENTE** en caso intermedio (p. ej. p < 0,05 con δ pequeño, o n < 10 en alguna celda tras descartes).

### H2 — «ONOS y OpenDaylight tienen mayor arranque y memoria en reposo, pero escalan mejor»

Dos cláusulas, ambas necesarias:

- **(a) Coste fijo.** En E0: para cada s ∈ {onos, opendaylight} y cada f ∈ {ryu, os-ken}, el tiempo hasta «listo» y el RSS en reposo de s son MAYORES que los de f con p_Holm < 0,05 y |δ| ≥ 0,474 (grande). Exención declarada: si un controlador no arranca (fallo de instalación E0), se registra como resultado de la dimensión J y esa comparación no entra al veredicto (se anota).
- **(b) Mejor escalabilidad.** En E1 (tiempo de conexión de todos los switches vs N) y E3 (flow_mod/s vs F): para cada s ∈ {onos, opendaylight} frente a cada f ∈ {ryu, os-ken}, el exponente ajustado (b del modelo potencial de §3) de s es MENOR que el de f en la métrica de tiempo, o MAYOR en la métrica de ritmo (flow_mod/s), con IC bootstrap de b que no se solapan entre ambos controladores. Si el modelo ganador no es el potencial para alguno de los dos, se usa la comparación de §3-última-instancia (medianas en el nivel máximo, p_Holm < 0,05 y δ ≥ 0,33 a favor de s).

- **H2 APOYADA** si (a) y (b) se cumplen para ONOS y para OpenDaylight.
- **H2 NO APOYADA** si en (a) alguna comparación sale con p ≥ 0,05 y |δ| < 0,147, **o** en (b) algún controlador Java tiene exponente (o punto máximo) peor que el de un framework Python con evidencia no solapada.
- **NO CONCLUYENTE** en caso intermedio (incluye «ajuste no convergido» sin última instancia posible).

### H3 — «Faucet converge más rápido en arranque en frío»

Condiciones: E0, tiempo hasta «listo»; Faucet frente a CADA UNO de los demás controladores medidos en E0.

- **H3 APOYADA** si la mediana de Faucet es estrictamente menor que la de cada otro controlador, con p_Holm < 0,05 y |δ| ≥ 0,33 (mediano o grande) en TODAS las comparaciones, y el IC de δ favorece a Faucet (no cruza 0 hacia el lado contrario).
- **H3 NO APOYADA** si existe al menos un controlador frente al cual Faucet no es menor, o es menor solo con p ≥ 0,05 y |δ| < 0,147.
- **NO CONCLUYENTE** en caso intermedio o si Faucet no instala en E0 (se reporta el fallo como resultado de la dimensión J y H3 queda NO CONCLUYENTE con causa registrada).

### H4 — «TFS no es competitivo en latencia reactiva y se evalúa por cobertura funcional y aprovisionamiento»

Por la matriz de aplicabilidad del plan v1, TFS solo se mide en E0, E1, E3 (servicio), E5, E8; E2 le queda «no aplica» POR DISEÑO (no implementa learning switch reactivo; su backend OpenFlow es Ryu). Por tanto:

- Si TFS no se mide en E2 (caso esperado): **H4 APOYADA como hipótesis de diseño** si (i) la exclusión de E2 se respeta en los datos entregados por X6 (no hay filas tfs/E2) y (ii) TFS aporta ≥ 20 repeticiones válidas en E3 (servicio) y E8 con las métricas de §1 completas. Si (ii) falla, **NO CONCLUYENTE** con causa registrada. Esta «apoyada» es de diseño (coherencia con la matriz), NO una refutación estadística, y así se redactará en el artículo.
- Si por decisión documentada de M0 (enmienda) se midiera TFS en E2: **H4 APOYADA (estadísticamente)** si el p99 de latencia de TFS es mayor que el de cada framework Python (ryu, os-ken) con p_Holm < 0,05 y |δ| ≥ 0,33; **NO APOYADA** si frente a algún framework Python resulta p ≥ 0,05 con |δ| < 0,147; **NO CONCLUYENTE** en caso intermedio.

**Regla común de datos insuficientes.** Cualquier veredicto que requiera una celda con n < 10 tras los descartes de §5 se degrada a NO CONCLUYENTE con causa «n insuficiente».

---

## 5. Reglas de descarte de corridas y análisis de sensibilidad

**Descarte pre-análisis (por corrida, nunca por valor aislado).** El criterio primario es el que X6/M0 escriba en su protocolo de campaña; en esta fecha NO existe aún (X6 bloqueadas, D-001), por lo que X7 fija el mínimo siguiente, aplicable salvo enmienda: una corrida se marca `discarded` (con motivo, en el campo `status`/`discard_reason` del esquema de `schema_expected.md`) si:

1. **Throttling térmico:** registro de temperatura con reducción de frecuencia durante la ventana de la corrida.
2. **Contaminación:** carga ajena > 5 % de CPU promedio en algún núcleo asignado durante la ventana, verificada por las muestras psutil globales.
3. **Instrumentación incompleta:** captura tshark ausente o truncada (E2, E4, E5), muestreo psutil con huecos > 10 % (1 Hz), o conteo de flujos no verificable (E3).
4. **Fallo no inducido:** caída del controlador/plano de datos no provocada por el escenario (una caída que el escenario estudia, como E5 `kill -9`, NO es descartable).
5. **Fuera de protocolo:** repetición ejecutada con parámetros distintos de los registrados en el plan (p. ej. otro límite de cgroup).

Los descartes NUNCA se aplican por ser el valor «muy alto» o «muy bajo» (no hay recorte por outliers de resultado). La lista completa de descartes con motivo y evidencia se publica junto a los datos.

**Sensibilidad (la ejecuta R4).** Todo análisis principal se repite dos veces: (i) con las corridas válidas únicamente (principal) y (ii) reponiendo las descartadas cuando su motivo no invalida la métrica (sensibilidad). Si un veredicto de §4 cambia entre (i) y (ii), el veredicto se reporta como «frágil» y el resultado no sostiene una afirmación fuerte del artículo. Los dos conjuntos de figuras se generan con semillas derivadas distintas pero documentadas.

---

## 6. Figuras (una por pregunta de investigación, formato declarado)

Formato común: matplotlib 3.9.2 sin estilos externos, paleta segura para daltonismo (tab10), PNG 300 dpi + SVG en `figures/`, con el script generador junto a la figura (`scripts/figures.py`), semillas fijas si hay remuestreo para ICs dibujados. Cada figura lleva pie con: escenario(es), n por celda, y advertencia de descartes.

| Figura | RQ | Contenido exacto |
| --- | --- | --- |
| `fig_RQ1_latency_ecdf` | RQ1 (rendimiento) | **ECDF de latencias** packet-in→flow-mod en E2 (ambos modos como paneles), una curva por controlador (30 repeticiones apiladas), ejes en ms, línea vertical en p50/p99 de cada controlador |
| `fig_RQ2_bootstrap` | RQ2 (viabilidad de Ryu) | **Barras con IC bootstrap 95 %** de la mediana del tiempo hasta «listo» (E0) y RSS en reposo (E0), un panel por métrica, barras por controlador con n anotado |
| `fig_RQ4_resilience` | RQ4 (resiliencia) | **Series temporales de RSS** de E7 (1 Hz) por controlador, con marcas verticales de los eventos de reinicio E5 (kill −9 y recuperación) superpuestas en su instante relativo |

Las comparaciones entre pares y los ajustes de escalabilidad NO producen figuras propias (regla del plan v1: una sola figura por RQ); sus cifras van en tablas.

---

## 7. Correcciones por comparaciones múltiples y política de semillas

**Familias y corrección.** Corrección de Holm (procedimiento step-down) dentro de cada familia; familia = todos los pares de controladores de una celda (escenario × nivel). No se agrupan familias distintas (E2 y E3 son familias separadas), porque el control por familia es el que fija el plan v1. Si en el análisis final se añadieran comparaciones exploratorias no previstas aquí, se marcan como exploratorias y NO alimentan veredictos H1–H4.

**Política de semillas.**

- Semilla global: `SEED_GLOBAL = 20261210`.
- Toda operación estocástica (bootstrap de un IC, IC de δ por par, bootstrap de un parámetro de ajuste) recibe una semilla DETERMINISTA derivada de su identificador: `test_id = "<análisis>.<escenario>.<métrica>[.<nivel>].<objetivo>"`, p. ej. `ci.E2.latencia_p50.ryu.median`, `cliff.E0.t_listo.ryu-vs-os-ken`, `fit.E1.t_conexion.onos.b`. Derivación: `int.from_bytes(sha256(f"20261210:{test_id}")[:8], "big")` (implementada en `scripts/stats.py::derive_seed`).
- Propiedad exigida y testada: dos ejecuciones del mismo análisis sobre los mismos datos producen EXACTAMENTE las mismas cifras (determinismo). Los `test_id` usados se registran en el notebook de análisis final para reproducibilidad total.

**Verificación del esqueleto (hecha en esta fase, sin datos).** `scripts/test_stats.py` (pytest 9.0.2) valida: bootstrap de la media sobre una muestra sintética con semilla fija, determinismo semilla-a-semilla, Kruskal-Wallis+Dunn+Holm sobre grupos sintéticos (separados y solapados), delta de Cliff exacto en un ejemplo contable y con distribuciones desplazadas, y selección por AIC en datos potencial generados. La salida queda en `evidence/logs/pytest_output.txt`.

---

## Alcance y límites de este pre-registro

- Este documento NO contiene ningún resultado numérico de controladores: no existen datos (X6 bloqueadas por entorno, `shared/decisions.md` D-001).
- Las cifras de otros estudios citadas en el plan v1 (p. ej. Chakkour et al.) no son comparables directamente con nuestros umbrales; no se usan para fijar ninguno.
- Cambiar cualquier umbral de §4 tras ver los datos exige enmienda firmada por M0 en `shared/decisions.md`, con el nuevo hash y la justificación, y el veredicto afectado se reportará también bajo el umbral original.
