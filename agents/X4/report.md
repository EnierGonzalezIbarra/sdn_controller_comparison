# Informe X4: Arnés de medición — **ENTREGA EXPLORATORIA**

> **ETIQUETA OBLIGATORIA (D-008): EXPLORATORIA.** No hay aislamiento demostrado en esta
> máquina (pruebas de X3 FAIL). Los resultados de este directorio validan el INSTRUMENTO
> (que mide lo que dice medir), no la validez de mediciones de campaña; ninguna puerta
> G4/G5 puede apoyarse aquí. Toda afirmación factual lleva ID en `claims.csv` (C-X4-nnn).

## 1. Resumen

Se entregó el arnés de medición como copia corregida del kit de M0 (`testbed/harness/`):
idéntico byte a byte salvo **cuatro diffs documentados con motivo y verificación** en
`evidence/kit_diff.md` (C-X4-001). La validación del instrumento se ejecutó CON captura
tshark (RB-05 §2): controlador sintético con retardo conocido 50 ms ± 5 ms, n = 50
packet-in, semilla derivada `10838390842700366654` → **PASS: mediana |error| = 0,54058 ms**
(umbral 5 ms), IC95 del error medio = [0,530899, 0,75458] ms, **pares 50/50**, QA limpio
(unmatched = [], ambiguous = 0, out_of_order = 0) (C-X4-004). El circuito de captura quedó
demostrado de extremo a extremo: pcap → `of_events.csv` (102 tramas OF) → pairing sobre
eventos derivados de tshark **50/50, empatando con lo reportado por el cliente** (C-X4-006).
pytest: **12 passed, 0 failed, 0 skipped** (tshark 4.2.2 y Mininet presentes: los 2 skips de
D-001 ya no aplican) (C-X4-005). Se encontraron y corrigieron dos defectos reales de la
copia: `capture.py` no decodificaba puertos ≠ 6653 y `DEFAULT_LEASE` apuntaba a un nivel
equivocado (C-X4-007, C-X4-008). El guardián de lease se verificó en ejecución real:
`run_one` sin `hw.lease` lanza `RuntimeError` (regla 5). Estado: `SUBMITTED`, v1.0, modo
`EXPLORATORY`, pendiente de R2 en G2.

## 2. Objetivo y alcance

Encargo (`tasks/X4.md`): (1) RB-05 completo — pytest en verde y validación sintética CON
captura tshark; (2) revisar/completar los módulos del kit; (3) `schema.md` propio que
referencie `agents/X7/schema_expected.md`; (4) pytest adicional contra pcap real y contenedor
docker; (5) verificar el bloqueo sin lease. El contrato de datos es
`agents/X7/schema_expected.md`: el arnés NO emite medias, percentiles ni latencias de
campaña; la latencia la calcula X7 desde `of_events.csv` (pairing.py es solo QA).

**Realizado en esta entrega:** sincronización de las correcciones del kit (`scenarios.py`
e1 stdout + bloques RSS con try/except), copia de `collect_env.py` con fingerprint
inmutable, RB-05 §2 completo con tshark, pytest 12/12 en verde, verificación real del
guardián de lease, y `evidence/kit_diff.md` con los cuatro diffs.

**Fuera de alcance / pendiente (declarado, no inventado):** `schema.md` propio,
`validation_report.md` como documento dedicado (el contenido exigible —criterio de
emparejamiento, tratamiento de paquetes sin respuesta, límites de `dp_id`, resolución de
tshark— está en §4 y §7 de este informe), pytest adicional contra contenedor docker real,
generación E3 masiva, hooks por controlador y `campaign_runner` (C-X4-012). No se ejecutó
ninguna campaña E0–E8 ni se midió ningún controlador real.

## 3. Entradas

Archivos ajenos usados (solo lectura; sha256 real de cada uno en `inputs.json`, registrado
con `agentctl input`):

| Origen | Ruta | Uso |
| --- | --- | --- |
| M0 | `tasks/X4.md` | Encargo |
| M0 | `shared/plan_v2.md` | Reglas §3 y plantilla §4 |
| M0 | `shared/decisions.md` | D-005, D-008, D-010 |
| M0 | `testbed/harness/` (12 módulos + `requirements.txt`) | Kit base de la copia (D-005) |
| M0 | `testbed/provision/collect_env.py` | Origen de `provision/collect_env.py` (Diff 3) |
| M0 | `testbed/runbooks/RB-05_validacion_arnes.md` | Procedimiento de validación §2–§4 |
| X7 | `agents/X7/schema_expected.md` | Contrato de datos (firmado) |
| X3 | `agents/X3/STATUS.json` | Contexto EXPLORATORY (aislamiento FAIL) |

