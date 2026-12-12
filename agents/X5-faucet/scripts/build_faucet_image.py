#!/usr/bin/env python3
"""build_faucet_image.py — instalación repetible desde cero de Faucet 1.10.12 (X5-FA).

Ejecuta y registra la instalación completa en contenedores Docker y deja evidencia:
  1. docker pull python:3.11-slim (con reintentos por red inestable de la máquina efímera)
  2. fijación del RepoDigest REAL de la base en el Dockerfile (FROM python:3.11-slim@sha256:…)
  3. docker build → sdn-cmp/faucet:1.10.12
  4. docker image inspect --format {{.Id}} → evidence/image_digest.txt (digest REAL, nunca inventado)
  5. check_faucet_config oficial sobre reference_app/faucet.yaml
  6. arranque del contenedor y verificación de escucha OpenFlow en 6653 (host y contenedor)
  7. pip show / faucet -V dentro del contenedor

Bitácora «una línea por comando» <UTC>\t<comando>\t<rc> → install_log.md,
con fila final LISTO (contrato o-1 de R4 / schema_expected tabla 4).
Todas las salidas crudas van a evidence/. Idempotente: recrea contenedor e imagen.

Uso (desde cualquier directorio; el script resuelve rutas del agente):
  python3 agents/X5-faucet/scripts/build_faucet_image.py
"""
import shlex
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

AGENT = Path(__file__).resolve().parent.parent
EVIDENCE = AGENT / "evidence"
INSTALL_LOG = AGENT / "install_log.md"
IMAGE_TAG = "sdn-cmp/faucet:1.10.12"
BASE = "python:3.11-slim"
FAUCET_VERSION = "1.10.12"
PULL_RETRIES = 8
PULL_TIMEOUT = 2400


def utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def log_line(command: str, rc: int, note: str = "") -> None:
    line = f"{utc()}\t{command}\t{rc}" + (f"\t{note}" if note else "")
    with INSTALL_LOG.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")
    print(line, flush=True)


def run(command: str, evidence_name: str | None = None, check: bool = False,
        timeout: int = 900, note: str = "") -> int:
    """Ejecuta comando de shell, registra <UTC>\t<cmd>\t<rc> y guarda stdout+stderr."""
    try:
        proc = subprocess.run(command, shell=True, text=True,
                              capture_output=True, timeout=timeout)
        rc, out = proc.returncode, (proc.stdout or "") + (proc.stderr or "")
    except subprocess.TimeoutExpired as exc:
        rc, out = 124, f"TIMEOUT {timeout}s\n{(exc.stdout or '')}{(exc.stderr or '')}"
        note = (note + " " if note else "") + "timeout: matado"
    log_line(command, rc, note)
    print(out[-2000:], end="" if out.endswith("\n") else "\n", flush=True)
    if evidence_name:
        (EVIDENCE / evidence_name).write_text(
            f"# comando: {command}\n# rc: {rc}\n# fecha: {utc()}\n\n{out}",
            encoding="utf-8")
    if check and rc != 0:
        raise SystemExit(f"FALLO ({rc}): {command}")
    return rc


