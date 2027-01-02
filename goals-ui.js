/* MyLife – moduł Cele: ekrany (v56, makieta „MyLife – odświeżony design (v2)”: GoalsHome, GoalDetail, GoalEdit, GoalProgress).
   Trasy: #/goals (lista: Aktywne x/5 · Wstrzymane · Archiwum), #/goals/g/<id> (szczegóły i kamienie milowe, okno kamienia),
   #/goals/edit/new | #/goals/edit/<id> (Nowy / Edytuj cel), #/goals/progress (Postępy). Dolny pasek: Cele · Postępy (turkus #2FD8C2). */
(function () {
  'use strict';
  const C = window.Core, G = window.Goals;
  let A, esc;
  const R = () => A.render();
  const ic = (w, sw, body) => `<svg width="${w}" height="${w}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${body}</svg>`;
  const P = {
    icon: '<circle cx="12" cy="12" r="9"></circle><circle cx="12" cy="12" r="5"></circle><circle cx="12" cy="12" r="1.2"></circle>',
    trend: '<path d="M4 18 9 12l4 3 7-9"></path><path d="M15 6h5v5"></path>',
    pen: '<path d="M4 20h4L19 9a2.8 2.8 0 0 0-4-4L4 16v4Z"></path><path d="m13.5 6.5 4 4"></path>',
    plus: '<path d="M12 5v14M5 12h14"></path>',
    x: '<path d="M6 6l12 12M18 6 6 18"></path>',
    trash: '<path d="M4 7h16"></path><path d="M10 11v6M14 11v6"></path><path d="M6 7l1 12a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2l1-12"></path><path d="M9 7V4h6v3"></path>',
    hab: '<path d="M17 2l3 3-3 3"></path><path d="M4 11V9a4 4 0 0 1 4-4h12"></path><path d="M7 22l-3-3 3-3"></path><path d="M20 13v2a4 4 0 0 1-4 4H4"></path><path d="m9.5 12 2 2 3.5-3.5"></path>',
    chev: '<path d="m9 6 6 6-6 6"></path>'
  };
  const CHECK = (c) => `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="${c || '#07182C'}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12 5 5 9-10"></path></svg>`;
  const navItems = [['home', '#/goals', 'Cele', P.icon], ['progress', '#/goals/progress', 'Postępy', P.trend]];
  const U = { keep: false, tab: 'act', msg: '', warn: false, undo: null, per: '30', open: {}, sh: null, dlg: null, f: null, del: false };
  const nf = (n) => String(Math.round(n * 100) / 100).replace('.', ',');
  // v68 (N6): przy niespełnionym progu wartość „teraz” jest zaokrąglana w stronę „niespełnione” (w dół przy zakresie rosnącym,
  // w górę przy malejącym), więc np. 999,96 przy progu 1000 pokazuje się jako 999,96, a 999,996 jako 999,99, nigdy 1000
  // v99 (Cele 2): do dwóch miejsc; 1e-6 to tolerancja na szum zmiennoprzecinkowy (1e-9 przy ×100 gubiła grosz od ok. 262 tys.)
  // v92 (Cele 1): przy równych „od” i „do” kierunek bierze się z `dir` miernika (w oknie kamienia, bez zapisanego `dir`, z położenia wartości względem progu)
  const nfm = (v, from, to, dir) => {
    if (v == null || !isFinite(from) || !isFinite(to)) return nf(v);
    const d = from === to ? (dir === -1 || dir === 1 ? dir : (v > to ? -1 : 1)) : (to > from ? 1 : -1);
    if (G.meterP({ from, to, cur: v, dir: d }) >= 1) return nf(v);
    return String(d > 0 ? Math.floor(v * 100 + 1e-6) / 100 : Math.ceil(v * 100 - 1e-6) / 100).replace('.', ',');
  };
  // v67 (CE1): ścisły zapis liczb w polach miernika
  const BADNUM = (label) => 'Pole „' + label + '”: nieprawidłowa liczba. Wpisz np. 1000, 2,5 albo 89,75 – bez minusa, przecinek lub kropka i najwyżej dwie cyfry po niej.';
  const numStr = (v) => String(Math.round(v * 100) / 100).replace('.', ',');   // wartość z modułu wstawiana do pola „Od”
  const blank = (v) => String(v == null ? '' : v).replace(/\s/g, '') === '';
  const dmy = (k) => C.dmy(k);
  const flash = (msg, warn, undo) => { U.msg = msg; U.warn = !!warn; U.undo = undo || null; };
  const msgBox = (undoAct) => (U.msg ? `<div class="gmsg${U.warn ? ' warn' : ''}" role="status"><span style="flex:1;min-width:0">${esc(U.msg)}</span>${U.undo && !U.warn ? `<button class="gundo" data-a="${undoAct}" aria-label="Cofnij">Cofnij</button>` : ''}</div>` : '');
  const tempoPill = (t, label) => `<span class="gpill" style="background:${t.b};color:${t.c}">${esc(label || t.t)}</span>`;
  const bar = (pct, color, h) => `<span class="gbar"${h ? ` style="height:${h}px"` : ''} aria-hidden="true"><span style="width:${pct}%;background:${color}"></span></span>`;

  // ---------- Lista ----------
  function viewHome() {
    G.refresh();
    const nAct = G.nActive(), st = U.tab === 'act' ? 'active' : U.tab === 'pause' ? 'paused' : 'done';
    const tab = (k, l) => `<button role="tab" aria-selected="${U.tab === k}" class="${U.tab === k ? 'on' : ''}" data-a="gtab" data-v="${k}">${l}</button>`;
    const rows = G.byStatus(st).map((g) => {
      const t = G.tempo(g), nx = G.nextMs(g), p = G.pct(G.gP(g)), dn = g.ms.filter((m) => G.msDone(m)).length;
      const sub = (g.area ? g.area + ' · ' : '') + (g.due ? 'do ' + dmy(g.due) : 'bez terminu') + ' · ' + dn + ' z ' + g.ms.length + ' kamieni';
      const next = st === 'active' ? (nx ? 'Następny: ' + nx.name + (nx.due ? ' · ' + dmy(nx.due) : '') : (g.ms.length ? 'Wszystkie kamienie zaliczone' : 'Dodaj kamienie milowe')) : '';
      return `<div class="gcard"><a class="gcmain" href="#/goals/g/${g.id}" aria-label="${esc('Otwórz cel: ' + g.name)}" style="border-left-color:${g.color}">
          <span class="gch"><span class="gctx"><span class="gname">${esc(g.name)}</span><span class="gsub">${esc(sub)}</span></span><span class="gpct" style="color:${g.color}">${p}%</span></span>
          ${bar(p, g.color)}
          <span class="gfoot">${tempoPill(t, st === 'done' ? 'Zrealizowany ' + (g.doneAt ? dmy(g.doneAt) : '') : '')}<span class="gnext">${esc(st === 'active' && g.ms.length && (U.mc && U.mc[g.id]) ? '' : next)}</span></span></a>
        ${st === 'active' && g.ms.length ? '<div class="gmsw" style="border-left-color:' + g.color + '"><button class="gmshead" data-a="gmcol" data-id="' + g.id + '" aria-expanded="' + !!(U.mc && U.mc[g.id]) + '"><span>Kamienie milowe · ' + dn + ' z ' + g.ms.length + '</span><span class="gmchev' + (U.mc && U.mc[g.id] ? ' up' : '') + '">' + ic(20, 2, '<path d="m6 9 6 6 6-6"></path>') + '</span></button>' + (U.mc && U.mc[g.id] ? '<div class="gmsl">' + g.ms.map((m) => { const d = G.msDone(m), isn = !d && nx && nx.id === m.id; return '<span class="gmi' + (d ? ' d' : isn ? ' n' : '') + '"><i style="' + (d ? 'background:' + g.color + ';border-color:' + g.color : isn ? 'border-color:' + g.color : '') + '">' + (d ? CHECK() : '') + '</i><span class="gmin">' + esc(m.name) + '</span>' + (m.due && !d ? '<span class="gmid">' + dmy(m.due) + '</span>' : '') + '</span>'; }).join('') + '</div>' : '') + '</div>' : ''}
        ${st !== 'active' ? `<button class="gact" data-a="gresume" data-id="${g.id}">${st === 'paused' ? 'Wznów cel' : 'Przywróć do aktywnych'}</button>` : ''}</div>`;
    }).join('');
    const empty = U.tab === 'act' ? 'Nie masz aktywnych celów. Dodaj pierwszy przyciskiem „Dodaj cel”.' : U.tab === 'pause' ? 'Żaden cel nie jest wstrzymany.' : 'Archiwum jest puste. Zrealizowane cele pojawią się tu z historią.';
    return `<main class="screen"><div class="topbar">${A.navBtns()}<h1>Cele</h1>${A.gearLink('margin-left:auto')}</div>
      <div class="dscroll glist" data-scroll="goals">
        ${msgBox('gundo')}
        <div class="gseg" role="tablist" aria-label="Status celów">${tab('act', 'Aktywne ' + nAct + '/5')}${tab('pause', 'Wstrzymane ' + G.byStatus('paused').length)}${tab('arch', 'Archiwum ' + G.byStatus('done').length)}</div>
        ${U.tab === 'act' ? `<div class="glimit"><span>Aktywne cele · ${nAct} z 5</span><span class="glsegs" aria-hidden="true">${[0, 1, 2, 3, 4].map((i) => `<i${i < nAct ? ' class="on"' : ''}></i>`).join('')}</span></div>` : ''}
        ${nAct < G.LIMIT ? `<a class="gadd" href="#/goals/edit/new">${ic(20, 2.4, P.plus)}<span>Dodaj cel</span></a>` : `<button class="gadd full" data-a="gfull" aria-disabled="true">Dodaj cel (limit 5 aktywnych)</button>`}
        ${rows || `<div class="gempty">${empty}</div>`}
      </div></main>`;
  }

  // ---------- Szczegóły ----------
  // v96 (Trening 1): miernik „z modułu”, którego wartość pochodzi (także) z danych Polar
  const polMs = (m) => !!(window.TrainRec && m.meter && m.meter.type === 'link' && !m.meter.detached && window.TrainRec.polarLink(m.meter.link));
  function meterText(m) {
    const t = m.meter; if (!t) return '';
    const u = t.unit ? ' ' + t.unit : '';
    return 'z ' + nf(t.from) + ' do ' + nf(t.to) + u + ' · teraz ' + nfm(t.cur, t.from, t.to, t.dir) + u + (t.type === 'link' ? ' · ' + (t.detached ? 'odpięty (ostatnia wartość)' : G.elLabel(t.link)) : '');
  }
  function viewDetail(id) {
    G.refresh();
    const g = G.get(id);
    if (!g) return `<main class="screen"><div class="topbar">${A.navBtns()}<h1>Cel</h1>${A.gearLink('margin-left:auto')}</div><div class="dscroll"><div class="gempty">Nie znaleziono celu. <a href="#/goals" style="color:var(--teal)">Wróć do listy</a></div></div></main>`;
    const t = G.tempo(g), p = G.pct(G.gP(g)), dn = g.ms.filter((m) => G.msDone(m)).length;
    const H = window.Habits, hb = g.hab && H ? H.get(g.hab) : null;
    const ms = g.ms.map((m, i) => {
      const d = G.msDone(m), pr = G.pct(G.msP(m)), auto = !!m.meter, mt = meterText(m), open = !!U.open[m.id];
      const sub = d && m.doneAt ? 'Zaliczony ' + dmy(m.doneAt) : m.due ? 'Termin ' + dmy(m.due) : 'Bez terminu';
      const steps = m.steps || [];
      const grip = g.ms.length > 1 ? `<button class="gmsgrip" data-msgrip="${m.id}" aria-label="${esc('Zmień kolejność: ' + m.name + ' (' + (i + 1) + ' z ' + g.ms.length + ')')}" aria-describedby="gmsgrip-help">${A.I.grip}</button>` : '';
      return `<div class="gms${d ? ' done' : ''}" data-ms="${m.id}"><div class="gmsrow">${grip}
          <button class="gmschk" role="checkbox" aria-checked="${d}" aria-disabled="${auto && !d}" data-a="gmstog" data-id="${m.id}" aria-label="${esc((d ? 'Cofnij zaliczenie: ' : 'Zalicz kamień: ') + m.name)}">
            <span class="gbox" style="border-color:${auto ? 'var(--line-2)' : g.color};background:${d ? g.color : 'transparent'}">${d ? CHECK() : ''}</span>
            <span class="gmstx"><span class="gmsn">${esc(m.name)}</span><span class="gmss">${esc(sub)}</span>${mt ? `<span class="gmsm">${esc(mt)}</span>` : ''}${polMs(m) ? `<span class="gmsm">${window.TrainRec.POL_NOTE}</span>` : ''}</span></button>
          <button class="gmsed" data-a="gmsedit" data-id="${m.id}" aria-label="${esc('Edytuj kamień: ' + m.name)}">${ic(20, 1.8, P.pen)}</button></div>
        ${mt ? `<div style="padding:0 14px 10px">${bar(pr, g.color, 6)}</div>` : ''}
        ${steps.length ? `<div class="gsteps"><button class="gstx" data-a="gmsopen" data-id="${m.id}" aria-expanded="${open}">Kroki: ${steps.filter((s) => s.done).length} z ${steps.length} · ${open ? 'zwiń' : 'rozwiń'}</button>
          ${open ? steps.map((s) => `<button class="gstep" role="checkbox" aria-checked="${s.done}" data-a="gsteptog" data-m="${m.id}" data-id="${s.id}"><span class="gbox sm" style="border-color:${g.color};background:${s.done ? g.color : 'transparent'}">${s.done ? CHECK() : ''}</span><span style="${s.done ? 'text-decoration:line-through;color:var(--muted)' : ''}">${esc(s.name)}</span></button>`).join('') : ''}</div>` : ''}</div>`;
    }).join('');
    return `<main class="screen" style="position:relative"><div class="topbar">${A.navBtns()}<h1>Cel</h1>${A.gearLink('margin-left:auto')}</div>
      <div class="dscroll glist" data-scroll="goal-${g.id}">
        ${msgBox('gmsundo')}
        <div class="ghead" style="border-left-color:${g.color}">
          <div class="gch"><div class="gctx"><div class="gname big">${esc(g.name)}</div><div class="gsub">${esc((g.area ? g.area + ' · ' : '') + (g.due ? 'termin ' + dmy(g.due) : 'bez terminu') + (g.status === 'paused' ? ' · wstrzymany' : g.status === 'done' ? ' · zrealizowany ' + (g.doneAt ? dmy(g.doneAt) : '') : ''))}</div></div><div class="gpct big" style="color:${g.color}">${p}%</div></div>
          ${bar(p, g.color)}
          <div class="gfoot">${tempoPill(t)}<span class="gnext">Zaliczone kamienie: ${dn} z ${g.ms.length}</span></div>
          <div class="gwhy"><div class="eyebrow">Po co mi to</div><div>${esc(g.why || 'Nie wpisano.')}</div></div></div>
        ${G.askFinish(g) ? `<div class="gask" role="alert"><div>Wszystkie kamienie zaliczone. Zrealizować cel?</div><div style="display:flex;gap:8px"><button class="gfin" data-a="gfinish">Zrealizuj cel</button><button class="btn-cancel small" style="flex:1" data-a="gnotyet">Jeszcze nie</button></div></div>` : ''}
        <div class="eyebrow" style="margin-top:2px">Kamienie milowe</div>
        ${g.ms.length > 1 ? '<span id="gmsgrip-help" class="sr-only">Przeciągnij albo użyj strzałek w górę i w dół, aby przenieść kamień.</span>' : ''}
        ${ms || '<div class="gempty">Ten cel nie ma jeszcze kamieni milowych. Dodaj pierwszy poniżej.</div>'}
        <button class="gaddms" data-a="gmsnew">${ic(18, 2.4, P.plus)}<span>Dodaj kamień milowy</span></button>
        ${hb ? `<a class="ghab" href="#/habits/progress"><span class="ico">${ic(20, 1.8, P.hab)}</span><span style="flex:1;min-width:0;display:flex;flex-direction:column;gap:2px"><span class="eyebrow" style="color:var(--lime)">Nawyk wspierający</span><span style="font-size:15px;font-weight:600">${esc(hb.name)}</span><span style="font-size:12px;color:var(--muted)">seria ${H.streak(hb)} dni · realizacja ${H.goalPct(hb)}% (${H.per30(hb)})</span></span><span style="color:var(--muted);display:flex">${ic(18, 2, P.chev)}</span></a>` : ''}
        <button class="thsw gsync" role="switch" aria-checked="${!!g.sync}" data-a="gsync"><span style="flex:1;min-width:0;display:flex;flex-direction:column;gap:2px"><span style="font-size:15px;font-weight:600">Synchronizuj w planie dnia</span><span style="font-size:12px;line-height:1.35;color:var(--muted)">${g.sync ? 'Kroki i terminy kamieni są w widoku Dzień jako jeden wiersz „Cele”.' : 'Wyłączone – kamienie nie pojawiają się w planie dnia.'}</span></span><span class="sw${g.sync ? ' on' : ''}" aria-hidden="true"><span></span></span></button>
        <div style="flex:none;display:flex;gap:8px">${g.status === 'active' ? '<button class="gbtn" data-a="gpause">Wstrzymaj cel</button><button class="gbtn ok" data-a="gfinish">Zrealizuj cel</button>' : `<button class="gbtn main" data-a="gresume" data-id="${g.id}">${g.status === 'paused' ? 'Wznów cel' : 'Przywróć do aktywnych'}</button>`}</div>
        <a class="gbtn edit" href="#/goals/edit/${g.id}">Edytuj cel</a>
      </div>${U.sh && U.sh.gid === g.id ? sheetView(g) : ''}${dlgView(g)}</main>`;
  }

  // ---------- Okna potwierdzeń (v67: CE3a, CE6, CE6a, CE7) ----------
  function dlgView(g) {
    const q = U.dlg; if (!q || !g || q.gid !== g.id) return '';
    let title, text, note = '', ok, cls;
    if (q.type === 'undo') {
      const m = g.ms.find((x) => x.id === q.mid); if (!m || !m.meter) return '';
      const t = m.meter, u = t.unit ? ' ' + t.unit : '', met = G.meterP(t) >= 1;
      title = 'Cofnąć zaliczenie?';
      text = 'Kamień „' + m.name + '”: z ' + nf(t.from) + ' do ' + nf(t.to) + u + ', teraz ' + nfm(t.cur, t.from, t.to, t.dir) + u + '.' + (met ? '' : ' Wartość nie spełnia już progu – kamień wróci do niezaliczonych.');
      if (met) note = 'Wartość nadal spełnia próg – kamień zaliczy się ponownie od razu.';
      ok = 'Cofnij zaliczenie'; cls = 'primary gteal';
    } else if (q.type === 'finish') {
      title = 'Zrealizować cel?';
      text = 'Niezaliczone kamienie: ' + g.ms.filter((m) => !G.msDone(m)).length + ' z ' + g.ms.length + '. Cel trafi do archiwum, a kamienie zostaną niezaliczone.';
      ok = 'Zrealizuj cel'; cls = 'gfin';
    } else {
      title = 'Usunąć kroki?';
      text = 'Kamień „' + q.name + '” będzie liczony z miernika. Po zapisie znikną jego kroki: ' + q.n + ' (odhaczone: ' + q.done + ').';
      ok = 'Usuń kroki i zapisz'; cls = 'hdelok';
    }
    return `<div class="modal-wrap center"><div class="modal gdlg" role="alertdialog" aria-modal="true" aria-label="${title}"><h2>${title}</h2><div class="gtxt">${esc(text)}</div>${note ? `<div class="gnote2">${note}</div>` : ''}
      <div class="gbtns"><button class="btn-cancel small" data-a="goalcfmno">Anuluj</button><button class="${cls}" data-a="goalcfmok">${ok}</button></div></div></div>`;
  }

  // ---------- Okno kamienia ----------
  function openSheet(g, m) {
    const t = m && m.meter, l = t && t.link;
    U.sh = { gid: g.id, id: m ? m.id : 0, name: m ? m.name : '', due: m ? m.due || '' : '', mt: !t ? 'manual' : t.type, src: l ? l.src : 'weight', ref: l ? l.ref : '', param: l ? l.param || '' : '',
      from: t ? String(t.from).replace('.', ',') : '', to: t ? String(t.to).replace('.', ',') : '', cur: t ? String(t.cur).replace('.', ',') : '', unit: t ? t.unit || '' : '',
      was: t ? { from: t.from, to: t.to, cur: t.cur } : null,
      steps: m ? (m.steps || []).map((s) => Object.assign({}, s)) : [], ns: '', err: '' };
    if (!m) U.sh.unit = '';
  }
  function linkVal(sh) { const v = G.readLink({ src: sh.src, ref: sh.ref, param: sh.param }); return v; }
  function sheetView(g) {
    const sh = U.sh, seg = (v, l) => `<button role="radio" aria-checked="${sh.mt === v}" class="${sh.mt === v ? 'on' : ''}" data-a="gmtype" data-v="${v}">${l}</button>`;
    const note = sh.mt === 'manual' ? 'Zaliczasz kamień sam – odhaczeniem w wierszu.' : sh.mt === 'number' ? 'Wpisujesz wartość „obecnie” – postęp liczy się z przedziału od–do.' : 'Wartość „obecnie” czytana jest z wybranego modułu, bez kopiowania. Po odpięciu (usunięciu źródła) zostaje ostatnia wartość.';
    const els = sh.mt === 'link' && G.needsRef(sh.src) ? G.elements(sh.src) : [];
    const lv = sh.mt === 'link' ? linkVal(sh) : null;
    const fld = (id, label, val, key, extra) => `<div class="gfld"><label for="${id}" class="eyebrow">${label}</label><input id="${id}" class="finput" type="text" ${extra || ''} value="${esc(val)}" data-in="${key}"></div>`;
    return `<div class="sheet-wrap"><button class="sheet-scrim" data-a="gshclose" aria-label="Zamknij okno kamienia"></button>
      <div class="sheet gsheet" role="dialog" aria-modal="true" aria-label="${sh.id ? 'Edytuj kamień milowy' : 'Nowy kamień milowy'}">
        <div style="display:flex;align-items:center"><h2 style="flex:1">${sh.id ? 'Edytuj kamień milowy' : 'Nowy kamień milowy'}</h2><button class="iconbtn soft" data-a="gshclose" aria-label="Zamknij">${ic(20, 2, P.x)}</button></div>
        ${fld('gm-name', 'Nazwa kamienia', sh.name, 'goal-msname', 'maxlength="60" placeholder="np. 88 kg"')}
        <div class="gfld"><div class="eyebrow">Termin (opcjonalny)</div><div style="display:flex;gap:8px">${sh.due ? A.dateBtn(sh.due, 'gmsdue', '', 'Termin kamienia') + `<button class="btn-cancel small" data-a="gmsdueclr" aria-label="Usuń termin">${ic(18, 2, P.x)}</button>` : '<button class="btn2" style="flex:1" data-a="gmsdue">Ustaw termin</button>'}</div></div>
        <div class="gfld" role="radiogroup" aria-label="Miernik"><div class="eyebrow">Miernik postępu</div><div class="gseg">${seg('manual', 'Ręczny')}${seg('number', 'Liczbowy')}${seg('link', 'Z modułu')}</div><div class="gnote">${note}</div></div>
        ${sh.mt === 'link' ? `<div class="gfld"><label for="gm-src" class="eyebrow">Źródło z innego modułu</label><select id="gm-src" class="finput gselect" data-in="goal-mssrc">${Object.keys(G.SRC).map((k) => `<option value="${k}"${sh.src === k ? ' selected' : ''}>${esc(G.SRC[k])}</option>`).join('')}</select></div>
          ${G.needsRef(sh.src) ? `<div class="gfld"><label for="gm-ref" class="eyebrow">Element</label>${els.length ? `<select id="gm-ref" class="finput gselect" data-in="goal-msref"><option value="">Wybierz…</option>${els.map((e) => `<option value="${esc(e.ref + '|' + (e.param || ''))}"${sh.ref === e.ref && (sh.param || '') === (e.param || '') ? ' selected' : ''}>${esc(e.label)}</option>`).join('')}</select>` : '<div class="gnote">W tym module nie ma jeszcze danych do wyboru.</div>'}</div>` : ''}` : ''}
        ${sh.mt !== 'manual' ? `<div class="ggrid">${fld('gm-from', 'Od', sh.from, 'goal-msfrom', 'inputmode="decimal"')}${fld('gm-to', 'Do', sh.to, 'goal-msto', 'inputmode="decimal"')}
          ${sh.mt === 'number' ? fld('gm-cur', 'Obecnie', sh.cur, 'goal-mscur', 'inputmode="decimal"') : `<div class="gfld"><div class="eyebrow">Obecnie</div><div class="gro" id="gm-curro">${lv == null ? '—' : nfm(lv, parseFloat(String(sh.from).replace(',', '.')), parseFloat(String(sh.to).replace(',', '.')))}</div></div>`}
          ${fld('gm-unit', 'Jednostka', sh.unit, 'goal-msunit', 'maxlength="8" placeholder="kg"')}</div>` : ''}
        ${sh.mt === 'manual' ? `<div class="gfld"><div class="eyebrow">Kroki (opcjonalne)</div>
          ${sh.steps.map((s) => `<div class="gfstep"><span style="flex:1;min-width:0">${esc(s.name)}</span><button class="iconbtn" style="color:var(--danger)" data-a="gstepdel" data-id="${s.id}" aria-label="${esc('Usuń krok: ' + s.name)}">${ic(18, 2, P.x)}</button></div>`).join('')}
          <div style="display:flex;gap:8px"><input id="gm-step" class="finput" type="text" maxlength="60" placeholder="Nowy krok" aria-label="Nowy krok" value="${esc(sh.ns)}" data-in="goal-msstep" data-key="goal-msstep"><button class="btn2" style="color:var(--teal);flex:none" data-a="gstepadd">Dodaj krok</button></div>
          <div class="gnote">Kroki pojawiają się jako podzadania wiersza „Cele” w Planie dnia (gdy synchronizacja jest włączona).</div></div>` : ''}
        ${sh.err ? `<div role="alert" style="font-size:13px;color:var(--danger)">${esc(sh.err)}</div>` : ''}
        <div style="display:flex;gap:10px">${sh.id ? `<button class="gdelms" data-a="gmsdel" aria-label="Usuń kamień milowy">${ic(20, 2, P.trash)}</button>` : ''}<button class="primary gteal" data-a="gmssave">${sh.id ? 'Zapisz kamień' : 'Dodaj kamień'}</button></div>
      </div></div>`;
  }

  // ---------- Formularz celu ----------
  function openForm(arg) {
    const g = arg && arg !== 'new' ? G.get(arg) : null;
    U.f = { arg: arg || 'new', id: g ? g.id : 0, name: g ? g.name : '', why: g ? g.why : '', hasDue: g ? !!g.due : true, due: g && g.due ? g.due : C.addDays(C.todayKey(), 90), area: g ? g.area : '', color: g ? g.color : freeCols()[0][0],
      status: g ? g.status : 'active', hab: g ? g.hab || '' : '', err: '', del: false, missing: arg && arg !== 'new' && !g };
  }
  // v57 (makieta GoalEdit): nowy cel – tylko kolory, których nie używają inne cele (bez zrealizowanych); wszystkie zajęte – wszystkie
  function freeCols() {
    const used = G.all().filter((g) => g.status !== 'done').map((g) => g.color), fr = G.COLORS.filter(([c]) => used.indexOf(c) < 0);
    return fr.length ? fr : G.COLORS;
  }
  function viewForm(arg) {
    if (!U.f || U.f.arg !== (arg || 'new')) openForm(arg);
    const f = U.f, H = window.Habits;
    if (f.missing) return `<main class="screen"><div class="topbar">${A.navBtns()}<h1>Edytuj cel</h1></div><div class="dscroll"><div class="gempty">Nie znaleziono celu. <a href="#/goals" style="color:var(--teal)">Wróć do listy</a></div></div></main>`;
    const st = (v, l) => `<button role="radio" aria-checked="${f.status === v}" class="${f.status === v ? 'on' : ''}" data-a="gfstatus" data-v="${v}">${l}</button>`;
    const habs = H ? H.all() : [];
    return `<main class="screen" style="position:relative"><div class="topbar">${A.navBtns()}<h1>${f.id ? 'Edytuj cel' : 'Nowy cel'}</h1><span class="hdrbtns" style="margin-left:auto">${A.srchBtn()}</span></div>
      <div class="dscroll gform" data-scroll="goal-form">
        <div class="gfld"><label for="g-name" class="eyebrow">Nazwa celu</label><input id="g-name" class="finput" type="text" maxlength="60" placeholder="np. Zejść do 82 kg" value="${esc(f.name)}" data-in="goal-name" autocomplete="off"></div>
        <div class="gfld"><label for="g-why" class="eyebrow">Po co mi to</label><textarea id="g-why" class="finput gta" rows="3" maxlength="200" placeholder="Dlaczego ten cel jest dla Ciebie ważny?" data-in="goal-why">${esc(f.why)}</textarea></div>
        <div class="gfld"><div class="eyebrow">Termin</div>
          <button class="thsw" role="switch" aria-checked="${f.hasDue}" data-a="gfdue"><span style="flex:1;font-size:15px;font-weight:600">Cel ma termin</span><span class="sw${f.hasDue ? ' on' : ''}" aria-hidden="true"><span></span></span></button>
          ${f.hasDue ? A.dateBtn(f.due, 'gfduepick', '', 'Termin celu') : ''}</div>
        <div class="gfld" role="radiogroup" aria-label="Obszar"><div class="eyebrow">Obszar (etykieta)</div>
          <div class="gareas">${G.AREAS.map((a) => `<button role="radio" aria-checked="${f.area === a}" class="${f.area === a ? 'on' : ''}" data-a="gfarea" data-v="${a}">${a}</button>`).join('')}</div>
          <input class="finput" type="text" maxlength="20" placeholder="Własny obszar" aria-label="Własny obszar" value="${esc(G.AREAS.indexOf(f.area) >= 0 ? '' : f.area)}" data-in="goal-area"></div>
        <div class="gfld" role="radiogroup" aria-label="Kolor celu"><div class="eyebrow">Kolor</div>
          ${f.arg === 'new' && freeCols().length < G.COLORS.length ? `<div class="gcolnote">Wolne kolory: ${freeCols().length} z ${G.COLORS.length}</div>` : ''}
          <div class="hcols gcols">${(f.arg === 'new' ? freeCols() : G.COLORS).map(([c, l]) => `<button role="radio" aria-checked="${f.color === c}" aria-label="${l}" data-a="gfcol" data-v="${c}"><span style="background:${c};border-color:${f.color === c ? '#E8EEF5' : 'transparent'}">${f.color === c ? CHECK() : ''}</span></button>`).join('')}</div></div>
        <div class="gfld"><label for="g-hab" class="eyebrow">Nawyk wspierający (opcjonalnie)</label>
          ${habs.length ? `<select id="g-hab" class="finput gselect" data-in="goal-hab"><option value="">Brak</option>${habs.map((h) => `<option value="${esc(String(h.id))}"${String(f.hab) === String(h.id) ? ' selected' : ''}>${esc(h.name)}</option>`).join('')}</select>` : '<div class="gnote">Nie masz jeszcze nawyków – dodasz je w module Nawyki.</div>'}
          <div class="gnote">Seria i realizacja nawyku są widoczne na karcie celu.</div></div>
        <div class="gfld" role="radiogroup" aria-label="Status"><div class="eyebrow">Status</div><div class="gseg">${st('active', 'Aktywny')}${st('paused', 'Wstrzymany')}${st('done', 'Zrealizowany')}</div>
          <div class="gnote">Limit: 5 aktywnych celów naraz. Wstrzymane i zrealizowane nie liczą się do limitu.</div></div>
      </div>
      <div class="hfoot">
        ${f.err ? `<div role="alert" style="font-size:13px;line-height:1.4;color:var(--danger)">${esc(f.err)}</div>` : ''}
        <div style="display:flex;gap:10px"><button class="btn-cancel small" style="height:52px;padding:0 18px" data-a="navback">Anuluj</button><button class="primary gteal" data-a="gfsave">${f.id ? 'Zapisz zmiany' : 'Zapisz cel'}</button></div>
        ${f.id ? '<button class="hdel" data-a="gfdelask" aria-haspopup="dialog">Usuń cel</button>' : ''}
      </div>
      ${f.del ? `<div class="modal-wrap center"><div class="modal" role="alertdialog" aria-modal="true" aria-label="Usuń cel">
        <h2 style="margin:0;font-family:var(--display);font-size:20px;font-weight:600">Usunąć cel?</h2>
        <div style="font-size:14px;line-height:1.45;color:var(--text-2)">Cel „${esc(f.name.trim())}” zniknie razem z kamieniami milowymi. Na liście możesz to jeszcze cofnąć.</div>
        <div style="display:flex;gap:10px"><button class="btn-cancel small" style="flex:1;height:48px" data-a="gfdelno">Anuluj</button><button class="hdelok" data-a="gfdelyes">Usuń</button></div></div></div>` : ''}
      ${f.id ? dlgView(G.get(f.id)) : ''}
    </main>`;
  }

  // ---------- Postępy ----------
  function viewProgress() {
    G.refresh();
    const T = C.todayKey(), days = U.per === 'all' ? 0 : +U.per, a = days ? C.addDays(T, -(days - 1)) : '0000-00-00';
    const ps = G.periodStats(a, T), inP = (d) => d && d >= a && d <= T;
    const act = G.byStatus('active');
    const per = (v, l) => `<button aria-pressed="${U.per === v}" class="${U.per === v ? 'on' : ''}" data-a="gper" data-v="${v}">${l}</button>`;
    const rows = act.map((g) => {
      const t = G.tempo(g), nx = G.nextMs(g), dn = g.ms.filter((m) => G.msDone(m)).length, n = g.ms.filter((m) => m.done && inP(m.doneAt)).length, p = G.pct(G.gP(g));
      const tile = (k, v, c) => `<span class="gtile"><span>${k}</span><b style="color:${c || 'var(--text)'}">${esc(v)}</b></span>`;
      return `<a class="gprow" href="#/goals/g/${g.id}"><span class="gch"><span class="gdot" style="background:${g.color}"></span><span class="gname" style="flex:1;min-width:0">${esc(g.name)}</span><span class="gpct" style="color:${g.color}">${p}%</span></span>
        ${bar(p, g.color)}<span class="gsub">Zaliczone ${dn} z ${g.ms.length} kamieni${g.due ? ' · termin ' + dmy(g.due) : ''}</span>
        <span class="gtiles">${tile('Tempo', t.t.replace('Opóźniony o ', '−'), t.c)}${tile('W okresie', String(n))}${tile('Następny', nx && nx.due ? dmy(nx.due).slice(0, 5) : '—')}</span></a>`;
    }).join('');
    return `<main class="screen"><div class="topbar">${A.navBtns()}<h1>Cele · Postępy</h1>${A.gearLink('margin-left:auto')}</div>
      <div class="dscroll glist" data-scroll="goals-progress">
        <div class="gseg" role="group" aria-label="Okres">${per('7', '7 dni')}${per('30', '30 dni')}${per('all', 'Cały okres')}</div>
        <div class="gsum"><div class="eyebrow">Zaliczone kamienie · ${U.per === 'all' ? 'cały okres' : 'ostatnie ' + U.per + ' dni'}</div><div class="v">${ps.done}</div>
          <div class="gsub" style="font-size:13px">${ps.plan || ps.done ? 'Kamienie z terminem w okresie: ' + ps.plan + ' · zaliczone w okresie: ' + ps.done : 'Brak kamieni z terminem lub zaliczonych w tym okresie'}</div></div>
        <div class="eyebrow" style="margin-top:2px">Cele aktywne</div>
        ${rows || '<div class="gempty">Brak aktywnych celów.</div>'}
        <div class="gnote" style="padding:0 2px">Tempo liczy się z terminu i postępu: „na kursie” albo „opóźniony o N tyg.”, bez dodatkowych wpisów.</div>
      </div></main>`;
  }

  // ---------- Akcje ----------
  const curGoal = () => { const r = A.route(); return r.name === 'goals' && r.arg === 'g' ? G.get(r.arg2) : null; };
  function saveForm() {
    const f = U.f; if (!f) return;
    const r = G.upsert({ id: f.id, name: f.name, why: f.why, due: f.hasDue ? f.due : null, area: f.area, color: f.color, status: f.status, hab: f.hab || null });
    if (r.err) { f.err = r.err; R(); return; }
    U.f = null;
    U.keep = true;
    if (f.id) { flash('Zapisano zmiany w celu.'); A.actions.navback(); }
    else { flash('Dodano cel. Dodaj teraz kamienie milowe.'); A.replace('#/goals/g/' + r.goal.id); }
  }
  function finish(g) { G.setStatus(g.id, 'done'); flash('Cel zrealizowany – trafił do archiwum z historią.'); }
  // Zapis okna kamienia. sure – po potwierdzeniu usunięcia kroków (CE7)
  function saveMs(sure) {
    const sh = U.sh, g = sh && G.get(sh.gid); if (!g) return;
    const fail = (msg) => { sh.err = msg; R(); };
    let meter = null;
    if (sh.mt !== 'manual') {
      const val = {};
      for (const [k, label] of sh.mt === 'number' ? [['from', 'Od'], ['to', 'Do'], ['cur', 'Obecnie']] : [['from', 'Od'], ['to', 'Do']]) {
        // liczba zapisana wcześniej i nietknięta w polu zostaje bez zmian (także z większą liczbą miejsc po przecinku); ujemną trzeba poprawić
        const old = sh.was && sh.was[k];
        if (typeof old === 'number' && old >= 0 && sh[k] === String(old).replace('.', ',')) { val[k] = old; continue; }
        if (blank(sh[k])) { val[k] = k === 'cur' ? '' : NaN; continue; }
        const n = G.parseNum(sh[k]); if (n === null) return fail(BADNUM(label));
        val[k] = n;
      }
      meter = { type: sh.mt, from: val.from, to: val.to, cur: sh.mt === 'number' ? val.cur : null, unit: sh.unit, link: sh.mt === 'link' ? { src: sh.src, ref: sh.ref, param: sh.param } : null };
    }
    const steps = sh.steps.map((s) => ({ id: s.id || 0, name: s.name, done: s.done })), typed = (sh.ns || '').trim();
    if (!meter && typed) steps.push({ id: 0, name: typed, done: false });   // v67 (CE8)
    const e = { id: sh.id, name: sh.name, due: sh.due || null, meter, steps };
    const lost = meter ? steps.length + (typed ? 1 : 0) : 0;
    if (lost && !sure) {
      const c = G.msSave(g.id, Object.assign({ dry: true }, e)); if (c.err) return fail(c.err);
      sh.err = ''; U.dlg = { type: 'steps', gid: g.id, name: sh.name.trim().slice(0, 60), n: lost, done: steps.filter((s) => s.done).length }; R(); return;
    }
    const r = G.msSave(g.id, e);
    if (r.err) return fail(r.err);
    flash(sh.id ? 'Kamień zapisany.' : 'Dodano kamień milowy.'); U.sh = null;
    R();
  }

  const actions = {
    goalcfmno: () => { U.dlg = null; R(); },
    goalcfmok: () => {
      const q = U.dlg; if (!q) return; U.dlg = null;
      if (q.type === 'steps') { saveMs(true); return; }
      if (q.type === 'finish' && q.form) { saveForm(); return; }
      const g = G.get(q.gid);
      if (g && q.type === 'finish') finish(g);
      else if (g && q.type === 'undo') G.msUndo(g.id, q.mid);
      R();
    },
    gtab: (el) => { U.tab = el.dataset.v; U.msg = ''; U.undo = null; R(); },
    gmcol: (el) => { U.mc = U.mc || {}; U.mc[el.dataset.id] = !U.mc[el.dataset.id]; R(); },
    gfull: () => { flash(G.limitMsg(), true); R(); },
    gresume: (el) => { const g = G.get(el.dataset.id); if (!g) return; const r = G.setStatus(g.id, 'active'); if (r.err) flash(r.err, true); else { flash(curGoal() ? 'Cel jest znowu aktywny.' : 'Cel „' + g.name + '” jest znowu aktywny.'); if (!curGoal()) U.tab = 'act'; } R(); },
    gundo: () => { const u = U.undo; if (!u || !u.g) return; const g = G.restore(u); flash(g ? 'Cel „' + g.name + '” przywrócony razem z kamieniami.' + (g.status === 'paused' && u.g.status !== 'paused' ? ' Jest wstrzymany (limit 5 aktywnych).' : '') : ''); U.undo = null; R(); },
    gsync: () => { const g = curGoal(); if (g) { G.setSync(g.id, !g.sync); U.msg = ''; R(); } },
    gpause: () => { const g = curGoal(); if (g) { G.setStatus(g.id, 'paused'); flash('Cel wstrzymany – nie liczy się do limitu 5 aktywnych.'); R(); } },
    gfinish: () => {
      const g = curGoal(); if (!g) return;
      if (g.ms.some((m) => !G.msDone(m))) U.dlg = { type: 'finish', gid: g.id };   // v67 (CE6)
      else finish(g);
      R();
    },
    gnotyet: () => { const g = curGoal(); if (g) G.notYet(g.id); R(); },
    gmstog: (el) => {
      const g = curGoal(); if (!g) return; const m = g.ms.find((x) => x.id === +el.dataset.id); if (!m) return;
      if (m.meter) {
        if (m.done) { U.dlg = { type: 'undo', gid: g.id, mid: m.id }; U.msg = ''; }   // v67 (CE3a)
        else flash('Ten kamień liczy się sam z miernika. Zmień wartość w edycji (ołówek).', true);
        R(); return;
      }
      G.msToggle(g.id, m.id); U.msg = ''; R();
    },
    gmsopen: (el) => { U.open[el.dataset.id] = !U.open[el.dataset.id]; R(); },
    gsteptog: (el) => { const g = curGoal(); if (!g) return; G.stepToggle(g.id, el.dataset.m, el.dataset.id); U.msg = ''; R(); },
    gmsnew: () => { const g = curGoal(); if (!g) return; openSheet(g, null); U.msg = ''; R(); const f = document.getElementById('gm-name'); if (f) f.focus(); },
    gmsedit: (el) => { const g = curGoal(); if (!g) return; const m = g.ms.find((x) => x.id === +el.dataset.id); if (m) { openSheet(g, m); U.msg = ''; R(); } },
    gshclose: () => { U.sh = null; R(); },
    gmtype: (el) => { const sh = U.sh; sh.mt = el.dataset.v; sh.err = ''; if (sh.mt === 'link' && !sh.unit) sh.unit = G.srcUnit(sh.src); if (sh.mt === 'link' && !G.needsRef(sh.src) && sh.from === '') { const v = linkVal(sh); if (v != null) sh.from = numStr(v); } R(); },
    gmsdue: () => { const sh = U.sh; A.datePick({ value: sh.due || C.todayKey(), title: 'Termin kamienia', onPick: (k) => { sh.due = k; } }); },
    gmsdueclr: () => { U.sh.due = ''; R(); },
    gstepadd: () => { const sh = U.sh, n = (sh.ns || '').trim(); if (!n) return; sh.steps.push({ id: 0, tmp: Date.now() + sh.steps.length, name: n.slice(0, 60), done: false }); sh.ns = ''; R(); const f = document.getElementById('gm-step'); if (f) f.focus(); },
    gstepdel: (el) => { const sh = U.sh, id = el.dataset.id; sh.steps = sh.steps.filter((s) => String(s.id || s.tmp) !== id); R(); },
    gmssave: () => saveMs(false),
    gmsdel: () => { const sh = U.sh; const u = G.msRemove(sh.gid, sh.id); U.sh = null; flash('Kamień usunięty.', false, u ? { ms: u } : null); R(); },
    gmsundo: () => { const u = U.undo; if (u && u.ms) { G.msRestore(u.ms); flash('Przywrócono kamień „' + u.ms.m.name + '”.'); U.undo = null; R(); } },
    gper: (el) => { U.per = el.dataset.v; R(); },
    // formularz celu
    gfdue: () => { U.f.hasDue = !U.f.hasDue; R(); },
    gfduepick: () => { const f = U.f; A.datePick({ value: f.due, min: C.todayKey(), title: 'Termin celu', onPick: (k) => { f.due = k; } }); },
    gfarea: (el) => { U.f.area = U.f.area === el.dataset.v ? '' : el.dataset.v; R(); },
    gfcol: (el) => { U.f.color = el.dataset.v; R(); },
    gfstatus: (el) => { U.f.status = el.dataset.v; U.f.err = ''; R(); },
    gfsave: () => {
      const f = U.f; if (!f) return;
      // v67 (CE6a): zmiana statusu na „Zrealizowany” przy niezaliczonych kamieniach wymaga potwierdzenia
      const g = f.id ? G.get(f.id) : null;
      if (g && f.name.trim() && f.status === 'done' && g.status !== 'done' && g.ms.some((m) => !G.msDone(m))) { U.dlg = { type: 'finish', gid: g.id, form: true }; R(); return; }
      saveForm();
    },
    gfdelask: () => { U.f.del = true; R(); },
    gfdelno: () => { U.f.del = false; R(); },
    gfdelyes: () => { const f = U.f; const u = G.remove(f.id); U.f = null; U.tab = u && u.g.status === 'paused' ? 'pause' : u && u.g.status === 'done' ? 'arch' : 'act'; flash('Usunięto cel „' + (u ? u.g.name : '') + '”.', false, u); U.keep = true; A.go('#/goals'); }
  };

  function onInput(el, k) {
    const v = el.value, sh = U.sh, f = U.f;
    if (f && k === 'goal-name') { f.name = v.slice(0, 60); f.err = ''; return; }
    if (f && k === 'goal-why') { f.why = v.slice(0, 200); return; }
    if (f && k === 'goal-area') { f.area = v.slice(0, 20); document.querySelectorAll('.gareas button').forEach((b) => { b.classList.remove('on'); b.setAttribute('aria-checked', 'false'); }); return; }
    if (f && k === 'goal-hab') { f.hab = v; return; }
    if (!sh) return;
    if (k === 'goal-msname') sh.name = v.slice(0, 60);
    else if (k === 'goal-msfrom') sh.from = v;
    else if (k === 'goal-msto') sh.to = v;
    else if (k === 'goal-mscur') sh.cur = v;
    else if (k === 'goal-msunit') sh.unit = v.slice(0, 8);
    else if (k === 'goal-msstep') sh.ns = v;
    else if (k === 'goal-mssrc') { sh.src = v; sh.ref = ''; sh.param = ''; sh.unit = G.srcUnit(v); sh.from = ''; if (!G.needsRef(v)) { const x = linkVal(sh); if (x != null) sh.from = numStr(x); } R(); }
    else if (k === 'goal-msref') {
      const [ref, param] = v.split('|'); sh.ref = ref || ''; sh.param = param || '';
      const e = G.elements(sh.src).find((x) => x.ref === sh.ref && (x.param || '') === sh.param); if (e) sh.unit = e.unit;
      const x = linkVal(sh); if (x != null) sh.from = numStr(x);
      R();
    }
  }
  function onKey(e) {
    if (e.key === 'Enter' && e.target.dataset.key === 'goal-msstep') { actions.gstepadd(); return true; }
    return false;
  }
  function onEscape() {
    if (U.dlg) { U.dlg = null; return true; }
    if (U.f && U.f.del) { U.f.del = false; return true; }
    if (U.sh) { U.sh = null; return true; }
    return false;
  }
  function onRoute(r) {
    if (!(r.name === 'goals' && r.arg === 'edit')) U.f = null;
    U.sh = null; U.dlg = null;
    if (U.keep) U.keep = false; else { U.msg = ''; U.undo = null; U.warn = false; }
    if (r.name !== 'goals') { U.open = {}; U.tab = 'act'; }
  }

  // ---------- Kolejność kamieni: uchwyt (v67, CE9) ----------
  // v68 (N7): przy przeciąganiu do górnej lub dolnej krawędzi ekran przewija się sam. Pozycje liczone są w układzie z chwili
  // chwycenia uchwytu (przesunięcie przewinięcia dodaje się do ruchu wskaźnika), więc wysokości i środki kamieni nie zmieniają się.
  const EDGE = 56, MAXSTEP = 14;   // strefa przy krawędzi (px) i największy krok przewijania na klatkę (px)
  let dr = null;
  const focusGrip = (mid) => { const g = document.querySelector('[data-msgrip="' + mid + '"]'); if (g) g.focus(); };
  function onDown(e) {
    const h = e.target.closest && e.target.closest('[data-msgrip]'); if (!h || (e.pointerType === 'mouse' && e.button !== 0)) return;
    e.preventDefault(); e.stopPropagation();
    const me = h.closest('.gms'), list = Array.from(me.parentElement.querySelectorAll(':scope > .gms')), from = list.indexOf(me);
    const rects = list.map((x) => x.getBoundingClientRect());
    const gap = list.length > 1 ? rects[1].top - rects[0].bottom : 12;
    const sc = me.closest('.dscroll');
    dr = { gid: curGoal().id, mid: +h.dataset.msgrip, me, list, from, to: from, y0: e.clientY, cy: e.clientY, sc, sc0: sc ? sc.scrollTop : 0, max: sc ? Math.max(0, sc.scrollHeight - sc.clientHeight) : 0, raf: 0, mids: rects.map((r) => r.top + r.height / 2), h: rects[from].height, shift: rects[from].height + gap, top: rects[from].top };
    me.classList.add('lifting'); try { h.setPointerCapture(e.pointerId); } catch (err) {}
    list.forEach((x) => { if (x !== me) x.style.transition = 'transform .15s ease'; });
  }
  // Kamienie mają różne wysokości: nowa pozycja wynika z tego, których środki minęła krawędź przeciąganego
  function place() {
    const ds = dr.sc ? dr.sc.scrollTop - dr.sc0 : 0, dy = dr.cy + ds - dr.y0, top = dr.top + dy, bottom = top + dr.h;
    let to = dr.from;
    for (let i = dr.from + 1; i < dr.list.length; i++) if (bottom > dr.mids[i]) to = i;
    for (let i = dr.from - 1; i >= 0; i--) if (top < dr.mids[i]) to = i;
    dr.to = to;
    dr.me.style.transform = 'translateY(' + dy + 'px)';
    dr.list.forEach((x, i) => {
      if (x === dr.me) return;
      let ty = 0;
      if (i > dr.from && i <= to) ty = -dr.shift; else if (i < dr.from && i >= to) ty = dr.shift;
      x.style.transform = ty ? 'translateY(' + ty + 'px)' : '';
    });
  }
  function autoScroll() {
    if (!dr) return;
    dr.raf = 0;
    const sc = dr.sc; if (!sc) return;
    const r = sc.getBoundingClientRect();
    let step = 0;
    if (dr.cy < r.top + EDGE) step = -Math.min(1, (r.top + EDGE - dr.cy) / EDGE) * MAXSTEP;
    else if (dr.cy > r.bottom - EDGE) step = Math.min(1, (dr.cy - (r.bottom - EDGE)) / EDGE) * MAXSTEP;
    if (!step) return;
    const before = sc.scrollTop; sc.scrollTop = Math.max(0, Math.min(dr.max, before + step));   // zakres z chwili chwycenia (przesunięty kamień powiększa przewijaną treść)
    if (sc.scrollTop === before) return;
    place();
    dr.raf = requestAnimationFrame(autoScroll);
  }
  function onMove(e) {
    if (!dr) return;
    e.preventDefault();
    dr.cy = e.clientY; place();
    if (!dr.raf) dr.raf = requestAnimationFrame(autoScroll);
  }
  function onUp(e) {
    if (!dr) return; const d = dr; dr = null;
    if (d.raf) cancelAnimationFrame(d.raf);
    if (e.type !== 'pointercancel') G.msMove(d.gid, d.mid, d.to);
    R(); focusGrip(d.mid);
  }
  function onArrow(e) {
    const h = e.target.closest && e.target.closest('[data-msgrip]'); if (!h || (e.key !== 'ArrowUp' && e.key !== 'ArrowDown')) return;
    e.preventDefault();
    const g = curGoal(), mid = +h.dataset.msgrip; if (!g) return;
    G.msMove(g.id, mid, g.ms.findIndex((m) => m.id === mid) + (e.key === 'ArrowUp' ? -1 : 1)); R(); focusGrip(mid);
  }

  window.GoalsUI = {
    icon: P.icon, navItems,
    init(app) {
      A = app; esc = app.esc; Object.assign(app.actions, actions);
      document.addEventListener('pointerdown', onDown, true); document.addEventListener('pointermove', onMove, { passive: false });
      document.addEventListener('pointerup', onUp); document.addEventListener('pointercancel', onUp); document.addEventListener('keydown', onArrow);
    },
    view(r) { if (r.arg === 'progress') return viewProgress(); if (r.arg === 'edit') return viewForm(r.arg2); if (r.arg === 'g') return viewDetail(r.arg2); return viewHome(); },
    navKey(r) { return r.arg === 'edit' || r.arg === 'g' ? '' : r.arg === 'progress' ? 'progress' : 'home'; },
    onInput, onKey, onEscape, onRoute
  };
})();
