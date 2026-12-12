# Informe R2: Revisión de testbed y arnés de medición (X3 y X4)

## 1. Resumen

Revisión R2 (plan v2 §7) sobre los entregables X3 (testbed) y X4 (arnés de medición). Se ejecutaron las herramientas reales del protocolo (validador de directorio, pytest, validación sintética con tshark) en lugar de leer los informes. Veredicto: APROBADO CON CAMBIOS — ningún hallazgo bloqueante; los cambios/ajustes del kit de M0 están documentados en `agents/X4/evidence/kit_diff.md` y la limitación de aislamiento del hardware (2 vCPU = 1 núcleo físico) queda debidamente registrada como modo EXPLORATORY (D-006a/D-007/D-008).

## 2. Objetivo y alcance

Encargo: tareas X3 y X4 del plan v2; revisión de R2 (testbed y arnés). Reproducir, no confiar: validador de directorio, pytest del arnés, validación RB-05 con tshark, bloqueo sin hw.lease, y firma de los umbrales pre-registrados. Fuera de alcance: puertas G2/G3/G6 (M0/humano) y revisión de mediciones de controladores (eso es R4).

## 3. Entradas

- `agents/X3/report.md`, `agents/X3/STATUS.json`, `agents/X3/evidence/` (umbrales, JSON de aislamiento, bitácora bootstrap).
- `agents/X4/report.md`, `agents/X4/STATUS.json`, `agents/X4/harness/`, `agents/X4/evidence/` (pytest, validación tshark, kit_diff.md).
- Hashes declarados en `inputs.json` con sha256 real de cada archivo ajeno.

## 4. Método

1. `python3 -I shared/tools/validate_agent_dir.py agents/X3` y `agents/X4` → OK.
2. `cd agents/X4/harness && /opt/arnes-venv/bin/python -m pytest tests/ -v` → 12 passed.
3. Verificación real del bloqueo sin hw.lease (`run_one` sin lease → RuntimeError).
4. Comparación sha256 de umbrales pre-registrados vs archivos firmados.
5. Lectura de `pairing.py` y `orchestrator.py` para confirmar que el arnés no pre-calcula latencias.

## 5. Resultados

- X3 y X4: validador OK, manifiestos coherentes, report.md con 10 secciones.
- pytest: 12 passed, 0 fallidos.
- RB-05: PASS, mediana |error| = 0,541 ms, 50/50 pares.
- Ninguna métrica de latencia pre-calculada en el arnés; todos los descartes documentados con motivo.

## 6. Evidencia

| Ruta | Qué demuestra |
| --- | --- |
| `agents/X3/evidence/isolation_quota_threshold.md` + `.sha256` | Umbral re-pre-registrado ANTES de medir |
| `agents/X3/evidence/isolation_quota_test.json` | FAIL real (39,83 %), sin ajustar el umbral tras medir |
| `agents/X4/evidence/logs/pytest_output.txt` | 12 passed del arnés |
| `agents/X4/evidence/validation_report_client.json` | PASS RB-05 con tshark |
| `agents/X4/evidence/kit_diff.md` | 7 diffs documentados del kit de M0 |
| `agents/X4/harness/orchestrator.py` + `pairing.py` | Sin pre-cálculo de latencia; bloqueo sin lease |

## 7. Desviaciones y limitaciones

- Sin aislamiento físico válido (1 núcleo físico); ambos modos de aislamiento fallaron con umbral pre-registrado; modo EXPLORATORY.
- No se pudo verificar el modo original del plan v1 (0–1 vs 2–5) por falta de hardware con >=6 núcleos.
- Digest de imágenes oficial (RB-01 §7) pendiente humano.

## 8. Afirmaciones y referencias

Ver `claims.csv` y `references.bib`.

## 9. Estado y siguientes pasos

SUBMITTED. Pendiente de decisión M0 sobre la puerta G2 y de revisión R3 sobre equidad de X5*.

## 10. Reproducción

```bash
python3 -I shared/tools/validate_agent_dir.py agents/X3
python3 -I shared/tools/validate_agent_dir.py agents/X4
cd agents/X4/harness && /opt/arnes-venv/bin/python -m pytest tests/ -v
sha256sum agents/X3/evidence/isolation_quota_threshold.md
```
