# OpenDaylight Chromium — notas para X5-OD

## App de referencia (plan v1)
- Proyecto **L2Switch** (`feature:install odl-l2switch-switch`), confirmado en las release notes
  de Chromium. **X5-OD debe CONFIRMAR que funciona en la versión elegida** con la prueba de humo
  (dos hosts en ping) y anotar el resultado en `install_log.md`; si falla, se busca la app L2
  equivalente y se documenta la desviación (no se fuerza).
- Alternativa declarativa: flujos proactivos por RESTCONF/NB API (endpoint `/rests`), anotando
  la fricción en la rúbrica G.

## Heap fijo (obligatorio)
- `JAVA_OPTS="-Xms2g -Xmx2g"` (docker-compose ya lo aplica). No medir el redimensionado del heap.

## Java 21
- Chromium exige Java 21 en ejecución (versions.lock.yaml). Verificar `java -version` dentro del
  contenedor y registrarlo como resultado de la dimensión J.

## Config inicial
- El volumen `./odl/04-l2switch.xml` (en docker-compose) pre-carga la configuración inicial del
  datastore. Crear el XML solo tras confirmar el nombre del módulo L2Switch en Chromium; si no
  aplica, eliminar el volumen y registrar el motivo (no dejar el archivo sin efecto).
