/**
 * Consegne Classroom
 *
 * Foglio Google che legge i tuoi corsi Classroom: scegli un corso, scegli un compito
 * e scarichi le consegne (stato, data, link allegati come StackBlitz o GitHub, file Drive, voto).
 *
 * Installazione (una volta sola):
 *  1. Apri il foglio «Consegne Classroom» → Estensioni → Apps Script.
 *  2. Incolla questo file al posto di Codice.gs e salva.
 *  3. A sinistra, «Servizi» → «+» → «Google Classroom API» → Aggiungi (identificatore: Classroom).
 *  4. Ricarica il foglio: compare il menu «Classroom». Al primo uso Google chiede l'autorizzazione.
 *
 * Uso: menu Classroom → 1. Carica i miei corsi → scegli il corso nella scheda «scelta» (cella B4)
 *      → 2. Carica i compiti → scegli il compito (cella B5) → 3. Scarica le consegne.
 *
 * Il codice non contiene dati degli studenti: i dati restano nel foglio, nel Drive del docente.
 */

const SCELTA = 'scelta';
const CORSI = '_corsi';
const COMPITI = '_compiti';
const CONSEGNE = 'consegne';
const CELLA_CORSO = 'B4';
const CELLA_COMPITO = 'B5';

const STATI = {
  NEW: 'da consegnare',
  CREATED: 'da consegnare',
  TURNED_IN: 'consegnato',
  RETURNED: 'restituito',
  RECLAIMED_BY_STUDENT: 'ritirato dallo studente',
  SUBMISSION_STATE_UNSPECIFIED: '?'
};

function onOpen() {
  SpreadsheetApp.getUi().createMenu('Classroom')
    .addItem('1. Carica i miei corsi', 'caricaCorsi')
    .addItem('2. Carica i compiti del corso scelto', 'caricaCompiti')
    .addItem('3. Scarica le consegne del compito scelto', 'scaricaConsegne')
    .addToUi();
}

// ---------- 1. corsi ----------

function caricaCorsi() {
  const corsi = tutte_(t => {
    const r = Classroom.Courses.list({ teacherId: 'me', courseStates: ['ACTIVE'], pageSize: 100, pageToken: t });
    return [r.courses, r.nextPageToken];
  });
  corsi.sort((a, b) => etichettaCorso_(a).localeCompare(etichettaCorso_(b), 'it'));
  const righe = corsi.map(c => [etichettaCorso_(c), c.id]);
  scriviNascosto_(CORSI, ['corso', 'id'], righe);

  const s = foglioScelta_();
  s.getRange(CELLA_CORSO).clearContent().setDataValidation(menu_(righe.map(r => r[0])));
  s.getRange(CELLA_COMPITO).clearContent().clearDataValidations();
  SpreadsheetApp.getActive().toast(corsi.length + ' corsi caricati. Scegli il corso in ' + CELLA_CORSO + ', poi «2. Carica i compiti».', 'Classroom', 8);
}

function etichettaCorso_(c) {
  return c.name + (c.section ? ' · ' + c.section : '');
}

// ---------- 2. compiti ----------

function caricaCompiti() {
  const idCorso = idScelto_(CELLA_CORSO, CORSI, 'il corso');
  if (!idCorso) return;
  const compiti = tutte_(t => {
    const r = Classroom.Courses.CourseWork.list(idCorso, { pageSize: 100, pageToken: t, orderBy: 'updateTime desc' });
    return [r.courseWork, r.nextPageToken];
  });
  const tz = Session.getScriptTimeZone();
  const righe = compiti.map(w => {
    const quando = Utilities.formatDate(new Date(w.creationTime), tz, 'dd/MM/yyyy');
    return [w.title + ' (' + quando + ')', w.id, w.alternateLink || ''];
  });
  scriviNascosto_(COMPITI, ['compito', 'id', 'link'], righe);

  foglioScelta_().getRange(CELLA_COMPITO).clearContent().setDataValidation(menu_(righe.map(r => r[0])));
  SpreadsheetApp.getActive().toast(compiti.length + ' compiti. Scegli il compito in ' + CELLA_COMPITO + ', poi «3. Scarica le consegne».', 'Classroom', 8);
}

