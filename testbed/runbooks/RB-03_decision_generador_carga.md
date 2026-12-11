# RB-03 · Decisión del generador de carga OpenFlow 1.3 (X3, tareas 6–7)

**Objetivo:** elegir con evidencia qué genera la carga (criterio de aceptación X3) y validar el
elegido contra tshark. El plan v1 adopta **ping e iperf sobre Mininet como línea base** (enfoque
de Chakkour et al., arXiv:2609.35585) y deja el generador OpenFlow 1.3 dedicado como complemento.

## 1. Criterios de evaluación (escritos antes de evaluar)

| Criterio | Peso |
| --- | --- |
| Soporte real de packet-in OpenFlow 1.3 (no solo 1.0) | decisivo |
| Licencia libre y reproducible (versiones fijables) | bloqueante |
| Mantenimiento vivo en 2026 | importante |
| Límite de switches/paquetes de la edición libre | importante |
| Instrumento medible de forma independiente (tshark lo valida) | decisivo |

## 2. Candidatos a evaluar (X3 debe documentar cada uno, incluso el descartado)

1. **Ping/iperf sobre Mininet** (línea base del plan v1) — la función `e2` del arnés ya la
   implementa (modos `latency` y `saturation`).
2. **CBench** — solo OF 1.0 según Zhu et al. (ACM CSUR 2020); descartarlo con evidencia si el
   fork usado no soporta 1.3.
3. **HCprobe / OFCProbe / OFNet / PktBlaster** — verificar soporte OF 1.3, licencia y si el
   proyecto sigue vivo; cada verificación con URL y fecha.
4. **Switch sintético del kit** (`harness/synthetic_switch.py`) — genera PACKET_IN OF 1.3 reales
   con xid único y ritmo controlado; es parte del arnés y sirve como generador de carga de
   control-plane reproducible sin dependencias externas.

## 3. Validación cruzada contra tshark (obligatoria)

Para el generador elegido, correr 3 configuraciones de retardo conocido contra
`harness/synthetic_controller.py` y comparar:

```bash
cd testbed/harness
sudo tshark -i lo -f "tcp port 46653" -w /tmp/valid.pcap &   # captura del canal
python3 validate_synthetic.py --port 46653 --n 200 --delay-ms 20 --out v20.json
python3 validate_synthetic.py --port 46653 --n 200 --delay-ms 100 --out v100.json
kill %1
python3 - <<'PY'          # comparar lo medido por el generador vs lo que mide tshark
import csv, subprocess
# extraer latencias de /tmp/valid.pcap con el mismo criterio del contrato (xid)
# — debe coincidir con v20.json/v100.json dentro del error reportado
PY
```

Aceptación: lo que mide el generador y lo que mide tshark difieren **< 1 %** en la mediana
(umbral propuesto por M0; X3 puede proponer otro JUSTIFICADO antes de medir).

## 4. Salida
`decision_record_loadgen.md` (X3): candidatos, tabla de criterios, elección, validación §3,
y qué escenarios usan cada herramienta. Lo revisa R2.
