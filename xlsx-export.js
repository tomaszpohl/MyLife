/* MyLife – eksport .xlsx Finansów i Treningu (v43, makieta v204), od v71 (N22, N23) także Rozliczeń, Nawyków i Celów.
   Wspólny generator pliku (ten sam układ co eksport diety z v5/v31: pierwszy wiersz pogrubiony i zamrożony, liczby jako liczby).
   Zakres: od pierwszego wpisu (domyślnie) albo od wybranego miesiąca (od pierwszego miesiąca z danymi do bieżącego) – do dziś. */
(function () {
  'use strict';
  const C = window.Core;
  let A, esc;

  // ---------- Generator .xlsx (arkusze: [{ name, rows: [[...]], widths: [..] }]) ----------
  const xmlEsc = (s) => String(s == null ? '' : s).replace(/[<>&"]/g, (c) => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;' }[c]));
  const colL = (i) => { let s = ''; i++; while (i) { const r = (i - 1) % 26; s = String.fromCharCode(65 + r) + s; i = Math.floor((i - 1) / 26); } return s; };
  const cell = (v, ref, hdr) => (typeof v === 'number' && isFinite(v) && !hdr ? `<c r="${ref}" s="2"><v>${v}</v></c>`
    : `<c r="${ref}" t="inlineStr"${hdr ? ' s="1"' : ' s="2"'}><is><t xml:space="preserve">${xmlEsc(v == null ? '' : v)}</t></is></c>`);
  const sheetXml = (sh) => `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols>${Array.from({ length: Math.max(sh.rows[0].length, (sh.widths || []).length) }, (h, i) => `<col min="${i + 1}" max="${i + 1}" width="${(sh.widths && sh.widths[i]) || 16}" customWidth="1"/>`).join('')}</cols><sheetData>${sh.rows.map((r, ri) => `<row r="${ri + 1}">` + r.map((v, ci) => cell(v, colL(ci) + (ri + 1), ri === 0 || (sh.heads && sh.heads.indexOf(ri) >= 0))).join('') + '</row>').join('')}</sheetData></worksheet>`;
  function build(sheets) {
    const zip = new window.JSZip(), n = sheets.length;
    const ws = (i) => `<Override PartName="/xl/worksheets/sheet${i + 1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>`;
    zip.file('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>' + sheets.map((s, i) => ws(i)).join('') + '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>');
    zip.file('_rels/.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>');
    zip.file('xl/workbook.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>' + sheets.map((s, i) => `<sheet name="${xmlEsc(s.name)}" sheetId="${i + 1}" r:id="rId${i + 1}"/>`).join('') + '</sheets></workbook>');
    zip.file('xl/_rels/workbook.xml.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + sheets.map((s, i) => `<Relationship Id="rId${i + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet${i + 1}.xml"/>`).join('') + `<Relationship Id="rId${n + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>`);
    zip.file('xl/styles.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="3"><xf/><xf fontId="1" applyFont="1"><alignment wrapText="1" vertical="top"/></xf><xf applyAlignment="1"><alignment wrapText="1" vertical="top"/></xf></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>');
    sheets.forEach((s, i) => zip.file('xl/worksheets/sheet' + (i + 1) + '.xml', sheetXml(s)));
    return zip.generateAsync({ type: 'blob', mimeType: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
  }
  const dd = (k) => k.slice(8, 10) + '.' + k.slice(5, 7) + '.' + k.slice(0, 4);
  const num = (v) => (v == null || v === '' || !isFinite(+v) ? '' : Math.round(+v * 100) / 100);
  const fmt = (v) => String(Math.round(v * 10) / 10).replace('.', ',');
  const fmt2 = (v) => String(Math.round(v * 100) / 100).replace('.', ',');   // v99 (Trening 5): ciężar

  // ---------- Finanse ----------
  const F = () => window.Fin;
  function finFirst() {
    const f = F(), T = C.todayKey();
    // v71 (N23): „od pierwszego wpisu” obejmuje też wpłaty inwestycyjne i plany (bez przyszłych)
    const plans = f.planKeys().map((k) => (k.length === 4 ? k + '-01-01' : k + '-01')).filter((k) => k <= T);
    const ks = f.expenses().map((e) => e.date).concat(f.incomes().map((e) => e.date), f.hist().map((h) => h.d), f.invs().map((e) => e.d), plans).filter(Boolean).sort();
    return ks[0] || null;
  }
  // v71 (N23): wpłaty z zakresu, pod nimi powiązania ROI (stan na dziś)
  function invSheet(from, T) {
    const f = F(), names = f.invColors().names;
    const dep = f.invIn(from, T).slice().sort((a, b) => (a.d < b.d ? -1 : a.d > b.d ? 1 : 0)).map((e) => [dd(e.d), e.goal, num(e.amt)]);
    const roi = f.retComps().map((x) => [x.a.name, x.l.goals.map((k) => names[k] || k).join(', '), num(x.inv), num(x.a.val), num(x.gain), x.inv > 0 ? Math.round(x.gain / x.inv * 10000) / 100 : '']);
    const rows = [['Data', 'Cel', 'Kwota (zł)']].concat(dep), heads = [];
    if (roi.length) {
      rows.push([], ['Powiązania ROI (stan na ' + dd(T) + ')']);
      heads.push(rows.length - 1, rows.length);
      rows.push(['Aktywo', 'Cele', 'Wpłacono (zł)', 'Wartość (zł)', 'Zysk (zł)', 'Zysk (%)']);
      roi.forEach((r) => rows.push(r));
    }
    return { name: 'Inwestycje', rows, widths: [26, 30, 16, 16, 14, 11], heads, n: dep.length };
  }
  // v71 (N23): Planer jako lista – miesiące z zakresu, niżej całe lata (jak w Planerze); tylko wiersze z planem albo wydatkami
  function planSheet(from, T) {
    const f = F();
    const list = (key, label) => f.planView(key).rows.filter((r) => r.plan > 0 || r.spent > 0).map((r) => [label, r.name, num(r.plan), num(r.spent), num(r.plan - r.spent)]);
    let m = [], y = [];
    for (let ym = from.slice(0, 7); ym <= T.slice(0, 7); ym = addM(ym, 1)) m = m.concat(list(ym, ym.slice(5, 7) + '.' + ym.slice(0, 4)));
    for (let yr = +from.slice(0, 4); yr <= +T.slice(0, 4); yr++) y = y.concat(list(String(yr), String(yr)));
    const head = (a) => [a, 'Kategoria', 'Plan (zł)', 'Wydano (zł)', 'Zostało (zł)'];
    const rows = [head('Miesiąc')].concat(m, [[], ['Plany roczne'], head('Rok')], y);
    return { name: 'Planer wydatków', rows, widths: [14, 34, 14, 14, 14], heads: [m.length + 2, m.length + 3], n: m.length + y.length };
  }
  function finSheets(from, T) {
    const f = F(), byD = (a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : 0);
    const exp = f.expenses().filter((e) => e.date >= from && e.date <= T).sort(byD).map((e) => [dd(e.date), e.desc || '', f.catOf(e.cat).name, num(e.amt)]);
    const inc = f.incomes().filter((e) => e.date >= from && e.date <= T).sort(byD).map((e) => [dd(e.date), e.desc || '', f.icatOf(e.cat).name, num(e.amt)]);
    const wh = f.hist().filter((h) => h.d >= from && h.d <= T).map((h) => [dd(h.d), num(h.net), h.note || '']);
    const items = f.items(), net = f.net();
    const worth = [['Data', 'Wartość netto (zł)', 'Notatka']].concat(wh, [[], ['Aktualne pozycje (stan na ' + dd(T) + ')', '', ''], ['Rodzaj', 'Nazwa', 'Wartość (zł)']],
      items.filter((i) => i.type === 'a').map((i) => ['Aktywo', i.name, num(i.val)]),
      items.filter((i) => i.type !== 'a').map((i) => ['Zobowiązanie', i.name, num(i.val)]), [['Wartość netto', '', num(net)]]);
    return {
      exp: { name: 'Wydatki', rows: [['Data', 'Opis', 'Kategoria', 'Kwota (zł)']].concat(exp), widths: [12, 34, 20, 14], n: exp.length },
      inc: { name: 'Przychody', rows: [['Data', 'Opis', 'Kategoria', 'Kwota (zł)']].concat(inc), widths: [12, 34, 22, 14], n: inc.length },
      wh: { name: 'Majątek', rows: worth, widths: [26, 30, 44], heads: [wh.length + 2, wh.length + 3], n: wh.length },
      inv: invSheet(from, T),
      plan: planSheet(from, T)
    };
  }

  // ---------- Trening ----------
  const TR = () => window.Train;
  function trFirst() { const l = TR().list(); return l.length ? l[l.length - 1].d : null; }   // list(): od najnowszego
  function exText(x) {
    if (x.kind === 'str') return x.name + ' ' + (x.sets || []).map((s) => s.n + '×' + s.reps + (x.bw || !(s.kg > 0) ? '' : '×' + fmt2(s.kg) + ' kg')).join(', ') + (x.bw ? ' (ciężar własny)' : '');
    const m = x.iv && x.ivs && x.ivs.length ? TR().ivMinutes(x.ivs) : x.min;
    return x.name + [m > 0 ? ' ' + fmt(m) + ' min' : '', x.km > 0 ? ' ' + fmt(x.km) + ' km' : '', x.watts > 0 ? ' ' + x.watts + ' W' : ''].join('');
  }
  function trSheets(from, T) {
    const ws = TR().list().filter((w) => w.d >= from && w.d <= T).slice().reverse();   // od najstarszego
    const wk = ws.map((w) => {
      const s = TR().stats(w), p = w.pol || {}, mins = s.mins > 0 ? s.mins : (p.min || 0);
      return [dd(w.d), w.name || 'Trening', (w.tags || []).join(', '), mins > 0 ? num(mins) : '', num(p.kcal), num(p.hrAvg), num(p.hrMax), w.src === 'polar' ? 'Polar Flow' : w.pol ? 'Dane z Polar Flow dołączone' : '', w.ex.map(exText).join('; ')];
    });
    const by = {};
    ws.forEach((w) => w.ex.filter((x) => x.kind === 'str').forEach((x) => {
      const key = String(x.name).trim().toLowerCase() + '|' + w.d, o = by[key] || (by[key] = { name: x.name, d: w.d, sets: 0, reps: 0, kg: null, bw: !!x.bw });
      (x.sets || []).forEach((s) => { const n = +s.n || 0; o.sets += n; o.reps += n * (+s.reps || 0); if (!x.bw && (+s.kg || 0) >= 0) o.kg = Math.max(o.kg == null ? 0 : o.kg, +s.kg || 0); });
    }));
    const pg = Object.keys(by).map((k) => by[k]).sort((a, b) => a.name.localeCompare(b.name, 'pl') || (a.d < b.d ? -1 : a.d > b.d ? 1 : 0))
      .map((o) => [o.name, dd(o.d), o.sets, o.reps, o.bw || o.kg == null ? '' : num(o.kg)]);
    return {
      wk: { name: 'Treningi', rows: [['Data', 'Trening', 'Kategorie', 'Czas (min)', 'kcal Polar', 'Tętno śr. Polar', 'Tętno maks. Polar', 'Źródło', 'Ćwiczenia']].concat(wk), widths: [12, 26, 18, 11, 11, 17, 18, 28, 70], n: wk.length },
      pg: { name: 'Postępy', rows: [['Ćwiczenie', 'Data', 'Serie', 'Powtórzenia', 'Maks. ciężar (kg)']].concat(pg), widths: [30, 12, 8, 13, 17], n: pg.length }
    };
  }

  // ---------- Rozliczenia (v71, N22): całość, bez zakresu dat ----------
  const byDate = (a, b) => (a.d < b.d ? -1 : a.d > b.d ? 1 : 0);
  function setSheets() {
    const S = window.Settle;
    const debts = S.debts().slice().sort((a, b) => (a.kind === b.kind ? a.who.localeCompare(b.who, 'pl') || byDate(a, b) : a.kind === 'recv' ? -1 : 1))
      .map((e) => [e.kind === 'owe' ? 'Zobowiązanie' : 'Należność', e.who, e.what || '', num(e.amt), dd(e.d), e.due ? dd(e.due) : '']);
    const pays = [], bal = [], tr = [];
    S.groups().forEach((g) => {
      const c = S.calc(g);
      g.pays.slice().sort(byDate).forEach((p) => pays.push([g.name, dd(p.d), p.who, num(p.amt), p.what || '', p.for && p.for.length ? p.for.join(', ') : 'Wszyscy']));
      c.rows.forEach((r) => bal.push([g.name, r.name, num(r.paid / 100), num(r.share / 100), num(r.settled / 100), num(r.bal / 100)]));
      (g.done || []).forEach((x) => tr.push([g.name, x.from, x.to, num(x.c / 100), x.kind === 'inst' ? 'rozliczono' : 'przeniesiono']));
      c.tr.forEach((x) => tr.push([g.name, x.from, x.to, num(x.c / 100), 'do rozliczenia']));
    });
    const sh = (name, head, rows, widths) => ({ name, rows: [head].concat(rows), widths, n: rows.length });
    return {
      deb: sh('Należności i zobowiązania', ['Rodzaj', 'Osoba', 'Za co', 'Kwota (zł)', 'Powstało', 'Zwrot do'], debts, [14, 22, 34, 14, 12, 12]),
      pay: sh('Grupy – płatności', ['Rozliczenie', 'Data', 'Kto płacił', 'Kwota (zł)', 'Za co', 'Podzielone na'], pays, [26, 12, 18, 14, 30, 36]),
      bal: sh('Grupy – bilans', ['Rozliczenie', 'Uczestnik', 'Zapłacił (zł)', 'Udział (zł)', 'Poza grupą (zł; + oddał, − otrzymał)', 'Saldo (zł; + do odebrania)'], bal, [26, 18, 14, 14, 22, 18]),
      tr: sh('Grupy – wyliczenie', ['Rozliczenie', 'Kto', 'Komu', 'Kwota (zł)', 'Status'], tr, [26, 18, 18, 14, 18])
    };
  }

  // ---------- Nawyki (v71, N22) ----------
  const habFirst = () => window.Habits.all().map((h) => h.from).sort()[0] || null;
  function habSheets(from, T) {
    const H = window.Habits, all = H.all(), live = all.filter((h) => h.from <= T);
    const days = [];
    if (live.length) for (let k = from; k <= T; k = C.addDays(k, 1)) days.push(k);
    const list = all.map((h) => {
      const r = H.range(from, T, [h]);
      let run = 0, best = 0;
      days.forEach((k) => { if (!H.sched(h, k)) return; if (H.isDone(h, k)) { run++; if (run > best) best = run; } else if (k < T) run = 0; });
      return [h.name, h.act ? 'z aktywności' : 'własny', H.daysLabel(h), dd(h.from), H.streak(h), best, r.planned, r.done, r.missed, r.planned ? Math.round(100 * r.done / r.planned) : ''];
    });
    const used = {};
    const cols = live.map((h) => {
      const base = h.act && live.some((x) => x !== h && x.name === h.name) ? h.name + ' (aktywność)' : h.name;
      used[base] = (used[base] || 0) + 1;
      return used[base] > 1 ? base + ' ' + used[base] : base;
    });
    // 1 = zrealizowany, 0 = porzucony, puste = niezaplanowany albo dzisiejszy jeszcze nieodhaczony
    const hist = days.map((k) => [dd(k), C.DAY_NAME[C.dow(k)].toLocaleLowerCase('pl')].concat(live.map((h) => (!H.sched(h, k) ? '' : H.isDone(h, k) ? 1 : k < T ? 0 : ''))));
    // v96 (Trening 1): linia o źródle pod tabelą, gdy historia nawyku z aktywności opiera się na treningach z Polar
    const R = window.TrainRec, note = (on) => (on ? [[''], [R.POL_NOTE]] : []);
    const polList = !!R && R.polarHabits(), polHist = !!R && R.polarHabits(from, T);
    return {
      list: { name: 'Nawyki', rows: [['Nazwa', 'Rodzaj', 'Częstotliwość', 'Od', 'Seria', 'Najdłuższa seria', 'Zaplanowane', 'Zrealizowane', 'Porzucone', 'Realizacja (%)']].concat(list, note(polList)), widths: [28, 14, 28, 12, 8, 16, 13, 13, 11, 14], n: list.length },
      hist: { name: 'Historia', rows: [['Data', 'Dzień tygodnia'].concat(cols)].concat(hist, note(polHist)), widths: [12, 15].concat(cols.map(() => 18)), n: hist.length }
    };
  }

  // ---------- Cele (v71, N22): całość, bez zakresu dat ----------
  const GST = { active: 'Aktywny', paused: 'Wstrzymany', done: 'Zrealizowany' };
  function goalSheets() {
    const G = window.Goals, goals = [], mss = [], steps = [];
    const day = (k) => (k ? dd(k) : '');
    const raw = (v) => (typeof v === 'number' && isFinite(v) ? v : '');   // wartości mierników dokładne, bez zaokrąglania (jak próg)
    G.all().forEach((g) => {
      const hab = g.hab && window.Habits ? window.Habits.get(g.hab) : null;
      goals.push([g.name, g.area || '', GST[g.status] || g.status, day(g.from), day(g.due), g.status === 'done' ? day(g.doneAt) : '', G.pct(G.gP(g)), G.tempo(g).t,
        g.ms.filter(G.msDone).length, g.ms.length, g.why || '', hab ? hab.name : '']);
      g.ms.forEach((m, i) => {
        const t = m.meter, l = t && t.type === 'link' ? t.link || {} : null;
        mss.push([g.name, i + 1, m.name, day(m.due), G.msDone(m) ? (day(m.doneAt) || 'tak') : '', G.pct(G.msP(m)),
          !t ? 'Ręczny' : l ? 'Z modułu' : 'Liczbowy', l ? G.elLabel(l) + (t.detached ? ' (odpięty)' : '') + (l.src !== 'polarDist' && !t.detached && window.TrainRec && window.TrainRec.polarLink(l) ? ' · dane z Polar Flow' : '') : '',
          t ? raw(t.from) : '', t ? raw(t.to) : '', t ? raw(t.cur) : '', t ? t.unit || '' : '']);
        if (!t) (m.steps || []).forEach((s) => steps.push([g.name, m.name, s.name, s.done ? 'tak' : 'nie']));
      });
    });
    const sh = (name, head, rows, widths) => ({ name, rows: [head].concat(rows), widths, n: rows.length });
    return {
      goals: sh('Cele', ['Cel', 'Obszar', 'Status', 'Dodany', 'Termin', 'Zrealizowany', 'Postęp (%)', 'Tempo', 'Kamienie zaliczone', 'Kamienie razem', 'Po co mi to', 'Nawyk wspierający'], goals, [30, 14, 14, 12, 12, 13, 11, 22, 12, 12, 40, 22]),
      ms: sh('Kamienie', ['Cel', 'Nr', 'Kamień', 'Termin', 'Zaliczony (data)', 'Postęp (%)', 'Miernik', 'Źródło', 'Od', 'Do', 'Obecnie', 'Jednostka'], mss, [30, 5, 32, 12, 16, 11, 11, 36, 10, 10, 10, 10]),
      steps: sh('Kroki', ['Cel', 'Kamień', 'Krok', 'Zrobiony'], steps, [30, 32, 40, 10])
    };
  }

  // ---------- Ustawienia ----------
  const ex = (name, head, rows, note) => `<div class="expex"><div class="eyebrow">Arkusz „${name}” – przykład</div><div class="expscroll"><table><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr>${rows.map((r) => `<tr>${r.map((v) => `<td>${v}</td>`).join('')}</tr>`).join('')}</table></div><div style="font-size:12px;color:var(--muted)">${note}</div></div>`;
  const MN = ['Styczeń', 'Luty', 'Marzec', 'Kwiecień', 'Maj', 'Czerwiec', 'Lipiec', 'Sierpień', 'Wrzesień', 'Październik', 'Listopad', 'Grudzień'];
  const DEF = {
    xf: { title: 'Finanse: eksport', sub: 'Wydatki, majątek, inwestycje i plan do .xlsx', ico: 'gold', file: 'finanse', btn: 'Eksportuj finanse (.xlsx)', first: finFirst, sheets: finSheets,
      list: [['exp', 'Wydatki', 'w'], ['inc', 'Przychody', 'w'], ['wh', 'Majątek', 'h'], ['inv', 'Inwestycje', 'w'], ['plan', 'Planer wydatków', 'w']],
      icon: '<path d="M4 7.5A2.5 2.5 0 0 1 6.5 5H18a2 2 0 0 1 2 2v2"></path><path d="M4 7.5V17a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-6a2 2 0 0 0-2-2H6.5A2.5 2.5 0 0 1 4 7.5Z"></path><circle cx="16" cy="14" r="1"></circle>',
      para: 'Plik .xlsx z arkuszami „Wydatki”, „Przychody”, „Majątek”, „Inwestycje” i „Planer wydatków”. Kategorie zapisane są nazwami, a kwoty liczbami. Plik powstaje na tym telefonie, nic nie jest wysyłane do internetu.',
      sample: `<div class="expex"><div class="eyebrow">Arkusz „Wydatki” – przykład</div><div class="expscroll"><table><tr><th>Data</th><th>Opis</th><th>Kategoria</th><th>Kwota (zł)</th></tr><tr><td>18.10.2026</td><td>Kolacja</td><td>Jedzenie</td><td>118,00</td></tr><tr><td>19.10.2026</td><td>Zakupy spożywcze</td><td>Jedzenie</td><td>76,40</td></tr></table></div>
          <div style="font-size:12px;color:var(--muted)">Arkusz „Przychody” ma ten sam układ (data, opis, kategoria, kwota). Kwoty są liczbami, więc w Excelu można je sumować.</div></div>
        <div class="expex"><div class="eyebrow">Arkusz „Majątek” – przykład</div><div class="expscroll"><table><tr><th>Data</th><th>Wartość netto (zł)</th><th>Notatka</th></tr><tr><td>30.09.2026</td><td>103 900,00</td><td>Aktualizacja: Konto oszczędnościowe</td></tr><tr><td>12.10.2026</td><td>104 550,00</td><td>Aktualizacja: Karta kredytowa</td></tr></table></div>
          <div style="font-size:12px;color:var(--muted)">Pod historią wartości netto arkusz zawiera aktualne pozycje: aktywa i zobowiązania z ich wartościami.</div></div>` },
    xt: { title: 'Trening: eksport', sub: 'Treningi i postępy do .xlsx', ico: 'violet', file: 'trening', btn: 'Eksportuj treningi (.xlsx)', first: trFirst, sheets: trSheets,
      list: [['wk', 'Treningi', 'w'], ['pg', 'Postępy', 'w']],
      icon: '<path d="M6.5 6.5v11M17.5 6.5v11M3.5 9v6M20.5 9v6M6.5 12h11"></path>',
      para: 'Plik .xlsx z arkuszami „Treningi” i „Postępy”. Treningi z Polar zawierają kcal i tętno. Aktywności cykliczne nie są eksportowane, bo mają własną historię w statystykach.',
      sample: `<div class="expex"><div class="eyebrow">Arkusz „Treningi” – przykład</div><div class="expscroll"><table><tr><th>Data</th><th>Trening</th><th>Kategorie</th><th>Czas (min)</th><th>kcal Polar</th><th>Tętno śr. Polar</th><th>Źródło</th><th>Ćwiczenia</th></tr><tr><td>17.10.2026</td><td>Bieganie</td><td>kondycja</td><td>47</td><td>498</td><td>148</td><td>Polar Flow</td><td>Bieganie 47 min 8,2 km</td></tr><tr><td>05.10.2026</td><td>Trening A – klatka i triceps</td><td>siłowy</td><td>61</td><td>438</td><td>121</td><td>Dane z Polar Flow dołączone</td><td>Wyciskanie sztangi leżąc 3×10×47,5 kg, 1×8×52,5 kg; …</td></tr></table></div>
          <div style="font-size:12px;color:var(--muted)">Jeden wiersz na trening. Kolumny Polar są puste, gdy trening nie ma danych z Polar. Ćwiczenia są oddzielone średnikiem.</div></div>
        <div class="expex"><div class="eyebrow">Arkusz „Postępy” – przykład</div><div class="expscroll"><table><tr><th>Ćwiczenie</th><th>Data</th><th>Serie</th><th>Powtórzenia</th><th>Maks. ciężar (kg)</th></tr><tr><td>Wyciskanie sztangi leżąc</td><td>28.09.2026</td><td>3</td><td>30</td><td>42,5</td></tr><tr><td>Wyciskanie sztangi leżąc</td><td>05.10.2026</td><td>4</td><td>38</td><td>52,5</td></tr></table></div>
          <div style="font-size:12px;color:var(--muted)">Jeden wiersz na ćwiczenie i dzień treningowy, od najstarszego. Dzięki temu w Excelu łatwo zrobić wykres postępu.</div></div>` },
    xs: { title: 'Rozliczenia: eksport', sub: 'Długi i rozliczenia grupowe do .xlsx', ico: 'xsg', file: 'rozliczenia', btn: 'Eksportuj rozliczenia (.xlsx)', norange: true, sheets: setSheets,
      list: [['deb', 'Należności i zobowiązania', 'w'], ['pay', 'Grupy – płatności', 'w'], ['bal', 'Grupy – bilans', 'w'], ['tr', 'Grupy – wyliczenie', 'w']],
      icon: '<path d="M7 8h13l-3-3M17 16H4l3 3"></path>',
      para: 'Plik .xlsx z całością danych Rozliczeń. Uregulowanych wpisów aplikacja nie przechowuje. Plik powstaje na tym telefonie, nic nie jest wysyłane do internetu.',
      sample: ex('Należności i zobowiązania', ['Rodzaj', 'Osoba', 'Za co', 'Kwota (zł)', 'Powstało', 'Zwrot do'], [['Należność', 'Ala', 'Bilety', '80,00', '02.12.2026', '15.12.2026']], 'Arkusze „Grupy” zawierają płatności, bilans uczestników i wyliczenie, kto komu ile.') },
    xh: { title: 'Nawyki: eksport', sub: 'Nawyki i historia do .xlsx', ico: 'xlm', file: 'nawyki', btn: 'Eksportuj nawyki (.xlsx)', first: habFirst, sheets: habSheets,
      list: [['list', 'Nawyki', 'w'], ['hist', 'Historia', 'w']],
      icon: '<circle cx="12" cy="12" r="8"></circle><path d="m8.5 12 2.5 2.5 4.5-5"></path>',
      para: 'Plik .xlsx z nawykami (własnymi i z aktywności) i historią dzień po dniu. Plik powstaje na tym telefonie, nic nie jest wysyłane do internetu.',
      sample: ex('Historia', ['Data', 'Dzień', 'Woda 2 l', 'Czytanie'], [['01.12.2026', 'wtorek', '1', '0']], '1 = zrealizowany, 0 = porzucony, puste = niezaplanowany albo dziś jeszcze nieodhaczony.') },
    xg: { title: 'Cele: eksport', sub: 'Cele i kamienie milowe do .xlsx', ico: 'xtl', file: 'cele', btn: 'Eksportuj cele (.xlsx)', norange: true, sheets: goalSheets,
      list: [['goals', 'Cele', 'w'], ['ms', 'Kamienie', 'w'], ['steps', 'Kroki', 'w']],
      icon: '<circle cx="12" cy="12" r="8"></circle><circle cx="12" cy="12" r="3"></circle>',
      para: 'Plik .xlsx ze wszystkimi celami: aktywnymi, wstrzymanymi i zrealizowanymi. Plik powstaje na tym telefonie, nic nie jest wysyłane do internetu.',
      sample: ex('Cele', ['Cel', 'Obszar', 'Status', 'Termin', 'Postęp (%)', 'Tempo'], [['Półmaraton', 'Sport', 'Aktywny', '30.04.2027', '35', 'Na kursie']], 'Kamienie i kroki są w osobnych arkuszach.') }
  };
  const U = {};
  Object.keys(DEF).forEach((k) => { U[k] = { open: false, mode: 'first', m: null, off: {}, msg: '', err: false }; });
  const ymOf = (k) => k.slice(0, 7);
  const addM = (ym, d) => { const y = +ym.slice(0, 4), m = +ym.slice(5, 7) - 1 + d, n = new Date(y, m, 1); return n.getFullYear() + '-' + String(n.getMonth() + 1).padStart(2, '0'); };
  const mLabel = (ym) => MN[+ym.slice(5, 7) - 1] + ' ' + ym.slice(0, 4);
  function rangeOf(k) {
    if (DEF[k].norange) return { from: null };
    const st = U[k], T = C.todayKey(), first = DEF[k].first() || T, fm = ymOf(first), cm = ymOf(T);
    if (st.mode === 'first') return { from: first, first: true, fm, cm };
    let m = st.m || cm; if (m < fm) m = fm; if (m > cm) m = cm; st.m = m;
    return { from: m + '-01' < first ? first : m + '-01', first: false, fm, cm, m };
  }
  const plW = (n, kind) => n + ' ' + (kind === 'h' ? C.plural(n, 'wpis historii', 'wpisy historii', 'wpisów historii') : C.plural(n, 'wiersz', 'wiersze', 'wierszy'));
  const CHK = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12 5 5 9-10"></path></svg>';
  const SHEET = '<rect x="4" y="3.5" width="16" height="17" rx="2.5"></rect><path d="M4 9h16M4 14.5h16M10 3.5v17"></path>';
  function section(k) {
    const d = DEF[k], st = U[k], T = C.todayKey();
    let body = '';
    if (st.open) {
      const rg = rangeOf(k), sh = d.sheets(rg.from, T), sel = d.list.filter((x) => !st.off[x[0]]), none = !sel.length;
      body = `<div class="sgbody"><div class="sgpart">
        <div class="eyebrow">Eksport do Excela</div>
        <div class="para" style="line-height:1.45">${esc(d.para)}</div>
        ${d.norange ? '' : `<div class="seg small" role="radiogroup" aria-label="Zakres eksportu">${[['first', 'Od pierwszego wpisu'], ['month', 'Od wybranego miesiąca']].map(([v, l]) => `<button role="radio" aria-checked="${st.mode === v}" class="${st.mode === v ? 'on' : ''}" data-a="xlmode" data-k="${k}" data-v="${v}">${l}</button>`).join('')}</div>
        ${st.mode === 'month' ? `<div class="xlmon"><button class="iconbtn soft" data-a="xlmon" data-k="${k}" data-d="-1" aria-label="Poprzedni miesiąc"${rg.m <= rg.fm ? ' disabled' : ''}>${A.I.prev}</button><div class="xlmt">${esc(mLabel(rg.m))}</div><button class="iconbtn soft" data-a="xlmon" data-k="${k}" data-d="1" aria-label="Następny miesiąc"${rg.m >= rg.cm ? ' disabled' : ''}>${A.I.next}</button></div>` : ''}
        <div style="font-size:12px;color:var(--muted)">Zakres: od ${esc(dd(rg.from))}${rg.first ? ' (pierwszy wpis)' : ''} do dziś (${esc(dd(T))})</div>`}
        <div class="xlsheets"><div class="eyebrow">Arkusze w pliku</div>
          ${d.list.map(([id, label, kind]) => { const on = !st.off[id]; return `<button class="tbw" role="checkbox" aria-checked="${on}" data-a="xlsheet" data-k="${k}" data-s="${id}"><span class="bx cy${on ? ' on' : ''}" aria-hidden="true">${on ? CHK : ''}</span><span style="flex:1">${label}</span><span style="font-size:12px;color:var(--muted)">${esc(plW(sh[id].n, kind))}</span></button>`; }).join('')}</div>
        ${d.sample}
        <button class="bigbtn xlbtn ${d.ico}" data-a="xlexport" data-k="${k}" aria-disabled="${none}"${none ? ' disabled' : ''}>${A.svg(24, 1.8, SHEET)}<span class="two"><span>${d.btn}</span><span>Plik Excel zapisany na tym telefonie</span></span></button>
        ${none ? `<div class="okbox warn" role="status">${A.I.warn}<span>Zaznacz co najmniej jeden arkusz do eksportu.</span></div>` : st.msg ? `<div class="okbox${st.err ? ' warn' : ''}" role="status">${st.err ? A.I.warn : A.I.ok}<span>${esc(st.msg)}</span></div>` : ''}
      </div></div>`;
    }
    return `<section class="scard sgroup">
        <button class="sghead" data-a="xltog" data-k="${k}" aria-expanded="${st.open}"><span class="sgico ${d.ico}">${A.svg(22, 1.8, d.icon)}</span>
          <span class="sgtxt"><span>${d.title}</span><span>${d.sub}</span></span><span class="frot${st.open ? ' up' : ''}">${A.svg(20, 2, '<path d="m6 9 6 6 6-6"></path>')}</span></button>
        ${body}</section>`;
  }
  const settingsSections = () => (window.Fin ? section('xf') : '') + (window.Train ? section('xt') : '')
    + (window.Settle ? section('xs') : '') + (window.Habits ? section('xh') : '') + (window.Goals ? section('xg') : '');
  const actions = {
    xltog: (el) => { const st = U[el.dataset.k]; st.open = !st.open; st.msg = ''; A.render(); },
    xlmode: (el) => { const st = U[el.dataset.k]; st.mode = el.dataset.v; st.msg = ''; A.render(); },
    xlmon: (el) => { const k = el.dataset.k, st = U[k], rg = rangeOf(k); st.m = addM(rg.m, +el.dataset.d); st.msg = ''; A.render(); },
    xlsheet: (el) => { const st = U[el.dataset.k], s = el.dataset.s; st.off[s] = !st.off[s]; st.msg = ''; A.render(); },
    xlexport: async (el) => {
      const k = el.dataset.k, d = DEF[k], st = U[k], T = C.todayKey(), rg = rangeOf(k), sh = d.sheets(rg.from, T);
      const sel = d.list.filter((x) => !st.off[x[0]]); if (!sel.length) return;
      try {
        const blob = await build(sel.map((x) => sh[x[0]]));
        const name = d.file + '-' + (d.norange ? '' : rg.from + '_') + T + '.xlsx';
        A.downloadBlob(blob, name);
        st.msg = 'Zapisano plik ' + name + ' (' + sel.map((x) => x[1] + ': ' + sh[x[0]].n).join(', ') + ')'; st.err = false;
      } catch (e) { st.msg = 'Nie udało się utworzyć pliku: ' + (e && e.message ? e.message : e); st.err = true; }
      A.render();
    }
  };
  function reset() { Object.keys(U).forEach((k) => { U[k].msg = ''; }); }
  function init(app) { A = app; esc = A.esc; Object.assign(A.actions, actions); }
  window.XlsxExport = { open: (k) => { if (U[k]) U[k].open = true; if (window.SettingsUI) window.SettingsUI.setTab('dat'); }, init, build, finSheets, trSheets, settingsSections, reset };
})();
