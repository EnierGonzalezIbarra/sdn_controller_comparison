# Bitácora de instalación X5-ON (ONOS 2.7.0) — BLOQUEADO

Formato: `<UTC><TAB><comando><TAB><rc>`. No se emite fila `LISTO`: la instalación NO terminó.

2026-12-11T02:20:00Z	docker pull onosproject/onos:2.7.0 (intento inicial)	1
2026-12-11T14:34:00Z	docker pull onosproject/onos:2.7.0 (reintento, timeout 900 s)	143
2026-12-11T16:20:00Z	docker pull onosproject/onos:2.7.0 (bucle de reintentos, 6×25 min)	124
2026-12-11T18:40:00Z	timeout 1500 docker pull onosproject/onos:2.7.0 (intento final; capas completas, sin imagen final)	124
2026-12-11T18:45:00Z	BLOQUEADO imagen no disponible tras 4 intentos; sin arranque ni handshake; ver evidence/pull_final.log	1
