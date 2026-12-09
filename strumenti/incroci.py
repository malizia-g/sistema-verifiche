#!/usr/bin/env python3
"""Cerca le domande che danno la risposta ad altre domande.

Uso: python strumenti/incroci.py verifiche/<MATERIA>/<id> [--tutti]

Per ogni risposta giusta (crocette, riquadri, righe di sequenze e messaggi,
buchi delle domande facili) prende i pezzi riconoscibili (codice, sintassi,
gruppi di 4 parole) e li cerca nel resto della verifica: contesto e schema,
testi e codice degli altri esercizi, testi e opzioni delle altre domande.
Se un pezzo della risposta è scritto altrove, lo studente può trovarla lì.

È un controllo meccanico: segnala i candidati, poi decidi tu leggendo.
Con --tutti mostra anche i pezzi che compaiono in molti punti (di solito
nomi dei parametri o parole comuni, non risposte).
"""
import html
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

PAROLE_VUOTE = set("""il lo la i gli le un uno una di a da in con su per tra fra e o non che
è sono si ci ne del della dei delle al alla ai alle nel nella nei nelle sul sulla
come cosa quando dove perché se ma anche più già solo ogni tutti tutte questo questa""".split())


def pulisci(t):
    t = re.sub(r"<[^>]+>", " ", t or "")
    t = html.unescape(t)
    return re.sub(r"\s+", " ", t).strip()


def codici(t):
    """Pezzi di codice: il contenuto dei <code> e le parole con simboli."""
    out = set()
    for c in re.findall(r"<code>(.*?)</code>", t or "", flags=re.S):
        c = pulisci(c)
        if len(c) >= 4:
            out.add(c)
    for tok in re.findall(r"\S+", pulisci(t)):
        tok = tok.strip(".,;:«»")
        if tok.endswith(")") and "(" not in tok:
            tok = tok[:-1]
        if tok.startswith("(") and ")" not in tok:
            tok = tok[1:]
        if len(tok) >= 4 and re.search(r"[\[\]{}()<>@=$.:/|]", tok) and not re.fullmatch(r"%\w+%", tok):
            out.add(tok)
    return out


def ngrammi(t, n=4):
    w = [x for x in re.findall(r"[\w%$@\[\]'.]+", pulisci(t).lower()) if x not in PAROLE_VUOTE]
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def firme(t):
    out = set(codici(t))
    out |= {g for g in ngrammi(t)}
    # una risposta corta tutta intera (es. "calcola", "$index") vale come firma se non è banale
    p = pulisci(t)
    if 5 <= len(p) <= 40 and not re.fullmatch(r"%\w+%", p):
        out.add(p)
    return out


