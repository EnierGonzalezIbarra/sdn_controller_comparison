#!/usr/bin/env python3
"""R5 (revisor): re-verificación de la muestra de CVEs de X8 contra la API 2.0 de NVD.

Semilla fija: 20261210. Muestra: 12 filas included=true (incluye 4 del caso singular
«Faucet SDN Ryu version 4.34») + 5 filas included=false, de cve_history.csv de X8.
Para cada CVE: GET .../cves/2.0?cveId=<id>, guarda JSON en evidence/nvd/ y compara
fecha de publicación, estado, severidad (convención V31→V30→V2) y descripción
contra las filas de X8. Salida: evidence/logs/nvd_cve_recheck.log + data/processed/.
"""
import csv, json, subprocess, time, os
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
X8 = Path("/home/z/my-project/download/workspace/agents/X8")

SEED = 20261210  # semilla fija del revisor (documentada en reviews/R5-on-X8-v1.md)

# Muestra seleccionada aleatoriamente con random.seed(SEED) (ver evidence/logs/sample_selection.txt)
MUESTRA = ['CVE-2024-34486','CVE-2023-41591','CVE-2024-46943','CVE-2024-46942','CVE-2022-29608',
           'CVE-2019-11189','CVE-2018-1078','CVE-2024-53423','CVE-2024-28732','CVE-2024-34489',
           'CVE-2024-34483','CVE-2024-34487','CVE-2020-35139','CVE-2026-92862','CVE-2024-48809']

rows_x8 = {}
for r in csv.DictReader(open(X8 / "cve_history.csv")):
    rows_x8.setdefault(r['cve_id'], []).append(r)

out = []
for cid in MUESTRA:
    dest = BASE / "evidence" / "nvd" / f"{cid}.json"
    url = f"https://services.nvd.nist.gov/rest/json/cves/2.0?cveId={cid}"
    r = subprocess.run(["curl", "-sS", "-m", "60", "-o", str(dest), "-w", "%{http_code}", url],
                       capture_output=True, text=True)
    http = r.stdout.strip()
    time.sleep(6)
    d = json.load(open(dest))
    v = d['vulnerabilities'][0]['cve']
    pub, status = v['published'], v['vulnStatus']
    desc = next(x for x in v['descriptions'] if x['lang'] == 'en')['value']
    sev, src, used = None, None, None
    for key in ('cvssMetricV31', 'cvssMetricV30', 'cvssMetricV2'):
        if key in v.get('metrics', {}):
            m = v['metrics'][key][0]
            sev = m['cvssData'].get('baseScore'); src = m.get('type'); used = key
            break
    rec = {'cve_id': cid, 'http': http, 'nvd_published': pub, 'nvd_status': status,
           'nvd_sev': sev, 'nvd_metric': f'{src}/{used}' if used else None, 'nvd_desc': desc[:220],
           'filas_x8': []}
    for row in rows_x8.get(cid, []):
        ok_pub = row['fecha_publicacion_utc'] == pub
        ok_est = row['estado'] == status
        ok_sev = str(sev) in row['cvss_seccion']
        ok_desc = desc[:220].rstrip('.') in (row['descripcion_breve'] + '.')
        rec['filas_x8'].append({'proyecto': row['proyecto'], 'included': row['included'],
                                'coincide_pub': ok_pub, 'coincide_estado': ok_est,
                                'coincide_sev': ok_sev, 'coincide_desc': ok_desc})
    rec['veredicto'] = 'COINCIDE' if all(f[k] for f in rec['filas_x8'] for k in
                          ('coincide_pub','coincide_estado','coincide_sev','coincide_desc')) else 'REVISAR'
    out.append(rec)
    time.sleep(2)

dest = BASE / "data" / "processed" / "nvd_recheck_summary.csv"
with open(dest, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['cve_id','http','nvd_published','nvd_status','nvd_sev',
                                      'nvd_metric','nvd_desc','filas_x8','veredicto'])
    w.writeheader()
    for rec in out:
        rec2 = dict(rec); rec2['filas_x8'] = json.dumps(rec['filas_x8'])
        w.writerow(rec2)
print(f"{len(out)} CVEs re-verificados -> {dest}")
bad = [r['cve_id'] for r in out if r['veredicto'] != 'COINCIDE']
print("No coinciden:", bad if bad else "ninguno")