// ---------- 3. consegne ----------

function scaricaConsegne() {
  const idCorso = idScelto_(CELLA_CORSO, CORSI, 'il corso');
  if (!idCorso) return;
  const idCompito = idScelto_(CELLA_COMPITO, COMPITI, 'il compito');
  if (!idCompito) return;

  const studenti = tutte_(t => {
    const r = Classroom.Courses.Students.list(idCorso, { pageSize: 100, pageToken: t });
    return [r.students, r.nextPageToken];
  });
  const consegne = tutte_(t => {
    const r = Classroom.Courses.CourseWork.StudentSubmissions.list(idCorso, idCompito, { pageSize: 100, pageToken: t });
    return [r.studentSubmissions, r.nextPageToken];
  });
  const perStudente = {};
  consegne.forEach(c => { perStudente[c.userId] = c; });

  const tz = Session.getScriptTimeZone();
  const data = ts => ts ? Utilities.formatDate(new Date(ts), tz, 'dd/MM/yyyy HH:mm') : '';

  studenti.sort((a, b) => nomeStudente_(a).localeCompare(nomeStudente_(b), 'it'));
  const righe = studenti.map(st => {
    const c = perStudente[st.userId] || {};
    const allegati = (c.assignmentSubmission && c.assignmentSubmission.attachments) || [];
    const link = [], file = [];
    allegati.forEach(a => {
      if (a.link) link.push({ testo: a.link.title || a.link.url, url: a.link.url });
      else if (a.driveFile) file.push({ testo: a.driveFile.title || 'file', url: a.driveFile.alternateLink });
      else if (a.youTubeVideo) link.push({ testo: a.youTubeVideo.title || 'video', url: a.youTubeVideo.alternateLink });
      else if (a.form) link.push({ testo: a.form.title || 'modulo', url: a.form.formUrl });
    });
    return {
      valori: [
        nomeStudente_(st),
        (st.profile && st.profile.emailAddress) || '',
        STATI[c.state] || c.state || 'nessuna consegna',
        c.late ? 'sì' : '',
        data(ultimaConsegna_(c)),
        '', '',
        c.assignedGrade !== undefined ? c.assignedGrade : '',
        link.length,
        file.length
      ],
      link: link,
      file: file
    };
  });

  const ss = SpreadsheetApp.getActive();
  const sh = ss.getSheetByName(CONSEGNE) || ss.insertSheet(CONSEGNE);
  sh.clear();
  const corso = foglioScelta_().getRange(CELLA_CORSO).getValue();
  const compito = foglioScelta_().getRange(CELLA_COMPITO).getValue();
  sh.getRange(1, 1).setValue(corso + ' — ' + compito).setFontWeight('bold').setFontSize(13);
  sh.getRange(2, 1).setValue('Scaricato il ' + data(new Date()) + ' · ' + righe.length + ' studenti · ' +
    righe.filter(r => r.valori[2] === 'consegnato' || r.valori[2] === 'restituito').length + ' consegne');
  const intest = ['Studente', 'Email', 'Stato', 'In ritardo', 'Ultima consegna', 'Link', 'File', 'Voto', 'N. link', 'N. file'];
  sh.getRange(3, 1, 1, intest.length).setValues([intest]).setFontWeight('bold').setBackground('#e3eafc');
  if (righe.length) {
    sh.getRange(4, 1, righe.length, intest.length).setValues(righe.map(r => r.valori));
    sh.getRange(4, 6, righe.length, 1).setRichTextValues(righe.map(r => [testoConLink_(r.link)]));
    sh.getRange(4, 7, righe.length, 1).setRichTextValues(righe.map(r => [testoConLink_(r.file)]));
    sh.getRange(4, 1, righe.length, intest.length).setVerticalAlignment('top');
    sh.getRange(4, 6, righe.length, 2).setWrap(true);
  }
  sh.setFrozenRows(3);
  sh.setFrozenColumns(1);
  sh.setColumnWidth(1, 220);
  sh.setColumnWidth(2, 240);
  sh.setColumnWidths(3, 3, 120);
  sh.setColumnWidths(6, 2, 320);
  ss.setActiveSheet(sh);
  ss.toast('Consegne scaricate: ' + righe.length + ' studenti.', 'Classroom', 6);
}

