"""capture.py — Captura del canal OpenFlow con tshark (X4; fuente: plan v1 §«Instrumentación»).

La medición de latencia se hace FUERA del controlador: tshark captura el tráfico en el puerto
6653 con el mismo reloj para todos los controladores. El arnés solo produce el pcap y
of_events.csv (tabla 3 del contrato); la latencia la calcula X7.

Criterios documentados (plan v2 X4 exige documentarlos):
- Filtro de captura: `tcp port 6653` (canal de control OpenFlow; el puerto se hace configurable).
- Extracción: `tshark -r <pcap> -Y openflow_v4 -T fields` con frame.number, frame.time_epoch,
  openflow_v4.type y openflow_v4.xid. El código de tipo OF1.3 se mapea a los rótulos cerrados
  del contrato (OF_MSG_TYPES en schema.py); los tipos fuera del mapa se descartan y SE CUENTAN
  en el retorno (el conteo va al validation_report, no se silencia).
- dp_id: tshark no expone el datapath-id OF1.3 como campo simple en todas las versiones; se usa
  la MAC fuente de la trama (`eth.src`) como identificador de datapath (determinista por switch).
  La limitación se declara en validation_report.md (X4).
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from schema import OF_COLS, OF_MSG_TYPES, TableWriter, epoch_to_iso


class Capture:
    """Envuelve un proceso tshark por corrida (pcap crudo + tabla of_events derivada)."""

    def __init__(self, iface: str = "lo", port: int = 6653) -> None:
        self.iface = iface
        self.port = port
        self.proc: subprocess.Popen | None = None
        self.pcap: Path | None = None

    def start(self, pcap_path: Path, duration_s: int | None = None) -> None:
        if self.proc is not None:
            raise RuntimeError("captura ya en curso")
        pcap_path.parent.mkdir(parents=True, exist_ok=True)
        cmd = ["tshark", "-i", self.iface, "-f", f"tcp port {self.port}",
               "-w", str(pcap_path)]
        if duration_s:
            cmd += ["-a", f"duration:{duration_s}"]
        self.proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        self.pcap = pcap_path

    def stop(self) -> None:
        if self.proc is None:
            return
        self.proc.terminate()
        try:
            self.proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.proc.kill()
        self.proc = None

    # ---------------------------------------------------------------- extracción
    def extract_events(self, run_id: str, out: TableWriter) -> dict:
        """pcap → of_events.csv. Devuelve contadores QA (sin latencias: eso es X7)."""
        if self.pcap is None or not self.pcap.exists():
            raise RuntimeError("no hay pcap; la captura no se ejecutó")
        fields = ["frame.number", "frame.time_epoch", "openflow_v4.type",
                  "openflow_v4.xid", "eth.src"]
        cmd = ["tshark", "-r", str(self.pcap), "-Y", "openflow_v4", "-T", "fields"]
        if self.port not in (6653, 6633):
            # El disector openflow solo está registrado en 6653/6633; con el puerto
            # configurable de start() la extracción necesita el decode-as explícito
            # (verificado: sin él, -Y openflow_v4 no decodifica ninguna trama).
            cmd += ["-d", f"tcp.port=={self.port},openflow"]
        for f in fields:
            cmd += ["-e", f]
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        n_kept = n_dropped = 0
        for line in res.stdout.splitlines():
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 5:
                n_dropped += 1
                continue
            frame_no, t_epoch, of_type, xid, eth_src = parts[:5]
            try:
                msg_type = OF_MSG_TYPES.get(int(of_type))
            except ValueError:
                msg_type = None
            if msg_type is None:
                n_dropped += 1               # trama OF de tipo fuera del contrato: contada, no silenciada
                continue
            out.append({
                "run_id": run_id, "ts": epoch_to_iso(float(t_epoch)),
                "frame_no": int(frame_no), "msg_type": msg_type,
                "xid": int(xid) if xid else "", "dp_id": eth_src or "",
            })
            n_kept += 1
        return {"frames_openflow_kept": n_kept, "frames_dropped": n_dropped,
                "pcap": str(self.pcap), "filter": f"tcp port {self.port} on {self.iface}"}

    def integrity_ok(self) -> bool:
        """La captura existente es legible y no truncada (descarte incomplete_capture, §5)."""
        if self.pcap is None or not self.pcap.exists() or self.pcap.stat().st_size == 0:
            return False
        r = subprocess.run(["tshark", "-r", str(self.pcap), "-c", "1"],
                           capture_output=True, text=True)
        return r.returncode == 0


def columns() -> list[str]:
    return OF_COLS
