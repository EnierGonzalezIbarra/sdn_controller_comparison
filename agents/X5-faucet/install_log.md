# install_log.md — bitácora de instalación de Faucet 1.10.12 (X5-FA)
# Formato o-1 de R4: <UTC ISO 8601>\t<comando>\t<código de salida>
# Ejecución desde cero por scripts/build_faucet_image.py

2026-12-11T16:23:07Z	docker pull python:3.11-slim	0	intento 1/8
2026-12-11T16:23:07Z	docker image inspect python:3.11-slim --format '{{.RepoDigests}}'	0
2026-12-11T16:24:13Z	docker build -t sdn-cmp/faucet:1.10.12 /home/gonzalezibarraenier/sdn_controller_comparison/agents/X5-faucet	0
2026-12-11T16:24:13Z	docker image inspect sdn-cmp/faucet:1.10.12 --format '{{.Id}}'	0
2026-12-11T16:24:13Z	docker image inspect sdn-cmp/faucet:1.10.12 --format '{{json .RepoDigests}} {{json .Config.Env}}'	0
2026-12-11T16:24:17Z	docker run --rm --entrypoint check_faucet_config -v /home/gonzalezibarraenier/sdn_controller_comparison/agents/X5-faucet/reference_app/faucet.yaml:/etc/faucet/faucet.yaml:ro sdn-cmp/faucet:1.10.12 /etc/faucet/faucet.yaml	0	rc=0 ⇒ config válida
2026-12-11T16:24:17Z	docker rm -f faucet	0	idempotencia
2026-12-11T16:24:17Z	docker run -d --name faucet --network host --cpus 2.0 --memory 4g --cpuset-cpus 0-1 -v /home/gonzalezibarraenier/sdn_controller_comparison/agents/X5-faucet/reference_app/faucet.yaml:/etc/faucet/faucet.yaml:ro sdn-cmp/faucet:1.10.12	0
2026-12-11T16:24:18Z	docker exec faucet pip show faucet	0
2026-12-11T16:24:19Z	docker exec faucet faucet -V	0
2026-12-11T16:24:19Z	docker logs faucet	0
2026-12-11T16:24:23Z	sh -c 'sleep 4; docker exec faucet python3 -c "import socket; s=socket.socket(); s.settimeout(3); print(s.connect_ex((\"127.0.0.1\", 6653)))"'	0	0 = OpenFlow 6653 escuchando dentro del contenedor
2026-12-11T16:24:24Z	sh -c 'sleep 1; python3 -c "import socket; s=socket.socket(); s.settimeout(3); print(s.connect_ex((\"127.0.0.1\", 6653)))"'	0	0 = OpenFlow 6653 alcanzable desde el host (red host)
2026-12-11T16:24:24Z	LISTO	0	humo sin Mininet: arranque + 6653 verificados
