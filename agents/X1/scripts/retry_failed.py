#!/usr/bin/env python3
"""X1 · Reintento de consultas que fallaron por límite de peticiones (429).

Vuelve a ejecutar las consultas indicadas, con esperas más largas, y fusiona
los resultados con search_log.csv y data/processed/search_candidates.json.
"""
import csv
import json
import sys
import time
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import search_refs as S  # reutiliza QUERIES y las funciones de búsqueda

BASE = S.BASE
FAILED = sys.argv[1].split(",") if len(sys.argv) > 1 else []


def main():
    log_path = BASE / "search_log.csv"
    with log_path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    cands_path = BASE / "data" / "processed" / "search_candidates.json"
    all_cands = json.loads(cands_path.read_text(encoding="utf-8"))

    for qid, source, q, _target in [(a, b, c, None) for a, b, c, *_ in S.QUERIES if a in FAILED]:
        time.sleep(20)
        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        try:
            if source == "Crossref":
                code, cands, raw = S.crossref_search(qid, q)
            elif source == "arXiv":
                code, cands, raw = S.arxiv_search(qid, q)
            else:
                code, cands, raw = S.s2_search(qid, q)
            all_cands[qid] = {"query": q, "source": source, "candidates": cands, "http": code, "evidence": raw}
            new_row = [qid, ts, source, q, len(cands), "; ".join(
                (c["title"][:70] + f" ({c.get('doi') or c.get('arxiv','')})") for c in cands[:3])]
            print(qid, "OK", code, len(cands))
        except Exception as e:
            new_row = [qid, ts, source, q, 0, f"ERROR {type(e).__name__}: {e}"]
            all_cands[qid] = {"query": q, "source": source, "error": f"{type(e).__name__}: {e}"}
            print(qid, "ERROR", e)
        rows = [r for r in rows if r and r[0] != qid] + [new_row]

    with log_path.open("w", newline="", encoding="utf-8") as f:
        f.truncate()
        w = csv.writer(f)
        rows = sorted(rows[1:], key=lambda r: r[0]) if rows and rows[0][0] == "query_id" else rows
        w.writerow(["query_id", "fecha_utc", "fuente", "cadena_busqueda",
                    "resultados_revisados", "resultados_relevantes_top3"])
        for r in rows:
            w.writerow(r)
    cands_path.write_text(json.dumps(all_cands, indent=2, ensure_ascii=False), encoding="utf-8")
    print("-> fusionado en search_log.csv y search_candidates.json")


if __name__ == "__main__":
    main()
