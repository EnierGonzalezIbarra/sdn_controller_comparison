# Umbral re-pre-registrado antes de medir — cgroup-quota (X3, D-007)

Fecha (UTC): 2026-12-11T02:12:00Z · Agente: X3 · Aprobado por: supervisor humano (D-007)

**Cambio respecto a RB-02.** El aislamiento físico del plan v1 es imposible en esta máquina: 1 núcleo físico, 2 hilos hermanos (`thread_siblings_list = 0-1`). El territorio anterior (5 % con CPU 0 vs CPU 1) falló en 5/5 rondas. D-007 autoriza sustituirlo por control de contaminación con cuotas cgroup v2. Este es un **nuevo protocolo de medición**, con umbral escrito ahora, ANTES de ejecutar cualquier medición del nuevo modo. El resultado anterior queda archivado y no se reutiliza.

**Umbral (escrito antes de medir):** un cliente de referencia sufre una degradación < 5 % en su bucle de cómputo cuando la carga ajena está confinada en un cgroup con `cpu.max = 20000 100000` (20 % de una CPU) y el cliente de referencia tiene `cpu.weight = 10000`. Si la degradación ≥ 5 %, FALLA y no se inicia la campaña. No se ajustará el umbral ni la cuota después de ver los datos.

**Método:** 5 rondas de 3 s; 20 000 iteraciones por bloque; se registra `baseline` (sin carga ajena) y `loaded` (con estrés en el cgroup limitado); `degradation_pct = 100*(baseline-loaded)/baseline`. Script: `testbed/provision/isolation_quota_test.py` (`--mode auto` usa el modo original 0–1 vs 2–5 en una máquina futura con núcleos físicos suficientes).

**Limitación declarada:** un único núcleo físico compartido; la cuota limita el consumo de CPU de la carga, no elimina la contención de caché ni de ancho de banda de memoria. Esto se reporta como amenaza a la validez.
