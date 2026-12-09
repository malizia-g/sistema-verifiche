---
name: "crea-verifica-online"
description: "Trasforma un'esercitazione o una lezione in una verifica online anti-copiatura (GitHub Pages + Apps Script unico) e la pubblica; prepara anche l'esercitazione per gli studenti (preparazione alla verifica), aggiorna la verifica mentre Fabio la rivede e la corregge dopo con la griglia di valutazione."
---

# Crea (e correggi) una verifica online

Se Fabio sta preparando un'intera unità didattica (lezione + esercitazione + verifica), parti dalla skill **crea-uda**, che usa questa.

Sistema di Fabio (IIS Galvani): una sola pagina per gli studenti su GitHub Pages, **un solo Apps Script** che fa da server per tutte le verifiche, e **un Google Sheet per ogni verifica**, elencato nel foglio "Registro verifiche (server)". Lo script non si tocca mai: per una verifica nuova si crea solo il foglio e lo si registra.

## Dove sta tutto

- **Repository:** `malizia-g/sistema-verifiche`. Si aggiunge con `add_repo` (access `push`) e si clona.
  - Leggi prima `LEGGIMI.md` e `verifiche.config.json`: dentro ci sono gli ID del registro, le cartelle Drive per materia e l'URL del sito.
  - Esempio completo da imitare: la verifica della 5F, `ripassone-fullstack-5F (sorgenti con chiave, v4).zip` nella cartella Drive TPSI (la v4 del 1/12 ha le domande facili e la penalità per lo schema mancante). Il suo `build.py` genera `domande.json` e `chiave.json` con tutti i tipi: contesto, `messaggi` a righe, `sequenze` a righe con `fig`, `riquadri` con `scelte`, crocette, aperte, livelli e domande facili (`facile(…)` e il dizionario `F`). Scarica lo zip con Drive `download_file_content` ed estrailo in `verifiche/<MATERIA>/`.
- **Sorgenti:** ogni verifica sta in `verifiche/<MATERIA>/<id-verifica>/` con `domande.json`, `chiave.json`, `studenti.csv`, `codici.csv` e `bigliettini.html`.
- **Wiki:** la tabella del Registro la scrive `strumenti/aggiorna_wiki.py`: ogni cella è un elenco puntato con un link per riga e la sua icona (📊 foglio correzioni, 🎛 pannello, 🔍 revisione, ✅ verifica, 📝 preparazione, 🖨 foglio da stampare, 📋 testi Classroom, 🧪 esercitazione, 📈 laboratorio, 📁 cartella Classroom). Non scriverla a mano: aggiorna il config. Un campo nuovo del config va aggiunto anche nello script, con la sua icona.
- **Sito:** GitHub Pages pubblicato dalla **radice** del repository; le pagine stanno in `docs/`. Il pannello docente è `docs/docente.html?v=<ID-foglio>` (senza `docs/` dà 404). Altre pagine: `docs/codice.html` (ritiro del codice con il QR), `docs/foglio.html?t=<titolo>` (foglio da stampare), `docs/prepara.html?p=<nome>` (preparazione alla verifica, contenuti in `docs/prepara/` generati da `preparazioni/<nome>/build.py`).
- **Strumenti** (in `strumenti/`):
  - `valida.py` controlla domande e chiave;
  - `incroci.py` trova le domande che danno la risposta ad altre;
  - `crea_codici.py` crea codici e bigliettini;
  - `prepara_foglio.py --xlsx` crea il foglio da caricare;
  - `importa_raccolta.py` porta i dati del foglio nella cartella `raccolta/`;
  - `correggi.py` calcola i voti.

## A. Creare una verifica

### 1. Raccogli il materiale

Servono:
- l'esercitazione o lezione di partenza, come file allegato, documento Drive o link;
- materia (TPSI, SISTEMI, …), classe, durata in minuti (di solito **80**, cioè 1h20, salvo che Fabio decida diversamente);
- l'elenco degli studenti (nome, classe).

Se la verifica fa parte di un'UDA (skill crea-uda), la specifica è il **documento di revisione** approvato da Fabio (link nel campo `revisione` dell'UDA nel config): leggilo con `read_file_content` e `includeComments: true` e seguilo. Non creare la verifica se Fabio non l'ha ancora approvato.

Se manca l'elenco degli studenti, chiedilo; nel frattempo puoi preparare domande e chiave. Leggi tutto il materiale, poi annota concetti chiave, procedure, comandi ed errori tipici degli studenti. Gli errori tipici serviranno come distrattori.

