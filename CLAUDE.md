# Verifiche online (IIS Galvani, prof. Fabio Malizia)

Istruzioni complete: `LEGGIMI.md`. In breve:

- Sito: GitHub Pages dalla **radice** del repository. La pagina studenti è `index.html`, che porta a `docs/`. Il pannello docente è `docs/docente.html?v=<ID-foglio>`.
- Server: un solo Apps Script (`apps-script/Codice.gs`). Lo pubblica il workflow `.github/workflows/apps-script.yml` a ogni push su `apps-script/`.
- Una verifica = cartella `verifiche/<MATERIA>/<id>/` + un Google Sheet registrato nel foglio "Registro verifiche" e in `verifiche.config.json`.
- Skill: **crea-uda** (unità didattica in tre fasi: artefatto della lezione e foglio correzioni unico → documento di revisione da far approvare → preparazione, verifica, foglio da stampare) usa **crea-verifica-online** (verifica, preparazione, correzione). Copia di riserva in `skills/`: dopo ogni modifica aggiorna anche quella, e rigenera il plugin `plugin/verifiche-galvani/` (le due skill in `skills/`, file `.plugin` = zip della cartella) da caricare su claude.ai con «Carica plugin».
- Strumenti in `strumenti/`: `valida.py`, `incroci.py` (domande che danno la risposta ad altre), `crea_codici.py`, `prepara_foglio.py`, `importa_raccolta.py`, `correggi.py`. In più `consegne_classroom.gs`: script del foglio «Consegne Classroom» (Drive di Fabio, ID `1HvY5GYgTBKtUlumdlwrzcJZbL5kSup7sJrypzdLGX7I`) che scarica le consegne di un compito Classroom (stato, data, link StackBlitz/GitHub, file). Script collegato `1IdaqjXyQk_gGORKbVRMCcmLLIctXtk3M4I9fvv1GBvSM80UKvShHA_mI`: si aggiorna con `clasp push` (manifest con il servizio avanzato Classroom). Non c'è un connettore Classroom: per leggere le consegne si usa l'**API JSON** di quel foglio, in autonomia, con `python strumenti/consegne.py corsi | compiti --corso … | studenti --corso … | consegne --corso … --compito … [--scrivi] [--json /tmp/x.json]` (corso e compito: ID o pezzo del nome; token in `~/.config/consegne-classroom/token`, uguale a «_api»!B1 del foglio). Dopo una modifica allo script: `clasp push` e `clasp deploy --deploymentId AKfycbx1CrY-sQtuELWJhBnv9uOf1i2kwLEHWKCSDUJBEYvL6GDzKIqZYN5KLaPGueSGh7oV` (stesso URL). Poi `leggi_stackblitz.py <link…>` legge i progetti StackBlitz consegnati (file di src/ con le date di modifica, `--codice` per il contenuto, `--out` per salvarli fuori dal repository); i repository GitHub si controllano con `gh api`.

Regole:

- **Il repository è pubblico.** Non fare commit di `verifiche/`, perché contiene le soluzioni. I sorgenti delle verifiche stanno come zip nella cartella Drive della materia.
- Non fare mai commit di `raccolta/`, `risultati/` o `raccolta.json`: sono dati degli studenti.
- Verifiche: 30 punti, voto = punti ÷ 3, 4 scenari, coppie A/B, testi brevi.
