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


def voci(elenco):
    """più link nella stessa cella, separati da ·"""
    v = [f"[{t}]({u})" for u, t in elenco if u]
    return " · ".join(v) if v else "—"


def studenti(sito, v, nome):
    f = v["foglio"]
    return [(f"{sito}?v={f}", "verifica"),
            (sito + "prepara.html?p=" + v["preparazione"] if v.get("preparazione") else "", "preparazione"),
            (f"{sito}foglio.html?t={quote(nome + ' · ' + v.get('classe', ''))}", "foglio da stampare")]


def classroom(sito, v, nome):
    """i due «pulsanti»: la pagina classroom.html prepara il testo da copiare in Google Classroom"""
    par = {"t": nome, "c": v.get("classe", ""), "p": v.get("preparazione", ""), "data": v.get("data_verifica", ""),
           "ora": v.get("ora_verifica", ""), "min": str(v.get("durata_min", 60)),
           "livelli": "1" if v.get("livelli") else "", "aiuto": "1" if v.get("aiuto") else ""}
    q = "&".join(f"{k}={quote(str(x))}" for k, x in par.items() if x)
    return [(f"{sito}classroom.html?tipo=esercitazione&{q}" if v.get("preparazione") else "", "📋 esercitazione"),
            (f"{sito}classroom.html?tipo=verifica&{q}", "📋 verifica")]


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
        R += [f"- **Lezione:** {voci([(u.get('artefatto'), 'artefatto (esercitazione guidata)')])}",
              f"- **Processo:** {voci([(u.get('laboratorio'), 'registro del processo'), (u.get('carta'), 'cartella Classroom')])}"]
        v = ver.get(u.get("verifica", ""))
        if v:
            nome = v.get("titolo", u["verifica"])
            R += [f"- **Verifica:** {nome} · {voci([(f'{sito}docente.html?v={v['foglio']}', 'pannello')] + studenti(sito, v, nome))}",
                  f"- **Classroom:** {voci(classroom(sito, v, nome))}"]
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
        "Colonne: **Docente** (foglio correzioni, pannello) · **Studenti** (pagina della verifica, preparazione con simulazione, foglio da stampare) · "
        "**Classroom** (testi pronti da copiare in Google Classroom) · **Lezione** (artefatto della lezione, lavoro in laboratorio, risposte su carta). "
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
        elenco = sorted(gruppi[(materia, a)], key=lambda x: (x[1].get("creata", ""), x[0]), reverse=True)
        for cartella, v in elenco:
            f = v["foglio"]
            nome = (v.get("titolo") or cartella).replace("|", "/")
            corpo.append(
                f"| {v.get('creata', '')} | {v.get('classe', '')} | {nome} "
                f"| {voci([(f'https://docs.google.com/spreadsheets/d/{f}/edit', 'foglio correzioni'), (f'{sito}docente.html?v={f}', 'pannello')])} "
                f"| {voci(studenti(sito, v, nome))} "
                f"| {voci(classroom(sito, v, nome))} "
                f"| {voci([(v.get('lezione'), 'artefatto'), (v.get('laboratorio'), 'laboratorio'), (v.get('carta'), 'risposte su carta')])} |")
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
