#!/usr/bin/env python3
"""X2 · Auditoría de los 6 proyectos SDN y congelación de versiones.

Consulta fuentes primarias reales (GitHub REST API, PyPI JSON API, Maven Central,
GitLab de ETSI, documentación oficial) y emite:
  - evidence/  : respuestas crudas de API por proyecto (JSON/XML/HTML)
  - data/raw/  : listas de commits del periodo de 12 meses (fecha + autor)
  - data/processed/projects_audit.csv
  - data/processed/commits_monthly.csv
  - figures/commits_by_month.png (+ .svg)

Todo dato NO obtenido se declara como NO VERIFICADO en la salida y en el informe.
Semillas: no aplica (no hay aleatoriedad). Fechas en UTC.
"""
import csv
import datetime as dt
import hashlib
import json
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import requests

CACHE = "--cache" in sys.argv   # reutiliza evidence/ y data/raw/ si existen

BASE = Path(__file__).resolve().parent.parent          # agents/X2
EV = BASE / "evidence"
RAW = BASE / "data" / "raw"
PROC = BASE / "data" / "processed"
FIG = BASE / "figures"
for d in (EV, RAW, PROC, FIG, EV / "sources", EV / "logs"):
    d.mkdir(parents=True, exist_ok=True)

NOW = dt.datetime.now(dt.timezone.utc)
CUTOFF = (NOW - dt.timedelta(days=365)).replace(microsecond=0)
WINDOW_START = CUTOFF.strftime("%Y-%m-%dT%H:%M:%SZ")
QUERY_DATE = NOW.strftime("%Y-%m-%dT%H:%M:%SZ")
print(f"[audit] consulta UTC = {QUERY_DATE} | ventana 12 meses desde {WINDOW_START}")

GH = "https://api.github.com"
GL = "https://labs.etsi.org/rep/api/v4"
UNVERIFIED = {}

# F-1 (R1, v1.1): canonización de identidades de TFS. Los pares se demostraron
# por email en las páginas crudas de GitLab (mismo author_email):
#   gifrerenom = Lluis Gifre Renom   <lluis.gifre@cttc.es>
#   wakbar = Waleed Akbar = mansoca  <wakbar@cttc.es>
#   armingol = Pablo Armingol        <pablo.armingolrobles@telefonica.com>
#   rahhal = Mohamad Rahhal          <mrahhal@cttc.es>
#   sgambelluri = andrea sgambelluri <andrea.sgambelluri@cnit.it>
# Evidencia derivada: evidence/tfs_author_emails.json
TFS_AUTHOR_CANON = {
    "Lluis Gifre Renom": "gifrerenom",
    "Waleed Akbar": "wakbar",
    "mansoca": "wakbar",
    "Pablo Armingol": "armingol",
    "Mohamad Rahhal": "rahhal",
    "andrea sgambelluri": "sgambelluri",
}
# Semántica de fechas del último commit (F-2, R1, v1.1)
DATE_SEMANTICS = "committer date (GitHub API: commit.committer.date; GitLab API: created_at); no author date"

# Requisitos de runtime verificados en fuentes primarias (ver claims C-X2-2xx)
REQ_NOTES = {
    "ryu": "sin python_requires en setup.cfg master; clasificadores Python 3.5-3.9 "
           "(setup.cfg master) y hasta 3.7 en PyPI 4.34",
    "os-ken": ">=3.10 (requires_python PyPI 5.0.0; classifiers 3.10-3.13)",
    "faucet": ">=3.11 (python_requires en setup.py de main)",
    "onos": "NO VERIFICADO (el pom de onos-api 2.7.0 en Maven Central no declara "
            "versión de Java; README master solo fija Bazel >=1.0.0)",
    "opendaylight": "Java 21 / JDK 21 (release notes Chromium; Maven >= 3.9.5)",
    "tfs": "Kubernetes/MicroK8s (guía oficial: MicroK8s v1.29.15; sin versión de "
           "Python/Java única: Python 91.9 % del repo)",
}

