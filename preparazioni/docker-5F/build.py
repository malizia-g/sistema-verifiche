# Preparazione alla verifica "Docker" (5F): stesso formato e stessi concetti, contesto e domande DIVERSI.
# È pubblica (docs/prepara/): non deve contenere le domande della verifica vera.
# Uso: python preparazioni/docker-5F/build.py   → scrive docs/prepara/docker-5F.json
import json, os
QUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(QUI, "..", "..", "docs", "prepara", "docker-5F.json")

P = dict(ctx="FarmaciaGalvani", tab="farmaci", img="farmacia-api", hp="8090")

CONTESTO = """<p class="foglio">📝 Allenati come nella verifica: <b>prima disegna lo schema di questo contesto</b> su un foglio (Codespace, Docker, container, porte, volume), poi rispondi.</p>
<p><b>La farmacia FarmaciaGalvani</b> ha un'API che restituisce i farmaci disponibili.</p>
<table>
<tr><th>Pezzo</th><th>Cosa contiene</th></tr>
<tr><td><b>Cartella del progetto</b></td><td><code>api/Dockerfile</code>, <code>api/app.py</code>, <code>api/.dockerignore</code>, <code>db/init.sql</code>, <code>compose.yaml</code></td></tr>
<tr><td><b>Servizio <code>api</code></b></td><td>immagine <code>farmacia-api</code>, costruita da <code>./api</code>; Flask sulla porta 5000, pubblicata sulla <b>8090</b> del Codespace</td></tr>
<tr><td><b>Servizio <code>db</code></b></td><td>immagine <code>mysql:8.4</code>, database <code>farmacia</code>, tabella <code>farmaci</code> (id, nome, scorte); volume <code>archivio</code></td></tr>
</table>"""

PART = [dict(id="tu", t="Terminale", sub="tu: docker, curl"), dict(id="en", t="Docker Engine", sub="nel Codespace"),
        dict(id="api", t="container api", sub="Flask :5000"),
        dict(id="db", t="container db", sub="MySQL :3306")]
M = [
 ("a01","tu","en","build -t farmacia-api:1.0 ./api"),("a02","en","en","pull: scarica python:3.12-slim (immagine base) da Docker Hub"),
 ("a04","en","en","esegue COPY e RUN: nuovi strati sopra la base"),("a05","tu","en","run -d -p 8090:5000 farmacia-api:1.0"),("a06","en","api","crea e avvia il container"),
 ("b01","tu","en","compose up -d --build"),("b02","en","en","build: strati dalla cache fino a COPY . ., poi rifatti"),
 ("b03","en","api","ferma il vecchio api e ne crea uno nuovo"),("b04","en","db","nessun cambio: db resta acceso"),
 # distrattori
 ("z01","en","en","pull: scarica farmacia-api:1.0 da Docker Hub"),("z02","tu","api","build -t farmacia-api:1.0"),("z03","api","en","immagine farmacia-api già pronta"),
 ("z04","tu","api","crea e avvia il container"),("z05","tu","api","build -t farmacia-api:1.0"),("z06","en","db","crea e avvia il container"),
 ("z07","en","en","rifà tutti gli strati da zero"),("z08","en","en","push di farmacia-api:1.0 su Docker Hub"),("z09","en","db","ricrea db con un volume vuoto"),
 ("z10","en","api","riavvia api con il codice vecchio"),("z11","tu","en","compose down -v"),("z12","en","en","pull di mysql:8.4 di nuovo da Docker Hub"),
]
S1 = [["a01","z02","z05"],["a02","z01","z08"],["a04","z07","z03"],["a05","z05","z11"],["a06","z04","z06"]]
S2 = [["b01","z11","z02"],["b02","z07","z01"],["b03","z10","z04"],["b04","z09","z12"]]
es1 = dict(id="p1", tipo="messaggi", titolo="Chi parla con chi", partecipanti=PART, strisce=[{"id":k,"da":a,"a":b,"t":t} for k,a,b,t in M],
 testo="Scegli riga per riga il messaggio o l'azione giusta. Le righe sono in ordine di tempo.",
 passaggi=[
  dict(id="S1", titolo="Scena 1 · Sul disco non c'è nessuna immagine. Costruisci <code>farmacia-api:1.0</code> e la avvii con <code>docker run</code>.", righe=S1,
       giuste=[r[0] for r in S1], spiegazione="Il build lo fa <b>Docker Engine</b>: per la riga <code>FROM</code> scarica da Docker Hub l'immagine base (non la tua, che su Hub non c'è), poi aggiunge i suoi strati con COPY e RUN. <code>docker run</code> chiede all'Engine di creare il container dall'immagine che ora è sul disco."),
  dict(id="S2", titolo="Scena 2 · Con tutto acceso, cambi una riga di <code>app.py</code> e scrivi <code>docker compose up -d --build</code>.", righe=S2,
       giuste=[r[0] for r in S2], spiegazione="Con <code>--build</code> compose ricostruisce l'immagine: gli strati fino a <code>COPY . .</code> vengono dalla <b>cache</b>, gli altri si rifanno. Poi ricrea solo il container il cui servizio è cambiato (api). <code>db</code> non cambia: resta acceso con il suo volume."),
 ])

