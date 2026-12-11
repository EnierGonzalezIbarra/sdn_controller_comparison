#!/usr/bin/env python3
"""X1 · Verificación de referencias adicionales encontradas en la búsqueda.

Mismo patrón que verify_seeds.py: descarga la respuesta cruda de Crossref
(REST/DOI), la página de USENIX de NSDI'15 para Open vSwitch, y el resumen
arXiv de 2104.00296. Extrae solo metadatos; nada se inventa.
"""
import json
import re
import sys
import time
import urllib.request
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_seeds import fetch, clean, crossref  # reutiliza helpers (UA, retries)

BASE = Path(__file__).resolve().parent.parent
SOURCES = BASE / "evidence" / "sources"
PROCESSED = BASE / "data" / "processed"

ADDED = [
    ("10.1145/3012426.3015763", "Bailey y Stuart, Faucet: Deploying SDN in the Enterprise (ACM Queue)"),
    ("10.1145/3009828", "Bailey y Stuart, Faucet (CACM)"),
    ("10.1109/netsoft48620.2020.9165377", "Manso et al., controlador cloud-native TeraFlowSDN (NetSoft 2020)"),
    ("10.1109/padsw.2014.7097868", "Khattak et al., Performance evaluation of OpenDaylight (2014)"),
    ("10.1016/j.micpro.2022.104715", "Singh y Kaur, análisis extenso ODL vs ONOS (2022)"),
    ("10.17487/rfc7047", "Pfaff y Davie, RFC 7047 (protocolo OVSDB de Open vSwitch)"),
    ("10.2139/ssrn.5271868", "Montazerolghaem e Imanpour, evaluación de Ryu (SSRN preprint)"),
]

USENIX = "https://www.usenix.org/conference/nsdi15/technical-sessions/presentation/pfaff"
ARXIV_F = "2104.00296"


def usenix(url):
    out = {"url": url, "source": "usenix", "status": None}
    try:
        code, html = fetch(url)
        raw = SOURCES / "usenix_nsdi15_pfaff.html"
        raw.write_text(html, encoding="utf-8")
        m = re.search(r"<title>(.*?)</title>", html, re.S)
        out.update({"status": code, "title": clean(m.group(1)) if m else ""})
        authors = re.findall(r"citation_author\" content=\"([^\"]+)\"", html)
        out["authors"] = authors or re.findall(r"citation_conference_title\" content=\"([^\"]+)\"", html)
        conf = re.findall(r"citation_conference_title\" content=\"([^\"]+)\"", html)
        out["conference"] = conf[0] if conf else ""
        out["year"] = (re.findall(r"citation_publication_date\" content=\"([^\"]+)\"", html) or [None])[0]
    except Exception as e:
        out["error"] = f"{type(e).__name__}: {e}"
    return out


def arxiv_abs(id_):
    out = {"id": f"arXiv:{id_}", "source": "arxiv", "status": None}
    try:
        code, text = fetch(f"https://export.arxiv.org/api/query?id_list={id_}")
        raw = SOURCES / f"arxiv_api_{id_}.xml"
        raw.write_text(text, encoding="utf-8")
        entry = re.search(r"<entry>(.*?)</entry>", text, re.S)
        e = entry.group(1) if entry else text
        def g(tag):
            m = re.search(rf"<{tag}>(.*?)</{tag}>", e, re.S)
            return clean(m.group(1)) if m else ""
        out.update({
            "status": code,
            "title": g("title"),
            "authors": re.findall(r"<name>(.*?)</name>", e)[:6],
            "published": g("published"),
            "summary": g("summary")[:1600],
            "evidence": raw.name,
        })
    except Exception as e:
        out["error"] = f"{type(e).__name__}: {e}"
    return out


def main():
    results = []
    for doi, note in ADDED:
        r = crossref(doi)
        r["note"] = note
        results.append(r)
        print(json.dumps({k: r.get(k) for k in ("doi", "status", "title", "year", "error")}, ensure_ascii=False))
        time.sleep(3)
    u = usenix(USENIX)
    results.append(u)
    print(json.dumps({k: u.get(k) for k in ("url", "status", "title", "authors", "error")}, ensure_ascii=False))
    time.sleep(2)
    a = arxiv_abs(ARXIV_F)
    results.append(a)
    print(json.dumps({k: a.get(k) for k in ("id", "status", "title", "authors", "error")}, ensure_ascii=False))
    (PROCESSED / "added_verification.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    failed = [r.get("doi", r.get("url", r.get("id"))) for r in results if r.get("status") != 200]
    print(f"fallidas: {failed if failed else 'ninguna'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
