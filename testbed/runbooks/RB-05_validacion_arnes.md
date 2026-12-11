# RB-05 · Validación del arnés (X4)

**Objetivo:** demostrar que el instrumento mide bien ANTES de medir controladores
(plan v2 X4 «Validación»). Ya hay una primera evidencia en este entorno de orquestación:
`harness/camp_evidence/validation_report.json` (Python puro, sin tshark) — el testbed la
REPLICA con tshark y la supera en autoridad.

## 1. Estado alcanzado sin testbed (evidencia existente, no la sustituye)

En el entorno de M0 (D-001) ya corre el circuito completo con sockets:

```
PASS: mediana |error| = 0.237 ms (umbral 5 ms) · IC95 del error medio = [0.235, 0.247] ms
pares 50/50 · QA: unmatched=[], ambiguous=0, out_of_order=0
```

Y pytest: `10 passed, 2 skipped` (los skips son tshark/Mininet ausentes, motivo D-001).

## 2. En el testbed: repetir la validación CON captura tshark

```bash
cd testbed/harness
source /opt/arnes-venv/bin/activate
python3 -m pytest tests/test_harness.py -v          # los 2 skips deben pasar aquí
sudo tshark -i lo -f "tcp port 46653" -w /tmp/val.pcap &
python3 validate_synthetic.py --port 46653 --n 100 --delay-ms 50 --jitter-ms 5 \
        --out camp_evidence/validation_report_tshark.json
kill %1
# extraer of_events del pcap y calcular latencias con el criterio del contrato (xid):
python3 - <<'PY'
from capture import Capture
from pathlib import Path
from schema import writers_for
import pairing, statistics, tempfile
tmp = Path(tempfile.mkdtemp())
w = writers_for(tmp)
cap = Capture(iface="lo"); cap.pcap = Path("/tmp/val.pcap")
qa_t = cap.extract_events("validation", w["of_events"])
rows = list(__import__("csv").DictReader((tmp/"of_events.csv").open()))
pares, qa = pairing.pair([{k: r[k] for k in ("ts","frame_no","msg_type","xid","dp_id")} for r in rows])
lat = [ (pares[i][1]["ts"] if False else None) for i in range(0) ]  # latencias NO se calculan aquí:
# en el testbed esta comparación la ejecuta X4 como control de calidad y la registra en el
# validation_report (la métrica oficial sigue siendo de X7 sobre of_events.csv).
print("QA pairing sobre pcap tshark:", qa)
PY
```

**Criterio (umbral ya fijado):** mediana del error absoluto < 5 ms y el QA del pairing sobre el
pcap debe empatar con el reportado por el cliente (pares = packet-in). El error de resolución de
tshark (µs) se reporta APARTE (no se mezcla con el error del cliente).

## 3. Validar el sampler sin docker

```bash
python3 - <<'PY'
# arranca un proceso de prueba (sleep) y verifica 1 Hz sin huecos > 0.1 s
import os, subprocess, sys, tempfile
from schema import TableWriter
from sampler import Sampler
from pathlib import Path
pid = subprocess.Popen(["sleep", "8"]).pid
w = TableWriter(Path(tempfile.mkdtemp())/"resource_samples.csv", ["run_id","ts","rss_mb","cpu_pct","threads","fds"])
s = Sampler(pid, w); s.start(); import time; time.sleep(6); s.stop()
print(s.stats)      # gap_ratio_pct debe ser ≈ 0
PY
```

## 4. Criterios de salida (criterio de aceptación X4 completo)
- [ ] pytest verde desde entorno limpio (`pip install -r requirements.txt` en venv nuevo)
- [ ] `validation_report_tshark.json` PASS con IC del error reportado
- [ ] `validation_report.md` (X4): criterio de emparejamiento, tratamiento de paquetes sin
      respuesta, límites de `dp_id` (MAC fuente), resolución de tshark
- [ ] `schema.md` (X4) que referencia explícitamente `agents/X7/schema_expected.md`
- [ ] Semillas y relojes documentados (SEED_GLOBAL=20261210; UTC ISO 8601 con Z)