S = [("g01","docker compose up -d --build"),("g02","docker compose build"),("g03","docker compose start"),("g04","docker compose ps"),
     ("g05","docker ps -a --filter name=nessuno"),("g06","curl localhost:8090/api/farmaci"),("g07","curl localhost:3306/api/farmaci"),("g08","curl db:5000/api/farmaci"),
     ("g09","docker compose down -v"),("g10","docker compose down"),("g11","docker compose stop"),("g12","docker volume ls"),("g13","docker images")]
AB = [["g01","g02","g03"],["g04","g05","g13"],["g06","g07","g08"]]
BC = [["g09","g10","g11"],["g12","g13","g04"]]
es2 = dict(id="p2", tipo="sequenze", titolo="Il ciclo di vita con compose",
 testo="Tra due stati scegli i comandi, uno per riga, nell'ordine.",
 strisce=[{"id":k,"t":t} for k,t in S],
 stati=[dict(l="A", note="hai appena clonato il progetto: nessuna immagine, nessun container, nessun volume · <code>docker ps -a</code> → vuoto"),
        dict(l="B", note="api e db accesi, hai controllato lo stato dei servizi e <b>provato</b> l'API · <code>api (Up) 8090→5000 · db (healthy) · volume archivio</code>"),
        dict(l="C", note="tutto spento e cancellato, compreso il volume con i dati: lo hai controllato · <code>docker ps -a</code> → vuoto, nessun volume <code>archivio</code>")],
 passaggi=[dict(id="AB", da="A", a="B", righe=AB, giuste=["g01","g04","g06"],
                spiegazione="<code>up -d --build</code> costruisce l'immagine di api, scarica mysql e avvia tutto in background. <code>compose ps</code> mostra lo stato dei servizi (healthy). La prova si fa sulla porta <b>pubblicata</b> 8090, non sulla 3306 (MySQL, non pubblicata) né con il nome <code>db</code>, che vale solo dentro la rete di compose."),
           dict(id="BC", da="B", a="C", righe=BC, giuste=["g09","g12"],
                spiegazione="<code>down</code> cancella container e rete; con <code>-v</code> cancella anche i volumi (i dati). <code>stop</code> invece ferma soltanto. <code>docker volume ls</code> conferma che il volume non c'è più.")])

es3 = dict(id="p3", tipo="riquadri", titolo="Dockerfile, .dockerignore e compose",
 testo="Completa i file della farmacia. Scegli in ogni riquadro, poi controlla.",
 file=[dict(nome="api/Dockerfile", nota="", codice="[[1]] python:3.12-slim           # immagine di partenza\nWORKDIR /app\nCOPY requirements.txt .\n[[2]] pip install --no-cache-dir -r requirements.txt   # eseguito durante il build\nCOPY . .\nEXPOSE [[3]]                     # documenta la porta di Flask\n[[4]] [\"python\", \"app.py\"]       # eseguito quando parte il container"),
       dict(nome="api/.dockerignore", nota="# fuori dal contesto del build", codice="[[5]]\n__pycache__/"),
       dict(nome="compose.yaml (pezzo)", nota="", codice="  api:\n    build: ./api\n    restart: [[6]]        # riparte da solo se si blocca, non se lo fermi tu\n    ports:\n      - \"[[7]]\"\n  db:\n    image: mysql:8.4\n    environment:\n      MYSQL_DATABASE: [[8]]\n    volumes:\n      - archivio:/var/lib/mysql")],
 strisce=[{"id":k,"t":t} for k,t in [("s01","FROM"),("s02","COPY"),("s03","RUN"),("s04","CMD"),("s05","5000"),("s06","8090"),("s07","3306"),
   ("s08",".venv/"),("s09","Dockerfile"),("s10","requirements.txt"),("s11","unless-stopped"),("s12","no"),("s13","always-never"),
   ("s14","8090:5000"),("s15","5000:8090"),("s16","3306:3306"),("s17","farmacia"),("s18","archivio"),("s19","farmaci")]],
 scelte={"1":["s01","s02","s03"],"2":["s03","s04","s02"],"3":["s05","s06","s07"],"4":["s04","s03","s01"],"5":["s08","s09","s10"],
         "6":["s11","s12","s13"],"7":["s14","s15","s16"],"8":["s17","s18","s19"]},
 soluzioni={"1":"s01","2":"s03","3":"s05","4":"s04","5":"s08","6":"s11","7":"s14","8":"s17"},
 spiegazioni={"1":"<code>FROM</code> dice da quale immagine si parte.","2":"<code>RUN</code> esegue un comando <b>durante il build</b> e salva il risultato in uno strato.",
   "3":"<code>EXPOSE</code> indica la porta su cui ascolta l'app <b>dentro</b> il container (5000). Non la pubblica: quello lo fa <code>-p</code> o <code>ports</code>.",
   "4":"<code>CMD</code> è il comando che parte <b>quando si avvia il container</b>, non durante il build.",
   "5":"L'ambiente virtuale locale non serve nell'immagine: le librerie le installa <code>pip</code> nel build. Il Dockerfile e requirements.txt invece servono.",
   "6":"<code>unless-stopped</code>: riparte dopo un errore o un riavvio di Docker, ma non se lo hai fermato tu.",
   "7":"Prima la porta del Codespace (8090), poi quella del container (5000).","8":"È il nome del <b>database</b> che MySQL crea al primo avvio; archivio è il volume, farmaci la tabella."})

