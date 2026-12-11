# Dockerfile.onos — X5-ON · ONOS 2.7.0 (commit congelado a821487e en versions.lock.yaml)
# Imagen OFICIAL fijada por RepoDigest verificado el 2026-12-11 (evidence/repo_digest_headers.txt).
# NO se construye una capa propia: la app de referencia (org.onosproject.fwd) ya está incluida
# en la distribución oficial. El heap fijo se aplica en docker-compose.yml (command), exactamente
# igual que en el kit testbed/controllers/docker-compose.yml, sin flags adicionales.
FROM onosproject/onos:2.7.0@sha256:bc844aaafd64e6b3834c7043bad83fa1eecc6afb6984e9b4887c12e1a307a7c2

# OpenFlow 6653, REST NBI 8181, CLI Karaf 8101
EXPOSE 6653 8181 8101

# Java efectivo del runtime: NO_VERIFICADO en versions.lock.yaml; se comprueba con
# `docker exec onos java -version` y se registra en install_log.md (dimensión J).
