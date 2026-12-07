#!/usr/bin/env python3
"""
Legge i progetti StackBlitz consegnati dagli studenti, senza browser e senza login.

Per ogni link (o ID) stampa proprietario, titolo, ultimo salvataggio e i file di src/
con la data dell'ultima modifica. Con --out salva anche i file, una cartella per progetto.

    python strumenti/leggi_stackblitz.py https://stackblitz.com/edit/stackblitz-starters-d74vstf2 ...
    python strumenti/leggi_stackblitz.py --out /tmp/progetti --codice <link> <link> ...

Come funziona: la pagina https://stackblitz.com/edit/<id> contiene già tutti i file del progetto
(nello <script data-redux-store>); l'API https://stackblitz.com/api/projects/<id> dà proprietario e
data dell'ultimo salvataggio. I link ai repository GitHub (anche stackblitz.com/~/github.com/...)
si controllano con `gh api repos/<utente>/<repo>/commits`.

I link si prendono dalla scheda «consegne» del foglio Consegne Classroom (strumenti/consegne_classroom.gs).
Il codice scaricato è lavoro degli studenti: salvalo fuori dal repository (es. /tmp), mai nel commit.
"""
import argparse
import datetime
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (verifiche-galvani)"}
SALTA = ("spec.ts", "karma.conf.js", "tsconfig")


def id_da_link(link):
    link = link.strip()
    m = re.search(r"stackblitz\.com/~/(github\.com/[^?#]+)", link)
    if m:
        return None, "https://" + m.group(1)
    m = re.search(r"stackblitz\.com/edit/([^/?#]+)", link)
    if m:
        return m.group(1), None
    if re.fullmatch(r"[\w-]+", link):
        return link, None
    return None, link


def scarica(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def quando(ms):
    try:
        return datetime.datetime.fromtimestamp(int(ms) / 1000).strftime("%d/%m/%Y %H:%M")
    except (TypeError, ValueError):
        return "?"


def info(pid):
    try:
        p = json.loads(scarica(f"https://stackblitz.com/api/projects/{pid}?beta=true"))["project"]
        return {"titolo": p.get("title"), "proprietario": (p.get("owner") or {}).get("username"),
                "salvato": p.get("editedAt")}
    except urllib.error.HTTPError as e:
        return {"errore": f"HTTP {e.code}"}


def file_progetto(pid):
    pagina = scarica(f"https://stackblitz.com/edit/{pid}")
    segno = 'data-redux-store="">'
    i = pagina.index(segno) + len(segno)
    store = json.loads(html.unescape(pagina[i:pagina.index("</script>", i)]))
    trovati = {}

    def cerca(o):
        if isinstance(o, dict):
            for v in o.values():
                if isinstance(v, dict) and v.get("type") == "file" and "contents" in v and "fullPath" in v:
                    trovati[v["fullPath"]] = v
                else:
                    cerca(v)
        elif isinstance(o, list):
            for v in o:
                cerca(v)

    cerca(store)
    return trovati


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("link", nargs="+", help="link StackBlitz o ID del progetto")
    ap.add_argument("--out", help="cartella dove salvare i file (fuori dal repository)")
    ap.add_argument("--codice", action="store_true", help="stampa anche il contenuto dei file di src/")
    a = ap.parse_args()

    for link in a.link:
        pid, altro = id_da_link(link)
        if not pid:
            print(f"\n== {link}\n   non è un progetto StackBlitz: controllalo a parte ({altro})")
            continue
        print(f"\n== {pid}")
        meta = info(pid)
        if "errore" in meta:
            print(f"   progetto non trovato ({meta['errore']})")
            continue
        print(f"   {meta['titolo']} · di {meta['proprietario']} · ultimo salvataggio {meta['salvato']}")
        try:
            files = file_progetto(pid)
        except (ValueError, urllib.error.URLError) as e:
            print(f"   non riesco a leggere i file: {e}")
            continue
        for percorso in sorted(files):
            if percorso.startswith("src/") and not any(s in percorso for s in SALTA):
                print(f"   {percorso:45} {quando(files[percorso].get('lastModified'))}")
                if a.codice:
                    testo = files[percorso]["contents"].replace("\r", "").strip()
                    print("      " + testo.replace("\n", "\n      "))
        if a.out:
            for percorso, f in files.items():
                dest = os.path.join(a.out, pid, percorso)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with open(dest, "w", encoding="utf-8") as fh:
                    fh.write(f["contents"])
            print(f"   salvato in {os.path.join(a.out, pid)}")


if __name__ == "__main__":
    sys.exit(main())
