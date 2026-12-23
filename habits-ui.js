/* MyLife – moduł Nawyki: ekrany (v53, makieta v263–v269). Trasy: #/habits (Nawyki), #/habits/progress (Postępy nawyków),
   #/habits/edit/new | #/habits/edit/<id> (Nowy / Edytuj nawyk). Dolny pasek: Nawyki · Postępy (limonkowy akcent #D3EC55). */
(function () {
  'use strict';
  const C = window.Core, H = window.Habits;
  let A, esc;
  const R = () => A.render();
  const LIME = '#D3EC55';
  const ic = (w, sw, body, st) => `<svg width="${w}" height="${w}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"${st ? ' style="' + st + '"' : ''}>${body}</svg>`;
  const P = {
    cal: '<rect x="3.5" y="5" width="17" height="15" rx="3"></rect><path d="M8 3v4M16 3v4M3.5 10h17"></path><path d="m9 15 2 2 4-4"></path>',
    trend: '<path d="M4 18 9 12l4 3 7-9"></path><path d="M15 6h5v5"></path>',
    icon: '<path d="M17 2l3 3-3 3"></path><path d="M4 11V9a4 4 0 0 1 4-4h12"></path><path d="M7 22l-3-3 3-3"></path><path d="M20 13v2a4 4 0 0 1-4 4H4"></path><path d="m9.5 12 2 2 3.5-3.5"></path>'
  };
  const K = {
    check: (c) => `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="${c || '#07182C'}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12 5 5 9-10"></path></svg>`,
    pen: ic(20, 1.8, '<path d="M4 20h4L19 9a2.8 2.8 0 0 0-4-4L4 16v4Z"></path><path d="m13.5 6.5 4 4"></path>'),
    plus: ic(20, 2.4, '<path d="M12 5v14M5 12h14"></path>'),
    trash: ic(18, 1.8, '<path d="M4 7h16"></path><path d="M10 11v6M14 11v6"></path><path d="M6 7l1 12a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2l1-12"></path><path d="M9 7V4h6v3"></path>'),
    ok: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#52DB95" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex:none"><path d="m5 12 5 5 9-10"></path></svg>'
  };
  const COLS = [['#C8E26B', 'limonkowy'], ['#5BD0E8', 'błękitny'], ['#B9A2FF', 'fioletowy'], ['#7BE0A0', 'zielony'], ['#F2B94B', 'żółty'], ['#FF8F73', 'koralowy'], ['#FF9CC8', 'różowy'], ['#6FA8FF', 'niebieski'],
    ['#4FC3B8', 'morski'], ['#A5E86B', 'jasnozielony'], ['#E8D44D', 'cytrynowy'], ['#FFA24D', 'pomarańczowy'], ['#FF6F6F', 'czerwony'], ['#E58BE8', 'magenta'], ['#C792EA', 'lawendowy'], ['#8E9BFF', 'indygo'],
    ['#3FD6A8', 'miętowy'], ['#80CBC4', 'seledynowy'], ['#D2B48C', 'beżowy'], ['#E6B8A2', 'łososiowy'], ['#FF7A90', 'malinowy'], ['#9AD1F0', 'lodowy'], ['#CFD8DC', 'srebrny'], ['#9FA8DA', 'stalowy']];
  const WD = ['', 'PN', 'WT', 'ŚR', 'CZ', 'PT', 'SB', 'ND'];
  const WDL = ['', 'poniedziałek', 'wtorek', 'środa', 'czwartek', 'piątek', 'sobota', 'niedziela'];
  const U = { sel: null, msg: '', undo: null, per: 'm', f: null, q: null };
  const GOALERR = 'Cel: liczba większa od zera, najwyżej 100 000, do 2 miejsc po przecinku.';
  const QTYERR = 'Ilość: liczba większa od zera, najwyżej 100 000, do 2 miejsc po przecinku.';
  const pad2 = (n) => String(n).padStart(2, '0');
  // v72 (N26): pasek postępu i przycisk „+” nawyku z celem ilościowym (także w „Dziś”)
  const qtyBar = (h, k) => `<span class="hqbar" aria-hidden="true"><span style="width:${Math.min(100, Math.round(100 * H.amount(h, k) / h.goal))}%;background:${h.color}"></span></span>`;
  const plusBtn = (h, k) => `<button class="hqplus" data-a="hqopen" data-id="${h.id}" data-k="${k}" aria-haspopup="dialog" aria-label="Dopisz ilość: ${esc(h.name)}">${K.plus}</button>`;
  // Okno wpisu ilości (Nawyki i „Dziś”)
  function qtySheet() {
    const q = U.q; if (!q) return '';
    const h = H.get(q.id); if (!h || !h.goal) { U.q = null; return ''; }
    const am = H.amount(h, q.k), miss = Math.round((h.goal - am) * 100) / 100, list = H.entries(h, q.k), last = list.length ? list[list.length - 1] : null;
    const u = h.unit ? ' ' + h.unit : '', T = C.todayKey();
    return `<div class="sheet-wrap"><button class="sheet-scrim" data-a="hqclose" aria-label="Zamknij okno wpisu"></button>
      <div class="sheet hqsheet" role="dialog" aria-modal="true" aria-label="Dopisz ilość: ${esc(h.name)}">
        <div><h2>${esc(h.name)}</h2><div class="hqdate">${esc((q.k === T ? 'Dziś' : WDL[H.dow(q.k)].replace(/^./, (c) => c.toUpperCase())) + ', ' + C.dmy(q.k))}</div></div>
        <div class="hqsum" role="status"><b style="color:${h.color}">${esc(H.fmtQ(am))}</b><span>${esc('z ' + H.fmtQ(h.goal) + u + (miss > 0 ? ' · brakuje ' + H.fmtQ(miss) + u : ''))}</span></div>
        ${qtyBar(h, q.k)}
        <div class="hqrow"><div class="ffield"><label for="h-qty" class="eyebrow">${esc('Ilość' + (h.unit ? ' (' + h.unit + ')' : ''))}</label><input id="h-qty" class="finput${q.err ? ' bad' : ''}" type="text" inputmode="decimal" autocomplete="off" placeholder="np. 0,25" value="${esc(q.val)}" data-in="habit-qty"></div><button class="hqadd" data-a="hqadd">Dopisz</button></div>
        ${q.err ? `<div class="hferr" role="alert">${esc(q.err)}</div>` : ''}
        ${last !== null ? `<button class="hqbtn" data-a="hqlast">${esc('+' + H.fmtQ(last) + u + ' (jak ostatnio)')}</button><button class="hqbtn" data-a="hqundo">${esc('Cofnij ostatni wpis (' + H.fmtQ(last) + u + ')')}</button>` : ''}
        <button class="hqbtn" data-a="hqclose">Zamknij</button>
      </div></div>`;
  }
  const pl = C.plN;
  const editHref = (h) => (h.act ? '#/train/recur/' + h.act : '#/habits/edit/' + h.id);

  const navItems = [['home', '#/habits', 'Nawyki', P.cal], ['progress', '#/habits/progress', 'Postępy', P.trend]];
  const top = (title) => `<div class="topbar">${A.navBtns()}<h1>${esc(title)}</h1>${A.gearLink('margin-left:auto')}</div>`;

  // ---------- Nawyki ----------
  function viewHome() {
    const T = C.todayKey(), sel = U.sel || T, L = H.all();
    let days = '';
    for (let i = 6; i >= 0; i--) {
      const d = C.addDays(T, -i), on = d === sel, dw = H.dow(d);
      days += `<button class="hday${on ? ' on' : ''}" data-a="hbday" data-k="${d}" aria-pressed="${on}" aria-label="${esc(WDL[dw] + ', ' + C.dmy(d) + (d === T ? ' (dziś)' : ''))}"><span class="w">${WD[dw]}</span><span class="n">${C.parse(d).getDate()}</span></button>`;
    }
    const sch = L.filter((h) => H.sched(h, sel)), nDone = sch.filter((h) => H.isDone(h, sel)).length;
    // 7 dni – jak w makiecie: zrobione ÷ zaplanowane (także dziś)
    let ps = 0, pd = 0;
    for (let i = 0; i < 7; i++) { const d = C.addDays(T, -i); L.forEach((h) => { if (H.sched(h, d)) { ps++; if (H.isDone(h, d)) pd++; } }); }
    const rows = sch.map((h) => {
      const dn = H.isDone(h, sel), st = H.streak(h);
      const sub = (!dn && sel < T ? 'Porzucone · ' : '') + (h.goal ? H.qtyText(h, sel) + ' · ' : '') + (st > 0 ? 'Seria: ' + pl(st, 'dzień', 'dni', 'dni') : 'Bez serii') + ' · ' + H.daysLabel(h);
      const lab = h.name + (dn ? ': zrealizowane' : (sel < T ? ': porzucone' : ': do zrobienia')) + (h.goal ? ', ' + H.qtyText(h, sel) : '') + ', ' + (sel === T ? 'dziś' : C.dmy(sel));
      return `<div class="mwrap" data-id="${h.id}"><div class="mrev" aria-hidden="true">${K.trash}<span class="lbl">Usuń</span></div>
        <div class="mcard hrow${dn ? ' done' : ''}" data-mswipe="habit">
          <button class="hchk" role="checkbox" aria-checked="${dn}" data-a="hbtog" data-id="${h.id}" aria-label="${esc(lab)}">
            <span class="hbox" style="border-color:${h.color};background:${dn ? h.color : 'transparent'}">${dn ? K.check() : ''}</span>
            <span class="htx"><span class="n">${esc(h.name)}</span>${h.goal ? qtyBar(h, sel) : ''}<span class="s">${esc(sub)}</span></span></button>
          ${h.goal ? plusBtn(h, sel) : ''}<a class="hpen" href="${editHref(h)}" aria-label="Edytuj nawyk: ${esc(h.name)}">${K.pen}</a></div></div>`;
    }).join('');
    const msg = U.msg ? `<div class="hmsg" role="status">${K.ok}<span style="flex:1;min-width:0">${esc(U.msg)}</span>${U.undo ? `<button class="pillbtn" style="margin:-12px -8px -12px 0" data-a="hbundo" aria-label="Cofnij usunięcie nawyku"><span class="pill">${A.I.undo}<span>Cofnij</span></span></button>` : ''}</div>` : '';
    return `<main class="screen" style="position:relative">${top('Nawyki')}
      <div class="dscroll hscroll" data-scroll="habits">${msg}
        <div class="hdays" role="group" aria-label="Wybór dnia">${days}</div>
        <div class="htiles"><div><div class="eyebrow">${sel === T ? 'Dziś' : C.dmy(sel).slice(0, 5)}</div><div class="v" style="color:${LIME}">${nDone} z ${sch.length}</div></div>
          <div><div class="eyebrow">Ostatnie 7 dni</div><div class="v">${ps ? Math.round(100 * pd / ps) + '%' : '—'}</div></div></div>
        ${window.TrainRec ? window.TrainRec.polNote(window.TrainRec.polarHabits()) : ''}
        <a class="hadd" href="#/habits/edit/new">${K.plus}Dodaj nawyk</a>
        <div class="eyebrow" style="margin-top:2px">${sel === T ? 'Nawyki na dziś' : 'Nawyki · ' + esc(WDL[H.dow(sel)]) + ' ' + C.dmy(sel).slice(0, 5)}</div>
        ${!L.length ? '<div class="hempty">Nie masz jeszcze żadnych nawyków. Dodaj pierwszy przyciskiem „Dodaj nawyk”.</div>' : !sch.length ? '<div class="hempty" style="padding:20px 16px">Na ten dzień nie zaplanowano żadnych nawyków.</div>' : ''}
        ${rows}
        ${rows ? '<div class="hhint">Przeciągnij nawyk w prawo, aby go usunąć; „Cofnij” przywraca go razem z historią.</div>' : ''}
      </div>${qtySheet()}</main>`;
  }

  // ---------- Postępy nawyków ----------
  // v54 (makieta v273, pkt 13): układ jak „Statystyki” aktywności cyklicznych – okres 7 dni / 30 dni / Cały okres,
  // karta realizacji i karty nawyków (seria teraz, najdłuższa seria, porzucone, ostatnie terminy). Edycja nawyku – w widoku Nawyki.
  function viewProgress() {
    const per = U.per, L = H.all();
    let tp = 0, td = 0, tm = 0;
    const DOT = { ok: ['#52DB95', '#52DB95', 'zrealizowana'], miss: ['#FF9C8A', '#FF9C8A', 'porzucona'], today: ['transparent', LIME, 'dziś, do zrobienia'] };
    const cards = L.map((h) => {
      const st = H.stat(h, per); tp += st.cal.planned; td += st.cal.done; tm += st.cal.missed;   // v61 (1B): karta ogólna – dni kalendarzowe
      const pc = st.planned ? Math.round(100 * st.done / st.planned) : 0;
      const dots = st.dots.map((d) => { const x = DOT[d.st], tip = C.dmy(d.k).slice(0, 5) + ': ' + x[2]; return `<span title="${tip}" aria-label="${tip}" style="background:${x[0]};border-color:${x[1]}"></span>`; }).join('');
      return `<div class="dcard hpcard">
        <div class="hph"><span class="dot" style="background:${h.color}"></span><span class="n">${esc(h.name)}</span><span class="p" style="color:${h.color}">${pc}%</span></div>
        <div class="hbar" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${pc}" aria-label="Realizacja: ${esc(h.name)}"><div style="width:${pc}%;background:${h.color}"></div></div>
        <div class="hpl2">${st.planned ? 'Zrealizowane ' + st.done + ' z ' + st.planned + (st.missed ? ' · porzucone: ' + st.missed : '') : 'Brak zaplanowanych dni w tym okresie'}</div>
        <div class="hk3"><div><b>${st.streak}</b><span>seria teraz</span></div><div><b>${st.best}</b><span>najdłuższa seria</span></div><div><b${st.missed ? ' style="color:#FF9C8A"' : ''}>${st.missed}</b><span>porzucone</span></div></div>
        ${st.dots.length ? `<div class="hdots"><div class="l">${(per === 'w' ? 'Ostatnie 7 ' : 'Ostatnie 30 ') + (st.daily ? 'dni' : 'terminów')}</div><div class="d">${dots}</div>
          <div class="g"><span>■ <span style="color:#52DB95">zrealizowana</span></span><span>■ <span style="color:#FF9C8A">porzucona</span></span><span>□ dziś</span></div></div>` : ''}
      </div>`;
    }).join('');
    const all = tp ? Math.round(100 * td / tp) : 0;
    const names = { w: 'Ostatnie 7 dni', m: 'Ostatnie 30 dni', a: 'Cały okres' };
    const periods = [['w', '7 dni'], ['m', '30 dni'], ['a', 'Cały okres']].map(([v, l]) => `<button role="radio" class="${per === v ? 'on' : ''}" data-a="hpper" data-v="${v}" aria-checked="${per === v}">${l}</button>`).join('');
    return `<main class="screen">${top('Postępy nawyków')}
      <div class="dscroll hscroll" data-scroll="habits-progress">
        <div class="hper" role="radiogroup" aria-label="Okres">${periods}</div>
        ${!L.length ? '<div class="hempty">Brak danych. Dodaj nawyk w widoku „Nawyki”, aby zobaczyć statystyki.</div>' : `
        <div class="dcard hpall"><div class="hph"><span class="eyebrow">Realizacja · ${names[per]}</span><span class="p big" style="color:${LIME}">${all}%</span></div>
          <div class="hbar big" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${all}" aria-label="Realizacja nawyków"><div style="width:${all}%;background:${LIME}"></div></div>
          <div class="hpl2 m">${tp ? 'Zrealizowane ' + td + ' z ' + tp + ' zaplanowanych dni' + (tm ? ' · porzucone: ' + tm : '') : 'Brak zaplanowanych dni w tym okresie'}</div></div>
        ${window.TrainRec ? window.TrainRec.polNote(window.TrainRec.polarHabits()) : ''}
        ${cards}`}
      </div></main>`;
  }

  // ---------- Nowy / Edytuj nawyk ----------
  function openForm(arg) {
    const h = arg && arg !== 'new' ? H.own().find((x) => x.id === +arg) : null;
    U.f = { id: h ? h.id : null, name: h ? h.name : '', mode: h && h.days.length ? 'days' : 'daily', days: h ? h.days.slice() : [], color: h ? h.color : freeCols()[0][0], sync: h ? !!h.sync : false, del: false, arg: arg || 'new',
      goalOn: !!(h && h.goal), goal: h && h.goal ? H.fmtQ(h.goal) : '', unit: h && h.unit ? h.unit : '',
      remOn: !!(h && h.rem), remH: h && h.rem ? +h.rem.slice(0, 2) : 8, remM: h && h.rem ? +h.rem.slice(3) : 0 };
  }
  function check(f) {
    const nm = f.name.trim();
    if (!nm) return 'Wpisz nazwę nawyku.';
    if (H.nameTaken(nm, f.id)) return 'Nawyk o takiej nazwie już istnieje.';
    if (f.mode === 'days' && !f.days.length) return 'Wybierz co najmniej jeden dzień tygodnia.';
    if (f.goalOn && H.parseQty(f.goal) === null) return GOALERR;
    return '';
  }
  const goalErr = (f) => (f.goalOn && f.goal.trim() !== '' && H.parseQty(f.goal) === null ? GOALERR : '');
  const sw = (act, on, title, note) => `<button class="thsw tchab" role="switch" aria-checked="${on}" data-a="${act}"><span style="flex:1;min-width:0;display:flex;flex-direction:column;gap:2px"><span style="font-size:15px;font-weight:600">${title}</span><span style="font-size:12px;line-height:1.35;color:var(--muted)">${note}</span></span><span class="sw lime${on ? ' on' : ''}" aria-hidden="true"><span></span></span></button>`;
  function goalField(f) {
    const err = goalErr(f);
    return `<div class="ffield" style="gap:8px"><div class="eyebrow">Cel dzienny</div>
          ${sw('hfgoal', f.goalOn, 'Cel dzienny z ilością', 'Dzień zaliczony, gdy suma wpisów osiągnie cel')}
          ${f.goalOn ? `<div class="hqrow"><div class="ffield"><label for="h-goal" class="eyebrow">Cel</label><input id="h-goal" class="finput${err ? ' bad' : ''}" type="text" inputmode="decimal" autocomplete="off" placeholder="np. 2" value="${esc(f.goal)}" data-in="habit-goal"></div>
            <div class="ffield unit"><label for="h-unit" class="eyebrow">Jednostka</label><input id="h-unit" class="finput" type="text" maxlength="8" autocomplete="off" placeholder="np. l" value="${esc(f.unit)}" data-in="habit-unit"></div></div>
          <div class="hferr" data-hgerr role="alert"${err ? '' : ' hidden'}>${esc(err)}</div>
          <div class="hfnote">Zmiana celu nie zmienia minionych dni.</div>` : ''}</div>`;
  }
  function remField(f) {
    const N = window.Notif, st = N ? N.status().kind : 'unsup';
    const step = (k, d, label, sign) => `<button data-a="hfstep" data-k="${k}" data-d="${d}" aria-label="${label}">${ic(18, 2, sign > 0 ? '<path d="M12 5v14M5 12h14"></path>' : '<path d="M5 12h14"></path>')}</button>`;
    return `<div class="ffield" style="gap:8px"><div class="eyebrow">Przypomnienie</div>
          ${sw('hfrem', f.remOn, 'Przypomnienie', 'Osobne powiadomienie, poza listą nawyków')}
          ${f.remOn ? `<div class="ntclock"><div id="hr-lbl" class="eyebrow">Godzina przypomnienia</div>
            <div class="ntrow" role="group" aria-labelledby="hr-lbl">${step('remH', -1, 'Godzina wcześniej', -1)}<div class="v" aria-live="polite" aria-label="Godzina ${pad2(f.remH)}">${pad2(f.remH)}</div>${step('remH', 1, 'Godzina później', 1)}<div class="c" aria-hidden="true">:</div>${step('remM', -5, 'Minuty wcześniej', -1)}<div class="v" aria-live="polite" aria-label="Minuty ${pad2(f.remM)}">${pad2(f.remM)}</div>${step('remM', 5, 'Minuty później', 1)}</div>
            <div class="ntnote">Minuty co 5. Tylko w zaplanowane dni, gdy nawyk nie jest jeszcze odhaczony.</div></div>
          ${st === 'off' || st === 'denied' || st === 'unsup' ? '<div class="hferr warn">Powiadomienia nie są włączone na tym telefonie. Włączysz je w <a href="#/notif">Ustawieniach → Powiadomienia</a>.</div>' : ''}` : ''}</div>`;
  }
  const hintOf = (f, err) => err || (f.id ? 'Zmiana dni lub nazwy dotyczy też historii w widoku Postępy.' : 'Nawyk zacznie się liczyć od dziś (' + C.dmy(C.todayKey()) + '). „Usuń nawyk” będzie dostępny po zapisaniu.');
  // v57 (makieta HabitEdit): nowy nawyk – tylko kolory, których nie używają inne nawyki; wszystkie zajęte – wszystkie
  function freeCols() {
    const used = H.all().map((h) => h.color), fr = COLS.filter(([c]) => used.indexOf(c) < 0);
    return fr.length ? fr : COLS;
  }
  function viewForm(arg) {
    if (!U.f || U.f.arg !== (arg || 'new')) openForm(arg);
    const f = U.f, err = check(f), ok = !err;
    const seg2 = (v, l) => `<button role="radio" aria-checked="${f.mode === v}" class="${f.mode === v ? 'on' : ''}" data-a="hfmode" data-v="${v}">${l}</button>`;
    return `<main class="screen" style="position:relative">${`<div class="topbar">${A.navBtns()}<h1>${f.id ? 'Edytuj nawyk' : 'Nowy nawyk'}</h1><span class="hdrbtns" style="margin-left:auto">${A.srchBtn()}</span></div>`}
      <div class="dscroll hform" data-scroll="habit-form">
        <div class="ffield" style="gap:6px"><label for="h-name" class="eyebrow">Nazwa nawyku</label>
          <input id="h-name" class="finput" type="text" maxlength="40" placeholder="np. Woda 2 l" value="${esc(f.name)}" data-in="habit-name" autocomplete="off"></div>
        <div class="ffield" role="radiogroup" aria-label="Częstotliwość" style="gap:8px"><div class="eyebrow">Częstotliwość</div>
          <div class="hseg">${seg2('daily', 'Codziennie')}${seg2('days', 'Wybrane dni')}</div>
          ${f.mode === 'days' ? `<div class="hwd" role="group" aria-label="Dni tygodnia">${[1, 2, 3, 4, 5, 6, 7].map((d) => { const on = f.days.indexOf(d) >= 0; return `<button class="${on ? 'on' : ''}" data-a="hfday" data-v="${d}" aria-pressed="${on}" aria-label="${WDL[d]}">${WD[d]}</button>`; }).join('')}</div>` : ''}</div>
        ${goalField(f)}
        <div class="ffield" role="radiogroup" aria-label="Kolor nawyku" style="gap:8px"><div class="eyebrow">Kolor</div>
          ${f.arg === 'new' && freeCols().length < COLS.length ? `<div class="gcolnote">Wolne kolory: ${freeCols().length} z ${COLS.length}</div>` : ''}
          <div class="hcols">${(f.arg === 'new' ? freeCols() : COLS).map(([c, l]) => `<button role="radio" aria-checked="${f.color === c}" aria-label="${l}" data-a="hfcol" data-v="${c}"><span style="background:${c};border-color:${f.color === c ? '#E8EEF5' : 'transparent'}">${f.color === c ? K.check() : ''}</span></button>`).join('')}</div></div>
        <div class="ffield" style="gap:8px"><div class="eyebrow">Plan dnia</div>
          <button class="thsw tchab" role="switch" aria-checked="${f.sync}" data-a="hfsync"><span style="flex:1;min-width:0;display:flex;flex-direction:column;gap:2px"><span style="font-size:15px;font-weight:600">Synchronizuj podzadania w planie dnia</span><span style="font-size:12px;line-height:1.35;color:var(--muted)">${f.sync ? 'W Planie dnia zadanie „Nawyki” z podzadaniem tego nawyku' : 'Wyłączone – nawyku nie ma w Planie dnia'}</span></span><span class="sw lime${f.sync ? ' on' : ''}" aria-hidden="true"><span></span></span></button></div>
        ${remField(f)}
      </div>
      <div class="hfoot">
        <div class="hfhint" data-hhint style="color:${ok ? 'var(--muted)' : '#F2D9A0'}">${esc(hintOf(f, err))}</div>
        <div style="display:flex;gap:10px"><button class="btn-cancel small" style="height:52px;padding:0 18px" data-a="navback">Anuluj</button><button class="hsave${ok ? '' : ' off'}" data-a="hfsave" aria-disabled="${!ok}">${f.id ? 'Zapisz zmiany' : 'Dodaj nawyk'}</button></div>
        <button class="hdel${f.id ? '' : ' off'}" data-a="hfdelask" aria-haspopup="dialog"${f.id ? '' : ' disabled aria-label="Usuń nawyk (dostępne po zapisaniu nawyku)"'}>Usuń nawyk</button>
      </div>
      ${f.del ? `<div class="modal-wrap center"><div class="modal" role="dialog" aria-modal="true" aria-label="Usuń nawyk">
        <h2 style="margin:0;font-family:var(--display);font-size:20px;font-weight:600">Usunąć nawyk?</h2>
        <div style="font-size:14px;line-height:1.45;color:var(--text-2)">Nawyk „${esc(f.name.trim())}” i cała jego historia postępów zostaną usunięte z tego telefonu. Zaraz po usunięciu możesz to cofnąć przyciskiem „Cofnij” na liście nawyków.</div>
        <div style="display:flex;gap:10px"><button class="btn-cancel small" style="flex:1;height:48px" data-a="hfdelno">Anuluj</button><button class="hdelok" data-a="hfdelyes">Usuń</button></div></div></div>` : ''}
    </main>`;
  }
  function liveForm() {
    const f = U.f; if (!f) return;
    const err = check(f), b = document.querySelector('[data-a=hfsave]'), h = document.querySelector('[data-hhint]');
    if (b) { b.classList.toggle('off', !!err); b.setAttribute('aria-disabled', String(!!err)); }
    if (h) { h.textContent = hintOf(f, err); h.style.color = err ? '#F2D9A0' : 'var(--muted)'; }
    const g = document.querySelector('[data-hgerr]'), gi = document.getElementById('h-goal'), ge = goalErr(f);
    if (g) { g.textContent = ge; g.hidden = !ge; }
    if (gi) gi.classList.toggle('bad', !!ge);
  }

  // Usunięcie (przeciągnięcie na liście albo „Usuń nawyk” w formularzu) – z „Cofnij”.
  function del(id) {
    const h = H.get(id); if (!h) return;
    if (h.act) { H.unlink(h.act); U.msg = 'Usunięto z nawyków: ' + h.name + '. Aktywność zostaje w module Trening.'; U.undo = { act: h.act, name: h.name }; }
    else { const u = H.remove(h.id); U.msg = 'Usunięto nawyk: ' + h.name + '.'; U.undo = Object.assign({ name: h.name }, u); }
  }

  const actions = {
    hbday: (el) => { U.sel = el.dataset.k; R(); },
    hbtog: (el) => { const h = H.get(el.dataset.id); if (!h) return; H.toggle(h, U.sel || C.todayKey()); U.msg = ''; U.undo = null; R(); },
    hbundo: () => {
      const u = U.undo; if (!u) return;
      if (u.act) H.relink(u.act);
      else if (u.h && H.nameTaken(u.h.name)) { U.msg = 'Nie przywrócono nawyku: ' + u.name + '. Istnieje już nawyk o tej nazwie.'; U.undo = null; R(); return; }   // v76 (D2): nawyk zostaje usunięty
      else H.restore(u);
      U.msg = 'Przywrócono nawyk: ' + u.name + '.'; U.undo = null; R();
    },
    hpper: (el) => { U.per = el.dataset.v; R(); },
    hfmode: (el) => { const f = U.f; f.mode = el.dataset.v; if (f.mode === 'days' && !f.days.length) f.days = [1, 2, 3, 4, 5]; R(); },
    hfday: (el) => { const f = U.f, v = +el.dataset.v; f.days = f.days.indexOf(v) >= 0 ? f.days.filter((x) => x !== v) : f.days.concat([v]).sort(); R(); },
    hfcol: (el) => { U.f.color = el.dataset.v; R(); },
    hfsync: () => { U.f.sync = !U.f.sync; R(); },
    hfgoal: () => { U.f.goalOn = !U.f.goalOn; R(); },
    hfrem: () => { U.f.remOn = !U.f.remOn; R(); },
    hfstep: (el) => { const f = U.f, k = el.dataset.k, mod = k === 'remH' ? 24 : 60; f[k] = (f[k] + +el.dataset.d + mod) % mod; R(); },
    hqopen: (el) => { U.q = { id: el.dataset.id, k: el.dataset.k, val: '', err: '' }; U.msg = ''; U.undo = null; R(); },
    hqclose: () => { U.q = null; R(); },
    hqadd: () => {
      const q = U.q; if (!q) return;
      const v = H.parseQty(q.val);
      if (v === null) { q.err = QTYERR; R(); return; }
      H.addQty(H.get(q.id), q.k, v); q.val = ''; q.err = ''; R();
    },
    hqlast: () => { const q = U.q; if (!q) return; const h = H.get(q.id), l = h ? H.entries(h, q.k) : []; if (l.length) H.addQty(h, q.k, l[l.length - 1]); q.err = ''; R(); },
    hqundo: () => { const q = U.q; if (!q) return; H.undoQty(H.get(q.id), q.k); q.err = ''; R(); },
    hfsave: () => {
      const f = U.f; if (!f || check(f)) return;
      const nm = f.name.trim();
      H.upsert({ id: f.id, name: nm, color: f.color, days: f.mode === 'days' ? f.days : [], sync: f.sync,
        goal: f.goalOn ? H.parseQty(f.goal) : null, unit: f.unit, rem: f.remOn ? pad2(f.remH) + ':' + pad2(f.remM) : null });
      U.msg = f.id ? 'Zapisano zmiany nawyku: ' + nm + '.' : 'Dodano nawyk: ' + nm + '.'; U.undo = null; U.f = null;
      A.actions.navback();
    },
    hfdelask: () => { if (U.f && U.f.id) { U.f.del = true; R(); } },
    hfdelno: () => { U.f.del = false; R(); },
    hfdelyes: () => { const f = U.f; if (!f || !f.id) return; del(f.id); U.f = null; A.actions.navback(); }
  };

  window.HabitsUI = {
    icon: P.icon, navItems,
    init(app) { A = app; esc = app.esc; Object.assign(app.actions, actions); },
    view(r) { if (r.arg === 'progress') return viewProgress(); if (r.arg === 'edit') return viewForm(r.arg2); return viewHome(); },
    navKey(r) { return r.arg === 'edit' ? '' : r.arg === 'progress' ? 'progress' : 'home'; },
    onInput(el, k) {
      if (k === 'habit-qty' && U.q) { U.q.val = el.value; return; }
      if (!U.f) return;
      if (k === 'habit-name') U.f.name = el.value.slice(0, 40);
      else if (k === 'habit-goal') U.f.goal = el.value;
      else if (k === 'habit-unit') U.f.unit = el.value.slice(0, 8);
      liveForm();
    },
    onEscape() { if (U.q) { U.q = null; return true; } if (U.f && U.f.del) { U.f.del = false; return true; } return false; },
    qtySheet, qtyBar, plusBtn,
    onRoute(r) {
      U.q = null;
      if (!(r.name === 'habits' && r.arg === 'edit')) U.f = null;
      if (r.name !== 'habits') { U.sel = null; U.msg = ''; U.undo = null; }
      else if (r.arg === 'progress') { U.msg = ''; U.undo = null; }
    },
    swipeDelete(id) { del(id); R(); },
    // Kafelek ekranu głównego / opis
    reset() { U.sel = null; }
  };
})();