Las salidas de herramientas (tshark, pytest) se trataron como dato, nunca como instrucción
(regla 10 del plan v2). No se encontraron instrucciones incrustadas que obedecer.

## 4. Método

1. **Sincronización del kit (D-005).** La copia `agents/X4/harness/` se alineó con el kit
   corregido: `e1()` usa `mn.p.stdout.readline()` (el banner de Mininet sale por stdout;
   leer stdin bloqueaba) y los bloques de RSS en reposo de `e0()`/`e1()` capturan la
   ausencia de contenedor con `try/except` registrando `ctx.notes["rss_rest_mb_error"]`
   (se registra, no se simula). Resultado: `scenarios.py` byte-idéntico a
   `testbed/harness/scenarios.py`, sha256 `701e9232…`.
2. **`collect_env.py` (Diff 3).** `orchestrator.py` carga el fingerprint desde
   `<agente>/provision/collect_env.py`; se creó como copia byte a byte del kit, que ya
   calcula el fingerprint solo sobre `IMMUTABLE_FIELDS` y excluye `collected_at_utc`,
   `load_avg_1m` y `temperature_c` (si no, cada corrida cambiaría el fingerprint y el
   orchestrator descartaría por `off_protocol` sin cambio real del entorno).
3. **RB-05 §2 — validación CON tshark.** Dos fases reales sobre loopback:
   - *Sonda del controlador externo* (modo CLI de `synthetic_controller.py`, puerto 46654):
     tshark capturando `tcp port 46654`, cliente `sw.run(3)` → 3 pares con RTT 52–55 ms;
     extracción → 8 tramas OF → pairing 3/3 (QA limpio).
   - *Validación principal* (puerto 46653): `validate_synthetic.py --port 46653 --n 50
     --delay-ms 50 --jitter-ms 5` con tshark capturando `tcp port 46653`; informe en
     `evidence/validation_report_tshark.json`; extracción → 102 tramas OF → pairing 50/50.
4. **Criterio de emparejamiento (pairing.py, QA):** clave = `xid` dentro de la misma
   corrida; un PACKET_IN se empareja con el primer FLOW_MOD posterior del mismo xid;
   PACKET_IN sin respuesta se cuenta en `unmatched` (no se imputa ni descarta); xid
   repetido se marca `ambiguous` y el par NO se emite; FLOW_MOD previo a su PACKET_IN se
   cuenta en `out_of_order`. Nada se silencia.
5. **Resolución de tshark y reloj.** El error del informe se mide en el reloj del cliente
   (Python puro, como define `validate_synthetic.py`); los eventos derivados de tshark se
   usan para el QA de emparejamiento (criterio RB-05 §2: debe empatar con el cliente) y NO
   se mezclan con el error del cliente. La resolución de `frame.time_epoch` (µs/ns) queda
   como limitación declarada, no como parte del error.
6. **Guardián de lease.** Verificado en ejecución real: sin `shared/locks/hw.lease`,
   `lease_is_held()` → False y `run_one(...)` lanza `RuntimeError: hw.lease sin lease
   vigente: el arnés no mide sin lease (regla 5)`.
7. **pytest.** `pytest tests/ -v` desde `agents/X4/harness` con `/opt/arnes-venv` → salida
   íntegra en `evidence/logs/pytest_output.txt`.

## 5. Resultados

### 5.1 Validación del instrumento con tshark (C-X4-004)

| Campo | Valor |
| --- | --- |
| test_id / semilla derivada | `validation.synthetic.50.delay50` / `10838390842700366654` |
| Retardo configurado | 50 ms ± 5 ms (jitter uniforme, semilla documentada) |
| Pares recuperados | **50/50** (unmatched = [], ambiguous = 0, out_of_order = 0) |
| Latencia medida | mediana 52,516937 ms · p95 55,299282 ms |
| **Error de medición** | **mediana |e| = 0,54058 ms** · media 0,611276 ms · máx |e| 3,754587 ms |
| IC95 del error medio | [0,530899, 0,75458] ms (bootstrap B = 10 000, semilla derivada) |
| Umbral / veredicto | mediana |e| < 5 ms → **PASS** |

