#!/usr/bin/env python3
"""
Scrive la pagina wiki "Registro verifiche" partendo da verifiche.config.json.
Le verifiche sono divise per materia e anno di corso (TPSI - 3, TPSI - 4, …).
Per ogni verifica: foglio Google (risposte e correzione), pannello docente e pagina studenti.
Facoltativi, nel config della verifica: "preparazione" (nome della pagina docs/prepara/<nome>.json),
"laboratorio" (link al foglio del lavoro in laboratorio)
e "carta" (link alla cartella Classroom con le risposte su carta).

Uso:
    python strumenti/aggiorna_wiki.py <cartella-della-wiki>

Lo lancia da solo il workflow .github/workflows/wiki.yml a ogni modifica del config.
Riscrive Registro-verifiche.md e _Sidebar.md; crea Home.md solo se non esiste.
"""
import json, os, re, sys
from urllib.parse import quote
from collections import defaultdict

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGINA = "Registro-verifiche.md"


def anno(classe):
    m = re.match(r"\s*(\d)", classe or "")
    return m.group(1) if m else "?"


def link(url, testo):
    return f"[{testo}]({url})" if url else "—"


def voci(elenco, sep="<br>"):
    """più link nella stessa cella: un elenco puntato, ogni link con la sua icona.
    Ogni voce è (url, "icona testo"); le voci senza url non compaiono."""
    v = []
    for u, t in elenco:
        if not u: continue
        icona, _, testo = t.partition(" ")
        punto = "• " if sep == "<br>" else ""
        v.append(f"{punto}{icona} [{testo}]({u})" if testo else f"{punto}[{t}]({u})")
    return sep.join(v) if v else "—"


def foglio_url(f, gid=None):
    return f"https://docs.google.com/spreadsheets/d/{f}/edit" + (f"#gid={gid}" if gid is not None else "") if f else ""


def studenti(sito, v, nome):
    f = v["foglio"]
    return [(f"{sito}?v={f}", "✅ verifica"),
            (sito + "prepara.html?p=" + v["preparazione"] if v.get("preparazione") else "", "📝 preparazione"),
            (f"{sito}foglio.html?t={quote(nome + ' · ' + v.get('classe', ''))}", "🖨 foglio da stampare")]


def docente(sito, f, extra=None):
    """foglio correzioni (tutte le schede, anche processo e griglia) e pannello docente"""
    return [(foglio_url(f), "📊 foglio correzioni"), (f"{sito}docente.html?v={f}" if f else "", "🎛 pannello")] + (extra or [])


def lezione(art, lab, carta, etichetta_lab="registro del processo"):
    return [(art, "🧪 esercitazione"), (lab, "📈 " + etichetta_lab), (carta, "📁 cartella Classroom")]


def classroom(sito, v, nome):
    """i due «pulsanti»: la pagina classroom.html prepara il testo da copiare in Google Classroom"""
    par = {"t": nome, "c": v.get("classe", ""), "p": v.get("preparazione", ""), "data": v.get("data_verifica", ""),
           "ora": v.get("ora_verifica", ""), "min": str(v.get("durata_min", 60)),
           "livelli": "1" if v.get("livelli") else "", "aiuto": "1" if v.get("aiuto") else ""}
    q = "&".join(f"{k}={quote(str(x))}" for k, x in par.items() if x)
    return [(f"{sito}classroom.html?tipo=esercitazione&{q}" if v.get("preparazione") else "", "📋 testo esercitazione"),
            (f"{sito}classroom.html?tipo=verifica&{q}", "📋 testo verifica")]


