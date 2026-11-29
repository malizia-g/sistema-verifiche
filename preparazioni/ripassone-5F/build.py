# Preparazione alla verifica "Ripassone full-stack" (5F): stesso formato e stessi concetti, contesto e domande DIVERSI.
# È pubblica (docs/prepara/): non deve contenere le domande della verifica vera.
# Uso: python preparazioni/ripassone-5F/build.py   → scrive docs/prepara/ripassone-5F.json
import json, os
QUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(QUI, "..", "..", "docs", "prepara", "ripassone-5F.json")

P = dict(ctx="GelateriaGalvani", tab="gusti", one="gusto", Cls="Gusto", Svc="GustoService", svc="gusto", txt="nome",
         base="prezzo", comp="prezzo_coppa", O="ordini", O1="ordine", R="righe_ordine", cart="carrello", Cart="CarrelloService")

CONTESTO = """<p class="foglio">📝 Allenati come nella verifica: <b>prima disegna lo schema di questo contesto</b> su un foglio (pezzi e porte, tabelle, API, chi parla con chi), poi rispondi.</p>
<p><b>La gelateria GelateriaGalvani</b> vuole un sito per ordinare coppe da asporto.</p>
<table>
<tr><th>Pezzo</th><th>Dove gira</th><th>Cosa contiene</th></tr>
<tr><td><b>MySQL</b><br>database <code>gelateria</code></td><td>container <code>db</code>, porta 3306</td><td>tabella <code>gusti</code> (id, nome, prezzo DECIMAL(6,2), disponibile)<br>tabelle <code>ordini</code> e <code>righe_ordine</code></td></tr>
<tr><td><b>Flask</b> <code>app.py</code></td><td>container <code>app</code>, porta 5000</td><td><code>GET /api/gusti?cerca=…</code>: i gusti che contengono il testo, con <code>prezzo_coppa</code> = prezzo × 2<br><code>GET /api/gusti/&lt;id&gt;</code> · <code>DELETE /api/gusti/&lt;id&gt;</code> · <code>POST /api/ordini</code></td></tr>
<tr><td><b>Angular</b></td><td>server front-end <code>ng serve</code> sulla porta 4200; il codice Angular <b>gira nel browser</b></td><td>pagine <code>/</code> (lista con ricerca), <code>/gusto/:id</code>, <code>/carrello</code><br><code>GustoService</code> (HTTP) · <code>CarrelloService</code> (in memoria) · <code>proxy.conf.json</code>: <code>/api</code> → Flask</td></tr>
</table>"""

PART = [dict(id="br", t="Browser", sub="qui gira Angular"), dict(id="ng", t="Server front-end", sub="ng serve :4200 + proxy"),
        dict(id="fl", t="Flask", sub="porta 5000"), dict(id="db", t="MySQL", sub="porta 3306")]
