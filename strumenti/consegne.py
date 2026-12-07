#!/usr/bin/env python3
"""
Client dell'API JSON del foglio «Consegne Classroom» (strumenti/consegne_classroom.gs pubblicato come web app).

    python strumenti/consegne.py corsi
    python strumenti/consegne.py compiti  --corso "4E TPSI"
    python strumenti/consegne.py studenti --corso "4E TPSI"
    python strumenti/consegne.py consegne --corso "4E TPSI" --compito "Angular - Avvio" [--scrivi] [--json file.json]

--corso e --compito accettano l'ID o un pezzo del nome; se il pezzo è ambiguo l'errore elenca le scelte con l'ID.
--scrivi aggiorna anche la scheda «consegne» del foglio. --json salva la risposta completa (fuori dal repository:
sono dati degli studenti). Senza --json stampa un riassunto.

Token: variabile CONSEGNE_TOKEN oppure il file ~/.config/consegne-classroom/token
(lo stesso valore della cella B1 della scheda nascosta «_api» del foglio).
URL: variabile CONSEGNE_URL oppure quello del deployment qui sotto.
"""
import argparse
import json
import os
import sys
import urllib.request

URL = "https://script.google.com/macros/s/AKfycbx1CrY-sQtuELWJhBnv9uOf1i2kwLEHWKCSDUJBEYvL6GDzKIqZYN5KLaPGueSGh7oV/exec"
FILE_TOKEN = os.path.expanduser("~/.config/consegne-classroom/token")


def token():
    t = os.environ.get("CONSEGNE_TOKEN")
    if not t and os.path.exists(FILE_TOKEN):
        t = open(FILE_TOKEN, encoding="utf-8").read().strip()
    if not t:
        sys.exit("Manca il token: CONSEGNE_TOKEN o " + FILE_TOKEN + " (valore in «_api»!B1 del foglio).")
    return t


def chiama(corpo):
    corpo = dict(corpo, token=token())
    req = urllib.request.Request(os.environ.get("CONSEGNE_URL", URL), data=json.dumps(corpo).encode("utf-8"),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=180) as r:  # segue da solo il redirect di Apps Script
        risposta = json.loads(r.read().decode("utf-8"))
    if not risposta.get("ok"):
        sys.exit("Errore: " + str(risposta.get("errore")))
    return risposta


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("azione", choices=["corsi", "compiti", "studenti", "consegne"])
    ap.add_argument("--corso")
    ap.add_argument("--compito")
    ap.add_argument("--scrivi", action="store_true", help="aggiorna anche la scheda «consegne» del foglio")
    ap.add_argument("--json", help="salva la risposta completa in questo file")
    a = ap.parse_args()

    corpo = {"azione": a.azione}
    if a.corso:
        corpo["corso"] = a.corso
    if a.compito:
        corpo["compito"] = a.compito
    if a.scrivi:
        corpo["scrivi"] = True
    r = chiama(corpo)

    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(r, f, ensure_ascii=False, indent=1)
        print("Salvato in", a.json)

    if a.azione == "corsi":
        for c in r["corsi"]:
            print(f"{c['id']:>14}  {c['nome']}")
    elif a.azione == "compiti":
        print(r["corso"]["nome"])
        for c in r["compiti"]:
            print(f"{c['id']:>14}  {c['creato']}  {c['titolo']}")
    elif a.azione == "studenti":
        print(r["corso"]["nome"], "·", len(r["studenti"]), "studenti")
        for s in r["studenti"]:
            print(f"  {s['studente']:35} {s['email']}")
    elif not a.json:
        print(r["corso"]["nome"], "—", r["compito"]["titolo"], "· scaricato", r["scaricato"])
        for s in r["consegne"]:
            rit = " (in ritardo)" if s["ritardo"] else ""
            print(f"\n{s['studente']} · {s['stato']}{rit} · {s['ultimaConsegna'] or '-'}")
            for l in s["link"]:
                print("   link:", l["url"])
            for f in s["file"]:
                print("   file:", f["testo"], f.get("url", ""))


if __name__ == "__main__":
    main()
