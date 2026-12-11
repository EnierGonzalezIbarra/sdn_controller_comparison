#!/usr/bin/env python3
"""R1: re-verificacion en vivo de las cifras clave de X2 contra fuentes primarias.
Codigo propio (no el de X2). Guarda cada respuesta cruda en agents/R1/evidence/live/."""
import json, os, subprocess, time, re, urllib.request
WS='/home/z/my-project/download/workspace'; EVD=f'{WS}/agents/R1/evidence/live'
os.makedirs(EVD,exist_ok=True)
UA={'User-Agent':'R1-reviewer/1.0'}
def fetch(url,fn,tries=2,destiny=None):
    for i in range(tries):
        try:
            req=urllib.request.Request(url,headers=UA)
            d=urllib.request.urlopen(req,timeout=40).read()
            p=f'{EVD}/{destiny}/{fn}' if destiny else f'{EVD}/{fn}'
            open(p,'wb').write(d); return d
        except Exception as e:
            if i==tries-1: return None
            time.sleep(2)
def jget(url,fn): 
    d=fetch(url,fn); return json.loads(d) if d else None
R={}
# --- PyPI ---
for proj,key in [('ryu','ryu_pypi'),('os-ken','osken_pypi')]:
    j=jget(f'https://pypi.org/pypi/{proj}/json',f'{key}.json')
    if j:
        v=j['info']['version']; rel=j['releases'].get(v,[])
        up=min((u['upload_time'] for u in rel), default=None) if rel else None
        R[key]={'version':v,'first_upload_of_version':up,'requires_python':j['info'].get('requires_python')}
# --- GitHub API (cupo limitado; solo endpoints clave) ---
gh=[('faucetsdn/ryu','master','ryu_lastcommit'),('faucetsdn/faucet','main','faucet_lastcommit'),
    ('openstack/os-ken','master','osken_lastcommit'),('opennetworkinglab/onos','master','onos_lastcommit')]
for repo,br,key in gh:
    j=jget(f'https://api.github.com/repos/{repo}/commits?sha={br}&per_page=1',f'{key}_github_api.json')
    if isinstance(j,list) and j:
        c=j[0]; R[key]={'sha':c['sha'][:12],'author_date':c['commit']['author']['date'],
                        'committer_date':c['commit']['committer']['date'],'msg':c['commit']['message'].split('\n')[0][:80]}
    time.sleep(1)
for repo,key in [('faucetsdn/ryu','ryu_repo'),('faucetsdn/faucet','faucet_repo'),('openstack/os-ken','osken_repo'),('opennetworkinglab/onos','onos_repo')]:
    j=jget(f'https://api.github.com/repos/{repo}',f'{key}_github_api.json')
    if j: R[key]={'license_spdx':(j.get('license') or {}).get('spdx_id'),'pushed_at':j.get('pushed_at'),'default_branch':j.get('default_branch')}
    time.sleep(1)
j=jget('https://api.github.com/repos/faucetsdn/faucet/releases?per_page=5','faucet_releases_github_api.json')
if isinstance(j,list) and j: R['faucet_releases']=[{'tag':r['tag_name'],'published_at':r['published_at']} for r in j]
# --- git ls-remote (sin cupo) ---
for name,url in [('ryu','https://github.com/faucetsdn/ryu'),('osken','https://github.com/openstack/os-ken'),
                 ('faucet','https://github.com/faucetsdn/faucet'),('onos','https://github.com/opennetworkinglab/onos')]:
    try:
        out=subprocess.run(['git','ls-remote','--tags',url],capture_output=True,text=True,timeout=60).stdout
        open(f'{EVD}/r1_lsremote_{name}.txt','w').write(out)
        R[f'lsremote_{name}']=dict(l.split('\t') for l in out.strip().split('\n') if '\t' in l)
    except Exception as e: R[f'lsremote_{name}']={'error':str(e)}
# --- Maven Central ---
d=fetch('https://repo1.maven.org/maven2/org/onosproject/onos-api/maven-metadata.xml','onos_maven_metadata.xml')
if d: R['onos_maven']={'latest':re.search(rb'<latest>([^<]+)',d).group(1).decode(),'release':re.search(rb'<release>([^<]+)',d).group(1).decode(),'lastUpdated':re.search(rb'<lastUpdated>([^<]+)',d).group(1).decode()}
# --- GitLab ETSI (TFS) ---
GL='https://labs.etsi.org/rep/api/v4/projects/tfs%2Fcontroller'
j=jget(f'{GL}/repository/tags','r1_tfs_tags.json')
if isinstance(j,list) and j: R['tfs_tags']=[{'name':t['name'],'created_at':t.get('created_at'),'commit':(t.get('commit') or {}).get('id')} for t in j[:5]]
j=jget(f'{GL}/repository/commits?ref_name=develop&per_page=1','r1_tfs_lastcommit_develop.json')
if isinstance(j,list) and j: R['tfs_lastcommit_develop']={'id':j[0]['id'][:8],'created_at':j[0]['created_at'],'author':j[0].get('author_name')}
j=jget(f'{GL}/repository/languages','r1_tfs_languages.json')
if j: R['tfs_languages']=j
d=fetch(f'{GL}/repository/files/LICENSE/raw?ref=master','tfs_license_master.txt')
if d: R['tfs_license_head']=d.decode(errors='replace').split('\n')[0]
# --- docs / raw files ---
for name,url in [('ryu_readme','https://raw.githubusercontent.com/faucetsdn/ryu/master/README.rst'),
                 ('osken_readme','https://raw.githubusercontent.com/openstack/os-ken/master/README.rst'),
                 ('faucet_readme','https://raw.githubusercontent.com/faucetsdn/faucet/main/README.rst'),
                 ('faucet_requirements','https://raw.githubusercontent.com/faucetsdn/faucet/main/requirements.txt'),
                 ('faucet_setup','https://raw.githubusercontent.com/faucetsdn/faucet/main/setup.py'),
                 ('ryu_setup_cfg','https://raw.githubusercontent.com/faucetsdn/ryu/master/setup.cfg'),
                 ('onos_readme','https://raw.githubusercontent.com/opennetworkinglab/onos/master/README.md')]:
    d=fetch(url,f'{name}.txt')
    if d: R[name+'_head']=d.decode(errors='replace')[:400]
for name,url in [('odl_downloads','https://docs.opendaylight.org/en/latest/downloads.html'),
                 ('odl_release_notes','https://docs.opendaylight.org/en/latest/release-notes/index.html'),
                 ('tfs_sbis','https://tfs.etsi.org/documentation/v8.0.0/supported_sbis_and_network_elements/'),
                 ('tfs_nbis','https://tfs.etsi.org/documentation/v8.0.0/supported_nbis/')]:
    d=fetch(url,f'{name}.html')
    if d: R[name+'_bytes']=len(d)
json.dump(R,open(f'{WS}/agents/R1/data/processed/r1_x2_live_checks.json','w'),indent=1)
print(json.dumps(R,indent=1)[:4000])
