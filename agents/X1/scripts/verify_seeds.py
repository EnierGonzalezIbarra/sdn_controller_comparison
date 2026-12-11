#!/usr/bin/env python3
"""X1 · Verificación de referencias semilla vía Crossref / arXiv / RFC-editor.

Guarda cada respuesta cruda en evidence/sources/ y un resumen en
data/processed/seed_verification.json. No inventa nada: extrae solo lo que
devuelve la API. Si una descarga falla, lo registra y sigue.
"""
import json
import re
import sys
import time
import urllib.request
import urllib.error
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent          # agents/X1
SOURCES = BASE / "evidence" / "sources"
PROCESSED = BASE / "data" / "processed"
SOURCES.mkdir(parents=True, exist_ok=True)
PROCESSED.mkdir(parents=True, exist_ok=True)

UA = {"User-Agent": "X1-literature-agent/1.0 (mailto:research@example.org)"}
RET = 20  # segundos de timeout

DOIS = [
    ("10.1145/1868447.1868466", "Lantz et al., Mininet (HotNets-XIX)"),
    ("10.1145/2620728.2620744", "Berde et al., ONOS (SIGCOMM demo)"),
    ("10.3390/electronics11172715", "Gupta et al. 2022 (Electronics)"),
    ("10.1145/2807591.2807644", "Hoefler y Belli (SC15)"),
    ("10.1145/1297027.1297033", "Georges et al. (OOPSLA 2007)"),
    ("10.1109/JPROC.2014.2371999", "Kreutz et al. (Proc. IEEE)"),
    ("10.1145/3421764", "Zhu et al. (ACM CSUR)"),
]
ARXIV_ID = "2609.35585"
RFC = "8456"


def fetch(url: str, binary: bool = False, retries: int = 3):
    req = urllib.request.Request(url, headers=UA)
    for i in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=RET) as r:
                data = r.read()
                return (r.status, data if binary else data.decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < retries - 1:
                time.sleep(6 * (i + 1))
                continue
            raise
    raise RuntimeError("unreachable")


def clean(s):
    return re.sub(r"\s+", " ", s or "").strip()


def crossref(doi: str):
    out = {"doi": doi, "source": "crossref", "status": None}
    try:
        code, text = fetch(f"https://api.crossref.org/works/{doi}")
        raw = SOURCES / f"crossref_{doi.replace('/', '_')}.json"
        raw.write_text(text, encoding="utf-8")
        msg = json.loads(text)["message"]
        authors = []
        for a in msg.get("author", []):
            authors.append(f"{clean(a.get('given'))} {clean(a.get('family'))}".strip())
        out.update({
            "status": code,
            "title": clean(msg.get("title", [""])[0]) if msg.get("title") else "",
            "container": clean((msg.get("container-title") or [""])[0]),
            "authors": authors,
            "year": (msg.get("published-print") or msg.get("published-online") or
                     msg.get("issued") or {}).get("date-parts", [[None]])[0][0],
            "type": msg.get("type"),
            "evidence": raw.name,
        })
    except Exception as e:
        out["error"] = f"{type(e).__name__}: {e}"
    return out


def arxiv(id_: str):
    out = {"id": f"arXiv:{id_}", "source": "arxiv", "status": None}
    try:
        code, text = fetch(f"https://export.arxiv.org/api/query?id_list={id_}")
        raw = SOURCES / f"arxiv_api_{id_}.xml"
        raw.write_text(text, encoding="utf-8")
        def grab(tag):
            m = re.search(rf"<{tag}>(.*?)</{tag}>", text, re.S)
            return clean(m.group(1)) if m else ""
        entry = re.search(r"<entry>(.*?)</entry>", text, re.S)
        entry_text = entry.group(1) if entry else text
        def grab_e(tag):
            m = re.search(rf"<{tag}>(.*?)</{tag}>", entry_text, re.S)
            return clean(m.group(1)) if m else ""
        out.update({
            "status": code,
            "title": grab_e("title").replace("\n", " "),
            "authors": re.findall(r"<name>(.*?)</name>", text),
            "published": grab("published"),
            "updated": grab("updated"),
            "summary": grab_e("summary")[:1500],
            "abs_url": f"https://arxiv.org/abs/{id_}",
            "evidence": raw.name,
        })
        # Página abs como evidencia adicional
        try:
            code2, html = fetch(f"https://arxiv.org/abs/{id_}")
            (SOURCES / f"arxiv_abs_{id_}.html").write_text(html, encoding="utf-8")
            m = re.search(r"<title>(.*?)</title>", html, re.S)
            out["abs_title"] = clean(m.group(1)) if m else ""
            out["abs_status"] = code2
        except Exception as e:
            out["abs_error"] = f"{type(e).__name__}: {e}"
    except Exception as e:
        out["error"] = f"{type(e).__name__}: {e}"
    return out


def rfc(n: str):
    out = {"id": f"RFC {n}", "source": "rfc-editor", "status": None}
    try:
        code, text = fetch(f"https://www.rfc-editor.org/rfc/rfc{n}.txt")
        raw = SOURCES / f"rfc{n}.txt"
        raw.write_text(text, encoding="utf-8")
        head = text[:4000]
        title = ""
        m = re.search(r"((?:^\s{2,}\S.*\n)+)\s*Abstract", head, re.M)
        if m:
            lines = [ln.strip() for ln in m.group(1).strip().split("\n") if ln.strip()]
            # el título son las dos últimas líneas indentadas antes de «Abstract»
            title = clean(" ".join(lines[-2:] if len(lines) >= 2 else lines))
        authors = re.findall(r"^\s{10}([A-Z][^\n]+?)\s*$", head, re.M)
        mcat = re.search(r"Category:\s*(.+)", head)
        out.update({
            "status": code,
            "title": title,
            "header_authors": [clean(a) for a in authors[:12]],
            "category": clean(mcat.group(1)) if mcat else "",
            "abstract": clean(re.search(r"Abstract\n\n\s*(.+?)\n\n", head, re.S).group(1)) if re.search(r"Abstract\n\n\s*(.+?)\n\n", head, re.S) else "",
            "evidence": raw.name,
        })
    except Exception as e:
        out["error"] = f"{type(e).__name__}: {e}"
    return out


def main():
    results = {"crossref": [], "arxiv": None, "rfc": None, "retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    for doi, note in DOIS:
        r = crossref(doi)
        r["note"] = note
        results["crossref"].append(r)
        print(json.dumps({k: r.get(k) for k in ("doi", "status", "title", "year", "error")}, ensure_ascii=False))
        time.sleep(1)
    results["arxiv"] = arxiv(ARXIV_ID)
    print(json.dumps({k: results["arxiv"].get(k) for k in ("id", "status", "title", "published", "error", "abs_error")}, ensure_ascii=False))
    time.sleep(1)
    results["rfc"] = rfc(RFC)
    print(json.dumps({k: results["rfc"].get(k) for k in ("id", "status", "title", "category", "error")}, ensure_ascii=False))
    out_path = PROCESSED / "seed_verification.json"
    out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"resumen -> {out_path}")
    failed = ([r["doi"] for r in results["crossref"] if r.get("status") != 200] +
              ([results["arxiv"]["id"]] if results["arxiv"].get("status") != 200 else []) +
              ([results["rfc"]["id"]] if results["rfc"].get("status") != 200 else []))
    print(f"fallidas: {failed if failed else 'ninguna'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