### 2. Progetta la verifica secondo le regole di Fabio

- **Punteggio:** 30 punti, voto = punti ÷ 3.
- **Scenari:** 4, cioè contesti diversi con gli stessi parametri (nomi di progetto, componenti, branch, reti, indirizzi…). Nel testo si usano come `%parametro%`. Ogni parametro deve esistere in tutti e 4 gli scenari.
- **Tipi di esercizio.** Mescolali, adattandoli alla materia:
  - `sequenze` (circa 8-10 punti): una procedura divisa in passaggi tra stati A→B→C… Per ogni stato scrivi una nota breve, lo stato git o della rete e l'output del terminale. Le strisce di comandi sono tante, con almeno 5-6 distrattori tratti da errori reali. Una soluzione può avere più alternative e parti in qualsiasi ordine (sotto-lista in `seq`).
  - `riquadri` (circa 6-8 punti): codice o configurazione con buchi `[[1]]`, `[[2]]`… da riempire scegliendo strisce. Servono distrattori plausibili, del tipo "quasi giusto".
  - `crocette` (circa 8 punti): 10 coppie A/B di pari difficoltà, almeno 4 opzioni, `punti_per_domanda` 0.8.
    - Soprattutto concetti; al massimo 3 domande sui comandi.
    - Niente opzioni ovvie: ogni distrattore deve corrispondere a un errore reale.
    - La risposta giusta non deve essere la più lunga.
    - Id delle opzioni opachi, per esempio `o3f9a`, mai a/b/c.
  - `aperte` (circa 6 punti): 3 coppie A/B da 2 punti, ognuna con la sua traccia di correzione in chiave. **Sono di teoria**: «spiega con parole tue cos'è e a cosa serve» un concetto (proxy, CORS, Observable, dependency injection, transazione, API REST…), con un esempio preso dal contesto. Non devono ripetere le scene del diagramma, le crocette o i riquadri: Fabio le vuole diverse dalla prima parte.