M = [
 ("a01","br","br","Angular legge il testo «ciocc» dalla casella"),("a02","br","ng","GET /api/gusti?cerca=ciocc"),
 ("a03","ng","fl","GET /api/gusti?cerca=ciocc  (inoltrata dal proxy)"),("a04","fl","db","SELECT … WHERE nome LIKE '%ciocc%'"),
 ("a05","db","fl","righe trovate"),("a06","fl","ng","200 + JSON"),("a07","ng","br","200 + JSON  (inoltrata)"),
 ("a08","br","br","il signal cambia e Angular ridisegna la lista"),
 ("b01","br","ng","GET /gusto/7  (pagina ricaricata)"),("b02","ng","br","index.html + JavaScript (la stessa pagina per ogni rotta)"),
 ("b03","br","br","il Router mostra il componente Dettaglio"),("b04","br","ng","GET /api/gusti/7"),("b05","ng","fl","GET /api/gusti/7  (inoltrata)"),
 ("b06","fl","db","SELECT … WHERE id = 7"),("b07","db","fl","nessuna riga"),("b08","fl","ng","404 + {\"errore\": …}"),
 ("b09","ng","br","404  (inoltrata)"),("b10","br","br","error della subscribe: «gusto non trovato»"),
 ("c01","br","ng","DELETE /api/gusti/4"),("c02","ng","fl","DELETE /api/gusti/4  (inoltrata dal proxy)"),("c03","fl","db","DELETE FROM gusti WHERE id = 4, poi COMMIT"),
 ("c04","db","fl","1 riga cancellata"),("c05","fl","ng","204  (nessun contenuto)"),("c06","ng","br","204  (inoltrata)"),("c07","br","br","Angular toglie il gusto dal signal della lista"),
 # distrattori
 ("z01","br","db","SELECT … WHERE nome LIKE '%ciocc%'"),("z02","ng","db","SELECT … WHERE nome LIKE '%ciocc%'"),("z03","br","fl","GET /api/gusti?cerca=ciocc  (diretta)"),
 ("z04","fl","br","pagina HTML con i gusti"),("z05","db","br","righe trovate"),("z06","fl","fl","Flask ridisegna la lista"),
 ("z07","ng","br","pagina /gusto/7 già con i dati"),("z08","br","fl","GET /gusto/7"),("z09","fl","ng","200 + oggetto vuoto"),
 ("z10","db","fl","404"),("z11","ng","br","200 + lista vuota"),("z12","ng","db","SELECT … FROM gusti"),("z13","br","br","Angular legge i gusti da MySQL"),
 ("z14","ng","fl","GET /gusto/7"),("z15","fl","br","404  (diretta)"),("z16","br","fl","GET /api/gusti  (diretta)"),
 ("z17","br","db","DELETE FROM gusti WHERE id = 4"),("z18","ng","db","DELETE FROM gusti WHERE id = 4"),("z19","fl","ng","200 + lista aggiornata"),
 ("z20","db","br","1 riga cancellata"),("z21","br","ng","GET /api/gusti/4"),
]
S1 = [["a01","z13","a02"],["a02","z03","z01"],["a03","z02","z03"],["a04","z01","z02"],["a05","z05","z10"],["a06","z04","z09"],["a07","z04","z11"],["a08","z06","z13"]]
S2 = [["b01","z08","b04"],["b02","z07","z04"],["b03","z06","b04"],["b04","z03","z08"],["b05","z14","z12"],["b06","z12","z01"],["b07","z10","z05"],["b08","z09","z15"],["b09","z15","z11"],["b10","z06","z13"]]
S3 = [["c01","z21","z17"],["c02","z18","z14"],["c03","z17","z18"],["c04","z20","z10"],["c05","z19","z15"],["c06","z11","z15"],["c07","z06","z13"]]
es1 = dict(id="p1", tipo="messaggi", titolo="Chi parla con chi", partecipanti=PART, strisce=[{"id":k,"da":a,"a":b,"t":t} for k,a,b,t in M],
 testo="Scegli riga per riga il messaggio giusto. Le righe sono in ordine di tempo.",
 passaggi=[
  dict(id="S1", titolo="Scena 1 · Nella lista il cliente scrive «ciocc» nella casella di ricerca: compaiono solo i gusti al cioccolato.", righe=S1,
       giuste=[r[0] for r in S1], spiegazione="La ricerca parte dal <b>browser</b>: Angular legge la casella e chiede <code>/api/gusti?cerca=ciocc</code> al server front-end, che la inoltra a Flask (proxy). Solo Flask parla con MySQL (con <code>LIKE</code> e i segnaposti). La risposta torna in JSON per la stessa strada; poi Angular, nel browser, aggiorna il signal e ridisegna la lista. Nessuna pagina HTML viene da Flask."),
  dict(id="S2", titolo="Scena 2 · Il cliente scrive a mano <code>localhost:4200/gusto/7</code> nella barra degli indirizzi, ma il gusto 7 non esiste.", righe=S2,
       giuste=[r[0] for r in S2], spiegazione="Ricaricando la pagina il browser chiede <code>/gusto/7</code> al server front-end, che risponde con <b>la stessa index.html</b> di sempre: le rotte di Angular esistono solo nel browser. Poi il Router mostra Dettaglio, che chiede i dati a <code>/api/gusti/7</code>. Flask non trova righe e risponde <b>404</b>; nel browser viene chiamata la funzione <code>error</code> della subscribe."),
  dict(id="S3", titolo="Scena 3 · Il gestore preme «Elimina» sul gusto 4: il gusto sparisce dalla lista.", righe=S3,
       giuste=[r[0] for r in S3], spiegazione="Anche la cancellazione parte dal <b>browser</b>: <code>DELETE /api/gusti/4</code> passa dal proxy del server front-end e arriva a Flask, l'unico che parla con MySQL (DELETE e COMMIT). Flask risponde <b>204</b>, senza contenuto; nel browser Angular toglie il gusto dal signal e la lista si ridisegna, senza ricaricare la pagina."),
 ])

