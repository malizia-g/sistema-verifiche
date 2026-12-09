---
name: "crea-uda"
description: "Prepara un'unità didattica (UDA) di Fabio in tre fasi: progetta il percorso con la Claude Education Skills Library e produce l'artefatto della lezione-esercitazione guidata e il foglio correzioni unico (processo + griglia); poi un documento di revisione con esercizi e verifica da far approvare; infine, con la skill crea-verifica-online, preparazione, verifica, foglio da stampare e wiki. Usala quando Fabio dice «prepara la lezione / l'UDA / il percorso su …»."
---

# Crea un'UDA (lezione + esercitazione + verifica)

Fabio insegna informatica all'IIS Galvani (TPSI, Sistemi e reti; classi 3ª-5ª). Un'UDA completa per lui ha sei pezzi, tutti collegati nella wiki del repository `malizia-g/sistema-verifiche` (pagine **UDA** e **Registro verifiche**):

| Pezzo | Icona nella wiki | Cos'è |
|---|---|---|
| Foglio correzioni | 📊 | **un solo** Google Sheet per l'UDA: schede `processo` e `criteri processo` (voto di processo), `griglia` (correzione della verifica), più le schede della verifica online quando la si crea |
| Pannello | 🎛 | `docs/docente.html?v=<ID foglio correzioni>` |
| Esercitazione | 🧪 | l'artefatto della lezione (pagina claude.ai) da proiettare e dare alla classe |
| Preparazione alla verifica | 📝 | pagina pubblica su GitHub Pages con simulazione |
| Foglio da stampare | 🖨 | `docs/foglio.html?t=<titolo>` |
| Verifica | ✅ | la pagina della verifica online su GitHub Pages |

In più: la **cartella Classroom** (📁) con le foto del quaderno e il **documento di revisione** (🔍).

**Il lavoro va in tre fasi, e tra una fase e l'altra Fabio approva:**

1. **UDA** (sezioni 0-3): progetto, artefatto della lezione, foglio correzioni, cartella Classroom.
2. **Documento di revisione** (sezione 4): un testo leggero (markdown) con la descrizione degli esercizi della preparazione e della verifica, da far rivedere a Fabio. **Non creare nessun artefatto della verifica prima che Fabio l'abbia approvato.**
3. **Completamento con gli artefatti** (sezioni 5-7): preparazione, verifica online, foglio da stampare, wiki.

Se l'artefatto della lezione esiste già (UDA iniziata fuori da questo flusso), riportala nel sistema: foglio correzioni, config e wiki, poi si riparte dalla fase 2.

Modello da imitare: l'artefatto «Ripassone Angular e Git · 5F» (https://claude.ai/artifact/Fxzio4gyRzWhM6QX3TEPvB, si legge con Artifact `read`) e la sua UDA nel config del repository (`uda` → `TPSI/ripassone-angular-git-5F`).

## 0. Prima di tutto: le informazioni che servono

Se nella richiesta manca qualcosa di questo elenco, **chiedilo** con AskUserQuestion (al massimo 4 domande per volta, con le opzioni più probabili e quella consigliata per prima). Non inventare date o orari.

- classe e materia; argomento e punto del programma (numerazione delle lezioni di Fabio, es. `05.3`);
- **ore a settimana** della materia in quella classe e **quante ore** dare all'UDA;
- **data di inizio** e **quando pensa di fare la verifica** (e se vuole un checkpoint intermedio); la verifica dura **1h20 (80 minuti)** salvo che Fabio decida diversamente;
- cosa sanno già (prerequisiti) e da quale materiale partire (lezioni, documenti Drive, esercitazioni precedenti, un artefatto vecchio);
- ambiente di lavoro (Codespaces, laboratorio, Packet Tracer…) e se si lavora in coppia o da soli;
- valutazione: solo verifica, o anche voto di processo (quaderno, Git, regolarità) come nel Ripassone; livelli ● ◆ ★ sì o no;
- **contesti**: proporne 5-7 tra cui lo studente sceglie (stessa struttura, dati diversi);
- elenco degli studenti (serve alla verifica; si può chiedere dopo).

Riassumi le risposte in 5 righe e chiedi conferma prima di produrre.

## 1. Progetta con la Claude Education Skills Library

Usa le skill della libreria (prefisso `education-agent-skills:`) per le parti di progettazione, poi adatta il risultato allo stile di Fabio (testi brevi, molto visivo, italiano semplice):

