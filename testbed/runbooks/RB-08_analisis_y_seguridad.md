# RB-08 · Análisis (X7) y seguridad funcional (X8)

## Parte A — Análisis estadístico (X7)

**Precondición:** `agents/X7/analysis_plan.md` está PRE-REGISTRADO y firmado
(sha256 `e6032657…`, verificado excluyendo la línea 1). Cualquier cambio = enmienda.

1. **Verificar la firma antes de tocar nada:**

```bash
sed '1d' agents/X7/analysis_plan.md | sha256sum
# debe = e6032657c8fab48215fb29a6e98a99eca68e4ffd85b47d0feb6e92168bab2f83
```

2. **Contrato de entrada:** validar las 4 tablas con `agents/X7/scripts/` (los validadores de
   `schema_expected.md` se ejecutan sobre `data_*/processed/`).

3. **Ejecutar el análisis** (scripts de X7, NO cuadernos manuales):

```bash
cd agents/X7/scripts
python3 run_analysis.py --data ../../testbed/data --out ../figures ../tables   # esqueleto de X7
python3 test_stats.py          # pytest debe seguir en verde (determinismo semilla-a-semilla)
```

Reglas fijadas en el pre-registro que NO se renegocian: mediana/IQR/p95/p99 con IC bootstrap
95 % (B=10 000, semilla derivada por `test_id`); Kruskal-Wallis + Dunn + Holm; delta de Cliff
con la escala declarada; AIC para E1/E3; veredictos H1–H4 solo por las reglas operativas §4;
sensibilidad con/sin descartadas (R4) y «frágil» si el veredicto cambia.

4. **Figuras** (una por RQ, exactamente como §6 del pre-registro):
`fig_RQ1_latency_ecdf`, `fig_RQ2_bootstrap`, `fig_RQ4_resilience` — PNG 300 dpi + SVG,
script generador junto a la figura, semilla fija.

## Parte B — Seguridad y operabilidad funcional (X8, lo que quedó pendiente de testbed)

1. **SBOM + vulnerabilidades por imagen con digest congelado:**

```bash
cd testbed/controllers
for img in ryu osken faucet; do
  syft sdn-bench/$img:latest -o spdx-json > ../../agents/X8/sbom/$img.spdx.json
  grype sdn-bench/$img:latest -o json       > ../../agents/X8/grype/$img.json
done
# ONOS/ODL contra sus imágenes oficiales; TFS en la VM (syft sobre el registro del cluster)
```

Registrar SIEMPRE la fecha y versión de la base de grype (`grype db status`) — versions.lock
fecha las vulnerabilidades.

2. **TLS en el canal OpenFlow y autenticación NBI (prueba funcional):**

```bash
# Ryu con TLS (cada controlador se documenta por separado):
ryu-manager --ofp-tls-req-cert cert.pem --ofp-tls-req-key key.pem ...
# verificar en el canal que sin los certificados NO hay handshake (tshark debe ver TCP RST
# tras ClientHello, no mensajes OF en claro):
sudo tshark -i lo -f "tcp port 6653" -Y "openflow"    # debe quedar vacío con TLS activo
```

3. **Checklist H** (métricas Prometheus, configuración declarativa, CLI/REST, proceso de
   actualización): completar `agents/X8/checklist_H.csv` con ruta de evidencia por celda
   (las celdas documentales de X8 v1.1 se actualizan con la evidencia funcional).

## Criterios de salida
- [ ] Firma del pre-registro verificada y anotada en el informe de X7
- [ ] Todo resultado reproducible: re-ejecutar scripts produce las MISMAS cifras
- [ ] Veredictos H1–H4 con justificación y datos suficientes (n ≥ 10; si no, NO CONCLUYENTE)
- [ ] SBOM/grype por digest con fecha de base; prueba TLS funcional por controlador
- [ ] Ninguna celda del checklist sin evidencia, «no disponible» o «no aplica»