function nomeStudente_(st) {
  const n = (st.profile && st.profile.name) || {};
  return ((n.familyName || '') + ' ' + (n.givenName || '')).trim() || n.fullName || st.userId;
}

// data dell'ultima volta che lo studente ha premuto «Consegna»
function ultimaConsegna_(c) {
  let ultima = '';
  (c.submissionHistory || []).forEach(h => {
    const s = h.stateHistory;
    if (s && s.state === 'TURNED_IN' && s.stateTimestamp > ultima) ultima = s.stateTimestamp;
  });
  return ultima;
}

// ---------- utilità ----------

function tutte_(pagina) {
  const out = [];
  let token;
  do {
    const [elementi, prossimo] = pagina(token);
    (elementi || []).forEach(e => out.push(e));
    token = prossimo;
  } while (token);
  return out;
}

function foglioScelta_() {
  const ss = SpreadsheetApp.getActive();
  let s = ss.getSheetByName(SCELTA);
  if (!s) {
    s = ss.insertSheet(SCELTA, 0);
    s.getRange('A1').setValue('Consegne Classroom').setFontWeight('bold').setFontSize(14);
    s.getRange('A2').setValue('Menu Classroom: 1. carica i corsi → scegli il corso → 2. carica i compiti → scegli il compito → 3. scarica le consegne.');
    s.getRange('A4:A5').setValues([['Corso'], ['Compito']]).setFontWeight('bold');
    s.setColumnWidth(1, 120);
    s.setColumnWidth(2, 480);
  }
  return s;
}

function scriviNascosto_(nome, intest, righe) {
  const ss = SpreadsheetApp.getActive();
  const sh = ss.getSheetByName(nome) || ss.insertSheet(nome);
  sh.clear();
  sh.getRange(1, 1, 1, intest.length).setValues([intest]);
  if (righe.length) sh.getRange(2, 1, righe.length, intest.length).setValues(righe);
  sh.hideSheet();
}

function menu_(voci) {
  return SpreadsheetApp.newDataValidation()
    .requireValueInList(voci.length ? voci : ['(nessuno)'], true)
    .setAllowInvalid(false)
    .build();
}

function idScelto_(cella, foglio, cosa) {
  const valore = foglioScelta_().getRange(cella).getValue();
  const sh = SpreadsheetApp.getActive().getSheetByName(foglio);
  if (!valore || !sh) {
    SpreadsheetApp.getUi().alert('Scegli prima ' + cosa + ' nella cella ' + cella + ' della scheda «' + SCELTA + '».');
    return null;
  }
  const riga = sh.getDataRange().getValues().find(r => r[0] === valore);
  if (!riga) {
    SpreadsheetApp.getUi().alert('Non trovo ' + cosa + ' «' + valore + '»: ricarica l\'elenco dal menu Classroom.');
    return null;
  }
  return String(riga[1]);
}

function testoConLink_(voci) {
  const testo = voci.map(v => v.testo).join('\n');
  const b = SpreadsheetApp.newRichTextValue().setText(testo);
  let pos = 0;
  voci.forEach(v => {
    if (v.url && v.testo) b.setLinkUrl(pos, pos + v.testo.length, v.url);
    pos += v.testo.length + 1;
  });
  return b.build();
}