# proyectos GitHub (estadísticas de commits) -------------------------------
GH_REPOS = [
    ("ryu", "faucetsdn/ryu"),
    ("faucet", "faucetsdn/faucet"),
    ("onos", "opennetworkinglab/onos"),
    ("os-ken", "openstack/os-ken"),          # espejo oficial de opendev.org
]
# OpenDaylight: mirrors de Gerrit en la organización github.com/opendaylight
ODL_REPOS = [
    "opendaylight/controller",
    "opendaylight/openflowplugin",
    "opendaylight/netconf",
    "opendaylight/ovsdb",
    "opendaylight/bgpcep",
    "opendaylight/yangtools",
]

S = requests.Session()
S.headers["User-Agent"] = "X2-audit-sdn-2026 (research; python-requests)"
S.headers["Accept"] = "application/vnd.github+json"


class CachedResp:
    """Sustituto de requests.Response para modo --cache."""

    def __init__(self, path: Path):
        self.content = path.read_bytes()
        self.status_code = 200
        self.path = path

    def json(self):
        return json.loads(self.content)


def get(url, dest=None, params=None, tries=2, sleep_s=1.2):
    """GET con reintentos; guarda respuesta cruda en `dest` si se indica.

    En modo --cache, si `dest` ya existe se devuelve su contenido sin red.
    """
    if CACHE and dest and dest.exists() and dest.stat().st_size > 0:
        print(f"[cache] {dest.name}")
        return CachedResp(dest)
    for i in range(tries + 1):
        try:
            r = S.get(url, params=params, timeout=45)
        except requests.RequestException as e:
            print(f"[warn] {url} excepción: {e}")
            time.sleep(3)
            continue
        if r.status_code == 200:
            if dest:
                dest.write_bytes(r.content)
            return r
        if r.status_code in (403, 429) and i < tries:
            print(f"[warn] {url} -> {r.status_code} (rate limit), espero 10 s")
            time.sleep(10)
            continue
        print(f"[warn] {url} -> HTTP {r.status_code}")
        UNVERIFIED.setdefault(url, f"HTTP {r.status_code}")
        return r
    UNVERIFIED.setdefault(url, "sin respuesta tras reintentos")
    return r