S = [("g01","git switch main"),("g02","git switch -c frontend"),("g03","git switch frontend"),("g04","ng generate component lista"),
     ("g05","ng serve --proxy-config proxy.conf.json"),("g06","git add ."),("g07","git commit -m \"lista dei gusti\""),("g08","git commit -am \"lista dei gusti\""),
     ("g09","git push -u origin frontend"),("g10","git push"),("g11","git merge --no-ff frontend"),("g12","git merge frontend"),("g13","git merge main"),
     ("g14","git tag v1.0"),("g15","git branch v1.0"),("g16","git push origin main"),("g17","git push --tags"),("g18","ng new gelateria")]
AB = [["g02","g03","g01"],["g04","g18","g05"],["g05","g06","g04"],["g06","g08","g10"],["g07","g08","g10"],["g09","g10","g16"]]
BC = [["g01","g13","g03"],["g11","g12","g13"],["g14","g15","g17"],["g16","g09","g17"],["g17","g10","g14"]]
es2 = dict(id="p2", tipo="sequenze", titolo="Git: il branch del frontend e il tag",
 testo="Il backend è già in <code>main</code> (commit di merge M1). Ora sviluppi il frontend su un branch, lo provi, lo unisci e marchi la versione.",
 strisce=[{"id":k,"t":t} for k,t in S],
 stati=[dict(l="A", note="sei su <code>main</code>, che contiene il backend", git="… → M1 ← main (HEAD)"),
        dict(l="B", note="F1 aggiunge il componente <code>lista</code>, provato nel browser; il branch è anche su GitHub", git="M1 (main) → F1 ← frontend (HEAD)  ·  origin/frontend = F1"),
        dict(l="C", note="<code>frontend</code> unito con il commit di merge M2, versione marcata <code>v1.0</code>, tutto su GitHub", git="M1 + F1 → M2 ← main (HEAD), tag v1.0")],
 passaggi=[dict(id="AB", da="A", a="B", righe=AB, giuste=["g02","g04","g05","g06","g07","g09"],
                spiegazione="<code>git switch -c frontend</code> crea il branch e ci sposta HEAD. Il componente si genera con la CLI e si <b>prova</b> con <code>ng serve</code> prima del commit. <code>git add .</code> serve perché i file sono nuovi (<code>commit -am</code> li ignorerebbe). Il primo push di un branch nuovo è <code>git push -u origin frontend</code>."),
           dict(id="BC", da="B", a="C", righe=BC, giuste=["g01","g11","g14","g16","g17"],
                spiegazione="Il merge si fa stando su <code>main</code>. <code>--no-ff</code> crea comunque il commit di merge M2, così nella storia si vede il lavoro del frontend. <code>git tag v1.0</code> marca la versione (un branch non è un tag). <code>git push</code> non manda i tag: serve <code>git push --tags</code>.")])

es3 = dict(id="p3", tipo="riquadri", titolo="Flask: ricerca e cancellazione",
 testo="Completa le due route. Scegli in ogni riquadro, poi controlla.",
 file=[dict(nome="app.py", nota="", codice=
   "# GET /api/gusti?cerca=ciocc\n@app.get(\"/api/gusti\")\ndef lista():\n    q = request.[[1]](\"cerca\", \"\")\n    cur = conn.cursor()\n"
   "    cur.execute(\"SELECT id, nome, prezzo * 2 AS prezzo_coppa FROM gusti WHERE nome [[2]] %s\", (\"%\" + q + \"%\",))\n"
   "    return jsonify([{\"id\": r[0], \"nome\": r[1], \"prezzo_coppa\": float(r[2])} for r in cur.[[3]]()])\n\n"
   "# DELETE /api/gusti/7\n@app.[[4]](\"/api/gusti/<int:id>\")\ndef cancella(id):\n    cur = conn.cursor()\n    cur.execute(\"DELETE FROM gusti WHERE id = %s\", (id,))\n"
   "    if cur.[[5]] == 0:                 # nessuna riga cancellata\n        return jsonify({\"errore\": \"non trovato\"}), 404\n    conn.[[6]]()\n    return \"\", [[7]]   # fatto, senza contenuto")],
 strisce=[{"id":k,"t":t} for k,t in [("r01","args.get"),("r02","get_json"),("r03","form"),("r04","LIKE"),("r05","="),("r06","IN"),
   ("r07","fetchall"),("r08","fetchone"),("r09","lastrowid"),("r10","delete"),("r11","get"),("r12","post"),("r13","rowcount"),
   ("r14","commit"),("r15","close"),("r16","204"),("r17","201"),("r18","404")]],
 scelte={"1":["r01","r02","r03"],"2":["r04","r05","r06"],"3":["r07","r08","r09"],"4":["r10","r11","r12"],"5":["r13","r09","r08"],"6":["r14","r15"],"7":["r16","r17","r18"]},
 soluzioni={"1":"r01","2":"r04","3":"r07","4":"r10","5":"r13","6":"r14","7":"r16"},
 spiegazioni={"1":"I parametri dopo <code>?</code> nell'URL si leggono con <code>request.args.get</code>; <code>get_json()</code> è per il body di una POST.",
   "2":"<code>LIKE</code> con <code>%testo%</code> cerca il testo in qualsiasi punto del nome. Il valore va comunque nei segnaposti: niente SQL injection.",
   "3":"Servono tutte le righe trovate: <code>fetchall()</code>.","4":"Cancellare una risorsa è il metodo HTTP <b>DELETE</b>.",
   "5":"<code>rowcount</code> dice quante righe ha toccato l'ultima query: 0 vuol dire che il gusto non esisteva.",
   "6":"Senza <code>commit()</code> la cancellazione non diventa definitiva.","7":"<b>204 No Content</b>: tutto bene, non c'è niente da restituire."})

