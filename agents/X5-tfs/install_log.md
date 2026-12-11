2026-12-11T02:16:23Z	uname -a	0
2026-12-11T02:16:24Z	cat /etc/os-release	0
2026-12-11T02:16:27Z	nproc	0
2026-12-11T02:16:31Z	lscpu	0
2026-12-11T02:16:34Z	free -h	0
2026-12-11T02:16:37Z	df -h /	0
2026-12-11T02:16:41Z	ps -p 1 -o pid,comm,args=	0
2026-12-11T02:16:44Z	systemctl is-system-running	1
2026-12-11T02:16:47Z	ls -ld /run/systemd/system	2
2026-12-11T02:16:52Z	ls -l /dev/kvm	2
2026-12-11T02:16:56Z	command -v snap	1
2026-12-11T02:16:59Z	snap version	127
2026-12-11T02:17:02Z	command -v kubectl	0
2026-12-11T02:17:05Z	python3 --version	0
2026-12-11T02:17:08Z	sudo -n snap install microk8s --classic --channel=1.29/stable	1
2026-12-11T02:17:12Z	sudo -n env DEBIAN_FRONTEND=noninteractive apt-get update -qq	0
2026-12-11T02:17:20Z	sudo -n env DEBIAN_FRONTEND=noninteractive apt-get install -y snapd	0
2026-12-11T02:17:36Z	dpkg-query -W -f=\${Version} snapd	0
2026-12-11T02:17:38Z	sudo -n systemctl start snapd	1
2026-12-11T02:17:42Z	sudo -n service snapd start	1
2026-12-11T02:17:45Z	snap version	0
2026-12-11T02:18:12Z	sudo -n snap install microk8s --classic --channel=1.29/stable	1
2026-12-11T02:18:14Z	snap list microk8s	1
2026-12-11T02:20:16Z	command -v microk8s	1
2026-12-11T02:20:18Z	microk8s version	127
2026-12-11T02:20:21Z	microk8s status --wait-ready	127
2026-12-11T14:34:58Z	uname -a	0
2026-12-11T14:35:00Z	ps -p 1 -o pid,comm,args=	0
2026-12-11T14:35:02Z	systemctl is-system-running	1
2026-12-11T14:35:05Z	ls -l /dev/kvm	2
2026-12-11T14:35:07Z	command -v snap	1
2026-12-11T14:35:10Z	ls -l /run/snapd.socket	2
2026-12-11T14:35:12Z	nproc && free -h | head -2 && df -h / | tail -1	0
2026-12-11T14:35:15Z	sudo -n env DEBIAN_FRONTEND=noninteractive apt-get update -qq	0
2026-12-11T14:35:25Z	sudo -n env DEBIAN_FRONTEND=noninteractive apt-get install -y snapd	0
2026-12-11T14:35:37Z	dpkg-query -W -f=${Version} snapd	2
2026-12-11T14:35:38Z	ls -l /usr/lib/snapd/snapd	0
2026-12-11T14:35:41Z	sudo -n sh -c 'setsid nohup /usr/lib/snapd/snapd > /home/gonzalezibarraenier/sdn_controller_comparison/agents/X5-tfs/evidence/logs/attempt2/snapd_daemon_live.txt 2>&1 &'	0
2026-12-11T14:35:44Z	espera activa del socket /run/snapd.socket tras arranque manual de snapd (45 s máx.) → PRESENTE a los 2 s (el script etiquetó rc=1=PRESENTE; re-etiquetado rc=0, ver evidence/logs/attempt2/a2_snapd_socket_wait.txt)	0
2026-12-11T14:35:44Z	snap version	0
2026-12-11T14:35:47Z	timeout 480 sudo -n snap install microk8s --classic --channel=1.29/stable	1
2026-12-11T14:39:52Z	BLOQUEADO	snap install microk8s falló con snapd manual (rc=1; ver evidence/logs/attempt2/a2_snap_install_mk8s.txt)
2026-12-11T14:51:49Z	pgrep -x snapd (sin demonio snapd residual; el -af previo se capturó a sí mismo y se reemplaza)	1
2026-12-11T14:51:49Z	ls -l /run/snapd.socket (socket desaparecido al autoapagarse snapd)	2
2026-12-11T14:51:49Z	BLOQUEADO	causa exacta: sin systemd (PID 1 = bash, Cloud Shell efímera, D-010) snapd 2.78+ubuntu24.04 arrancado a mano SÍ crea /run/snapd.socket (2 s), acepta la petición «snap install microk8s --classic --channel=1.29/stable» (api_snaps.go: Installing snap "microk8s"), entra en standby («standby conditions met», espera de 5 s) y se AUTOAPAGA (overlord.go: Released state lock file, 14:35:52Z) asumiendo la reactivación por socket de systemd, que no existe; el socket desaparece con el cambio 2 en curso y el cliente muere con rc=1 («cannot communicate with server: Get "http://localhost/v2/changes/2": dial unix /run/snapd.socket: connect: no such file or directory»). MicroK8s 1.29/stable no llega a instalarse. Agravantes del host: 2 vCPU y 7.8 GB RAM por debajo del mínimo oficial TFS (4 núcleos / 8 GB / 60 GB, guía Deployment Guide §1.1.1) y sin /dev/kvm para crear la VM de RB-04. Evidencia: evidence/logs/attempt2/
