2026-12-11T02:17:25Z	mkdir -p agents/X5-osken/reference_app && cp testbed/controllers/osken_app/simple_switch_13.py agents/X5-osken/reference_app/simple_switch_13.py	0
2026-12-11T14:18:45Z	docker pull python:3.11-slim	1
2026-12-11T15:07:40Z	docker pull python:3.11-slim (reintento 1)	2
2026-12-11T15:10:36Z	docker pull python:3.11-slim  # reintento 1 tras connection reset	0
2026-12-11T16:07:56Z	docker build -t x5-osken:5.0.0 -f agents/X5-osken/Dockerfile agents/X5-osken	0
2026-12-11T16:09:45Z	docker image inspect --format '{{.Id}}' x5-osken:5.0.0  >> agents/X5-osken/evidence/image_digest.txt	0
2026-12-11T16:09:45Z	docker image inspect --format '{{json .RepoDigests}}' x5-osken:5.0.0 >> agents/X5-osken/evidence/image_digest.txt	0
2026-12-11T16:11:57Z	docker run --rm x5-osken:5.0.0 sh -c 'python3 --version; pip show os-ken | sed -n 1,2p; python3 -c "import importlib.metadata as m; md=m.metadata(chr(111)+chr(115)+chr(45)+chr(107)+chr(101)+chr(110)); print(0); import osken, osken.lib.hub; print(1)"' > agents/X5-osken/evidence/version_check.txt	1
2026-12-11T16:13:17Z	docker run --rm x5-osken:5.0.0 python3 -c 'import importlib.metadata as m; md=m.metadata("os-ken"); print("Version:", md["Version"]); print("Requires-Python:", md["Requires-Python"]); import osken, osken.cmd.manager, osken.lib.hub; print("imports OK: osken, osken.cmd.manager, osken.lib.hub")' > agents/X5-osken/evidence/version_check.txt	1
2026-12-11T16:35:58Z	docker build -t x5-osken:5.0.0 -f agents/X5-osken/Dockerfile agents/X5-osken  # rebuild con app corregida y lanzador	0
2026-12-11T16:36:46Z	docker image inspect --format '{{.Id}}' x5-osken:5.0.0	0
2026-12-11T16:38:25Z	docker run --rm x5-osken:5.0.0 python3 -c 'import platform, importlib.metadata as md; md2=md.metadata("os-ken"); import os_ken, os_ken.base.app_manager, os_ken.controller.controller, os_ken.controller.handler, os_ken.ofproto.ofproto_v1_3, os_ken.lib.hub, os_ken.lib.packet.ethernet; print("Python:", platform.python_version()); print("os-ken dist:", md2["Version"]); print("Requires-Python:", md2["Requires-Python"]); print("paquete:", os_ken.__file__); print("imports OK: os_ken.base.app_manager, controller, handler, ofproto_v1_3, lib.hub, lib.packet.ethernet")' > agents/X5-osken/evidence/version_check.txt	0
2026-12-11T16:39:12Z	docker compose -f agents/X5-osken/docker-compose.yml up -d	0
2026-12-11T16:48:29Z	docker build -t x5-osken:5.0.0 -f agents/X5-osken/Dockerfile agents/X5-osken  # rebuild con OSKenApp y ether_types de 5.0.0	0
2026-12-11T16:50:01Z	docker compose -f agents/X5-osken/docker-compose.yml up -d  # recrea con la app corregida	0
2026-12-11T16:54:16Z	docker compose -f agents/X5-osken/docker-compose.yml -f agents/X5-osken/scripts/compose.smoke-override.yml up -d  # humo aislado: 6653 host ocupado por X5-FA, se publica en 16653	0
2026-12-11T17:04:05Z	docker exec x5-osken-smoke python3 -c 'import socket; s=socket.create_connection(("127.0.0.1",6653),3); print(1); s.close()'  # puerto 6653 DENTRO del contenedor	0
2026-12-11T17:04:05Z	python3 agents/X5-osken/scripts/of_hello_probe.py 127.0.0.1 16653 > agents/X5-osken/evidence/smoke_controller.txt	0
2026-12-11T17:06:09Z	docker logs x5-osken-smoke > agents/X5-osken/evidence/controller_log.txt 2>&1	0
2026-12-11T17:06:09Z	docker compose -f agents/X5-osken/docker-compose.yml -f agents/X5-osken/scripts/compose.smoke-override.yml down	0
2026-12-11T17:13:54Z	docker build -t x5-osken:5.0.0 -f agents/X5-osken/Dockerfile agents/X5-osken  # build final (imports en dos lineas, paridad estructural)	0
2026-12-11T17:15:34Z	docker compose -f agents/X5-osken/docker-compose.yml -f agents/X5-osken/scripts/compose.smoke-override.yml up -d  # humo final con build definitivo	0
2026-12-11T17:15:39Z	python3 agents/X5-osken/scripts/of_hello_probe.py 127.0.0.1 16653 > agents/X5-osken/evidence/smoke_controller.txt	0
2026-12-11T17:17:09Z	docker logs x5-osken-smoke > agents/X5-osken/evidence/controller_log.txt 2>&1	0
2026-12-11T17:17:09Z	docker compose -f agents/X5-osken/docker-compose.yml -f agents/X5-osken/scripts/compose.smoke-override.yml down	0
2026-12-11T18:10:26Z	LISTO	0