def pagina_uda(C, sito):
    """pagina wiki UDA: una scheda per ogni unità didattica (config «uda»)"""
    R = ["# UDA", "", "Unità didattiche: lezione (artefatto), lavoro in laboratorio, verifica e preparazione. "
         "Pagina generata da `strumenti/aggiorna_wiki.py` (sezione `uda` di `verifiche.config.json`): non modificarla a mano.", ""]
    ver = C.get("verifiche", {})
    for chiave, u in sorted(C.get("uda", {}).items(), key=lambda x: x[1].get("inizio", ""), reverse=True):
        R += [f"## {u.get('titolo', chiave)} · {u.get('classe', '')}", ""]
        if u.get("argomento"): R += [u["argomento"], ""]
        piano = [x for x in [
            f"{u['ore']} ore" if u.get("ore") else "", f"{u['ore_settimana']} ore a settimana" if u.get("ore_settimana") else "",
            f"dal {u['inizio']}" if u.get("inizio") else "", f"checkpoint {u['checkpoint']}" if u.get("checkpoint") else "",
            f"verifica {u['data_verifica']}" if u.get("data_verifica") else ""] if x]
        if piano: R += ["- **Piano:** " + " · ".join(piano)]
        sep = " · "
        R += [f"- **Lezione:** {voci(lezione(u.get('artefatto'), u.get('laboratorio'), u.get('carta')), sep)}"]
        if u.get("revisione"): R += [f"- **Revisione:** {voci([(u['revisione'], '🔍 documento di revisione (esercizi e verifica)')], sep)}"]
        v = ver.get(u.get("verifica", ""))
        if v:
            nome = v.get("titolo", u["verifica"])
            R += [f"- **Docente:** {voci(docente(sito, v['foglio']), sep)}",
                  f"- **Studenti:** {nome} · {voci(studenti(sito, v, nome), sep)}",
                  f"- **Classroom:** {voci(classroom(sito, v, nome), sep)}"]
        else:
            if u.get("foglio"): R += [f"- **Docente:** {voci([(foglio_url(u['foglio']), '📊 foglio correzioni')], sep)}"]
            R += ["- **Verifica:** nessuna (solo voto di processo)" if u.get("senza_verifica") else "- **Verifica:** da creare (dopo la revisione)"]
        if u.get("note"): R += [f"- **Note:** {u['note']}"]
        R += [""]
    if len(R) <= 5: R += ["Nessuna UDA registrata."]
    return "\n".join(R)


