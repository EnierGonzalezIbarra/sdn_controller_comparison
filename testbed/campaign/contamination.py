"""contamination.py — Monitor de contaminación (X6, tarea 3 del plan v2 §3).

Muestrea a 1 Hz durante la corrida: carga ajena por núcleo (> 5 % de CPU promedio en núcleos
asignados = motivo `foreign_load`, analysis_plan §5.2), temperatura con throttling, y deriva
de reloj (NTP). Escribe contamination_log.csv (una fila por corrida y muestra) y devuelve el
peor hallazgo para runs.csv.

Nota: el descarte por contaminación se registra CON la fila conservada (nunca se borra nada).
"""
from __future__ import annotations

import csv
import threading
import time
from pathlib import Path

import psutil

FOREIGN_LOAD_THRESHOLD_PCT = 5.0          # escrito antes de la campaña (§5.2)
CORES_CONTROLLER = range(0, 2)            # núcleos 0–1
CORES_DATAPATH = range(2, 6)              # núcleos 2–5


class ContaminationMonitor:
    def __init__(self, out_csv: Path, run_id: str) -> None:
        self.out = out_csv
        self.run_id = run_id
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self.worst_foreign_pct = 0.0
        self.throttling_seen = False
        self.n_samples = 0
        self.clock_offset_ms: float | None = None

    def start(self) -> None:
        out = self.out
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(["run_id", "ts", "foreign_cpu_pct_max", "temp_c", "note"])
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self) -> dict:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=5)
        verdict = ""
        if self.worst_foreign_pct >= FOREIGN_LOAD_THRESHOLD_PCT:
            verdict = "foreign_load"                # motivo cerrado §5.2
        elif self.throttling_seen:
            verdict = "throttling"                  # motivo cerrado §5.1
        return {"worst_foreign_pct": round(self.worst_foreign_pct, 2),
                "throttling_seen": self.throttling_seen, "samples": self.n_samples,
                "verdict": verdict, "clock_offset_ms": self.clock_offset_ms}

    def _loop(self) -> None:
        psutil.cpu_percent(percpu=True)             # primera lectura: base
        while not self._stop.is_set():
            t0 = time.monotonic()
            percpu = psutil.cpu_percent(percpu=True)
            foreign = max(percpu[c] for c in (*CORES_CONTROLLER, *CORES_DATAPATH)
                          if c < len(percpu))
            self.worst_foreign_pct = max(self.worst_foreign_pct, foreign)
            temp = self._temp()
            if temp and temp > 95.0:                # umbral de throttling típico AMD/Intel
                self.throttling_seen = True
            self.n_samples += 1
            with self.out.open("a", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow([self.run_id, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                        round(foreign, 2), temp, ""])
            self._stop.wait(max(0.0, 1.0 - (time.monotonic() - t0)))
        self.clock_offset_ms = self._clock_offset()

    @staticmethod
    def _temp() -> float | None:
        for p in sorted(Path("/sys/class/thermal").glob("thermal_zone*/temp")):
            try:
                return int(p.read_text().strip()) / 1000.0
            except Exception:
                pass
        return None

    @staticmethod
    def _clock_offset() -> float | None:
        try:
            out = subprocess_run(["chronyc", "tracking"])
            for line in out.splitlines():
                if line.startswith("System time"):
                    val = line.split(":")[1].strip().split()[0]
                    return float(val) * 1000.0
        except Exception:
            return None
        return None


def subprocess_run(cmd: list[str]) -> str:
    import subprocess
    return subprocess.run(cmd, capture_output=True, text=True, timeout=10).stdout
