# RB-02 · Caracterización y demostración de aislamiento (X3, tarea 4)

**Objetivo:** probar que el controlador en los núcleos 0–1 no sufre bajo carga en 2–5, con el
umbral **escrito antes de medir** (criterio de aceptación X3; M0 lo confirma en G2).

## 1. Umbral (fijado, no renegociable aquí)

> Un cliente de referencia en 0–1 sufre **< 5 %** de degradación de rendimiento con los núcleos
> 2–5 saturados al 100 % (un proceso por núcleo). El umbral vive en
> `provision/isolation_test.py: THRESHOLD_DEGRADATION_PCT = 5.0` y en el JSON de salida.

## 2. Ejecutar

```bash
cd testbed/provision
sudo python3 isolation_test.py --rounds 5 --duration 3 --out isolation_test.json
```

El script: mide iteraciones/s del cliente en 0–1 (baseline), lanza un bucle al 100 % por cada
núcleo de 2–5, mide de nuevo y calcula la degradación por ronda.

## 3. Verdicto

- `overall_pass: true` → adjuntar `isolation_test.json` a `agents/X3/evidence/` y proceder.
- `overall_pass: false` → NO iniciar campañas. Causas típicas:
  -HyperThreading: los pares 0–1 pueden compartir núcleo físico. Solución documentada:
  re-pin del cliente a 0 y 2 (núcleos físicos distintos), registrar el cambio como enmienda
  en `shared/decisions.md` (M0) y actualizar `x-limits` de docker-compose.
  - CGroup del escritorio (kswapd, journal): verificar `swapoff` y gobernador.

## 4. Caracterización complementaria

```bash
python3 collect_env.py --out env.json        # caracterización completa
# Chequeo de estabilidad térmica durante 10 min de carga (detectar throttling del escritorio):
stress-ng --cpu $(nproc) --timeout 600 &     # o 6 bucles taskset; NO dejarlo correr durante campañas
pidstat 1 600 > temperatura_pidstat.log
```

Nota: `stress-ng` es una herramienta de calibración; la contaminación de campañas reales la
detecta `campaign/contamination.py` (umbral 5 % de carga ajena, `analysis_plan` §5.2).

## 5. Criterios de salida
- [ ] `isolation_test.json` con PASS (5 rondas)
- [ ] `env.json` caracterizado
- [ ] `isolation_test.md` redactado por X3 con las figuras (una gráfica de degradación por ronda)
- [ ] Si hubo cambio de pinning: enmienda registrada por M0 antes de G2