def contiene(testo, firma):
    a = pulisci(testo).lower()
    f = firma.lower()
    if " " in f and not re.search(r"[\[\]{}()<>@=$]", f):
        return " ".join(x for x in re.findall(r"[\w%$@\[\]'.]+", a) if x not in PAROLE_VUOTE).find(f) >= 0
    return f in a


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    cart = Path(sys.argv[1])
    tutti = "--tutti" in sys.argv
    d = json.loads((cart / "domande.json").read_text(encoding="utf-8"))
    k = json.loads((cart / "chiave.json").read_text(encoding="utf-8"))
    kes = k.get("esercizi", k)

    # unità visibili: (chiave, descrizione, testo)
    unita = [("contesto", "contesto e schema", d.get("contesto", "") + " " + d.get("istruzioni", ""))]
    risposte = []  # (unità di appartenenza, descrizione, testo della risposta)

    for e in d["esercizi"]:
        eid, tipo, ke = e["id"], e["tipo"], kes.get(e["id"], {})
        strisce = {s["id"]: s for s in e.get("strisce", [])}
        if tipo in ("sequenze", "messaggi"):
            corpo = e.get("testo", "") + " " + " ".join(
                (s.get("note", "") + " " + s.get("git", "") + " " + s.get("out", "") + " " + s.get("terminale", "") + " " + s.get("fig", ""))
                for s in e.get("stati", []))
            for p in e.get("passaggi", []):
                corpo += " " + p.get("titolo", "")
            unita.append((eid, f"{eid} (testo e stati)", corpo))
            for pid, kp in ke.get("passaggi", {}).items():
                for sid in kp.get("righe", []):
                    s = strisce.get(sid if isinstance(sid, str) else sid[0])
                    if s:
                        risposte.append((eid, f"{eid} {pid} riga giusta", s["t"]))
        elif tipo == "riquadri":
            corpo = e.get("testo", "") + " " + " ".join(f.get("codice", "") + " " + f.get("nota", "") for f in e.get("file", []))
            unita.append((eid, f"{eid} (testo e codice)", corpo))
            for r, sid in ke.get("riquadri", {}).items():
                s = strisce.get(sid if isinstance(sid, str) else sid[0])
                if s:
                    risposte.append((eid, f"{eid} riquadro {r}", s["t"]))
        elif tipo in ("crocette", "aperte"):
            if e.get("testo"):
                unita.append((eid, f"{eid} (consegna)", e["testo"]))
            for c in e.get("coppie", e.get("domande", [])):
                qs = c if isinstance(c, list) else [c]
                for q in qs:
                    qid = q["id"]
                    unita.append((qid, f"{eid} {qid}", q["t"] + " " + " ".join(o["t"] for o in q.get("opzioni", []))))
                    giusta = ke.get("risposte", {}).get(qid)
                    for o in q.get("opzioni", []):
                        if o["id"] == giusta:
                            risposte.append((qid, f"{eid} {qid} risposta giusta", o["t"]))
                    fac = (q.get("aiuto") or {}).get("facile")
                    if fac:
                        unita.append((qid + "·facile", f"{eid} {qid} domanda facile",
                                      fac.get("t", "") + " " + fac.get("testo", "") + " " +
                                      " ".join(o["t"] for b in fac.get("buchi", {}).values() for o in b) +
                                      " ".join(o["t"] for o in fac.get("opzioni", []))))
                        sol = ke.get("facili", {}).get(qid)
                        sols = sol.values() if isinstance(sol, dict) else [sol]
                        opz = {o["id"]: o["t"] for b in fac.get("buchi", {}).values() for o in b}
                        opz.update({o["id"]: o["t"] for o in fac.get("opzioni", [])})
                        for sid in sols:
                            if sid in opz:
                                risposte.append((qid + "·facile", f"{eid} {qid} facile, buco giusto", opz[sid]))
                    if e["tipo"] == "aperte":
                        traccia = ke.get("tracce", {}).get(qid, "")
                        if traccia:
                            risposte.append((qid, f"{eid} {qid} traccia (aperta)", traccia))

    # quante unità contengono ogni firma: le firme ovunque sono rumore
    freq = defaultdict(int)
    tutte_firme = {}
    for u, _, r in risposte:
        tutte_firme[(u, r)] = firme(r)
    for fs in tutte_firme.values():
        for f in fs:
            if f not in freq:
                freq[f] = sum(1 for _, _, t in unita if contiene(t, f))

    trovati = defaultdict(list)
    for u, desc, r in risposte:
        for f in sorted(tutte_firme[(u, r)], key=len, reverse=True):
            sintassi = bool(re.search(r"[\[\]{}()<>@=$]", f))
            if not tutti and freq[f] > 3 and not sintassi:
                continue
            for uk, udesc, t in unita:
                if uk == u or uk.split("·")[0] == u.split("·")[0]:
                    continue
                if contiene(t, f):
                    trovati[(desc, pulisci(r))].append((udesc, f))

    if not trovati:
        print("Nessun incrocio trovato.")
        return
    print(f"Possibili incroci: {len(trovati)} risposte si leggono anche altrove.\n")
    for (desc, r), dove in trovati.items():
        print(f"● {desc}: «{r[:90]}»")
        visti = set()
        for udesc, f in dove:
            if (udesc, f) in visti:
                continue
            visti.add((udesc, f))
            print(f"    in {udesc}: «{f}»")
        print()


if __name__ == "__main__":
    main()
