#!/usr/bin/env python3
"""X1 · Búsqueda reproducible de literatura (Crossref, arXiv, Semantic Scholar).

Ejecuta las consultas definidas en QUERIES, guarda cada respuesta cruda en
evidence/sources/ y genera search_log.csv + data/processed/search_candidates.json.
Las respuestas se tratan como DATO: solo se extraen metadatos bibliográficos.
"""
import csv
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SOURCES = BASE / "evidence" / "sources"
PROCESSED = BASE / "data" / "processed"
SOURCES.mkdir(parents=True, exist_ok=True)
PROCESSED.mkdir(parents=True, exist_ok=True)

UA = {"User-Agent": "X1-literature-agent/1.0 (mailto:research@example.org)"}
REVIEWED = 10  # resultados revisados por consulta


def fetch(url: str, retries: int = 3):
    req = urllib.request.Request(url, headers=UA)
    for i in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except Exception as e:
            code = getattr(e, "code", None)
            if code == 429 and i < retries - 1:
                time.sleep(8 * (i + 1))
                continue
            raise


def clean(s):
    return re.sub(r"\s+", " ", s or "").strip()


# (query_id, fuente, cadena de búsqueda, objetivo)
QUERIES = [
    ("Q1", "Crossref", "SDN controller benchmarking comparison Ryu ONOS OpenDaylight"),
    ("Q2", "Crossref", "SDN controller performance evaluation OpenFlow methodology"),
    ("Q3", "Crossref", "Faucet SDN controller evaluation"),
    ("Q4", "Crossref", "TeraFlowSDN evaluation performance"),
    ("Q5", "arXiv", "all:os-ken AND all:controller"),
    ("Q6", "arXiv", "all:SDN AND all:controller AND all:comparison AND all:Mininet"),
    ("Q7", "SemanticScholar", "SDN controller benchmarking comparison"),
    ("Q8", "Crossref", "Ryu controller performance throughput latency evaluation"),
    ("Q9", "Crossref", "The Design and Implementation of Open vSwitch"),
    ("Q10", "arXiv", "all:Faucet AND all:SDN"),
    ("Q11", "Crossref", "TeraFlow-SDN cloud-native controller"),
    ("Q12", "arXiv", "all:SDN AND all:controller AND all:benchmarking"),
]


def crossref_search(qid, q):
    url = ("https://api.crossref.org/works?query.bibliographic=" +
           urllib.parse.quote(q) + f"&rows={REVIEWED}&select=DOI,title,author,issued,container-title,type")
    code, text = fetch(url)
    raw = SOURCES / f"crossref_search_{qid}.json"
    raw.write_text(text, encoding="utf-8")
    items = json.loads(text)["message"]["items"]
    cands = []
    for it in items:
        year = (it.get("issued") or {}).get("date-parts", [[None]])[0][0]
        cands.append({
            "doi": it.get("DOI"),
            "title": clean(it.get("title", [""])[0]) if it.get("title") else "",
            "year": year,
            "container": clean(it.get("container-title", [""])[0]) if it.get("container-title") else "",
            "authors": [clean(f"{a.get('given','')} {a.get('family','')}") for a in it.get("author", [])[:4]],
        })
    return code, cands, raw.name


def arxiv_search(qid, q):
    url = ("https://export.arxiv.org/api/query?search_query=" + urllib.parse.quote(q) +
           f"&start=0&max_results={REVIEWED}")
    code, text = fetch(url)
    raw = SOURCES / f"arxiv_search_{qid}.xml"
    raw.write_text(text, encoding="utf-8")
    entries = re.findall(r"<entry>(.*?)</entry>", text, re.S)
    cands = []
    for e in entries:
        def g(tag):
            m = re.search(rf"<{tag}>(.*?)</{tag}>", e, re.S)
            return clean(m.group(1)) if m else ""
        aid = g("id").replace("http://arxiv.org/abs/", "")
        cands.append({
            "doi": None,
            "arxiv": aid,
            "title": g("title"),
            "year": g("published")[:4] or None,
            "container": "arXiv (preprint)",
            "authors": re.findall(r"<name>(.*?)</name>", e)[:4],
        })
    return code, cands, raw.name


def s2_search(qid, q):
    url = ("https://api.semanticscholar.org/graph/v1/paper/search?query=" +
           urllib.parse.quote(q) + f"&limit={REVIEWED}&fields=title,year,venue,externalIds,authors")
    code, text = fetch(url)
    raw = SOURCES / f"s2_search_{qid}.json"
    raw.write_text(text, encoding="utf-8")
    data = json.loads(text)
    cands = []
    for p in data.get("data", []):
        cands.append({
            "doi": (p.get("externalIds") or {}).get("DOI"),
            "s2id": p.get("paperId"),
            "title": clean(p.get("title")),
            "year": p.get("year"),
            "container": clean(p.get("venue") or ""),
            "authors": [a.get("name") for a in p.get("authors", [])[:4]],
        })
    return code, cands, raw.name


def main():
    rows, all_cands = [], {}
    for qid, source, q in QUERIES:
        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        try:
            if source == "Crossref":
                code, cands, raw = crossref_search(qid, q)
            elif source == "arXiv":
                code, cands, raw = arxiv_search(qid, q)
            else:
                code, cands, raw = s2_search(qid, q)
            all_cands[qid] = {"query": q, "source": source, "candidates": cands, "http": code, "evidence": raw}
            rows.append([qid, ts, source, q, len(cands), "; ".join(
                (c["title"][:70] + f" ({c.get('doi') or c.get('arxiv','')})") for c in cands[:3])])
            print(qid, source, code, len(cands), "resultados")
        except Exception as e:
            rows.append([qid, ts, source, q, 0, f"ERROR {type(e).__name__}: {e}"])
            all_cands[qid] = {"query": q, "source": source, "error": f"{type(e).__name__}: {e}"}
            print(qid, source, "ERROR", e)
        time.sleep(2)

    with (BASE / "search_log.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["query_id", "fecha_utc", "fuente", "cadena_busqueda",
                    "resultados_revisados", "resultados_relevantes_top3"])
        w.writerows(rows)
    (PROCESSED / "search_candidates.json").write_text(
        json.dumps(all_cands, indent=2, ensure_ascii=False), encoding="utf-8")
    print("-> search_log.csv y data/processed/search_candidates.json")


if __name__ == "__main__":
    main()
