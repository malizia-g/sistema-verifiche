---
name: "crea-uda"
description: "Prepara un'unità didattica (UDA) di Fabio su un argomento: progetta il percorso con la Claude Education Skills Library, produce l'artefatto della lezione-esercitazione guidata (come il «Ripassone Angular e Git» della 5F), il registro del processo, i testi per Classroom, e con la skill crea-verifica-online la verifica, la preparazione con simulazione e la registrazione nella wiki. Usala quando Fabio dice «prepara la lezione / l'UDA / il percorso su …»."
---

# Crea un'UDA (lezione + esercitazione + verifica)

Fabio insegna informatica all'IIS Galvani (TPSI, Sistemi e reti; classi 3ª-5ª). Un'UDA completa per lui è:

1. **un artefatto** (pagina claude.ai) con l'esercitazione guidata, da proiettare e dare alla classe;
2. **un registro del processo** (Google Sheet) e una **cartella Classroom** per le foto del quaderno;
3. **una verifica online** e **una preparazione** con simulazione, fatte con la skill **crea-verifica-online**;
4. **tutto collegato nella wiki** del repository `malizia-g/sistema-verifiche` (pagina UDA e Registro verifiche).

Modello da imitare: l'artefatto «Ripassone Angular e Git · 5F» (https://claude.ai/artifact/Fxzio4gyRzWhM6QX3TEPvB, si legge con Artifact `read`) e la sua UDA nel config del repository (`uda` → `TPSI/ripassone-angular-git-5F`).

## 0. Prima di tutto: le informazioni che servono

Se nella richiesta manca qualcosa di questo elenco, **chiedilo** con AskUserQuestion (al massimo 4 domande per volta, con le opzioni più probabili e quella consigliata per prima). Non inventare date o orari.

- classe e materia; argomento e punto del programma (numerazione delle lezioni di Fabio, es. `05.3`);
- **ore a settimana** della materia in quella classe e **quante ore** dare all'UDA;
- **data di inizio** e **quando pensa di fare la verifica** (e se vuole un checkpoint intermedio);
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

## 3. Processo e Classroom

- **Registro del processo**: Google Sheet «<titolo> - Registro del processo <classe>» con le schede `Processo` (studente, ultima sezione consegnata, checkpoint, penalità, criteri A-D, bonus, voto, note) e `Criteri` (parametri e formula), come quello della 5F. Mettilo nella cartella che Fabio indica (o chiedi dove).
- **Cartella Classroom**: è quella del compito «<titolo>» creato da Fabio in Classroom; chiedi il link quando l'ha creato.
- **Testi per Classroom**: per il lancio dell'UDA scrivi tu l'annuncio (link all'artefatto, regole, come consegnare, date). Per la preparazione e la verifica usa la pagina `docs/classroom.html` del sito (i link sono nella wiki).

## 4. Verifica e preparazione

Invoca la skill **crea-verifica-online** (parte A per la verifica, parte C per la preparazione con simulazione). Le domande aperte (verifica e preparazione) sono di teoria, «spiega con parole tue», su concetti diversi tra verifica e preparazione; la preparazione è pubblica e non deve mai somigliare alla verifica. Passale: argomento, classe, data e durata della verifica, livelli, contesti già usati nell'esercitazione (la verifica ne usa di **nuovi**), le domande del quaderno (la verifica verifica quei concetti, ambientati in un contesto nuovo, senza ricalcare l'esercitazione).

## 5. Wiki e config

Nel repository (`verifiche.config.json`):

- nella verifica: `"lezione": "<link artefatto>"`, `"laboratorio"`, `"carta"`, `"preparazione"`, `"data_verifica"`, `"durata_min"`, `"livelli"`, `"aiuto"`;
- nella sezione `"uda"`: `"<MATERIA>/<id-uda>": {titolo, classe, materia, argomento, ore, ore_settimana, inizio, checkpoint, data_verifica, artefatto, laboratorio, carta, verifica: "<MATERIA>/<id-verifica>", note}`.

Commit e push del config: il workflow *Aggiorna wiki* riscrive le pagine **UDA** e **Registro verifiche**. Controlla che il run sia verde.

## 6. Consegna a Fabio

Un riepilogo breve: link all'artefatto, al registro del processo, alla pagina UDA della wiki, alla verifica (pannello) e alla preparazione; piano delle ore con le date; cosa deve fare lui (creare il compito Classroom, stampare il foglio della verifica, provare con Prova Docente).
