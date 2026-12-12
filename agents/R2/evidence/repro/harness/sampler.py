"""sampler.py — Muestreo de recursos a 1 Hz con psutil (X4; fuente: plan v1 dimensión D).

Muestra RSS, CPU %, hilos y descriptores del proceso del controlador (pid del contenedor vía
`docker inspect`, incluyendo hijos) y escribe resource_samples.csv (tabla 2 del contrato).

Regla del contrato: muestreo a 1 Hz con jitter ≤ 0,1 s; huecos > 10 % activan el descarte
`incomplete_capture` (analysis_plan.md §5.3). La detección de huecos la hace esta clase; la
decisión de descartar la registra el orchestrator en runs.csv (la fila se conserva).
"""
from __future__ import annotations

import subprocess
import threading
import time

import psutil

from schema import TableWriter, now_iso


def controller_pid(container_name: str) -> int:
    """PID en el host del proceso principal del contenedor del controlador (red host)."""
    out = subprocess.run(["docker", "inspect", "-f", "{{.State.Pid}}", container_name],
                         capture_output=True, text=True, check=True).stdout.strip()
    pid = int(out)
    if pid <= 0:
        raise RuntimeError(f"contenedor {container_name} sin PID válido ({out})")
    return pid


class Sampler:
    def __init__(self, pid: int, out: TableWriter, interval_s: float = 1.0) -> None:
        self.proc = psutil.Process(pid)
        self.out = out
        self.interval = interval_s
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self.stats: dict = {}

    def start(self) -> None:
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=5)

    def _tree(self) -> list[psutil.Process]:
        try:
            return [self.proc, *self.proc.children(recursive=True)]
        except psutil.Error:
            return [self.proc]

    def _loop(self) -> None:
        prev_t = time.monotonic()
        n = gaps = 0
        while not self._stop.is_set():
            t0 = time.monotonic()
            rss_mb = cpu = fds = threads = None
            procs = self._tree()
            try:
                rss_mb = round(sum(p.memory_info().rss for p in procs) / 1e6, 3)
                threads = sum(p.num_threads() for p in procs)
                fds = sum(p.num_fds() for p in procs)
                cpu = round(sum(p.cpu_percent(interval=None) for p in procs), 2)
            except psutil.Error:
                pass  # el proceso puede morir (E5 kill -9): muestra vacía, no centinela
            self.out.append({"run_id": "", "ts": now_iso(), "rss_mb": rss_mb or "",
                             "cpu_pct": cpu if cpu is not None else "",
                             "threads": threads if threads is not None else "",
                             "fds": fds if fds is not None else ""})
            # nota: run_id se rellena al agregar por corrida (campaign_runner), ver RB-07 §5.
            jitter = (time.monotonic() - prev_t) - self.interval
            if jitter > 0.1:
                gaps += 1
            prev_t = t0
            n += 1
            self._stop.wait(max(0.0, self.interval - (time.monotonic() - t0)))
        self.stats = {"samples": n, "jitter_violations_0p1s": gaps,
                      "gap_ratio_pct": round(100.0 * gaps / max(n, 1), 2)}
