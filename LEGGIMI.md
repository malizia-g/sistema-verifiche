# Verifiche nel browser: online e in laboratorio

Una sola pagina per gli studenti (`docs/index.html`) e un solo pannello docente (`docs/docente.html`), con due modi di funzionare:

| | Online | Laboratorio |
|---|---|---|
| Pagina | GitHub Pages (cartella `docs/`) | `server.py` sul PC del docente |
| "Server" | **Un solo** Apps Script per tutte le verifiche | Flask, internet staccato |
| Dati | Un Google Sheet per verifica | `verifiche/.../raccolta/` |
| Correzione | `strumenti/correggi.py` | uguale |

## Struttura

```
docs/                     ← sito pubblicato (Settings → Pages → main, /docs)
  index.html              ← pagina studenti
  docente.html            ← pannello docente
  config.js               ← URL dell'Apps Script (l'unica riga da cambiare)
apps-script/Codice.gs     ← server online unico (collegato al foglio "Registro verifiche")
server.py                 ← server di laboratorio
strumenti/
  valida.py               ← controlla domande.json e chiave.json
  incroci.py              ← trova le domande che danno la risposta ad altre
  crea_codici.py          ← codici personali + bigliettini
  prepara_foglio.py       ← contenuto del Google Sheet di una verifica
  importa_raccolta.py     ← dal foglio (o da raccolta.json) alla cartella raccolta/
  correggi.py             ← voti, report, coppie sospette
verifiche/<MATERIA>/<verifica>/
  domande.json  chiave.json  studenti.csv  codici.csv  bigliettini.html
```

> ⚠️ `verifiche/` contiene le soluzioni: il repository deve essere **privato**.
> GitHub Pages su un repo privato richiede GitHub Pro, che è gratuito per i docenti con GitHub Education.
> Il sito resta pubblico, ma in `docs/` non ci sono né domande né soluzioni: le domande le manda lo script solo dopo l'accesso.

## Online: installazione (una volta sola)