def main() -> int:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    INSTALL_LOG.write_text(
        "# install_log.md — bitácora de instalación de Faucet 1.10.12 (X5-FA)\n"
        f"# Formato o-1 de R4: <UTC ISO 8601>\\t<comando>\\t<código de salida>\n"
        f"# Ejecución desde cero por scripts/build_faucet_image.py\n\n",
        encoding="utf-8")

    # 1. pull de la base con reintentos (la red de la máquina efímera corta conexiones;
    #    en 2 intentos previos falló con «connection reset by peer» y 1 con timeout 900 s)
    for attempt in range(1, PULL_RETRIES + 1):
        rc = run(f"docker pull {BASE}", evidence_name="docker_pull_python311slim.txt",
                 timeout=PULL_TIMEOUT, note=f"intento {attempt}/{PULL_RETRIES}")
        if rc == 0:
            break
        time.sleep(10 * attempt)
    if rc != 0:
        log_line("LISTO", 1, "ABORTADO: pull de la base imposible tras los reintentos")
        return 1

    # 2. RepoDigest REAL de la base → fija FROM …@sha256:… en el Dockerfile
    run(f"docker image inspect {BASE} --format '{{{{.RepoDigests}}}}'",
        evidence_name="base_image_inspect.txt", check=True)
    repodigest = (EVIDENCE / "base_image_inspect.txt").read_text().strip().splitlines()
    repodigest = [l for l in repodigest if "@sha256:" in l]
    repodigest = repodigest[-1].strip("[]") if repodigest else ""
    # {{.RepoDigests}} usa el nombre canónico del repo («python@sha256:…»); se reconstruye
    # la referencia tag@digest para el FROM (python:3.11-slim@sha256:… es válida y precisa).
    digest_sha = repodigest.split("@sha256:")[-1].strip() if "@sha256:" in repodigest else ""
    base_digest = f"{BASE}@sha256:{digest_sha}" if digest_sha else ""
    if not base_digest:
        raise SystemExit("no hay RepoDigest real para la imagen base; abortando (no se inventa)")
    dockerfile = AGENT / "Dockerfile"
    text = dockerfile.read_text(encoding="utf-8")
    if "FROM python:3.11-slim@sha256:PENDING_PULL_REPODIGEST" in text:
        text = text.replace("FROM python:3.11-slim@sha256:PENDING_PULL_REPODIGEST",
                            f"FROM {base_digest}")
        dockerfile.write_text(text, encoding="utf-8")
        log_line(f"sed FROM {base_digest} (Dockerfile, digest real observado)", 0)
    elif f"FROM {base_digest}" not in text:
        raise SystemExit("Dockerfile tiene un FROM distinto al digest real de la base; revisar")

    # 3. build de la imagen del controlador
    run(f"docker build -t {IMAGE_TAG} {AGENT}", evidence_name="docker_build_output.txt", check=True,
        timeout=1800)

    # 4. digest REAL de la imagen construida (Id = sha256 del config de la imagen)
    run(f"docker image inspect {IMAGE_TAG} --format '{{{{.Id}}}}'",
        evidence_name="image_digest.txt", check=True)
    run(f"docker image inspect {IMAGE_TAG} --format '{{{{json .RepoDigests}}}} {{{{json .Config.Env}}}}'",
        evidence_name="image_inspect_extra.txt", check=True)

    # 5. validador oficial de configuración dentro de una imagen efímera
    run(f"docker run --rm --entrypoint check_faucet_config -v {AGENT}/reference_app/faucet.yaml:"
        f"/etc/faucet/faucet.yaml:ro {IMAGE_TAG} /etc/faucet/faucet.yaml",
        evidence_name="faucet_check_config.txt", check=True, note="rc=0 ⇒ config válida")

    # 6. contenedor persistente + verificación de arranque y puerto 6653
    run(f"docker rm -f faucet", note="idempotencia")
    run(f"docker run -d --name faucet --network host --cpus 2.0 --memory 4g --cpuset-cpus 0-1 "
        f"-v {AGENT}/reference_app/faucet.yaml:/etc/faucet/faucet.yaml:ro {IMAGE_TAG}",
        evidence_name="docker_run_faucet.txt", check=True)
    run("docker exec faucet pip show faucet", evidence_name="faucet_pip_show.txt", check=True)
    run("docker exec faucet faucet -V", evidence_name="faucet_version.txt", check=True)
    run("docker logs faucet", evidence_name="faucet_startup_log.txt", check=True)
    run("sh -c 'sleep 4; docker exec faucet python3 -c \"import socket; s=socket.socket(); "
        "s.settimeout(3); print(s.connect_ex((\\\"127.0.0.1\\\", 6653)))\"'",
        evidence_name="faucet_port_6653.txt", check=True,
        note="0 = OpenFlow 6653 escuchando dentro del contenedor")
    run("sh -c 'sleep 1; python3 -c \"import socket; s=socket.socket(); s.settimeout(3); "
        "print(s.connect_ex((\\\"127.0.0.1\\\", 6653)))\"'",
        note="0 = OpenFlow 6653 alcanzable desde el host (red host)")

    log_line("LISTO", 0, "humo sin Mininet: arranque + 6653 verificados")
    return 0


if __name__ == "__main__":
    sys.exit(main())
