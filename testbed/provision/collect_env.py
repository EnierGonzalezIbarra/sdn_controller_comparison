#!/usr/bin/env python3
"""collect_env.py — Caracterización del testbed y huella del entorno (X3, tarea 1).

Genera env.json con CPU, RAM, kernel, OVS, docker, gobernador, swap y temperatura, y calcula
el env_fingerprint (sha256 del JSON canónico) que el arnés copia en runs.csv. El plan v1 exige
guardar env.json ANTES y DESPUÉS de cada corrida (X6, tarea 2).

Uso:
    python3 collect_env.py --out env.json              # corrida
    python3 collect_env.py --out env.json --print-fp   # solo imprime el fingerprint
"""
import argparse, hashlib, json, platform, re, shutil, subprocess, sys, time
from pathlib import Path

def _run(cmd: str) -> str:
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception as e:                       # herramienta ausente no debe tumbar la caracterización
        return f"NO_VERIFICADO ({e.__class__.__name__})"

def collect() -> dict:
    env = {
        "schema": "env/1.0",
        "collected_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "hostname": platform.node(),
        "kernel": platform.release(),
        "os_release": _run("grep PRETTY_NAME /etc/os-release | cut -d'\"' -f2"),
        "cpu_model": _run("lscpu | grep 'Model name' | sed 's/.*: *//'"),
        "cpu_cores_logical": _run("nproc"),
        "cpu_sockets": _run("lscpu | grep 'Socket(s):' | awk '{print $2}'"),
        "lscpu": _run("lscpu"),
        "mem_total_mb": _run("awk '/MemTotal/ {print int($2/1024)}' /proc/meminfo"),
        "governor": _run("cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null"),
        "swap_on": _run("awk '/SwapTotal/ {print ($2>0)?1:0}' /proc/meminfo") not in ("0", ""),
        "ovs_version": _run("ovs-vsctl --version 2>/dev/null | head -1"),
        "ofctl_version": _run("ovs-ofctl --version 2>/dev/null | head -1"),
        "mininet_version": _run("mn --version 2>/dev/null"),
        "tshark_version": _run("tshark --version 2>/dev/null | head -1"),
        "docker_version": _run("docker --version 2>/dev/null"),
        "docker_images": _run("docker images --digests --format '{{.Repository}}:{{.Tag}} {{.Digest}}' 2>/dev/null"),
        "kernel_cmdline": _run("cat /proc/cmdline"),
        "temperature_c": _temp(),
        "load_avg_1m": _run("cut -d' ' -f1 /proc/loadavg"),
    }
    return env

def _temp() -> str:
    for pat in ("/sys/class/thermal/thermal_zone*/temp", "/sys/class/hwmon/hwmon*/temp1_input"):
        for p in sorted(Path("/").glob(pat.lstrip("/"))):
            try:
                return str(int(p.read_text().strip()) / 1000.0)
            except Exception:
                pass
    return _run("sensors 2>/dev/null | grep 'Tctl' | awk '{print $2}'") or "NO_VERIFICADO"

# Campos inmutables del protocolo: el fingerprint debe detectar cambios de versión/digest,
# NO el reloj, la carga ni la temperatura (que cambian dentro de cualquier corrida).
IMMUTABLE_FIELDS = (
    "hostname", "kernel", "os_release", "cpu_model", "cpu_cores_logical", "cpu_sockets",
    "lscpu", "mem_total_mb", "ovs_version", "ofctl_version", "mininet_version",
    "tshark_version", "docker_version", "docker_images", "kernel_cmdline",
)


def fingerprint(env: dict) -> str:
    canon = json.dumps({k: env.get(k) for k in IMMUTABLE_FIELDS},
                       sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default="env.json", help="Ruta del env.json a escribir")
    ap.add_argument("--print-fp", action="store_true", help="Imprime el fingerprint y sale")
    args = ap.parse_args()
    env = collect()
    fp = fingerprint(env)
    env["env_fingerprint"] = fp
    if args.print_fp:
        print(fp); return 0
    Path(args.out).write_text(json.dumps(env, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    faltas = [k for k, v in env.items() if isinstance(v, str) and v.startswith("NO_VERIFICADO")]
    print(f"env.json escrito en {args.out} · env_fingerprint={fp}")
    if faltas:
        print("Campos NO_VERIFICADO (declarar en campaign_log.md, no inventar):", ", ".join(faltas))
    return 0

if __name__ == "__main__":
    sys.exit(main())
