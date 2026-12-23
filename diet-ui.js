/* MyLife – ekrany modułu Dieta (makieta „Planer – makieta”, rząd „Etap 2 – Dieta”). */
(function () {
  'use strict';
  const C = window.Core, D = window.Diet;
  let A, I, esc;

  // ---------- Ikony diety ----------
  const ic = (w, sw, body, extra) => `<svg width="${w}" height="${w}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"${extra || ''}>${body}</svg>`;
  const J = {
    undo: ic(15, 2.2, '<path d="M9 14 4 9l5-5"></path><path d="M4 9h10a6 6 0 0 1 0 12h-3"></path>'),   // v40: brakowało ikony – przycisk pokazywał „undefined”
    book: ic(22, 1.8, '<path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3V4Z"></path><path d="M9 8h6M9 12h6"></path>'),
    cal: ic(22, 1.8, '<rect x="3.5" y="5" width="17" height="15" rx="3"></rect><path d="M8 3v4M16 3v4M3.5 10h17"></path>'),
    cart: ic(22, 1.8, '<path d="M6 7h13l-1.5 8h-10L6 7Z"></path><path d="M6 7 5 4H3"></path><circle cx="9" cy="19" r="1.3"></circle><circle cx="16" cy="19" r="1.3"></circle>'),
    clip: ic(22, 1.8, '<rect x="6" y="4" width="12" height="17" rx="2.5"></rect><path d="M9 4V3h6v1"></path><path d="m9.5 13 2 2 3.5-4"></path>'),
    trend: ic(22, 1.8, '<path d="M4 18 9 12l4 3 7-9"></path><path d="M15 6h5v5"></path>'),
    chev: ic(22, 2, '<path d="m9 6 6 6-6 6"></path>'),
    chevS: ic(18, 2, '<path d="m9 6 6 6-6 6"></path>'),
    down: ic(18, 2, '<path d="m6 9 6 6 6-6"></path>'),
    up: ic(18, 2, '<path d="m6 15 6-6 6 6"></path>'),
    pencil: ic(18, 1.8, '<path d="M4 20h4L19 9l-4-4L4 16v4Z"></path><path d="m13.5 6.5 4 4"></path>'),
    check: ic(18, 2.6, '<path d="m5 12 5 5 9-10"></path>'),
    rep: ic(12, 2, '<path d="M17 2l3 3-3 3"></path><path d="M4 11V9a4 4 0 0 1 4-4h12"></path><path d="M7 22l-3-3 3-3"></path><path d="M20 13v2a4 4 0 0 1-4 4H4"></path>'),
    x: ic(18, 2.4, '<path d="M6 6l12 12M18 6 6 18"></path>'),
    plus: ic(20, 2.4, '<path d="M12 5v14M5 12h14"></path>'),
    pen: ic(18, 1.8, '<path d="M4 20h4L19 9a2.8 2.8 0 0 0-4-4L4 16v4Z"></path>'),
    trash: ic(18, 2, '<path d="M4 7h16"></path><path d="M10 11v6M14 11v6"></path><path d="M6 7l1 12a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2l1-12"></path><path d="M9 7V4h6v3"></path>'),
    file: ic(22, 1.8, '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5Z"></path><path d="M14 3v5h5"></path><path d="M12 12v6M9 15l3 3 3-3"></path>'),
    sheet: ic(22, 1.8, '<rect x="4" y="4" width="16" height="16" rx="2.5"></rect><path d="M4 10h16M10 4v16"></path>'),
    arrow: ic(13, 2.2, '<path d="M5 12h14"></path><path d="M13 6l6 6-6 6"></path>')
  };

  // ---------- Stan ekranów (tymczasowy) ----------
  const today = () => C.todayKey();
  const U = {
    home: { detail: null },
    plan: { view: 'day', k: null, month: null, sheet: null, rec: null },
    menu: { detail: null, open: {} },   // v24: rozwinięte dni jadłospisu (klucz: id|n), domyślnie zwinięte
    list: { filter: 'all', fOpen: false, open: null, sel: null, msg: '', edit: null, draft: '', err: false, undo: null, fd: null },
    journal: { tab: 'day', k: null, rec: null, devEdit: null, actEdit: null, dev: '', actName: '', actMin: '', actKm: '', actErr: false, from: null, fromOpen: false, sort: 'eaten-desc', sortOpen: false },
    weight: { kg: '', saved: false, tip: null },
    shop: { exp: {} },
    settings: { pending: null, busy: false, impMsg: '', impErr: false, impMenu: null, expFrom: null, calOpen: false, expMsg: '', expErr: false },
    cals: {}
  };

  // ---------- Wspólne ----------
  // Nagłówek: wstecz (poprzedni widok), „Pulpit główny”, tytuł, zębatka (v7).
  const topbar = (title, backLabel) => `<div class="topbar">${A.navBtns(backLabel)}<h1>${esc(title)}</h1>${A.gearLink('margin-left:auto')}</div>`;
  // Widok przepisu (Jadłospis, Dieta, Plan posiłków): kcal, porcja, składniki „g (miara)”, kroki.
  function dishOverlay(o) {
    const dish = o.dish;
    return `<div class="overlay" role="dialog" aria-label="${esc(dish.name)}">
        <div class="topbar">${A.navBtns(o.backLabel || 'Wróć', o.close)}
          <div style="display:flex;flex-direction:column;gap:1px;min-width:0;margin-left:4px"><div style="font-size:12px;color:var(--accent);font-weight:500">${esc(o.slot)}</div><div style="font-size:12px;color:var(--muted)">${esc(o.sub)}</div></div></div>
        <div class="dscroll" data-scroll="diet-dish">
          <h2 class="dish-title">${esc(dish.name)}</h2>
          <div style="display:flex;gap:8px;flex-wrap:wrap"><span class="chip">${kcal(dish.kcal)}</span>${dish.portion ? `<span class="chip">${esc(dish.portion)}</span>` : ''}</div>
          <div class="dcard tight"><div class="eyebrow" style="padding-bottom:4px">Składniki</div>
            ${dish.ing.map((g) => `<div class="ingrow"><span>${esc(g.name)}</span><span>${esc(gramsTxt(g))}</span></div>`).join('')}</div>
          <div class="dcard"><div class="eyebrow">Przepis</div>
            ${(dish.steps && dish.steps.length ? dish.steps : [dish.recipe]).map((t, i) => `<div class="step"><div class="n">${i + 1}</div><div class="t">${esc(t)}</div></div>`).join('')}</div>
        </div>
        <div class="footbar">${o.footer}</div>
      </div>`;
  }
  const toPlanBtn = (k) => `<button class="btn2 accent" style="flex:1;height:52px;font-size:16px;font-weight:600" data-a="dtoplan" data-k="${k || ''}">Zmień posiłek w planie</button>`;
  const kcal = (n) => Math.round(n) + ' kcal';
  const gramsTxt = (g) => (g.grams != null ? D.fmtNum(g.grams) + ' g' : '') + (g.measure ? ' (' + g.measure.replace(/(\d)\.(\d)/g, '$1,$2') + ')' : '');
  const planDayLabel = (k) => { const d = C.parse(k); return C.DAY_NAME[d.getDay()] + ', ' + C.dmy(k); };
  function noPlan(where) {
    return `<div class="dcard empty-plan">
      <div style="font-family:var(--display);font-size:16px;font-weight:600">Brak aktualnego jadłospisu</div>
      <div class="para">${where || 'Zaimportuj jadłospis z pliku PDF w Ustawieniach, a potem aktywuj go na liście jadłospisów.'}</div>
      <div style="display:flex;gap:10px;flex-wrap:wrap">
        <a class="btn2 accent" href="#/settings">Importuj w Ustawieniach</a>
        ${D.menus().length ? '<a class="btn2" href="#/diet/menus">Lista jadłospisów</a>' : ''}
      </div></div>`;
  }

  // Kalendarz miesięczny (wybór dnia), używany w kilku miejscach.
  function calendar(cid, selK, opts) {
    const st = U.cals[cid] || (U.cals[cid] = { vm: (selK || today()).slice(0, 7) });
    const [y, m] = st.vm.split('-').map(Number);
    const first = y + '-' + C.pad(m) + '-01';
    const lead = (C.dow(first) + 6) % 7;
    let cells = '<div class="ccell"></div>'.repeat(lead);
    for (let d = 1; d <= C.daysInMonth(y, m - 1); d++) {
      const k = y + '-' + C.pad(m) + '-' + C.pad(d);
      const off = (opts.min && k < opts.min) || (opts.max && k > opts.max);
      const cls = ['ccell', k === selK ? 'sel' : '', k === today() ? 'today' : ''].join(' ');
      cells += off ? `<div class="${cls} off" aria-hidden="true">${d}</div>`
        : `<button class="${cls}" data-a="dcal" data-c="${cid}" data-k="${k}" aria-pressed="${k === selK}" aria-label="${esc(D.dateLong(k))}">${d}</button>`;
    }
    const prevOff = opts.min && st.vm <= opts.min.slice(0, 7);
    const nextOff = opts.max && st.vm >= opts.max.slice(0, 7);
    return `<div class="dcal" role="dialog" aria-label="${esc(opts.label || 'Wybierz dzień')}">
      <div class="navrow">
        <button class="iconbtn soft" data-a="dcalnav" data-c="${cid}" data-d="-1" aria-label="Poprzedni miesiąc"${prevOff ? ' disabled' : ''}>${I.prev}</button>
        <div style="font-family:var(--display);font-size:16px;font-weight:600">${C.MONTH_NOM[m - 1]} ${y}</div>
        <button class="iconbtn soft" data-a="dcalnav" data-c="${cid}" data-d="1" aria-label="Następny miesiąc"${nextOff ? ' disabled' : ''}>${I.next}</button>
      </div>
      <div class="dow-row" aria-hidden="true"><div>PN</div><div>WT</div><div>ŚR</div><div>CZ</div><div>PT</div><div>SB</div><div>ND</div></div>
      <div class="cgrid">${cells}</div></div>`;
  }
  const calPick = {
    act: (k) => { U.list.sel = k; },
    fd: (k) => { if (U.list.fd) U.list.fd.sel = k; },
    jfrom: (k) => { U.journal.from = k; U.journal.fromUser = true; U.journal.fromOpen = false; },
    exp: (k) => { U.settings.expFrom = k; U.settings.calOpen = false; U.settings.expMsg = ''; }
  };

  // ---------- Dieta (ekran główny modułu) ----------
  // Brak aktualnego jadłospisu: osobny ekran jak w makiecie „Dieta · Brak jadłospisu” (decyzja właściciela).
  function viewEmpty() {
    return `<main class="screen">${topbar('Dieta')}
      <div class="dempty">
        <div class="dico big">${J.book}</div>
        <div style="font-family:var(--display);font-size:20px;font-weight:600">Brak aktualnego jadłospisu</div>
        <div style="font-size:14px;line-height:1.5;color:var(--muted)">Nie ma jadłospisu obowiązującego na dziś. Zaimportuj plik PDF w Ustawieniach albo wybierz i aktywuj jadłospis z listy.</div>
        <div style="align-self:stretch;display:flex;flex-direction:column;gap:10px;margin-top:8px">
          <a class="primary" style="flex:none" href="#/settings">Importuj w Ustawieniach</a>
          <a class="btn2 accent" style="height:52px;font-size:16px;font-weight:600" href="#/diet/menus">Lista jadłospisów</a>
        </div>
      </div></main>`;
  }
  function viewHome() {
    const T = today(), p = D.planFor(T);
    if (!p) return viewEmpty();
    const card = p ? `<div class="dcard accent">
        <div class="dhead s"><div class="eyebrow">Dziś</div><div style="font-size:12px;color:var(--muted)">${esc(D.dayShort(T))} · ${kcal(p.kcal)}</div></div>
        ${p.meals.map((m) => `<button class="dmeal" data-a="dhomedish" data-slot="${esc(m.slot)}" aria-label="${esc(m.slot + ': ' + m.dish.name + '. Pokaż przepis')}">
          <div class="slot">${esc(m.slot)}</div><div class="nm">${esc(m.dish.name)}</div><div class="kc">${kcal(m.dish.kcal)}</div></button>`).join('')}
      </div>` : noPlan();
    const fn = (href, icon, title) => `<a class="dfn ftile" href="${href}"><div class="dico">${icon}</div><div class="t">${title}</div></a>`;   // v48: kafelki 2×n bez opisu
    const hm = U.home.detail && p.meals.find((x) => x.slot === U.home.detail);
    const detail = hm ? dishOverlay({ dish: hm.dish, slot: hm.slot, sub: 'Dziś · ' + D.dayShort(T), close: 'dhomedishclose', footer: toPlanBtn(T) }) : '';
    return `<main class="screen" style="position:relative">${topbar('Dieta')}
      <div class="dscroll" data-scroll="diet-home">
        ${card}
        <div class="eyebrow">Funkcje</div>
        <div class="ftiles">${fn('#/diet/menus', J.book, 'Jadłospis')}
        ${fn('#/diet/plan', J.cal, 'Plan posiłków')}
        ${fn('#/diet/shop', J.cart, 'Lista zakupów')}
        ${fn('#/diet/journal', J.clip, 'Dziennik')}
        ${fn('#/diet/weight', J.trend, 'Waga')}
        ${window.BodyUI ? (() => { const t = window.BodyUI.tile(); return fn(t.href, t.icon, t.title); })() : ''}
        ${window.ProdUI ? (() => { const t = window.ProdUI.tile(); return fn(t.href, t.icon, t.title); })() : ''}</div>
      </div>${detail}</main>`;
  }

  // v71 (N21): okno „Zmień pierwszy dzień” na liście jadłospisów
  function fdState() {
    const F = U.list.fd, m = D.getMenu(F.id), info = D.firstDayInfo(F.id), T = today();
    let sel = null;
    if (info.cur) { sel = F.sel && F.sel >= T && (!info.max || F.sel <= info.max) ? F.sel : T; }
    const day = F.day || (info.cur ? D.planFor(sel).dayN : info.day);
    return { F, m, info, sel, day, T };
  }
  function changeFirstDialog() {
    const { m, info, sel, day, T } = fdState(), n = m.days.length;
    const nth = (i) => ((day - 1 + i) % n) + 1;
    const dm = (k) => k.slice(8, 10) + '.' + k.slice(5, 7);
    let lead, order;
    if (info.cur) {
      lead = 'Dziś w planie jest Dzień ' + D.planFor(T).dayN + '. Wybierz, który dzień jadłospisu ma przypaść w wybranej dacie. Wcześniejsze dni się nie zmienią.';
      order = [0, 1, 2].map((i) => [C.addDays(sel, i), i]).filter(([k]) => !info.max || k <= info.max).map(([k, i]) => dm(k) + ': Dzień ' + nth(i)).join(' → ');
    } else {
      lead = 'Wybierz, który dzień jadłospisu ma przypaść w ' + (info.planFrom ? 'dniu aktywacji (' + D.dateLong(info.planFrom) + ')' : 'pierwszym dniu po aktywacji') + '. Minione dni się nie zmienią.';
      order = 'Kolejność: ' + [...Array(n)].map((_, i) => 'Dzień ' + nth(i)).join(' → ');
    }
    const marked = info.cur && sel === T && Object.keys(D.jday(T).meals).length > 0 && day !== D.planFor(T).dayN;
    return `<div class="modal-wrap" role="dialog" aria-modal="true" aria-label="Zmień pierwszy dzień">
      <div class="modal">
        <div style="font-family:var(--display);font-size:18px;font-weight:600">Zmień pierwszy dzień</div>
        <div style="font-size:13px;line-height:1.45;color:var(--muted)">${esc(lead)}</div>
        <div class="fdgrid" role="radiogroup" aria-label="Dzień jadłospisu">${m.days.map((d) => `<button role="radio" class="${d.n === day ? 'on' : ''}" aria-checked="${d.n === day}" data-a="dfdday" data-n="${d.n}">Dzień ${d.n}</button>`).join('')}</div>
        ${info.cur ? `<div class="eyebrow">Od dnia (włącznie)</div>${calendar('fd', sel, { min: info.min, max: info.max, label: 'Zmiana od dnia' })}` : ''}
        <div style="font-size:12px;line-height:1.5;color:var(--dim)">${esc(order)}</div>
        ${info.pending ? `<div style="font-size:12px;line-height:1.5;color:var(--muted)">${esc('Zaplanowana zmiana (od ' + D.dateLong(info.pending.from) + ': Dzień ' + info.pending.day + ') zostanie zastąpiona.')}</div>` : ''}
        ${marked ? `<div class="okbox warn" role="status">${I.warn}<span>Dziś są już oznaczone posiłki. Oznaczenia zostaną, ale będą dotyczyć nowych dań.</span></div>` : ''}
        <div style="display:flex;gap:10px"><button class="btn-cancel small" data-a="dfdclose">Anuluj</button><button class="primary" style="height:48px" data-a="dfdok">Zapisz</button></div>
      </div></div>`;
  }

  // ---------- Lista jadłospisów ----------
  const ST_RANK = { cur: 0, plan: 1, off: 2, old: 3 };
  function viewMenus() {
    const L = U.list, T = today();
    const all = D.menus().map((m, i) => ({ m, i, s: D.status(m) }));
    const FILT = [['all', 'Wszystkie'], ['off', 'Nieaktywny'], ['cur', 'Aktualny'], ['plan', 'Zaplanowany'], ['old', 'Nieaktualny']];
    // v7: nieaktualne jadłospisy są ukryte na liście „Wszystkie” (i w jej liczniku); widać je tylko w filtrze „Nieaktualny”.
    const cnt = (f) => f === 'all' ? all.filter((x) => x.s.st !== 'old').length : all.filter((x) => x.s.st === f).length;
    const shown = all.filter((x) => L.filter === 'all' ? x.s.st !== 'old' : x.s.st === L.filter).sort((a, b) => ST_RANK[a.s.st] - ST_RANK[b.s.st] || a.i - b.i);
    const cur = D.currentMenu();
    const cards = shown.map(({ m, s }) => {
      const open = L.open === m.id;
      const sel = L.sel && L.sel >= T ? L.sel : T;
      let act = '';
      if (open) {
        const prevName = cur && cur.id !== m.id ? cur.name : null;
        const hint = sel <= T ? '„' + m.name + '” stanie się aktualny od razu' + (prevName ? ', a „' + prevName + '” zostanie oznaczony jako nieaktualny.' : '.')
          : 'Od ' + D.dateLong(sel) + ' „' + m.name + '” automatycznie stanie się aktualny' + (prevName ? ', a „' + prevName + '” zostanie wtedy oznaczony jako nieaktualny (do ' + D.dateLong(C.addDays(sel, -1)) + ').' : '.');
        act = `<div class="actbox">
          <div class="eyebrow">Obowiązuje od (włącznie)</div>
          ${calendar('act', sel, { min: T, label: 'Wybierz dzień początkowy jadłospisu' })}
          <div class="para">${esc(hint)}</div>
          <button class="primary" style="flex:none" data-a="dactok" data-id="${m.id}">Aktywuj od ${esc(D.dateLong(sel))}</button>
          ${s.planAct ? `<button class="btn2 danger" data-a="dactcancel" data-id="${m.id}">Usuń planowaną aktywację</button>` : ''}
        </div>`;
      }
      const blocked = s.st === 'cur';
      return `<div class="mwrap${blocked ? ' blocked' : ''}" data-id="${m.id}">
        <div class="mrev" aria-hidden="true">${J.trash}<span class="lbl">${blocked ? 'Aktualnego nie można usunąć' : 'Usuń'}</span></div>
        <div class="mcard st-${s.st}" data-mswipe>
        <div class="mtop">
          <button class="iconbtn soft pen" data-a="dren" data-id="${m.id}" aria-label="Zmień nazwę jadłospisu: ${esc(m.name)}">${J.pencil}</button>
          <a class="minfo" href="#/diet/menu/${m.id}" aria-label="Otwórz jadłospis: ${esc(m.name)}">
            <div class="nm">${esc(m.name)}</div>
            <div class="sub">${esc(D.menuInfo(m))}</div>
            ${m.src ? `<div class="src">Import z PDF: ${esc(m.src)}</div>` : ''}
          </a>
          <span class="badge st-${s.st}">${s.label}</span>
        </div>
        <div class="stsub">${esc(s.sub)}</div>
        ${s.st !== 'cur' ? `<button class="btn2 accent" style="margin-top:10px" data-a="dacttoggle" data-id="${m.id}" aria-expanded="${open}">${s.planAct ? 'Zmień termin aktywacji' : 'Aktywuj'}</button>` : ''}
        ${act}
        ${m.days.length > 1 ? `<button class="btn2 accent" style="margin-top:10px" data-a="dfdopen" data-id="${m.id}" aria-haspopup="dialog">Zmień pierwszy dzień</button>` : ''}
      </div></div>`;
    }).join('');
    const editM = L.edit ? D.getMenu(L.edit) : null;
    return `<main class="screen">${topbar('Lista jadłospisów')}
      <div class="dscroll" data-scroll="diet-menus">
        ${L.msg ? `<div class="okbox" role="status">${I.ok}<span style="flex:1;min-width:0">${esc(L.msg)}</span>${L.undo ? '<button class="undo-pill" data-a="dmenuundo">Cofnij</button>' : ''}</div>` : ''}
        ${all.length ? `<div class="ddrop">
          <button class="select" data-a="dfilter" aria-haspopup="listbox" aria-expanded="${L.fOpen}"><span><span style="color:var(--muted)">Status: </span>${FILT.find((f) => f[0] === L.filter)[1]}</span><span style="color:var(--muted);display:flex">${L.fOpen ? J.up : J.down}</span></button>
          ${L.fOpen ? `<div class="options" role="listbox" aria-label="Filtr statusu jadłospisu">${FILT.map(([f, l]) => `<button role="option" aria-selected="${L.filter === f}" data-a="dfiltpick" data-v="${f}"><span class="${L.filter === f ? 'on' : ''}">${l} (${cnt(f)})</span>${L.filter === f ? `<span style="color:var(--accent);display:flex">${J.check}</span>` : ''}</button>`).join('')}</div>` : ''}
        </div>` : ''}
        ${!all.length ? `<div class="dcard"><div style="font-family:var(--display);font-size:16px;font-weight:600">Brak jadłospisów</div><div class="para">Jadłospisy dodajesz importem pliku PDF w Ustawieniach. Każdy plik pojawi się tutaj jako „Nieaktywny”.</div><a class="btn2 accent" href="#/settings">Przejdź do importu</a></div>`
          : shown.length ? cards : '<div class="para" style="text-align:center;padding:16px 0">Brak jadłospisów o tym statusie.</div>'}
        ${all.length ? '<div class="para" style="font-size:12px">Przeciągnij jadłospis w prawo, aby go usunąć (aktualnego jadłospisu nie można usunąć). W danym momencie obowiązuje jeden jadłospis. Z początkiem wybranej daty nowy jadłospis automatycznie staje się aktualny, a poprzedni zostaje oznaczony jako nieaktualny.</div>' : ''}
      </div>
      ${editM ? `<div class="sheet-wrap">
        <button class="sheet-scrim" data-a="drenclose" aria-label="Zamknij"></button>
        <div class="sheet" role="dialog" aria-modal="true" aria-label="Zmień nazwę jadłospisu">
          <div class="grab" aria-hidden="true"></div>
          <h2>Zmień nazwę jadłospisu</h2>
          <input id="dren" class="title-input" type="text" maxlength="40" aria-label="Nazwa jadłospisu" value="${esc(L.draft)}" data-in="diet-ren" data-key="diet-ren" autocomplete="off">
          ${L.err ? '<div role="alert" style="color:var(--danger);font-size:13px">Nazwa nie może być pusta.</div>' : ''}
          <div style="display:flex;gap:10px"><button class="btn-cancel" data-a="drenclose">Anuluj</button><button class="primary" data-a="drensave">Zapisz</button></div>
        </div></div>` : ''}
      ${L.fd && D.getMenu(L.fd.id) ? changeFirstDialog() : ''}
    </main>`;
  }

  // ---------- Jadłospis (dni, dania, przepis) ----------
  function viewMenu(mid) {
    const m = D.getMenu(mid);
    if (!m) return `<main class="screen">${topbar('Jadłospis')}<div class="dscroll"><div class="para">Nie znaleziono jadłospisu.</div></div></main>`;
    const isOpen = (n) => !!U.menu.open[mid + '|' + n], allOpen = m.days.length > 0 && m.days.every((d) => isOpen(d.n));
    const days = m.days.map((d) => {
      const tot = d.meals.reduce((t, x) => t + m.dishes[x.dish].kcal, 0), op = isOpen(d.n);
      return `<div class="dcard tight">
        <button class="dhead mdtog" data-a="dmday" data-n="${d.n}" aria-expanded="${op}" aria-label="${esc('Dzień ' + d.n + ', ' + kcal(tot) + '. ' + (op ? 'Zwiń posiłki' : 'Rozwiń posiłki'))}"><span style="font-family:var(--display);font-size:16px;font-weight:600">Dzień ${d.n}</span><span style="display:flex;align-items:center;gap:6px;font-size:12px;color:var(--muted)">${kcal(tot)}<span class="frot${op ? ' up' : ''}" style="display:flex">${J.down}</span></span></button>
        ${!op ? '' : d.meals.map((x) => `<button class="dmrow" data-a="ddish" data-dish="${x.dish}" data-slot="${esc(x.slot)}" data-day="${d.n}" aria-label="${esc(x.slot + ': ' + m.dishes[x.dish].name + '. Pokaż składniki i przepis')}">
          <span class="slot">${esc(x.slot)}</span><span class="nm">${esc(m.dishes[x.dish].name)}</span><span style="color:var(--dim);display:flex">${J.chevS}</span></button>`).join('')}
      </div>`;
    }).join('');
    const det = U.menu.detail && U.menu.detail.menu === mid ? U.menu.detail : null;
    let detail = '';
    if (det) {
      detail = dishOverlay({ dish: m.dishes[det.dish], slot: det.slot, sub: 'Dzień ' + det.day, close: 'ddishclose', backLabel: 'Wróć do jadłospisu', footer: toPlanBtn() });
    }
    return `<main class="screen" style="position:relative">${topbar('Jadłospis')}
      <div class="dscroll" data-scroll="diet-menu-${mid}">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin:-8px 0 -4px"><div style="font-size:13px;color:var(--muted);min-width:0">${esc(m.name)} · ${esc(D.status(m).label.toLocaleLowerCase('pl'))}</div>
          <button class="linkbtn" data-a="dmall" data-id="${mid}">${allOpen ? 'Zwiń wszystko' : 'Rozwiń wszystko'}</button></div>
        ${days}
      </div>${detail}</main>`;
  }

  // ---------- Plan posiłków ----------
  function viewPlan() {
    const P = U.plan, T = today();
    if (!P.k) P.k = T;
    if (!P.month) P.month = P.k.slice(0, 7);
    const tabs = [['day', 'Dzień'], ['week', 'Tydzień'], ['month', 'Miesiąc']];
    let navTitle, navSub, body;
    if (P.view === 'day') {
      navTitle = planDayLabel(P.k); navSub = P.k === T ? 'Dziś' : P.k < T ? 'Minione' : 'Zaplanowane';
      const p = D.planFor(P.k);
      // v50 (makieta DietPlan): każdy posiłek w osobnej karcie, „Zmień” z ikoną, „Razem w tym dniu” pod kartami
      const SWAP = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17 2l3 3-3 3"></path><path d="M3 11V9a4 4 0 0 1 4-4h13"></path><path d="M7 22l-3-3 3-3"></path><path d="M21 13v2a4 4 0 0 1-4 4H4"></path></svg>';
      body = p ? `${p.meals.map((x) => `<div class="dcard pslotcard"><div class="pslot">
            <button class="precbtn" data-a="dprec" data-k="${P.k}" data-slot="${esc(x.slot)}" aria-label="${esc('Pokaż przepis: ' + x.slot + ', ' + x.dish.name)}">
              <span class="slot">${esc(x.slot)}</span><span style="font-size:15px">${esc(x.dish.name)}</span>
              <span style="font-size:12px;color:var(--muted)">${kcal(x.dish.kcal)}${x.changed ? ' · <span style="color:var(--coral)">zmienione</span>' : ''}</span></button>
            <button class="pillbtn" style="margin:0" data-a="dchange" data-slot="${esc(x.slot)}" aria-label="Zmień posiłek: ${esc(x.slot)}"><span class="pill">${SWAP}<span>Zmień</span></span></button></div></div>`).join('')}
          <div class="ptotal"><span>Razem w tym dniu</span><span>${kcal(p.kcal)}</span></div>
          <a class="pillbtn" style="margin:0;align-self:flex-start" href="#/diet/menu/${p.menu.id}"><span class="pill">${J.arrow}<span>Składniki i przepisy</span></span></a>`
        : noPlan(D.menus().length ? 'Na ten dzień nie obowiązuje żaden jadłospis. Aktywuj jadłospis na liście jadłospisów.' : null);
    } else if (P.view === 'week') {
      const mon = C.mondayOf(P.k), sun = C.addDays(mon, 6), a = C.parse(mon), b = C.parse(sun);
      navTitle = C.dmy(mon) + ' – ' + C.dmy(sun);
      navSub = 'Tydzień ' + C.isoWeek(mon).week;
      body = [...Array(7)].map((_, i) => {
        const k = C.addDays(mon, i), d = C.parse(k), p = D.planFor(k);
        return `<button class="pweek" data-a="dplanday" data-k="${k}" aria-label="${esc(planDayLabel(k))}">
          <div class="dbadge${k === T ? ' today' : ''}"><div class="d">${C.DAY_SHORT[d.getDay()]}</div><div class="n">${d.getDate()}</div></div>
          <div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:4px">${p ? p.meals.map((x) => `<div class="wline"><span class="sh">${esc(D.slotShort(x.slot))}</span><span class="nm">${esc(x.dish.name)}</span>${x.changed ? '<i class="cdot" aria-label="zmienione"></i>' : ''}</div>`).join('') : '<div style="font-size:13px;color:var(--muted)">Brak jadłospisu</div>'}</div>
        </button>`;
      }).join('');
    } else {
      const [y, m] = P.month.split('-').map(Number);
      navTitle = C.MONTH_NOM[m - 1] + ' ' + y; navSub = 'Plan na cały miesiąc';
      const first = P.month + '-01', last = P.month + '-' + C.pad(C.daysInMonth(y, m - 1));
      let cells = '';
      for (let k = C.mondayOf(first); k <= C.addDays(C.mondayOf(last), 6); k = C.addDays(k, 1)) {
        const inM = k.slice(0, 7) === P.month, p = inM ? D.planFor(k) : null;
        const cls = !inM ? 'muted' : k === T ? 'today' : k === P.k ? 'sel' : '';
        cells += `<button class="mcell ${cls}" data-a="dplanpick" data-k="${k}" aria-label="${esc(D.dateLong(k))}${p && p.changed ? ', zmieniony posiłek' : ''}"><span class="num">${C.parse(k).getDate()}</span><span class="dots">${p && p.changed ? '<i class="gold"></i>' : ''}</span></button>`;
      }
      const p = D.planFor(P.k);
      body = `<div><div class="dow-row" aria-hidden="true"><div>PN</div><div>WT</div><div>ŚR</div><div>CZ</div><div>PT</div><div>SB</div><div>ND</div></div><div class="mgrid dpm">${cells}</div>
        <div style="display:flex;align-items:center;gap:6px;font-size:12px;color:var(--muted);padding:4px 2px"><i class="cdot"></i><span>dzień ze zmienionym posiłkiem</span></div></div>
        <div class="dcard"><div class="dhead"><div style="font-family:var(--display);font-size:16px;font-weight:600">${esc(planDayLabel(P.k))}</div></div>
          <button class="pillbtn" style="align-self:flex-start;margin:-8px 0 -6px 0" data-a="dplanday" data-k="${P.k}"><span class="pill">${J.arrow}<span>Otwórz ten dzień</span></span></button>
          ${p ? p.meals.map((x) => `<button class="wline precline" data-a="dprec" data-k="${P.k}" data-slot="${esc(x.slot)}" aria-label="${esc('Pokaż przepis: ' + x.slot + ', ' + x.dish.name)}"><span class="sh" style="width:84px">${esc(x.slot)}</span><span class="nm" style="white-space:normal">${esc(x.dish.name)}</span><span style="flex:none;color:var(--dim);display:flex">${J.chevS}</span></button>`).join('') : '<div class="para">Brak jadłospisu na ten dzień.</div>'}</div>`;
    }
    let rec = '';
    if (P.rec) {
      const rp = D.planFor(P.rec.k), rm = rp && rp.meals.find((x) => x.slot === P.rec.slot);
      if (rm) rec = dishOverlay({ dish: rm.dish, slot: rm.slot, sub: planDayLabel(P.rec.k), close: 'dprecclose', footer: `<button class="btn2 accent" style="flex:1;height:52px;font-size:16px;font-weight:600" data-a="dchange" data-k="${P.rec.k}" data-slot="${esc(rm.slot)}">Zmień posiłek</button>` });
      else P.rec = null;
    }
    const sheet = changeSheet();
    return `<main class="screen" style="position:relative">${topbar('Plan posiłków')}
      <div class="head-pad tight">
        <nav class="seg" role="tablist">${tabs.map(([v, l]) => `<button role="tab" class="${P.view === v ? 'on' : ''}" aria-selected="${P.view === v}" data-a="dplanview" data-v="${v}">${l}</button>`).join('')}</nav>
        <div class="navrow">
          <button class="iconbtn soft" data-a="dplannav" data-d="-1" aria-label="Poprzedni">${I.prev}</button>
          <div class="mid"><div class="big">${esc(navTitle)}</div>${navSub ? `<div class="small">${esc(navSub)}</div>` : ''}</div>
          <button class="iconbtn soft" data-a="dplannav" data-d="1" aria-label="Następny">${I.next}</button>
        </div>
      </div>
      <div class="dscroll" data-scroll="diet-plan">${body}</div>${rec}${sheet}</main>`;
  }

  // Okno „Zmień posiłek” – wspólne dla Planu posiłków i Listy zakupów (v9).
  function changeSheet() {
    const P = U.plan; let sheet = '';
    if (P.sheet) {
      const all = D.slotOptions(P.sheet.k, P.sheet.slot), opts = all.filter((o) => o.id === P.sheet.cur).concat(all.filter((o) => o.id !== P.sheet.cur));   // v52: bieżący posiłek na górze listy (makieta)
      const sel = P.sheet.pick;
      const anim = P.sheet.anim ? ' anim' : ''; P.sheet.anim = false;
      sheet = `<div class="sheet-wrap${anim}"><button class="sheet-scrim" data-a="dchangeclose" aria-label="Zamknij okno zmiany posiłku"></button>
        <div class="sheet" role="dialog" aria-modal="true" aria-label="Zmień posiłek">
          <div class="grab" aria-hidden="true"></div>
          <div style="display:flex;flex-direction:column;gap:3px"><h2>Zmień: ${esc(P.sheet.slot)}</h2><div style="font-size:13px;color:var(--muted)">${esc(planDayLabel(P.sheet.k))}</div></div>
          <div role="radiogroup" aria-label="Dostępne dania" class="optlist">${opts.map((o) => `<button class="sheet-opt${o.id === sel ? ' on' : ''}" role="radio" aria-checked="${o.id === sel}" data-a="dchangepick" data-dish="${o.id}">
            <span class="dot"></span><span style="display:flex;flex-direction:column;gap:2px"><span style="font-size:15px;font-weight:600">${esc(o.name)}</span><span style="font-size:13px;color:var(--muted)">${kcal(o.kcal)}${o.id === P.sheet.base ? ' · z jadłospisu na ten dzień' : ''}</span></span></button>`).join('')}</div>
          <div style="display:flex;gap:10px"><button class="btn-cancel" data-a="dchangeclose">Anuluj</button><button class="primary" data-a="dchangesave">Zapisz zmianę</button></div>
        </div></div>`;
    }
    return sheet;
  }

  // ---------- Lista zakupów ----------
  function viewShop() {
    const sh = D.shopping(), days = D.shopDays();
    const plans = days.map((k) => ({ k, p: D.planFor(k) }));
    if (!plans.some((x) => x.p)) return `<main class="screen">${topbar('Lista zakupów')}<div class="dscroll">${noPlan(D.menus().length ? 'W najbliższych 7 dniach nie obowiązuje żaden jadłospis.' : null)}</div></main>`;
    if (sh.stage === 'list') {
      const items = D.shopItems();
      const bought = sh.bought || {};
      const bn = items.filter((x) => bought[x.key]).length;
      const pct = items.length ? Math.round(100 * bn / items.length) : 0;
      const sorted = items.slice().sort((a, b) => (bought[a.key] ? 1 : 0) - (bought[b.key] ? 1 : 0) || a.name.localeCompare(b.name, 'pl'));
      const keys = D.shopSelected();
      const dayCount = new Set(keys.map((x) => x.split('|')[0])).size;
      const hn = (sh.hist || []).length, src = D.shopSource(), srcOpen = U.shop.srcOpen !== false;
      return `<main class="screen">${topbar('Lista zakupów')}
        <div class="dscroll" data-scroll="diet-shop-list">
          <div style="display:flex;align-items:center;gap:10px"><div style="flex:1;display:flex;flex-direction:column;gap:2px"><div style="font-family:var(--display);font-size:18px;font-weight:600">Do kupienia</div>
            <div style="font-size:13px;color:var(--muted)">${keys.length} ${C.plural(keys.length, 'posiłek', 'posiłki', 'posiłków')} z ${dayCount} ${dayCount === 1 ? 'dnia' : 'dni'}</div></div>
            <button class="shopundo${hn ? '' : ' off'}" data-a="dshopundo" aria-disabled="${!hn}" aria-label="${hn ? 'Cofnij ostatnie odhaczenie (' + hn + ' do cofnięcia)' : 'Nie ma czego cofać'}">${J.undo}<span>Cofnij (${hn})</span></button></div>
          <div><div style="display:flex;justify-content:space-between;font-size:12px;color:var(--muted);padding-bottom:6px"><span>Kupiono ${bn} z ${items.length}</span><span>${pct}%</span></div>
            <div class="bar"><div style="width:${pct}%"></div></div></div>
          ${window.Fin ? `<div style="display:flex;flex-direction:column;gap:6px"><button class="shopxpbtn" data-a="dshxp">${I.plus || ''}<span>Dodaj wydatek</span></button>
            ${U.shop.xpMsg ? `<div class="shopxpmsg" role="status">${esc(U.shop.xpMsg)}</div>` : ''}</div>` : ''}
          <div class="dcard tight shopsrc"><button class="shopsrch" data-a="dshopsrc" aria-expanded="${srcOpen}"><span>Lista z posiłków · ${keys.length} ${C.plural(keys.length, 'posiłek', 'posiłki', 'posiłków')} · ${dayCount} ${dayCount === 1 ? 'dzień' : 'dni'}</span><span class="chev">${srcOpen ? '▴' : '▾'}</span></button>
            ${srcOpen ? src.map((d) => `<div class="shopsrcday"><div class="dl">${esc(C.DAY_SHORT[C.parse(d.k).getDay()] + ' ' + C.dmy(d.k))}</div>${d.meals.map((m) => `<div class="ml"><span class="sl">${esc(m.slot)}</span><span class="mn">${esc(m.name)}</span></div>`).join('')}</div>`).join('') : ''}</div>
          <div class="dcard tight shoplist">${sorted.map((x) => `<button class="shoprow${bought[x.key] ? ' done' : ''}" role="checkbox" aria-checked="${!!bought[x.key]}" data-a="dbuy" data-key="${esc(x.key)}">
            <span class="cbox">${bought[x.key] ? I.check : ''}</span><span class="nm">${esc(x.name)}</span><span class="amt"><span>${D.fmtNum(x.grams)} g</span>${x.measure ? `<span class="meas">${esc(x.measure)}</span>` : ''}</span></button>`).join('')}</div>
        </div>
        <div class="footbar"><button class="btn2 accent" style="flex:1;height:52px" data-a="dshopback">Zmień wybór posiłków</button></div>${U.shop.xp ? shopXpDialog() : ''}</main>`;
    }
    D.shopPrune();   // usuń zaznaczenia z dni, które już minęły
    const sel = D.shopping().sel || {};
    let total = 0, allKeys = [];
    const rows = plans.map(({ k, p }) => {
      if (!p) return `<div class="dcard tight"><div class="dhead"><span>${esc(D.dayShort(k))}</span><span style="font-size:12px;color:var(--muted)">Brak jadłospisu</span></div></div>`;
      const keys = p.meals.map((x) => k + '|' + x.slot); allKeys = allKeys.concat(keys);
      const n = keys.filter((x) => sel[x]).length; total += n;
      const state = n === 0 ? 'none' : n === keys.length ? 'full' : 'part';
      const exp = !!U.shop.exp[k];
      return `<div class="dcard tight">
        <div class="shopday">
          <button class="tri ${state}" role="checkbox" aria-checked="${state === 'full' ? 'true' : state === 'part' ? 'mixed' : 'false'}" data-a="dshopday" data-k="${k}" aria-label="${esc(D.dayShort(k))}: zaznacz cały dzień"><span class="cbox">${state === 'full' ? I.check : state === 'part' ? '<i></i>' : ''}</span></button>
          <button class="shopexp" data-a="dshopexp" data-k="${k}" aria-expanded="${exp}" aria-label="${esc(D.dayShort(k))}: pokaż posiłki">
            <span style="flex:1;display:flex;flex-direction:column;gap:2px;text-align:left"><span style="font-size:15px;font-weight:500">${esc(C.DAY_SHORT[C.parse(k).getDay()] + ' ' + C.dmy(k))}</span><span style="font-size:12px;color:var(--muted)">${n} z ${keys.length} posiłków</span></span>
            <span style="color:var(--muted);display:flex">${exp ? J.up : J.down}</span></button>
        </div>
        ${exp ? p.meals.map((x) => { const key = k + '|' + x.slot, on = !!sel[key]; return `<div class="shopmrow"><button class="shopmeal" role="checkbox" aria-checked="${on}" data-a="dshopmeal" data-key="${esc(key)}" aria-label="${esc(x.slot + ': ' + x.dish.name)}">
            <span class="tri ${on ? 'full' : 'none'}"><span class="cbox">${on ? I.check : ''}</span></span><span style="display:flex;flex-direction:column;gap:2px;text-align:left;min-width:0"><span class="slot">${esc(x.slot)}${x.changed ? ' · zmieniony' : ''}</span><span style="font-size:14px">${esc(x.dish.name)}</span></span></button>
            <button class="pillbtn" style="margin:0;flex:none;padding:0 4px 0 4px" data-a="dchange" data-k="${k}" data-slot="${esc(x.slot)}" aria-label="${esc('Zmień posiłek: ' + x.slot + ', ' + D.dayShort(k))}"><span class="pill">Zmień</span></button></div>`; }).join('') : ''}
      </div>`;
    }).join('');
    const allSel = allKeys.length && allKeys.every((x) => sel[x]);
    return `<main class="screen" style="position:relative">${topbar('Lista zakupów')}
      <div class="dscroll" data-scroll="diet-shop">
        <div class="dhead"><div class="eyebrow">Dni i posiłki</div><button class="pillbtn" style="margin:0" data-a="dshopall"><span class="pill">${allSel ? 'Odznacz wszystko' : 'Zaznacz wszystko'}</span></button></div>
        ${rows}
      </div>
      <div class="footbar"><button class="primary" data-a="dshopgen"${total ? '' : ' disabled'}>${total ? 'Generuj listę z ' + total + ' ' + C.plural(total, 'posiłku', 'posiłków', 'posiłków') : 'Zaznacz posiłki'}</button></div>${changeSheet()}</main>`;
  }

  // ---------- Dziennik ----------
  // ---------- v43 (makieta v204): karta „Bilans dnia” w Dzienniku (zakładka Dzień) ----------
  const kc = (n) => D.fmtNum(Math.abs(n), 0);
  const sgK = (n) => (n < 0 ? '−' : '') + kc(n);
  function balCard(k, T) {
    const b = D.balance(k), Jn = U.journal, ate = b.eat + (b.out || 0), mx = Math.max(ate, b.burn, 1);   // v55: Zjedzone = dania z ✓ + produkty poza jadłospisem
    const trN = (n) => C.plural(n, 'trening', 'treningi', 'treningów');
    let week = '';
    if (Jn.balWeek) {
      const rows = [];
      for (let i = 0; i < 7; i++) {
        const d = C.addDays(k, -i), x = D.balance(d), xa = x.eat + (x.out || 0);
        rows.push(`<button class="jbalrow${d === k ? ' on' : ''}" data-a="djbalday" data-k="${d}" aria-label="${esc('Przejdź do dnia ' + D.dayShort(d))}"><span style="flex:1;min-width:0">${esc(D.dayShort(d))}</span><span class="e">${xa ? kc(xa) : '—'}</span><span class="b">${x.burn ? kc(x.burn) : '—'}</span><span class="n">${x.has ? sgK(x.net) : '—'}</span></button>`);
      }
      week = `<div class="jbalweek"><div class="jbalhead" aria-hidden="true"><span style="flex:1">Dzień</span><span class="e">Zjedz.</span><span class="b">Polar</span><span class="n">Bilans</span></div>${rows.join('')}</div>`;
    }
    return `<div class="dcard jbal"><div class="dhead"><div class="eyebrow">Bilans dnia</div>${b.has ? '<div style="font-size:12px;color:var(--muted)">kcal</div>' : ''}</div>
        ${b.has ? `<div class="jbalv"><div><span>Zjedzone</span><b style="color:var(--coral)">${kc(ate)}</b></div><div><span>Spalone (Polar)</span><b style="color:var(--violet)">${kc(b.burn)}</b></div><div><span>Bilans</span><b>${sgK(b.net)}</b></div></div>
          <div class="jbalbars" aria-hidden="true"><div><i style="width:${Math.round(100 * ate / mx)}%;background:var(--coral)"></i></div><div><i style="width:${Math.round(100 * b.burn / mx)}%;background:var(--violet)"></i></div></div>
          ${b.out ? `<div class="jbalout"><span>Poza jadłospisem (w „Zjedzone”)</span><b>+${kc(b.out)} kcal</b></div>` : ''}
          <div style="font-size:12px;color:var(--muted);line-height:1.4">${esc((b.out ? 'Z produktów poza jadłospisem: ' + kc(b.out) + ' kcal. ' : '') + (b.nEaten ? 'Zjedzone posiłki: ' + b.nEaten + ' z ' + b.nMeals + '.' : 'Brak zaznaczonych posiłków.') + ' ' + (b.nPolar ? b.nPolar + ' ' + trN(b.nPolar) + ' Polar.' : 'Brak treningów Polar tego dnia.'))}</div>`
          : '<div style="font-size:13px;color:var(--muted);padding:4px 0">Zaznacz zjedzone posiłki, dodaj wpis z produktu lub zsynchronizuj trening z Polar, a bilans pojawi się tutaj.</div>'}
        <div style="font-size:12px;color:var(--dim);line-height:1.4">Bilans = kcal z zaznaczonych posiłków minus kcal spalone w treningach z Polar. Polar nie liczy podstawowej przemiany materii, więc to nie jest pełny bilans energii z całego dnia. Do „Zjedzone” wchodzą też odstępstwa dodane z produktu (poza jadłospisem). Odstępstwa wpisane samym tekstem nie mają kcal i nie są wliczone.</div>
        <button class="jbalbtn" data-a="djbalweek" aria-expanded="${!!Jn.balWeek}"><span>Ostatnie dni</span><span style="color:var(--accent);font-size:13px">${Jn.balWeek ? 'Ukryj' : 'Pokaż 7 dni'}</span></button>
        ${week}</div>`;
  }

  function viewJournal() {
    const Jn = U.journal, T = today();
    if (!Jn.k) Jn.k = T;
    // v25 (makieta 03.11.2026): domyślnie od najstarszego wpisu w dzienniku (oznaczenia, odstępstwa, aktywność), dopóki nie wybierzesz dnia.
    if (!Jn.fromUser) { const f0 = D.firstJournalDay(); Jn.from = f0 && f0 <= T ? f0 : T; }
    const tabs = [['day', 'Dzień'], ['stats', 'Statystyki']];
    let body;
    if (Jn.tab === 'day') {
      const k = Jn.k, p = D.planFor(k), j = D.jday(k);
      const eaten = Object.values(j.meals).filter((x) => x === 'eaten').length;
      // v31: wpis z aktywności cyklicznych (bez usuwania) + wpisy ręczne; suma liczy oba.
      const allActs = D.dayActs(k);
      const mins = allActs.reduce((t, a) => t + (a.min || 0), 0), kms = allActs.reduce((t, a) => t + (a.km || 0), 0);
      const aC = actCheck(Jn);   // v70 (N16, N18)
      const actTotal = (mins || kms) ? 'Razem ' + [mins ? mins + ' min' : '', kms ? D.fmtNum(kms) + ' km' : ''].filter(Boolean).join(' · ') : '';
      body = `<div class="navrow" style="margin:-4px 0 -11px">
          <button class="iconbtn soft" data-a="djnav" data-d="-1" aria-label="Poprzedni dzień">${I.prev}</button>
          <div class="mid"><div class="big">${esc(planDayLabel(k))}</div><div class="small">${k === T ? 'Dziś' : 'Minione dni'}</div></div>
          <button class="iconbtn soft" data-a="djnav" data-d="1" aria-label="Następny dzień"${k >= T ? ' disabled' : ''}>${I.next}</button></div>
        <div class="dcard tight"><div class="dhead"><div class="eyebrow">Posiłki</div>${p ? `<div style="font-size:12px;color:var(--muted)">Zjedzone ${eaten} z ${p.meals.length}</div>` : ''}</div>
          ${p ? p.meals.map((x) => { const st = j.meals[x.slot]; return `<div class="jmeal">
            <button class="jrecbtn" data-a="djrec" data-slot="${esc(x.slot)}" aria-label="${esc('Pokaż przepis: ' + x.slot + ', ' + x.dish.name)}"><span class="jrc"><span class="slot">${esc(x.slot)}</span><span style="font-size:14px;line-height:1.3">${esc(x.dish.name)}</span><span style="font-size:11px;color:var(--muted)">Pokaż przepis</span></span><span style="flex:none;color:var(--dim);display:flex">${J.chevS}</span></button>
            <button class="jbtn eat${st === 'eaten' ? ' on' : ''}" data-a="djmark" data-slot="${esc(x.slot)}" data-v="eaten" aria-pressed="${st === 'eaten'}" aria-label="${esc(x.slot)}: zjedzone">${J.check}</button>
            <button class="jbtn skip${st === 'skipped' ? ' on' : ''}" data-a="djmark" data-slot="${esc(x.slot)}" data-v="skipped" aria-pressed="${st === 'skipped'}" aria-label="${esc(x.slot)}: pominięte">${J.x}</button></div>`; }).join('')
          : '<div class="para" style="padding:8px 0">Brak jadłospisu na ten dzień.</div>'}</div>
        <div class="dcard"><div class="eyebrow">Odstępstwa od diety</div>
          ${j.devs.length ? j.devs.map((e) => `<div class="jentry${Jn.devEdit === e.id ? ' editing' : ''}"><div style="flex:1">${esc(e.text)}</div>${penBtn('djdeved', e.id, e.text, Jn.devEdit === e.id)}<button class="iconbtn soft" data-a="djdevdel" data-id="${e.id}" aria-label="Usuń wpis: ${esc(e.text)}">${J.trash}</button></div>`).join('') : (j.prods.length ? '' : '<div class="para">Brak odstępstw tego dnia. Dodaj je w polu poniżej.</div>')}
          ${window.ProdUI ? window.ProdUI.journalRows(k) : ''}
          ${Jn.devEdit ? `<div class="jedbar"><span>Edytujesz odstępstwo</span><button data-a="djdevedno">Anuluj edycję</button></div>` : ''}
          <div class="jadd"><input class="quick${devBad(Jn) ? ' fmtbad' : ''}" type="text" maxlength="${TXT_MAX}" aria-label="Opis odstępstwa" placeholder="Np. pizza zamiast kolacji" value="${esc(Jn.dev)}" data-in="diet-dev" data-key="diet-dev"><button class="plus" data-a="djdevadd" aria-label="${Jn.devEdit ? 'Zapisz zmiany odstępstwa' : 'Dodaj odstępstwo'}">${Jn.devEdit ? J.check : J.plus}</button></div>
          <div class="fmtmsg" id="devmsg" role="alert"${devBad(Jn) ? '' : ' hidden'}>${esc(AMSG.dev)}</div>
          ${window.ProdUI ? window.ProdUI.journalBtn() : ''}</div>
        <div class="dcard"><div class="dhead"><div class="eyebrow">Aktywność fizyczna</div>${actTotal ? `<div style="font-size:12px;color:var(--muted)">${actTotal}</div>` : ''}</div>${window.TrainRec ? window.TrainRec.polNote(!!actTotal && allActs.some((a) => a.polar && (a.min || a.km))) : ''}
          ${allActs.length ? allActs.map((e) => { const t = D.actText(e, ' · '); if (e.auto) return `<div class="jentry"><div style="flex:1;display:flex;flex-direction:column;gap:2px;padding:4px 0"><div>${esc(t)}</div><div class="jauto">${J.rep}<span>${e.str ? 'Z treningu siłowego (dane z Polar Flow dołączone do treningu)' : e.polar ? 'Z treningu Polar (synchronizacja)' : 'Z aktywności cyklicznych (zmienisz w Treningu lub w planie dnia)'}</span></div></div></div>`; return `<div class="jentry${Jn.actEdit === e.id ? ' editing' : ''}"><div style="flex:1">${esc(t)}</div>${penBtn('djacted', e.id, t, Jn.actEdit === e.id)}<button class="iconbtn soft" data-a="djactdel" data-id="${e.id}" aria-label="Usuń wpis: ${esc(t)}">${J.trash}</button></div>`; }).join('') : '<div class="para">Brak aktywności tego dnia. Dodaj ją w polach poniżej.</div>'}
          ${Jn.actEdit ? `<div class="jedbar"><span>Edytujesz aktywność</span><button data-a="djactedno">Anuluj edycję</button></div>` : ''}
          <input class="quick${aC.nameBad ? ' fmtbad' : ''}" style="flex:none" type="text" maxlength="${TXT_MAX}" aria-label="Rodzaj aktywności (wymagane)" placeholder="Rodzaj, np. spacer" value="${esc(Jn.actName)}" data-in="diet-actname">
          <div class="jadd"><input class="quick${aC.minBad ? ' fmtbad' : ''}" type="text" inputmode="decimal" maxlength="5" aria-label="Czas w minutach (opcjonalnie)" placeholder="Czas (min)" value="${esc(Jn.actMin)}" data-in="diet-actmin">
            <input class="quick${aC.kmBad ? ' fmtbad' : ''}" type="text" inputmode="decimal" maxlength="6" aria-label="Dystans w kilometrach (opcjonalnie)" placeholder="Dystans (km)" value="${esc(Jn.actKm)}" data-in="diet-actkm">
            <button class="plus${Jn.actName.trim() && aC.ok ? '' : ' off'}" data-a="djactadd" aria-disabled="${!(Jn.actName.trim() && aC.ok)}" aria-label="${Jn.actEdit ? 'Zapisz zmiany aktywności' : 'Dodaj aktywność'}">${Jn.actEdit ? J.check : J.plus}</button></div>
          <div class="fmtmsg" id="actmsg" role="alert"${aC.msgs.length ? '' : ' hidden'}>${actMsgHtml(aC)}</div>
          <div style="font-size:12px;line-height:1.4;color:var(--dim)">Wymagany jest tylko rodzaj aktywności. Czas i dystans są opcjonalne. Wpis zmienisz ołówkiem. Wykonane aktywności cykliczne dopisują się same jako jeden wpis sumaryczny.</div></div>`;
      body += balCard(k, T);
    } else {
      const s = D.stats(Jn.from, T);
      const SORTS = [['skipped-desc', 'Najczęściej pomijane'], ['skipped-asc', 'Najmniej pomijane'], ['eaten-desc', 'Najczęściej zjedzone'], ['eaten-asc', 'Najmniej zjedzone']];
      const [f, dir] = Jn.sort.split('-');
      const items = s.items.slice().sort((a, b) => (dir === 'desc' ? b[f] - a[f] : a[f] - b[f]) || a.name.localeCompare(b.name, 'pl'));
      const pct = (s.eaten + s.skipped) ? Math.round(100 * s.eaten / (s.eaten + s.skipped)) + '%' : '–';
      body = `<div class="ddrop">
          <button class="select" data-a="djfrom" aria-haspopup="dialog" aria-expanded="${Jn.fromOpen}"><span><span style="color:var(--muted)">Od dnia: </span>${esc(D.dateLong(Jn.from))}</span><span style="color:var(--muted);display:flex">${Jn.fromOpen ? J.up : J.down}</span></button>
          ${Jn.fromOpen ? calendar('jfrom', Jn.from, { max: T, label: 'Wybierz dzień początkowy' }) : ''}</div>
        <div class="tiles"><div class="tile"><div class="v" style="color:var(--ok)">${s.eaten}</div><div>Zjedzone</div></div>
          <div class="tile"><div class="v" style="color:var(--danger)">${s.skipped}</div><div>Pominięte</div></div>
          <div class="tile"><div class="v">${pct}</div><div>Realizacja</div></div></div>
        <div class="dhead"><div class="eyebrow">Każdy posiłek</div></div>
        <div class="ddrop"><button class="select" data-a="djsort" aria-haspopup="listbox" aria-expanded="${Jn.sortOpen}"><span><span style="color:var(--muted)">Sortuj: </span>${SORTS.find((x) => x[0] === Jn.sort)[1]}</span><span style="color:var(--muted);display:flex">${Jn.sortOpen ? J.up : J.down}</span></button>
          ${Jn.sortOpen ? `<div class="options" role="listbox" aria-label="Sortowanie statystyk">${SORTS.map(([v, l]) => `<button role="option" aria-selected="${Jn.sort === v}" data-a="djsortpick" data-v="${v}"><span class="${Jn.sort === v ? 'on' : ''}">${l}</span>${Jn.sort === v ? `<span style="color:var(--accent);display:flex">${J.check}</span>` : ''}</button>`).join('')}</div>` : ''}</div>
        ${items.length ? items.map((x) => { const tot = x.eaten + x.skipped; return `<div class="dcard statrow">
            <div style="display:flex;flex-direction:column;gap:2px"><div class="slot">${esc(x.slots.join(', '))}</div><div style="font-size:14px;line-height:1.3">${esc(x.name)}</div></div>
            <div class="sbar"><div class="e" style="width:${tot ? 100 * x.eaten / tot : 0}%"></div><div class="s" style="width:${tot ? 100 * x.skipped / tot : 0}%"></div></div>
            <div style="display:flex;justify-content:space-between;font-size:12px"><span style="color:var(--ok)">Zjedzone: ${x.eaten}×</span><span style="color:var(--danger)">Pominięte: ${x.skipped}×</span></div></div>`; }).join('')
          : '<div class="para" style="text-align:center;padding:12px 0">Oznacz posiłki w dzienniku, a pojawią się tutaj.</div>'}`;
    }
    // v13: przepis posiłku z dziennika – pełny ekran jak w Planie posiłków, bez „Zmień posiłek”.
    let rec = '';
    if (Jn.tab === 'day' && Jn.rec) {
      const rp = D.planFor(Jn.k), rm = rp && rp.meals.find((x) => x.slot === Jn.rec);
      if (rm) rec = dishOverlay({ dish: rm.dish, slot: rm.slot, sub: planDayLabel(Jn.k), close: 'djrecclose', footer: `<button class="btn2 accent" style="flex:1;height:52px;font-size:16px;font-weight:600" data-a="djrecclose">Wróć do dziennika</button>` });
      else Jn.rec = null;
    }
    return `<main class="screen" style="position:relative">${topbar('Dziennik')}
      <div class="head-pad tight"><nav class="seg" role="tablist">${tabs.map(([v, l]) => `<button role="tab" class="${Jn.tab === v ? 'on' : ''}" aria-selected="${Jn.tab === v}" data-a="djtab" data-v="${v}">${l}</button>`).join('')}</nav></div>
      <div class="dscroll" data-scroll="diet-journal-${Jn.tab}">${body}</div>${rec}${Jn.tab === 'day' && window.ProdUI ? window.ProdUI.sheet() : ''}</main>`;
  }

  // ---------- v70 (N16–N18): ścisły zapis liczb: Waga i aktywność ----------
  // Waga: do 1 miejsca po przecinku, 20–400 kg. Zły zapis i zakres: komunikat pod polem, ramka, zapis zablokowany.
  const WMSG_F = 'Waga: wpisz np. 72 albo 72,4.', WMSG_R = 'Waga: 20–400 kg.';
  function weightInfo(t) {
    const fmt = D.fmtBadNum(t, 1), cur = fmt ? NaN : (D.sNum(t, 1) === null ? NaN : D.sNum(t, 1));
    return { fmt, cur, msg: fmt ? WMSG_F : (!isNaN(cur) && (cur < 20 || cur > 400) ? WMSG_R : '') };
  }
  // Aktywność: czas 1–600 min (liczba całkowita) albo puste, dystans 0,1–999,9 km (wpis do 2 miejsc, zapis zaokrąglony do 0,1) albo puste.
  // Wpis zapisany wcześniej (edycja ołówkiem) z niezmienionym polem jest przyjmowany bez zmian.
  const AMSG = { minF: 'Czas: liczba całkowita minut (np. 45).', minR: 'Czas: 1–600 min (puste = brak).', kmF: 'Dystans: cyfry, ewentualnie przecinek i do 2 miejsc po przecinku (np. 5,25). Zapisze się zaokrąglony do 0,1 km.', kmR: 'Dystans: 0,1–999,9 km (puste = brak).', name: 'Rodzaj: najwyżej 60 znaków.', dev: 'Odstępstwo: najwyżej 60 znaków.' };
  const TXT_MAX = 60;   // v76 (D4): odstępstwo (tekst) i rodzaj aktywności
  function actCheck(Jn) {
    const s1 = String(Jn.actMin).trim(), s2 = String(Jn.actKm).trim(), o = Jn.actEdit && Jn.actOrig ? Jn.actOrig : {};
    const r = { min: 0, km: 0, minBad: false, kmBad: false, nameBad: false, msgs: [] };
    // v76 (D4): wpis zapisany wcześniej z dłuższym rodzajem przyjmowany bez zmiany pola; po zmianie limit 60
    if (Jn.actName.trim().length > TXT_MAX && !(Jn.actEdit && Jn.actOrig && Jn.actName === Jn.actOrig.name)) { r.nameBad = true; r.msgs.push(AMSG.name); }
    if (s1 !== '') {
      if (s1 === o.min) r.min = Math.round(parseFloat(s1.replace(',', '.'))) || 0;
      else { const v = D.sNum(s1, 0); if (v === null) { r.minBad = true; r.msgs.push(AMSG.minF); } else if (v < 1 || v > 600) { r.minBad = true; r.msgs.push(AMSG.minR); } else r.min = v; }
    }
    if (s2 !== '') {
      if (s2 === o.km) r.km = Math.round(parseFloat(s2.replace(',', '.')) * 100) / 100 || 0;
      else { const v = D.sNum(s2, 2); if (v === null) { r.kmBad = true; r.msgs.push(AMSG.kmF); } else if (v < 0.1 || v > 999.9) { r.kmBad = true; r.msgs.push(AMSG.kmR); } else r.km = Math.round(v * 10) / 10; }
    }
    r.ok = !r.minBad && !r.kmBad && !r.nameBad;
    return r;
  }
  const actMsgHtml = (r) => r.msgs.map((m) => '<div>' + esc(m) + '</div>').join('');
  function actLive() {
    const Jn = U.journal, r = actCheck(Jn), mi = document.querySelector('[data-in="diet-actmin"]'), ki = document.querySelector('[data-in="diet-actkm"]');
    if (mi) mi.classList.toggle('fmtbad', r.minBad);
    if (ki) ki.classList.toggle('fmtbad', r.kmBad);
    const ni = document.querySelector('[data-in="diet-actname"]'); if (ni) ni.classList.toggle('fmtbad', r.nameBad);
    const m = document.getElementById('actmsg'); if (m) { m.innerHTML = actMsgHtml(r); m.hidden = !r.msgs.length; }
    const b = document.querySelector('[data-a=djactadd]'), off = !Jn.actName.trim() || !r.ok;
    if (b) { b.classList.toggle('off', off); b.setAttribute('aria-disabled', String(off)); }
  }
  // v76 (D4): odstępstwo – limit 60 znaków; wpis zapisany wcześniej z dłuższym tekstem przyjmowany bez zmiany pola
  const devBad = (Jn) => Jn.dev.trim().length > TXT_MAX && !(Jn.devEdit && Jn.dev === Jn.devOrig);
  function devLive() {
    const Jn = U.journal, bad = devBad(Jn), i = document.querySelector('[data-in="diet-dev"]'), m = document.getElementById('devmsg');
    if (i) i.classList.toggle('fmtbad', bad);
    if (m) m.hidden = !bad;
  }

  // ---------- Waga ----------
  const wSign = (v) => (v > 0 ? '+' : v < 0 ? '−' : '') + D.fmtNum(Math.abs(v), 1);
  // v73 (N27): porównanie z poprzednim wpisem i wartość startowa pola – wspólne dla widoku i odświeżania bez przerysowania
  const wPrev = () => D.weights().filter((x) => x.k < today()).slice(-1)[0];
  function wDefault() { const e = D.weights().find((x) => x.k === today()) || wPrev(); return e ? D.fmtNum(e.kg, 1) : ''; }
  function wDeltaHtml(cur) {
    const prev = wPrev(); let text = '', sub = 'pierwszy wpis';
    if (prev && !isNaN(cur)) { const dl = Math.round((cur - prev.kg) * 10) / 10; text = dl === 0 ? 'bez zmian' : wSign(dl) + ' kg'; sub = 'względem ' + C.dmy(prev.k) + ' (' + D.fmtNum(prev.kg, 1) + ' kg)'; }
    return `<div class="t" style="color:${text && text !== 'bez zmian' ? 'var(--accent)' : '#C9D3DF'}">${esc(text)}</div><div class="s">${esc(sub)}</div>`;
  }
  // v73 (N27): pole Wagi nie przerysowuje ekranu – inaczej przycisk znika w trakcie dotknięcia i dotknięcie przepada
  function wLive(el) {
    const wi = weightInfo(el.value), m = document.getElementById('wmsg'), b = document.getElementById('wsave'), d = document.querySelector('.wdelta'), okb = document.querySelector('.wrow ~ .okbox');
    el.classList.toggle('fmtbad', !!wi.msg); if (m) { m.textContent = wi.msg; m.hidden = !wi.msg; }
    if (b) { b.classList.toggle('dim', !!wi.msg); b.setAttribute('aria-disabled', String(!!wi.msg)); b.disabled = isNaN(wi.cur) && !wi.msg; }
    if (d) d.innerHTML = wDeltaHtml(wi.cur);
    if (okb) okb.remove();
  }
  function viewWeight() {
    const W = U.weight, T = today(), list = D.weights();
    const todayE = list.find((x) => x.k === T);
    if (W.kg === '') W.kg = wDefault();
    const wi = weightInfo(W.kg), cur = wi.cur;
    // Wykres
    let chart = '<div class="para">Brak wpisów. Wpisz wagę powyżej i zapisz.</div>';
    if (list.length) {
      const min = Math.min(...list.map((x) => x.kg)), max = Math.max(...list.map((x) => x.kg));
      const lo = Math.floor(min - 0.5), hi = Math.ceil(max + 0.5), H = 176, pad = 14, step = 56, Y0 = 40, Y1 = 146;
      const w = Math.max(300, 28 + (list.length - 1) * step + 28);
      const y = (kg) => Y1 - (Y1 - Y0) * (kg - lo) / ((hi - lo) || 1);
      const pts = list.map((e, i) => [28 + i * step, y(e.kg)]);
      const grid = [hi, (hi + lo) / 2, lo];
      const ti = W.tip != null && W.tip < list.length ? W.tip : list.length - 1, tip = list[ti];   // v20: domyślnie zaznaczony ostatni pomiar
      chart = `<div class="wchart fchart" style="--wyw:${A.axisW(grid.map((g) => D.fmtNum(g, 1)))}px">
        <div class="wy" aria-hidden="true">${grid.map((g) => `<div style="top:${y(g) - 8}px">${D.fmtNum(g, 1)}</div>`).join('')}</div>
        <div class="wscroll" tabindex="0" aria-label="Wykres wagi, przewijany w poziomie" data-scroll="diet-wchart" data-autoend="1">
          <div style="position:relative;width:${w}px;height:${H}px">
            ${grid.map((g) => `<div class="wgrid" style="top:${y(g)}px"></div>`).join('')}
            <svg width="${w}" height="${H}" viewBox="0 0 ${w} ${H}" aria-hidden="true" style="position:absolute;inset:0">${A.chartLine(pts.map((p) => p.join(',')).join(' '), H, 'var(--accent)')}</svg>
            ${tip ? A.chartTip(pts[ti][0], pts[ti][1], w, esc(C.dmy(tip.k)) + (tip.k === T ? ' (dziś)' : ''), D.fmtNum(tip.kg, 1) + ' kg') : ''}
            ${pts.map((p, i) => `<button class="wdot${ti === i ? ' on' : ''}" style="left:${p[0] - 14}px;top:${p[1] - 14}px" data-a="dwtip" data-i="${i}" aria-label="${esc(C.dmy(list[i].k) + ': ' + D.fmtNum(list[i].kg, 1) + ' kg')}"><span></span></button>`).join('')}
          </div></div>
        <div style="display:flex;justify-content:space-between;font-size:11px;color:var(--muted)"><span>${esc(C.dmy(list[0].k))}</span><span>${list[list.length - 1].k === T ? 'dziś' : esc(C.dmy(list[list.length - 1].k))}</span></div>
      </div>`;
    }
    const first = list[0];
    const chartSub = list.length > 1 ? 'Od ' + C.dmy(first.k) + ' · ' + wSign(Math.round((list[list.length - 1].kg - first.kg) * 10) / 10) + ' kg' : 'brak wcześniejszych wpisów';
    const hist = list.slice().reverse().map((e, i, arr) => {
      const older = arr[i + 1];
      const dl = older ? Math.round((e.kg - older.kg) * 10) / 10 : null;
      const cls = dl == null || dl === 0 ? '' : dl < 0 ? 'down' : 'up';
      return `<div class="whist"><div style="flex:1;min-width:0">${esc(C.dmy(e.k))}${e.k === T ? ' (dziś)' : ''}</div><div style="font-family:var(--display);font-weight:600">${D.fmtNum(e.kg, 1)} kg</div>
        <div class="wdl ${cls}">${dl == null ? 'pierwszy' : dl === 0 ? 'bez zmian' : wSign(dl) + ' kg'}</div>
        <button class="iconbtn soft wdel" data-a="dwdel" data-k="${e.k}" aria-label="Usuń wpis wagi z ${esc(C.dmy(e.k))}">${A.svg(16, 2, '<path d="M6 6l12 12M18 6 6 18"></path>')}</button></div>`;
    }).join('');
    return `<main class="screen">${topbar('Waga')}
      <div class="dscroll" data-scroll="diet-weight">
        <div class="dcard accent"><div class="dhead"><div class="eyebrow">Waga na dziś</div><div style="font-size:12px;color:var(--muted)">${esc(D.dayShort(T, true))}</div></div>
          <div class="wrow"><button class="round" data-a="dwstep" data-d="-1" aria-label="Zmniejsz o 0,1 kg">−</button>
            <div style="display:flex;align-items:baseline;gap:6px"><input class="wkg${wi.msg ? ' fmtbad' : ''}" type="text" inputmode="decimal" maxlength="5" aria-label="Waga w kilogramach" placeholder="0,0" value="${esc(W.kg)}" data-in="diet-kg"><span style="color:var(--muted)">kg</span></div>
            <button class="round" data-a="dwstep" data-d="1" aria-label="Zwiększ o 0,1 kg">+</button></div>
          <div class="fmtmsg" id="wmsg" role="alert"${wi.msg ? '' : ' hidden'}>${esc(wi.msg)}</div>
          <div class="wdelta">${wDeltaHtml(cur)}</div>
          <button class="primary${wi.msg ? ' dim' : ''}" id="wsave" style="flex:none" data-a="dwsave" aria-disabled="${!!wi.msg}"${isNaN(cur) && !wi.msg ? ' disabled' : ''}>${todayE ? 'Zaktualizuj wpis na dziś' : 'Zapisz wagę na dziś'}</button>
          ${W.saved ? `<div class="okbox" role="status">${I.ok}<span>Zapisano wpis na dziś</span></div>` : ''}</div>
        <div class="dcard"><div class="dhead"><div class="eyebrow">Wykres</div><div style="font-size:12px;color:var(--muted)">${esc(chartSub)}</div></div>${chart}</div>
        <div class="dcard tight"><button class="bhhead" data-a="dwhist" aria-expanded="${!!W.histOpen}"><span class="eyebrow" style="text-align:left">Historia wpisów</span><span class="cnt">${list.length} ${C.plural(list.length, 'wpis', 'wpisy', 'wpisów')}<span class="frot${W.histOpen ? ' up' : ''}" style="display:flex">${A.svg(20, 2, '<path d="m6 9 6 6 6-6"></path>')}</span></span></button>${W.histOpen ? (hist || '<div class="para">Brak wpisów.</div>') : ''}</div>
      </div></main>`;
  }

  // v32: ołówek wpisu Dziennika (edytowany wpis – w kolorze akcentu)
  const penBtn = (a, id, t, on) => `<button class="iconbtn soft jpen${on ? ' on' : ''}" data-a="${a}" data-id="${id}" aria-label="${esc('Edytuj wpis: ' + t)}"${on ? ' aria-pressed="true"' : ''}>${J.pen}</button>`;
  // ---------- Ustawienia: eksport i import diety ----------
  // v31: zakres dziennika – od pierwszego wpisu (domyślnie; bez wpisów – dziś) albo od wybranego dnia.
  function expRange() { const St = U.settings, T = today(); if (St.expMode === 'day') return { from: St.expFrom, first: false }; const f = D.firstJournalDay(); return { from: f && f <= T ? f : T, first: !!(f && f <= T) }; }
  function settingsSections() {
    const St = U.settings, T = today();
    if (!St.expFrom) St.expFrom = C.addDays(T, -6);
    if (!St.expMode) St.expMode = 'first';   // v31: domyślnie od pierwszego wpisu
    const rg = expRange(), nB = D.bodyCount(St.bodyOnly ? rg.from : null, T), nDays = C.diffDays(rg.from, T) + 1;
    // v9: import i eksport diety w jednej zwijanej pozycji (najpierw Import, potem Eksport), domyślnie zwinięte.
    const open = !!St.open;
    return `<section class="scard sgroup">
        <button class="sghead" data-a="dsetgroup" aria-expanded="${open}"><span class="sgico coral">${A.svg(22, 1.8, '<path d="M12 3v12"></path><path d="m7 10 5 5 5-5"></path><path d="M5 20h14"></path>')}</span>
          <span class="sgtxt"><span>Dieta: import i eksport</span><span>Jadłospis z pliku PDF · dziennik do .xlsx</span></span><span class="frot${open ? ' up' : ''}">${J.down}</span></button>
        ${open ? `<div class="sgbody">
          <div class="sgpart">
        <div class="eyebrow">Import diety</div>
        <div class="para" style="line-height:1.45">Wczytaj jadłospis z pliku PDF. Przed dodaniem wskażesz, który dzień diety z pliku jest pierwszym. Każdy plik dodaje nowy jadłospis do listy „Dieta – Jadłospisy” ze statusem „Nieaktywny”. Możesz importować kolejne pliki w dowolnym momencie. Aplikacja nie przechowuje listy zaimportowanych plików.</div>
        <button class="bigbtn" data-a="dpickpdf"${St.busy ? ' disabled' : ''}>${J.file}<span class="two"><span>Wybierz plik PDF…</span><span>Tylko pliki .pdf</span></span></button>
        <input id="dietPdf" class="sr-only" type="file" accept="application/pdf,.pdf" data-in="diet-pdf" tabindex="-1" aria-hidden="true">
        ${St.pending ? `<div class="pending"><div class="pdfb">PDF</div><div style="flex:1;min-width:0"><div class="fname">${esc(St.pending.name)}</div><div style="font-size:12px;color:var(--muted)">${sizeTxt(St.pending.size)} · ${St.busy ? 'odczytuję…' : 'gotowy do importu'}</div></div></div>
          <div style="display:flex;gap:10px"><button class="btn-cancel small" data-a="dimpcancel"${St.busy ? ' disabled' : ''}>Anuluj</button><button class="primary" style="height:48px" data-a="dimport" aria-haspopup="dialog"${St.busy ? ' disabled' : ''}>${St.busy ? 'Odczytuję plik…' : 'Importuj jadłospis'}</button></div>` : ''}
        ${St.impMsg ? `<div class="okbox" role="status">${St.impErr ? I.warn : I.ok}<span>${esc(St.impMsg)}${St.impErr ? '' : ' <a href="#/diet/menus" style="color:var(--accent);font-weight:600">Otwórz listę jadłospisów</a>'}</span></div>` : ''}
          </div>
          <div class="sgsep"></div>
          <div class="sgpart">
        <div class="eyebrow">Eksport diety</div>
        <div class="para" style="line-height:1.45">Plik .xlsx z trzema arkuszami. „Dziennik”: wiersz na dzień – data, dzień tygodnia, dla każdego posiłku dwie kolumny (zjedzone: 1, niezjedzone: 0, brak danych: puste oraz nazwa posiłku), odstępstwa od diety i aktywności fizyczne (każdy wpis to jedna wartość, wpisy oddzielone średnikiem). „Skład ciała”: domyślnie wszystkie wprowadzone wyniki. „Produkty”: baza produktów z telefonu (kod EAN, nazwa, kcal na 100 g lub 100 ml, masa sztuki, źródło).</div>
        <div class="seg small" role="radiogroup" aria-label="Początek zakresu dziennika">${[['first', 'Od pierwszego wpisu'], ['day', 'Od wybranego dnia']].map(([v, l]) => `<button role="radio" aria-checked="${St.expMode === v}" class="${St.expMode === v ? 'on' : ''}" data-a="dexpmode" data-v="${v}">${l}</button>`).join('')}</div>
        ${St.expMode === 'day' ? `<div class="ddrop"><button class="select" data-a="dexpcal" aria-haspopup="dialog" aria-expanded="${St.calOpen}"><span><span style="color:var(--muted)">Od dnia (włącznie): </span>${esc(D.dateLong(St.expFrom))}</span><span style="color:var(--muted);display:flex">${St.calOpen ? J.up : J.down}</span></button>
          ${St.calOpen ? calendar('exp', St.expFrom, { max: T, label: 'Eksport od dnia' }) : ''}</div>` : ''}
        <div style="font-size:12px;color:var(--muted)">Dziennik: od ${esc(D.dateLong(rg.from))}${rg.first ? ' (pierwszy wpis)' : ''} do dziś (${esc(D.dateLong(T))}) · ${nDays} ${C.plural(nDays, 'dzień', 'dni', 'dni')}</div>
        <button class="tbw" role="checkbox" aria-checked="${!!St.bodyOnly}" data-a="dexpbody"><span class="bx cy${St.bodyOnly ? ' on' : ''}" aria-hidden="true">${St.bodyOnly ? J.check : ''}</span><span>Skład ciała tylko z zakresu dziennika</span></button>
        <div style="font-size:12px;color:var(--muted);margin-top:-6px">Arkusz „Skład ciała”: ${St.bodyOnly ? 'pomiary z zakresu dziennika' : 'wszystkie wprowadzone wyniki'} – ${nB} ${C.plural(nB, 'pomiar', 'pomiary', 'pomiarów')}.</div>
        <div class="expex"><div class="eyebrow">Arkusz „Dziennik” – przykład</div>
          <div class="expscroll"><table><tr><th>Data</th><th>Dzień</th><th>I śn. zjedzone</th><th>I śniadanie</th><th>II śn. zjedzone</th><th>II śniadanie</th><th>Obiad zjedzony</th><th>Obiad</th><th>Kolacja zjedzona</th><th>Kolacja</th><th>Odstępstwa</th><th>Aktywności</th></tr>
            <tr><td>17.10.2026</td><td>sobota</td><td>1</td><td>Płatki owsiane z mlekiem</td><td>1</td><td>Jogurt z granolą</td><td>1</td><td>Kurczak z ryżem</td><td>0</td><td>Sałatka z tuńczykiem</td><td>Pizza zamiast kolacji</td><td>Spacer 40 min</td></tr>
            <tr><td>19.10.2026</td><td>poniedziałek</td><td>1</td><td>Płatki owsiane z mlekiem</td><td>1</td><td>Jogurt z granolą</td><td></td><td>Kurczak z ryżem</td><td></td><td>Sałatka z tuńczykiem</td><td></td><td>Aktywności cykliczne (2): Spacer, Rozciąganie 55 min; Rower 60 min 18 km</td></tr></table></div>
          <div style="font-size:12px;color:var(--muted)">1 = zjedzone, 0 = niezjedzone, puste = brak danych. Wpisy aktywności oddzielone średnikiem – jeden wpis to jedna wartość.</div></div>
        <button class="bigbtn" data-a="dexport">${J.sheet}<span class="two"><span>Eksportuj dziennik (.xlsx)</span><span>Plik Excel zapisany na tym telefonie</span></span></button>
        ${St.expMsg ? `<div class="okbox" role="status">${St.expErr ? I.warn : I.ok}<span>${esc(St.expMsg)}</span></div>` : ''}
          </div></div>` : ''}
      </section>
      ${St.parsed ? (St.dup ? dupDialog() : St.sim ? similarDialog() : firstDayDialog()) : ''}`;
  }
  // Okno „Pierwszy dzień diety” (makieta: Ustawienia → Import diety).
  // v70 (N19): okno „Taki jadłospis już jest” – po odczycie PDF, przed „Pierwszym dniem diety”
  function dupDialog() {
    const St = U.settings, m = St.dup, s = D.status(m);
    return `<div class="modal-wrap" role="dialog" aria-modal="true" aria-label="Taki jadłospis już jest">
      <div class="modal">
        <div style="font-family:var(--display);font-size:18px;font-weight:600">Taki jadłospis już jest</div>
        <div style="font-size:14px;line-height:1.5;color:var(--text-2)">Plik „${esc(St.fileName)}” ma te same dni co jadłospis „${esc(m.name)}” (${esc(s.label.toLowerCase())}). Dodać drugi taki sam?</div>
        <div style="display:flex;gap:10px"><button class="btn-cancel small" data-a="ddupcancel">Anuluj</button><button class="primary" style="height:48px" data-a="ddupok">Dodaj mimo to</button></div>
      </div></div>`;
  }
  function firstDayDialog() {
    const St = U.settings, n = St.parsed.days.length, f = St.firstDay;
    const order = [...Array(n)].map((_, i) => 'Dzień ' + (((f - 1 + i) % n) + 1)).join(' → ');
    return `<div class="modal-wrap" role="dialog" aria-modal="true" aria-label="Pierwszy dzień diety">
      <div class="modal">
        <div style="font-family:var(--display);font-size:18px;font-weight:600">Pierwszy dzień diety</div>
        <div style="font-size:13px;line-height:1.45;color:var(--muted)">Plik „${esc(St.fileName)}” zawiera jadłospis na ${n} ${C.plural(n, 'dzień', 'dni', 'dni')}. Wskaż, który dzień ma być uznany za pierwszy. Kolejne dni będą następować po nim, a po Dniu ${n} wraca Dzień 1.</div>
        <div class="fdgrid" role="radiogroup" aria-label="Pierwszy dzień diety">${St.parsed.days.map((d) => `<button role="radio" class="${d.n === f ? 'on' : ''}" aria-checked="${d.n === f}" data-a="dfirst" data-n="${d.n}">Dzień ${d.n}</button>`).join('')}</div>
        <div style="font-size:12px;line-height:1.5;color:var(--dim)">Kolejność: ${esc(order)}</div>
        <div style="display:flex;gap:10px"><button class="btn-cancel small" data-a="dfirstcancel">Anuluj</button><button class="primary" style="height:48px" data-a="dfirstok">Dodaj jadłospis</button></div>
      </div></div>`;
  }
  // Okno „Podobne składniki” (v14): po wyborze pierwszego dnia, gdy w pliku są nazwy o wspólnym pierwszym słowie.
  // W każdej grupie zaznacza się nazwy do połączenia i wybiera wspólną nazwę (jedną z nich albo własną).
  function simChecked(gi) { const G = U.settings.sim; return G.groups[gi].names.filter((x) => G.sel[gi][x.name]).map((x) => x.name); }
  function simTarget(gi) {
    const G = U.settings.sim, ch = simChecked(gi);
    if (G.own[gi] != null) return G.own[gi];
    if (G.target[gi] && ch.indexOf(G.target[gi]) >= 0) return G.target[gi];
    return ch.slice().sort((a, b) => a.length - b.length)[0] || '';
  }
  function simMerges() { const G = U.settings.sim; return G.groups.map((g, gi) => ({ names: simChecked(gi), target: simTarget(gi).trim() })).filter((m) => m.names.length >= 2); }
  function similarDialog() {
    const G = U.settings.sim, n = simMerges().length;
    const groups = G.groups.map((g, gi) => {
      const ch = simChecked(gi), tgt = simTarget(gi), own = G.own[gi] != null;
      const rows = g.names.map((x, ni) => { const on = !!G.sel[gi][x.name]; return `<button class="simrow${on ? ' on' : ''}" role="checkbox" aria-checked="${on}" data-a="dsimtog" data-g="${gi}" data-n="${ni}">
          <span class="cbox" aria-hidden="true">${on ? J.check : ''}</span><span class="nm">${esc(x.name)}</span><span class="ct">${x.count} ${C.plural(x.count, 'przepis', 'przepisy', 'przepisów')}</span></button>`; }).join('');
      const pick = ch.length >= 2 ? `<div class="simpick"><div class="eyebrow">Wspólna nazwa</div>
          <div class="simchips" role="radiogroup" aria-label="Wspólna nazwa">${ch.map((nm) => `<button role="radio" class="${!own && tgt === nm ? 'on' : ''}" aria-checked="${!own && tgt === nm}" data-a="dsimtgt" data-g="${gi}" data-v="${esc(nm)}">${esc(nm)}</button>`).join('')}<button role="radio" class="${own ? 'on' : ''}" aria-checked="${own}" data-a="dsimown" data-g="${gi}">Własna…</button></div>
          ${own ? `<input class="quick" style="flex:none" type="text" maxlength="80" aria-label="Własna wspólna nazwa" placeholder="Np. mozzarella" value="${esc(G.own[gi])}" data-in="diet-simown" data-g="${gi}">` : ''}</div>` : '';
      return `<div class="simgroup">${rows}${pick}</div>`;
    }).join('');
    return `<div class="modal-wrap" role="dialog" aria-modal="true" aria-label="Podobne składniki">
      <div class="modal tall">
        <div style="font-family:var(--display);font-size:18px;font-weight:600">Podobne składniki</div>
        <div style="font-size:13px;line-height:1.45;color:var(--muted)">W pliku są składniki o podobnych nazwach (${G.groups.length} ${C.plural(G.groups.length, 'grupa', 'grupy', 'grup')}). Zaznacz w grupie nazwy, które mają być jednym składnikiem we wszystkich przepisach i na liście zakupów, i wybierz wspólną nazwę. Niezaznaczone zostaną bez zmian.</div>
        <div class="simlist" data-scroll="diet-sim">${groups}</div>
        <div id="simsum" style="font-size:12px;color:var(--dim)">${n ? 'Połączone zostaną ' + n + ' ' + C.plural(n, 'grupa', 'grupy', 'grup') + '.' : 'Nic nie zostanie połączone.'}${G.err ? ' <span style="color:var(--danger)">Wpisz własną nazwę.</span>' : ''}</div>
        <div style="display:flex;gap:10px"><button class="btn-cancel small" data-a="dsimback">Wstecz</button><button class="primary" style="height:48px" data-a="dsimok">Dodaj jadłospis</button></div>
      </div></div>`;
  }
  const sizeTxt = (b) => (b >= 1048576 ? D.fmtNum(b / 1048576, 1) + ' MB' : Math.max(1, Math.round(b / 1024)) + ' KB');

  async function readPdf(file) {
    const pdfjs = await import('./lib/pdf.min.mjs');
    pdfjs.GlobalWorkerOptions.workerSrc = './lib/pdf.worker.min.mjs';
    const pages = await window.DietPdf.extract(pdfjs, new Uint8Array(await file.arrayBuffer()));
    return window.DietPdf.parse(pages);
  }

  // ---------- Akcje ----------
  const R = () => A.render();
  const actions = {
    dcal: (el) => { const f = calPick[el.dataset.c]; if (f) f(el.dataset.k); R(); },
    dcalnav: (el) => {
      const st = U.cals[el.dataset.c]; const [y, m] = st.vm.split('-').map(Number);
      const d = new Date(y, m - 1 + +el.dataset.d, 1); st.vm = d.getFullYear() + '-' + C.pad(d.getMonth() + 1); R();
    },
    // Lista jadłospisów
    dfilter: () => { U.list.fOpen = !U.list.fOpen; R(); },
    dfiltpick: (el) => { U.list.filter = el.dataset.v; U.list.fOpen = false; R(); },
    dmenuundo: () => { const L = U.list; if (!L.undo) return; D.restoreMenu(L.undo); L.undo = null; L.msg = 'Przywrócono jadłospis.'; R(); },
    dhomedish: (el) => { U.home.detail = el.dataset.slot; R(); },
    dhomedishclose: () => { U.home.detail = null; R(); },
    dtoplan: (el) => { const k = el.dataset.k || today(); Object.assign(U.plan, { view: 'day', k, month: k.slice(0, 7), sheet: null, rec: null }); A.go('#/diet/plan'); },
    dprec: (el) => { U.plan.rec = { k: el.dataset.k, slot: el.dataset.slot }; R(); },
    dprecclose: () => { U.plan.rec = null; R(); },
    dacttoggle: (el) => {
      const L = U.list, m = D.getMenu(el.dataset.id), s = D.status(m);
      if (L.open === m.id) { L.open = null; } else { L.open = m.id; L.sel = s.planAct ? s.planAct.from : today(); U.cals.act = { vm: L.sel.slice(0, 7) }; }
      L.msg = ''; L.undo = null; R();
    },
    dactok: (el) => {
      const L = U.list, m = D.getMenu(el.dataset.id), T = today(), sel = L.sel && L.sel >= T ? L.sel : T;
      const cur = D.currentMenu(), prevName = cur && cur.id !== m.id ? cur.name : null;
      D.activate(m.id, sel);
      L.msg = sel <= T ? '„' + m.name + '” jest teraz aktualny.' + (prevName ? ' „' + prevName + '” oznaczono jako nieaktualny.' : '')
        : '„' + m.name + '” stanie się aktualny od ' + D.dateLong(sel) + '.' + (prevName ? ' Do tego czasu obowiązuje „' + prevName + '”, który zostanie wtedy automatycznie oznaczony jako nieaktualny.' : '');
      L.open = null; R();
    },
    dfdopen: (el) => { const L = U.list; L.fd = { id: el.dataset.id, day: null, sel: today() }; U.cals.fd = { vm: today().slice(0, 7) }; L.open = null; L.msg = ''; L.undo = null; R(); },
    dfdday: (el) => { U.list.fd.day = +el.dataset.n; R(); },
    dfdclose: () => { U.list.fd = null; R(); },
    dfdok: () => {
      const { F, m, info, sel, day } = fdState();
      D.setFirstDay(F.id, day, sel);
      U.list.msg = info.cur ? 'Od ' + D.dateLong(sel) + ' w „' + m.name + '” wypada Dzień ' + day + '.'
        : '„' + m.name + '”: ' + (info.planFrom ? 'od ' + D.dateLong(info.planFrom) : 'po aktywacji') + ' pierwszy będzie Dzień ' + day + '.';
      U.list.fd = null; R();
    },
    dactcancel: (el) => { const m = D.getMenu(el.dataset.id); D.cancelPlan(m.id); U.list.msg = 'Usunięto planowaną aktywację „' + m.name + '”.'; U.list.open = null; R(); },
    dren: (el) => { const m = D.getMenu(el.dataset.id); U.list.edit = m.id; U.list.draft = m.name; U.list.err = false; R(); const f = document.getElementById('dren'); if (f) { f.focus(); f.select(); } },
    drenclose: () => { U.list.edit = null; U.list.err = false; R(); },
    drensave: () => { const t = String(U.list.draft).trim(); if (!t) { U.list.err = true; R(); return; } D.renameMenu(U.list.edit, t); U.list.edit = null; R(); },
    // Jadłospis
    ddish: (el) => { U.menu.detail = { menu: A.route().arg2, dish: el.dataset.dish, slot: el.dataset.slot, day: el.dataset.day }; R(); },
    ddishclose: () => { U.menu.detail = null; R(); },
    dmday: (el) => { const r = A.route(), k = r.arg2 + '|' + el.dataset.n; U.menu.open[k] = !U.menu.open[k]; R(); },
    dmall: (el) => { const m = D.getMenu(el.dataset.id); if (!m) return; const all = m.days.every((d) => U.menu.open[el.dataset.id + '|' + d.n]); m.days.forEach((d) => { U.menu.open[el.dataset.id + '|' + d.n] = !all; }); R(); },
    // Plan
    dplanview: (el) => { U.plan.view = el.dataset.v; U.plan.month = U.plan.k.slice(0, 7); R(); },
    dplannav: (el) => {
      const P = U.plan, d = +el.dataset.d;
      if (P.view === 'day') P.k = C.addDays(P.k, d);
      else if (P.view === 'week') P.k = C.addDays(P.k, 7 * d);
      else { const [y, m] = P.month.split('-').map(Number); const x = new Date(y, m - 1 + d, 1); P.month = x.getFullYear() + '-' + C.pad(x.getMonth() + 1); P.k = P.month + '-01'; if (P.month === today().slice(0, 7)) P.k = today(); }
      R();
    },
    dplanday: (el) => { U.plan.k = el.dataset.k; U.plan.view = 'day'; R(); },
    dplanpick: (el) => { U.plan.k = el.dataset.k; U.plan.month = el.dataset.k.slice(0, 7); R(); },
    dchange: (el) => {
      const k = el.dataset.k || U.plan.k, p = D.planFor(k), meal = p && p.meals.find((x) => x.slot === el.dataset.slot);
      if (!meal) return;
      U.plan.sheet = { anim: true, k, slot: meal.slot, pick: meal.dishId, cur: meal.dishId, base: meal.base }; R();
    },
    dchangepick: (el) => { U.plan.sheet.pick = el.dataset.dish; R(); },
    dchangeclose: () => { U.plan.sheet = null; R(); },
    dchangesave: () => { const s = U.plan.sheet; D.setOverride(s.k, s.slot, s.pick); U.plan.sheet = null; R(); },
    // Zakupy
    dshopexp: (el) => { U.shop.exp[el.dataset.k] = !U.shop.exp[el.dataset.k]; R(); },
    dshopday: (el) => {
      const k = el.dataset.k, p = D.planFor(k), sel = Object.assign({}, D.shopping().sel);
      const keys = p.meals.map((x) => k + '|' + x.slot), full = keys.every((x) => sel[x]);
      keys.forEach((x) => { if (full) delete sel[x]; else sel[x] = true; });
      D.shopSet({ sel }); R();
    },
    dshopmeal: (el) => { const sel = Object.assign({}, D.shopping().sel); if (sel[el.dataset.key]) delete sel[el.dataset.key]; else sel[el.dataset.key] = true; D.shopSet({ sel }); R(); },
    dshopall: () => {
      const keys = [];
      D.shopDays().forEach((k) => { const p = D.planFor(k); if (p) p.meals.forEach((x) => keys.push(k + '|' + x.slot)); });
      const cur = D.shopping().sel, all = keys.every((x) => cur[x]);
      const sel = {}; if (!all) keys.forEach((x) => { sel[x] = true; });
      D.shopSet({ sel }); R();
    },
    dshopgen: () => { D.shopPrune(); D.shopSet({ stage: 'list', bought: {}, hist: [] }); U.shop.xpMsg = ''; R(); },
    // v53: domyślnie Jedzenie (kategorie domyślne); przy własnych kategoriach nic nie jest wybrane – przycisk nieaktywny do wyboru
    dshxp: () => { const F = window.Fin, cats = F.activeCats(), food = F.catMode() === 'custom' ? null : (cats.find((c) => c.id === 'food') || cats.find((c) => /jedzenie/i.test(c.name)) || null);
      U.shop.xp = { amt: '', desc: 'Zakupy spożywcze', d: C.todayKey(), cat: food ? food.id : null, dd: false, q: '' }; U.shop.xpMsg = ''; R();
      setTimeout(() => { const i = document.querySelector('[data-in="diet-shxp-amt"]'); if (i) i.focus(); }, 30); },
    dshxpno: () => { U.shop.xp = null; R(); },
    dshxpcat: (el) => { if (U.shop.xp) { U.shop.xp.cat = el.dataset.id; U.shop.xp.dd = false; U.shop.xp.q = ''; R(); } },
    dshxpdd: () => { const X = U.shop.xp; if (!X) return; X.dd = !X.dd; X.q = ''; R(); if (X.dd) { const f = document.querySelector('[data-in="diet-shxp-catq"]'); if (f) f.focus(); } },
    // „Kategorie: … · zmień” – jak w makiecie: Finanse · Wydatki z oknem kategorii
    dshxpcats: () => { U.shop.xp = null; A.go('#/fin/exp'); setTimeout(() => { if (A.actions.fcatsopen) A.actions.fcatsopen(); }, 40); },
    dshxpdate: () => { const X = U.shop.xp; if (X) A.datePick({ value: X.d, max: C.todayKey(), onPick: (k) => { if (U.shop.xp) U.shop.xp.d = k; } }); },
    dshxpok: () => {
      const X = U.shop.xp; if (!X) return; const c = shopXpCheck(X); if (c.err || shopPfB(X, c)) return;
      const desc = X.desc.trim() || 'Zakupy spożywcze';
      window.Fin.addExpenses([{ date: X.d, desc, amt: c.a, cat: X.cat, from: window.PayFrom ? window.PayFrom.sel(X) : '' }]);
      if (window.PayFrom) window.PayFrom.remember(X);
      U.shop.xp = null; U.shop.xpMsg = 'Dodano wydatek ' + window.Fin.money(c.a) + ' („' + desc + '”, ' + C.dmy(X.d) + ') do Finanse · Wydatki.'; R();
    },
    dshopundo: () => { if (D.shopUndo()) R(); },
    dshopsrc: () => { U.shop.srcOpen = U.shop.srcOpen === false; R(); },
    dshopback: () => { D.shopSet({ stage: 'select' }); R(); },
    dbuy: (el) => { D.shopToggle(el.dataset.key); R(); },
    // Dziennik
    djtab: (el) => { U.journal.tab = el.dataset.v; U.journal.rec = null; R(); },
    djrec: (el) => { U.journal.rec = el.dataset.slot; R(); },
    djrecclose: () => { U.journal.rec = null; R(); },
    djbalweek: () => { U.journal.balWeek = !U.journal.balWeek; R(); },
    djbalday: (el) => { const Jn = U.journal; Jn.k = el.dataset.k; Jn.balWeek = false; Jn.rec = null; Jn.devEdit = null; Jn.actEdit = null; R(); },
    // v43: „Dziś” → Dziennik na dzisiejszym dniu
    djtoday: () => { const Jn = U.journal; Jn.tab = 'day'; Jn.k = today(); Jn.rec = null; location.hash = '#/diet/journal'; },
    djnav: (el) => { const Jn = U.journal; Jn.rec = null; const n = C.addDays(Jn.k, +el.dataset.d); if (n <= today()) Jn.k = n; Jn.actErr = false;
      Jn.devEdit = Jn.actEdit = null; Jn.dev = Jn.actName = Jn.actMin = Jn.actKm = ''; R(); },   // v32: zmiana dnia kończy edycję i czyści formularze
    djmark: (el) => { D.markMeal(U.journal.k, el.dataset.slot, el.dataset.v); R(); },
    djdevadd: () => { const Jn = U.journal, t = Jn.dev.trim(); if (!t) return; if (devBad(Jn)) { devLive(); return; } if (Jn.devEdit) D.updateDev(Jn.k, Jn.devEdit, t); else D.addDev(Jn.k, t); Jn.dev = ''; Jn.devEdit = null; R(); },
    djdevdel: (el) => { const Jn = U.journal; D.removeDev(Jn.k, el.dataset.id); if (Jn.devEdit === el.dataset.id) { Jn.devEdit = null; Jn.dev = ''; } R(); },
    // v32 (makieta 09.11.2026): edycja odstępstwa i aktywności – wpis wczytany do formularza pod listą
    djdeved: (el) => { const Jn = U.journal, e = D.jday(Jn.k).devs.find((x) => x.id === el.dataset.id); if (!e) return; Jn.devEdit = e.id; Jn.dev = e.text; Jn.devOrig = e.text; R(); const f = document.querySelector('[data-in="diet-dev"]'); if (f) f.focus(); },
    djdevedno: () => { const Jn = U.journal; Jn.devEdit = null; Jn.dev = ''; R(); },
    djacted: (el) => { const Jn = U.journal, e = D.jday(Jn.k).acts.find((x) => x.id === el.dataset.id); if (!e) return; Jn.actEdit = e.id; Jn.actName = e.name; Jn.actMin = e.min ? String(e.min) : ''; Jn.actKm = e.km ? String(e.km).replace('.', ',') : ''; Jn.actOrig = { min: Jn.actMin, km: Jn.actKm, name: Jn.actName }; Jn.actErr = false; R(); const f = document.querySelector('[data-in="diet-actname"]'); if (f) f.focus(); },
    djactedno: () => { const Jn = U.journal; Jn.actEdit = null; Jn.actName = Jn.actMin = Jn.actKm = ''; Jn.actErr = false; R(); },
    djactadd: () => {
      // v7: wymagany tylko rodzaj; czas i dystans opcjonalne (puste = 0, nie są pokazywane).
      const Jn = U.journal, name = Jn.actName.trim(), ck = actCheck(Jn), min = ck.min, km = ck.km;
      if (!name) return;   // v52: przycisk nieaktywny do czasu wpisania rodzaju (makieta)
      if (!ck.ok) return;  // v70 (N16, N18): zły zapis albo poza granicami – komunikat pod polem, zapis zablokowany
      if (Jn.actEdit) D.updateActivity(Jn.k, Jn.actEdit, name, min, km); else D.addActivity(Jn.k, name, min, km);
      Jn.actName = Jn.actMin = Jn.actKm = ''; Jn.actErr = false; Jn.actEdit = null; R();
    },
    djactdel: (el) => { const Jn = U.journal; D.removeActivity(Jn.k, el.dataset.id); if (Jn.actEdit === el.dataset.id) { Jn.actEdit = null; Jn.actName = Jn.actMin = Jn.actKm = ''; Jn.actErr = false; } R(); },
    djfrom: () => { U.journal.fromOpen = !U.journal.fromOpen; U.cals.jfrom = { vm: U.journal.from.slice(0, 7) }; R(); },
    djsort: () => { U.journal.sortOpen = !U.journal.sortOpen; R(); },
    djsortpick: (el) => { U.journal.sort = el.dataset.v; U.journal.sortOpen = false; R(); },
    // Waga
    dwstep: (el) => {
      const W = U.weight, wi = weightInfo(W.kg); if (wi.fmt) return;   // v70 (N16): przy złym zapisie ± nic nie robią, komunikat zostaje
      let v = wi.cur;
      if (isNaN(v)) { const l = D.weights().slice(-1)[0]; v = l ? l.kg : 70; }
      v = Math.max(20, Math.min(400, Math.round((v + 0.1 * +el.dataset.d) * 10) / 10));
      W.kg = D.fmtNum(v, 1); W.saved = false; R();
    },
    dwsave: () => { const wi = weightInfo(U.weight.kg), v = wi.cur; if (isNaN(v) || wi.msg) return; D.setWeight(today(), v); U.weight.saved = true; U.weight.tip = null; R(); },
    dwdel: (el) => { D.removeWeight(el.dataset.k); U.weight.tip = null; if (el.dataset.k === today()) U.weight.kg = ''; R(); },
    dwtip: (el) => { U.weight.tip = +el.dataset.i; R(); },
    dwhist: () => { U.weight.histOpen = !U.weight.histOpen; R(); },
    // Ustawienia
    dsetgroup: () => { U.settings.open = !U.settings.open; R(); },
    dexpmode: (el) => { const St = U.settings; St.expMode = el.dataset.v; St.calOpen = false; St.expMsg = ''; R(); },
    dexpbody: () => { const St = U.settings; St.bodyOnly = !St.bodyOnly; St.expMsg = ''; R(); },
    dexpcal: () => { U.settings.calOpen = !U.settings.calOpen; U.cals.exp = { vm: U.settings.expFrom.slice(0, 7) }; R(); },
    dexport: async () => {
      const St = U.settings;
      try {
        const T = today(), rg = expRange(), nD = C.diffDays(rg.from, T) + 1, nB = D.bodyCount(St.bodyOnly ? rg.from : null, T);
        const blob = await D.exportXlsx(rg.from, T, !!St.bodyOnly);
        const name = 'dieta-dziennik-' + rg.from + '_' + T + '.xlsx';
        A.downloadBlob(blob, name);
        St.expMsg = 'Zapisano plik ' + name + ' (Dziennik: ' + nD + ' ' + C.plural(nD, 'dzień', 'dni', 'dni') + ' od ' + D.dateLong(rg.from) + '; Skład ciała: ' + nB + ' ' + C.plural(nB, 'pomiar', 'pomiary', 'pomiarów') + (St.bodyOnly ? '' : ', wszystkie') + ')'; St.expErr = false;
      } catch (e) { St.expMsg = 'Nie udało się utworzyć pliku: ' + e.message; St.expErr = true; }
      R();
    },
    dpickpdf: () => { const f = document.getElementById('dietPdf'); if (f) f.click(); },
    dimpcancel: () => { U.settings.pending = null; U.settings.file = null; R(); },
    // „Importuj jadłospis”: odczyt pliku, potem okno „Pierwszy dzień diety”; dopiero „Dodaj jadłospis” dodaje jadłospis.
    dimport: async () => {
      const St = U.settings; if (!St.file) return;
      St.busy = true; St.impMsg = ''; R();
      try {
        St.parsed = await readPdf(St.file);
        St.fileName = St.file.name; St.fileSize = St.file.size; St.firstDay = 1;
        St.dup = D.dupMenu(St.parsed);   // v70 (N19)
      } catch (e) {
        console.error(e);
        St.impMsg = 'Nie udało się odczytać jadłospisu z tego pliku. ' + (e && e.message ? e.message : '') + ' Aplikacja odczytuje jadłospisy w układzie „Indywidualny plan żywieniowy” (dni, posiłki, tabele składników).';
        St.impErr = true; St.pending = null; St.file = null;
      }
      St.busy = false; R();
    },
    ddupok: () => { U.settings.dup = null; R(); },
    ddupcancel: () => { const St = U.settings; St.dup = null; St.parsed = null; St.sim = null; St.pending = null; St.file = null; R(); },
    dfirst: (el) => { U.settings.firstDay = +el.dataset.n; R(); },
    dfirstcancel: () => { const St = U.settings; St.parsed = null; St.sim = null; St.dup = null; R(); },
    dfirstok: () => {
      const St = U.settings; if (!St.parsed) return;
      // v14: najpierw okno „Podobne składniki” (gdy są grupy); zapamiętane połączenia są od razu zaznaczone.
      const groups = D.similarGroups(St.parsed);
      if (groups.length) {
        const sim = { groups, sel: {}, target: {}, own: {}, err: false };
        groups.forEach((g, gi) => {
          sim.sel[gi] = {};
          const al = g.names.map((x) => D.aliasOf(x.name)).filter(Boolean);
          g.names.forEach((x) => { if (D.aliasOf(x.name)) sim.sel[gi][x.name] = true; });
          if (al.length >= 2) { const t = al[0]; if (g.names.some((x) => x.name === t)) sim.target[gi] = t; else sim.own[gi] = t; }
        });
        St.sim = sim; R(); return;
      }
      finishImport(0);
    },
    dsimtog: (el) => { const G = U.settings.sim, gi = +el.dataset.g, nm = G.groups[gi].names[+el.dataset.n].name; G.sel[gi][nm] = !G.sel[gi][nm]; G.err = false; R(); },
    dsimtgt: (el) => { const G = U.settings.sim, gi = +el.dataset.g; G.target[gi] = el.dataset.v; delete G.own[gi]; G.err = false; R(); },
    dsimown: (el) => { const G = U.settings.sim, gi = +el.dataset.g; if (G.own[gi] == null) G.own[gi] = ''; R(); const i = document.querySelector('[data-in="diet-simown"][data-g="' + gi + '"]'); if (i) i.focus(); },
    dsimback: () => { U.settings.sim = null; R(); },
    dsimok: () => {
      const St = U.settings, G = St.sim; if (!G) return;
      const merges = simMerges();
      if (merges.some((m) => !m.target)) { G.err = true; R(); return; }
      const offered = [].concat(...G.groups.map((g) => g.names.map((x) => x.name)));
      finishImport(D.applyMerges(St.parsed, merges, offered) ? merges.length : 0);
    }
  };

  function finishImport(merged) {
    const St = U.settings;
    const m = D.addMenu(St.parsed, St.fileName, St.fileSize, St.firstDay);
    St.impMsg = 'Zaimportowano plik „' + St.fileName + '” jako jadłospis „' + m.name + '”. Pierwszym dniem diety jest Dzień ' + m.startDay + '.' + (merged ? ' Połączono podobne składniki: ' + merged + ' ' + C.plural(merged, 'grupa', 'grupy', 'grup') + '.' : '') + ' Jadłospis dodano do listy ze statusem nieaktywny.';
    St.impErr = false; St.parsed = null; St.sim = null; St.dup = null; St.pending = null; St.file = null; R();
  }

  // ---------- Wejście z pól tekstowych ----------
  // v45 (makieta v208): „Dodaj wydatek” na liście zakupów – kwota (wymagana), opis, data (kalendarz, do dziś), kategoria (domyślnie Jedzenie)
  const SHXP_FMT = 'Kwota wydatku: wpisz np. 1234, 1234,5 albo 1234,56.';
  function shopXpCheck(X) {
    // v70 (N16): ścisły zapis kwoty jak Finanse N8 (cyfry, po nich opcjonalnie przecinek lub kropka i 1–2 cyfry)
    const F = window.Fin, a = F.parseStrict(X.amt), fmt = !F.blank(X.amt) && a === null;
    const err = fmt ? SHXP_FMT : a === null || a <= 0 ? 'Podaj kwotę większą od zera.' : !X.cat ? 'Wybierz kategorię.' : '';
    return { a: a === null ? NaN : a, err, fmt };
  }
  // v57 (R17): „Płatność z” – blokada bez potwierdzenia przy za małym saldzie aktywa
  const shopPfB = (X, c) => !!(window.PayFrom && window.PayFrom.blocked(X, c.err ? 0 : c.a));
  function shopXpDialog() {
    const X = U.shop.xp, F = window.Fin, cats = F.activeCats(), c = shopXpCheck(X);
    return `<div class="modal-wrap"><div class="modal" role="dialog" aria-modal="true" aria-label="Dodaj wydatek">
      <div style="display:flex;align-items:center;justify-content:space-between"><div style="font-family:var(--display);font-size:20px;font-weight:600">Dodaj wydatek</div><button class="iconbtn soft" style="margin:-8px -8px -8px 0" data-a="dshxpno" aria-label="Zamknij">${A.svg(16, 2, '<path d="M6 6l12 12M18 6 6 18"></path>')}</button></div>
      <label class="shxpf"><span class="eyebrow">Kwota (zł)</span><input class="finput${c.fmt ? ' fmtbad' : ''}" type="text" inputmode="decimal" maxlength="9" placeholder="0,00" value="${esc(X.amt)}" data-in="diet-shxp-amt" autocomplete="off"><div class="fmtmsg" id="shxpfmt" data-fmtfor="diet-shxp-amt" role="alert"${c.fmt ? '' : ' hidden'}>${esc(SHXP_FMT)}</div></label>
      <label class="shxpf"><span class="eyebrow">Opis</span><input class="finput" type="text" maxlength="60" value="${esc(X.desc)}" data-in="diet-shxp-desc" autocomplete="off"></label>
      <div class="shxpf"><span class="eyebrow">Data</span>${A.dateBtn(X.d, 'dshxpdate', '', 'Data wydatku')}</div>
      <div class="shxpf" style="gap:8px"><div class="dhead" style="min-height:0"><span class="eyebrow">Kategoria</span><button class="flink" data-a="dshxpcats">Kategorie: ${F.catMode() === 'custom' ? 'Własne' : 'Domyślne'} · zmień</button></div>
        ${!cats.length ? '<div style="font-size:13px;color:#F2D9A0;line-height:1.4">Nie masz jeszcze własnych kategorii. Dotknij „zmień” i dodaj pierwszą.</div>' : ''}
        ${shopCatDropdown(X, cats)}</div>
      ${window.PayFrom ? window.PayFrom.html('shxp', X, c.err ? 0 : c.a) : ''}
      <div id="shxphint" style="font-size:13px;line-height:1.4;color:${c.err && !c.fmt ? '#F2D9A0' : 'var(--muted)'}">${esc((c.fmt ? '' : c.err) || 'Wydatek trafi do Finanse · Wydatki. Kwoty nie da się wyliczyć z listy (brak cen).')}</div>
      <div style="display:flex;gap:10px"><button class="btn-cancel small" data-a="dshxpno">Anuluj</button><button id="shxpok" class="primary" style="flex:1;height:48px" data-a="dshxpok"${c.err || shopPfB(X, c) ? ' disabled' : ''}>Dodaj wydatek</button></div>
    </div></div>`;
  }
  // v53 (makieta – DietShopping): kategoria jako zwijana lista z wyszukiwarką, jak w Finanse · Dodaj wydatek
  const nrm = (t) => String(t).toLowerCase().replace(/ł/g, 'l').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  function shopCatDropdown(X, cats) {
    const sel = X.cat ? cats.find((c) => c.id === X.cat) || null : null, open = !!X.dd, q = nrm(X.q || '');
    const list = cats.filter((c) => !q || nrm(c.name).indexOf(q) >= 0);
    const dot = (c) => `<span style="flex:none;width:10px;height:10px;border-radius:5px;background:${c}"></span>`;
    return `<button class="select fdd${open ? ' open' : ''}" data-a="dshxpdd" aria-haspopup="listbox" aria-expanded="${open}" aria-label="Kategoria wydatku: ${esc(sel ? sel.name : 'Wybierz kategorię')}">
        <span style="display:flex;align-items:center;gap:10px;min-width:0">${sel ? dot(sel.color) : ''}<span style="color:${sel ? 'var(--text)' : 'var(--muted)'};min-width:0">${esc(sel ? sel.name : 'Wybierz kategorię')}</span></span><span class="frot${open ? ' up' : ''}" style="color:var(--muted);display:flex">${J.down}</span></button>
      ${open ? `<div class="fddbox">
        <div class="fsearch"><input type="text" maxlength="24" aria-label="Szukaj kategorii" placeholder="Szukaj kategorii…" value="${esc(X.q || '')}" data-in="diet-shxp-catq" autocomplete="off"></div>
        <div class="fddlist sxpdd" role="listbox" aria-label="Kategorie">${list.map((c) => `<button role="option" aria-selected="${c.id === X.cat}" class="fddopt${c.id === X.cat ? ' on' : ''}" data-a="dshxpcat" data-id="${esc(c.id)}">${dot(c.color)}<span style="flex:1;min-width:0">${esc(c.name)}</span>${c.id === X.cat ? `<span style="color:var(--accent);display:flex">${J.check}</span>` : ''}</button>`).join('')}
          <div class="para sxpnone" style="padding:12px 10px"${list.length ? ' hidden' : ''}>Brak pasujących kategorii.</div></div></div>` : ''}`;
  }
  function shopXpLive() {
    const X = U.shop.xp; if (!X) return; const c = shopXpCheck(X);
    const h = document.getElementById('shxphint'), b = document.getElementById('shxpok');
    const he = c.fmt ? '' : c.err, fm = document.getElementById('shxpfmt'), fi = document.querySelector('[data-in="diet-shxp-amt"]');
    if (fm) fm.hidden = !c.fmt; if (fi) fi.classList.toggle('fmtbad', !!c.fmt);
    if (h) { h.textContent = he || 'Wydatek trafi do Finanse · Wydatki. Kwoty nie da się wyliczyć z listy (brak cen).'; h.style.color = he ? '#F2D9A0' : 'var(--muted)'; }
    if (b) b.disabled = !!c.err || shopPfB(X, c);
  }
  function onInput(el, k) {
    if (k.indexOf('diet-prod-') === 0) { if (window.ProdUI) window.ProdUI.onInput(el, k); return; }
    const v = el.value;
    if (k === 'diet-shxp-amt' && U.shop.xp) { el.value = v.replace(/[^\d,.]/g, '').slice(0, 9); U.shop.xp.amt = el.value; if (window.PayFrom) window.PayFrom.live('shxp'); else shopXpLive(); return; }
    if (k === 'diet-shxp-desc' && U.shop.xp) { U.shop.xp.desc = v.slice(0, 60); return; }
    if (k === 'diet-shxp-catq' && U.shop.xp) {   // filtrowanie bez przerysowania (pole zachowuje fokus)
      U.shop.xp.q = v.slice(0, 24); const q = nrm(U.shop.xp.q); let n = 0;
      document.querySelectorAll('.sxpdd .fddopt').forEach((b) => { const ok = !q || nrm(b.textContent).indexOf(q) >= 0; b.hidden = !ok; if (ok) n++; });
      const e = document.querySelector('.sxpnone'); if (e) e.hidden = n > 0; return;
    }
    if (k === 'diet-ren') { U.list.draft = v; U.list.err = false; }
    else if (k === 'diet-simown') {
      const G = U.settings.sim; if (!G) return;
      G.own[+el.dataset.g] = v.slice(0, 80);
      const n = simMerges().length, sum = document.getElementById('simsum');   // bez przerysowania (klawiatura zostaje)
      if (sum) sum.textContent = n ? 'Połączone zostaną ' + n + ' ' + C.plural(n, 'grupa', 'grupy', 'grup') + '.' : 'Nic nie zostanie połączone.';
    }
    else if (k === 'diet-dev') { U.journal.dev = v; devLive(); }
    else if (k === 'diet-actname') { U.journal.actName = v; actLive(); }   // v74 (Z17): „+” wygląda na wyłączony także przy błędnym czasie lub dystansie
    else if (k === 'diet-actmin') { el.value = v.replace(/[^\d,.]/g, '').slice(0, 5); U.journal.actMin = el.value; actLive(); }
    else if (k === 'diet-actkm') { el.value = v.replace(/[^\d,.]/g, '').slice(0, 6); U.journal.actKm = el.value; actLive(); }
    else if (k === 'diet-kg') {
      el.value = v.replace(/[^\d,.]/g, '').slice(0, 5); U.weight.kg = el.value; U.weight.saved = false;
      wLive(el);
    }
  }
  function onChange(el, k) {
    if (k === 'diet-kg' && el.value === '') { el.value = U.weight.kg = wDefault(); wLive(el); }   // puste pole po zejściu: ostatnia waga (bez przerysowania)
    if (k === 'diet-pdf') {
      const f = el.files && el.files[0]; el.value = '';
      if (!f) return;
      if (!/\.pdf$/i.test(f.name) && f.type !== 'application/pdf') { U.settings.impMsg = 'Wybierz plik w formacie PDF.'; U.settings.impErr = true; R(); return; }
      U.settings.file = f; U.settings.pending = { name: f.name, size: f.size }; U.settings.impMsg = ''; R();
    }
  }
  function onKey(e) {
    const k = e.target.dataset.key;
    if (e.key !== 'Enter') return false;
    if (k && k.indexOf('diet-prod-') === 0) return window.ProdUI ? window.ProdUI.onKey(e) : false;
    if (k === 'diet-ren') { actions.drensave(); return true; }
    if (k === 'diet-dev') { actions.djdevadd(); return true; }
    return false;
  }
  function onEscape() {
    if (window.BodyUI && A.route().arg === 'body' && window.BodyUI.onEscape()) return true;
    if (window.ProdUI && window.ProdUI.onEscape()) return true;
    if (U.shop.xp && U.shop.xp.dd) { U.shop.xp.dd = false; return true; }
    if (U.shop.xp) { U.shop.xp = null; return true; }
    if (U.settings.sim) { U.settings.sim = null; return true; }
    if (U.settings.parsed) { U.settings.parsed = null; return true; }
    if (U.plan.sheet) { U.plan.sheet = null; return true; }
    if (U.plan.rec) { U.plan.rec = null; return true; }
    if (U.journal.rec) { U.journal.rec = null; return true; }
    if (U.home.detail) { U.home.detail = null; return true; }
    if (U.list.edit) { U.list.edit = null; return true; }
    if (U.menu.detail) { U.menu.detail = null; return true; }
    return false;
  }
  // v51 (makieta v236): „Dziś” → przepis posiłku w Dzienniku (odpowiednik klucza mylife.diet.openrec makiety)
  let openRec = null;
  function onRoute(r) {
    U.menu.detail = null; U.plan.sheet = null; U.plan.rec = null; U.journal.rec = null;
    if (openRec && r.name === 'diet' && r.arg === 'journal') { const Jn = U.journal; Jn.tab = 'day'; Jn.k = openRec.k; Jn.rec = openRec.slot; }
    openRec = null; U.home.detail = null; U.list.edit = null; U.list.msg = ''; U.list.undo = null; U.weight.saved = false;
    if (r.name === 'diet' && r.arg === 'weight') { U.weight.kg = ''; U.weight.tip = null; }
    if (window.BodyUI) window.BodyUI.onRoute(r);
    if (window.ProdUI) window.ProdUI.onRoute(r);
  }

  function view(r) {
    switch (r.arg) {
      case 'menus': return viewMenus();
      case 'menu': return viewMenu(r.arg2);
      case 'plan': return viewPlan();
      case 'shop': return viewShop();
      case 'journal': return viewJournal();
      case 'weight': return viewWeight();
      case 'body': if (window.BodyUI) return window.BodyUI.view(); return viewHome();
      case 'products': if (window.ProdUI) return window.ProdUI.view(); return viewHome();
      default: return viewHome();
    }
  }

  window.DietUI = {
    init(app) { window.addEventListener('hashchange', () => { U.list.fd = null; }); A = app; I = app.I; esc = app.esc; Object.assign(app.actions, actions); if (window.PayFrom) window.PayFrom.reg('shxp', { st: () => U.shop.xp, amt: () => { const X = U.shop.xp; if (!X) return 0; const c = shopXpCheck(X); return c.err ? 0 : c.a; }, after: shopXpLive }); },
    view, settingsSections, onInput, onChange, onKey, onEscape, onRoute,
    openSettings() { U.settings.open = true; if (window.SettingsUI) window.SettingsUI.setTab('dat'); },
    journalDay: () => U.journal.k || today(),
    journalToday() { U.journal.tab = 'day'; U.journal.k = today(); U.journal.rec = null; },   // v55: dzień oglądany w Dzienniku (wpisy z produktu)   // v44: wyszukiwarka funkcji
    openRecipe(k, slot) { openRec = { k, slot }; },   // v51: wywoływane z ekranu „Dziś” przed przejściem do Dziennika
    // Aktywna pozycja dolnego paska: Jadłospis także na ekranie jednego jadłospisu, Dieta na ekranie „Brak jadłospisu”.
    navKey: (r) => (r.arg === 'menus' || r.arg === 'menu' ? 'menus' : ['plan', 'shop', 'journal', 'weight', 'body'].indexOf(r.arg) >= 0 ? r.arg : 'home'),
    // Przeciągnięcie jadłospisu w prawo (≥100 px) na liście – wywoływane z obsługi gestów w app.js.
    swipeDelete(mid) {
      const L = U.list, m = D.getMenu(mid); if (!m) return;
      const r = D.deleteMenu(mid);
      if (r && r.blocked) { L.msg = '„' + m.name + '” jest aktualny – nie można go usunąć. Najpierw aktywuj inny jadłospis.'; L.undo = null; }
      else if (r) { L.msg = 'Usunięto jadłospis „' + m.name + '”.'; L.undo = r; if (L.open === mid) L.open = null; }
      R();
    },
    resetSettings() { U.settings.expMsg = ''; U.settings.impMsg = ''; U.settings.calOpen = false; }
  };
})();