def gh_commits(repo, since, dest_prefix, max_pages=25):
    """Páginas de commits de la rama principal desde `since`. Devuelve lista.

    Las páginas crudas pueden contener commits anteriores a `since` (p. ej.
    si se paginó desde HEAD sin `since`): se filtran por fecha de autor para
    que el recuento de 12 meses sea exacto."""
    out, page = [], 1
    while page <= max_pages:
        raw_file = Path(f"{dest_prefix}_p{page:02d}.json")
        if CACHE and raw_file.exists():
            r = CachedResp(raw_file)
        else:
            r = get(f"{GH}/repos/{repo}/commits",
                    params={"per_page": 100, "page": page, "since": since})
        if r.status_code != 200:
            return out, page
        batch = r.json()
        keep = [c for c in batch
                if dt.datetime.fromisoformat(
                    c["commit"]["author"]["date"].replace("Z", "+00:00"))
                >= dt.datetime.fromisoformat(since.replace("Z", "+00:00"))]
        out.extend(keep)
        raw_file.write_bytes(r.content)
        if len(batch) < 100:
            break
        page += 1
        time.sleep(0.8)
    return out, page


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    results = {}

    # ---- 1. repos GitHub: metadata, tags, releases, commits --------------
    for key, repo in GH_REPOS:
        print(f"[audit] GitHub {repo}")
        d = {}
        r = get(f"{GH}/repos/{repo}", dest=EV / f"{key}_repo.json")
        if r.status_code == 200:
            j = r.json()
            d["canonical_url"] = j.get("html_url")
            d["pushed_at"] = j.get("pushed_at")
            d["default_branch"] = j.get("default_branch")
            d["language"] = j.get("language")
            d["license_spdx"] = (j.get("license") or {}).get("spdx_id")
        time.sleep(0.5)

        r = get(f"{GH}/repos/{repo}/commits", params={"per_page": 1},
                dest=EV / f"{key}_lastcommit.json")
        if r.status_code == 200 and r.json():
            c = r.json()[0]["commit"]
            d["last_commit_sha"] = r.json()[0]["sha"][:12]
            d["last_commit_date"] = c["committer"]["date"]
            d["last_commit_author"] = c["author"]["name"]
        elif key == "os-ken":
            # respaldo sin red: la primera página cacheada de commits (orden
            # descendente) contiene el HEAD de master
            p01 = RAW / "commits_os-ken_p01.json"
            if p01.exists():
                batch = json.loads(p01.read_text())
                if batch:
                    d["last_commit_sha"] = batch[0]["sha"][:12]
                    d["last_commit_date"] = batch[0]["commit"]["committer"]["date"]
                    d["last_commit_author"] = batch[0]["commit"]["author"]["name"]
                    d["last_commit_source"] = "respaldo: data/raw/commits_os-ken_p01.json (misma API, página 1)"
        elif key == "onos":
            # respaldo sin API: feed Atom de commits de master (fuente primaria)
            atom = EV / "onos_master.atom"
            if atom.exists():
                import re as _re
                txt = atom.read_text()
                m_id = _re.search(r"Grit::Commit/([0-9a-f]{40})", txt)
                m_up = _re.search(r"<updated>([^<]+)</updated>", txt)
                if m_id and m_up:
                    d["last_commit_sha"] = m_id.group(1)[:12]
                    d["last_commit_date"] = m_up.group(1)
                    d["last_commit_source"] = ("respaldo: feed Atom "
                        "https://github.com/opennetworkinglab/onos/commits/master.atom")
        time.sleep(0.5)

        r = get(f"{GH}/repos/{repo}/tags", params={"per_page": 100},
                dest=EV / f"{key}_tags.json")
        if r.status_code == 200:
            tags = r.json()
            d["n_tags_page1"] = len(tags)
            d["latest_tag"] = tags[0]["name"] if tags else None
        # corrección: la API /tags no está ordenada; para ryu y os-ken la
        # versión congelada se toma de PyPI y se confirma el tag con git ls-remote
        lsremote = EV / f"{key}_tags_lsremote.txt"
        if not lsremote.exists() and key == "os-ken":
            lsremote = EV / "osken_tags_lsremote.txt"
        if key == "ryu" and lsremote.exists() and "refs/tags/v4.34" in lsremote.read_text():
            d["latest_tag"] = "v4.34"
            d["latest_tag_source"] = "git ls-remote https://github.com/faucetsdn/ryu (refs/tags/v4.34)"
        if key == "os-ken" and lsremote.exists() and "refs/tags/5.0.0" in lsremote.read_text():
            d["latest_tag"] = "5.0.0"
            d["latest_tag_source"] = "git ls-remote https://github.com/openstack/os-ken (refs/tags/5.0.0)"
        time.sleep(0.5)

        r = get(f"{GH}/repos/{repo}/releases", params={"per_page": 100},
                dest=EV / f"{key}_releases.json")
        if r.status_code == 200:
            rels = r.json()
            if rels:
                d["latest_release"] = rels[0].get("tag_name")
                d["latest_release_published_at"] = rels[0].get("published_at")
            else:
                d["latest_release"] = None
        time.sleep(0.5)

        commits, pages = gh_commits(repo, WINDOW_START,
                                    RAW / f"commits_{key}")
        if r is not None and commits is not None:
            clean = []
            for c in commits:
                auth = (c.get("author") or {}).get("login") or \
                       c["commit"]["author"]["name"]
                date = c["commit"]["author"]["date"]
                clean.append({"date": date, "author": auth})
            d["commits_12m"] = len(clean)
            d["commits_12m_pages"] = pages
            d["authors_12m"] = sorted({c["author"] for c in clean})
            d["n_authors_12m"] = len(set(d["authors_12m"]))
            (RAW / f"commits_{key}_clean.json").write_text(
                json.dumps(clean, indent=1))
            # bus factor: mínimo de autores que acumulan >=50 % de los commits
            from collections import Counter
            cnt = Counter(c["author"] for c in clean)
            ordered = cnt.most_common()
            total = sum(cnt.values())
            acc, bf = 0, 0
            if total:
                for a, n in ordered:
                    acc += n
                    bf += 1
                    if acc >= total / 2:
                        break
            d["bus_factor"] = bf if total else None
            d["bus_factor_detail"] = ordered[:10]
            results[key] = d
        time.sleep(0.5)

    # ---- 2. OpenDaylight (mirror Gerrit->GitHub) -------------------------
    odl = {"canonical_url": "https://git.opendaylight.org/gerrit",
           "mirror_set": ODL_REPOS}
    all_commits, repos_ok = [], []
    per_repo_last = {}
    for repo in ODL_REPOS:
        key = repo.split("/")[-1]
        print(f"[audit] ODL mirror {repo}")
        # último commit: primera página cacheada (orden descendente por fecha)
        p01 = RAW / f"commits_odl_{key}_p01.json"
        if p01.exists():
            batch = json.loads(p01.read_text())
            if batch:
                per_repo_last[repo] = {"sha": batch[0]["sha"][:12],
                                       "date": batch[0]["commit"]["committer"]["date"]}
        else:
            r = get(f"{GH}/repos/{repo}/commits", params={"per_page": 1})
            if r.status_code == 200 and r.json():
                c = r.json()[0]["commit"]
                per_repo_last[repo] = {"sha": r.json()[0]["sha"][:12],
                                       "date": c["committer"]["date"]}
            else:
                continue
        time.sleep(0.4)
        commits, pages = gh_commits(repo, WINDOW_START,
                                    RAW / f"commits_odl_{key}")
        if commits:
            for c in commits:
                all_commits.append({
                    "date": c["commit"]["author"]["date"],
                    "author": (c.get("author") or {}).get("login")
                              or c["commit"]["author"]["name"],
                    "repo": repo})
        repos_ok.append(repo)
        time.sleep(0.4)
    odl["repos_with_data"] = repos_ok
    odl["per_repo_last_commit"] = per_repo_last
    # último commit agregado = el más reciente entre los mirrors con datos
    if per_repo_last:
        repo_max = max(per_repo_last, key=lambda r: per_repo_last[r]["date"])
        odl["last_commit_sha"] = per_repo_last[repo_max]["sha"]
        odl["last_commit_date"] = per_repo_last[repo_max]["date"]
        odl["last_commit_repo"] = repo_max
    odl["latest_release"] = "Chromium (GA 29-jul-2026; SR1 24-oct-2026)"
    odl["latest_release_source"] = "https://docs.opendaylight.org/en/latest/downloads.html"
    # licencia del mirror principal (EPL en GitHub)
    r = get(f"{GH}/repos/opendaylight/controller/license",
            dest=EV / "odl_license.json")
    if r.status_code == 200:
        odl["license_spdx"] = (r.json().get("license") or {}).get("spdx_id")
    if all_commits:
        from collections import Counter
        cnt = Counter(c["author"] for c in all_commits)
        ordered = cnt.most_common()
        total = sum(cnt.values())
        acc, bf = 0, 0
        for a, n in ordered:
            acc += n
            bf += 1
            if acc >= total / 2:
                break
        odl["commits_12m"] = total
        odl["authors_12m_n"] = len(cnt)
        odl["bus_factor"] = bf
        odl["bus_factor_detail"] = ordered[:10]
        (RAW / "commits_odl_clean.json").write_text(json.dumps(all_commits, indent=1))
        odl["language"] = "Java"
    results["opendaylight"] = odl

    # ---- 3. PyPI (ryu, os-ken) -------------------------------------------
    for key, pkg in (("ryu", "ryu"), ("os-ken", "os-ken")):
        r = get(f"https://pypi.org/pypi/{pkg}/json", dest=EV / f"{key}_pypi.json")
        if r.status_code == 200:
            j = r.json()
            info = j["info"]
            latest = info["version"]
            rel = j["releases"].get(latest) or []
            up = min((f["upload_time_iso_8601"] for f in rel), default=None)
            results.setdefault(key, {})
            results[key]["pypi_latest"] = latest
            results[key]["pypi_upload_utc"] = up
            results[key]["pypi_requires_python"] = info["requires_python"]
            results[key]["pypi_py_classifiers"] = [
                c for c in info["classifiers"] if "Python :: 3" in c and "Only" not in c]
            results[key]["pypi_summary"] = info["summary"]

    # ---- 4. Maven Central (ONOS) -----------------------------------------
    maven_ok = False
    for host in ("https://repo1.maven.org", "https://repo.maven.apache.org"):
        r = get(f"{host}/maven2/org/onosproject/onos-api/maven-metadata.xml",
                dest=EV / "onos_maven_metadata.xml")
        if r.status_code == 200 and b"<metadata" in r.content[:200]:
            root = ET.fromstring(r.content)
            results.setdefault("onos", {})["maven_latest"] = \
                root.findtext("versioning/release")
            results.setdefault("onos", {})["maven_lastUpdated"] = \
                root.findtext("versioning/lastUpdated")
            results.setdefault("onos", {})["maven_host"] = host
            maven_ok = True
            break
    if not maven_ok:
        UNVERIFIED["maven-metadata.xml"] = "inaccesible en ambos hosts"

    # ---- 5. TeraFlowSDN (GitLab ETSI) ------------------------------------
    tfs = {}
    r = get(f"{GL}/projects/tfs%2Fcontroller", dest=EV / "tfs_project.json")
    if r.status_code == 200:
        j = r.json()
        tfs["canonical_url"] = j.get("web_url")
        tfs["default_branch"] = j.get("default_branch")
        tfs["languages"] = j.get("statistics")  # puede no venir sin auth
    r = get(f"{GL}/projects/tfs%2Fcontroller/repository/tags?per_page=100",
            dest=EV / "tfs_tags.json")
    if r.status_code == 200:
        tags = r.json()
        tfs["tags"] = [{"name": t["name"],
                        "created_at": t["commit"]["created_at"]} for t in tags]
        if tags:
            tfs["latest_tag"] = tags[0]["name"]
            tfs["latest_tag_created_at"] = tags[0]["commit"]["created_at"]
    # lenguajes del proyecto (API GitLab, sin autenticación)
    r = get(f"{GL}/projects/tfs%2Fcontroller/languages",
            dest=EV / "tfs_languages.json")
    if r.status_code == 200:
        tfs["languages"] = r.json()
        langs = r.json()
        if langs.get("Python", 0) > 50:
            tfs["language"] = ("Python ({:.1f} % del repo; microservicios sobre "
                               "Kubernetes/MicroK8s)".format(langs["Python"]))
    r = get(f"{GL}/projects/tfs%2Fcontroller/repository/commits"
            f"?ref_name=develop&since={WINDOW_START}&per_page=100",
            dest=EV / "tfs_commits_12m_p01.json")
    commits = []
    if r.status_code == 200:
        batch = r.json()
        commits.extend(batch)
        page = 2
        while len(batch) == 100 and page <= 25:
            r2 = get(f"{GL}/projects/tfs%2Fcontroller/repository/commits"
                     f"?ref_name=develop&since={WINDOW_START}&per_page=100&page={page}",
                     dest=EV / f"tfs_commits_12m_p{page:02d}.json")
            if r2.status_code != 200:
                break
            batch = r2.json()
            commits.extend(batch)
            page += 1
    if commits:
        # F-1 (R1, v1.1): evidencia de identidades por email, derivada de las
        # páginas crudas de GitLab ya descargadas (sin nuevas llamadas de red)
        import collections as _collections
        emails = _collections.Counter()
        for pth in sorted(EV.glob("tfs_commits_12m_p*.json")):
            try:
                for c in json.loads(pth.read_text()):
                    emails[(c["author_name"], c["author_email"])] += 1
            except Exception as e:
                print(f"[warn] {pth.name}: {e}")
        (EV / "tfs_author_emails.json").write_text(json.dumps(
            {"note": "pares (author_name, author_email) y recuento; base de la "
                     "canonización TFS_AUTHOR_CANON (hallazgo F-1 de R1)",
             "pairs": [{"author_name": n, "author_email": e, "n": c}
                       for (n, e), c in emails.most_common()]},
            indent=1, ensure_ascii=False))
        clean = []
        for c in commits:
            name = c["committer_name"] or c["author_name"]
            clean.append({"date": c["created_at"],
                          "author": TFS_AUTHOR_CANON.get(name, name),
                          "author_raw": name})
        tfs["commits_12m"] = len(clean)
        from collections import Counter
        cnt = Counter(c["author"] for c in clean)
        ordered = cnt.most_common()
        total = sum(cnt.values())
        acc, bf = 0, 0
        for a, n in ordered:
            acc += n
            bf += 1
            if acc >= total / 2:
                break
        tfs["authors_12m_n"] = len(cnt)
        tfs["bus_factor"] = bf
        tfs["bus_factor_detail"] = ordered[:10]
        (RAW / "commits_tfs_clean.json").write_text(json.dumps(clean, indent=1))
        # licencia: LICENSE del árbol master (API GitLab, guardada en la pasada 2)
        lic = EV / "tfs_license_api.json"
        if lic.exists():
            j = json.loads(lic.read_text())
            import base64
            if "Apache License" in base64.b64decode(j.get("content", "")).decode("utf-8", "ignore"):
                tfs["license_spdx"] = "Apache-2.0"
                tfs["license_source"] = "https://labs.etsi.org/rep/api/v4/projects/tfs%2Fcontroller/repository/files/LICENSE?ref=master"
        r = get(f"{GL}/projects/tfs%2Fcontroller/repository/commits?ref_name=develop&per_page=1")
        if r.status_code == 200 and r.json():
            c = r.json()[0]
            tfs["last_commit_sha"] = c["short_id"]
            tfs["last_commit_date"] = c["created_at"]
    results["tfs"] = tfs

    # ---- 6. Documentación oficial (protocolos, requisitos) ---------------
    DOCS = {
        "ryu_readme.rst": "https://raw.githubusercontent.com/faucetsdn/ryu/master/README.rst",
        "ryu_setup.py": "https://raw.githubusercontent.com/faucetsdn/ryu/master/setup.py",
        "osken_readme.rst": "https://raw.githubusercontent.com/openstack/os-ken/master/README.rst",
        "faucet_readme.rst": "https://raw.githubusercontent.com/faucetsdn/faucet/main/README.rst",
        "faucet_requirements.txt": "https://raw.githubusercontent.com/faucetsdn/faucet/main/requirements.txt",
        "faucet_setup.py": "https://raw.githubusercontent.com/faucetsdn/faucet/main/setup.py",
        "onos_readme.md": "https://raw.githubusercontent.com/opennetworkinglab/onos/master/README.md",
        "onos_pom_v270.xml": "https://raw.githubusercontent.com/opennetworkinglab/onos/2.7.0/pom.xml",
        "odl_downloads.html": "https://docs.opendaylight.org/en/latest/downloads.html",
        "odl_release_notes_index.html": "https://docs.opendaylight.org/en/latest/release-notes/index.html",
        "tfs_docs.html": "https://tfs.etsi.org/documentation/latest/",
    }
    for name, url in DOCS.items():
        r = get(url, dest=EV / "sources" / name)
        if r.status_code == 200:
            (EV / "sources" / name).write_bytes(r.content)
        time.sleep(0.3)

    # ---- 7. resultados ----------------------------------------------------
    results["_meta"] = {"query_utc": QUERY_DATE,
                        "window_12m_start": WINDOW_START,
                        "unverified": UNVERIFIED}
    (PROC / "audit_results.json").write_text(json.dumps(results, indent=1))

    # projects_audit.csv
    rows = []
    for key in ("ryu", "os-ken", "faucet", "onos", "opendaylight", "tfs"):
        d = results.get(key, {})
        rows.append({
            "project": key,
            "canonical_url": d.get("canonical_url", "NO VERIFICADO"),
            "last_commit_date": d.get("last_commit_date", "NO VERIFICADO"),
            "last_commit_sha": d.get("last_commit_sha", "NO VERIFICADO"),
            "latest_tag_or_release": d.get("latest_release") or d.get("latest_tag")
                                     or d.get("pypi_latest") or d.get("maven_latest")
                                     or d.get("latest_tag_created_at") or "NO VERIFICADO",
            "commits_12m": d.get("commits_12m", "NO VERIFICADO"),
            "n_authors_12m": d.get("n_authors_12m", d.get("authors_12m_n", "NO VERIFICADO")),
            "bus_factor": d.get("bus_factor", "NO VERIFICADO"),
            "license_spdx": d.get("license_spdx", "NO VERIFICADO"),
            "language": d.get("language", "NO VERIFICADO"),
            "python_java_required": REQ_NOTES.get(key, "NO VERIFICADO"),
            "last_commit_date_semantics": DATE_SEMANTICS,
            "query_date_utc": QUERY_DATE,
        })
    with (PROC / "projects_audit.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    (BASE / "projects_audit.csv").write_text((PROC / "projects_audit.csv").read_text())

    # commits_monthly.csv
    series = {}
    for key, path in (("ryu", "commits_ryu_clean.json"),
                      ("os-ken", "commits_os-ken_clean.json"),
                      ("faucet", "commits_faucet_clean.json"),
                      ("onos", "commits_onos_clean.json"),
                      ("tfs", "commits_tfs_clean.json"),
                      ("opendaylight", "commits_odl_clean.json")):
        p = RAW / path
        months = {i: 0 for i in range(12)}
        if p.exists():
            for c in json.loads(p.read_text()):
                d0 = dt.datetime.fromisoformat(c["date"].replace("Z", "+00:00"))
                delta = (NOW.year - d0.year) * 12 + (NOW.month - d0.month)
                if 0 <= delta < 12:
                    months[delta] += 1
        series[key] = months
    months_labels = []
    y, m = NOW.year, NOW.month
    for i in range(11, -1, -1):
        mm = m - i
        yy = y
        while mm <= 0:
            mm += 12
            yy -= 1
        months_labels.append(f"{yy}-{mm:02d}")
    with (PROC / "commits_monthly.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["project"] + months_labels)
        for key, months in series.items():
            w.writerow([key] + [months[i] for i in range(11, -1, -1)])

    # ---- 8. figura ---------------------------------------------------------
    plt.rcParams.update({"figure.figsize": (11, 5.5), "axes.grid": True,
                         "axes.axisbelow": True})
    order = ["ryu", "os-ken", "faucet", "onos", "opendaylight", "tfs"]
    colors = ["#888888", "#1f77b4", "#2ca02c", "#d62728", "#9467bd", "#ff7f0e"]
    xs = list(range(12))
    fig, ax = plt.subplots()
    width = 0.13
    for i, key in enumerate(order):
        vals = [series[key][j] for j in range(11, -1, -1)]
        ax.bar([x + (i - 2.5) * width for x in xs], vals, width,
               label=key, color=colors[i])
    ax.set_xticks(xs)
    ax.set_xticklabels(months_labels, rotation=45, ha="right")
    ax.set_ylabel("commits en la rama principal (mes)")
    ax.set_title(f"Commits por mes, últimos 12 meses (ventana {WINDOW_START} → "
                 f"{NOW.strftime('%Y-%m-%d')}, UTC). "
                 "ODL = suma de 6 mirrors Gerrit; ONOS = rama master GitHub.")
    ax.legend(ncol=6, fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "commits_by_month.png", dpi=150)
    fig.savefig(FIG / "commits_by_month.svg")
    print(f"[audit] figura escrita en {FIG / 'commits_by_month.png'}")

    print("[audit] NO VERIFICADO:", json.dumps(UNVERIFIED, indent=1))


if __name__ == "__main__":
    sys.exit(main())