CR = [
 ("q01","Che differenza c'è tra <code>docker images</code> e <code>docker ps</code>?",["Nessuna, mostrano le stesse cose","La prima elenca le immagini sul disco, la seconda i container accesi","La prima elenca i container, la seconda le immagini","La prima è per compose, la seconda no"],1,
  "Le <b>immagini</b> sono gli stampi salvati sul disco; i <b>container</b> sono quelli creati da uno stampo. <code>docker ps</code> mostra quelli accesi (con <code>-a</code> anche i fermi)."),
 ("q02","<code>docker ps</code> non mostra il container <code>api</code>, ma tu non l'hai cancellato. Come lo trovi?",["Con docker images","Con docker ps -a: mostra anche i container fermi","Non si può: è sparito","Con docker volume ls"],1,
  "Un container fermo esiste ancora. <code>docker ps</code> mostra solo quelli accesi; <code>-a</code> (all) mostra tutti."),
 ("q03","L'API si spegne subito dopo l'avvio. Cosa guardi per capire perché?",["docker images","docker logs del container","Il file .dockerignore","Docker Hub"],1,
  "I <b>log</b> contengono quello che il programma ha scritto sul terminale prima di fermarsi, compreso l'errore di Python."),
 ("q04","Cosa fa <code>docker exec -it api sh</code>?",["Crea un nuovo container da api","Apre una shell dentro il container api già acceso","Riavvia il container api","Copia la shell del Codespace nel container"],1,
  "<code>exec</code> lancia un comando in più <b>dentro un container acceso</b>; con <code>-it</code> e <code>sh</code> hai un terminale lì dentro."),
 ("q05","Nel Dockerfile c'è <code>EXPOSE 5000</code> ma avvii il container senza <code>-p</code>. Dal Codespace raggiungi l'API?",["Sì, EXPOSE pubblica la porta","No: EXPOSE documenta la porta, ma non la pubblica","Sì, ma solo sulla porta 80","Solo se il container si chiama api"],1,
  "<code>EXPOSE</code> è un'informazione per chi legge il Dockerfile. Pubblicare la porta verso l'esterno lo fanno solo <code>-p</code> o <code>ports</code>."),
 ("q06","Scrivi <code>docker run farmacia-api</code> senza tag. Quale tag usa Docker?",["1.0","Il più recente creato","latest","Nessuno: dà sempre errore"],2,
  "Senza tag Docker usa <code>latest</code>. Se hai solo <code>farmacia-api:1.0</code>, non trova l'immagine."),
 ("q07","Nel Dockerfile scrivi <code>CMD [\"python\", \"--version\"]</code>. Cosa succede al container?",["Resta acceso per sempre","Stampa la versione e si ferma: il processo principale è finito","Non parte, è un errore","Riparte all'infinito"],1,
  "Un container vive <b>finché vive il suo processo principale</b>. Se il comando finisce, il container si ferma (Exited)."),
 ("q08","Perché il nome del server MySQL si passa all'API con una variabile d'ambiente (<code>DB_HOST</code>)?",["Perché Python non sa leggere le stringhe","Per cambiarlo senza ricostruire l'immagine","Perché Docker lo richiede","Per renderlo segreto a tutti"],1,
  "Con una variabile d'ambiente la stessa immagine funziona in posti diversi: cambi <code>compose.yaml</code>, non il codice."),
 ("q09","Hai cambiato solo <code>compose.yaml</code> (una porta). Cosa serve per applicare la modifica?",["Rifare il build con --no-cache","docker compose up -d: ricrea i servizi cambiati","Cancellare il volume","Niente: si applica da sola"],1,
  "<code>compose up -d</code> confronta il file con quello che gira e ricrea solo i container dei servizi cambiati. Il build serve solo se cambiano i file dell'immagine."),
 ("q10","Cosa fa <code>docker compose stop</code>, a differenza di <code>down</code>?",["Cancella i container e i volumi","Ferma i container senza cancellarli","Cancella solo le immagini","Niente, sono uguali"],1,
  "<code>stop</code> ferma soltanto (si riparte con <code>start</code>); <code>down</code> cancella container e rete (con <code>-v</code> anche i volumi)."),
]
es5 = dict(id="p5", tipo="crocette", titolo="Crocette", domande=[
 {"id":q,"t":t,"opzioni":[{"id":f"{q}o{i}","t":x} for i,x in enumerate(o)],"giusta":f"{q}o{g}","spiegazione":sp} for q,t,o,g,sp in CR])

