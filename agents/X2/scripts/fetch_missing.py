#!/usr/bin/env python3
"""X2 · Segunda pasada: obtiene los elementos que fallaron en la primera corrida
por agotamiento del rate limit de api.github.com (60 req/h sin autenticar).

Solicitudes objetivo (≈20 en total, dentro del presupuesto):
  1. Ryu: último commit de master + commits de los últimos 12 meses.
  2. Faucet: último commit de main, tags y releases (metadatos que faltan).
  3. os-ken: commits de los últimos 12 meses (sin parámetro `since`, que devolvió
     HTTP 422; se pagina desde HEAD y se filtra por fecha >= cutoff).
  4. ODL mirror opendaylight/yangtools: commits de los últimos 12 meses.

Todo se guarda crudo en data/raw/ o evidence/. Sin autenticación. Fechas UTC.
"""
import datetime as dt
import json
import time
from pathlib import Path

import requests

BASE = Path(__file__).resolve().parent.parent
EV = BASE / "evidence"
RAW = BASE / "data" / "raw"
EV.mkdir(exist_ok=True); RAW.mkdir(parents=True, exist_ok=True)

NOW = dt.datetime.now(dt.timezone.utc)
CUTOFF = (NOW - dt.timedelta(days=365))
S = requests.Session()
S.headers["User-Agent"] = "X2-audit-sdn-2026-pass2 (research; python-requests)"
S.headers["Accept"] = "application/vnd.github+json"


def get(url, dest=None, params=None):
    for i in range(3):
        try:
            r = S.get(url, params=params, timeout=45)
        except requests.RequestException as e:
            print(f"[warn] {url} excepción: {e}"); time.sleep(5); continue
        if r.status_code == 200:
            if dest: dest.write_bytes(r.content)
            return r
        if r.status_code in (403, 429):
            reset = r.headers.get("X-RateLimit-Reset")
            wait = max(int(reset) - int(NOW.timestamp()) + 2, 15) if reset else 60
            print(f"[warn] {url} -> 403/429; espero {wait} s (intento {i+1}/3)")
            time.sleep(min(wait, 600)); continue
        print(f"[warn] {url} -> HTTP {r.status_code}")
        return r
    return r


def gh_commits_since(repo, dest_prefix, since=None, max_pages=30):
    """Descarga páginas de commits; con since usa el parámetro; si no, pagina
    desde HEAD y para cuando el commit es anterior al cutoff."""
    out, page = [], 1
    while page <= max_pages:
        raw_file = RAW / f"{dest_prefix}_p{page:02d}.json"
        r = get(f"https://api.github.com/repos/{repo}/commits",
                dest=raw_file,
                params={"per_page": 100, "page": page, **({"since": since} if since else {})})
        if r.status_code != 200:
            return out, page, r.status_code
        batch = r.json()
        if not since:
            keep = [c for c in batch
                    if dt.datetime.fromisoformat(
                        c["commit"]["author"]["date"].replace("Z", "+00:00")) >= CUTOFF]
            out.extend(keep)
            if len(batch) < 100 or len(keep) < len(batch):
                break
        else:
            out.extend(batch)
            if len(batch) < 100:
                break
        page += 1
        time.sleep(0.8)
    return out, page, 200


def clean(commits):
    return [{"date": c["commit"]["author"]["date"],
             "author": (c.get("author") or {}).get("login") or c["commit"]["author"]["name"]}
            for c in commits]


print(f"[pass2] UTC = {NOW.isoformat()} | cutoff 12m = {CUTOFF.isoformat()}")

# 1. Ryu --------------------------------------------------------------------
r = get("https://api.github.com/repos/faucetsdn/ryu/commits",
        dest=EV / "ryu_lastcommit.json", params={"per_page": 1})
if r.status_code == 200 and r.json():
    c = r.json()[0]["commit"]
    (EV / "ryu_lastcommit_summary.json").write_text(json.dumps(
        {"sha": r.json()[0]["sha"], "date": c["committer"]["date"],
         "author": c["author"]["name"], "message": c["message"].splitlines()[0]}, indent=1))
    print("[ryu] último commit:", r.json()[0]["sha"][:12], c["committer"]["date"])
time.sleep(0.5)
commits, pages, code = gh_commits_since("faucetsdn/ryu", "commits_ryu",
                                        since=CUTOFF.strftime("%Y-%m-%dT%H:%M:%SZ"))
print(f"[ryu] commits 12m = {len(commits)} (páginas={pages}, HTTP {code})")
if code == 200:
    (RAW / "commits_ryu_clean.json").write_text(json.dumps(clean(commits), indent=1))
time.sleep(0.5)

# 2. Faucet -----------------------------------------------------------------
for name, url, params in (
    ("faucet_lastcommit.json", "https://api.github.com/repos/faucetsdn/faucet/commits", {"per_page": 1}),
    ("faucet_tags.json", "https://api.github.com/repos/faucetsdn/faucet/tags", {"per_page": 100}),
    ("faucet_releases.json", "https://api.github.com/repos/faucetsdn/faucet/releases", {"per_page": 100}),
):
    r = get(url, dest=EV / name, params=params)
    print(f"[faucet] {name} HTTP {r.status_code}")
    time.sleep(0.5)

# 3. os-ken (sin `since`: HTTP 422 en la primera pasada) ---------------------
commits, pages, code = gh_commits_since("openstack/os-ken", "commits_os-ken", since=None)
print(f"[os-ken] commits 12m = {len(commits)} (páginas={pages}, HTTP {code})")
if code == 200:
    (RAW / "commits_os-ken_clean.json").write_text(json.dumps(clean(commits), indent=1))
    # evidencia del commit de eliminación de eventlet (plan v1: 16-nov-2026)
    ev = [c["commit"]["author"]["date"] + " " + c["commit"]["message"].splitlines()[0]
          for c in commits if "eventlet" in c["commit"]["message"].lower()]
    if ev:
        (EV / "osken_eventlet_commits.txt").write_text("\n".join(ev))
        print("[os-ken] commits con 'eventlet' en el mensaje:", len(ev))
time.sleep(0.5)

# 4. ODL mirror yangtools ----------------------------------------------------
commits, pages, code = gh_commits_since("opendaylight/yangtools", "commits_odl_yangtools",
                                        since=CUTOFF.strftime("%Y-%m-%dT%H:%M:%SZ"))
print(f"[yangtools] commits 12m = {len(commits)} (páginas={pages}, HTTP {code})")
time.sleep(0.5)

# comprobar presupuesto restante
r = get("https://api.github.com/rate_limit")
if r.status_code == 200:
    print("[rate] restante:", r.json()["resources"]["core"]["remaining"])
