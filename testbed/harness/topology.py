"""topology.py — Wrapper de Mininet para el plano de datos (X4).

Lanza `mn` como subproceso (los switches OVSK con protocols=OpenFlow13 apuntan al controlador
remoto en 127.0.0.1:6653, según plan v1) y ejecuta comandos por host vía el CLI interactivo.
Los núcleos 2–5 se fijan con taskset externo (RB-01 §6) — aquí no se re-aplica.
"""
from __future__ import annotations

import shlex
import subprocess
import time


class Mininet:
    def __init__(self, controller_ip: str = "127.0.0.1", port: int = 6653,
                 n_switches: int = 1, hosts_per_switch: int = 1) -> None:
        topo = f"linear,{n_switches},{hosts_per_switch}"
        self.p = subprocess.Popen(
            ["mn", f"--controller=remote,ip={controller_ip},port={port}",
             "--switch", "ovsk,protocols=OpenFlow13", "--topo", topo],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, bufsize=1)

    def cmd(self, node: str, command: str, timeout: float = 60.0) -> str:
        """Ejecuta un comando en el nodo del CLI de Mininet y devuelve la salida."""
        self.p.stdin.write(f"{node} {command}\n")
        self.p.stdin.flush()
        # El CLI imprime un prompt 'mininet>' al terminar; se lee hasta verlo.
        buf: list[str] = []
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            line = self.p.stdout.readline()
            if not line:
                break
            if line.startswith("mininet>"):
                break
            buf.append(line)
        else:
            raise TimeoutError(f"mininet no respondió a: {node} {command}")
        return "".join(buf)

    def cmd_all(self, node: str, command: str, timeout: float = 60.0) -> str:
        return self.cmd(node, command, timeout)

    def ping_all(self) -> str:
        return self.cmd(" ", "pingall")

    def close(self) -> None:
        try:
            self.p.stdin.write("exit\n")
            self.p.stdin.flush()
            self.p.wait(timeout=30)
        except Exception:
            self.p.kill()

    # ---------------------------------------------------------------- eventos de red (E4/E5)
    def link_down(self, switch: str, port: int) -> str:
        return self.cmd(switch, f"sh ip link set {switch}-eth{port} down")

    def link_up(self, switch: str, port: int) -> str:
        return self.cmd(switch, f"sh ip link set {switch}-eth{port} up")

    def ofctl(self, switch: str, args: str) -> str:
        return self.cmd(switch, f"sh ovs-ofctl -O OpenFlow13 {shlex.quote(args)} {switch}")


def wait_for_controller(port: int = 6653, host: str = "127.0.0.1",
                        timeout_s: float = 60.0) -> float:
    """Segundos hasta que el puerto OpenFlow acepta conexiones (insumo de E0 «tiempo hasta listo»).

    Devuelve el tiempo transcurrido; TimeoutError si no llega. El criterio COMPLETO de «listo»
    de E0 exige además FEATURES_REPLY capturado por tshark (scenarios.py e0).
    """
    import socket
    t0 = time.monotonic()
    while True:
        if time.monotonic() - t0 > timeout_s:
            raise TimeoutError(f"controlador no aceptó conexión en {host}:{port} en {timeout_s} s")
        try:
            with socket.create_connection((host, port), timeout=1.0):
                return time.monotonic() - t0
        except OSError:
            time.sleep(0.1)