es4 = dict(id="p4", tipo="riquadri", titolo="Angular: ricerca ed errori",
 testo="Completa il servizio e il componente della lista.",
 file=[dict(nome="gusto-service.ts", nota="", codice="cerca(q: string) {\n  return this.http.get<Gusto[]>('/api/gusti', { [[1]]: { cerca: q } });\n}"),
       dict(nome="lista.ts", nota="", codice="gusti = signal<Gusto[]>([]);\nerrore = signal('');\n\ncerca(q: string) {\n  this.svc.cerca(q).subscribe({\n    next: d => this.gusti.[[2]](d),\n    [[3]]: e => this.errore.set('Server non raggiungibile')\n  });\n}"),
       dict(nome="lista.html", nota="", codice="<input #box ([[4]])=\"cerca(box.value)\">\n@if ([[5]]) {\n  <p class=\"errore\">{{ errore() }}</p>\n}\n@for (g of gusti(); track g.id) { <a routerLink=\"/gusto/{{ g.id }}\">{{ g.nome }}</a> }")],
 strisce=[{"id":k,"t":t} for k,t in [("n01","params"),("n02","body"),("n03","headers"),("n04","set"),("n05","push"),("n06","next"),
   ("n07","error"),("n08","catch"),("n09","complete"),("n10","input"),("n11","click"),("n12","submit"),("n13","errore()"),("n14","errore"),("n15","gusti()")]],
 scelte={"1":["n01","n02","n03"],"2":["n04","n05","n06"],"3":["n07","n08","n09"],"4":["n10","n11","n12"],"5":["n13","n14","n15"]},
 soluzioni={"1":"n01","2":"n04","3":"n07","4":"n10","5":"n13"},
 spiegazioni={"1":"Con <code>params</code> HttpClient aggiunge <code>?cerca=…</code> all'URL. Una GET non ha body.",
   "2":"Un signal si aggiorna con <code>set</code>: Angular (zoneless) se ne accorge e ridisegna.",
   "3":"Se la richiesta fallisce (Flask spento, 404, 500) viene chiamata la funzione <code>error</code>.",
   "4":"L'evento <code>(input)</code> parte a ogni carattere scritto nella casella.",
   "5":"Il signal si legge chiamandolo: <code>errore()</code>. Una stringa vuota vale falso, quindi il messaggio compare solo se c'è un errore."})