1. Il foglio "Registro verifiche" (quello collegato all'Apps Script) contiene due schede:
   - `registro`: `id_foglio | verifica | materia | classe | creata | note`, cioè una riga per verifica;
   - `impostazioni`: `password | …`, la password del pannello docente.
2. In Apps Script incolla `apps-script/Codice.gs` ed esegui **`prepara`**. Autorizza l'accesso ai fogli: lo script deve poter aprire i fogli delle verifiche.
3. Distribuisci → App web:
   - *Esegui come*: Me;
   - *Chi ha accesso*: **Chiunque**.

   Metti l'URL `/exec` in `docs/config.js`.
4. Dopo ogni modifica di `Codice.gs` la nuova versione la pubblica GitHub da solo (vedi *Aggiornamento automatico dello script*). A mano: Gestisci distribuzioni → matita → Versione: **Nuova versione**. L'URL non cambia.

## Aggiornamento automatico dello script

Il workflow `.github/workflows/apps-script.yml` parte a ogni push che modifica `apps-script/`
(oppure da Actions → *Pubblica Apps Script* → **Run workflow**). Con `clasp`:

1. scarica dal progetto attuale solo `appsscript.json` (le impostazioni dell'app web restano quelle di Google);
2. carica `apps-script/*.gs` (`clasp push --force`);
3. pubblica una nuova versione sulla **stessa** distribuzione (`clasp deploy --deploymentId …`): l'URL `/exec` non cambia.

Configurazione, una volta sola (Settings → Secrets and variables → Actions):

| Nome | Tipo | Valore |
|---|---|---|
| `CLASPRC_JSON` | secret | contenuto di `~/.clasprc.json` dell'account **proprietario dello script** (account della scuola) |
| `SCRIPT_ID` | variable | Apps Script → Impostazioni progetto → ID script (progetto aperto da *Registro verifiche → Estensioni → Apps Script*) |
| `DEPLOYMENT_ID` | variable | la parte dell'URL dell'app web tra `/s/` e `/exec` |

Prerequisito: API Google Apps Script attiva in https://script.google.com/home/usersettings.

Per ottenere `~/.clasprc.json` in un Codespace:

- `clasp login --no-localhost` **non funziona più** (Google ha disattivato quel metodo).
- `clasp login` nel Codespace si interrompe con *Error retrieving access token: null*, perché il Codespace "tocca" da solo la porta locale.
- Funziona `clasp login` dal proprio PC, oppure uno script che fa l'accesso OAuth a mano (redirect su `http://localhost:8888`, si incolla l'indirizzo finale) e scrive `~/.clasprc.json`.

Controlla l'account con `clasp login --status`.

Errori tipici nel log del workflow:

- *Could not find script* → `SCRIPT_ID` sbagliato oppure credenziali di un altro account;
- *User has not enabled the Apps Script API* → prerequisito mancante.

## Online: una nuova verifica

La crea la skill **crea-verifica** di Claude, partendo dall'esercitazione fatta in classe. A mano i passaggi sono:

1. Scrivi `verifiche/<MATERIA>/<id>/domande.json` e `chiave.json`, poi lancia `python strumenti/valida.py verifiche/<MATERIA>/<id>` e `python strumenti/incroci.py verifiche/<MATERIA>/<id>` (nessuna domanda deve contenere la risposta di un'altra).
2. Prepara `studenti.csv` (`nome,classe`) e lancia `python strumenti/crea_codici.py verifiche/<MATERIA>/<id> verifiche/<MATERIA>/<id>/studenti.csv`.
   `crea_codici.py` aggiunge sempre il codice di test **Prova Docente**, per provare la verifica prima di darla (non entra nella griglia).
3. Crea un Google Sheet nuovo. Lancia `python strumenti/prepara_foglio.py verifiche/<MATERIA>/<id>` e scrivi ogni scheda dalla cella A1. Le schede sono: impostazioni, codici, domande, sessioni, risposte, eventi.
4. Aggiungi una riga nel `registro` con l'ID del foglio. Lo script la vede entro 2 minuti.
5. Aggiungi la verifica in `verifiche.config.json`, sotto `verifiche`:
   `"<MATERIA>/<id>": {"foglio": "<ID-foglio>", "classe": "4E", "titolo": "05.3.5 Git branch…", "creata": "AAAA-MM-GG"}`.
   Facoltativi: `"laboratorio"` (link al foglio del lavoro in laboratorio da cui nasce la verifica) e `"carta"` (link alla cartella Classroom con le risposte su carta). La wiki li mostra in due colonne.
   Al push, il workflow *Aggiorna wiki* riscrive la pagina wiki **Registro verifiche**.

Lo script non va toccato.

## Registro nella wiki

La pagina wiki *Registro verifiche* elenca tutte le verifiche divise per materia e anno (TPSI - 3, TPSI - 4, …).
Per ognuna dà il foglio Google (risposte e correzione), il pannello docente e la pagina studenti con `?v=<ID-foglio>`.

- La genera `strumenti/aggiorna_wiki.py` da `verifiche.config.json`. Non va modificata a mano.
- Il workflow `.github/workflows/wiki.yml` la aggiorna a ogni push che cambia il config. A mano: Actions → *Aggiorna wiki* → **Run workflow**.
- Prima volta: la wiki deve già esistere (scheda Wiki → *Create the first page* → salva).

> La wiki di un repository pubblico è pubblica. I fogli Google restano protetti dai loro permessi e il pannello docente dalla password.

## Il giorno della verifica

1. Apri `docs/docente.html` (https://malizia-g.github.io/sistema-verifiche/docs/docente.html), metti la password, scegli la verifica e premi **Apri la verifica**.
   Puoi anche aprire direttamente `docs/docente.html?v=<ID-foglio>`: il sito è pubblicato dalla radice del repository, quindi nel percorso serve `docs/`.
2. Gli studenti aprono la pagina principale e scrivono il codice. La pagina trova da sola, tra le verifiche **aperte**, quella in cui esiste quel codice.
   Si può dare anche il link con `?v=<ID-foglio>`.
3. Alla fine premi **Chiudi gli accessi**, poi **Scarica raccolta.json**.

## Contesto e tipo «messaggi»

- `"contesto"` in `domande.json`: HTML con i `%parametri%` dello scenario, mostrato in alto nella verifica (il sistema su cui sono costruite le domande).
- Tipo di esercizio `messaggi`: un diagramma di sequenza. `partecipanti` = colonne (`id`, `t`, `sub`), mostrate in **ordine diverso per ogni studente** (gli schermi sono vicini e una freccia si copia a colpo d'occhio; `"colonne_fisse": true` lascia l'ordine del file); `strisce` = messaggi (`id`, `da`, `a`, `t`); `passaggi` = scene (`id`, `titolo`, `punti`). Lo studente aggiunge e ordina i messaggi e vede le frecce disegnate. La chiave è come per `sequenze`.
- In chiave, per `sequenze` e `messaggi`, ogni passaggio può avere `"penalita_extra"`: punti tolti per ogni striscia sbagliata in più (senza scendere sotto 0). Senza questo campo le strisce in più non costano niente.
- **Al massimo 6 opzioni per menu.** In `sequenze` e `messaggi` un passaggio può avere `"righe": [[id, …], …]`: una riga per ogni comando/messaggio, ognuna con le sue opzioni (la giusta + distrattori, massimo 6). In chiave il passaggio ha `"righe": [id giusto (o lista di id accettati), …]`; ogni riga giusta vale punti ÷ righe. Nei `messaggi` la casella sta sulla freccia, che si disegna appena lo studente sceglie. Nei `riquadri`, `"scelte": {"1": [id, …], …}` limita le opzioni di ogni riquadro.
- Negli stati di `sequenze` il campo facoltativo `"fig"` mostra uno schema (SVG inline), per esempio il grafo dei commit.

## Livelli e «Domanda più facile»

Nel `domande.json` ogni esercizio può avere `"livello": "base" | "medio" | "difficile"` (● ◆ ★). Di solito: ● 21 punti (fino al 7), ◆ 3 punti (fino all'8), ★ 6 punti (fino al 10). La griglia di correzione ha un subtotale per livello.

Una domanda di crocette o aperte può avere una **domanda più facile** che la sostituisce: stesso concetto, tipo diverso, risposta chiusa.

```json
"aiuto": {"costo": 1, "facile": {"tipo": "completa", "t": "Il proxy nel sito di %ctx%. Completa la frase.",
          "testo": "Il proxy lo fa girare [[1]]; il browser manda la richiesta alla porta [[2]]…",
          "buchi": {"1": [{"id": "o1a2b", "t": "ng serve"}, {"id": "o3c4d", "t": "Flask"}], "2": […]}}}
```

oppure `"facile": {"tipo": "crocetta", "t": "…", "opzioni": [{"id": …, "t": …}, …]}`. Le soluzioni stanno solo in `chiave.json`, nell'esercizio: `"facili": {"<id domanda>": {"1": "o1a2b", …}}` (o l'id dell'opzione giusta per la crocetta).

Lo studente vede il pulsante **Passa a una domanda più facile** con quanto vale. Se conferma, il server gli manda la domanda facile (prima non è nella pagina) e registra l'evento `aiuto` (`es.domanda`); la domanda originale sparisce e non si torna indietro. Le risposte vanno in `risposte.<es>._facile`. In correzione `correggi.py` corregge la facile con `facili`: vale al massimo punti − costo, e nelle «completa» ogni buco giusto vale una parte uguale (anche per le aperte: niente `aperte.csv`). La griglia ha la colonna «Domande facili» e una nota per ogni domanda.

Il vecchio formato `{"t": "spiegazione", "togli": [...], "costo": …}` («Chiedi spiegazione») funziona ancora, ma `valida.py` dà un avviso.

## Preparazione alla verifica

`docs/prepara.html?p=<nome>` è un'esercitazione per gli studenti, pubblica: stessi tipi di esercizio della verifica (diagramma dei messaggi, righe, riquadri, crocette, aperte), **senza tempo**, con i pulsanti **Controlla**, **Risposta esatta** e **Spiegazione** per ogni blocco. Le risposte restano nel browser dello studente.

- Il contenuto sta in `docs/prepara/<nome>.json` e si genera da `preparazioni/<nome>/build.py`.
- Formato come `domande.json`, più le soluzioni: nei passaggi `giuste` e `spiegazione`; nei riquadri `soluzioni` e `spiegazioni`; crocette e aperte come elenco `domande` con `giusta`/`modello` e `spiegazione`.
- **È pubblica: deve avere contesto e domande diversi dalla verifica vera** (stessi concetti, altra angolazione).
- Nel config della verifica, `"preparazione": "<nome>"` mette il link nella wiki (colonna Preparazione).

- **Simulazione:** il pulsante «⏱ Simula la verifica» (o `prepara.html?p=<nome>&sim=1`) fa partire il tempo (`durata_min` del JSON), nasconde soluzioni e spiegazioni e alla fine corregge tutto e mostra il punteggio.

## Testi per Google Classroom

`docs/classroom.html` prepara il testo da incollare in Classroom, in due versioni: **Esercitazione e simulazione** (link alla preparazione, come usarla, data della verifica) e **Verifica** (quando, durata, codice con il QR o bigliettino, foglio da consegnare, schermo intero, livelli, «Chiedi spiegazione»). Data, ora e durata si cambiano nella pagina; il testo si modifica prima di copiarlo. Nella wiki, colonna **Classroom**, ci sono i due link già compilati per ogni verifica. Nel config della verifica servono (facoltativi) `"data_verifica"` (AAAA-MM-GG), `"ora_verifica"`, `"durata_min"`, `"livelli": true`, `"aiuto": true`.

## UDA e lezioni

Nel config, la sezione `"uda"` descrive le unità didattiche (titolo, classe, argomento, ore, ore a settimana, inizio, checkpoint, data della verifica, `artefatto` della lezione, `laboratorio`, `carta`, `verifica` collegata). La wiki le mostra nella pagina **UDA**. Nella verifica, `"lezione"` (link all'artefatto) compare nella colonna **Lezione** del registro. Le crea la skill **crea-uda**.

## Foglio della verifica

`docs/foglio.html` è il foglio da stampare fronte e retro (A4) per ogni studente: nome, classe, data, codice di accesso e un riquadro a quadretti per **lo schema del contesto della verifica**; il retro è per gli appunti. Il foglio si consegna con la verifica. Con `foglio.html?t=Titolo` il titolo compare in alto (si può anche scrivere nella pagina prima di stampare). Il link è nella wiki e nel pannello docente.

## Codici con il QR

Nel pannello docente, **Codici con il QR…** apre il ritiro e mostra un QR a tutto schermo. Lo studente lo inquadra con il telefono (pagina `docs/codice.html`), sceglie il nome e riceve il codice. Lo scrive **su un foglio**, **consegna il telefono** al docente ed entra dal computer con il codice del foglio.

- Ogni nome si ritira una volta sola, e ogni telefono può ritirare un solo codice. I tentativi rifiutati finiscono negli eventi (`ritiro-rifiutato`).
- **Prova Docente** è sempre in fondo all'elenco, per il test del docente: si ritira quante volte si vuole, da qualsiasi telefono, e non occupa il telefono.
- Nel pannello, la colonna «Codice ritirato» mostra l'ora del ritiro.
- Ogni volta che il ritiro viene riaperto il QR cambia; **Chiudi il ritiro** lo disattiva. I ritiri stanno nella scheda `ritiri` del foglio della verifica.
- I bigliettini di carta funzionano sempre, anche insieme al QR. Solo online: in laboratorio non c'è.

## Correzione

```
python strumenti/importa_raccolta.py verifiche/<MATERIA>/<id> raccolta.json
python strumenti/correggi.py verifiche/<MATERIA>/<id>
```

Le domande chiuse le corregge lo script. Le aperte (di solito le corregge Claude) vanno in `risultati/aperte.csv`, con le colonne `d1…d3` (punti), `bonus`, `malus` e `note` (perché sono stati tolti punti). Poi si rilancia.

Produce:
- `griglia.json` / `griglia.csv`: la **griglia di valutazione**, da scrivere nella scheda `griglia` del foglio della verifica. Una riga per studente, una colonna per esercizio, poi Bonus (in voti), Malus (in punti), Totale (30), Voto e Note. Voto = totale ÷ 3 + bonus, al massimo 10. Le note spiegano gli errori: quelli delle domande chiuse li scrive lo script, quelli delle aperte vengono da `aperte.csv`. Il totale resta tra 0 e 30.
- `risultati.csv`: tutti i dettagli per voce, con eventi e segnalazioni;
- `report.html`: coppie sospette, aperte raggruppate per domanda, eventi.

## Laboratorio senza internet

```
pip install flask
python server.py verifiche/<MATERIA>/<id> --password segreta
```

Gli studenti aprono `http://IP-DEL-DOCENTE:5000`; il pannello è su `http://localhost:5000/docente`.

## Protezioni anti-copiatura

| Rischio | Cosa fa il sistema |
|---|---|
| Copiare dal vicino | Scenario, ordine, domande A/B, opzioni e colori diversi; dopo, segnalazione delle coppie con errori identici |
| Entrare al posto di un altro | Un codice funziona su un solo browser; da un altro serve «Sblocca» |
| Leggere tutte le domande dal codice della pagina | Il server manda **solo** lo scenario e le domande A/B dello studente |
| Consegnare dopo il tempo | Il server rifiuta i salvataggi dopo la scadenza (+60 s). Una consegna in ritardo vale con le risposte salvate prima della scadenza |
| Cambiare finestra o scheda, uscire dallo schermo intero, copiare | Registrato con la durata (non impedito) |
| Disattivare i controlli dalla console | Il pannello segnala «nessun segnale dai controlli» |
| **Telefono, secondo monitor, assistenti IA nel browser** | **Non rilevabili**: servono telefoni consegnati, giro tra i banchi, Safe Exam Browser |

## Consegne da Classroom

Non esiste un connettore Classroom: le consegne si leggono con il foglio **Consegne Classroom** (nel Drive del docente) e lo script `strumenti/consegne_classroom.gs`.

- Il foglio esiste già (ID `1HvY5GYgTBKtUlumdlwrzcJZbL5kSup7sJrypzdLGX7I`) con lo script collegato (ID `1IdaqjXyQk_gGORKbVRMCcmLLIctXtk3M4I9fvv1GBvSM80UKvShHA_mI`). Per aggiornarlo: copia `strumenti/consegne_classroom.gs` come `Codice.gs` in una cartella con `.clasp.json` (`{"scriptId":"<ID script>","rootDir":"."}`) e un `appsscript.json` che abiliti il servizio avanzato Classroom (`enabledAdvancedServices`: `Classroom`, `classroom`, `v1`), poi `clasp push --force`.
- Per un foglio nuovo: Estensioni → Apps Script, incolla lo script, aggiungi il servizio «Google Classroom API» (Servizi → +), salva e ricarica.
- Uso: menu **Classroom** → 1. carica i corsi → scegli il corso (B4) → 2. carica i compiti → scegli il compito (B5) → 3. scarica le consegne.
- La scheda `consegne` ha una riga per studente: stato, ritardo, ultima consegna, link (StackBlitz, GitHub…), file Drive, voto. I dati restano nel foglio: non vanno nel repository.
- **API JSON.** Lo script è pubblicato anche come app web (esegue come il docente, risponde solo con il token della cella B1 della scheda nascosta `_api`). Client: `python strumenti/consegne.py corsi`, `compiti --corso "4E TPSI"`, `studenti --corso …`, `consegne --corso … --compito "Angular - Avvio" [--scrivi] [--json /tmp/consegne.json]`. Corso e compito: ID o pezzo del nome. Il token va in `~/.config/consegne-classroom/token` (o nella variabile `CONSEGNE_TOKEN`), mai nel repository. Per aggiornare lo script senza cambiare URL: `clasp push --force` e `clasp deploy --deploymentId AKfycbx1CrY-sQtuELWJhBnv9uOf1i2kwLEHWKCSDUJBEYvL6GDzKIqZYN5KLaPGueSGh7oV`; il manifest deve avere `"webapp": {"executeAs": "USER_DEPLOYING", "access": "ANYONE_ANONYMOUS"}` oltre al servizio Classroom.
- Per controllare il codice consegnato: `python strumenti/leggi_stackblitz.py <link StackBlitz> …` stampa proprietario, ultimo salvataggio e i file di `src/` con la data di modifica (`--codice` mostra il contenuto, `--out /tmp/progetti` li salva). I link `stackblitz.com/~/github.com/…` e i repository GitHub si controllano con `gh api repos/<utente>/<repo>/commits`.
