# Declaración de brecha (X1 · Literatura y trabajos relacionados)

## Pregunta
¿Existe algún estudio publicado que evalúe conjuntamente los seis controladores
objetivo del proyecto — **Ryu, os-ken, Faucet, ONOS, OpenDaylight y TeraFlowSDN** —
o al menos una comparación cuantitativa que los incluya a todos?

## Método de la comprobación
16 consultas reproducibles (12 iniciales + 4 dirigidas a la brecha) contra Crossref
(query.bibliographic), arXiv (API de búsqueda) y Semantic Scholar (esta última
inaccesible por límite de peticiones, HTTP 429, tras 3 intentos). Las consultas y su
fecha están en `search_log.csv`; los candidatos crudos en `data/processed/search_candidates.json`.
Se revisaron los 10 primeros resultados de cada consulta y se abrió/comprobó el
registro de los estudios más relevantes (Crossref, arXiv API + HTML completo, RFC-editor,
página USENIX).

## Resultado
**No se encontró ningún estudio que cubra los seis controladores.** Lo que muestra la
búsqueda (cada punto con su evidencia en `related_work_matrix.csv` y `claims.csv`):

1. **Las comparaciones cuantitativas cubren subconjuntos de 2–4 controladores**, casi
   siempre del eje Ryu/OpenDaylight/ONOS más Floodlight o POX:
   - Zhu et al. (ACM CSUR 2020/2021) miden 9 controladores (NOX, POX, Floodlight, ODL,
     ONOS, Ryu, OpenMUL, Beacon, Maestro) con CBench/PktBlaster/OFNet; Faucet aparece
     solo cualitativamente en su tabla de 34 controladores; **os-ken no aparece**;
     TeraFlowSDN tampoco. (arXiv:1902.04491, HTML completo verificado).
   - Chakkour et al. (arXiv:2609.35585, 2026) comparan exactamente Ryu, OpenDaylight y
     ONOS sobre Mininet con metodología alineada con RFC 8456 (HTML completo verificado).
   - Gupta et al. (Electronics 2022) discuten Ryu/ODL/ONOS y otros, con experimento en
     Mininet centrado en ODL (resumen verificado en el registro Crossref).
   - Estudios recientes 2025–2026 se limitan a pares o a Ryu/ODL/ONOS/Floodlight
     (10.1007/978-981-96-6938-7_5; 10.1186/s43067-026-00343-z; 10.54361/ajmas.269112;
     10.1016/j.micpro.2022.104715; 10.1109/netsoft.2018.8460099).
2. **os-ken apenas está estudiado**: la consulta Crossref "os-ken controller" (Q13) no
   devuelve ningún trabajo sobre el controlador os-ken entre los 10 resultados revisados
   (todos son falsos positivos no relacionados) y la búsqueda arXiv dirigida tampoco
   (Q5, 0 resultados). os-ken es el sustituto de Ryu para OpenStack, pero no se encontró
   ningún benchmark publicado en las fuentes consultadas.
3. **Faucet tiene literatura propia pero no comparativas multicontrolador**: el artículo
   de Bailey y Stuart (ACM Queue/CACM 2016, verificado en Crossref) lo presenta, y
   Zhu et al. lo describen cualitativamente (Python, OpenFlow 1.3); Gordon et al.
   (arXiv:2104.00296) lo usan como único controlador en un marco de seguridad. No se
   encontró ninguna evaluación comparativa que incluya Faucet junto con Ryu/ONOS/ODL.
4. **TeraFlowSDN casi no tiene cobertura en las fuentes generales**: la búsqueda arXiv
   "all:TeraFlowSDN" (Q14) devuelve 0 resultados; en Crossref aparecen artículos del
   propio consorcio (Manso et al., NetSoft 2020, 10.1109/netsoft48620.2020.9165377;
   Gifre et al., OFC 2022, 10.1364/ofc.2022.m3z.15) y aplicados a redes ópticas/6G,
   pero ninguna comparación con Ryu, os-ken o Faucet.

## Conclusión (brecha)
La búsqueda respalda declarar una **brecha real y verificable**: ningún estudio encontrado
evalúa conjuntamente los seis controladores Ryu, os-ken, Faucet, ONOS, OpenDaylight y
TeraFlowSDN; tampoco ninguno combina el eje Python (Ryu/os-ken/Faucet) con los JVM
(ONOS/OpenDaylight) y el cloud-native (TeraFlowSDN) en una misma campaña. La comparación
más cercana es Chakkour et al. (2026), con solo tres controladores (Ryu, ODL, ONOS) y en
un escenario específico (MTD). Esto apoya la aportación del proyecto, con las limitaciones
siguientes.

## Límites de esta conclusión
- Semantic Scholar quedó inaccesible (HTTP 429, 3 intentos): no se cubrió ese índice.
- Solo se revisaron los 10 primeros resultados por consulta; un estudio marginal más
  allá de ese corte podría existir.
- Las bases de pago (IEEE Xplore, ACM DL, ScienceDirect) se comprobaron vía Crossref;
  no se descartan estudios a texto completo que mencionen los seis controladores en el
  cuerpo (por ejemplo, en tablas de trabajo relacionado) sin que aparezcan en título/resumen.
- La conclusión vale para las fuentes consultadas hasta la fecha de acceso registrada
  (2026-12-10); se declara como «no encontrado en la búsqueda», no como «no existe».