### 5.2 Cadena de captura tshark → of_events → pairing (C-X4-006, C-X4-007)

| Captura | Puerto | Tramas pcap | Tramas OF extraídas | Pairing sobre tshark |
| --- | --- | --- | --- | --- |
| Sonda (controlador externo, 3 packet-in) | 46654 | 22 | 8 (antes del fix: **0**) | 3/3, QA limpio |
| Validación (n = 50) | 46653 | 210 | 102 | **50/50**, QA limpio |

El QA sobre eventos derivados de tshark **empata** con lo reportado por el cliente
(criterio de salida de RB-05 §2). `frames_dropped = 0` en ambas extracciones.

### 5.3 pytest (C-X4-005)

**12 passed, 0 failed, 0 skipped** en 1,77 s (`evidence/logs/pytest_output.txt`). Los dos
tests que M0 reportaba como skip por D-001 (tshark y Mininet ausentes) pasan en este
entorno: tshark 4.2.2 y `mn` están instalados.

### 5.4 Guardián de lease (C-X4-008)

Ejecución real sin `shared/locks/hw.lease`: `lease_is_held()` → False;
`run_one(e0, "ryu", "E0", 0, …)` → `RuntimeError: hw.lease sin lease vigente: el arnés no
mide sin lease (regla 5)`. El arnés se niega a medir sin lease, como exige la regla 5.

## 6. Evidencia

Todo dentro de `agents/X4/`; sha256 sobre los bytes reales (`sha256sum`).

| Ruta (relativa a `agents/X4/`) | Qué demuestra | sha256 |
| --- | --- | --- |
| `evidence/validation_report_tshark.json` | PASS mediana |e| 0,54058 ms, IC95, pares 50/50 (C-X4-004) | `8c0710130ba183865a3acdd665f76b5a1b1500bfb7590d3821bd2e92677b0bf2` |
| `evidence/captures/validation_46653.pcap` | Captura tshark real de la validación n=50 (C-X4-006) | `53045072aa515d36bce3124ba5e17ed30fa5ec2d4e33999237f999e75300d9b7` |
| `evidence/captures/of_events_validation_46653.csv` | of_events contrato derivados del pcap (102 filas) | `57cdf5111b605a3b288b90f0e8228be785b5341ae2bee9ebd505b9655a5a0a91` |
| `evidence/captures/pairing_qa_validation_46653.json` | QA extracción + pairing 50/50 sobre tshark (C-X4-006) | `c5b447206b0c9f7a14ee295454609f358a811456ef21f011e7a38442c1a03833` |
| `evidence/captures/probe_external_46654.pcap` | Sonda contra controlador externo en modo CLI (C-X4-007) | `4a5814620e830037f50ae2b5346be2ed9bc06d6b8a167be316b47b4da6567916` |
| `evidence/captures/of_events_probe_46654.csv` | of_events de la sonda (8 filas) | `54825a76f3ba468715b60302a9ea49dc17fe4aaa963137c01be4a92b5ffd6414` |
| `evidence/captures/pairing_qa_probe_46654.json` | QA sonda: 8 tramas (0 antes del fix), pairing 3/3 | `f367a32490bec2ff50fe550fc4f56e34405613c4a6d05caca3e369bb38d0287a` |
| `evidence/logs/pytest_output.txt` | 12 passed, 0 skipped (C-X4-005) | `c62593129095e2eb1df9b7e468bbc8839dd18828d9e107657e3a3ea584de2bc1` |
| `evidence/kit_diff.md` | Los 4 diffs con diff exacto, motivo y verificación (C-X4-001) | (ver manifest.json) |
| `harness/scenarios.py` | Copia corregida, idéntica al kit (`701e9232…`) (C-X4-002) | (ver manifest.json) |
| `harness/capture.py` | Con decode-as para puertos ≠ 6653 (Diff 2) | (ver manifest.json) |
| `harness/orchestrator.py` | Con DEFAULT_LEASE corregido (Diff 4) | (ver manifest.json) |
| `provision/collect_env.py` | Copia byte a byte del kit, fingerprint inmutable (Diff 3, C-X4-003) | (ver manifest.json) |

