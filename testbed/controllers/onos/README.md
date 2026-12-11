# ONOS 2.7.0 — notas para X5-ON

## App de referencia (plan v1)
- **Reenvío reactivo incluido**: app `org.onosproject.fwd` (Reactive Forwarding) + `openflow-base`,
  `host`, `lldp`. Activación (CLI Karaf `onos` en el puerto 8101 o variable `ONOS_APPS` de compose):
      app activate org.onosproject.openflow-base
      app activate org.onosproject.host
      app activate org.onosproject.lldp
      app activate org.onosproject.fwd
- Alternativa de intents proactivos solo si el humo reactivo falla; documentar el cambio
  (la paridad entre controladores la revisa R3).

## Heap fijo (obligatorio)
- `-Xms2g -Xmx2g` (docker-compose ya lo aplica vía `command`).

## Java
- La versión de Java requerida está marcada **NO_VERIFICADO** en versions.lock.yaml: registrar
  la versión efectiva del runtime del contenedor (`docker exec onos java -version`) en
  `install_log.md` — es un resultado de la dimensión J.

## Puerto NBI
- REST 8181 (E8), CLI 8101, OpenFlow 6653 (red host).
