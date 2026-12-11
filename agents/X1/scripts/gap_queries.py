#!/usr/bin/env python3
"""X1 · Consultas adicionales dirigidas a la brecha (os-ken, Faucet, TeraFlowSDN)."""
import csv
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import search_refs as S

EXTRA = [
    ("Q13", "Crossref", "os-ken controller"),
    ("Q14", "arXiv", "all:TeraFlowSDN"),
    ("Q15", "Crossref", "comparison of SDN controllers Ryu os-ken Faucet ONOS OpenDaylight TeraFlowSDN"),
    ("Q16", "arXiv", "all:openvswitch AND all:Faucet AND all:controller"),
]


def main():
    log_path = S.BASE / "search_log.csv"
    with log_path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    cands_path = S.BASE / "data" / "processed" / "search_candidates.json"
    all_cands = json.loads(cands_path.read_text(encoding="utf-8"))

    for qid, source, q in EXTRA:
        time.sleep(15)
        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        try:
            if source == "Crossref":
                code, cands, raw = S.crossref_search(qid, q)
            else:
                code, cands, raw = S.arxiv_search(qid, q)
            all_cands[qid] = {"query": q, "source": source, "candidates": cands, "http": code, "evidence": raw}
            row = [qid, ts, source, q, len(cands), "; ".join(
                (c["title"][:70] + f" ({c.get('doi') or c.get('arxiv','')})") for c in cands[:3])]
            print(qid, "OK", code, len(cands))
        except Exception as e:
            row = [qid, ts, source, q, 0, f"ERROR {type(e).__name__}: {e}"]
            all_cands[qid] = {"query": q, "source": source, "error": f"{type(e).__name__}: {e}"}
            print(qid, "ERROR", e)
        rows = [r for r in rows if r and r[0] != qid] + [row]

    with log_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["query_id", "fecha_utc", "fuente", "cadena_busqueda",
                    "resultados_revisados", "resultados_relevantes_top3"])
        for r in sorted(rows[1:], key=lambda r: r[0]):
            w.writerow(r)
    cands_path.write_text(json.dumps(all_cands, indent=2, ensure_ascii=False), encoding="utf-8")
    print("-> search_log.csv actualizado")


if __name__ == "__main__":
    main()