def ordina_materia(m):
    return (m == "?", m)


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    wiki = sys.argv[1]
    C = json.load(open(os.path.join(RADICE, "verifiche.config.json"), encoding="utf-8"))
    sito = C["sito"].rstrip("/") + "/docs/"

    gruppi = defaultdict(list)
    for chiave, v in C.get("verifiche", {}).items():
        materia, _, cartella = chiave.partition("/")
        gruppi[(materia or "?", anno(v.get("classe")))].append((cartella, v))
    # UDA la cui verifica non è ancora registrata: compaiono comunque, con quello che c'è
    for chiave, u in C.get("uda", {}).items():
        if u.get("verifica") in C.get("verifiche", {}): continue
        materia = u.get("materia") or chiave.partition("/")[0]
        gruppi[(materia or "?", anno(u.get("classe")))].append((chiave.partition("/")[2], {"_uda": u}))

    righe = [
        "# Registro verifiche",
        "",
        "Pagina generata da `strumenti/aggiorna_wiki.py` a partire da `verifiche.config.json`: "
        "non modificarla a mano, si riscrive a ogni aggiornamento del config.",
        "",
        f"- Pagina studenti generica (trova da sola la verifica aperta): {sito}",
        f"- Pannello docente: {sito}docente.html",
        f"- Foglio da stampare per gli studenti (nome, codice, schema del contesto, appunti; si consegna): {sito}foglio.html — con il titolo: {sito}foglio.html?t=Titolo",
        f"- Testi per Google Classroom: {sito}classroom.html",
        f"- Foglio \"Registro verifiche\": https://docs.google.com/spreadsheets/d/{C['registro_foglio']}/edit",
        f"- Cartella Drive \"Verifiche online\": https://drive.google.com/drive/folders/{C['drive_cartella_verifiche']}",
        "",
        "Colonne: **Docente** (📊 foglio correzioni, 🎛 pannello, 🔍 revisione) · **Studenti** (✅ verifica, 📝 preparazione con simulazione, 🖨 foglio da stampare) · "
        "**Classroom** (📋 testi pronti da copiare in Google Classroom) · **Lezione** (🧪 esercitazione, 📈 laboratorio o registro del processo, 📁 cartella Classroom). "
        "La pianificazione delle unità didattiche è nella pagina [[UDA|UDA]].",
        "",
    ]
    indice = []
    corpo = []
    for (materia, a) in sorted(gruppi, key=lambda g: (ordina_materia(g[0]), g[1])):
        titolo = f"{materia} - {a}"
        ancora = re.sub(r"[^a-z0-9 -]", "", titolo.lower()).replace(" ", "-")
        indice.append(f"- [{titolo}](#{ancora})")
        corpo += [f"## {titolo}", "",
                  "| Data | Classe | Verifica | Docente | Studenti | Classroom | Lezione |",
                  "|---|---|---|---|---|---|---|"]
        elenco = sorted(gruppi[(materia, a)], key=lambda x: (x[1].get("creata") or x[1].get("_uda", {}).get("data_verifica") or x[1].get("_uda", {}).get("inizio", ""), x[0]), reverse=True)
        for cartella, v in elenco:
            if "_uda" in v:
                u = v["_uda"]
                nome = (u.get("titolo") or cartella).replace("|", "/") + (" *(senza verifica)*" if u.get("senza_verifica") else " *(verifica da creare)*")
                corpo.append(
                    f"| {u.get('data_verifica') or 'inizio ' + u.get('inizio', '')} | {u.get('classe', '')} | {nome} "
                    f"| {voci([(foglio_url(u.get('foglio')), '📊 foglio correzioni'), (u.get('revisione'), '🔍 revisione esercizi e verifica')])} "
                    f"| — | — "
                    f"| {voci(lezione(u.get('artefatto'), u.get('laboratorio'), u.get('carta')))} |")
                continue
            f = v["foglio"]
            nome = (v.get("titolo") or cartella).replace("|", "/")
            corpo.append(
                f"| {v.get('creata', '')} | {v.get('classe', '')} | {nome} "
                f"| {voci(docente(sito, f, [(v.get('revisione'), '🔍 revisione esercizi e verifica')]))} "
                f"| {voci(studenti(sito, v, nome))} "
                f"| {voci(classroom(sito, v, nome))} "
                f"| {voci(lezione(v.get('lezione'), v.get('laboratorio'), v.get('carta'), 'laboratorio'))} |")
        corpo.append("")

    testo = "\n".join(righe + indice + [""] + corpo)
    os.makedirs(wiki, exist_ok=True)
    open(os.path.join(wiki, PAGINA), "w", encoding="utf-8").write(testo)
    open(os.path.join(wiki, "UDA.md"), "w", encoding="utf-8").write(pagina_uda(C, sito))
    home = os.path.join(wiki, "Home.md")
    if not os.path.exists(home):
        open(home, "w", encoding="utf-8").write("# Verifiche online\n\n- [[Registro verifiche|Registro-verifiche]]\n")
    # la barra laterale si riscrive sempre: così segue il config (sito, foglio del registro)
    open(os.path.join(wiki, "_Sidebar.md"), "w", encoding="utf-8").write(
        "**[[Registro verifiche|Registro-verifiche]]**\n\n**[[UDA|UDA]]**\n\n"
        f"- [Foglio \"Registro verifiche\"](https://docs.google.com/spreadsheets/d/{C['registro_foglio']}/edit)\n"
        f"- [Cartella Drive \"Verifiche online\"](https://drive.google.com/drive/folders/{C['drive_cartella_verifiche']})\n"
        f"- [Pannello docente]({sito}docente.html)\n"
        f"- [Foglio da stampare]({sito}foglio.html) (schema del contesto, codice, appunti)\n"
        f"- [Pagina studenti]({sito})\n")
    print(f"Scritto {PAGINA}: {sum(len(x) for x in gruppi.values())} verifiche in {len(gruppi)} gruppi")


if __name__ == "__main__":
    main()