AP = [
 ("d1","Spiega con parole tue <b>cosa vuol dire pubblicare una porta</b> (<code>-p</code> o <code>ports</code>). Perché un container ha porte «sue» separate da quelle del Codespace? Fai un esempio con l'API della farmacia.",
  "Ogni container ha una sua rete isolata con porte sue: Flask ascolta sulla 5000 del container, che da fuori non si vede. Pubblicare una porta crea un collegamento: quello che arriva sulla 8090 del Codespace viene girato alla 5000 del container (<code>-p 8090:5000</code>). Si pubblicano solo le porte che devono essere raggiunte da fuori (l'API), non quelle interne (MySQL).",
  "Ricorda il verso: <b>fuori:dentro</b>. Cosa succede senza pubblicazione? E perché MySQL non si pubblica?"),
 ("d2","Spiega con parole tue <b>cosa sono le variabili d'ambiente</b> in un container e <b>perché si usano</b> per le configurazioni. Dove si scrivono in <code>compose.yaml</code>? Perché le password vere non vanno nel Dockerfile né su GitHub?",
  "Sono valori dati al processo quando il container parte (sezione <code>environment:</code> di compose, o <code>-e</code> con docker run). Servono a usare la stessa immagine in ambienti diversi cambiando solo la configurazione (host del database, nome del database, password). Le password vere non vanno nel Dockerfile o nel repository perché finirebbero nell'immagine e su GitHub, visibili a tutti: si mettono in un file <code>.env</code> escluso da Git o in un gestore di segreti.",
  "Pensa alla <b>stessa app</b> che gira sul tuo PC e sul server della farmacia: cosa cambia tra i due? Dove lo scrivi per non dover ricostruire l'immagine?"),
 ("d3","Spiega con parole tue <b>cos'è il contesto del build</b> (il punto in <code>docker build … .</code>) e <b>a cosa serve <code>.dockerignore</code></b>. Fai un esempio con la cartella <code>api/</code>.",
  "Il contesto è la cartella che Docker manda all'Engine per il build: solo i file lì dentro possono essere copiati con <code>COPY</code>. <code>.dockerignore</code> esclude file inutili o pericolosi (<code>.venv/</code>, <code>__pycache__/</code>, file con segreti): il build è più veloce, l'immagine più piccola e non contiene cose che non servono. Esempio: <code>COPY . .</code> in <code>api/</code> copierebbe anche <code>.venv</code> senza il .dockerignore.",
  "Il punto è una <b>cartella</b>. Cosa può copiare <code>COPY . .</code>? Cosa vuoi che resti fuori dall'immagine?"),
]
es6 = dict(id="p6", tipo="aperte", titolo="Domande di teoria", testo="Come nella verifica: spiega <b>con parole tue</b> cos'è e a cosa serve, con un esempio dalla farmacia. Poi confronta con la risposta modello.",
 domande=[{"id":q,"t":t,"modello":m,"spiegazione":sp} for q,t,m,sp in AP])

D = dict(titolo="Preparazione · Docker (5F)", durata_min=60, contesto=CONTESTO, scenari=[P],
 istruzioni="Esercitazione libera: niente tempo e niente voto. Rispondi, poi premi <b>Controlla</b>. Se sbagli, prova a capire perché prima di guardare la <b>Risposta esatta</b> o la <b>Spiegazione</b>. Gli esercizi sono dello stesso tipo della verifica, ma con un contesto e domande diverse. Quando ti senti pronto premi <b>⏱ Simula la verifica</b>: parte il tempo, le soluzioni si nascondono e alla fine vedi il punteggio.",
 esercizi=[es1, es2, es3, es5, es6])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(D, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("scritto", os.path.normpath(OUT))
