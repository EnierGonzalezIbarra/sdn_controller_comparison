#!/usr/bin/env bash
# Activa la app de reenvío reactiva de ONOS 2.7.0 y sus dependencias.
# Ejecutar DENTRO del contenedor onos:  docker exec -i onos bash < activate_apps.sh
# No cambia la versión ni añade flags de JVM. Salida cruda en evidence/.
set -u
onos app activate org.onosproject.openflow-base
onos app activate org.onosproject.host
onos app activate org.onosproject.lldp
onos app activate org.onosproject.fwd
echo "--- app list (fwd debe aparecer ACTIVE) ---"
onos app list | grep -E 'openflow-base|host|lldp|fwd' || true