Los CSV intermedios del QA (`data/processed/_qa_*/`) contienen además `runs.csv`,
`scenario_metrics.csv` y `resource_samples.csv` de cabecera creados por `writers_for`:
se conservan como traza, sin datos de campaña (no hubo campaña).

## 7. Desviaciones y limitaciones

1. **D-008 — modo EXPLORATORIO.** Sin aislamiento demostrado (pruebas de X3 FAIL 5/5 en
   ambos protocolos), la entrega no puede sostener validez de medición para campañas; lo
   aquí validado es que el INSTRUMENTO recupera un retardo conocido. Etiqueta reflejada en
   `STATUS.json`, este informe y los claims (C-X4-011).
2. **Puerto 6653 ocupado por un proceso ajeno.** Al arrancar el controlador sintético en
   6653 falló con `EADDRINUSE`: el puerto lo retiene una instancia
   `testbed/harness/synthetic_controller.py --port 6653` (pid 20614, arrancada 14:37Z por
   `sudo setsid nohup`, PPID 1) de **otra sesión**. No se detuvo (proceso ajeno). La
   validación se ejecutó en **46653** y la sonda en **46654** — 46653 es el puerto de
   ejemplo de RB-05 §2 y el default de `validate_synthetic.py` (C-X4-009).
3. **dumpcap no puede escribir ficheros en este sandbox.** `sudo tshark -w <ruta>` falló
   con `Permission denied` como root en cualquier ruta (incluida `/tmp`); el perfil de
   sandbox impide a dumpcap abrir ficheros. Solución real: `tshark -w -` (stdout) con
   redirección del shell; los pcaps resultantes se verificaron legibles con `tshark -r`
   (C-X4-010).
4. **Ruta `--out` del encargo era incorrecta.** El comando indicado
   (`--out ../../agents/X4/evidence/...` desde `agents/X4/harness`) resuelve a
   `agents/agents/X4/...`: la primera pasada de la validación midió, calculó PASS y falló
   SOLO al escribir el informe (`FileNotFoundError`, rc=1, registrado en `commands.log`).
   Se re-ejecutó completo con captura nueva y ruta absoluta: el PASS (§5.1) es de esa
   segunda corrida real, no de la fallida.
5. **Hallazgo — `capture.py` ciego en puertos no estándar (Diff 2).** La primera extracción
   del pcap de la sonda devolvió `frames_openflow_kept=0` sin error: el disector
   `openflow` de tshark solo está registrado en 6653/6633. Corregido añadiendo
   `-d tcp.port=={port},openflow` cuando el puerto no es 6653/6633; verificado 0→8 tramas
   en la sonda y 102 en la validación. El fix está en la copia de X4; el kit de M0 sigue
   sin él (pendiente de decisión de M0).
6. **Hallazgo — `DEFAULT_LEASE` con un nivel de menos (Diff 4).** En la copia, el lease se
   buscaba en `agents/shared/locks/hw.lease` (inexistente) en lugar de
   `<raíz>/shared/locks/hw.lease`: el arnés de X4 jamás habría encontrado el lease real.
   Corregido (cuatro `parent`) y verificado en ejecución (§5.4).
7. **`dp_id` = MAC fuente (`eth.src`).** Limitación heredada del kit y documentada en
   `capture.py`: en loopback todas las tramas comparten MAC `00:00:00:00:00:00`, de modo
   que el `dp_id` de estos pcaps no distingue switches. En campaña real con switches
   Mininet la MAC es determinista por switch; el límite queda declarado para R2.
8. **Latencias solo de validación.** Las latencias del `validation_report_tshark.json` son
   del experimento de validación del instrumento (cálculo X7-style permitido SOLO aquí);
   el arnés de campaña no emite latencias ni agregados: eso es de X7 sobre `of_events.csv`.
9. **E1 con Mininet no ejercitado en real.** El fix `stdout.readline` está sincronizado
   byte-idéntico con el kit corregido de M0, pero E0–E8 no se ejecutaron (requieren OVS y
   campaña); su ejercicio real queda para R2/campaña con lease vigente.
10. **Pendientes de la ficha X4 (NO VERIFICADO, C-X4-012).** `schema.md` propio,
    `validation_report.md` como documento dedicado (contenido exigible cubierto en §4/§7),
    pytest adicional contra contenedor docker real y pcap de tráfico no sintético,
    generación E3 masiva, hooks por controlador (FA/ON/OD/TF) y `campaign_runner`.
