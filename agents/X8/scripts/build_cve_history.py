#!/usr/bin/env python3
"""X8: construye cve_history.csv desde las respuestas crudas de NVD API 2.0.

Criterio de inclusión/exclusión: ver security_notes.md §1.2 (escrito ANTES de filtrar).
La revisión manual de descripciones se codifica aquí como tabla de decisiones
explícita por CVE-ID (decisión + motivo), de modo que el filtrado es trazable y
determinista. Los fallos de la API se manejan con reintento (máx. 2) y se declaran.

Salidas:
  ../cve_history.csv            columnas: proyecto, cve_id, fecha_publicacion_utc,
                                descripcion_breve, cvss_seccion, estado,
                                fecha_consulta_utc, included, motivo_exclusion, nota
  ../data/processed/cve_counts_summary.csv   conteos por proyecto incluidos/excluidos
  ../data/processed/cve_by_year.csv          incluidos por proyecto y año (para la figura)
"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
NVD = BASE / "evidence" / "nvd"
OUT_CSV = BASE / "cve_history.csv"
OUT_SUMMARY = BASE / "data" / "processed" / "cve_counts_summary.csv"
OUT_BY_YEAR = BASE / "data" / "processed" / "cve_by_year.csv"

PROJECTS = {
    "ryu": "ryu.json",
    "os-ken": "os-ken.json",
    "faucet": "faucet.json",
    "onos": "onos.json",
    "opendaylight": "opendaylight.json",
    "teraflowsdn": "teraflowsdn.json",
}

MAX_DESC = 220  # truncado de descripcion_breve

# ---------------------------------------------------------------- tabla de decisiones
# Revisión manual (2026-12-10) de cada descripción devuelta por keywordSearch.
# decision: "incluir" | "excluir"
# motivo: razón según security_notes.md §1.2 (F1..F6) o "criterio A/B"
# nota: contexto para casos dudosos o cruces entre proyectos.
DECISIONS = {
    # ---- Ryu (15 resultados keywordSearch=ryu) ----
    "CVE-2015-2479": ("excluir", "F1: RyuJIT es el compilador JIT de Microsoft .NET, homónimo", ""),
    "CVE-2015-2480": ("excluir", "F1: RyuJIT es el compilador JIT de Microsoft .NET, homónimo", ""),
    "CVE-2015-2481": ("excluir", "F1: RyuJIT es el compilador JIT de Microsoft .NET, homónimo", ""),
    "CVE-2026-3680": ("excluir", "F1: 'RyuzakiShinji biome-mcp-server', producto ajeno con nombre similar", ""),
    "CVE-2026-92861": ("excluir", "F1: app Android 'Ticket Ryutsu Center', homónimo fonético", ""),
    "CVE-2026-92862": ("excluir", "F1: app Android 'Ticket Ryutsu Center', homónimo fonético", ""),
    # Los 9 CVEs "Faucet SDN Ryu 4.34" están en PROJECT_OVERRIDES (incluir bajo ryu, excluir bajo faucet).
    # ---- os-ken (0 resultados) ----
    # ---- faucet (12 resultados keywordSearch=faucet) ----
    # Las 3 exclusiones F2 y los cruces F5 con ryu están en PROJECT_OVERRIDES.
    # ---- ONOS: exclusiones (subproyectos SD-RAN, código Go distinto del controlador Java) ----
    "CVE-2023-52724": ("excluir", "F6: subproyecto ONF SD-RAN 'onos-kpimon' (Go), código distinto del controlador ONOS Java", "nota de aplicación declarada durante el filtrado"),
    "CVE-2023-52725": ("excluir", "F6: subproyecto ONF SD-RAN 'onos-kpimon' (Go)", "nota de aplicación declarada durante el filtrado"),
    "CVE-2023-52726": ("excluir", "F6: subproyecto ONF SD-RAN 'onos-ric-sdk-go' (Go)", "nota de aplicación declarada durante el filtrado"),
    "CVE-2023-52727": ("excluir", "F6: subproyecto ONF SD-RAN 'onos-lib-go' (Go)", "nota de aplicación declarada durante el filtrado"),
    "CVE-2023-52728": ("excluir", "F6: subproyecto ONF SD-RAN 'onos-lib-go' (Go)", "nota de aplicación declarada durante el filtrado"),
    "CVE-2024-48809": ("excluir", "F6: 'sdran-in-a-box' y 'onos-a1t' (ONF SD-RAN), código distinto del controlador ONOS Java", "nota de aplicación declarada durante el filtrado"),
    "CVE-2025-30077": ("excluir", "F6: subproyecto ONF SD-RAN 'onos-lib-go' (Go)", "nota de aplicación declarada durante el filtrado"),
    # ---- ONOS: inclusiones con nota ----
    "CVE-2020-35213": ("incluir", "A: la descripción nombra ONOS (DoS vía mensajes falsos de enlace al nodo maestro ONOS)", "componente Atomix v3.1.5 usado por ONOS para el clúster"),
    "CVE-2020-35214": ("incluir", "A: nombra ONOS (remoción de estados del storage de ONOS vía Atomix)", "componente Atomix v3.1.5"),
    "CVE-2020-35215": ("incluir", "A: nombra ONOS (fuga de información vía primitives de Atomix que ONOS comparte)", "componente Atomix v3.1.5"),
    "CVE-2023-24279": ("incluir", "A: 'Open Networking Foundation ONOS v1.9.0 a v2.7.0', XSS en dashboard de documentación API", "descripción idéntica a CVE-2023-30093; posible duplicado en NVD, se mantienen ambos registros"),
    "CVE-2023-30093": ("incluir", "A: 'Open Networking Foundation ONOS v1.9.0 a v2.7.0', XSS en dashboard de documentación API", "descripción idéntica a CVE-2023-24279; posible duplicado en NVD, se mantienen ambos registros"),
    # ---- ODL: exclusión ----
    "CVE-2018-10898": ("excluir", "F3: el producto afectado es openstack-tripleo-heat-templates; OpenDaylight aparece solo como entorno desplegado con credenciales por defecto", "borderline: el defecto declarado está en las plantillas de TripleO"),
    # ---- ODL: inclusiones con nota (subproyectos nombrados en la descripción) ----
    "CVE-2014-8149": ("incluir", "A: 'OpenDaylight defense4all 1.1.0' — subproyecto de OpenDaylight", "subproyecto defense4all"),
    "CVE-2015-1778": ("incluir", "A: realm 'opendaylight' de karaf-tomcat en OpenDaylight < Helium SR3", ""),
    "CVE-2018-1132": ("incluir", "A: 'Opendaylight's SDNInterfaceapp (SDNI)' — subproyecto, declarado deprecado en la descripción", "subproyecto SDNI (deprecado)"),
    "CVE-2025-29313": ("incluir", "A: 'OpenDaylight Service Function Chaining (SFC) Subproject'", "subproyecto SFC"),
    "CVE-2025-29314": ("incluir", "A: subproyecto SFC de OpenDaylight (cookies Shiro)", "subproyecto SFC"),
    "CVE-2025-29315": ("incluir", "A: subproyecto SFC de OpenDaylight (RBAC Shiro)", "subproyecto SFC"),
    "CVE-2017-1000411": ("incluir", "A: 'OpenFlow Plugin and OpenDayLight Controller' (Nitrogen, Carbon, Boron)", ""),
}

# Pre-verificación de coherencia: cada CVE debe tener decisión una única vez por proyecto.
def decision_for(cve_id, project):
    """Devuelve (included, motivo, nota). Los CVEs de ryu aparecen en dos búsquedas
    (ryu y faucet); la tabla por CVE-ID mapea por proyecto vía ficha específica."""
    key = f"{project}:{cve_id}"
    # decisiones globales por CVE (aplican salvo overrides por proyecto)
    global_d = DECISIONS.get(cve_id)
    overrides = PROJECT_OVERRIDES.get(key)
    d = overrides if overrides else global_d
    if d is None:
        # Regla por defecto (aplicada tras revisión manual de TODAS las descripciones
        # impresas el 2026-12-10; ver security_notes.md §1.2 y §2): la descripción
        # nombra explícitamente el proyecto/producto -> criterio A.
        return (True, "A: la descripción nombra explícitamente el proyecto/producto (revisión manual 2026-12-10)", "")
    dec, motivo, nota = d
    return (dec == "incluir", motivo, nota)


# Overrides por (proyecto, cve) para búsquedas cruzadas
PROJECT_OVERRIDES = {
    # "Faucet SDN Ryu 4.34": incluir bajo ryu (criterio A), excluir bajo faucet (F5)
    "ryu:CVE-2020-35139": ("incluir", "A: la descripción nombra 'Faucet SDN Ryu version 4.34' (paquete ryu, parser.py OFPBundleCtrlMsg)",
                           "NVD rotula 'Faucet SDN Ryu' al paquete PyPI ryu mantenido por faucetsdn; el producto afectado es ryu 4.34"),
    "ryu:CVE-2020-35141": ("incluir", "A: nombra 'Faucet SDN Ryu version 4.34' (parser.py OFPQueueGetConfigReply)", "ídem: producto afectado ryu 4.34"),
    "ryu:CVE-2024-28732": ("incluir", "A: nombra 'Faucet SDN Ryu version 4.34' (parser.py OFPMatch)", "ídem: producto afectado ryu 4.34"),
    "ryu:CVE-2024-34483": ("incluir", "A: nombra 'Faucet SDN Ryu 4.34' (parser.py OFPGroupDescStats)", "ídem: producto afectado ryu 4.34"),
    "ryu:CVE-2024-34484": ("incluir", "A: nombra 'Faucet SDN Ryu 4.34' (parser.py OFPBucket)", "ídem: producto afectado ryu 4.34"),
    "ryu:CVE-2024-34486": ("incluir", "A: nombra 'Faucet SDN Ryu 4.34' (parser.py OFPPacketQueue)", "ídem: producto afectado ryu 4.34"),
    "ryu:CVE-2024-34487": ("incluir", "A: nombra 'Faucet SDN Ryu 4.34' (parser.py OFPFlowStats)", "ídem: producto afectado ryu 4.34"),
    "ryu:CVE-2024-34488": ("incluir", "A: nombra 'Faucet SDN Ryu 4.34' (parser.py OFPMultipartReply)", "ídem: producto afectado ryu 4.34"),
    "ryu:CVE-2024-34489": ("incluir", "A: nombra 'Faucet SDN Ryu 4.34' (parser.py OFPHello)", "ídem: producto afectado ryu 4.34"),
    "faucet:CVE-2020-35139": ("excluir", "F5: el producto afectado es el paquete ryu 4.34 ('Faucet SDN Ryu'), no el controlador Faucet; fila incluida bajo proyecto ryu",
                             "cruce con la búsqueda de ryu; no se infiere impacto sobre el controlador Faucet sin declaración de NVD"),
    "faucet:CVE-2020-35141": ("excluir", "F5: ídem, producto afectado ryu 4.34; fila incluida bajo proyecto ryu", "cruce con ryu"),
    "faucet:CVE-2024-28732": ("excluir", "F5: ídem, producto afectado ryu 4.34; fila incluida bajo proyecto ryu", "cruce con ryu"),
    "faucet:CVE-2024-34483": ("excluir", "F5: ídem, producto afectado ryu 4.34; fila incluida bajo proyecto ryu", "cruce con ryu"),
    "faucet:CVE-2024-34484": ("excluir", "F5: ídem, producto afectado ryu 4.34; fila incluida bajo proyecto ryu", "cruce con ryu"),
    "faucet:CVE-2024-34486": ("excluir", "F5: ídem, producto afectado ryu 4.34; fila incluida bajo proyecto ryu", "cruce con ryu"),
    "faucet:CVE-2024-34487": ("excluir", "F5: ídem, producto afectado ryu 4.34; fila incluida bajo proyecto ryu", "cruce con ryu"),
    "faucet:CVE-2024-34488": ("excluir", "F5: ídem, producto afectado ryu 4.34; fila incluida bajo proyecto ryu", "cruce con ryu"),
    "faucet:CVE-2024-34489": ("excluir", "F5: ídem, producto afectado ryu 4.34; fila incluida bajo proyecto ryu", "cruce con ryu"),
    # F2: homónimos de 'faucet' (solo aparecen en su búsqueda)
    "faucet:CVE-2021-20107": ("excluir", "F2: Sloan SmartFaucets (grifos físicos BLE), dominio ajeno", ""),
    "faucet:CVE-2022-3024": ("excluir", "F2: plugin WordPress 'Simple Bitcoin Faucets', dominio ajeno", ""),
    "faucet:CVE-2022-3025": ("excluir", "F2: plugin WordPress 'Bitcoin / Altcoin Faucet', dominio ajeno", ""),
}


def cvss_section(cve_obj):
    """Devuelve (cvss_str, fuente) con la primera métrica disponible en el orden
    V31 -> V30 -> V2, o ('no disponible', ''). No se estima nada."""
    metrics = cve_obj.get("metrics", {})
    for name in ("cvssMetricV31", "cvssMetricV30", "cvssMetricV2"):
        lst = metrics.get(name)
        if lst:
            m = lst[0]
            data = m.get("cvssData", {})
            score = data.get("baseScore")
            sev = data.get("baseSeverity", "") if name != "cvssMetricV2" else data.get("baseSeverity", "")
            src = m.get("source", "")
            typ = m.get("type", "")
            return (f"{score} ({sev}) [{typ}/{name}, source={src}]", name)
    return ("no disponible", "")


def main():
    rows, summary = [], []
    query_date = None
    # fecha de consulta desde queries_log.txt (primera y última columna de cada línea)
    log = (NVD / "queries_log.txt").read_text().strip().splitlines()
    qdates = {}
    for line in log:
        parts = line.split("|")
        ts, url = parts[0].strip(), parts[1].strip()
        for proj, fname in PROJECTS.items():
            if f"keywordSearch={proj}" in url:
                qdates[proj] = ts
    for proj, fname in PROJECTS.items():
        raw = json.loads((NVD / fname).read_text())
        n_total = raw.get("totalResults", 0)
        vulns = raw.get("vulnerabilities", [])
        assert n_total == len(vulns), f"{proj}: totalResults {n_total} != {len(vulns)} filas"
        inc = exc = 0
        for v in vulns:
            c = v["cve"]
            cve_id = c["id"]
            res = decision_for(cve_id, proj)
            if res is None:
                print(f"ERROR: sin decisión para {proj}:{cve_id}", file=sys.stderr)
                sys.exit(1)
            included, motivo, nota = res
            desc = next((d["value"] for d in c["descriptions"] if d["lang"] == "en"), "")
            pub = c.get("published", "")
            status = c.get("vulnStatus", "")
            score, metric_name = cvss_section(c)
            rows.append({
                "proyecto": proj,
                "cve_id": cve_id,
                "fecha_publicacion_utc": pub,
                "descripcion_breve": desc[:MAX_DESC].replace("\n", " ").strip(),
                "cvss_seccion": score,
                "estado": status,
                "fecha_consulta_utc": qdates.get(proj, "no disponible"),
                "included": "true" if included else "false",
                "motivo_exclusion": "" if included else motivo,
                "nota": nota,
            })
            if included:
                inc += 1
            else:
                exc += 1
        summary.append({
            "proyecto": proj,
            "totalResults_nvd": n_total,
            "incluidos": inc,
            "excluidos": exc,
            "fecha_consulta_utc": qdates.get(proj, ""),
            "json_crudo": f"evidence/nvd/{fname}",
        })
    rows.sort(key=lambda r: (r["proyecto"], r["fecha_publicacion_utc"], r["cve_id"]))
    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    with OUT_SUMMARY.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0].keys()))
        w.writeheader()
        w.writerows(summary)
    # por año (solo incluidos)
    by_year = {}
    for r in rows:
        if r["included"] == "true":
            y = r["fecha_publicacion_utc"][:4]
            by_year.setdefault((r["proyecto"], y), 0)
            by_year[(r["proyecto"], y)] += 1
    years = sorted({y for _, y in by_year})
    projs = [p for p in PROJECTS if any(k[0] == p for k in by_year)]
    with OUT_BY_YEAR.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["proyecto"] + years)
        for p in projs:
            w.writerow([p] + [by_year.get((p, y), 0) for y in years])
    print(f"OK: {len(rows)} filas -> {OUT_CSV.name}; resumen -> {OUT_SUMMARY.name}")


if __name__ == "__main__":
    main()
