#!/usr/bin/env python3
"""R1: re-verificacion en vivo de agents/X1/references.bib (reproduce, no confies).
Parser BibTeX propio, semilla fija random.seed(7) para la muestra >=25%,
comparacion titulo/autores/apellido/año contra el registro vivo."""
import json, re, random, time, os, sys, urllib.request, hashlib
WS='/home/z/my-project/download/workspace'
BIB=f'{WS}/agents/X1/references.bib'
OUT=f'{WS}/agents/R1/data/processed/r1_refs_verification.json'
EVD=f'{WS}/agents/R1/evidence/crossref_redownload'
os.makedirs(EVD,exist_ok=True)

def parse_bib(text):
    entries={}
    for m in re.finditer(r'@(\w+)\s*\{\s*([^,\s]+)\s*,(.*?)\n\}', text, re.S):
        typ,key,body=m.group(1).lower(),m.group(2),m.group(3)
        fields={}
        for fm in re.finditer(r'(\w[\w-]*)\s*=\s*[{"](.*?)[}"]\s*,?\s*\n(?=\s*\w[\w-]*\s*=|\s*\})', body, re.S):
            fields[fm.group(1).lower()]=re.sub(r'\s+',' ',fm.group(2)).strip()
        entries[key]={'type':typ,**fields}
    return entries

def get(url, fn=None, tries=3):
    for i in range(tries):
        try:
            req=urllib.request.Request(url, headers={'User-Agent':'R1-reviewer/1.0 (mailto:review@example.org)'})
            d=urllib.request.urlopen(req, timeout=30).read()
            if fn: open(f'{EVD}/{fn}','wb').write(d)
            return d
        except Exception as e:
            if i==tries-1: raise
            time.sleep(2*(i+1))

def norm(s): return re.sub(r'[^a-z0-9]','',s.lower())

def surname_family(author_field):
    # bib 'Last, First and ...' -> list of surnames
    out=[]
    for a in re.split(r'\s+and\s+', author_field.replace('{','').replace('}','')):
        a=a.strip()
        if ',' in a: out.append(norm(a.split(',')[0]))
        elif a: out.append(norm(a.split()[-1]))
    return out

bib=parse_bib(open(BIB).read())
print(f'entries in bib: {len(bib)}')
SEEDS=['lantz2010','berde2014','gupta2022','hoefler2015','georges2007','kreutz2015','zhu2021','chakkour2026','rfc8456']
others=sorted(k for k in bib if k not in SEEDS)
random.seed(7)
sample=sorted(random.sample(others, 7))
print('seed(7) sample of non-seed entries:', sample)
todo=sorted(set(SEEDS+sample))
# close 100%: also fetch remaining non-seed entries via curl (documented in commands.log)
rest=[k for k in bib if k not in todo]

results=[]
for key in todo:
    e=bib[key]
    doi=e.get('doi',''); url=e.get('url','')
    rec=None; src=None; status='ok'
    try:
        if key=='rfc8456':
            d=get('https://www.rfc-editor.org/rfc/rfc8456.txt','r1_rfc8456_header.txt')
            head=d.decode('utf-8',errors='replace')[:1200]
            t=norm(re.search(r'Benchmarking Methodology[^\n]*', head).group(0)) if re.search(r'Benchmarking Methodology', head) else ''
            rec={'title_ok':'benchmarkingmethodology' in t, 'header_year':'October 2018' in head,
                 'authors':['bhuvaneswaran','basil','tassinari','manral','banks'],
                 'authors_ok':[a in norm(head) for a in ['bhuvaneswaran','basil','tassinari','manral','banks']]}
            src='rfc-editor.org/rfc/rfc8456.txt'
        elif key in ('chakkour2026','zhu2019','gordon2021'):
            aid={'chakkour2026':'2609.35585','zhu2019':'1902.04491','gordon2021':'2104.00296'}[key]
            d=get(f'http://export.arxiv.org/api/query?id_list={aid}',f'r1_arxiv_{aid.replace(".","_")}.xml')
            x=d.decode()
            tit=re.search(r'<title>(.*?)</title>\s*<summary>', x, re.S)
            title=tit.group(1).strip().replace('\n',' ') if tit else ''
            authors=re.findall(r'<name>([^<]+)</name>', x)
            pub=re.search(r'<published>([^<]+)</published>', x)
            ok_t = norm(e['title'])[:40] in norm(title) or norm(title)[:40] in norm(e['title'])
            fam=surname_family(e.get('author',''))
            ok_a = all(any(norm(a)==f for a in authors) or f in norm(' '.join(authors)) for f in fam)
            yr=e.get('year'); ok_y = bool(pub) and pub.group(1)[:4]==str(yr)
            rec={'title':title,'authors':authors,'published':pub.group(1) if pub else None,
                 'title_ok':ok_t,'authors_ok':ok_a,'year_ok':ok_y}
            src=f'export.arxiv.org id_list={aid}'
        elif doi:
            d=get(f'https://api.crossref.org/works/{doi}', f"r1_crossref_{doi.replace('.','_').replace('/','_')}.json")
            j=json.loads(d)['message']
            cr_title=(j.get('title') or [''])[0]
            cr_auth=[norm(a.get('family','')) for a in j.get('author',[])]
            fam=surname_family(e.get('author',''))
            years=(j.get('issued',{}).get('date-parts') or [[None]])[0]
            rec={'crossref_title':cr_title,'crossref_authors':cr_auth,'issued':years,
                 'container':(j.get('container-title') or [''])[0],
                 'title_ok':norm(e['title'])[:30] in norm(cr_title) or norm(cr_title)[:30] in norm(e['title']),
                 'authors_ok':all(f in cr_auth for f in fam),
                 'year_ok': str(e.get('year')) in [str(y) for y in years if y]}
            src=f'api.crossref.org/works/{doi}'
        elif url:
            d=get(url, 'r1_'+re.sub(r'[^a-z0-9]','_',url)[-60:]+'.html')
            h=d.decode('utf-8',errors='replace')
            ok_t=norm(e['title'])[:25] in norm(h)
            fam=surname_family(e.get('author',''))
            ok_a=all(f in norm(h) for f in fam)
            rec={'page_title_ok':ok_t,'authors_in_page':ok_a,'fetched_bytes':len(h)}
            src=url
    except Exception as ex:
        status=f'ERROR: {ex}'; rec=None; src=None
    results.append({'key':key,'is_seed':key in SEEDS,'source':src,'status':status,'bib':{k:e.get(k) for k in ('title','author','year','doi','url')},'record':rec})
    time.sleep(1)

ok=[r for r in results if r['status']=='ok' and r['record'] and all(v for k,v in r['record'].items() if k.endswith('_ok') or k=='authors_in_page')]
json.dump({'seed':7,'bib_entry_count':len(bib),'seeds':SEEDS,'sample_seed7':sample,'not_live_fetched':rest,'results':results,
           'summary':{'fetched':len(results),'all_ok':len(ok)}}, open(OUT,'w'), indent=1)
print(json.dumps({'fetched':len(results),'all_ok':len(ok),'details':[(r['key'],r['status'], None if not r['record'] else {k:v for k,v in r['record'].items() if k.endswith('_ok') or k=='authors_in_page'}) for r in results]}, indent=1))