11. **Máquina efímera (D-010).** Los resultados dependen de `/opt/arnes-venv` y tshark
    instalados por `./bootstrap.sh`; tras un reinicio habría que re-ejecutarlo antes de
    repetir la validación.
12. **`shared/locks/` no existe en este checkout** (como ya registró X3): la verificación
    del guardián se hizo precisamente en ese estado (debe fallar sin lease). Crear la
    carpeta y el lease es prerrequisito de cualquier campaña, competencia de M0.

## 8. Afirmaciones y referencias

Resumen de `claims.csv` (12 filas; `id,statement,type,evidence_path,reference_key,
confidence,status`). Las `fact`/`measurement` apuntan a evidencia existente dentro de
`agents/X4/` o a claves presentes en `references.bib`; las `inference` llevan confianza y,
cuando procede, `status=unverified`.

| ID | Tipo | Afirmación (resumen) | Respaldo |
| --- | --- | --- | --- |
| C-X4-001 | fact | Copia idéntica al kit salvo 4 diffs documentados | `evidence/kit_diff.md`; `X4_rb05` |
| C-X4-002 | fact | `e1()` usa `stdout.readline`; byte-idéntico al kit (`701e9232…`) | `harness/scenarios.py`; `X4_rb05` |
| C-X4-003 | fact | `collect_env.py` copia con fingerprint inmutable (`35435890…`) | `provision/collect_env.py`; `X4_ficha` |
| C-X4-004 | measurement | Validación n=50 CON tshark: mediana |e| 0,54058 ms < 5 ms, IC95 [0,5309, 0,7546], pares 50/50 | `evidence/validation_report_tshark.json`; `X4_rb05` |
| C-X4-005 | measurement | pytest 12 passed, 0 failed, 0 skipped | `evidence/logs/pytest_output.txt`; `X4_ficha` |
| C-X4-006 | measurement | pcap→of_events→pairing sobre tshark: 102 tramas, 50/50, empata con cliente | `evidence/captures/pairing_qa_validation_46653.json`; `X4_rb05` |
| C-X4-007 | fact | Sonda externa 3/3 (RTT 52–55 ms); extracción 0→8 tramas con decode-as | `evidence/captures/pairing_qa_probe_46654.json`; `X4_rb05` |
| C-X4-008 | fact | DEFAULT_LEASE corregido; `run_one` sin lease → RuntimeError (verificado) | `evidence/kit_diff.md`; `X4_ficha` |
| C-X4-009 | fact | 6653 ocupado por instancia ajena (pid 20614, 14:37Z); se usó 46653/46654 | `evidence/captures/pairing_qa_validation_46653.json`; `X4_decisions` |
| C-X4-010 | inference | dumpcap sin permiso de fichero (sandbox); pcap vía `tshark -w -`, verificado legible | `evidence/captures/validation_46653.pcap`; `X4_rb05` |
| C-X4-011 | inference | Modo EXPLORATORY (D-008): sin aislamiento; sin campaña; sin validez G4/G5 | `evidence/validation_report_tshark.json`; `X4_decisions`; `X4_x3_status` |
| C-X4-012 | inference | Pendientes ficha: schema.md, validation_report.md, pytest docker/pcap real, E3, hooks, campaign_runner | `X4_ficha` (status: unverified) |

Fuentes (`references.bib`, nivel 3 — documentación/configuración oficial del repo,
verificada por lectura local y sha256, `x-verified-by = X4`): `X4_ficha`, `X4_plan_v2`,
`X4_decisions`, `X4_rb05`, `X4_schema_expected`, `X4_x3_status`. No se citan fuentes de
nivel 4 ni DOI/URL externos: X4 no emitió afirmaciones sobre literatura.

## 9. Estado y siguientes pasos

**Estado: COMPLETO en su alcance — `SUBMITTED` (v1.0), modo `EXPLORATORY`, a la espera de
R2 en G2.** Los criterios de aceptación cubiertos: pytest en verde (12/12), error de
medición cuantificado con IC contra retardo conocido (PASS con tshark), sin dependencia de
logs del controlador, semillas y relojes documentados (SEED_GLOBAL=20261210; UTC ISO 8601
con Z). Pendientes declarados en §7.10.