CR = [
 ("q01","Il cliente apre la lista dei gusti. Chi esegue il codice del componente <code>Lista</code>?",["Il server front-end","Il browser del cliente","Flask","MySQL"],1,
  "Angular viene scaricato dal server front-end ma <b>gira nel browser</b>: componenti, servizi e Router sono JavaScript eseguito lì."),
 ("q02","Il cliente ricarica <code>localhost:4200/gusto/7</code>. Cosa risponde il server front-end?",["La pagina del gusto 7 già pronta","Un 404, perché il file non esiste","La stessa index.html di sempre","Il JSON del gusto 7"],2,
  "<code>/gusto/7</code> è una rotta di Angular, non un file: il server front-end manda sempre <code>index.html</code> e poi il Router, nel browser, sceglie il componente."),
 ("q03","Nel servizio si scrive <code>'/api/gusti'</code>, senza <code>localhost:5000</code>. Perché funziona?",["Perché Angular conosce da solo la porta di Flask","La richiesta va alla stessa origine (4200) e il proxy la porta a Flask","Perché Flask ascolta anche sulla porta 4200","Perché il browser prova tutte le porte"],1,
  "Senza host e porta, il browser manda la richiesta allo stesso server da cui ha preso la pagina (porta 4200). Lì c'è il proxy, che la inoltra a Flask: per il browser è tutto una sola origine."),
 ("q04","Il server front-end (<code>ng serve</code>) è spento, Flask è acceso. Cosa succede aprendo <code>localhost:4200</code>?",["La pagina si apre ma senza gusti","La pagina non si apre: nessuno manda i file di Angular","Flask manda la pagina al suo posto","Il browser usa la pagina dell'ultima volta"],1,
  "La pagina e il JavaScript di Angular li manda il server front-end. Se è spento, il browser non riceve niente, anche se Flask funziona."),
 ("q05","Flask è acceso ma il cliente chiama <code>/api/gelati</code>, una route che non esiste. Che codice riceve?",["200 con lista vuota","404","500","201"],1,
  "Flask non ha nessuna route per quell'URL: risponde <b>404 Not Found</b>. Il 500 è per un errore dentro una route che esiste."),
 ("q06","Dove guardi, nel browser, il JSON che arriva da Flask?",["Nel codice sorgente della pagina","In F12 › Network, sulla richiesta /api/gusti","In MySQL Workbench","Nel file proxy.conf.json"],1,
  "Nel pannello <b>Network</b> degli strumenti per sviluppatori vedi ogni richiesta del browser: metodo, URL, codice, header e la risposta JSON."),
 ("q07","Quale metodo e quale codice per cancellare il gusto 7 quando tutto va bene?",["GET e 200","DELETE e 204","POST e 201","DELETE e 404"],1,
  "Cancellare = <b>DELETE</b>; se è andata bene e non c'è niente da restituire, <b>204 No Content</b>."),
 ("q08","Nella ricerca scrivi <code>\"… WHERE nome LIKE '%\" + q + \"%'\"</code>. Cosa rischi?",["Niente, LIKE è sicuro","Una SQL injection, perché il testo entra nella query","Che la ricerca diventi lenta","Un errore di Angular"],1,
  "Il testo del cliente viene incollato nella query: può cambiarne il significato. Va passato nei segnaposti: <code>LIKE %s</code> e <code>(\"%\" + q + \"%\",)</code>."),
 ("q09","Nella lista i link ai gusti usano <code>routerLink=\"/gusto/7\"</code> invece di <code>href=\"/gusto/7\"</code>. Che differenza fa?",["Nessuna, sono sinonimi","Con routerLink il Router cambia pagina nel browser senza ricaricare l'app","Con routerLink la pagina la manda Flask","Con href i dati arrivano più in fretta"],1,
  "<code>routerLink</code> fa cambiare pagina al <b>Router di Angular</b>, dentro il browser: l'app resta caricata (servizi e carrello compresi). Con <code>href</code> il browser ricarica tutto dal server front-end e l'app riparte da zero."),
 ("q10","«Conferma ordine»: che richiesta parte e cosa risponde Flask se va tutto bene?",["GET /api/ordini, 200","POST /api/ordini con il JSON nel body, 201","DELETE /api/carrello, 204","Nessuna richiesta: l'ordine resta nel browser"],1,
  "Confermare crea una risorsa nuova: <b>POST</b> con i dati nel body, e Flask risponde <b>201 Created</b> con l'id del nuovo ordine."),
]
es5 = dict(id="p5", tipo="crocette", titolo="Crocette", domande=[
 {"id":q,"t":t,"opzioni":[{"id":f"{q}o{i}","t":x} for i,x in enumerate(o)],"giusta":f"{q}o{g}","spiegazione":sp} for q,t,o,g,sp in CR])

