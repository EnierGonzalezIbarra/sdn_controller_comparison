# Informe X7 v1.2: Análisis estadístico exploratorio (datos X6)

## 1. Resumen

Se aplicó el pre-registro firmado (`analysis_plan.md`, sha256 e6032657…, **intacto**) a
los crudos de las campañas X6 producidas en modo EXPLORATORY (D-008/D-009). El análisis
es reproducible con `scripts/analyze_exploratory.py`: resúmenes por celda con IC
bootstrap (B=10 000), Kruskal-Wallis + Dunn con Holm y delta de Cliff, figuras PNG/SVG
junto al script y veredictos H1–H4 con las reglas del §4 del pre-registro. **No se calculó
latencia packet-in→flow-mod**: los PACKET_IN capturados llevan `xid=0` y Faucet instala
flujos proactivos, por lo que el criterio pre-registrado (emparejar por xid) produce
cero pares; no se cambió el criterio después de ver los datos. Veredictos: no concluyentes.

## 2. Objetivo y alcance

Encargo: `tasks/X7.md` y plan v2 §6 (X7). Analizar datos crudos de X6 y decidir qué
hipótesis se sostienen. Alcance reducido por D-009 (n=5, E7 de 60 s, sin E5/E8) y sin
aislamiento demostrado (D-006a/D-007/D-008): ninguna conclusión puede afirmar validez
de medición ni alimentar G4/G5 como resultado confirmatorio.

## 3. Entradas

- `agents/X6-*/data/processed/{runs,resources,of_events,scenario_metrics}.csv`
  (tablas 1–4 del contrato `schema_expected.md`, `mode=EXPLORATORY`).
- `agents/X7/analysis_plan.md` (firmado), `shared/decisions.md` D-006…D-010.
- Hashes de insumos en `inputs.json`.

## 4. Método

`scripts/analyze_exploratory.py` usa semillas derivadas de `SEED_GLOBAL=20261210`
(`sha256("20261210:"+test_id)[:8]`), `numpy.random.Generator(PCG64)` para bootstrap,
scipy para KW/rankdata y normal.sf, e implementación propia de Dunn y Cliff con los
umbrales del pre-registro. La latencia se calcularía (X7) desde `of_events.csv` por xid
con el criterio de `pairing.py`; no se pre-calcula en el arnés.

## 5. Resultados

- `tables/summaries.csv`: n, mediana, IQR, p95, p99 e IC del 95 % por controlador y celda.
- `tables/comparisons.json`: KW + pares Dunn-Holm + delta de Cliff por celda.
- `tables/e2_latencies_raw.csv`: **vacía de pares** (xid=0 en PACKET_IN; documentado).
- `figures/fig_rq1_summary_medians.{png,svg}` (y ECDF/series RSS solo si hay datos).
- `hypothesis_verdicts.md`: H1, H2, H3 y H4 **NO CONCLUYENTES** con causas verificadas
  (sin pares de latencia, ONOS BLOCKED, TFS BLOCKED, n<10).
- Limitación adicional de E0: los controladores ya estaban arrancados antes de la
  campaña, por lo que `t_ready_s` mide disponibilidad de puerto, no arranque en frío.

## 6. Evidencia

Tablas y figuras generadas con hashes en `manifest.json`. Firma del pre-registro
verificada: `tail -n +2 analysis_plan.md | sha256sum` = e6032657…

## 7. Desviaciones y limitaciones

- Sin aislamiento válido y con un núcleo físico compartido: ruido y degradación reales;
  resultados exploratorios.
- n=5 (D-009): el pre-registro advierte explícitamente potencia insuficiente para n<10.
- Sin pares de latencia por xid; sin E5/E8; TFS y ONOS sin datos; E0 no es arranque frío.

## 8. Afirmaciones y referencias

`claims.csv` liga cada afirmación a tablas/figuras existentes; `references.bib` mantiene
las fuentes del pre-registro con `x-tier` y verificación.

## 9. Estado y siguientes pasos

SUBMITTED v1.2 para revisión de R4: reproducción independiente de resúmenes y verificación
de que no se afirman resultados de condiciones no ejecutadas.

## 10. Reproducción

```bash
/opt/arnes-venv/bin/python agents/X7/scripts/analyze_exploratory.py --root . --out agents/X7
tail -n +2 agents/X7/analysis_plan.md | sha256sum   # e6032657… (sin cambios)
```