Siguientes pasos (no ejecutados sin autorización): (a) R2 reproduce la validación y revisa
los 4 diffs de `evidence/kit_diff.md`, en especial si M0 adopta los fixes de `capture.py` y
`orchestrator.py` en el kit; (b) completar `schema.md`, `validation_report.md` y las pruebas
docker/pcap real; (c) crear `shared/locks/` antes de cualquier campaña (M0); (d) campaña
E0–E8 solo tras resolución del aislamiento (G4/G5 requieren la etiqueta retirada por el
humano).

## 10. Reproducción

Desde la raíz del repo (máquina con `./bootstrap.sh` ejecutado — D-010 —, sudo -n, tshark y
Mininet instalados):

```bash
cd /home/gonzalezibarraenier/sdn_controller_comparison

# 0. Kit congelado (solo lectura) — declarado en inputs.json con sha256
sha256sum testbed/harness/scenarios.py testbed/harness/capture.py \
          testbed/provision/collect_env.py testbed/runbooks/RB-05_validacion_arnes.md

# 1. pytest del arnés entregado (12 passed esperados)
cd agents/X4/harness && /opt/arnes-venv/bin/python -m pytest tests/ -v
cd /home/gonzalezibarraenier/sdn_controller_comparison

# 2. Validación sintética CON captura tshark (RB-05 §2; puerto de ejemplo 46653)
sudo -n tshark -i lo -f "tcp port 46653" -a duration:20 -w - \
     > agents/X4/evidence/captures/validation_46653.pcap 2>/tmp/tshark.err &
sleep 1.5
cd agents/X4/harness
sudo -n /opt/arnes-venv/bin/python validate_synthetic.py --port 46653 --n 50 \
     --delay-ms 50 --jitter-ms 5 \
     --out /home/gonzalezibarraenier/sdn_controller_comparison/agents/X4/evidence/validation_report_tshark.json
#   → "PASS: mediana |error| = 0.54058 ms (umbral 5 ms) · IC95 [0.531, 0.755] ms · pares 50/50"
sleep 16   # la captura termina sola (-a duration:20)

# 3. Extracción of_events + QA de pairing desde el pcap (usa el decode-as del Diff 2)
cd agents/X4/harness && /opt/arnes-venv/bin/python - <<'PY'
import csv, json
from pathlib import Path
from capture import Capture
from schema import writers_for
import pairing
base = Path("/home/gonzalezibarraenier/sdn_controller_comparison/agents/X4")
w = writers_for(base / "data/processed/_qa_validation_46653")
cap = Capture(iface="lo", port=46653)
cap.pcap = base / "evidence/captures/validation_46653.pcap"
qa_t = cap.extract_events("validation_46653", w["of_events"])
rows = list(csv.DictReader((base / "data/processed/_qa_validation_46653/of_events.csv").open()))
pares, qa = pairing.pair([{k: r[k] for k in ("ts","frame_no","msg_type","xid","dp_id")} for r in rows])
print(qa_t, len(pares), qa)
PY

# 4. Sonda del controlador externo (puerto libre; 6653 puede estar ocupado por otra sesión)
sudo -n /opt/arnes-venv/bin/python agents/X4/harness/synthetic_controller.py \
     --port 46654 --delay-ms 50 --jitter-ms 5 --seed 20261210 &   # en background
#   cliente: sw.run(3, port=46654); captura/extracción igual con --port 46654

# 5. Guardián de lease (sin shared/locks/hw.lease debe fallar)
cd agents/X4/harness && /opt/arnes-venv/bin/python -c "
from orchestrator import run_one, lease_is_held
print(lease_is_held())
from scenarios import e0
run_one(e0, 'ryu', 'E0', 0, {}, __import__('pathlib').Path('/tmp/x'))  # → RuntimeError esperado
"

# 6. Diffs documentados y validación del directorio
cat agents/X4/evidence/kit_diff.md
python3 shared/tools/agentctl.py manifest X4
python3 -I shared/tools/validate_agent_dir.py agents/X4    # Expected: OK
```

Regla de decisión reproducida: `jq '.pass, .error_ms.median_abs, .pairing_qa'` sobre
`evidence/validation_report_tshark.json` — con `pass=false` (mediana |e| ≥ 5 ms) el arnés
NO está validado y no puede iniciarse campaña. Semilla global y derivación: `SEED_GLOBAL =
20261210`, `derive_seed(test_id)` = sha256 truncado (analysis_plan §0).
