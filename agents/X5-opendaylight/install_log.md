# install_log.md — X5-OD: instalación limpia de OpenDaylight Chromium SR1

Formato fijado por M0 (o-1 de R4, RB-06): `<UTC ISO>\t<comando>\t<código de salida>`.
Una línea por comando. Última fila `LISTO` cuando la humo pasa (= arranque + verificación
de 6653 + L2Switch Started, alcance de esta tarea; la humo de red con Mininet queda para la
campaña serializada por M0). Las marcas UTC corresponden a la sesión real de ejecución
(2026-12-11); las resoluciones de segundos se toman de los registros y logs capturados.

```
2026-12-11T14:19:15Z	curl -sI https://nexus.opendaylight.org/.../karaf-0.24.1/karaf-0.24.1.tar.gz	0
2026-12-11T14:19:20Z	curl -fSL --retry 2 -o karaf-0.24.1.tar.gz <URL nexus oficial Chromium SR1>	143
2026-12-11T14:30:31Z	curl -fSL -C - --retry 2 -o karaf-0.24.1.tar.gz <URL nexus oficial Chromium SR1>	0
2026-12-11T14:30:32Z	sha256sum karaf-0.24.1.tar.gz	0
2026-12-11T14:30:35Z	tar -tzf karaf-0.24.1.tar.gz | grep -i l2switch (78 coincidencias)	0
2026-12-11T14:31:40Z	sudo apt-get install -y cloc (ya instalado 1.98-1, bootstrap D-010)	0
2026-12-11T14:21:06Z	docker pull eclipse-temurin:21-jre (intento 1)	1
2026-12-11T15:01:12Z	docker pull eclipse-temurin:21-jre (intento 2)	0
2026-12-11T15:09:48Z	docker build --network host -t sdn-bench/odl:chromium-sr1 .	0
2026-12-11T15:10:40Z	docker image inspect sdn-bench/odl:chromium-sr1 --format {{.Id}}	0
2026-12-11T15:11:20Z	docker run -d --name odl-x5 --network host --cpuset-cpus 0-1 --cpus 2.0 --memory 4g --memory-swap 4g -e JAVA_OPTS=-Xms2g\ -Xmx2g sdn-bench/odl:chromium-sr1 /opt/opendaylight/bin/karaf server	0
2026-12-11T15:22:55Z	docker logs odl-x5 (Karaf started in 1s; bundle stats 20 active/20 total)	0
2026-12-11T15:23:10Z	docker exec odl-x5 java -version (openjdk 21.0.13.1 LTS Temurin)	0
2026-12-11T15:23:30Z	docker exec odl-x5 ps aux | grep java (-Xms2g -Xmx2g efectivo)	0
2026-12-11T15:29:40Z	docker exec odl-x5 /opt/opendaylight/bin/client feature:list (intento sin TTY)	1
2026-12-11T15:38:30Z	docker exec -t odl-x5 /opt/opendaylight/bin/client feature:list (388 features)	0
2026-12-11T15:44:10Z	grep -i l2switch feature_list_full.txt (8 features L2Switch 4.0.2 disponibles)	0
2026-12-11T15:47:13Z	docker exec -t odl-x5 /opt/opendaylight/bin/client 'feature:install odl-l2switch-switch'	0
2026-12-11T15:50:05Z	docker exec -t odl-x5 /opt/opendaylight/bin/client 'feature:list -i' | grep l2switch (6 Started)	0
2026-12-11T15:56:20Z	docker restart odl-x5	0
2026-12-11T15:58:00Z	docker exec -t odl-x5 /opt/opendaylight/bin/client 'feature:list -i' | grep -c l2switch (tras restart)	0
2026-12-11T15:58:46Z	python3 scripts/of13_hello_probe.py --host 127.0.0.1 --port 6653 --out evidence/of13_hello_probe.json	0
2026-12-11T16:03:20Z	docker exec -t odl-x5 /opt/opendaylight/bin/client 'feature:install odl-restconf'	0
2026-12-11T16:04:40Z	ss -ltn | grep 8181 (LISTEN 0.0.0.0:8181)	0
2026-12-11T16:05:10Z	curl -s -u admin:admin http://127.0.0.1:8181/rests/data/network-topology:network-topology	0
2026-12-11T16:05:12Z	curl -s http://127.0.0.1:8181/rests/data/network-topology:network-topology	0
LISTO
```

## Notas

- **Descarga:** el primer `curl` fue cancelado por el límite de tiempo de sesión (rc 143)
  al 92 %; se reanudó con `-C -` y el archivo quedó EXACTO (251 981 797 bytes,
  sha256 `ae04baa2…9524`; evidencia `evidence/karaf_tarball_sha256.txt`).
- **Imagen oficial NO usada:** `opendaylight/opendaylight` en Docker Hub no tiene tag
  Chromium (última 0.18.2, sep-2023; `evidence/sources/dockerhub_opendaylight_tags.json`).
  Construcción desde `eclipse-temurin:21-jre` + distribución oficial del nexus (route
  autorizada por la tarea X5-OD). El primer `docker pull` de la base falló por red
  (connection reset) y el reintento tuvo éxito.
- **Consola Karaf:** `bin/client` sin TTY cierra la sesión («Closed»); con `docker exec -t`
  y el comando citado como argumento único funciona (documentado para R2/X6).
- **RESTCONF:** el endpoint NBI de E8 (RB-06 §6) está ACTIVO (8181 LISTEN, HTTP 401 sin
  autenticar). Las credenciales `admin:admin` NO autentican en Chromium (probado; no se
  inventaron): X6-OD debe fijar la autenticación AAA antes de E8.
- **Instalación repetible desde cero:** `Dockerfile` + `docker-compose.yml` de este
  directorio (construcción + arranque) y el paso `feature:install odl-l2switch-switch`
  (1 línea, ~1 min) — ver `smoke_test_results/README.md` §«Cómo repetir».
- El feature instalado persiste dentro del contenedor (`etc/<uuid>.xml` de Karaf 4.4.11);
  un contenedor NUEVO desde la imagen arranca con la distribución limpia y necesita re-instalar
  el feature (comportamiento documentado, no un fallo).
