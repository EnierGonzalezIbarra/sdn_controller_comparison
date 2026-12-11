# RB-02b · Aislamiento y control de contaminación con cuotas cgroup (D-007)

**Estado en esta máquina:** FALLA. No se ha iniciado ninguna campaña con estos datos.

## 1. Por qué RB-02 original no aplica aquí

`lscpu` reporta `Thread(s) per core: 2`, `Core(s) per socket: 1`, y
`/sys/devices/system/cpu/cpu0/topology/thread_siblings_list` y `.../cpu1/...` valen ambos `0-1`.
Los dos vCPU son **hilos hermanos de un único núcleo físico**: no existe partición
física 0–1 frente a 2–5. El umbral pre-escrito del 5 % falló en 5/5 rondas con
degradación máxima del 21,61 % (`agents/X3/evidence/isolation_test.json`).

## 2. Protocolo sustituto (D-007), umbral re-pre-registrado ANTES de medir

Archivo firmado por marca de tiempo y hash: `agents/X3/evidence/isolation_quota_threshold.md`
(sha256 en `agents/X3/evidence/isolation_quota_threshold.sha256`).

- Controlador/cliente de referencia: `cpu.weight = 10000`.
- Carga ajena: cgroup con `cpu.max = 20000 100000` (20 % de una CPU).
- Criterio: degradación < 5 % en el bucle de referencia; 5 rondas de 3 s.
- Resultado en esta máquina: **FAIL**, peor degradación 39,83 %, con degradaciones
  negativas en varias rondas (ruido del hipervisor). Evidencia:
  `agents/X3/evidence/isolation_quota_test.json`.

No se ajustó el umbral ni la cuota después de ver los datos. Cualquier cambio
posterior exige nueva enmienda en `shared/decisions.md` con aprobación humana.

## 3. Cómo repetirlo en una máquina con mejores recursos

En una máquina con **≥6 núcleos en núcleos físicos distintos**, el mismo script detecta
la topología y usa automáticamente el modo original del plan v1:

```bash
sudo apt-get update && sudo apt-get install -y cgroup-tools   # si faltan
cd testbed/provision
sudo /opt/arnes-venv/bin/python isolation_quota_test.py \
  --mode auto --rounds 5 --duration 3 \
  --out ../../agents/X3/evidence/isolation_quota_test_future.json
cat ../../agents/X3/evidence/isolation_quota_test_future.json | jq '.mode,.physical_cores_detected,.overall_pass,.worst_degradation_pct'
```

- `--mode cores` fuerza la partición 0–1 (controlador) frente a 2–5 (datos+carga),
  con el umbral del 5 % del plan v1.
- `--mode quota` fuerza el modo cgroup para máquinas sin suficientes núcleos físicos.
- El JSON resultante registra `mode`, `physical_cores_detected`, `ref_cores`,
  `stress_cores`, `cgroup_quota_us`, `threshold_pct`, `worst_degradation_pct` y
  `overall_pass`. Guárdalo en `agents/X3/evidence/` con su hash en `commands.log`.

**Regla de decisión (RB-02 §4):** si `overall_pass` es `false`, no se inicia la campaña;
X3 queda `BLOCKED` con la causa y M0 escala al supervisor humano. Si es `true`,
R2 debe reverificar en entorno limpio antes de G2.

## 4. Qué NO hace este runbook

No simula aislamiento, no cambia el umbral tras medir y no autoriza campañas:
solo estandariza la prueba y su evidencia para que pueda repetirse en otro hardware.
