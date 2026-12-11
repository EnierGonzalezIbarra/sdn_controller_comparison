# Umbral de aislamiento — escrito ANTES de medir (X3, RB-02)

Fecha (UTC): 2026-12-11T02:04:00Z · Agente: X3 · Revisor: R2

**Umbral:** un cliente de referencia fijado a la CPU del controlador sufre una degradación < 5 % en su bucle de cómputo cuando la CPU de plano de datos/carga está saturada al 100 % con un proceso por núcleo. Si la degradación ≥ 5 %, el aislamiento FALLA y no se inicia la campaña (RB-02 §4).

**Partición (D-006a):** esta máquina tiene 2 vCPU, por lo que no existe la partición del plan v1 (controlador 0–1, datos 2–5). Se usa CPU 0 = controlador/cliente de referencia y CPU 1 = plano de datos + carga. Es un aislamiento físico más débil: queda documentado como desviación operativa, sin enmienda científica.

**Método:** 5 rondas de 3 s; `taskset -c` sobre el bucle de referencia; se registra `baseline` (sin carga) y `loaded` (con estrés); `degradation_pct = 100*(baseline-loaded)/baseline`.

Este archivo se crea antes de ejecutar `isolation_test.py`; su sha256 se registra en `commands.log` y en el informe X3.