- **Concetti, non l'esercitazione.** Fabio vuole verificare i concetti appresi, non il ricordo dell'esercitazione (niente messaggi di commit, nomi di sezioni o passi specifici del laboratorio). Ogni domanda deve essere spiegata e ambientata nel contesto della verifica: chi fa cosa, in quale pezzo del sistema, con quali nomi.
- **Contesto all'inizio.** In `domande.json` metti `"contesto"`: HTML (con i `%parametri%`) che descrive il sistema della verifica, per esempio una tabella con database, backend, frontend e Git, cosa contiene ognuno e su che porta gira. La pagina lo mostra in alto; le domande lo richiamano. I parametri degli scenari devono stare bene con gli articoli italiani: niente articolo dentro il nome del contesto (`CineGalvani`, non `il cinema CineGalvani`) e nomi dello stesso genere in tutti gli scenari.
- **Schema dell'architettura nel contesto.** Dopo la frase introduttiva e prima della tabella metti uno **schema SVG** dell'app, con i `%parametri%`: i pezzi e chi contiene chi (per Angular l'albero dei componenti con i selettori), i dati (es. il vettore a caselle con gli indici), cosa si vede nella pagina e le frecce del dato o dei messaggi. Generalo in `build.py` (vedi `_fig()` nella 02.4 Dati e vettori 4F, sorgenti v2 su Drive) e usa i colori della pagina (`var(--accent2)`, `var(--ink)`, `var(--card)`). Lo chiede Fabio (7/12) per far capire subito il sistema.
  - **Nessuna soluzione nelle etichette.** Prima di pubblicare confronta le etichette con le risposte di riquadri, righe e crocette: niente sintassi che è una risposta (tipo `string[]`, `@for (… of …; track …)`, `[x]="y"`, `imports`, `proxy.conf.json`…) né parole su cui c'è una domanda (es. «istanze»). Scrivi a parole: «il padre passa a ogni figlio il suo elemento».
  - Fai uno screenshot dello schema con lo scenario dai **nomi più lunghi**: le etichette ai bordi si tagliano facilmente.
- **Nessuna domanda risponde a un'altra.** Il testo, il codice, le opzioni e le domande facili di un esercizio non devono contenere la risposta di un altro: lo studente la copia da lì (Fabio, 9/12, sulla 02.4 Dati e vettori 4F). Casi reali di quella verifica:
  - la crocetta «Perché nel ciclo serve `[inp]="v"`…?» scriveva la risposta del riquadro `<sel [inp]="v" />`;
  - `{{ inp }}` (riquadro 7) stava già nello schema del contesto;
  - `@Input()` (riquadro 6) compariva nel testo di due crocette ●;
  - le crocette «Cosa fa `git switch -c …`?» e «Cosa fa `git push -u origin …`?» davano due righe giuste della sequenza;
  - «3 istanze» era il buco giusto di una domanda facile e compariva come testo in altre due.

  Le domande sullo stesso concetto vanno bene, ma scritte in modo che **non mostrino la sintassi o la frase giusta** che serve altrove: «cosa succede se togli le quadre?» invece di riscrivere `[inp]="v"`; la crocetta su un comando git usa un comando diverso da quello della sequenza. Attenzione anche alle domande facili: arrivano dopo, ma restano sullo schermo.
- **Foglio della verifica e schema obbligatorio.** In cima al contesto e nelle istruzioni scrivi che lo studente, **prima di cominciare**, sul foglio stampato (`docs/foglio.html`, fronte e retro) mette nome, classe e codice e **schematizza le informazioni del contesto** (pezzi e porte, tabelle con le colonne, API, pagine e servizi, chi parla con chi), così durante la verifica guarda il suo schema e non va su e giù per la pagina. Scrivi chiaro: **«Chi non fa lo schema perde 3 punti.»** Il retro è per gli appunti; il foglio si consegna. In correzione la penalità va nella colonna `malus` di `aperte.csv` (3, nota «schema del contesto mancante»). Ricorda a Fabio di stampare il foglio (`<sito>docs/foglio.html?t=<titolo>`).
- **Architettura: chi parla con chi.** Quando la materia ha più pezzi che si parlano (browser, server, database, rete), usa il tipo `messaggi`: `partecipanti` (colonne del diagramma: per il full-stack Browser «qui gira Angular», **Server front-end** «ng serve :4200 + proxy», Flask, MySQL), `strisce` con `da`, `a`, `t` (messaggi, compresi quelli impossibili come distrattori, per esempio browser → MySQL), `passaggi` con un `titolo` che descrive una scena e le `righe` (vedi sotto). La casella di ogni riga sta sulla freccia, che si disegna appena lo studente sceglie; nelle opzioni i pezzi sono scritti da sinistra a destra con la freccia nel verso del messaggio (`Browser ← Server front-end: …`). In chiave: `tipo: "messaggi"`, `passaggi: {P1: {punti, righe: [id giusti]}}`. Serve a far capire che è il browser a fare le chiamate.
- **Gli schermi sono vicini: niente copiature a colpo d'occhio.** In laboratorio gli studenti hanno gli schermi a pochi centimetri, anche tra file diverse. Studenti vicini (anche di file diverse) devono avere domande **abbastanza diverse**, non solo con altri nomi: tutto ciò che si riconosce da lontano senza leggere (la forma di una freccia, la posizione di una risposta, la sagoma di un blocco di codice, l'ordine delle domande) deve cambiare da uno studente all'altro.
  - Scenari: cambiare solo i nomi (cinema → concerti) non basta. Fai variare anche il contenuto: coppie A/B in tutti gli esercizi dove si può (crocette, aperte, domande ◆ ★), e dove c'è una struttura fissa cambia qualcosa di sostanza tra gli scenari (un passo in più, un caso diverso, un errore diverso da trovare).
  - `messaggi`: le colonne del diagramma sono già mescolate per ogni studente (la stessa freccia va in un'altra direzione sullo schermo). Non mettere `"colonne_fisse": true` se non c'è un motivo. Caso reale (5F, 9/12): due studenti vicini hanno avuto le stesse 23 scelte nell'esercizio «chi parla con chi», compresi errori rari, perché il diagramma era identico per tutti.
  - Quando assegni gli scenari con `crea_codici.py` e quando stampi i bigliettini, fai in modo che studenti vicini (in ordine alfabetico o di postazione) non abbiano lo stesso scenario.
  - In correzione controlla le coppie con molti **errori in comune** (non risposte giuste in comune): sono l'indizio più forte. Riportali a Fabio come indizi, con i tempi di modifica dalle `tempi` delle consegne, senza togliere punti.
- **Massimo 6 opzioni per ogni scelta.** Fabio non vuole menu lunghi. In `sequenze` e `messaggi` usa `"righe"` (una casella per comando/messaggio, ognuna con la giusta + 2-5 distrattori pensati per quel passo: verso sbagliato, salto del proxy, browser → MySQL, comando quasi giusto); nei `riquadri` usa `"scelte"` per ogni riquadro. `valida.py` dà errore oltre 6. Nei `messaggi` a righe la casella sta sulla freccia.
- **Architettura sempre presente.** Nelle verifiche full-stack metti domande su chi fa cosa: dove gira il codice, chi invia le richieste, chi parla con il database, chi ha le credenziali, cosa succede se un pezzo è spento, che protocollo c'è in ogni tratto.
- **Strisce chiare.** La pagina spiega da sola come si risponde a `sequenze`, `riquadri` e `messaggi`. Aiuta con gli schemi: negli stati delle sequenze puoi mettere `"fig"` (SVG inline, per esempio il grafo dei commit con i branch); nei riquadri metti commenti nel codice che dicono cosa deve fare ogni riga.
- **Livelli (● ◆ ★).** Se il lavoro di partenza promette una verifica a livelli (come il Ripassone della 5F), metti in ogni esercizio `"livello": "base" | "medio" | "difficile"` e il simbolo nel titolo. Di regola: ● 21 punti (fino al 7), ◆ 3 punti (fino all'8), ★ 6 punti (fino al 10). Tutti vedono tutto; la regola «le ◆ e ★ contano solo se…» la applica Fabio guardando i subtotali della griglia.
- **Domanda più facile.** Sulle domande ◆ e ★ (crocette o aperte) lo studente può passare a una **domanda più facile sullo stesso concetto, di tipo diverso e a risposta chiusa**. Non è un suggerimento accanto alla domanda (non funzionava: togliere 2 opzioni lascia intatto il ragionamento difficile e la spiegazione non aiuta a scrivere l'aperta): la domanda originale sparisce e lo studente risponde solo a quella facile. Non si torna indietro e Fabio lo vede negli eventi.
  - Formato: `"aiuto": {"costo": …, "facile": {…}}`. `facile` è `{"tipo": "completa", "t": "<consegna>", "testo": "frase con [[1]], [[2]]…", "buchi": {"1": [{id, t}, …], …}}` (frase da completare con un menu per buco, 2-3 opzioni per buco, al massimo 6) oppure `{"tipo": "crocetta", "t": "<domanda>", "opzioni": [{id, t}, …]}`. Le soluzioni vanno **solo** in `chiave.json`, nell'esercizio: `"facili": {"<id domanda>": "<id opzione>" | {"1": "<id>", …}}`. Allo studente arriva solo dopo la richiesta, e senza soluzione.
  - Da aperta a chiusa: per le ★ la facile è una frase da completare (4-5 buchi) che ripercorre la risposta modello (definizione, chi fa cosa nel contesto, esempio). Per le ◆ una frase con 2-4 buchi che spezza il ragionamento in passi.
  - Deve essere **più facile ma non banale**: distrattori plausibili (gli errori tipici della classe), mai la risposta già scritta nella consegna.
  - La facile vale sempre **0,5 punti** (◆ da 1: costo 0,5; ★ da 2: costo 1,5), così chi semplifica tutto senza errori arriva al massimo a 8 (21 + 1,5 + 1,5 = 24 su 30), deciso con Fabio il 1/12. Nelle «completa» ogni buco giusto vale una parte uguale. Corregge `correggi.py` da solo, anche le ★ facili (niente `aperte.csv` per quelle).
  - `valida.py` controlla che ogni facile abbia la soluzione in chiave e che le soluzioni stiano tra le opzioni. Il vecchio formato `{"t", "togli", "costo"}` funziona ancora ma dà un avviso: non usarlo più.
  - Scrivilo nelle istruzioni della verifica: «Sulle ◆ e sulle ★ puoi passare a una domanda più facile sullo stesso argomento, a risposta chiusa: vale 0,5 punti, non si torna indietro e il professore lo vede.»
- **Poco testo.** Gli studenti non amano leggere: consegne brevi, molto contenuto visivo (stati, terminale, codice).
- **Sistemi e reti.** Ridisegna sempre la parte di rete a cui ti riferisci (indirizzi, interfacce) dentro il testo o negli stati.
- **Formati.** Sono descritti nella tabella di `LEGGIMI.md`. Copia la struttura dall'esempio 00.1.3.

Scrivi `domande.json` (senza soluzioni) e `chiave.json` in `verifiche/<MATERIA>/<id>/`. L'id segue la numerazione delle lezioni di Fabio, per esempio `08.4.5-firewall`.

### 3. Valida

`python strumenti/valida.py verifiche/<MATERIA>/<id>`. Correggi finché ci sono ERRORI. Sistema anche gli avvisi sensati, per esempio la risposta giusta troppo lunga o i pochi distrattori.

Poi `python strumenti/incroci.py verifiche/<MATERIA>/<id>`: per ogni risposta giusta (crocette, riquadri, righe, buchi delle facili, tracce delle aperte) cerca i suoi pezzi di codice e le sue frasi nel resto della verifica (contesto e schema, codice dei riquadri, stati delle sequenze, testi e opzioni delle altre domande). Leggi ogni segnalazione e riscrivi le domande che regalano una risposta; i falsi allarmi (parole comuni, `@for` citato in una consegna) si lasciano. Rilancia finché restano solo falsi allarmi e dillo a Fabio nel riepilogo. Rifallo anche dopo ogni modifica della revisione (5b).

### 4. Codici

- Scrivi `studenti.csv` (`nome,classe`). Il codice di test **Prova Docente** lo aggiunge sempre `crea_codici.py` (se manca): ogni verifica deve averlo, e va dato a Fabio insieme agli altri.
- Lancia `python strumenti/crea_codici.py verifiche/<MATERIA>/<id> verifiche/<MATERIA>/<id>/studenti.csv`.

### 5. Foglio Google della verifica (mai a mano)

1. Lancia `python strumenti/prepara_foglio.py verifiche/<MATERIA>/<id> --xlsx <scratchpad>/<id>.xlsx`, poi `sha256sum` del file.
2. **Cartella della materia.** Se la materia non è in `drive_cartelle_materie`, crea la cartella dentro `drive_cartella_verifiche` con Drive `create_file` (mime folder) e aggiungila al config.
3. **Carica il foglio.** Usa Drive `create_file` con:
   - `contentMimeType: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`;
   - `base64Content: sha256:<hash>:<percorso assoluto>`;
   - `parentId`: la cartella della materia;
   - titolo `<MATERIA> · <id> <titolo breve> · <classe>`.

   Drive lo converte in Google Sheet.
4. **Controlla.** Con `get_values` leggi `codici!A1:E` e `impostazioni!A1:B3`: i codici devono essere testo e `aperta` deve valere `NO`.

Non scrivere le domande a mano con `update_values`: sono troppo lunghe e si rischiano errori di copia.

**Caso «foglio dell'UDA».** Se l'UDA ha già il suo foglio correzioni (campo `foglio` nella sezione `uda` del config, con le schede `processo`, `criteri processo`, `griglia`), non creare un foglio nuovo: tutto deve stare in un unico file.
1. Carica l'xlsx come al punto 3 ma con titolo `tmp verifica <id> (da cestinare)`: è un foglio temporaneo.
2. Con Sheets `copy_sheet_to_another_spreadsheet` copia nel foglio dell'UDA, una alla volta, le schede `impostazioni`, `codici`, `domande`, `sessioni`, `risposte`, `eventi` (e `ritiri` se c'è).
3. Rinomina le copie («Copia di domande» → `domande`, ecc.) con `updateSheetProperties`; mettile dopo `griglia`. Non toccare `processo`, `criteri processo` e `griglia`.
4. Controlla come al punto 4, poi cestina il temporaneo con Drive `trash_file`.
L'ID da registrare (punto 6) e da usare nel pannello è quello del foglio dell'UDA.

### 5b. Modificare la verifica dopo (revisione in tempo reale)

Fabio spesso rivede la verifica con il codice di Prova Docente e chiede modifiche mentre la tiene aperta. Non creare un foglio nuovo (cambierebbero link e pannello): sostituisci solo la scheda `domande` del foglio esistente.

1. Modifica `build.py`, rilancia, `valida.py` (0 errori), controlla la pagina con uno screenshot (Playwright, server di laboratorio `python server.py <copia in scratchpad> --password x --porta 8765`).
2. `prepara_foglio.py --xlsx` e carica l'xlsx su Drive come foglio temporaneo (`tmp domande … (da cestinare)`).
3. Sheets `copy_sheet_to_another_spreadsheet`: copia la scheda `domande` del temporaneo nel foglio della verifica (arriva come «Copia di domande»).
4. Un solo `update_spreadsheet`: `deleteSheet` della vecchia `domande` + `updateSheetProperties` della copia (`title: "domande"`, `index` della vecchia). Così la verifica non resta mai senza domande.
5. Cestina il temporaneo (`trash_file`). Lo script tiene in cache le domande per 1 minuto: Fabio ricarica la pagina (Ctrl+F5) e rientra con il codice.
6. Alla fine della revisione carica su Drive lo zip aggiornato dei sorgenti (`… (sorgenti con chiave, vN).zip`) e rinomina il vecchio «vN-1 sostituita».

### 6. Registra

- Leggi `registro!A:A` del foglio registro (`registro_foglio`) e aggiungi una riga: `id_foglio | verifica | materia | classe | creata (AAAA-MM-GG) | note`.
- Aggiungi la verifica in `verifiche.config.json`, sotto `verifiche`, con **tutti e quattro** i campi (servono alla wiki):
  `"<MATERIA>/<id>": {"foglio": "<ID-foglio>", "classe": "4E", "titolo": "<id numerico> <titolo breve>", "creata": "AAAA-MM-GG"}`.
  `titolo` e `creata` sono gli stessi della riga del registro.
  Campi facoltativi che usa la wiki: `"preparazione"` (vedi C), `"lezione"` (link all'artefatto della lezione), `"data_verifica"` (AAAA-MM-GG), `"ora_verifica"`, `"durata_min"`, `"livelli": true`, `"aiuto": true` (servono ai testi per Classroom). Se non sai la data, chiedila a Fabio.
  Se la verifica nasce da un lavoro di laboratorio, aggiungi anche `"laboratorio"` (link al foglio del lavoro, es. il registro del processo) e `"carta"` (link alla cartella Classroom con le risposte su carta o le foto del quaderno): la wiki li mostra accanto alla verifica. Se non li trovi, chiedili a Fabio.
- Lo script vede la nuova verifica entro circa 2 minuti.

### 7. Salva nel repository

- `verifiche.config.json` va **sempre** committato e pushato su `main`: non contiene soluzioni. Il push fa partire il workflow *Aggiorna wiki*, che riscrive la pagina wiki **Registro verifiche** (per materia e anno, con foglio, pannello docente e pagina studenti). Dopo il push controlla che il run sia verde (`gh run list --workflow wiki.yml -L 1`).
- Per la cartella della verifica, prima controlla che il repo sia **privato**: una richiesta anonima a `https://github.com/malizia-g/sistema-verifiche` deve rispondere 404.
  - **Se è privato:** commit di `verifiche/<MATERIA>/<id>/`, poi push.
  - **Se è pubblico:** NON fare il push della cartella della verifica, perché contiene le soluzioni. Salva invece la cartella come zip (`<id> (sorgenti con chiave).zip`) nella cartella Drive della materia con `create_file`, `disableConversionToGoogleType: true`: serve per la correzione. Avvisa Fabio.
  - In locale aggiungi `verifiche/` a `.git/info/exclude`, così la cartella non risulta tra i file da caricare.

Non mettere mai nel repo `raccolta/`, `risultati/` o `raccolta.json`: ci sono i dati degli studenti, e `.gitignore` li esclude già.

### 8. Consegna a Fabio

- Link studenti: il sito (senza `?v` la pagina trova da sola la verifica aperta che contiene il codice).
- Pannello: `<sito>docs/docente.html?v=<ID-foglio>`.
- Registro di tutte le verifiche: https://github.com/malizia-g/sistema-verifiche/wiki/Registro-verifiche
- Le risposte di questa verifica finiscono nel **suo** foglio (schede `sessioni`, `risposte`, `eventi`), non nel registro.
- Codici: una tabella in chat e `bigliettini.html` inviato con SendUserFile.
- In alternativa ai bigliettini (o insieme): dal pannello, **Codici con il QR…** mostra un QR; ogni studente lo inquadra con il telefono, sceglie il nome, scrive il codice nelle caselle del **foglio della verifica** e consegna il telefono; poi entra dal computer con il codice del foglio. Un nome = un ritiro, un telefono = un codice; Prova Docente è in fondo all'elenco e si ritira sempre. Ricordalo a Fabio.
- Foglio da stampare: `<sito>docs/foglio.html?t=<titolo>` (fronte: dati, codice, schema del contesto; retro: appunti; si consegna).
- Preparazione per la classe (se l'hai fatta, vedi C): `<sito>docs/prepara.html?p=<nome>`.
- Testi per Google Classroom: nella wiki, colonna **Classroom**, ci sono «📋 testo esercitazione» e «📋 testo verifica» (pagina `docs/classroom.html`: testo pronto con data, durata, link; Fabio lo modifica e preme Copia).
- Riepilogo: esercizi, punti, scenari, avvisi rimasti.
- Il giorno della verifica: password, scegli la verifica, **Apri la verifica**; alla fine **Chiudi gli accessi**.
- Ricordagli di provare prima con il codice di Prova Docente. Prima della verifica vera cancella le righe di Prova Docente da `sessioni` e `risposte`; puoi farlo tu con il connettore.

## B. Correggere una verifica

1. **Prendi i dati.**
   - Strada principale: con il connettore Sheets leggi le schede `codici`, `sessioni`, `risposte` ed `eventi` del foglio della verifica, come valori grezzi con la riga di intestazione. Salvale in `grezzi.json` come `{"codici": [[...]], "sessioni": [[...]], "risposte": [[...]], "eventi": [[...]]}`.
   - In alternativa Fabio scarica `raccolta.json` dal pannello e lo allega.
2. Lancia `python strumenti/importa_raccolta.py verifiche/<MATERIA>/<id> grezzi.json`, poi `python strumenti/correggi.py verifiche/<MATERIA>/<id>`.
   **Copia di sicurezza:** subito dopo, salva `grezzi.json` (o `raccolta.json`) come `<id> (risposte AAAA-MM-GG).zip` nella cartella Drive della materia, con `create_file` e `disableConversionToGoogleType: true`. Se il foglio viene svuotato o ripristinato, le risposte restano e la correzione si può rifare.
3. **Domande aperte: le correggi tu.** Le chiuse le corregge `correggi.py`. Per le aperte leggi le risposte (raggruppate per domanda in `report.html`) e assegna i punti seguendo le tracce in `chiave.json`. Scrivi tutto in `risultati/aperte.csv`:
   - `d1`, `d2`, `d3`: i punti delle domande aperte, a mezzi punti;
   - `bonus`, `malus`: solo se Fabio li ha indicati o se c'è un motivo chiaro (scrivilo nella nota). **Il bonus è in voti, non in punti**: si aggiunge al voto (massimo 10); il malus resta in punti sul totale di 30. Controlla nelle mail chi ha aiutato chi (lo studente aiutato scrive al docente «X mi sta aiutando»): chi ha aiutato prende **+0,5 voti** di bonus, con la nota «aiutato <nome>».
   - `note`: perché hai tolto punti, domanda per domanda, in breve (es. `Es.4 d1: manca il ruolo dell'indice`). Spiega solo quello che i numeri della griglia non dicono già.
   Poi rilancia `correggi.py`.
4. **Griglia di valutazione nel foglio della verifica.** `correggi.py` scrive `risultati/griglia.json`: una riga per studente, una colonna per esercizio, poi (se ci sono) i subtotali per livello ● ◆ ★ e «Spiegazioni chieste», poi Bonus (voti), Malus, Totale (30), Voto, Note. Voto = totale ÷ 3 + bonus, al massimo 10. Se scrivi la griglia con le formule, il totale è `SUM(esercizi)-malus` e il voto `MIN(10;ROUND(totale/3+bonus;2))`.
   Le domande facili le legge dagli eventi `aiuto` e le corregge con `facili` della chiave: valgono al massimo punti − costo; nelle note compare «domanda facile, x/y». Per le ★ passate alla facile non serve niente in `aperte.csv`. (Verifiche vecchie con «Chiedi spiegazione»: in `aperte.csv` metti il valore pieno, il tetto lo applica lo script.) Le note comprendono già gli errori delle domande chiuse e le tue note sulle aperte. Con il connettore Sheets crea (o svuota) la scheda **`griglia`** nel foglio della verifica e scrivi `griglia.json` da A1, così com'è; blocca la prima riga. Non toccare le altre schede.
   **Se il foglio è quello di un'UDA** (la scheda `griglia` ha già il modello con le formule, intestazioni in riga 5): non svuotarla. Scrivi `griglia.json` in una scheda `correzione automatica`, poi copia nella `griglia` solo le colonne da compilare (scenario, punti di ogni esercizio, crocette giuste, aperte, chi ha aiutato, note), studente per studente cercando il nome; le colonne con le formule si calcolano da sole.
5. **In chat:** il riepilogo dei voti, le aperte con punti e motivazione (Fabio può chiederti di cambiarli: aggiorna `aperte.csv`, rilancia, riscrivi la scheda), le coppie sospette e gli eventi da `report.html`, oppure "nessun segnale dai controlli".

   Le segnalazioni sono indizi da verificare, non prove.

## C. Preparazione alla verifica (esercitazione per gli studenti)

Quando Fabio la chiede: una pagina pubblica, senza tempo, con gli stessi tipi di esercizio della verifica e i pulsanti **Controlla**, **Risposta esatta** e **Spiegazione** per ogni blocco. Il pulsante **⏱ Simula la verifica** fa la simulazione a tempo (usa `durata_min` del JSON): soluzioni nascoste, alla fine correzione e punteggio.

- **Controllo automatico prima di pubblicare:** confronta le parole dei testi della preparazione con quelli della verifica (anche le ◆ e le ★) e riscrivi le coppie troppo simili. Vale anche al contrario: se cambi la verifica, ricontrolla la preparazione.
- **Mai le domande della verifica vera.** Il sito è pubblico: usa un contesto diverso (non uno dei 4 scenari) e domande diverse sugli stessi concetti, da un'altra angolazione. Prima di pubblicare confronta una per una le domande con quelle della verifica e cambia quelle quasi uguali.
- Scrivi `preparazioni/<nome>/build.py` (si può committare: non contiene la verifica) che genera `docs/prepara/<nome>.json`. Formato come `domande.json` con un solo scenario, più le soluzioni: nei passaggi `giuste` e `spiegazione`; nei riquadri `soluzioni` e `spiegazioni` (per riquadro); crocette e aperte come elenco `domande` con `giusta` o `modello` e `spiegazione`. Ogni spiegazione dice **perché**, non solo qual è la risposta.
- Le domande aperte della preparazione sono **di teoria**, come le ★ della verifica («spiega con parole tue cos'è e a cosa serve»), ma su **concetti diversi** da quelli delle ★ (es. verifica: proxy, CORS, Observable, DI, transazione, REST → preparazione: SPA e Router, binding, container, SQL injection). Ognuna ha `modello` e `spiegazione`.
- Massimo 6 opzioni per menu anche qui. In cima al contesto: «disegna lo schema su un foglio, poi rispondi».
- Nel config della verifica aggiungi `"preparazione": "<nome>"`: la wiki mette il link nella colonna Preparazione. Prova la pagina con Playwright (server statico su `docs/`) prima del push.

## Cose da sapere (decise con Fabio)

- Il rientro con lo stesso codice è permesso sullo stesso computer (il pannello segnala «N accessi», la ricarica lascia l'evento `pagina-chiusa-o-ricaricata`); da un altro computer serve **Sblocca**. Per far ricominciare da zero uno studente (o «Prova Docente» dopo un test) c'è **Azzera**: cancella sessione e risposte (anche la copia nel browser dello studente, che vale solo per la stessa sessione), gli eventi restano. **Chiudi** consegna al posto dello studente con l'ultimo salvataggio; **Riapri** lascia rientrare chi ha consegnato, con le sue risposte; **+5 min** per uno studente e **Aggiungi a tutti** (minuti a scelta) per tutti quelli in corso; il timer dello studente si aggiorna entro 20 secondi. **Tempo della verifica** (casella `tempoverifica`) cambia la durata rispetto a `durata_min` di `domande.json` (il predefinito, ripristinabile): vale per chi entra e chi è in corso guadagna o perde la differenza. Pannello e pagina studente sono gli stessi per tutte le verifiche: non servono copie per verifica.
- Fabio vuole controllare le pagine prima di darle alla classe: fai sempre uno screenshot delle parti nuove (Playwright è installabile con `pip install playwright && python -m playwright install chromium`).
- Nei testi niente popup (`confirm`, `alert`): fanno uscire dallo schermo intero. Le conferme vanno dentro la pagina.

## Se cambia il server

Se modifichi `apps-script/Codice.gs`, basta il push su `main`: il workflow *Pubblica Apps Script* lo carica con clasp e pubblica una nuova versione sulla stessa distribuzione, quindi l'URL resta lo stesso. Controlla che il run sia verde (`gh run list --workflow apps-script.yml -L 1`). Se fallisce con *Could not find script*, le credenziali nel secret `CLASPRC_JSON` sono scadute o di un altro account: avvisa Fabio. Il messaggio di errore "Contenuti HTML non corretti" vuol dire che sta girando una versione vecchia.