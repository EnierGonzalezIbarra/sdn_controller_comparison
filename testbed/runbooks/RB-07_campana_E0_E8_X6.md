# RB-07 · Campaña E0–E8 (X6-C)

**Precondiciones (puertas):** G2 cruzada por M0 (humo + aislamiento) y **G3 cruzada por el
HUMANO** (piloto de 5 repeticiones ejecutado primero, varianza estimada, nº de repeticiones
final fijado). Nada se mide para la campaña final antes de G3.

## 1. Piloto (antes de G3)

```bash
cd testbed/campaign
python3 campaign_runner.py --controller ryu --repetitions 5 --profile ryu --container ryu \
    --out data_piloto --scenarios E0,E1,E2
```

Con los datos del piloto, X7/M0 estiman la varianza y proponen el nº final de repeticiones
(el plan v1 propone 30). **G3 es una puerta humana**: el supervisor decide; no se autoaprueba.

## 2. Campaña final por controlador (una a la vez, hw.lease exclusivo)

```bash
# el runner adquiere/refresca/libera la lease él mismo
python3 campaign_runner.py --controller ryu    --repetitions 30 --profile ryu         \
    --container ryu        --out data_ryu
python3 campaign_runner.py --controller os-ken --repetitions 30 --profile osken       \
    --container osken      --out data_osken
python3 campaign_runner.py --controller faucet --repetitions 30 --profile faucet      \
    --container faucet     --out data_faucet
python3 campaign_runner.py --controller onos   --repetitions 30 --profile onos        \
    --container onos       --out data_onos  --e8-url http://127.0.0.1:8181/onos/v1/devices
python3 campaign_runner.py --controller opendaylight --repetitions 30 --profile opendaylight \
    --container opendaylight --out data_odl --e8-url http://127.0.0.1:8181/rests/data/network-topology:network-topology
python3 campaign_runner.py --controller tfs    --repetitions 30 --profile tfs         \
    --container <pod-ryu-en-VM> --out data_tfs --e8-url http://<vm-ip>:8181/context
```

Qué hace el runner por corrida (todo automatizado):
1. `hw.lease` refresh; 2. `env.json` antes y después (`env_fingerprint`); 3. calentamiento 30 s;
4. captura tshark del canal + sampler psutil a 1 Hz + monitor de contaminación; 5. escenario;
6. fila `runs.csv` con `status`/`discard_reason` (motivos cerrados) — **la corrida descartada se
conserva**; 7. orden aleatorizado con semilla derivada (`campaign.order.<controller>`).

## 3. Reglas durante la campaña

- **Ningún parámetro cambia tras G3** (ni heap, ni repeticiones, ni topologías) salvo enmienda
  firmada por M0 en `shared/decisions.md` con nuevo hash.
- Matriz de aplicabilidad: el arnés se niega a lanzar `tfs`+E2/E4/E6/E7 por diseño (H4).
- Si el escritorio queda contaminado (otra carga): el monitor aplica `foreign_load`; conserva
  la corrida y sigue. NO se recorta por valores extremos (analysis_plan §5).
- E5 (`kill -9`): la caída es el evento estudiado; nunca descartar por ella (§5.4).
- Espacio: si el disco amenaza con llenarse, aplica la política del plan v2 X6 (derivados +
  pcap de la primera repetición y de la elegida con la semilla de M0) y declárala en
  `campaign_log.md`.

## 4. Al terminar cada controlador

```bash
sha256sum data_*/processed/*.csv > data_<c>/manifest.sha256   # hashes de todo
```

Salidas de X6-C: `data/raw/`, `data/processed/runs.csv` (+ `resource_samples.csv`,
`of_events.csv`, `scenario_metrics.csv`), `discarded_runs.csv`, `contamination_log.csv`,
`campaign_log.md`, hashes. El formato de las 4 tablas es el contrato de X7
(`agents/X7/schema_expected.md`): sin medias, sin percentiles, sin datos «limpiados».

## 5. Chequeo de entrega a X7 (antes de mover las tablas)

```bash
python3 - <<'PY'
import csv, sys
rows = list(csv.DictReader(open("data_ryu/processed/runs.csv")))
assert len({r["run_id"] for r in rows}) == len(rows), "run_id duplicado"
assert all(r["status"] in ("ok","discarded","crashed") for r in rows)
assert not any(r["controller"]=="tfs" and r["scenario"]=="E2" for r in rows)
assert all(0 <= int(r["repetition"]) <= 29 for r in rows)
print("chequeo de contrato OK:", len(rows), "corridas")
PY
```
