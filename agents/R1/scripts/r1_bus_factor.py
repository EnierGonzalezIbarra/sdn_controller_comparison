#!/usr/bin/env python3
"""R1: recalculo INDEPENDIENTE del bus factor de X2 desde agents/X2/data/raw/.
Definicion (C-X2-060): minimo numero de autores (orden descendente por commits)
que acumulan >=50% de los commits de la rama principal en 12 meses.
Ademas: contraprueba excluyendo bots (dependabot/renovate/zumul)."""
import json, os
WS='/home/z/my-project/download/workspace'
RAW=f'{WS}/agents/X2/data/raw'
WINDOW_START='2025-12-10T22:01:24Z'  # ventana declarada por X2 (versions.lock)
BOTS=('dependabot','renovate','zuul')
def busfactor(counts,total):
    acc=0; n=0
    for a,c in sorted(counts.items(), key=lambda kv:-kv[1]):
        acc+=c; n+=1
        if acc>=total/2: return n,a,acc
    return None,None,None
res={}
for proj,fn in [('os-ken','commits_os-ken_clean.json'),('faucet','commits_faucet_clean.json'),
                ('tfs','commits_tfs_clean.json'),('odl','commits_odl_clean.json')]:
    data=json.load(open(f'{RAW}/{fn}'))
    inwin=[c for c in data if c['date']>=WINDOW_START[:10]]  # filtro por fecha (dia) como X2 declara ventana
    counts={}
    for c in inwin: counts[c['author']]=counts.get(c['author'],0)+1
    total=len(inwin)
    bf,top,acc=busfactor(counts,total)
    nobots={a:c for a,c in counts.items() if not any(b in a.lower() for b in BOTS)}
    tb=sum(nobots.values())
    bf2,top2,acc2=busfactor(nobots,tb) if tb else (None,None,None)
    res[proj]={'entries_in_file':len(data),'entries_in_window':total,
               'authors':len(counts),'bus_factor':bf,'top_author':top,'top_commits':acc,
               'detail':sorted(counts.items(),key=lambda kv:-kv[1])[:6],
               'no_bots':{'commits':tb,'authors':len(nobots),'bus_factor':bf2,'top':top2}}
json.dump({'window_start':WINDOW_START,'result':res},open(f'{WS}/agents/R1/data/processed/r1_bus_factor_recalc.json','w'),indent=1)
for p,r in res.items():
    print(f"{p:8s} in_window={r['entries_in_window']:5d} authors={r['authors']:3d} bus_factor={r['bus_factor']} top={r['top_author']}({r['top_commits']}) | sin_bots: commits={r['no_bots']['commits']} authors={r['no_bots']['authors']} bf={r['no_bots']['bus_factor']} top={r['no_bots']['top']}")
    print('   detail:', r['detail'])
