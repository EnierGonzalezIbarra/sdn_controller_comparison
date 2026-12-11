# Dockerfile — OpenDaylight Chromium SR1 (distribución Karaf 0.24.1) sobre Java 21.
# Contrato congelado (shared/versions.lock.yaml): Chromium GA 29-jul-2026 / SR1 24-oct-2026;
# Java 21 en ejecución; heap fijo -Xms = -Xmx (plan v1).
#
# La imagen oficial opendaylight/opendaylight NO tiene tag Chromium (última 0.18.2, sep-2023;
# verificado 2026-12-11 contra hub.docker.com/v2/repositories/opendaylight/opendaylight/tags,
# copia en evidence/sources/dockerhub_opendaylight_tags.json): por eso se construye desde
# eclipse-temurin:21-jre + distribución Karaf de docs.opendaylight.org (nexus.opendaylight.org).
#
# Construcción (desde un directorio con este Dockerfile y karaf-0.24.1.tar.gz):
#   docker build --network host -t sdn-bench/odl:chromium-sr1 .
# El digest del artefacto karaf-0.24.1.tar.gz queda en evidence/karaf_tarball_sha256.txt.
FROM eclipse-temurin:21-jre@sha256:29a28010cbba870b62ada5c495c258393aef8476c9ba886059de4901024bbd6b

# Distribución oficial Chromium-SR1 (24-oct-2026), pre-descargada del nexus oficial.
ADD karaf-0.24.1.tar.gz /opt/

# Alias estable usado por el kit (testbed/controllers/docker-compose.yml monta /opt/opendaylight)
RUN ln -sfn /opt/karaf-0.24.1 /opt/opendaylight

# Heap fijo obligatorio -Xms = -Xmx (no se mide el redimensionado). Verificación del heap
# efectivo en evidence/karaf_java_process.txt (ps del proceso java dentro del contenedor).
ENV JAVA_OPTS="-Xms2g -Xmx2g"

WORKDIR /opt/opendaylight
# 6653 OpenFlow · 8181 RESTCONF/NB · 8101 consola Karaf (coincide con el kit)
EXPOSE 6653 8181 8101
CMD ["/opt/opendaylight/bin/karaf", "server"]