AP = [
 ("d1","Spiega con parole tue <b>cos'è una SPA</b> (single page application) e <b>a cosa serve il Router</b> di Angular. Cosa succede, nel sito di GelateriaGalvani, quando il cliente passa da <code>/</code> a <code>/gusto/7</code>?",
  "Una SPA è un'app che il browser scarica <b>una volta sola</b> (index.html + JavaScript) e che poi cambia pagina da sola, senza ricaricare. Il Router guarda l'URL e decide quale componente mostrare (<code>/</code> → Lista, <code>/gusto/:id</code> → Dettaglio). Da <code>/</code> a <code>/gusto/7</code> con un <code>routerLink</code> non parte nessuna richiesta per la pagina: il Router cambia componente nel browser e Dettaglio chiede solo i dati a <code>/api/gusti/7</code>.",
  "Controlla di avere: <b>una sola pagina</b> scaricata all'inizio; il Router che sceglie il componente <b>nel browser</b>; la differenza tra cambiare pagina (nessuna richiesta) e chiedere i dati (richiesta a Flask)."),
 ("d2","Spiega con parole tue <b>cos'è il binding</b> in Angular e descrivi i <b>quattro tipi</b>, con un esempio per ognuno preso dalla lista dei gusti.",
  "Il binding collega il codice TypeScript del componente al template HTML, così la pagina segue i dati e i dati seguono l'utente. Interpolazione <code>{{ g.nome }}</code> (dato → testo); property binding <code>[disabled]=\"!g.disponibile\"</code> (dato → proprietà di un elemento); event binding <code>(click)=\"aggiungi(g)\"</code> (evento → metodo); two-way <code>[(ngModel)]=\"testo\"</code> (in tutte e due le direzioni, es. la casella di ricerca).",
  "Per ogni tipo indica la <b>direzione</b> della freccia (dal componente al template, dal template al componente, o tutte e due) e la sintassi: <code>{{ }}</code>, <code>[ ]</code>, <code>( )</code>, <code>[( )]</code>."),
 ("d3","Spiega con parole tue <b>cos'è un container</b> e <b>a cosa serve <code>docker-compose.yml</code></b> nel Codespace del progetto. Perché i container sono due (<code>app</code> e <code>db</code>) e perché i dati di MySQL non si perdono?",
  "Un container è un ambiente isolato e già configurato (sistema, programmi, versioni) che parte uguale su ogni computer. <code>docker-compose.yml</code> descrive quali container avviare e come collegarli: <code>app</code> (Python, Node, Angular: dove lavori) e <code>db</code> (il server MySQL). Sono separati perché fanno lavori diversi e si possono aggiornare o riavviare da soli. I dati di MySQL stanno in un <b>volume</b> (<code>mysql-data</code>), che sopravvive allo spegnimento del container.",
  "Pensa al container come a un <b>computer pronto in una scatola</b>. Cosa c'è nella scatola <code>app</code> e cosa nella scatola <code>db</code>? E dove stanno i dati quando la scatola si spegne?"),
 ("d4","Spiega con parole tue <b>cos'è la SQL injection</b> e <b>come si evita</b> in Flask. Fai un esempio con la ricerca dei gusti (<code>?cerca=…</code>).",
  "È un attacco in cui il testo scritto dall'utente finisce <b>dentro</b> la query e ne cambia il significato. Esempio: con <code>\"… WHERE nome LIKE '%\" + q + \"%'\"</code> e <code>q = \"' OR '1'='1\"</code> la ricerca restituisce tutto (o peggio). Si evita con le query parametrizzate: <code>cur.execute(\"… WHERE nome LIKE %s\", (\"%\" + q + \"%\",))</code>: query e valori viaggiano separati e il valore resta solo un dato.",
  "Distingui il <b>testo della query</b>, scritto da te, dal <b>valore</b>, scritto dal cliente. Cosa succede se il cliente scrive un apice <code>'</code> e poi del codice SQL? Come si tengono separati?"),
]
es6 = dict(id="p6", tipo="aperte", titolo="Domande di teoria", testo="Come nella verifica: spiega <b>con parole tue</b> cos'è e a cosa serve, con un esempio dal sito della gelateria. Poi confronta con la risposta modello.", domande=[{"id":q,"t":t,"modello":m,"spiegazione":sp} for q,t,m,sp in AP])

D = dict(titolo="Preparazione · Ripassone full-stack (5F)", durata_min=60, contesto=CONTESTO, scenari=[P],
 istruzioni="Esercitazione libera: niente tempo e niente voto. Rispondi, poi premi <b>Controlla</b>. Se sbagli, prova a capire perché prima di guardare la <b>Risposta esatta</b> o la <b>Spiegazione</b>. Gli esercizi sono dello stesso tipo della verifica, ma con un contesto e domande diverse. Quando ti senti pronto premi <b>⏱ Simula la verifica</b>: parte il tempo, le soluzioni si nascondono e alla fine vedi il punteggio.",
 esercizi=[es1, es2, es3, es4, es5, es6])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(D, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("scritto", os.path.normpath(OUT))