- `backwards-design-unit-planner`: obiettivi → evidenze (verifica, quaderno) → attività;
- `kud-chart-author` o `kud-knowledge-type-mapper`: cosa devono sapere, capire, saper fare;
- `learning-progression-builder` / `scope-and-sequence-designer`: le sezioni S0…Sn e il loro ordine, con le ore;
- `cognitive-load-analyser`: una cosa nuova per sezione, schema prima del codice;
- `retrieval-practice-generator` e `hinge-question-designer`: le «verifiche lampo» di fine sezione;
- `metacognitive-prompt-library` / `self-explanation-prompt-designer`: le domande del quaderno;
- `ai-learning-boundary-mapper`: cosa può fare l'AI (codice) e cosa no (risposte del quaderno);
- `criterion-referenced-rubric-generator`: i criteri del voto di processo;
- `differentiation-adapter`: livelli ● ◆ ★ e aiuti;
- `assessment-validity-checker`: controllo finale della verifica.

Se una skill non è disponibile, fai quel passo da solo.

## 2. L'artefatto della lezione

Pubblicalo con il tool Artifact (carica prima `artifact-design`; `artifact-diagramming` per gli schemi). Struttura del Ripassone, da riprendere:

- **in cima**: scelta del contesto (la pagina si adatta: codice, schemi, domande), regole del gioco (quaderno, foto su Classroom, un commit per sezione, «chiedi all'AI, al professore o a un compagno», interrogazione), come verrai valutato (processo + verifica a livelli), come consegnare le foto (`Cognome_S05.pdf`);
- **mappa del progetto**: architettura e piano Git (branch, merge, tag) con un grafo che si anima;
- **ogni sezione S0…Sn**: obiettivo → schema → FAI (passi) → TESTA (checklist) → riquadro «chiedi all'AI» → verifica lampo (non è voto) → **quaderno** con domande ● base, ◆ fino all'8, ★ per il 10 (tag SCHEMA / OUTPUT / TABELLA) → fine sezione Git (comandi del commit);
- **note per il docente** in riquadri gialli nascondibili (tempi, versioni, scelte tecniche da verificare);
- **recap** finale con la checklist delle competenze.

Verifica i dettagli tecnici con le versioni attuali (es. Angular zoneless, nomi dei file della CLI) e scrivili nelle note per il docente. Dopo la pubblicazione dai a Fabio il link.

## 3. Foglio correzioni e Classroom

- **Foglio correzioni (uno solo per l'UDA).** Google Sheet «<MATERIA> · <id> <titolo breve> · <classe>» nella cartella Drive della materia (`drive_cartelle_materie`). Schede, in quest'ordine:
  - `processo` e `criteri processo`: il registro del processo. Copiale con Sheets `copy_sheet_to_another_spreadsheet` dal modello più recente che Fabio indica (es. la griglia del checkpoint dell'UDA precedente), rinominale e aggiorna titolo, studenti e penalità (checkpoint, recupero entro la domenica, −3 per la copia palese salvo lavoro dichiarato in coppia). Controlla che le formule calcolino (locale it_IT: separatore `;`, decimali con la virgola).
  - `griglia`: la correzione della verifica, sul modello della griglia della 4F (`17fmBJFUKpDCP1kjMB8HaAbkcr5Z_kzzX0_dE5YaLYKE`): righe 1-4 titolo, bonus aiuto, livelli e istruzioni; riga 5 intestazioni; una riga per studente con le colonne di ogni esercizio (max), il totale su 30, voto = totale ÷ 3, aiuto e bonus, voto finale, note. Le colonne calcolate hanno formule `IF(…="";"";…)`; prova una riga con numeri finti e poi svuotala. Blocca 5 righe e 2 colonne.
  - Le schede della verifica online (`impostazioni`, `codici`, `domande`, `sessioni`, `risposte`, `eventi`) si aggiungono nella fase 3 (crea-verifica-online, A.5).
- **Cartella Classroom**: è quella del compito «<titolo>» creato da Fabio in Classroom; chiedi il link quando l'ha creato.
- **Testi per Classroom**: per il lancio dell'UDA scrivi tu l'annuncio (link all'artefatto, regole, come consegnare, date). Per la preparazione e la verifica usa la pagina `docs/classroom.html` del sito (i link sono nella wiki).
- Registra subito l'UDA nel config e nella wiki (sezione 6), anche senza verifica: la riga compare nel Registro con «verifica da creare».

## 4. Documento di revisione (fase 2)

Prima di qualsiasi artefatto della verifica scrivi un **markdown leggero** e caricalo come Google Doc **privato** nella cartella Drive della materia (Drive `create_file` con `contentMimeType: text/markdown`, titolo «<MATERIA> · <id> <titolo> · <classe> · revisione verifica»). Mai nel repository: è pubblico e il documento contiene la verifica. Rileggilo con `read_file_content` per controllare che tabelle e codice siano passati bene.

Contenuto, breve:

1. **Stato dell'UDA**: tabella dei pezzi con icona, link e stato (fatto / dopo la revisione).
2. **L'UDA in breve**: classe, ambiente, date, checkpoint e penalità, sezioni S0…Sn, data e durata della verifica.
3. **Preparazione** (pubblica): contesto diverso da verifica ed esercitazione, esercizi di simulazione, 3 domande aperte di teoria **diverse** da quelle della verifica.
4. **Verifica** (privata): 80 minuti, 30 punti, 4 scenari nuovi in tabella (app, componenti, dati, branch…) e i contesti già usati da escludere; ogni esercizio con punti e livello; le crocette come tabella di coppie A/B (concetto, versione A, versione B); le domande aperte A/B con i criteri di correzione a mezzi punti. Già qui controlla che nessuna domanda contenga la risposta di un'altra (sintassi o frase giusta scritta nel testo, nel codice, nello schema o in una domanda facile): vedi la regola in crea-verifica-online.
5. **Domande per Fabio**: data, scelte di punteggio aperte, cosa stampare.

Manda a Fabio il link e aspetta: corregge nel documento o con i commenti (leggili con `read_file_content` e `includeComments: true`). Solo dopo la sua approvazione passa alla sezione 5.

## 5. Verifica e preparazione (fase 3)

Invoca la skill **crea-verifica-online** (parte A per la verifica, parte C per la preparazione con simulazione) partendo dal documento di revisione approvato: è la specifica, non riprogettare. Dille che il foglio correzioni dell'UDA esiste già: le schede della verifica vanno **aggiunte a quello** (A.5, caso «foglio dell'UDA»), non in un foglio nuovo. Le domande aperte (verifica e preparazione) sono di teoria, «spiega con parole tue», su concetti diversi tra verifica e preparazione; la preparazione è pubblica e non deve mai somigliare alla verifica. Passale: argomento, classe, data e durata della verifica, livelli, contesti già usati nell'esercitazione (la verifica ne usa di **nuovi**), le domande del quaderno (la verifica verifica quei concetti, ambientati in un contesto nuovo, senza ricalcare l'esercitazione).

## 6. Wiki e config

Nel repository (`verifiche.config.json`):

- nella sezione `"uda"`: `"<MATERIA>/<id-uda>": {titolo, classe, materia, argomento, ore, ore_settimana, inizio, checkpoint, data_verifica, durata_min (80), artefatto, foglio: "<ID foglio correzioni>", laboratorio: "<link alla scheda processo, …/edit#gid=…>", carta, revisione: "<link al documento di revisione>", verifica: "<MATERIA>/<id-verifica>", note}`;
- UDA **senza verifica** (solo voto di processo): niente campo `verifica`, metti `"senza_verifica": true`; la wiki scrive «senza verifica» invece di «verifica da creare». Il foglio correzioni ha solo `processo` e `criteri processo`.
- nella verifica (fase 3): `"foglio"` = lo **stesso** ID del foglio correzioni, poi `"lezione"`, `"laboratorio"`, `"carta"`, `"revisione"`, `"preparazione"`, `"data_verifica"`, `"durata_min"`, `"livelli"`, `"aiuto"`.

Commit e push del config: il workflow *Aggiorna wiki* riscrive le pagine **UDA** e **Registro verifiche**. Controlla che il run sia verde (`gh run list --workflow wiki.yml -L 1`).

Formato della tabella del Registro (lo fa `strumenti/aggiorna_wiki.py`, non a mano): in ogni cella un elenco puntato, una voce per riga, ogni link con la sua icona. Docente: 📊 foglio correzioni, 🎛 pannello, 🔍 revisione. Studenti: ✅ verifica, 📝 preparazione, 🖨 foglio da stampare. Classroom: 📋 testo esercitazione, 📋 testo verifica. Lezione: 🧪 esercitazione, 📈 registro del processo o laboratorio, 📁 cartella Classroom. Un'UDA senza verifica registrata compare con «verifica da creare». Se aggiungi un tipo di link nuovo, dagli un'icona nello script.

## 7. Consegna a Fabio

A ogni fase un riepilogo breve: link ai pezzi pronti (con le icone) e alla pagina UDA della wiki, piano delle ore con le date, cosa deve fare lui (fase 1: creare il compito Classroom; fase 2: rivedere il documento; fase 3: stampare il foglio della verifica, provare con Prova Docente).
