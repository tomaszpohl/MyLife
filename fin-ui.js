/* MyLife – ekrany modułu Finanse (makieta „Planer – makieta”, rząd „Etap 3 – Finanse”). */
(function () {
  'use strict';
  const C = window.Core, F = window.Fin;
  let A, I, esc;

  const ic = (w, sw, body) => `<svg width="${w}" height="${w}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${body}</svg>`;
  const J = {
    trend: ic(22, 1.8, '<path d="M4 18 9 12l4 3 7-9"></path><path d="M15 6h5v5"></path>'),
    cart: ic(22, 1.8, '<path d="M6 7h13l-1.5 8h-10L6 7Z"></path><path d="M6 7 5 4H3"></path><circle cx="9" cy="19" r="1.3"></circle><circle cx="16" cy="19" r="1.3"></circle>'),
    pie: ic(22, 1.8, '<path d="M12 3v9h9"></path><path d="M20.5 15A9 9 0 1 1 9 3.5"></path>'),
    cash: ic(22, 1.8, '<rect x="3.5" y="6" width="17" height="12" rx="3"></rect><circle cx="12" cy="12" r="2.5"></circle>'),
    chev: ic(22, 2, '<path d="m9 6 6 6-6 6"></path>'),
    chevS: ic(16, 2, '<path d="m9 6 6 6-6 6"></path>'),
    chevS: ic(16, 2, '<path d="m9 6 6 6-6 6"></path>'),
    down: ic(20, 2, '<path d="m6 9 6 6 6-6"></path>'),
    x: ic(16, 2, '<path d="M6 6l12 12M18 6 6 18"></path>'),
    plus: ic(18, 2.5, '<path d="M12 5v14M5 12h14"></path>'),
    plusL: ic(22, 2.5, '<path d="M12 5v14M5 12h14"></path>'),
    umbrella: ic(22, 1.8, '<path d="M3 12a9 9 0 0 1 18 0H3Z"></path><path d="M12 12v6a2 2 0 0 0 4 0"></path>'),
    shield: ic(22, 1.8, '<path d="M12 3 4.5 6v5.5c0 4.6 3.1 8.2 7.5 9.5 4.4-1.3 7.5-4.9 7.5-9.5V6L12 3Z"></path><path d="m8.8 12.2 2.3 2.3 4.2-4.7"></path>'),
    check: ic(16, 2.6, '<path d="m5 12 5 5 9-10"></path>'),
    search: ic(16, 2, '<circle cx="11" cy="11" r="6.5"></circle><path d="m20 20-4.2-4.2"></path>'),
    cal: ic(18, 2, '<rect x="3.5" y="5" width="17" height="15" rx="3"></rect><path d="M8 3v4M16 3v4M3.5 10h17"></path>'),
    target: ic(22, 1.8, '<circle cx="12" cy="12" r="8"></circle><circle cx="12" cy="12" r="4"></circle><circle cx="12" cy="12" r="0.8"></circle>'),
    plan: ic(22, 1.8, '<rect x="4" y="3.5" width="16" height="17" rx="3"></rect><path d="M8 8h8M8 12h3M8 16h3"></path><path d="m13.5 14.5 1.5 1.5 3-3.5"></path>'),
    invest: ic(22, 1.8, '<path d="M3.5 20h17"></path><path d="M6 20v-6M12 20V8M18 20v-9"></path><path d="m5 9 5-4 4 2 5-4"></path>'),
    pen: ic(18, 2, '<path d="M4 20h4L19 9l-4-4L4 16v4Z"></path><path d="m13.5 6.5 4 4"></path>'),
    trash: ic(18, 2, '<path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13"></path>')
  };

  // ---------- Stan ekranów (tymczasowy) ----------
  const today = () => C.todayKey();
  const ym = (k) => k.slice(0, 7);
  const U = {
    home: { msg: '' },
    exp: { tab: 'list', lm: null, open: {}, msg: '', undo: null, period: 'month', ref: null, from: null, to: null, catOpen: {} },
    res: { period: 'month', mk: null, yr: null, from: null, to: null, incOpen: true, msg: '', undo: null, add: null },
    worth: { open: { a: false, l: false, h: false }, sel: null, edit: null, add: null, hf: 'all' },
    cush: { dlg: null },
    emer: { dlg: null },   // v93: okna Emerytury { t: 'new'|'link'|'edit', … }
    goals: { dlg: null },
    plan: { scope: 'month', ym: null, y: null, msg: '', err: false },   // v27: planer wydatków   // v19: okno celu { id, name, target, saved, confirm }
    inv: { mode: 'y', yr: null, from: null, dlg: null },   // v20: bez trybu „Miesiąc”; rok i data początkowa z najnowszego wpisu   // v19: okno wpisu { id, amt, goal, d, confirm, dd, custom }   // okna Poduszki: { t: 'goal'|'new'|'link'|'edit', … }
    add: null,      // okno „Nowe wydatki”: { draft: { date, desc, amt, cat }, drafts: [], err, from: 'home'|'exp' }
    cats: null,     // okno „Kategorie wydatków”: { name, err }
    cal: null,      // otwarty kalendarz: { id, vm }
  };

  // ---------- Wspólne ----------
  const topbar = (title) => `<div class="topbar">${A.navBtns()}<h1>${esc(title)}</h1>${A.gearLink('margin-left:auto')}</div>`;
  const wd = (n) => n + ' ' + C.plural(n, 'wydatek', 'wydatki', 'wydatków');
  const dot = (c) => `<span class="fdot" style="background:${c}"></span>`;
  const seg = (items, cur, act) => `<div class="seg" role="tablist">${items.map(([v, l]) => `<button role="tab" class="${cur === v ? 'on' : ''}" aria-selected="${cur === v}" data-a="${act}" data-v="${v}">${l}</button>`).join('')}</div>`;
  const okbox = (msg, undoAct) => msg ? `<div class="okbox" role="status"><span class="u-f-1 u-minw0">${esc(msg)}</span>${undoAct ? `<button class="undo-pill" data-a="${undoAct}">Cofnij</button>` : ''}</div>` : '';
  const monthTitle = (k) => C.MONTH_NOM[+k.slice(5, 7) - 1] + ' ' + k.slice(0, 4);
  const addMonths = (mk, d) => { const [y, m] = mk.split('-').map(Number); const x = new Date(y, m - 1 + d, 1); return x.getFullYear() + '-' + C.pad(x.getMonth() + 1); };
  const monthRange = (mk) => { const [y, m] = mk.split('-').map(Number); return [mk + '-01', mk + '-' + C.pad(C.daysInMonth(y, m - 1))]; };

  // v68 (N11): najwcześniejsza data wydatku, przychodu i wpłaty inwestycyjnej (daty statystyk i historii inwestycji też); istniejące wpisy bez zmian
  const MIN_DATE = '2000-01-01';
  // Kalendarz miesięczny (wybór dnia od opts.min do dziś).
  function calendar(cid, selK, opts) {
    const st = U.cal && U.cal.id === cid ? U.cal : (U.cal = { id: cid, vm: ym(selK || today()) });
    const [y, m] = st.vm.split('-').map(Number);
    const first = st.vm + '-01', lead = (C.dow(first) + 6) % 7, T = today();
    let cells = '<div class="ccell"></div>'.repeat(lead);
    for (let d = 1; d <= C.daysInMonth(y, m - 1); d++) {
      const k = st.vm + '-' + C.pad(d);
      const inR = opts.range && k > opts.range[0] && k < opts.range[1];
      const cls = ['ccell', k === selK ? 'sel' : '', k === T ? 'today' : '', inR ? 'inr' : ''].join(' ');
      cells += k > T || (opts.min && k < opts.min) ? `<div class="${cls} off" aria-hidden="true">${d}</div>`
        : `<button class="${cls}" data-a="fcal" data-c="${cid}" data-k="${k}" aria-pressed="${k === selK}" aria-label="${esc(F.dlabelY(k))}">${d}</button>`;
    }
    const nextOff = st.vm >= ym(T), prevOff = !!opts.min && st.vm <= opts.min.slice(0, 7);
    return `<div class="dcal" role="dialog" aria-label="Wybierz datę">
      <div class="navrow">
        <button class="iconbtn soft" data-a="fcalnav" data-d="-1" aria-label="Poprzedni miesiąc"${prevOff ? ' disabled' : ''}>${I.prev}</button>
        <div class="u-ff-display u-fs16 u-fw600">${C.MONTH_NOM[m - 1]} ${y}</div>
        <button class="iconbtn soft" data-a="fcalnav" data-d="1" aria-label="Następny miesiąc"${nextOff ? ' disabled' : ''}>${I.next}</button>
      </div>
      <div class="dow-row" aria-hidden="true"><div>PN</div><div>WT</div><div>ŚR</div><div>CZ</div><div>PT</div><div>SB</div><div>ND</div></div>
      <div class="cgrid">${cells}</div></div>`;
  }
  const calOpen = (cid) => U.cal && U.cal.id === cid && U.cal.open;
  function toggleCal(cid, k) { if (calOpen(cid)) U.cal = null; else U.cal = { id: cid, vm: ym(k || today()), open: true }; }
  const calPick = {
    add: (k) => { U.add.draft.date = k; },
    efrom: (k) => { U.exp.from = k; if (U.exp.to < k) U.exp.to = k; },
    eto: (k) => { U.exp.to = k; if (U.exp.from > k) U.exp.from = k; },
    rfrom: (k) => { U.res.from = k; if (U.res.to < k) U.res.to = k; },
    rto: (k) => { U.res.to = k; if (U.res.from > k) U.res.from = k; },
    vfrom: (k) => { U.inv.from = k; },
    vdate: (k) => { if (U.inv.dlg) U.inv.dlg.d = k; }
  };
  const rangeBtns = (fromK, toK, fromId, toId) => `<div class="u-flex u-gap8">
      <button class="frange" data-a="fcalopen" data-c="${fromId}" data-k="${fromK}" aria-haspopup="dialog" aria-label="Okres od: ${esc(F.dlabelY(fromK))}"><span>OD</span><b>${esc(F.dlabelY(fromK))}</b></button>
      <button class="frange" data-a="fcalopen" data-c="${toId}" data-k="${toK}" aria-haspopup="dialog" aria-label="Okres do: ${esc(F.dlabelY(toK))}"><span>DO</span><b>${esc(F.dlabelY(toK))}</b></button></div>
    ${calOpen(fromId) ? calendar(fromId, fromK, { range: [fromK, toK] }) : ''}${calOpen(toId) ? calendar(toId, toK, { range: [fromK, toK] }) : ''}`;

  // ---------- Finanse (ekran główny modułu) ----------
  function viewHome() {
    const T = today(), H = F.histDays(), last = H[H.length - 1], prev = H.length > 1 ? H[H.length - 2] : null;
    const dl = prev ? F.r2(last.net - prev.net) : 0;
    const [a, b] = monthRange(ym(T)), r = F.result(a, b);
    const todaySum = F.sum(F.expIn(T, T));
    // v57 (przegląd designu, pkt 5): lista wierszy z ikoną, nazwą i jedną liczbą (zamiast kafelków 2×n z v48)
    const fn = (href, icon, t, v, neg) => `<a class="dfn frowfn" href="${href}"><div class="dico gold">${icon}</div><span class="txt"><span class="t">${t}</span><span class="s">${neg ? '<span style="color:var(--danger)">' + esc(v.slice(0, neg.length)) + '</span>' + esc(v.slice(neg.length)) : esc(v)}</span></span><span class="chev" aria-hidden="true">${J.chev}</span></a>`;
    const pv = F.planView(ym(T)), ct = F.cushTarget(), gl = F.goals(), gt = F.goalsTotal();
    return `<main class="screen u-rel">${topbar('Finanse')}
      <div class="dscroll" data-scroll="fin-home">
        <a class="dcard gold u-gap6" href="#/fin/worth">
          <div class="dhead u-minh0"><div class="eyebrow">Majątek netto</div><div class="u-fs12 u-muted">${last ? 'stan na ' + esc(F.dlabelY(last.d)) : 'brak wpisów'}</div></div>
          <div class="fbig"${negSt(F.net())}>${F.money(F.net())}</div>
          <div class="u-fs13" style="color:${dl > 0 ? 'var(--ok)' : dl < 0 ? 'var(--danger) !important' : 'var(--muted)'}">${!last ? 'Dodaj pierwsze aktywo lub zobowiązanie' : prev ? esc(F.signed(dl)) + ' od poprzedniej aktualizacji' : 'pierwszy wpis'}</div>
        </a>
        <a class="dcard" href="#/fin/result">
          <div class="dhead u-minh0"><div class="eyebrow">${esc(monthTitle(T))}</div><div class="u-fs12 u-muted">wynik miesiąca</div></div>
          <div class="f3">
            <div><span>Przychody</span><b class="u-c-ok">${F.money(r.inc)}</b></div>
            <div><span>Wydatki</span><b class="u-c-danger">${F.money(r.exp)}</b></div>
            <div><span>Wynik</span><b class="u-fw700" style="color:${r.res >= 0 ? 'var(--text)' : 'var(--danger)'}">${esc(F.signed(r.res))}</b></div>
          </div>
        </a>
        <div class="dcard u-row u-ai-center u-gap12">
          <button class="ftoday" data-a="fhometoday" aria-label="${esc('Dzisiejsze wydatki: ' + F.money(todaySum) + '. Otwórz listę wydatków')}">
            <span class="u-f-1 u-minw0 u-flex u-col u-gap3 u-ta-left">
            <span class="eyebrow">Dziś · ${esc(F.dlabel(T))}</span>
            <span class="u-fs15 u-nowrap u-clip u-ellipsis">Wydatki: <b class="u-ff-display">${F.money(todaySum)}</b></span></span>
            <span class="u-c-dim u-flex">${J.chev}</span></button>
          <button class="fadd" data-a="faddopen" data-from="home">${J.plus}Dodaj wydatek</button>
        </div>
        ${okbox(U.home.msg)}
        <div class="eyebrow">Funkcje</div>
        <div class="flistfn">${fn('#/fin/worth', J.trend, 'Majątek', F.money(F.net()), isNeg(F.net()) ? F.money(F.net()) : '')}
        ${fn('#/fin/exp', J.cart, 'Wydatki', 'Dziś ' + F.money(todaySum))}
        ${fn('#/fin/exp/cat', J.pie, 'Wydatki wg kategorii', monthTitle(T))}
        ${fn('#/fin/plan', J.plan, 'Planer wydatków', pv.plan > 0 ? (pv.left >= 0 ? 'Zostało ' + F.money(pv.left) : 'Ponad plan o ' + F.money(-pv.left)) : 'Brak planu na ten miesiąc')}
        ${fn('#/fin/cush', J.shield, 'Poduszka bezpieczeństwa', ct > 0 ? pf(F.cushSum() / ct * 100) + ' celu' : 'Ustaw cel poduszki')}
        ${fn('#/fin/goals', J.target, 'Cele finansowe', gl.length ? pf2(gt.pct) + ' · ' + gl.length + ' ' + C.plural(gl.length, 'cel', 'cele', 'celów') : 'Brak celów')}
        ${fn('#/fin/inv', J.invest, 'Inwestycje', F.money(F.sum(F.invIn(T.slice(0, 4) + '-01-01', T).map((e) => ({ amt: e.amt })))) + ' w ' + T.slice(0, 4))}
        ${fn('#/fin/ret', J.umbrella, 'Emerytura', F.emerComps().length ? F.money(F.emerSum()) : 'Brak składników')}
        ${fn('#/fin/result', J.cash, 'Wynik finansowy', F.signed(r.res) + ' w tym miesiącu', isNeg(r.res) ? F.signed(r.res) : '')}</div>
      </div>
      ${U.add ? addOverlay() : ''}${U.cats ? catsOverlay() : ''}</main>`;
  }

  // v94 (Finanse 1): kwota ujemna na czerwono (--danger). Styl w linii z !important, bo reguły v91 w styles.css wymuszają biały / zielony kolor.
  const isNeg = (v) => v < 0 && F.r2(v) !== 0;
  const negSt = (v) => (isNeg(v) ? ' style="color:var(--danger) !important"' : '');
  const pvHtml = (t) => esc(t).replace(/^(Majątek netto po zmianie: )(−[\d  ]+,\d\d zł)/, '$1<span style="color:var(--danger)">$2</span>');

  // v99 (Finanse 4): procenty zawsze z dwoma miejscami; `pf` (do jednego miejsca, bez zera na końcu) zostaje tylko dla Poduszki
  const pf2 = (x) => (Math.round(x * 100) / 100).toFixed(2).replace('.', ',') + '%';
  const pf = (x) => String(Math.round(x * 10) / 10).replace('.', ',') + '%';

  // ---------- Planer wydatków (v27, makieta FinPlan 03.11.2026) ----------
  // Plan miesięczny i (od v52, makieta) osobny plan roku wpisywane dla każdej aktywnej kategorii wydatków.
  // Okresy: wstecz bez limitu, do grudnia przyszłego roku (decyzja właściciela).
  const planMax = () => (+today().slice(0, 4) + 1);
  const prevYm = (k) => { const y = +k.slice(0, 4), m = +k.slice(5, 7); return m === 1 ? (y - 1) + '-12' : y + '-' + String(m - 1).padStart(2, '0'); };
  function planDoCopy() { const P = U.plan, pk = prevYm(P.ym); F.planCopy(pk, P.ym); P.confirm = false; P.err = false; P.msg = 'Skopiowano plan z miesiąca: ' + monthTitle(pk + '-01') + '.'; R_(); const h = document.querySelector('.dscroll[data-scroll="fin-plan"]'); if (h) planToast(h, h.querySelector('.seg'), P.msg, false); }
  // v28: filtr na żywo – bez przerysowania, pole zachowuje fokus
  function planFilter() {
    const q = window.FinImport.norm(U.plan.q || ''); let n = 0, m = 0;
    document.querySelectorAll('.fprow').forEach((r) => {
      const lk = r.dataset.locked === '1', ok = !q || r.dataset.pn.indexOf(q) >= 0;
      r.hidden = !ok; if (!lk) { m++; if (ok) n++; }
      const g = r.querySelector('button.fpgrip'); if (g) g.hidden = !!q;
    });
    const h = document.getElementById('fp-help'); if (h) h.textContent = q ? 'Pokazano ' + n + ' z ' + m + ' kategorii. Podsumowanie dotyczy wszystkich kategorii.' : 'Przeciągnij uchwyt, aby zmienić kolejność – dotyczy wszystkich miesięcy i roku.';
    const e = document.querySelector('.fpnone'); if (e) e.hidden = !(q && !n);
    const pn = document.querySelector('.fpnote'), po = document.querySelector('.fprow[data-locked="1"]'); if (pn) pn.hidden = !!po && po.hidden;   // v68 (N10): notka znika razem z wierszem „Pozostałe”
    const c = document.querySelector('[data-a=fpqclear]'); if (c) c.hidden = !U.plan.q;
  }
  // v28: kolejność kategorii planera (wspólna dla miesięcy i roku); „Pozostałe” zawsze na końcu
  const worthMove = (id, to) => F.moveItem(id, to);   // v78 (Finanse 1)
  function planMove(id, to) {
    const ids = F.planOrder(), from = ids.indexOf(id); if (from < 0 || to < 0 || to >= ids.length || to === from) return false;
    ids.splice(from, 1); ids.splice(to, 0, id); F.planSetOrder(ids); return true;
  }
  function planInit() { const T = today(); U.plan.ym = ym(T); U.plan.y = +T.slice(0, 4); U.plan.msg = ''; U.plan.err = false; U.plan.confirm = false; U.plan.q = ''; }
  // v73: po zatwierdzeniu pola planu ekran nie jest przerysowywany (dotknięcie następnego pola lub przycisku przepadało).
  // Podmieniane są tylko elementy bez przycisków i pól: karta sumy, komunikat oraz opis i pasek wierszy.
  // Edytowane pole zostaje w tym samym miejscu ekranu, także gdy nad listą pojawi się komunikat.
  function planRefresh(el) {
    const host = el.closest('.dscroll');
    const t = document.createElement('template'); t.innerHTML = viewPlan();
    const swap = (sel, from, root) => { const a = (root || host).querySelector(sel), b = from.querySelector(sel); if (a && b) a.replaceWith(b); };
    swap('.fpsum', t.content);
    t.content.querySelectorAll('.fprow').forEach((n) => {
      const o = host.querySelector('.fprow[data-pid="' + n.dataset.pid + '"]'); if (!o) return;
      swap('.fpname', n, o); swap('.fprog', n, o);
    });
    const rw = el.closest('.fprow'); if (U.plan.msg && rw) planToast(host, rw, U.plan.msg, U.plan.err); else planToastOff();
    const r = U.plan, row = F.planView(r.scope === 'year' ? String(r.y) : r.ym).rows.find((x) => x.id === el.dataset.cat);
    el.value = row && row.plan > 0 ? row.plan.toFixed(2).replace('.', ',') : ''; el.classList.remove('fmtbad');
  }
  // v75 (Z1): komunikat planera to dymek wyjęty z układu (position:absolute w przewijanej liście), więc nic się nie przesuwa
  // i dotknięcie zaraz po błędzie nie przepada. Pod kotwicą (wiersz z błędem, przełącznik Miesiąc/Rok); gdy brakuje miejsca – nad nią.
  // Przewija się razem z listą. Znika po pisaniu, po dotknięciu gdziekolwiek i po 5 s; nie przechwytuje dotyku (pointer-events:none).
  let planToastT = 0;
  function planToastOff() {
    clearTimeout(planToastT); document.removeEventListener('pointerdown', planToastOff, true);
    document.querySelectorAll('.fpmsg').forEach((n) => n.remove());
  }
  function planToast(host, anchor, text, err) {
    planToastOff(); if (!host || !anchor || !text) return;
    const n = document.createElement('div'); n.className = 'fpmsg' + (err ? ' err' : ''); n.setAttribute('role', 'status'); n.textContent = text;
    host.appendChild(n);
    const hr = host.getBoundingClientRect(), ar = anchor.getBoundingClientRect(), nh = n.offsetHeight;
    const below = ar.bottom - hr.top + 4 + nh <= host.clientHeight;
    n.style.top = (below ? ar.bottom - hr.top + host.scrollTop + 4 : ar.top - hr.top + host.scrollTop - 4 - nh) + 'px';
    document.addEventListener('pointerdown', planToastOff, true);
    planToastT = setTimeout(planToastOff, 5000);
  }
  function viewPlan() {
    const P = U.plan; if (!P.ym) planInit();
    const isY = P.scope === 'year', key = isY ? String(P.y) : P.ym, v = F.planView(key);
    const over = v.spent > v.plan, col = over ? 'var(--danger)' : okC;
    const tp = v.plan > 0 ? v.spent / v.plan * 100 : (v.spent > 0 ? 100 : 0);
    const title = isY ? String(P.y) : monthTitle(P.ym + '-01');
    const nextOff = isY ? P.y >= planMax() : P.ym >= planMax() + '-12';
    const pm = +P.ym.slice(5, 7), prevKey = pm === 1 ? (+P.ym.slice(0, 4) - 1) + '-12' : P.ym.slice(0, 4) + '-' + String(pm - 1).padStart(2, '0');
    const prevPlan = F.planMonth(prevKey), prevHas = Object.keys(prevPlan).length > 0;
    const prevLbl = monthTitle(prevKey + '-01'), curLbl = monthTitle(P.ym + '-01');
    // v28: filtr kategorii (bez wielkości liter i polskich znaków); przeciąganie wyłączone podczas filtrowania
    const nq = window.FinImport.norm(P.q || ''), cnt = v.rows.filter((r) => !r.locked).length;
    const vis = (r) => !nq || window.FinImport.norm(r.name).indexOf(nq) >= 0;
    const nVis = v.rows.filter((r) => !r.locked && vis(r)).length;
    const fmtP = (n) => (n > 0 ? n.toFixed(2).replace('.', ',') : '');
    const rows = v.rows.map((r) => {
      const ov = r.spent > r.plan, c = ov ? 'var(--danger)' : okC, pc = r.plan > 0 ? r.spent / r.plan * 100 : (r.spent > 0 ? 100 : 0);
      // v57 (przegląd designu, pkt 7): niższy wiersz – nazwa z „Zostało / Ponad plan” pod spodem, kolumny Wydano i Plan (96 px),
      // cienki pasek wykorzystania pod wierszem i uchwyt kolejności zostają (decyzja 13 i decyzja właściciela z 03.12.2026)
      const field = r.locked
        ? `<div class="fpc fpcp"><span class="fplab">Plan</span><div class="fpval">${r.plan > 0 ? F.money(r.plan) : '—'}</div></div>`
        : `<label class="fpc fpcp"><span class="fplab">Plan (zł)</span><input class="finput amt fpin" type="text" inputmode="decimal" maxlength="12" placeholder="0,00" value="${fmtP(r.plan)}" data-in="fin-plan" data-cat="${esc(r.id)}" aria-label="${esc('Plan: ' + r.name)}" autocomplete="off"></label>`;
      const grip = r.locked ? '<span class="fpgrip ph" aria-hidden="true"></span>' : `<button class="fpgrip" data-pgrip="${esc(r.id)}" aria-label="${esc('Zmień kolejność: ' + r.name)}" aria-describedby="fp-help"${nq ? ' hidden' : ''}>${I.grip}</button>`;
      return `<div class="dcard fprow fpslim" data-pid="${esc(r.id)}"${r.locked ? ' data-locked="1"' : ''} data-pn="${esc(window.FinImport.norm(r.name))}"${vis(r) ? '' : ' hidden'}>
        <div class="fpline">${grip}${dot(r.color)}<div class="fpname"><span class="n">${esc(r.name)}</span><span class="l" style="color:${c}">${ov ? F.money(F.r2(r.spent - r.plan)) : F.money(F.r2(r.plan - r.spent))}</span></div>
          <div class="fpc"><span class="fplab">Wydano</span><div class="fpval">${F.money(r.spent)}</div></div>${field}</div>
        <div class="fprog small" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${Math.round(Math.min(100, pc))}" aria-label="${esc('Wykorzystanie planu: ' + r.name)}"><span style="width:${Math.min(100, Math.round(pc * 10) / 10)}%;background:${c}"></span></div></div>`;
    }).join('');
    return `<main class="screen u-rel">${topbar('Planer wydatków')}
      <div class="dscroll" data-scroll="fin-plan">
        ${seg([['month', 'Miesiąc'], ['year', 'Rok']], P.scope, 'fpscope').replace('class="seg"', 'class="seg tall"')}
        <div class="navrow"><button class="iconbtn soft boxed" data-a="fpprev" aria-label="Poprzedni okres">${I.prev}</button>
          <div class="big l">${esc(title)}</div>
          <button class="iconbtn soft boxed" data-a="fpnext" aria-label="Następny okres"${nextOff ? ' disabled' : ''}>${I.next}</button></div>
        <div class="dcard fpsum u-gap8" style="border-color:${over ? '#6A2F36' : '#2C6A48'}">
          <div class="eyebrow">${esc(isY ? 'Rok ' + P.y : title)}</div>
          <div class="u-ff-display u-fs28 u-fw700" style="color:${col}">${over ? 'Ponad plan o ' + F.money(F.r2(v.spent - v.plan)) : 'Zostało ' + F.money(v.left)}</div>
          <div class="fprog" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${Math.round(Math.min(100, tp))}" aria-label="Wykorzystanie planu"><span style="width:${Math.min(100, Math.round(tp * 10) / 10)}%;background:${col}"></span></div>
          <div class="u-fs13 u-muted">Wydano ${F.money(v.spent)} z ${F.money(v.plan)}${v.plan > 0 ? ' · ' + pf2(tp) : ' · brak planu'}</div>
</div>
        ${isY ? '' : P.confirm ? `<div class="fpconfirm" role="alertdialog" aria-label="Zastąpienie planu">
            <div class="u-fs14 u-lh1_45">Plan miesiąca ${esc(curLbl)} zostanie zastąpiony planem z miesiąca: ${esc(prevLbl)}. Zastąpić?</div>
            <div class="u-flex u-gap10"><button class="btn-cancel small" data-a="fpcopyno">Anuluj</button><button class="fpreplace" data-a="fpcopyok">Zastąp plan</button></div></div>`
          : prevHas ? `<button class="btn2 u-minh44" data-a="fpcopy">${esc('Skopiuj z poprzedniego miesiąca (' + prevLbl + ')')}</button>`
          : `<button class="btn2 off u-minh44" disabled>${esc('Brak planu w poprzednim miesiącu (' + prevLbl + ')')}</button>`}
        <div class="fsearch fpsearch">${J.search}<input type="text" maxlength="24" aria-label="Szukaj kategorii" placeholder="Szukaj kategorii…" value="${esc(P.q || '')}" data-in="fin-planq" autocomplete="off"><button class="fpclear" data-a="fpqclear" aria-label="Wyczyść wyszukiwanie"${P.q ? '' : ' hidden'}>${I.close}</button></div>
        <div class="eyebrow u-p4-2-0">Kategorie wydatków</div>
        <div id="fp-help" class="fphint u-fs12 u-lh1_4 u-c-dim">${nq ? esc('Pokazano ' + nVis + ' z ' + cnt + ' kategorii. Podsumowanie dotyczy wszystkich kategorii.') : 'Przeciągnij uchwyt, aby zmienić kolejność – dotyczy wszystkich miesięcy i roku.'}</div>
        <div class="para fpnone u-p6-2"${nq && !nVis ? '' : ' hidden'}>Brak pasujących kategorii.</div>
        <div class="fplist">${rows}</div>
        ${v.otherMode ? `<div class="fnote fpnote" role="note"${nq && vis({ name: 'Pozostałe (bez kategorii z listy)' }) === false ? ' hidden' : ''}>${esc('Wydatki z trybu „' + (v.otherMode === 'custom' ? 'Własne' : 'Domyślne') + '” są w „Pozostałe”. Ich plany wrócą, gdy przełączysz kategorie z powrotem na „' + (v.otherMode === 'custom' ? 'Własne' : 'Domyślne') + '”.')}</div>` : ''}
      </div></main>`;
  }


  // ---------- Cele (v19) ----------
  const okC = 'var(--ok)', goldC = 'var(--gold)';
  function goalCheck(D) {
    const t = cnum(D.target), s = D.saved === '' ? 0 : cnum(D.saved), nameOk = String(D.name).trim() !== '';
    const ok = nameOk && t !== null && t > 0 && s !== null;
    const msg = ok ? 'Realizacja: ' + pf2(s / t * 100) + (s >= t ? ' – cel osiągnięty' : ' · brakuje ' + F.money(F.r2(t - s)))
      : (!nameOk ? 'Podaj nazwę celu.' : (fmtBad('fin-gtarget', D.target) ? '' : fmtBad('fin-gsaved', D.saved) ? '' : t === null || t <= 0 ? 'Podaj kwotę docelową większą od zera.' : 'Podaj poprawną odłożoną kwotę.'));
    return { ok, t, s, msg };
  }
  function viewGoals() {
    const list = F.goals(), T = F.goalsTotal();
    const cards = list.map((g) => {
      const p = g.target > 0 ? g.saved / g.target * 100 : 0, done = g.saved >= g.target, col = done ? okC : goldC;
      const note = done ? (g.saved > g.target ? 'Cel osiągnięty – nadwyżka ' + F.money(F.r2(g.saved - g.target)) : 'Cel osiągnięty') : 'Brakuje ' + F.money(F.r2(g.target - g.saved));
      return `<div class="dcard u-gap8">
        <div class="u-flex u-ai-center u-gap10"><div class="u-f-1 u-minw0 u-ff-display u-fs17 u-fw600 u-break">${esc(g.name)}</div>
          <button class="iconbtn soft boxed" data-a="fgedit" data-id="${g.id}" aria-label="${esc('Edytuj cel ' + g.name)}">${J.pen}</button></div>
        <div class="u-flex u-ai-baseline u-gap10"><div class="u-f-1 u-minw0 u-fs14 u-c-c9d3df">${F.money(g.saved)} <span class="u-muted">z ${F.money(g.target)}</span></div><b class="u-ff-display u-fs18" style="color:${col}">${pf2(p)}</b></div>
        <div class="fprog" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${Math.round(Math.min(100, p))}" aria-label="${esc('Realizacja celu ' + g.name)}"><span style="width:${Math.min(100, Math.round(p * 10) / 10)}%;background:${col}"></span></div>
        <div class="u-fs13" style="color:${done ? okC : 'var(--muted)'}">${note}</div>
        ${g.asset ? `<div class="u-flex u-ai-center u-gap8"><span class="fbadge goal">Cel</span><span class="u-fs12 u-muted u-minw0 u-break">${esc('Powiązany z Majątkiem: ' + g.asset.name + '. Kwotę zmienisz tu albo w Majątku.')}</span></div>` : ''}</div>`;
    }).join('');
    const D = U.goals.dlg;
    let modal = '';
    if (D) {
      const c = goalCheck(D), freeA = F.goalFreeAssets(D.id), selA = D.aid ? freeA.find((i) => i.id === D.aid) || null : null;
      const fld = (lab, key, val, mode, ph, max) => `<label class="ffield"><span class="u-fs13 u-muted">${lab}</span><input class="finput${mode ? ' amt' : ''}${fmtCls('fin-g' + key, val)}" type="text"${mode ? ` inputmode="${mode}"` : ''} maxlength="${max}" value="${esc(val)}" placeholder="${ph}" data-in="fin-g${key}" autocomplete="off">${fmtMsg('fin-g' + key, val)}</label>`;
      modal = `<div class="modal-wrap"><div class="modal gold" role="dialog" aria-modal="true" aria-label="${D.id ? 'Edytuj cel' : 'Nowy cel'}">
        <div class="u-ff-display u-fs18 u-fw600">${D.id ? 'Edytuj cel' : 'Nowy cel'}</div>
        ${fld('Nazwa celu *', 'name', D.name, '', 'np. Wakacje', 40)}
        ${fld('Kwota docelowa (zł) *', 'target', D.target, 'decimal', '0,00', 12)}
        ${fld(selA ? esc('Kwota na aktywie „' + selA.name + '” (zł)') : 'Odłożono dotychczas (zł)', 'saved', D.saved, 'decimal', '0,00', 12)}
        <div class="u-flex u-col u-gap6"><span class="u-fs13 u-muted">Powiązanie z Majątkiem (opcjonalnie)</span>
          <div class="fglink" role="radiogroup" aria-label="Aktywo powiązane z celem">
            <button role="radio" aria-checked="${!selA}" class="fgopt${selA ? '' : ' on'}" data-a="fglink" data-aid="">Bez powiązania (kwota wpisywana ręcznie)</button>
            ${freeA.map((i) => `<button role="radio" aria-checked="${!!selA && selA.id === i.id}" class="fgopt${selA && selA.id === i.id ? ' on' : ''}" data-a="fglink" data-aid="${i.id}"><span class="u-f-1 u-minw0 u-break">${esc(i.name)}</span><b class="u-ff-display u-f-none">${F.money(i.val)}</b></button>`).join('')}</div>
          <div class="u-fs12 u-lh1_4 u-muted">${selA ? 'Aktywo dostanie plakietkę „Cel” w Majątku. Zmiana kwoty tutaj zapisze się też w Majątku (wpis w historii), a zmiana w Majątku od razu zmieni cel.' : freeA.length ? 'Wybierz aktywo, którego kwota ma być kwotą odłożoną na ten cel.' : 'Brak wolnych aktywów (aktywa poduszki i innych celów są pominięte).'}</div></div>
        <div data-gpv role="status" class="u-fs13 u-lh1_4" style="color:${c.ok ? 'var(--text-2)' : '#F2D9A0'}">${esc(c.msg)}</div>
        <div class="u-flex u-gap10"><button class="btn-cancel small" data-a="fgclose">Anuluj</button><button class="primary gold${c.ok ? '' : ' dim'} u-h48 u-fs14" data-a="fgsave">${D.id ? 'Zapisz zmiany' : 'Dodaj cel'}</button></div>
        ${D.id ? (D.confirm ? `<div class="fconfirm" role="alert"><div>Usunąć cel „${esc(D.name)}”? Tej operacji nie można cofnąć.</div><div class="u-flex u-gap10"><button class="btn-cancel small" data-a="fgdelno">Zostaw</button><button class="btn-del u-h44 u-fs14" data-a="fgdelyes">Usuń cel</button></div></div>`
          : `<button class="btn-del u-h44 u-fs14" data-a="fgdelask">${J.trash}Usuń cel</button>`) : ''}
      </div></div>`;
    }
    return `<main class="screen u-rel">${topbar('Cele')}
      <div class="dscroll" data-scroll="fin-goals">
        <button class="primary gold u-f-none" data-a="fgnew">${J.plusL}<span>Dodaj cel</span></button>
        ${list.length ? `<div class="dcard gold u-gap8">
            <div class="dhead u-minh0 u-ai-baseline"><div class="eyebrow">Wszystkie cele</div><div class="u-ff-display u-fs24 u-fw700" style="color:${T.pct >= 100 ? okC : goldC}">${pf2(T.pct)}</div></div>
            <div class="fprog" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${Math.round(Math.min(100, T.pct))}" aria-label="Łączna realizacja celów"><span style="width:${Math.min(100, Math.round(T.pct * 10) / 10)}%;background:${T.pct >= 100 ? okC : goldC}"></span></div>
            <div class="u-fs13 u-muted">${F.money(T.saved)} z ${F.money(T.target)} · ${list.length} ${C.plural(list.length, 'cel', 'cele', 'celów')}</div></div>`
          : '<div class="dcard"><div class="para u-fs14">Brak celów. Dodaj pierwszy cel i ustaw kwotę docelową.</div></div>'}
        ${cards}
      </div>${modal}</main>`;
  }

  // ---------- Inwestycje (v19) ----------
  // v20: statystyki ustawiają się na najnowszym wpisie – rok wpisu i 1. dzień jego miesiąca jako „Od daty”.
  function invInit() {
    const V = U.inv, mx = F.invs().reduce((m, e) => (e.d > m ? e.d : m), '');
    V.mode = 'y'; V.yr = mx ? +mx.slice(0, 4) : +today().slice(0, 4); V.from = mx ? mx.slice(0, 8) + '01' : ym(today()) + '-01';
    // v37 (makieta v184): widok Statystyki · ROI · Historia wpłat (domyślnie Statystyki); historia domyślnie w miesiącu ostatniego wpisu
    V.tab = 'stat'; V.rd = null; V.hmode = 'm'; V.hym = mx ? mx.slice(0, 7) : ym(today()); V.hfy = mx ? +mx.slice(0, 4) : +today().slice(0, 4); V.hfrom = V.from;
  }
  function invCheck(D) {
    const a = cnum(D.amt), dateOk = /^\d{4}-\d{2}-\d{2}$/.test(D.d) && D.d >= MIN_DATE && D.d <= today(), goalOk = String(D.goal).trim() !== '';
    const ok = a !== null && a > 0 && goalOk && dateOk;
    return { ok, a, msg: ok ? '' : (fmtBad('fin-vamt', D.amt) ? '' : a === null || a <= 0 ? 'Podaj kwotę większą od zera.' : (!goalOk ? 'Podaj cel inwestycji.' : 'Podaj poprawną datę (od 01.01.2000 do dziś).')) };
  }
  function viewInvest() {
    const V = U.inv, T = today();
    if (!V.yr || !V.from) invInit();
    let a, b, label, nextOff = false;
    if (V.mode === 'y') { a = V.yr + '-01-01'; b = V.yr + '-12-31'; label = 'Zainwestowano w roku'; nextOff = V.yr >= +T.slice(0, 4); }
    else { a = V.from; b = T; label = 'Zainwestowano od ' + F.dlabelY(V.from); }
    const per = F.invIn(a, b), total = F.r2(per.reduce((t, e) => t + e.amt, 0));
    const CO = F.invColors(), grp = {};
    per.forEach((e) => { const k = F.gkey(e.goal); grp[k] = F.r2((grp[k] || 0) + e.amt); });
    const gk = Object.keys(grp).sort((x, y) => grp[y] - grp[x]);
    let acc = 0;
    const stops = gk.map((k) => { const p = total > 0 ? grp[k] / total * 100 : 0, s0 = acc; acc += p; return CO.color(k) + ' ' + s0.toFixed(2) + '% ' + Math.min(100, acc).toFixed(2) + '%'; });
    const legend = gk.map((k) => ({ name: CO.names[k], color: CO.color(k), amt: F.money(grp[k]), pct: pf2(grp[k] / total * 100) }));
    const rows = per.slice().reverse().sort((x, y) => (x.d < y.d ? 1 : x.d > y.d ? -1 : 0));   // ta sama data – później dodany wyżej
    const D = V.dlg;
    let modal = '';
    if (D) {
      const c = invCheck(D), opts = F.invGoalOpts(), gsel = String(D.goal).trim();
      const cOk = String(D.custom || '').trim() !== '';
      modal = `<div class="modal-wrap"><div class="modal gold" role="dialog" aria-modal="true" aria-label="${D.id ? 'Edytuj inwestycję' : 'Nowa inwestycja'}">
        <div class="u-ff-display u-fs18 u-fw600">${D.id ? 'Edytuj inwestycję' : 'Nowa inwestycja'}</div>
        <label class="ffield"><span class="u-fs13 u-muted">Kwota inwestycji (zł) *</span><input class="finput amt${fmtCls('fin-vamt', D.amt)}" type="text" inputmode="decimal" maxlength="12" placeholder="0,00" value="${esc(D.amt)}" data-in="fin-vamt" autocomplete="off">${fmtMsg('fin-vamt', D.amt)}</label>
        <div class="ffield"><span class="u-fs13 u-muted">Cel inwestycji *</span>
          <button class="select fdd${D.dd ? ' open' : ''}" data-a="fvdd" aria-haspopup="listbox" aria-expanded="${!!D.dd}" aria-label="${esc('Cel inwestycji: ' + (gsel || 'Wybierz cel inwestycji'))}"><span class="u-minw0" style="color:${gsel ? 'var(--text)' : 'var(--muted)'}">${esc(gsel || 'Wybierz cel inwestycji')}</span><span class="frot${D.dd ? ' up' : ''}">${J.down}</span></button>
          ${D.dd ? `<div class="fddbox"><div class="fddlist" role="listbox" aria-label="Cele inwestycji">${opts.map((o) => { const on = F.gkey(D.goal) === o.k; return `<div class="u-flex u-ai-center u-gap4"><button role="option" aria-selected="${on}" class="fddopt${on ? ' on' : ''}" data-a="fvpick" data-v="${esc(o.name)}"><span class="u-f-1 u-minw0">${esc(o.name)}</span><span class="u-fs11 u-c-dim">${o.tag}</span></button>${o.tag === 'własny' ? `<button class="iconbtn soft" data-a="fvgdel" data-v="${esc(o.name)}" aria-label="${esc('Usuń własny cel ' + o.name)}">${J.x}</button>` : ''}</div>`; }).join('')}</div>
            <label for="fvcustom" class="u-fs12 u-muted u-p4-2-0">Własny cel – wpisz nazwę i dodaj do listy</label>
            <div class="u-flex u-gap8"><input id="fvcustom" class="finput" type="text" maxlength="30" placeholder="np. Fundusz emerytalny" value="${esc(D.custom || '')}" data-in="fin-vcustom" autocomplete="off"><button class="fadd gold${cOk ? "" : " off"} u-f-none" data-a="fvgadd">Dodaj cel</button></div></div>` : ''}</div>
        <div class="ffield"><span class="u-fs13 u-muted">Data *</span>
          ${A.dateBtn(D.d, 'fvdate', '', 'Data inwestycji')}</div>
        <div data-vpv role="status" class="u-fs13 u-lh1_4 u-c-f2d9a0">${esc(c.msg)}</div>
        <div class="u-flex u-gap10"><button class="btn-cancel small" data-a="fvclose">Anuluj</button><button class="primary gold${c.ok ? '' : ' dim'} u-h48 u-fs14" data-a="fvsave">${D.id ? 'Zapisz zmiany' : 'Dodaj inwestycję'}</button></div>
        ${D.id ? (D.confirm ? `<div class="fconfirm" role="alert"><div>Usunąć ten wpis? Tej operacji nie można cofnąć.</div><div class="u-flex u-gap10"><button class="btn-cancel small" data-a="fvdelno">Zostaw</button><button class="btn-del u-h44 u-fs14" data-a="fvdelyes">Usuń wpis</button></div></div>`
          : `<button class="btn-del u-h44 u-fs14" data-a="fvdelask">${J.trash}Usuń inwestycję</button>`) : ''}
      </div></div>`;
    }
    if (!V.tab) V.tab = 'stat';
    const tabs = `<div class="seg small gold tint big" role="radiogroup" aria-label="Widok inwestycji">${[['stat', 'Statystyki'], ['roi', 'ROI'], ['hist', 'Historia wpłat']].map(([v, l]) => `<button role="radio" aria-checked="${V.tab === v}" class="${V.tab === v ? 'on' : ''}" data-a="fvtab" data-v="${v}">${l}</button>`).join('')}</div>`;
    if (V.tab !== 'stat') return `<main class="screen u-rel">${topbar('Inwestycje')}
      <div class="dscroll" data-scroll="fin-inv">${tabs}${V.tab === 'roi' ? invRoi() : invHist(CO)}</div>${modal}${V.rd ? invRoiDlg() : ''}</main>`;
    return `<main class="screen u-rel">${topbar('Inwestycje')}
      <div class="dscroll" data-scroll="fin-inv">${tabs}
        <button class="primary gold u-f-none" data-a="fvnew">${J.plusL}<span>Dodaj inwestycję</span></button>
        <div class="dcard u-gap10">
          <div class="eyebrow">Statystyki</div>
          ${seg([['y', 'Rok'], ['f', 'Od daty']], V.mode, 'fvmode').replace('class="seg"', 'class="seg small gold tint"')}
          ${V.mode !== 'f' ? `<div class="navrow">
              <button class="iconbtn soft boxed" data-a="fvnav" data-d="-1" aria-label="Poprzedni okres">${I.prev}</button>
              <div class="big">${esc(String(V.yr))}</div>
              <button class="iconbtn soft boxed" data-a="fvnav" data-d="1" aria-label="Następny okres"${nextOff ? ' disabled' : ''}>${I.next}</button></div>`
            : `<div class="ffield"><span class="eyebrow">Od dnia</span>${A.dateBtn(V.from, 'fvfrom', '', 'Od dnia')}</div>`}
          <div class="u-ta-left u-flex u-col u-gap2"><div class="u-fs13 u-muted">${esc(label)}</div><div class="fbig u-c-gold">${F.money(total)}</div>
            <div class="u-fs12 u-muted">${per.length} ${C.plural(per.length, 'wpis', 'wpisy', 'wpisów')}${gk.length ? ' · ' + gk.length + ' ' + C.plural(gk.length, 'cel', 'cele', 'celów') : ''}</div></div>
          ${per.length ? `<div class="u-flex u-jc-center u-p6-0"><div class="fpie" role="img" aria-label="${esc('Wykres kołowy: ' + legend.map((l) => l.name + ' ' + l.pct).join(', '))}" style="background:conic-gradient(${stops.join(', ')})"><div><span>Razem</span><b>${F.money(total)}</b></div></div></div>
            <div class="flegend">${legend.map((l) => `<div>${dot(l.color)}<span class="u-f-1 u-minw0">${esc(l.name)}</span><span class="u-ta-right"><b>${l.amt}</b><small>${l.pct}</small></span></div>`).join('')}</div>`
            : '<div class="para u-ta-center u-fs14 u-p8-0">Brak inwestycji w wybranym okresie.</div>'}
        </div>
        ${rows.length ? invEntries(rows, CO) : ''}
      </div>${modal}</main>`;
  }
  const invRow = (e, CO) => `<button class="frow fvrow" data-a="fvedit" data-id="${e.id}" aria-label="${esc('Edytuj inwestycję: ' + e.goal + ', ' + F.money(e.amt) + ', ' + F.dlabelY(e.d))}">${dot(CO.color(F.gkey(e.goal)))}<span class="ft"><span>${esc(e.goal)}</span><span>${esc(F.dlabelY(e.d))}</span></span><b class="u-fs15">${F.money(e.amt)}</b><span class="u-c-dim u-flex">${J.chevS}</span></button>`;
  // v99 (Finanse 3): wspólna karta wpisów okresu – „Historia wpłat” i „Statystyki”
  const invEntries = (rows, CO) => `<div class="dcard tight u-pb6"><div class="dhead"><div class="eyebrow">Wpisy w okresie</div></div>${rows.map((e) => invRow(e, CO)).join('')}</div>`;
  // v37: Historia wpłat – własny okres Miesiąc / Rok / Od daty (niezależny od statystyk), suma, liczba i lista wpisów (dotknięcie = edycja)
  function invHist(CO) {
    const V = U.inv, T = today(), m = V.hmode;
    let a, b, lab, nextOff = false, per = '';
    if (m === 'm') { a = V.hym + '-01'; b = V.hym + '-31'; lab = 'Wpłacono w miesiącu'; nextOff = V.hym >= ym(T); per = C.MONTH_NOM[+V.hym.slice(5, 7) - 1] + ' ' + V.hym.slice(0, 4); }
    else if (m === 'y') { a = V.hfy + '-01-01'; b = V.hfy + '-12-31'; lab = 'Wpłacono w roku'; nextOff = V.hfy >= +T.slice(0, 4); per = String(V.hfy); }
    else { a = V.hfrom; b = T; lab = 'Wpłacono od wskazanej daty (' + F.dlabelY(V.hfrom) + ')'; }
    const list = F.invIn(a, b), tot = F.r2(list.reduce((t, e) => t + e.amt, 0));
    const rows = list.slice().reverse().sort((x, y) => (x.d < y.d ? 1 : x.d > y.d ? -1 : 0));
    return `<div class="dcard u-gap12"><div class="eyebrow">Historia wpłat</div>
        ${seg([['m', 'Miesiąc'], ['y', 'Rok'], ['f', 'Od daty']], m, 'fvhmode').replace('class="seg"', 'class="seg small gold tint"')}
        ${m !== 'f' ? `<div class="navrow"><button class="iconbtn soft boxed" data-a="fvhnav" data-d="-1" aria-label="Poprzedni okres">${I.prev}</button><div class="big">${esc(per)}</div>
            <button class="iconbtn soft boxed" data-a="fvhnav" data-d="1" aria-label="Następny okres"${nextOff ? ' disabled' : ''}>${I.next}</button></div>`
          : `<div class="ffield"><span class="eyebrow">Od dnia</span>${A.dateBtn(V.hfrom, 'fvhfrom', '', 'Od dnia')}</div>`}
        <div class="u-flex u-col u-gap2"><div class="u-fs12 u-muted">${esc(lab)}</div><div class="fbig u-c-gold u-fs26">${F.money(tot)}</div><div class="u-fs12 u-muted">${list.length} ${C.plural(list.length, 'wpis', 'wpisy', 'wpisów')}</div></div></div>
      ${list.length ? invEntries(rows, CO)
        : '<div class="dcard u-ta-center u-fs13 u-muted u-p20-16">Brak wpłat w wybranym okresie.</div>'}`;
  }
  // v37: ROI – zwrot z inwestycji (aktywa z Majątku powiązane z celami)
  const rsgn = (v) => (v > 0 ? '+' : '') + F.money(v);
  const rcol = (v) => (v >= 0 ? 'var(--ok)' : 'var(--danger)');
  const rpct = (g, inv) => (inv > 0 ? (g > 0 ? '+' : g < 0 ? '−' : '') + pf2(Math.abs(g) / inv * 100) : '—');
  function invRoi() {
    const comps = F.retComps(), CO = F.invColors(), gname = (k) => CO.names[k] || k;
    const tIn = F.r2(comps.reduce((t, x) => t + x.inv, 0)), tVal = F.r2(comps.reduce((t, x) => t + x.a.val, 0)), tG = F.r2(tVal - tIn);
    const mx = Math.max(1, ...comps.map((x) => Math.abs(x.gain)));
    return `<div class="dcard u-gap12"><div class="eyebrow">Zwrot z inwestycji</div>
        ${comps.length ? `<div class="u-flex u-col u-gap2"><div class="u-fs12 u-muted">${tG >= 0 ? 'Zysk z inwestycji' : 'Strata z inwestycji'}</div><div class="fbig u-fs30" style="color:${rcol(tG)}">${rsgn(tG)}</div><div class="u-fs13 u-fw600" style="color:${rcol(tG)}">${rpct(tG, tIn) + (tIn > 0 ? ' od wpłat' : '')}</div></div>
          <div class="tstats in"><div><div class="l">Wpłacono</div><div class="v u-fs15">${F.money(tIn)}</div></div><div><div class="l">Wartość teraz</div><div class="v u-fs15">${F.money(tVal)}</div></div></div>
          <div class="u-flex u-col">${comps.map((x) => `<button class="froi" data-a="fvrdedit" data-id="${x.l.id}" aria-label="${esc('Edytuj powiązanie: ' + x.a.name + ', ' + rsgn(x.gain))}">
              <span class="r1"><span class="u-fs15 u-fw600">${esc(x.a.name)}</span><b style="color:${rcol(x.gain)}">${rsgn(x.gain)}</b></span>
              <span class="u-fs12 u-muted">Cele: ${esc(x.l.goals.map(gname).join(', '))}</span>
              <span class="r1 u-fs12 u-c-text-2"><span>Wpłacono <span class="u-nowrap">${F.money(x.inv)}</span> → wartość <span class="u-nowrap">${F.money(x.a.val)}</span></span><span class="u-fw600" style="color:${rcol(x.gain)}">${rpct(x.gain, x.inv)}</span></span>
              <span class="bar"><span style="width:${Math.max(4, Math.round(100 * Math.abs(x.gain) / mx))}%;background:${rcol(x.gain)}"></span></span></button>`).join('')}</div>`
          : '<div class="u-fs13 u-lh1_45 u-muted">Powiąż aktywo z Majątku z celami inwestycji, a zobaczysz zysk lub stratę: aktualna wartość aktywa minus suma wpłat na wybrane cele.</div>'}
        <button class="flinkbtn" data-a="fvrdnew" aria-haspopup="dialog">Powiąż aktywo z Majątku</button>
        <div class="u-fs12 u-lh1_4 u-c-dim">Wpłaty = wszystkie wpisy wybranych celów (bez względu na okres statystyk). Wartość aktywa pochodzi z Majątku – zmiana tutaj zapisze się też w Majątku.</div></div>`;
  }
  function rdCalc() {
    const rd = U.inv.rd, isNew = rd.t === 'new', asset = F.items().find((i) => i.id === rd.aid && i.type === 'a');
    const nv = parseVal(rd.val), valOk = isNew || (nv !== null && nv >= 0), ok = !!asset && rd.goals.length > 0 && valOk;
    const inv = F.retInvested(rd.goals), cur = isNew ? (asset ? asset.val : 0) : (nv === null ? 0 : nv);
    const hint = !asset ? 'Wybierz aktywo i co najmniej jeden cel.' : !rd.goals.length ? 'Wybierz co najmniej jeden cel inwestycji.' : !valOk ? (fmtBad('fin-rdval', rd.val) ? '' : 'Wpisz poprawną wartość.') : 'Wpłacono ' + F.money(inv) + ' · wartość ' + F.money(cur) + ' → ' + (cur - inv >= 0 ? 'zysk ' : 'strata ') + F.money(Math.abs(F.r2(cur - inv))) + '.';
    return { ok, hint };
  }
  function invRoiDlg() {
    const rd = U.inv.rd, isNew = rd.t === 'new', links = F.retLinks(), CO = F.invColors(), gname = (k) => CO.names[k] || k;
    const usedA = links.filter((l) => l.id !== rd.id).map((l) => l.aid), usedG = [].concat(...links.filter((l) => l.id !== rd.id).map((l) => l.goals));
    const assets = F.items().filter((i) => i.type === 'a'), freeA = assets.filter((i) => usedA.indexOf(i.id) < 0);
    const freeG = Object.keys(CO.names).sort().filter((k) => usedG.indexOf(k) < 0);
    const asset = assets.find((i) => i.id === rd.aid), { ok, hint } = rdCalc();
    const ttl = isNew ? 'Powiąż aktywo z celami' : (asset ? asset.name : 'Powiązanie');
    return `<div class="modal-wrap"><div class="modal gold" role="dialog" aria-modal="true" aria-label="${esc(ttl)}">
        <div class="u-ff-display u-fs18 u-fw600">${esc(ttl)}</div>
        ${isNew ? `<div class="ffield" role="radiogroup" aria-label="Aktywo z Majątku"><span class="u-fs13 u-muted">Aktywo z Majątku *</span>
          ${freeA.map((i) => `<button role="radio" aria-checked="${rd.aid === i.id}" class="frdopt${rd.aid === i.id ? ' on' : ''}" data-a="fvrdasset" data-id="${i.id}"><span>${esc(i.name)}</span><span class="u-muted">${F.money(i.val)}</span></button>`).join('')}
          ${freeA.length ? '' : '<div class="u-fs13 u-muted">Wszystkie aktywa są już powiązane. Dodaj aktywo w Majątku.</div>'}</div>` : ''}
        <div class="ffield"><span class="u-fs13 u-muted">Cele inwestycji tego aktywa *</span>
          <div class="ttagrow">${freeG.map((k) => { const on = rd.goals.indexOf(k) >= 0; return `<button role="checkbox" aria-checked="${on}" class="frdgoal${on ? ' on' : ''}" style="--gc:${CO.color(k)}" data-a="fvrdgoal" data-k="${esc(k)}">${on ? '✓ ' : ''}${esc(gname(k))}</button>`; }).join('')}</div>
          ${freeG.length ? '' : '<div class="u-fs13 u-muted">Brak wolnych celów – pozostałe są powiązane z innymi aktywami.</div>'}</div>
        ${isNew ? '' : `<label class="ffield"><span class="u-fs13 u-muted">Aktualna wartość aktywa (zł)</span><input class="finput amt${fmtCls('fin-rdval', rd.val)}" type="text" inputmode="decimal" maxlength="12" value="${esc(rd.val)}" data-in="fin-rdval" aria-label="Aktualna wartość aktywa w złotych" autocomplete="off">${fmtMsg('fin-rdval', rd.val)}</label>`}
        <div data-rdhint role="status" class="u-fs13 u-lh1_4 u-c-f2d9a0">${esc(hint)}</div>
        <div class="u-flex u-gap10"><button class="btn-cancel small" data-a="fvrdclose">Anuluj</button><button class="primary gold${ok ? '' : ' dim'} u-h48 u-fs14" data-a="fvrdsave">${isNew ? 'Dodaj powiązanie' : 'Zapisz powiązanie'}</button></div>
        ${isNew ? '' : '<button class="btn-del u-h44 u-fs14" data-a="fvrddel">Usuń powiązanie (aktywo zostaje w Majątku)</button>'}
      </div></div>`;
  }

  // ---------- Okno „Nowe wydatki” (Finanse i Wydatki) ----------
  const payTxt = (e) => { const p = F.payState(e); return !p ? '' : p.gone ? ' · aktywo usunięte' : ' · z: ' + p.name; };
  // v57 (R17): „Płatność z” w oknie wydatków – blokada zapisu bez potwierdzenia przy za małym saldzie aktywa
  const pfBlocked = () => !!(window.PayFrom && U.add && window.PayFrom.blocked(U.add.draft, F.parseAmt(U.add.draft.amt)));
  function draftsOver() {
    const by = {};
    U.add.drafts.forEach((e) => { if (e.from && F.assetById(e.from)) by[e.from] = F.r2((by[e.from] || 0) + e.amt); });
    return Object.keys(by).map((aid) => { const a = F.assetById(aid); return { name: a.name, sum: by[aid], val: a.val }; }).filter((o) => o.sum > o.val);
  }
  function addBtns() {
    const q = (sel) => document.querySelector(sel);
    const b = q('[data-a=fadddraft]'), b2 = q('[data-a=faddnow]'), b3 = q('[data-a=feditsave]'), b4 = q('[data-a=fdesave]'), ok = F.parseAmt(U.add.draft.amt) > 0 && !!U.add.draft.cat && !pfBlocked();
    if (b) { b.classList.toggle('accent', ok); b.classList.toggle('off', !ok); } if (b2) b2.classList.toggle('off', !ok); if (b3) b3.classList.toggle('dim', !ok); if (b4) b4.classList.toggle('off', !ok);
  }
  function addOverlay() {
    const Ad = U.add, d = Ad.draft, cats = F.activeCats();
    const canAdd = F.parseAmt(d.amt) > 0 && !!d.cat && !pfBlocked();
    const tot = F.sum(Ad.drafts), n = Ad.drafts.length, ov = n ? draftsOver() : [];
    const ed = !!Ad.edit, de = !ed && Ad.de != null && Ad.drafts[Ad.de] != null;   // v28: edycja wydatku; v37: edycja pozycji „Do zapisania”
    const ttl = ed ? 'Edytuj wydatek' : de ? 'Edytuj pozycję listy' : 'Nowe wydatki';
    return `<div class="overlay u-z20" role="dialog" aria-modal="true" aria-label="${ttl}">
      <div class="topbar"><button class="iconbtn" data-a="faddclose" aria-label="Zamknij bez zapisywania">${I.close}</button><h1>${ttl}</h1></div>
      <div class="dscroll" data-scroll="fin-add">
        <div class="dcard u-gap12">
          <div class="ffield"><div class="eyebrow">Data</div>
            <button class="select" data-a="fcalopen" data-c="add" data-k="${d.date}" aria-haspopup="dialog" aria-label="Data wydatku: ${esc(F.dlabelY(d.date))}"><span>${esc(F.dlabelY(d.date))}</span><span class="u-muted u-flex">${J.cal}</span></button></div>
          ${calOpen('add') ? calendar('add', d.date, { min: MIN_DATE }) : ''}
          <div class="ffield"><label class="eyebrow" for="fdesc">Opis</label>
            <input id="fdesc" class="finput" type="text" maxlength="60" placeholder="np. Zakupy spożywcze" value="${esc(d.desc)}" data-in="fin-desc" autocomplete="off"></div>
          <div class="ffield"><label class="eyebrow" for="famt">Kwota (PLN)</label>
            <div class="u-flex u-ai-center u-gap8"><input id="famt" class="finput amt${fmtCls('fin-amt', d.amt)}" type="text" inputmode="decimal" maxlength="9" placeholder="0,00" value="${esc(d.amt)}" data-in="fin-amt" autocomplete="off"><span class="u-muted">zł</span></div>${fmtMsg('fin-amt', d.amt)}</div>
          <div class="ffield u-gap8">
            <div class="dhead u-minh0"><div class="eyebrow">Kategoria</div><button class="flink" data-a="fcatsopen" aria-haspopup="dialog">Kategorie: ${F.catMode() === 'custom' ? 'Własne' : 'Domyślne'} · zmień</button></div>
            ${!cats.length ? '<div class="u-fs13 u-c-f2d9a0 u-lh1_4">Nie masz jeszcze własnych kategorii. Dotknij „zmień” i dodaj pierwszą.</div>' : ''}
            ${catDropdown(cats, d.cat)}
          </div>
          ${window.PayFrom ? window.PayFrom.html('fadd', d, F.parseAmt(d.amt)) : ''}
          ${ed ? `<button class="primary${canAdd ? '' : ' dim'} u-f-none" data-a="feditsave">Zapisz zmiany</button>` : de ? `<div class="u-flex u-gap10"><button class="btn2 u-f-1 u-fw600" data-a="fdecancel">Anuluj edycję</button><button class="fnow${canAdd ? '' : ' off'}" data-a="fdesave">Zapisz zmiany</button></div>`
            : `<div class="u-flex u-gap10"><button class="btn2 ${canAdd ? 'accent' : 'off'} u-f-1 u-fw600" data-a="fadddraft">Dodaj do listy</button><button class="fnow${canAdd ? '' : ' off'}" data-a="faddnow">Dodaj wydatek</button></div>`}
          <div class="u-fs12" style="color:${Ad.err ? 'var(--danger)' : 'var(--dim)'}"${Ad.err ? ' role="alert"' : ''}>${Ad.err ? (fmtBad('fin-amt', d.amt) ? esc(fmtText('fin-amt')) : 'Wpisz kwotę i wybierz kategorię.') : de ? 'Edytujesz pozycję z listy „Do zapisania”. Wymagane są kwota i kategoria.' : ed ? 'Wymagane są kwota i kategoria. Zmiana daty przeniesie wydatek do innego dnia.' : 'Wymagane są kwota i kategoria. „Dodaj wydatek” zapisuje ten jeden od razu, a „Dodaj do listy” zbiera kilka wydatków do zapisania razem.'}</div>
          ${Ad.msg ? okbox(Ad.msg) : ''}
        </div>
        ${n && !ed ? `<div class="dcard tight"><div class="dhead"><div class="eyebrow">Do zapisania</div><div class="u-fs13 u-fw600">Razem: ${F.money(tot)}</div></div>
          ${Ad.drafts.map((e, i) => { const c = F.catOf(e.cat), on = de && Ad.de === i; return `<div class="frow fdrow${on ? ' on' : ''}">${dot(c.color)}<button class="fdedit" data-a="fdeedit" data-i="${i}" aria-label="${esc('Edytuj pozycję z listy: ' + (e.desc || c.name) + ', ' + F.money(e.amt))}"><span class="ft"><span>${esc(e.desc || c.name)}</span><span>${esc(F.dlabel(e.date) + ' · ' + c.name + (e.from && F.assetById(e.from) ? ' · z: ' + F.assetById(e.from).name : ''))}</span></span><b>${F.money(e.amt)}</b><span class="pen" aria-hidden="true">${J.pen || '✎'}</span></button><button class="iconbtn soft" data-a="fdraftdel" data-i="${i}" aria-label="Usuń z listy: ${esc(e.desc || c.name)}">${J.x}</button></div>`; }).join('')}
          ${ov.length ? `<div class="pfnote warn" role="status">${esc(ov.map((o) => 'Pozycje z „' + o.name + '” (' + F.money(o.sum) + ') przekraczają jego wartość – zostanie odjęte ' + F.money(o.val) + '.').join(' '))}</div><button class="pfconf" role="checkbox" aria-checked="${!!Ad.allConf}" data-a="fallconf"><span class="pfbox${Ad.allConf ? ' on' : ''}" aria-hidden="true"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#2C2512" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 5 5 9-10"></path></svg></span><span>Rozumiem – aktywo spadnie najwyżej do zera, wydatki zostają w pełnej kwocie</span></button>` : ''}</div>` : ''}
      </div>
      ${ed ? '' : `<div class="footbar"><button class="primary" data-a="faddsave"${n && !(ov.length && !Ad.allConf) ? '' : ' disabled'}>${n ? 'Zapisz wszystkie (' + n + ' · ' + F.money(tot) + ')' : 'Zapisz wszystkie'}</button></div>`}
    </div>`;
  }

  // Kategoria jako zwijana lista z wyszukiwarką (v10): bez rozróżniania wielkości liter i polskich znaków.
  function catDropdown(cats, selId) {
    const Ad = U.add, sel = selId ? F.catOf(selId) : null, open = !!Ad.dd;
    const q = window.FinImport ? window.FinImport.norm(Ad.q || '') : String(Ad.q || '').toLowerCase();
    const list = cats.filter((c) => !q || (window.FinImport ? window.FinImport.norm(c.name) : c.name.toLowerCase()).indexOf(q) >= 0);
    return `<button class="select fdd${open ? ' open' : ''}" data-a="fcatdd" aria-haspopup="listbox" aria-expanded="${open}" aria-label="Kategoria wydatku: ${esc(sel ? sel.name : 'Wybierz kategorię')}">
        <span class="u-flex u-ai-center u-gap10 u-minw0">${sel ? dot(sel.color) : ''}<span class="u-minw0" style="color:${sel ? 'var(--text)' : 'var(--muted)'}">${esc(sel ? sel.name : 'Wybierz kategorię')}</span></span><span class="frot${open ? ' up' : ''}">${J.down}</span></button>
      ${open ? `<div class="fddbox">
        <div class="fsearch">${J.search}<input type="text" maxlength="24" aria-label="Szukaj kategorii" placeholder="Szukaj kategorii…" value="${esc(Ad.q || '')}" data-in="fin-catq" autocomplete="off"></div>
        <div class="fddlist" role="listbox" aria-label="Kategorie">${list.map((c) => `<button role="option" aria-selected="${c.id === selId}" class="fddopt${c.id === selId ? ' on' : ''}" data-a="faddcat" data-v="${c.id}">${dot(c.color)}<span class="u-f-1 u-minw0">${esc(c.name)}</span>${c.id === selId ? `<span class="u-c-accent u-flex">${J.check}</span>` : ''}</button>`).join('')}
          ${list.length ? '' : '<div class="para u-p12-10">Brak pasujących kategorii.</div>'}</div></div>` : ''}`;
  }

  // ---------- Okno „Kategorie wydatków” ----------
  function catsOverlay() {
    const mode = F.catMode(), cu = F.customCats(), Cs = U.cats;
    const opt = (m, t, s, body) => `<div class="fopt${mode === m ? ' on' : ''}">
        <button role="radio" aria-checked="${mode === m}" data-a="fcatmode" data-v="${m}"><span class="fradio">${mode === m ? '<i></i>' : ''}</span><span class="ft"><span class="u-fs16 u-fw600">${t}</span><span>${s}</span></span></button>
        ${mode === m ? body : ''}</div>`;
    return `<div class="overlay u-z30" role="dialog" aria-modal="true" aria-label="Kategorie wydatków">
      <div class="topbar"><button class="iconbtn" data-a="fcatsclose" aria-label="Zamknij">${I.close}</button><h1>Kategorie wydatków</h1></div>
      <div class="dscroll" role="radiogroup" aria-label="Źródło kategorii" data-scroll="fin-cats">
        ${opt('default', 'Domyślne kategorie', 'Gotowy zestaw, bez konfigurowania', `<div class="fchips u-p0-14-14-14">${F.CATS.map((c) => `<span class="fchip static">${dot(c.color)}${esc(c.name)}</span>`).join('')}</div>`)}
        ${opt('custom', 'Własne kategorie', 'Sam dodajesz i usuwasz kategorie', `<div class="u-flex u-col u-gap8 u-p0-14-14-14">
            ${!cu.length ? '<div class="para">Brak własnych kategorii. Wpisz nazwę poniżej i dodaj pierwszą.</div>' : ''}
            ${cu.map((c) => `<div class="frow">${dot(c.color)}<span class="ft"><span class="u-fs15">${esc(c.name)}</span></span><button class="iconbtn soft" data-a="fcatdel" data-v="${c.id}" aria-label="Usuń kategorię: ${esc(c.name)}">${J.x}</button></div>`).join('')}
            <div class="eyebrow u-pt6">Kolor nowej kategorii</div>
            ${(() => { const free = F.freeColors(), pal = free.length ? free : F.PAL, cur = Cs.color && pal.indexOf(Cs.color) >= 0 ? Cs.color : pal[0]; return `<div class="fpal" role="radiogroup" aria-label="Kolor nowej kategorii">${pal.map((c) => `<button role="radio" aria-checked="${c === cur}" aria-label="Kolor ${c}" class="${c === cur ? 'on' : ''}" data-a="fcatcolor" data-v="${c}"><span style="background:${c}"></span></button>`).join('')}</div>`; })()}
            <div class="u-flex u-gap8 u-pt4"><input class="finput" type="text" maxlength="24" aria-label="Nazwa nowej kategorii" placeholder="Nazwa kategorii" value="${esc(Cs.name)}" data-in="fin-cat" data-key="fin-cat" autocomplete="off"><button class="fadd u-h48" data-a="fcatadd">Dodaj kategorię</button></div>
            ${Cs.err ? `<div role="alert" class="u-fs13 u-c-danger">${esc(Cs.err)}</div>` : ''}
            <div class="u-fs12 u-c-dim u-lh1_4">Po usunięciu kategorii jej wydatki zostają i trafiają do „Bez kategorii”.</div></div>`)}
      </div>
      <div class="footbar"><button class="primary" data-a="fcatsclose">Gotowe</button></div>
    </div>`;
  }

  // ---------- Wydatki ----------
  function viewExpenses() {
    const E = U.exp, T = today();
    if (!E.lm) E.lm = ym(T);
    if (!E.ref) E.ref = T;
    if (!E.to) { E.to = T; E.from = ym(T) + '-01'; }
    let body;
    if (E.tab === 'list') {
      const [a, b] = monthRange(E.lm), inM = F.expIn(a, b);
      const by = {}; inM.forEach((e) => { (by[e.date] = by[e.date] || []).push(e); });
      const days = Object.keys(by).sort().reverse();
      body = `<div class="dcard u-p10-6-12-6 u-gap2">
          <div class="navrow"><button class="iconbtn soft" data-a="felm" data-d="-1" aria-label="Poprzedni miesiąc">${I.prev}</button>
            <div class="big">${esc(monthTitle(E.lm))}</div>
            <button class="iconbtn soft" data-a="felm" data-d="1" aria-label="Następny miesiąc"${E.lm >= ym(T) ? ' disabled' : ''}>${I.next}</button></div>
          <div class="u-ta-center u-flex u-col u-gap2"><div class="fbig red">${F.money(F.sum(inM))}</div>
            <div class="u-fs12 u-muted">${wd(inM.length)} · ${days.length} ${C.plural(days.length, 'dzień', 'dni', 'dni')}</div></div></div>
        ${okbox(E.msg, E.undo ? 'feundo' : '')}
        ${!days.length ? '<div class="para u-p8-2 u-fs14">Brak wydatków w tym miesiącu. Dodaj pierwszy przyciskiem „Dodaj wydatki”.</div>' : ''}
        ${days.map((k) => {
          const es = by[k], open = E.open[k] != null ? E.open[k] : k === T, s = F.sum(es);
          return `<div class="dcard fday">
            <button class="fdayhead" data-a="feday" data-k="${k}" aria-expanded="${open}" aria-label="${esc(F.dlabel(k) + ': ' + F.money(s) + ', ' + wd(es.length) + (open ? '. Zwiń szczegóły' : '. Pokaż szczegóły'))}">
              <span class="ft"><span class="u-fs15 u-fw500">${esc(F.dlabel(k))}${k === T ? ' · dziś' : ''}</span><span>${wd(es.length)}</span></span>
              <b class="fsum">${F.money(s)}</b><span class="frot${open ? ' up' : ''}">${J.down}</span></button>
            ${open ? es.slice().reverse().map((e) => { const c = F.catOf(e.cat); return `<div class="frow"><button class="fedit" data-a="fexedit" data-id="${e.id}" aria-label="${esc('Edytuj wydatek: ' + (e.desc || c.name) + ', ' + F.money(e.amt))}">${dot(c.color)}<span class="ft"><span>${esc(e.desc || c.name)}</span><span>${esc(c.name + payTxt(e))}</span></span><b>${F.money(e.amt)}</b></button><button class="iconbtn soft" data-a="fedel" data-id="${e.id}" aria-label="${esc('Usuń wydatek: ' + (e.desc || c.name) + ', ' + F.money(e.amt))}">${J.x}</button></div>`; }).join('') : ''}
          </div>`;
        }).join('')}`;
    } else {
      let a, b, label;
      const ref = E.ref;
      if (E.period === 'day') { a = b = ref; label = F.dlabelY(ref); }
      else if (E.period === 'week') { a = C.mondayOf(ref); b = C.addDays(a, 6); label = C.dmy(a) + ' – ' + C.dmy(b); }
      else if (E.period === 'month') { [a, b] = monthRange(ym(ref)); label = monthTitle(ref); }
      else { a = E.from; b = E.to; label = ''; }
      const nextOff = E.period === 'day' ? ref >= T : E.period === 'week' ? C.addDays(a, 7) > T : E.period === 'month' ? ym(ref) >= ym(T) : true;
      const inR = F.expIn(a, b), total = F.sum(inR);
      const grp = {}; inR.forEach((e) => { const c = F.catOf(e.cat); (grp[c.id] = grp[c.id] || { c, es: [] }).es.push(e); });
      const rows = Object.values(grp).map((g) => Object.assign(g, { s: F.sum(g.es) })).filter((g) => g.s > 0).sort((p, q) => q.s - p.s);
      const end = b > T ? T : b, nDays = Math.max(1, C.diffDays(a, end) + 1);
      body = `${seg([['day', 'Dzień'], ['week', 'Tydzień'], ['month', 'Miesiąc'], ['range', 'Zakres']], E.period, 'feperiod')}
        ${okbox(E.msg)}
        <button class="fcatbtn" data-a="fcatsopen" aria-haspopup="dialog"><span>Kategorie: <b>${F.catMode() === 'custom' ? 'Własne' : 'Domyślne'}</b></span><span class="u-c-accent u-fw600">Zmień</span></button>
        ${E.period !== 'range' ? `<div class="dcard u-p4-6"><div class="navrow">
            <button class="iconbtn soft" data-a="fenav" data-d="-1" aria-label="Poprzedni okres">${I.prev}</button>
            <div class="u-ff-display u-fs16 u-fw600 u-ta-center">${esc(label)}</div>
            <button class="iconbtn soft" data-a="fenav" data-d="1" aria-label="Następny okres"${nextOff ? ' disabled' : ''}>${I.next}</button></div></div>`
          : rangeBtns(E.from, E.to, 'efrom', 'eto')}
        <div class="dcard"><div class="dhead u-minh0"><div class="eyebrow">Wydatki w okresie</div><div class="u-fs12 u-muted">${E.period === 'day' ? '' : 'średnio ' + F.money(total / nDays) + ' dziennie'}</div></div>
          <div class="fbig red u-fs28">${F.money(total)}</div>
          <div class="fstack" role="img" aria-label="Podział wydatków na kategorie">${rows.map((r) => `<div style="width:${(100 * r.s / total).toFixed(2)}%;background:${r.c.color}"></div>`).join('')}</div></div>
        ${!rows.length ? '<div class="para u-p8-2 u-fs14">Brak wydatków w tym okresie.</div>'
          : `<div class="dcard u-p4-14 u-gap0">${rows.map((r) => {
            const open = !!E.catOpen[r.c.id];
            return `<div class="fcatrow"><button data-a="fecat" data-v="${r.c.id}" aria-expanded="${open}" aria-label="${esc(r.c.name + ': ' + F.money(r.s) + (open ? '. Zwiń składniki' : '. Pokaż składniki'))}">
                <span class="l1">${dot(r.c.color)}<span class="u-f-1 u-minw0 u-fs15">${esc(r.c.name)}</span><span class="u-fs12 u-muted">${Math.round(100 * r.s / total)}%</span><b>${F.money(r.s)}</b><span class="frot${open ? ' up' : ''}">${J.down}</span></span>
                <span class="fbar"><span style="width:${(100 * r.s / rows[0].s).toFixed(1)}%;background:${r.c.color}"></span></span>
                <span class="u-fs12 u-c-dim">${wd(r.es.length)}</span></button>
              ${open ? `<div class="u-p0-0-6-20">${r.es.slice().sort((p, q) => (q.date > p.date ? 1 : q.date < p.date ? -1 : 0)).map((e) => `<div class="frow"><button class="fedit" data-a="fexedit" data-id="${e.id}" aria-label="${esc('Edytuj wydatek: ' + (e.desc || r.c.name) + ', ' + F.money(e.amt))}"><span class="ft"><span>${esc(e.desc || r.c.name)}</span><span>${esc(F.dlabelY(e.date) + payTxt(e))}</span></span><b>${F.money(e.amt)}</b></button></div>`).join('')}</div>` : ''}</div>`;
          }).join('')}</div>`}`;
    }
    return `<main class="screen u-rel">${topbar('Wydatki')}
      <div class="u-p8-16-8-16">${seg([['list', 'Lista'], ['cat', 'Kategorie']], E.tab, 'fetab')}</div>
      <div class="dscroll u-pt0" data-scroll="fin-exp-${E.tab}">${body}</div>
      <div class="footbar"><button class="primary" data-a="faddopen" data-from="exp">${J.plusL}<span>Dodaj wydatki</span></button></div>
      ${U.add ? addOverlay() : ''}${U.cats ? catsOverlay() : ''}</main>`;
  }

  // ---------- Majątek ----------
  function viewWorth() {
    // v10: wykres i porównanie – jeden punkt na dzień (ostatnia wartość dnia); historia zmian – każda zmiana osobno.
    const W = U.worth, H = F.histDays(), HA = F.hist(), its = F.items(), net = F.net();
    const last = H[H.length - 1], prev = H.length > 1 ? H[H.length - 2] : null, dl = prev ? F.r2(last.net - prev.net) : 0;
    const sign = (n) => (n > 0 ? '+' : n < 0 ? '−' : '') + F.money(Math.abs(n));
    // Wykres historii (przewijany w poziomie, najnowsze po prawej).
    let chart = '<div class="para">Brak wpisów. Dodaj pierwsze aktywo lub zobowiązanie – każda zmiana dopisze punkt historii.</div>';
    if (H.length) {
      const nets = H.map((h) => h.net), n = H.length;
      const lo = Math.floor((Math.min(...nets) - 500) / 1000) * 1000, hi = Math.ceil((Math.max(...nets) + 500) / 1000) * 1000;
      const Wd = Math.max(300, 56 + (n - 1) * 52), X0 = 28, X1 = Wd - 28, Y0 = 30, Y1 = 146, Ht = 176;
      const x = (i) => (n === 1 ? X1 : X0 + (X1 - X0) * i / (n - 1));
      const y = (v) => Y1 - (Y1 - Y0) * (v - lo) / ((hi - lo) || 1);
      const mid = Math.round((lo + hi) / 2 / 1000) * 1000, k = (v) => Math.round(v / 1000) + ' tys.';
      const grid = [hi, mid, lo];
      const si = W.sel != null && W.sel < n ? W.sel : n - 1, tip = H[si];   // v20: domyślnie zaznaczony ostatni punkt
      chart = `<div class="wchart fchart" style="--wyw:${A.axisW(grid.map((g) => k(g)))}px">
        <div class="wy" aria-hidden="true">${grid.map((g) => `<div style="top:${y(g) - 8}px">${k(g)}</div>`).join('')}</div>
        <div class="wscroll" tabindex="0" aria-label="Wykres majątku, przewijany w poziomie" data-scroll="fin-wchart" data-autoend="1">
          <div class="u-rel" style="width:${Wd}px;height:${Ht}px">
            ${grid.map((g) => `<div class="wgrid" style="top:${y(g)}px"></div>`).join('')}
            <svg width="${Wd}" height="${Ht}" viewBox="0 0 ${Wd} ${Ht}" aria-hidden="true" class="u-abs u-inset0">${A.chartLine(H.map((h, i) => x(i).toFixed(1) + ',' + y(h.net).toFixed(1)).join(' '), Ht, 'var(--gold)')}</svg>
            ${tip ? A.chartTip(x(si), y(tip.net), Wd, esc(F.dlabelY(tip.d)), F.money(tip.net), 'var(--gold)') : ''}
            ${H.map((h, i) => `<button class="wdot${si === i ? ' on' : ''}${i === n - 1 ? ' last' : ''}" style="left:${x(i) - 14}px;top:${y(h.net) - 14}px" data-a="fwtip" data-i="${i}" aria-label="${esc(F.dlabelY(h.d) + ': ' + F.money(h.net))}"><span></span></button>`).join('')}
          </div></div>
        <div class="u-fs11 u-muted">${esc(F.dlabel(H[0].d))}</div></div>`;
    }
    const sec = (key, label, extra, inner) => `<div class="dcard tight u-pb4">
        <button class="fsec" data-a="fwsec" data-v="${key}" aria-expanded="${!!W.open[key]}"><span class="eyebrow u-f-1">${label}</span>${extra}<span class="frot${W.open[key] ? ' up' : ''}">${J.down}</span></button>
        ${W.open[key] ? inner : ''}</div>`;
    const rowsOf = (t) => its.filter((i) => i.type === t).map((i) => `<div class="wrow" data-wid="${i.id}"><button class="fpgrip" data-wgrip="${i.id}" aria-label="${esc('Zmień kolejność: ' + i.name)}" aria-describedby="fw-help">${I.grip}</button><button class="fitem" data-a="fwedit" data-id="${i.id}" aria-label="${esc('Zaktualizuj: ' + i.name + ', ' + F.money(i.val))}"><span class="u-f-1 u-minw0 u-fs15 u-break">${esc(i.name)}</span>${F.inCush(i.id) ? '<span class="fbadge">Poduszka</span>' : ''}${F.goalOf(i.id) ? '<span class="fbadge goal">Cel</span>' : ''}${F.inEmer(i.id) ? '<span class="fbadge ret">Emerytura</span>' : ''}<b${negSt(i.val)}>${F.money(i.val)}</b><span class="u-c-dim u-flex">${J.chevS}</span></button></div>`).join('') || '<div class="para u-p8-0-10">Brak pozycji. Dodaj pierwszą przyciskiem „Dodaj aktywo lub zobowiązanie”.</div>';
    // Historia zmian z filtrem: „Wszystkie” albo jedna pozycja (wartość przed → po; dla zobowiązań spadek jest zielony).
    const fItem = W.hf !== 'all' ? its.find((i) => i.id === W.hf) : null;
    if (W.hf !== 'all' && !fItem) W.hf = 'all';
    const KIND = { upd: 'Aktualizacja', add: 'Dodano', del: 'Usunięto' };
    const hfChips = `<div class="fhf" role="radiogroup" aria-label="Filtr historii wg pozycji">${[{ id: 'all', name: 'Wszystkie' }].concat(its).map((c) => `<button role="radio" aria-checked="${W.hf === c.id}" class="fhfc${W.hf === c.id ? ' on' : ''}" data-a="fwhf" data-v="${c.id}">${c.type ? `<span class="fdot u-w8 u-h8" style="background:${c.type === 'a' ? 'var(--ok)' : 'var(--danger)'}"></span>` : ''}${esc(c.name)}</button>`).join('')}</div>`;
    const histFiltered = fItem ? F.itemHist(fItem).slice().reverse().map((h) => {
      if (h.kind === 'ren') return `<div class="frow u-minh56"><span class="ft"><span>${esc(h.note)}</span><span>${esc(F.dlabelY(h.d))}</span></span></div>`;
      const d = F.r2(h.to - h.from), good = fItem.type === 'a' ? d > 0 : d < 0;
      return `<div class="frow u-minh56"><span class="ft"><span>${esc((KIND[h.kind] || 'Zmiana') + ': ' + F.money(h.from) + ' → ' + F.money(h.to))}</span><span>${esc(F.dlabelY(h.d))}</span></span><span class="u-flex u-col u-ai-flex-end u-gap2"><b class="u-ff-display u-fs14"${negSt(h.to)}>${F.money(h.to)}</b><span class="u-fs12 u-fw600" style="color:${d === 0 ? 'var(--muted)' : good ? 'var(--ok)' : 'var(--danger)'}">${d === 0 ? 'bez zmian' : sign(d)}</span></span></div>`;
    }).join('') || '<div class="para u-p8-0-12">Brak zmian tej pozycji.</div>' : '';
    const histRows = `<div class="u-fs12 u-muted u-pb6">Filtr: ${fItem ? 'Zmiany pozycji: ' + esc(fItem.name) : 'Wszystkie zmiany majątku'}</div>${hfChips}` + (fItem ? histFiltered : (HA.map((h, i) => { const d = i === 0 ? null : F.r2(h.net - HA[i - 1].net); return { h, d }; }).reverse().map(({ h, d }) =>
      `<div class="frow u-minh56"><span class="ft"><span>${esc(h.note)}</span><span>${esc(F.dlabelY(h.d))}</span></span><span class="u-flex u-col u-ai-flex-end u-gap2"><b class="u-ff-display u-fs14"${negSt(h.net)}>${F.money(h.net)}</b><span class="u-fs12 u-fw600" style="color:${d === null || d === 0 ? 'var(--muted)' : d > 0 ? 'var(--ok)' : 'var(--danger)'}">${d === null ? 'start' : d === 0 ? 'bez zmian' : sign(d)}</span></span></div>`).join('') || '<div class="para u-p8-0-10">Brak wpisów.</div>'));
    // Okna: aktualizacja pozycji i nowa pozycja
    let modal = '';
    const ed = W.edit && its.find((i) => i.id === W.edit.id);
    const dbts = ed ? owed(ed.id) : [];
    if (ed && W.edit.confirmDel && dbts.length) {
      modal = removeOwedDialog(ed, dbts);
    } else if (ed && W.edit.confirmDel) {
      modal = removeItemDialog(ed);   // v68 (N9): potwierdzenie ze skutkami
    } else if (ed && dbts.length > 1) {
      // v65 (RZ2): kilka wpisów na jedną osobę – kwotę zmienia się w Rozliczeniach
      modal = `<div class="modal-wrap"><div class="modal gold" role="dialog" aria-modal="true" aria-label="Zaktualizuj: ${esc(ed.name)}">
        <div class="u-ff-display u-fs18 u-fw600">Zaktualizuj: ${esc(ed.name)}</div>
        <div class="u-fs13 u-muted">Obecna wartość: ${F.money(ed.val)}</div>
        <div class="fnote">${esc('Na tę pozycję ' + C.plural(dbts.length, 'składa się', 'składają się', 'składa się') + ' ' + dbts.length + ' ' + C.plural(dbts.length, 'wpis', 'wpisy', 'wpisów') + ' w Rozliczeniach, dlatego kwotę zmienisz tam, osobno dla każdego wpisu.')}</div>
        <div class="u-flex u-gap10"><button class="btn-cancel small" data-a="fweditclose">Zamknij</button><button class="primary u-h48 u-fs14" data-a="fwgosettle">Przejdź do Rozliczeń</button></div>
        <button class="btn-del u-h44 u-fs14" data-a="fwremove">Usuń pozycję</button></div></div>`;
    } else if (ed) {
      const one = dbts[0], nv = parseVal(W.edit.val), can = canEdit(ed, one, nv, W.edit.name);
      const pv = editPreview(its, ed, one, nv, W.edit.val);
      modal = `<div class="modal-wrap"><div class="modal gold" role="dialog" aria-modal="true" aria-label="Zaktualizuj: ${esc(ed.name)}">
        <div class="u-ff-display u-fs18 u-fw600">Zaktualizuj: ${esc(ed.name)}</div>
        <div class="u-fs13 u-muted">Obecna wartość: ${F.money(ed.val)}</div>
        <label class="ffield"><span class="u-fs13 u-muted">Nazwa</span><input class="finput" type="text" maxlength="40" value="${esc(W.edit.name)}" data-in="fin-wrename" autocomplete="off"${one || /^dbt_/.test(ed.id) ? ' disabled' : ''}>${one || /^dbt_/.test(ed.id) ? '<span class="u-fs12 u-muted">Nazwa pochodzi z Rozliczeń. Imię zmienisz we wpisie.</span>' : ''}</label>
        ${one ? `<div class="fnote">${esc('Pozycja z Rozliczeń (jeden wpis: „' + (one.what || 'Bez opisu') + '”). Zmiana kwoty zmieni też ten wpis' + (one.due ? ' i jego zadanie w planie dnia' : '') + '.')}</div>` : ''}
        ${F.inCush(ed.id) ? '<div class="fnote">Ta pozycja jest składnikiem poduszki bezpieczeństwa – zmiana kwoty zaktualizuje też poduszkę.</div>' : ''}
        ${F.inEmer(ed.id) ? '<div class="fnote">Ta pozycja jest składnikiem emerytury – zmiana kwoty zaktualizuje też emeryturę.</div>' : ''}
        ${F.goalOf(ed.id) ? `<div class="fnote">${esc('Ta pozycja jest powiązana z celem „' + F.goalOf(ed.id).name + '” – zmiana kwoty zaktualizuje też cel.')}</div>` : ''}
        <div class="u-fs13 u-muted u-mb-n8">Wartość</div>
        <div class="u-flex u-ai-center u-gap8"><input class="finput amt gold${fmtCls('fin-wedit', W.edit.val)}" type="text" inputmode="decimal" maxlength="12" aria-label="Nowa wartość w złotych" value="${esc(W.edit.val)}" data-in="fin-wedit" autocomplete="off"><span class="u-muted">zł</span></div>${fmtMsg('fin-wedit', W.edit.val)}
        <div data-pv class="u-fs12 u-lh1_4 u-muted">${pvHtml(pv)}</div>
        <div class="u-flex u-gap10"><button class="btn-cancel small" data-a="fweditclose">Anuluj</button><button class="primary u-h48 u-fs14" data-a="fweditsave"${can ? '' : ' disabled'}>Zapisz aktualizację</button></div>
        <button class="btn-del u-h44 u-fs14" data-a="fwremove">Usuń pozycję</button></div></div>`;
    } else if (W.add) {
      const ad = W.add, av = parseVal(ad.val), can = String(ad.name).trim() && av !== null;
      modal = `<div class="modal-wrap"><div class="modal gold" role="dialog" aria-modal="true" aria-label="Nowa pozycja">
        <div class="u-ff-display u-fs18 u-fw600">Nowa pozycja</div>
        <div class="seg small gold" role="radiogroup" aria-label="Rodzaj pozycji">${[['a', 'Aktywo'], ['l', 'Zobowiązanie']].map(([t, l]) => `<button role="radio" class="${ad.type === t ? 'on' : ''}" aria-checked="${ad.type === t}" data-a="fwaddtype" data-v="${t}">${l}</button>`).join('')}</div>
        <input class="finput" type="text" maxlength="40" aria-label="Nazwa pozycji" placeholder="Nazwa, np. Lokata" value="${esc(ad.name)}" data-in="fin-wname" autocomplete="off">
        <div class="u-flex u-ai-center u-gap8"><input class="finput amt${fmtCls('fin-wval', ad.val)}" type="text" inputmode="decimal" maxlength="12" aria-label="Wartość w złotych" placeholder="Wartość" value="${esc(ad.val)}" data-in="fin-wval" autocomplete="off"><span class="u-muted">zł</span></div>${fmtMsg('fin-wval', ad.val)}
        <div class="u-fs12 u-lh1_4 u-muted">Dodanie pozycji zapisze nowy punkt w historii majątku.</div>
        <div class="u-flex u-gap10"><button class="btn-cancel small" data-a="fwaddclose">Anuluj</button><button class="primary u-h48 u-fs14" data-a="fwaddsave"${can ? '' : ' disabled'}>Dodaj pozycję</button></div></div></div>`;
    }
    return `<main class="screen u-rel">${topbar('Majątek')}
      <div class="dscroll" data-scroll="fin-worth">
        <span id="fw-help" hidden>Przeciągnij albo użyj strzałek w górę i w dół, aby zmienić kolejność pozycji.</span>
        <div class="dcard gold">
          <div class="dhead u-minh0"><div class="eyebrow">Majątek netto</div>${prev ? '<div class="u-fs12 u-muted">' + F.dlabelY(prev.d) + '</div>' : ''}</div>
          <div class="fbig u-fs32"${negSt(net)}>${F.money(net)}</div>
          <div class="u-fs13" style="color:${dl > 0 ? 'var(--ok)' : dl < 0 ? 'var(--danger)' : 'var(--muted)'}">${prev ? esc(sign(dl) + ' od poprzedniej aktualizacji') : last ? 'pierwszy wpis w historii' : 'brak wpisów'}</div>
          <div class="f2"><div><span>Aktywa</span><b class="u-c-ok">${F.money(F.sumType('a'))}</b></div><div><span>Zobowiązania</span><b class="u-c-danger">${F.money(F.sumType('l'))}</b></div></div>
        </div>
        <div class="dcard u-gap4"><div class="dhead u-minh0"><div><div class="eyebrow">Historia majątku</div><div class="u-fs12 u-muted">${H.length > 1 ? 'od ' + esc(F.dlabelY(H[0].d)) : H.length ? 'jeden punkt' : ''}</div></div>${H.length > 1 ? '<b class="wdelta" style="color:' + (last.net - H[0].net < 0 ? 'var(--danger)' : 'var(--ok)') + '">' + esc(sign(F.r2(last.net - H[0].net))) + '</b>' : ''}</div>${chart}</div>
        <button class="primary u-f-none" data-a="fwaddopen">${J.plusL}<span>Dodaj aktywo lub zobowiązanie</span></button>
        ${sec('a', 'Aktywa', `<b class="u-fs13 u-c-ok">${F.money(F.sumType('a'))}</b>`, rowsOf('a'))}
        ${sec('l', 'Zobowiązania', `<b class="u-fs13 u-c-danger">${F.money(F.sumType('l'))}</b>`, rowsOf('l'))}
        ${sec('h', 'Historia zmian', '', histRows)}
      </div>${modal}</main>`;
  }
  // v74 (Z3, Z6): stan przycisku i podgląd okien składnika Poduszki – jedno miejsce dla widoku i odświeżania na żywo.
  function cushPrev(D) {
    const num = (t) => F.parseStrict(t), sp = F.cushPctSum(), tg = F.cushTarget(), pc = num(D.pct), pcOk = pc !== null && pc > 0 && pc <= 100;
    if (D.t === 'edit') {
      const x = F.cushComps().find((y) => y.k.id === D.kid); if (!x) return { ok: false, text: '' };
      const am = num(D.amt), ok = am !== null && pcOk && (am !== x.a.val || pc !== x.k.pct), after = Math.round((sp - x.k.pct + (pc || 0)) * 10) / 10;
      return { ok, text: am === null || pc === null ? 'Wpisz poprawną kwotę i udział.' : 'Zmiana kwoty zapisze się też w Aktywach (Majątek). Udziały razem: ' + pf(after) + '.' };
    }
    const free = F.items().filter((i) => i.type === 'a' && !F.inCush(i.id) && !F.inEmer(i.id) && !F.goalOf(i.id));   // v44: bez aktywów powiązanych z celami; v93: i bez aktywów emerytury
    const sel = D.t === 'link' ? free.find((i) => i.id === D.aid) : null;
    const base = D.t === 'new' ? !!(String(D.name || '').trim() && num(D.amt) !== null) : !!sel, ok = pcOk && base;
    if (ok) { const after = Math.round((sp + pc) * 10) / 10; return { ok, text: 'Udziały po dodaniu: ' + pf(after) + (after === 100 ? '' : ' (powinno być 100%)') + '. Część celu dla składnika: ' + F.money(tg * pc / 100) + '.' }; }
    if (D.t === 'link' && !sel) return { ok, text: 'Wybierz aktywo.' };
    if (D.t === 'new' && !base) return { ok, text: 'Uzupełnij nazwę i kwotę.' };
    return { ok, text: fmtBad('fin-cpct', D.pct) ? '' : 'Udział w %: wpisz liczbę większą od 0 i najwyżej 100.' };   // v74 (Z6)
  }
  // ---------- Poduszka bezpieczeństwa (v10) ----------
  function viewCushion() {
    const c = F.cush(), tg = F.cushTarget(), comps = F.cushComps(), sm = F.cushSum(), sp = F.cushPctSum();
    const done = tg > 0 ? sm / tg * 100 : 0, full = tg > 0 && sm >= tg, gap = F.r2(tg - sm);
    const col = full ? 'var(--ok)' : 'var(--accent)';
    const cover = c.monthly > 0 ? sm / c.monthly : 0;
    const rows = comps.map((x) => {
      const part = tg * x.k.pct / 100, self = part > 0 ? x.a.val / part * 100 : 0, tot = tg > 0 ? x.a.val / tg * 100 : 0, bc = self >= 100 ? 'var(--ok)' : 'var(--accent)';
      return `<button class="fcomp" data-a="fcedit" data-id="${x.k.id}" aria-label="${esc(x.a.name + ': ' + F.money(x.a.val) + ', udział ' + pf(x.k.pct))}">
        <span class="u-flex u-ai-baseline u-gap10"><span class="u-f-1 u-minw0 u-fs15 u-fw500 u-break">${esc(x.a.name)}</span><b class="u-ff-display u-fs16">${F.money(x.a.val)}</b></span>
        <span class="fprog small"><span style="width:${Math.min(100, Math.round(self))}%;background:${bc}"></span></span>
        <span class="u-fs12 u-muted">Składnik: <b style="color:${bc}">${pf(self)}</b> z ${F.money(part)} (${pf(x.k.pct)} poduszki)</span>
        <span class="u-fs12 u-muted">W całej poduszce: <b class="u-c-text">${pf(tot)}</b> celu</span></button>`;
    }).join('');
    const D = U.cush.dlg;
    let modal = '';
    if (D) {
      const num = (t) => F.parseStrict(t);
      const btns = (ok, label, act) => `<div class="u-flex u-gap10"><button class="btn-cancel small" data-a="fcclose">Anuluj</button><button class="primary${ok ? '' : ' dim'} u-h48 u-fs14" data-a="${act}">${label}</button></div>`;
      const field = (lab, key, val, mode, ph) => `<label class="ffield"><span class="u-fs13 u-muted">${lab}</span><input class="finput amt${fmtCls('fin-c' + key, val)}" type="text" inputmode="${mode}" maxlength="${key === 'n' ? 3 : key === 'pct' ? 5 : 12}" value="${esc(val)}" placeholder="${ph || ''}" data-in="fin-c${key}" autocomplete="off">${fmtMsg('fin-c' + key, val)}</label>`;
      if (D.t === 'goal') {
        const m = num(D.m), n = parseInt(D.n, 10), ok = m > 0 && n >= 1 && n <= 120;
        modal = `<div class="modal-wrap"><div class="modal u-bc-line-2" role="dialog" aria-modal="true" aria-label="Cel poduszki">
          <div class="u-ff-display u-fs18 u-fw600">Cel poduszki</div>
          ${field('Kwota miesięczna (zł)', 'm', D.m, 'decimal', 'np. 7000')}
          ${field('Na ile miesięcy ma wystarczyć', 'n', D.n, 'numeric', '6')}
          <div data-cpv class="u-fs14 u-lh1_4">${ok ? 'Kwota docelowa: ' + F.money(F.r2(m * n)) : (fmtBad('fin-cm', D.m) ? '' : 'Podaj kwotę miesięczną i liczbę miesięcy (1–120).')}</div>
          ${btns(ok, 'Zapisz cel', 'fcgoalsave')}</div></div>`;
      } else if (D.t === 'new' || D.t === 'link') {
        const pv = cushPrev(D), ok = pv.ok, free = F.items().filter((i) => i.type === 'a' && !F.inCush(i.id) && !F.inEmer(i.id) && !F.goalOf(i.id));
        modal = `<div class="modal-wrap"><div class="modal" role="dialog" aria-modal="true" aria-label="${D.t === 'new' ? 'Nowy składnik' : 'Składnik z Aktywów'}">
          <div class="u-ff-display u-fs18 u-fw600">${D.t === 'new' ? 'Nowy składnik' : 'Składnik z Aktywów'}</div>
          ${D.t === 'new' ? `<input class="finput" type="text" maxlength="40" aria-label="Nazwa składnika" placeholder="Nazwa, np. Lokata awaryjna" value="${esc(D.name || '')}" data-in="fin-cname" autocomplete="off">
            <div class="u-flex u-ai-center u-gap8"><input class="finput amt${fmtCls('fin-camt', D.amt)}" type="text" inputmode="decimal" maxlength="12" aria-label="Kwota w złotych" placeholder="Kwota" value="${esc(D.amt || '')}" data-in="fin-camt" autocomplete="off"><span class="u-muted">zł</span></div>${fmtMsg('fin-camt', D.amt)}
            <div class="u-fs12 u-lh1_4 u-muted">Składnik zostanie też dodany do Aktywów w Majątku.</div>`
          : `<div class="u-fs13 u-muted">Wybierz aktywo z Majątku:</div>
            ${free.length ? `<div class="flinkl" role="radiogroup" aria-label="Aktywa">${free.map((a) => `<button role="radio" aria-checked="${D.aid === a.id}" class="fchip${D.aid === a.id ? ' on' : ''} u-w-full u-jc-space-between u-br12" data-a="fcpick" data-v="${a.id}"><span>${esc(a.name)}</span><b>${F.money(a.val)}</b></button>`).join('')}</div>`
              : '<div class="u-fs14 u-c-danger">Wszystkie aktywa są już składnikami poduszki.</div>'}`}
          ${field('Udział w poduszce (%)', 'pct', D.pct, 'decimal')}
          <div data-cpv class="u-fs12 u-lh1_4 u-muted">${esc(pv.text)}</div>
          ${btns(ok, 'Dodaj składnik', 'fcaddsave')}</div></div>`;
      } else if (D.t === 'edit') {
        const x = comps.find((y) => y.k.id === D.kid);
        if (!x) U.cush.dlg = null;
        else {
          const pv = cushPrev(D), ok = pv.ok;
          modal = `<div class="modal-wrap"><div class="modal" role="dialog" aria-modal="true" aria-label="${esc(x.a.name)}">
            <div class="u-ff-display u-fs18 u-fw600">${esc(x.a.name)}</div>
            <div class="u-fs13 u-muted">Obecna kwota: ${F.money(x.a.val)}</div>
            <div class="u-flex u-ai-center u-gap8"><input class="finput amt${fmtCls('fin-camt', D.amt)}" type="text" inputmode="decimal" maxlength="12" aria-label="Nowa kwota w złotych" value="${esc(D.amt)}" data-in="fin-camt" autocomplete="off"><span class="u-muted">zł</span></div>${fmtMsg('fin-camt', D.amt)}
            ${field('Udział w poduszce (%)', 'pct', D.pct, 'decimal')}
            <div data-cpv class="u-fs12 u-lh1_4 u-muted">${esc(pv.text)}</div>
            ${btns(ok, 'Zapisz składnik', 'fceditsave')}
            <button class="btn-del u-h44 u-fs14" data-a="fcremove">Usuń z poduszki</button>
            <div class="u-fs12 u-lh1_4 u-muted">Aktywo zostaje w Majątku – znika tylko z poduszki.</div></div></div>`;
        }
      }
    }
    return `<main class="screen u-rel">${topbar('Poduszka bezpieczeństwa')}
      <div class="dscroll" data-scroll="fin-cush">
        <div class="dcard u-bc-1f4a57 u-gap6">
          <div class="dhead u-minh0"><div class="eyebrow">Cel poduszki</div><button class="btn-cancel small u-h44 u-fs13 u-p0-14" data-a="fcgoal">Zmień cel</button></div>
          <div class="fbig u-c-accent">${F.money(tg)}</div>
          <div class="u-fs13 u-muted">${c.monthly > 0 ? F.money(c.monthly) + ' miesięcznie × ' + c.months + ' ' + C.plural(c.months, 'miesiąc', 'miesiące', 'miesięcy') : 'Ustaw kwotę miesięcznych wydatków i liczbę miesięcy.'}</div>
        </div>
        <div class="dcard">
          <div class="dhead u-minh0 u-ai-baseline"><div class="eyebrow">Realizacja</div><div class="u-ff-display u-fs26 u-fw700" style="color:${col}">${pf(done)}</div></div>
          <div class="fprog" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${Math.round(done)}" aria-label="Realizacja poduszki bezpieczeństwa"><span style="width:${Math.min(100, Math.round(done))}%;background:${col}"></span></div>
          <div class="u-fs14">${F.money(sm)} z ${F.money(tg)}</div>
          <div class="u-fs13" style="color:${full ? 'var(--ok)' : '#F2D9A0'}">${tg <= 0 ? 'Ustaw cel, aby policzyć realizację.' : full ? (gap < 0 ? 'Cel osiągnięty – nadwyżka ' + F.money(-gap) : 'Cel osiągnięty') : 'Brakuje ' + F.money(gap)}</div>
          <div class="u-fs13 u-muted">Obecnie wystarczy na ${String(Math.round(cover * 10) / 10).replace('.', ',')} mies. wydatków</div>
        </div>
        <div class="dcard tight u-pb6">
          <div class="dhead"><div class="eyebrow">Składniki</div><div class="u-fs12 u-fw600" style="color:${sp === 100 ? 'var(--ok)' : 'var(--gold)'}">${comps.length ? 'Udziały: ' + pf(sp) + (sp === 100 ? '' : sp < 100 ? ' (brakuje ' + pf(100 - sp) + ')' : ' (za dużo o ' + pf(sp - 100) + ')') : ''}</div></div>
          <div class="u-fs12 u-lh1_4 u-muted u-pb6">Każdy składnik to pozycja z Aktywów w Majątku – kwoty zmieniają się w obu miejscach.</div>
          ${rows || '<div class="para u-p8-0-14 u-fs14">Brak składników. Dodaj pierwszy poniżej.</div>'}
        </div>
        <button class="primary u-f-none" data-a="fcnew">${J.plusL}<span>Dodaj składnik</span></button>
        <button class="fsecbtn" data-a="fclink">${J.trend}<span>Dodaj składnik z Aktywów</span></button>
      </div>${modal}</main>`;
  }

  // ---------- Emerytura (v93, Finanse 1) ----------
  // Składnik = całe aktywo z Majątku (bez udziału %); suma i udział w aktywach; bez celu i paska. Okna: { t: 'new'|'link'|'edit', … }.
  function emerPrev(D) {
    const num = (t) => F.parseStrict(t);
    if (D.t === 'edit') {
      const x = F.emerComps().find((y) => y.k.id === D.eid); if (!x) return { ok: false, text: '' };
      const am = num(D.amt), ok = am !== null && am !== x.a.val;
      return { ok, text: am === null ? (fmtBad('fin-eamt', D.amt) ? '' : 'Wpisz poprawną kwotę.') : 'Zmiana kwoty zapisze się też w Aktywach (Majątek). Suma emerytury po zmianie: ' + F.money(F.r2(F.emerSum() - x.a.val + am)) + '.' };
    }
    if (D.t === 'link') { const sel = F.emerFreeAssets().find((i) => i.id === D.aid); return { ok: !!sel, text: sel ? 'Suma emerytury po dodaniu: ' + F.money(F.r2(F.emerSum() + sel.val)) + '.' : 'Wybierz aktywo.' }; }
    const am = num(D.amt), ok = !!(String(D.name || '').trim() && am !== null);
    return { ok, text: ok ? 'Suma emerytury po dodaniu: ' + F.money(F.r2(F.emerSum() + am)) + '.' : (fmtBad('fin-eamt', D.amt) ? '' : 'Uzupełnij nazwę i kwotę.') };
  }
  function viewEmerytura() {
    const comps = F.emerComps(), sm = F.emerSum(), gross = F.sumType('a'), D = U.emer.dlg;
    const rows = comps.map((x) => `<button class="fitem" data-a="feedit" data-id="${x.k.id}" aria-label="${esc('Zaktualizuj: ' + x.a.name + ', ' + F.money(x.a.val))}"><span class="u-f-1 u-minw0 u-fs15 u-break">${esc(x.a.name)}</span><b>${F.money(x.a.val)}</b><span class="u-c-dim u-flex">${J.chev}</span></button>`).join('');
    let modal = '';
    if (D) {
      const pv = emerPrev(D), ok = pv.ok;
      const btns = (label, act) => `<div class="u-flex u-gap10"><button class="btn-cancel small" data-a="feclose">Anuluj</button><button class="primary${ok ? '' : ' dim'} u-h48 u-fs14" data-a="${act}">${label}</button></div>`;
      if (D.t === 'new') {
        modal = `<div class="modal-wrap"><div class="modal" role="dialog" aria-modal="true" aria-label="Nowy składnik emerytury">
          <div class="u-ff-display u-fs18 u-fw600">Nowy składnik</div>
          <input class="finput" type="text" maxlength="40" aria-label="Nazwa składnika" placeholder="Nazwa, np. IKE" value="${esc(D.name || '')}" data-in="fin-ename" autocomplete="off">
          <div class="u-flex u-ai-center u-gap8"><input class="finput amt${fmtCls('fin-eamt', D.amt)}" type="text" inputmode="decimal" maxlength="12" aria-label="Kwota w złotych" placeholder="Kwota" value="${esc(D.amt || '')}" data-in="fin-eamt" autocomplete="off"><span class="u-muted">zł</span></div>${fmtMsg('fin-eamt', D.amt)}
          <div class="u-fs12 u-lh1_4 u-muted">Składnik zostanie też dodany do Aktywów w Majątku.</div>
          <div data-epv class="u-fs12 u-lh1_4 u-muted">${esc(pv.text)}</div>
          ${btns('Dodaj składnik', 'feaddsave')}</div></div>`;
      } else if (D.t === 'link') {
        const free = F.emerFreeAssets();
        modal = `<div class="modal-wrap"><div class="modal" role="dialog" aria-modal="true" aria-label="Składnik z Aktywów">
          <div class="u-ff-display u-fs18 u-fw600">Składnik z Aktywów</div>
          <div class="u-fs13 u-muted">Wybierz aktywo z Majątku (całe, bez udziału):</div>
          ${free.length ? `<div class="flinkl" role="radiogroup" aria-label="Aktywa">${free.map((a) => `<button role="radio" aria-checked="${D.aid === a.id}" class="fchip${D.aid === a.id ? ' on' : ''} u-w-full u-jc-space-between u-br12" data-a="fepick" data-v="${a.id}"><span>${esc(a.name)}</span><b>${F.money(a.val)}</b></button>`).join('')}</div>`
            : '<div class="u-fs14 u-c-danger">Brak wolnych aktywów.</div>'}
          <div class="u-fs12 u-lh1_4 u-muted">Pominięte są aktywa z Poduszki, z celów finansowych i już z emerytury.</div>
          <div data-epv class="u-fs12 u-lh1_4 u-muted">${esc(pv.text)}</div>
          ${btns('Dodaj składnik', 'feaddsave')}</div></div>`;
      } else {
        const x = comps.find((y) => y.k.id === D.eid);
        if (!x) U.emer.dlg = null;
        else modal = `<div class="modal-wrap"><div class="modal" role="dialog" aria-modal="true" aria-label="${esc(x.a.name)}">
          <div class="u-ff-display u-fs18 u-fw600">${esc(x.a.name)}</div>
          <div class="u-fs13 u-muted">Obecna kwota: ${F.money(x.a.val)}</div>
          <div class="u-flex u-ai-center u-gap8"><input class="finput amt${fmtCls('fin-eamt', D.amt)}" type="text" inputmode="decimal" maxlength="12" aria-label="Nowa kwota w złotych" value="${esc(D.amt)}" data-in="fin-eamt" autocomplete="off"><span class="u-muted">zł</span></div>${fmtMsg('fin-eamt', D.amt)}
          <div data-epv class="u-fs12 u-lh1_4 u-muted">${esc(pv.text)}</div>
          ${btns('Zapisz składnik', 'fesave')}
          <button class="btn-del u-h44 u-fs14" data-a="feremove">Usuń z emerytury</button>
          <div class="u-fs12 u-lh1_4 u-muted">Aktywo zostaje w Majątku – znika tylko z emerytury.</div></div></div>`;
      }
    }
    return `<main class="screen u-rel">${topbar('Emerytura')}
      <div class="dscroll" data-scroll="fin-ret">
        <div class="dcard gold u-gap6">
          <div class="dhead u-minh0"><div class="eyebrow">Suma emerytury</div><div class="u-fs12 u-muted">${comps.length ? comps.length + ' ' + C.plural(comps.length, 'składnik', 'składniki', 'składników') : 'brak składników'}</div></div>
          <div class="fbig">${F.money(sm)}</div>
          <div class="u-fs13 u-muted">${gross > 0 ? pf2(sm / gross * 100) + ' aktywów (majątku brutto: ' + F.money(gross) + ')' : '— · Brak aktywów w Majątku'}</div>
        </div>
        <div class="dcard tight u-pb6">
          <div class="dhead"><div class="eyebrow">Składniki</div></div>
          <div class="u-fs12 u-lh1_4 u-muted u-pb6">Składnik to całe aktywo z Majątku – kwoty zmieniają się w obu miejscach. Aktywo emerytury nie może być w Poduszce ani w celu finansowym.</div>
          ${rows || '<div class="para u-p8-0-14 u-fs14">Brak składników. Dodaj pierwszy poniżej.</div>'}
        </div>
        <button class="primary u-f-none" data-a="fenew">${J.plusL}<span>Dodaj składnik</span></button>
        <button class="fsecbtn" data-a="felink">${J.trend}<span>Dodaj składnik z Aktywów</span></button>
      </div>${modal}</main>`;
  }

  // v65 (RZ2): pozycje „dbt_…” pochodzą z Rozliczeń – wpisy, z których się składają.
  const owed = (itemId) => (window.Settle && /^dbt_/.test(itemId) ? window.Settle.owedBy(itemId) : []);
  // v78 (Finanse 2): zapis także po samej zmianie nazwy; pustej nazwy nie da się zapisać
  const renamed = (ed, name) => !/^dbt_/.test(ed.id) && String(name).trim() !== ed.name;
  const canEdit = (ed, one, nv, name) => {
    if (nv === null || (renamed(ed, name) && !String(name).trim())) return false;
    return one ? nv > 0 && (nv !== ed.val || nv !== one.amt) : nv !== ed.val || renamed(ed, name);
  };
  function editPreview(its, ed, one, nv, raw) {
    if (nv === null) return fmtBad('fin-wedit', raw) ? '' : 'Wpisz poprawną kwotę.';   // v68 (N8): przy złym zapisie komunikat jest pod polem
    if (one && !nv) return 'Kwota musi być większa od zera. Aby usunąć zobowiązanie, użyj „Usuń pozycję”.';
    const net = F.net(), nn = F.netOf(its.map((i) => (i.id === ed.id ? Object.assign({}, i, { val: nv }) : i)));
    return 'Majątek netto po zmianie: ' + F.money(nn) + (nn !== net ? ' (' + (nn > net ? '+' : '−') + F.money(Math.abs(F.r2(nn - net))) + ')' : '');
  }
  // v68 (N9): „Usuń pozycję” w Majątku pyta o potwierdzenie i wymienia skutki dotyczące tej pozycji (pozycje z Rozliczeń: removeOwedDialog)
  function removeItemDialog(ed) {
    const paid = F.expenses().filter((e) => e.pay && e.pay.aid === ed.id).length, goal = F.goalOf(ed.id), notes = [];
    if (F.inCush(ed.id)) notes.push('Pozycja zniknie ze składników poduszki bezpieczeństwa. Udziały pozostałych składników nie zostaną przeliczone.');
    if (F.inEmer(ed.id)) notes.push('Pozycja zniknie ze składników emerytury. Suma emerytury się zmniejszy.');
    if (F.retLinks().some((l) => l.aid === ed.id)) notes.push('Pozycja zniknie z powiązań ROI.');
    if (goal) notes.push('Cel finansowy „' + goal.name + '” zostanie z ostatnią kwotą, bez powiązania z tym aktywem.');
    if (paid) {
      const f = paid === 1 ? ['wydatek zapłacony', 'zostanie'] : (C.plural(paid, 1, 2, 3) === 2 ? ['wydatki zapłacone', 'zostaną'] : ['wydatków zapłaconych', 'zostanie']);
      notes.push(paid + ' ' + f[0] + ' z tego aktywa ' + f[1] + ' z dopiskiem „aktywo usunięte”, bez zwrotu kwoty.');
    }
    const tail = 'W historii majątku pojawi się wpis „Usunięto pozycję”. Tej operacji nie da się cofnąć.';
    const txt = (t) => `<div class="u-fs13 u-lh1_45 u-c-text-2">${esc(t)}</div>`;
    const body = notes.length
      ? txt('Skutki usunięcia:') + notes.map((n) => `<div class="fnote">${esc(n)}</div>`).join('') + txt(tail)
      : txt((ed.type === 'a' ? 'Pozycja nie jest składnikiem poduszki, nie ma powiązań ROI ani celu i nie zapłacono z niej żadnych wydatków. ' : '') + tail);
    return `<div class="modal-wrap"><div class="modal gold" role="dialog" aria-modal="true" aria-label="Usunąć pozycję?">
        <div class="u-ff-display u-fs18 u-fw600">${esc('Usunąć pozycję „' + ed.name + '”?')}</div>
        <div class="u-fs13 u-muted">Wartość: ${F.money(ed.val)}</div>
        ${body}
        <div class="u-flex u-gap10"><button class="btn-cancel small" data-a="fweditclose">Anuluj</button><button class="btn-del u-f-1 u-h48 u-fs15" data-a="fwremoveitem">Usuń pozycję</button></div></div></div>`;
  }
  function removeOwedDialog(ed, list) {
    const who = list[0].who, tasks = window.Core ? window.Core.all().filter((t) => list.some((e) => e.id === t.debt)).length : 0;
    const total = F.r2(list.reduce((a, e) => a + e.amt, 0));
    const line = (k, v, cls) => `<div><span>${k}</span><span class="u-ta-right${cls || ''}">${v}</span></div>`;
    return `<div class="modal-wrap"><div class="modal gold" role="dialog" aria-modal="true" aria-label="Usunąć zobowiązania?">
        <div class="u-ff-display u-fs18 u-fw600">${esc('Usunąć zobowiązania wobec: ' + who + '?')}</div>
        <div class="sxpbox">${list.map((e) => line(esc(e.what || 'Bez opisu'), F.money(e.amt))).join('')}${line('Razem', '<b>' + F.money(total) + '</b>', ' u-c-ff9c8a')}</div>
        <div class="u-fs13 u-lh1_45 u-c-text-2">${esc('Z Rozliczeń znikną wszystkie wpisy wobec tej osoby' + (tasks ? ', z planu dnia – ich zadania (' + tasks + ')' : '') + ', a z Majątku – ta pozycja. Wydatek nie powstanie. Tej operacji nie da się cofnąć.')}</div>
        <div class="u-flex u-gap10"><button class="btn-cancel small" data-a="fweditclose">Anuluj</button><button class="btn-del u-f-1 u-h48 u-fs15" data-a="fwremoveyes">Usuń wszystko</button></div></div></div>`;
  }
  const parseVal = (t) => F.parseStrict(t);   // v68 (N8): ścisły zapis kwot (Majątek, ROI)

  // ---------- Wynik finansowy ----------
  function viewResult() {
    const R = U.res, T = today();
    if (!R.mk) R.mk = ym(T);
    if (!R.yr) R.yr = +T.slice(0, 4);
    if (!R.to) { R.to = T; R.from = ym(T) + '-01'; }
    let a, b, title, cardLabel, nextOff;
    if (R.period === 'month') { [a, b] = monthRange(R.mk); title = monthTitle(R.mk); cardLabel = 'Wynik miesiąca'; nextOff = R.mk >= ym(T); }
    else if (R.period === 'year') { a = R.yr + '-01-01'; b = R.yr + '-12-31'; title = String(R.yr); cardLabel = 'Wynik roku'; nextOff = R.yr >= +T.slice(0, 4); }
    else { a = R.from; b = R.to; cardLabel = 'Wynik okresu'; }
    const r = F.result(a, b), incs = F.incIn(a, b);
    const dl = R.period === 'month' ? F.dlabel : F.dlabelY;
    const groups = F.ICATS.map((c) => ({ c, es: incs.filter((e) => e.cat === c.id).sort((p, q) => (q.date > p.date ? 1 : q.date < p.date ? -1 : 0)) })).filter((g) => g.es.length);
    const addDate = b < T ? b : T;
    let modal = '';
    if (R.add) {
      const ad = R.add, can = F.parseAmt(ad.amt) > 0 && !!ad.cat, ed = !!ad.id;
      if (!ad.date) ad.date = addDate;   // v28: data z kalendarza (domyślnie dziś / ostatni dzień oglądanego okresu)
      modal = `<div class="modal-wrap"><div class="modal" role="dialog" aria-modal="true" aria-label="${ed ? 'Edytuj przychód' : 'Nowy przychód'}">
        <div class="u-ff-display u-fs18 u-fw600">${ed ? 'Edytuj przychód' : 'Nowy przychód'}</div>
        <div class="ffield u-gap6"><span class="eyebrow">Data</span>${A.dateBtn(ad.date, 'frdate', '', 'Data przychodu')}</div>
        <div class="fchips" role="radiogroup" aria-label="Kategoria przychodu">${F.ICATS.map((c) => `<button role="radio" class="fchip${ad.cat === c.id ? ' on' : ''}" aria-checked="${ad.cat === c.id}" data-a="fraddcat" data-v="${c.id}">${dot(c.color)}${esc(c.name)}</button>`).join('')}</div>
        <input class="finput" type="text" maxlength="60" aria-label="Opis przychodu" placeholder="Opis (opcjonalnie)" value="${esc(ad.desc)}" data-in="fin-idesc" autocomplete="off">
        <div class="u-flex u-ai-center u-gap8"><input class="finput amt${fmtCls('fin-iamt', ad.amt)}" type="text" inputmode="decimal" maxlength="10" aria-label="Kwota przychodu" placeholder="Kwota" value="${esc(ad.amt)}" data-in="fin-iamt" autocomplete="off"><span class="u-muted">zł</span></div>${fmtMsg('fin-iamt', ad.amt)}
        <div class="u-fs12 u-lh1_4" style="color:${ad.err ? 'var(--danger)' : 'var(--muted)'}">${ad.err ? (ad.dateErr ? 'Podaj poprawną datę (od 01.01.2000 do dziś).' : fmtBad('fin-iamt', ad.amt) ? esc(fmtText('fin-iamt')) : 'Wybierz kategorię i wpisz kwotę.') : ed ? 'Zmiana daty może przenieść przychód do innego okresu.' : 'Wynik za wybrany okres przeliczy się od razu.'}</div>
        <div class="u-flex u-gap10"><button class="btn-cancel small" data-a="fraddclose">Anuluj</button><button class="primary${can ? '' : ' dim'} u-h48 u-fs14" data-a="fraddsave">${ed ? 'Zapisz zmiany' : 'Dodaj przychód'}</button></div></div></div>`;
    }
    return `<main class="screen u-rel">${topbar('Wynik finansowy')}
      <div class="dscroll" data-scroll="fin-result">
        ${seg([['month', 'Miesiąc'], ['year', 'Rok'], ['range', 'Zakres']], R.period, 'frperiod')}
        ${R.period !== 'range' ? `<div class="dcard u-p4-6"><div class="navrow">
            <button class="iconbtn soft" data-a="frnav" data-d="-1" aria-label="Poprzedni okres">${I.prev}</button>
            <div class="big">${esc(title)}</div>
            <button class="iconbtn soft" data-a="frnav" data-d="1" aria-label="Następny okres"${nextOff ? ' disabled' : ''}>${I.next}</button></div></div>`
          : rangeBtns(R.from, R.to, 'rfrom', 'rto')}
        <div class="dcard gold u-gap8">
          <div class="eyebrow">${cardLabel}</div>
          <div class="fline"><span>Przychody</span><b class="u-c-ok">${F.money(r.inc)}</b></div>
          <div class="fline"><span>− Wydatki</span><b class="u-c-danger">${F.money(r.exp)}</b></div>
          <div class="u-h1 u-bg-line-2"></div>
          <div class="fline"><span class="u-fw600 u-c-text">= Wynik</span><b class="u-fs28 u-fw700" style="color:${r.res >= 0 ? 'var(--ok)' : 'var(--danger)'}">${esc(F.signed(r.res))}</b></div>
          <div class="u-fs12 u-muted">${r.inc > 0 ? (r.res >= 0 ? 'Odkładasz ' + Math.round(100 * r.res / r.inc) + '% przychodów.' : 'Wydatki przekraczają przychody o ' + F.money(-r.res) + '.') : 'Brak przychodów w tym okresie.'}</div>
          <button class="frcatlink" data-a="frcat">Zobacz podział wydatków →</button>
        </div>
        ${okbox(R.msg, R.undo ? 'frundo' : '')}
        <div class="dcard u-p12-14-8-14 u-gap4">
          <button class="fsec" data-a="frinc" aria-expanded="${R.incOpen}"><span class="eyebrow u-f-1">Przychody</span><b class="u-fs13 u-c-ok">${F.money(r.inc)}</b><span class="frot${R.incOpen ? ' up' : ''}">${J.down}</span></button>
          ${R.incOpen ? (groups.length ? groups.map((g) => `<div class="fgroup">
              <div class="fghead">${dot(g.c.color)}<span class="u-f-1 u-minw0">${esc(g.c.name)}</span><b>${F.money(F.sum(g.es))}</b></div>
              ${g.es.map((e) => `<div class="frow u-bt-none u-pl20"><button class="fedit" data-a="fredit" data-id="${e.id}" aria-label="${esc('Edytuj przychód: ' + (e.desc || g.c.name) + ', ' + F.money(e.amt))}"><span class="ft"><span>${esc(e.desc || g.c.name)}</span><span>${esc(dl(e.date))}</span></span><span class="u-fs14">${F.money(e.amt)}</span></button><button class="iconbtn soft" data-a="frdel" data-id="${e.id}" aria-label="${esc('Usuń przychód: ' + (e.desc || g.c.name) + ', ' + F.money(e.amt))}">${J.x}</button></div>`).join('')}</div>`).join('')
            : '<div class="para u-p8-0">Brak przychodów w tym okresie.</div>') : ''}
          <button class="primary u-f-none u-h48 u-fs15 u-mt6" data-a="fraddopen">${J.plus}<span>Dodaj przychód</span></button>
        </div>
      </div>${modal}</main>`;
  }

  // ---------- Akcje ----------
  const R_ = () => A.render();
  const newDraft = (date) => ({ date: date || today(), desc: '', amt: '', cat: null });
  const actions = {
    fpscope: (el) => { const P = U.plan; P.confirm = false; P.scope = el.dataset.v === 'year' ? 'year' : 'month'; if (P.scope === 'year') P.y = Math.min(+P.ym.slice(0, 4), planMax()); P.msg = ''; R_(); },   // Rok – rok oglądanego miesiąca
    fpprev: () => { const P = U.plan; P.msg = ''; P.confirm = false; if (P.scope === 'year') P.y--; else { const y = +P.ym.slice(0, 4), m = +P.ym.slice(5, 7); P.ym = m === 1 ? (y - 1) + '-12' : y + '-' + String(m - 1).padStart(2, '0'); } R_(); },
    fpnext: () => {
      const P = U.plan; P.msg = ''; P.confirm = false;
      if (P.scope === 'year') { if (P.y < planMax()) P.y++; }
      else { const y = +P.ym.slice(0, 4), m = +P.ym.slice(5, 7), n = m === 12 ? (y + 1) + '-01' : y + '-' + String(m + 1).padStart(2, '0'); if (n <= planMax() + '-12') P.ym = n; }
      R_();
    },
    // v28: kopiowanie zawsze dostępne; inny niepusty plan bieżącego miesiąca wymaga potwierdzenia
    fpcopy: () => {
      const P = U.plan, pk = prevYm(P.ym), from = F.planMonth(pk), cur = F.planMonth(P.ym);
      if (!Object.keys(from).length) return;
      const same = (a, b) => { const ka = Object.keys(a), kb = Object.keys(b); return ka.length === kb.length && ka.every((k) => a[k] === b[k]); };
      if (Object.keys(cur).length && !same(cur, from)) { P.confirm = true; P.msg = ''; R_(); return; }
      planDoCopy();
    },
    fpcopyok: () => planDoCopy(),
    fpcopyno: () => { U.plan.confirm = false; R_(); },
    fpqclear: () => { U.plan.q = ''; R_(); const f = document.querySelector('[data-in="fin-planq"]'); if (f) f.focus(); },
    fcal: (el) => { const f = calPick[el.dataset.c]; if (f) f(el.dataset.k); U.cal = null; R_(); },
    fcalnav: (el) => { U.cal.vm = (function (vm, d) { return addMonths(vm, d); })(U.cal.vm, +el.dataset.d); R_(); },
    fcalopen: (el) => { toggleCal(el.dataset.c, el.dataset.k); R_(); },
    // Nowe wydatki
    faddopen: (el) => { U.add = { draft: newDraft(), drafts: [], err: false, from: el.dataset.from }; U.cal = null; U.home.msg = ''; R_(); },
    fallconf: () => { U.add.allConf = !U.add.allConf; R_(); const b = document.querySelector('[data-a=fallconf]'); if (b) b.focus(); },
    faddclose: () => { U.add = null; U.cal = null; R_(); },
    faddcat: (el) => { U.add.draft.cat = el.dataset.v; U.add.err = false; U.add.dd = false; U.add.q = ''; R_(); },
    fadddraft: () => {
      const Ad = U.add, d = Ad.draft, amt = F.parseAmt(d.amt);
      if (!(amt > 0) || !d.cat) { Ad.err = true; R_(); return; }
      if (pfBlocked()) return;
      Ad.drafts.push({ date: d.date, desc: String(d.desc).trim(), amt, cat: d.cat, from: window.PayFrom ? window.PayFrom.sel(d) : '' }); Ad.msg = ''; Ad.allConf = false;
      Ad.draft = Object.assign({}, d, { desc: '', amt: '', pfConf: false }); Ad.err = false; R_();
      const f = document.getElementById('fdesc'); if (f) f.focus();
    },
    // v28: edycja wydatku (lista i zakładka Kategorie)
    fexedit: (el) => {
      const e = F.expenses().find((x) => x.id === el.dataset.id); if (!e) return;
      const ps = F.payState(e);
      U.add = { draft: { date: e.date, desc: e.desc || '', amt: e.amt.toFixed(2).replace('.', ','), cat: e.cat, pf: ps && !ps.gone ? ps.aid : '', pfOwn: ps && !ps.gone ? { aid: ps.aid, cut: ps.cut } : null, pfGone: !!(ps && ps.gone) }, drafts: [], err: false, from: 'exp', edit: e.id }; U.cal = null; R_();
    },
    feditsave: () => {
      const Ad = U.add, d = Ad.draft, amt = F.parseAmt(d.amt);
      if (!(amt > 0) || !d.cat) { Ad.err = true; R_(); return; }
      if (pfBlocked()) return;
      const old = F.expenses().find((x) => x.id === Ad.edit), keep = d.pfGone && old && old.pay && !d.pf;
      const e = F.updateExpense(Ad.edit, { date: d.date, desc: d.desc, amt, cat: d.cat, from: keep ? undefined : (window.PayFrom ? window.PayFrom.sel(d) : undefined) }); if (!e) { U.add = null; R_(); return; }
      const E = U.exp; E.lm = ym(e.date); E.open[e.date] = true; E.undo = null;
      E.msg = 'Zapisano zmiany wydatku: ' + (e.desc || F.catOf(e.cat).name) + ' (' + F.money(e.amt) + ').';
      U.add = null; U.cal = null; R_();
    },
    // v28: karta „Dziś” na ekranie Finanse -> lista wydatków bieżącego miesiąca z rozwiniętym dniem dzisiejszym
    fhometoday: () => { const T = today(), E = U.exp; E.tab = 'list'; E.lm = ym(T); E.open[T] = true; E.msg = ''; E.undo = null; location.hash = '#/fin/exp'; },
    fdraftdel: (el) => {
      const Ad = U.add, i = +el.dataset.i; Ad.drafts.splice(i, 1);
      if (Ad.de != null) { if (Ad.de === i) { Ad.de = null; Ad.draft = Object.assign(newDraft(), { date: Ad.draft.date }); Ad.err = false; } else if (Ad.de > i) Ad.de--; }   // usunięcie edytowanej kończy edycję
      R_();
    },
    // v37 (makieta v183): edycja pozycji listy „Do zapisania” – wczytanie do formularza, zapis podmienia pozycję (bez zapisu wydatku)
    fdeedit: (el) => { const Ad = U.add, i = +el.dataset.i, e = Ad.drafts[i]; if (!e) return; Ad.de = i; Ad.draft = { date: e.date, desc: e.desc || '', amt: e.amt.toFixed(2).replace('.', ','), cat: e.cat, pf: e.from || '' }; Ad.err = false; Ad.dd = false; Ad.q = ''; Ad.msg = ''; U.cal = null; R_(); },
    fdecancel: () => { const Ad = U.add; Ad.de = null; Ad.draft = Object.assign(newDraft(), { date: Ad.draft.date }); Ad.err = false; Ad.dd = false; U.cal = null; R_(); },
    fdesave: () => {
      const Ad = U.add, d = Ad.draft, amt = F.parseAmt(d.amt);
      if (Ad.de == null) return;
      if (!(amt > 0) || !d.cat) { Ad.err = true; R_(); return; }
      if (pfBlocked()) return;
      Ad.drafts[Ad.de] = { date: d.date, desc: String(d.desc).trim(), amt, cat: d.cat, from: window.PayFrom ? window.PayFrom.sel(d) : '' }; Ad.allConf = false;
      Ad.de = null; Ad.draft = Object.assign({}, d, { desc: '', amt: '' }); Ad.err = false; Ad.dd = false; U.cal = null; R_();
    },
    faddsave: () => {
      const Ad = U.add; if (!Ad || !Ad.drafts.length) return;
      if (draftsOver().length && !Ad.allConf) return;
      F.setSpendFrom(Ad.drafts[Ad.drafts.length - 1].from || '');
      const added = F.addExpenses(Ad.drafts), tot = F.sum(added);
      const msg = 'Dodano ' + wd(added.length) + ' na kwotę ' + F.money(tot) + '.';
      if (Ad.from === 'home') U.home.msg = msg;
      else {
        const E = U.exp, lastD = added.map((e) => e.date).sort().reverse()[0];
        E.tab = 'list'; E.lm = ym(lastD); added.forEach((e) => { E.open[e.date] = true; }); E.msg = msg; E.undo = null;
      }
      U.add = null; U.cal = null; R_();
    },
    // Kategorie
    fcatsopen: () => { U.cats = { name: '', err: '' }; R_(); },
    fcatsclose: () => { U.cats = null; R_(); },
    fcatmode: (el) => {
      F.setCatMode(el.dataset.v);
      if (U.add && U.add.draft.cat && !F.activeCats().some((c) => c.id === U.add.draft.cat)) U.add.draft.cat = null;
      R_();
    },
    fcatadd: () => { const err = F.addCustomCat(U.cats.name, U.cats.color); U.cats.err = err; if (!err) { U.cats.name = ''; U.cats.color = null; } R_(); const f = document.querySelector('[data-in="fin-cat"]'); if (f) f.focus(); },
    fcatdel: (el) => { F.removeCustomCat(el.dataset.v); if (U.add && U.add.draft.cat === el.dataset.v) U.add.draft.cat = null; R_(); },
    // Wydatki
    fetab: (el) => { U.exp.tab = el.dataset.v; U.cal = null; R_(); },
    felm: (el) => { U.exp.lm = addMonths(U.exp.lm, +el.dataset.d); R_(); },
    feday: (el) => { const k = el.dataset.k, E = U.exp; const cur = E.open[k] != null ? E.open[k] : k === today(); E.open[k] = !cur; R_(); },
    fedel: (el) => { const e = F.removeExpense(el.dataset.id); if (e) { const p = F.payState(e); U.exp.undo = e; U.exp.msg = 'Usunięto: ' + (e.desc || F.catOf(e.cat).name) + ' (' + F.money(e.amt) + ').' + (p && !p.gone && p.cut ? ' Zwrócono ' + F.money(p.cut) + ' do „' + p.name + '”.' : ''); } R_(); },
    feundo: () => { if (U.exp.undo) { F.restoreExpense(U.exp.undo); U.exp.undo = null; U.exp.msg = 'Przywrócono wydatek.'; } R_(); },
    // v50 (makieta FinResult): „Zobacz podział wydatków →” – Wydatki, zakładka Kategorie, ten sam okres
    frcat: () => {
      const R = U.res, E = U.exp, T = C.todayKey();
      if (R.period === 'month') { E.period = 'month'; E.ref = R.mk === T.slice(0, 7) ? T : R.mk + '-01'; }
      else if (R.period === 'year') { E.period = 'range'; E.from = R.yr + '-01-01'; E.to = (R.yr + '-12-31') < T ? R.yr + '-12-31' : T; }
      else { E.period = 'range'; E.from = R.from; E.to = R.to; }
      E.tab = 'cat'; A.go('#/fin/exp/cat');
    },
    feperiod: (el) => { U.exp.period = el.dataset.v; U.cal = null; R_(); },
    fenav: (el) => {
      const E = U.exp, d = +el.dataset.d;
      if (E.period === 'day') E.ref = C.addDays(E.ref, d);
      else if (E.period === 'week') E.ref = C.addDays(C.mondayOf(E.ref), 7 * d);
      else E.ref = addMonths(ym(E.ref), d) + '-01';
      if (E.ref > today()) E.ref = today();
      R_();
    },
    fecat: (el) => { const o = U.exp.catOpen; o[el.dataset.v] = !o[el.dataset.v]; R_(); },
    // Majątek
    fwsec: (el) => { const o = U.worth.open; o[el.dataset.v] = !o[el.dataset.v]; R_(); },
    fwtip: (el) => { U.worth.sel = +el.dataset.i; R_(); },
    fwedit: (el) => { const it = F.items().find((i) => i.id === el.dataset.id); U.worth.edit = { id: it.id, val: String(it.val).replace('.', ','), name: it.name }; R_(); },
    fweditclose: () => { U.worth.edit = null; R_(); },
    fweditsave: () => {
      const W = U.worth, v = parseVal(W.edit.val); if (v === null) return;
      const mine = owed(W.edit.id);
      if (mine.length > 1 || (mine.length === 1 && !v)) return;
      if (mine.length) window.Settle.updateDebt(mine[0].id, { amt: v });   // v65 (RZ2): zmiana idzie przez wpis w Rozliczeniach
      else {
        const it = F.items().find((i) => i.id === W.edit.id);
        if (it && !canEdit(it, null, v, W.edit.name)) return;
        F.renameItem(W.edit.id, W.edit.name); F.updateItem(W.edit.id, v);   // v78: najpierw nazwa, wpis o wartości ma już nową
      }
      W.edit = null; W.sel = null; R_();
    },
    fwremove: () => {
      const W = U.worth;
      W.edit.confirmDel = true; R_();   // v65 (RZ2): pozycja z Rozliczeń; v68 (N9): każda pozycja – najpierw potwierdzenie
    },
    fwremoveitem: () => {
      const W = U.worth; if (!W.edit) return;
      F.removeItem(W.edit.id); W.edit = null; W.sel = null; R_();
    },
    fwremoveyes: () => {
      const W = U.worth, id = W.edit.id, mine = owed(id);
      window.Settle.settleDebts(mine.map((e) => e.id));
      if (F.items().some((i) => i.id === id)) F.removeItem(id);
      W.edit = null; W.sel = null; R_();
    },
    fwgosettle: () => { U.worth.edit = null; A.go('#/settle/debts/owe'); },
    fwaddopen: () => { U.worth.add = { type: 'a', name: '', val: '' }; R_(); },
    fwaddclose: () => { U.worth.add = null; R_(); },
    fwaddtype: (el) => { U.worth.add.type = el.dataset.v; R_(); },
    fwaddsave: () => {
      const ad = U.worth.add, v = parseVal(ad.val);
      if (!String(ad.name).trim() || v === null) return;
      F.addItem(ad.type, ad.name, v); U.worth.add = null; U.worth.sel = null; R_();
    },
    // Majątek – filtr historii
    fwhf: (el) => { U.worth.hf = el.dataset.v; R_(); },
    // Nowe wydatki – lista kategorii z wyszukiwarką, „Dodaj wydatek”
    fcatdd: () => { U.add.dd = !U.add.dd; U.add.q = ''; R_(); if (U.add.dd) { const f = document.querySelector('[data-in="fin-catq"]'); if (f) f.focus(); } },
    faddnow: () => {
      const Ad = U.add, d = Ad.draft, amt = F.parseAmt(d.amt);
      if (!(amt > 0) || !d.cat) { Ad.err = true; R_(); return; }
      if (pfBlocked()) return;
      const e = F.addExpenses([{ date: d.date, desc: String(d.desc).trim(), amt, cat: d.cat, from: window.PayFrom ? window.PayFrom.sel(d) : '' }])[0];
      if (window.PayFrom) window.PayFrom.remember(d);
      const info = 'Dodano wydatek: ' + (e.desc || F.catOf(e.cat).name) + ' (' + F.money(e.amt) + ').';
      U.exp.open[e.date] = true;
      // Pozycje „Do zapisania” nie przepadają – okno zostaje otwarte; inaczej okno się zamyka z potwierdzeniem.
      if (Ad.drafts.length) { Ad.draft = Object.assign({}, d, { desc: '', amt: '', pfConf: false }); Ad.err = false; Ad.dd = false; Ad.msg = info; }
      else {
        if (Ad.from === 'home') U.home.msg = info; else { U.exp.tab = 'list'; U.exp.lm = ym(e.date); U.exp.msg = info; U.exp.undo = null; }
        U.add = null; U.cal = null;
      }
      R_();
    },
    fcatcolor: (el) => { U.cats.color = el.dataset.v; R_(); },
    // Emerytura (v93)
    fenew: () => { U.emer.dlg = { t: 'new', name: '', amt: '' }; R_(); },
    felink: () => { U.emer.dlg = { t: 'link', aid: null }; R_(); },
    feedit: (el) => { const x = F.emerComps().find((y) => y.k.id === el.dataset.id); if (!x) return; U.emer.dlg = { t: 'edit', eid: x.k.id, amt: String(x.a.val).replace('.', ',') }; R_(); },
    fepick: (el) => { U.emer.dlg.aid = el.dataset.v; R_(); },
    feclose: () => { U.emer.dlg = null; R_(); },
    feaddsave: () => {
      const D = U.emer.dlg; if (!D || !emerPrev(D).ok) return;
      if (D.t === 'new') F.emerAddNew(D.name, cnum(D.amt)); else if (!F.emerLink(D.aid)) return;
      U.emer.dlg = null; R_();
    },
    fesave: () => { const D = U.emer.dlg, am = cnum(D.amt); if (am === null || !emerPrev(D).ok) return; F.emerUpdate(D.eid, am); U.emer.dlg = null; R_(); },
    feremove: () => { F.emerRemove(U.emer.dlg.eid); U.emer.dlg = null; R_(); },
    // Poduszka bezpieczeństwa
    fcgoal: () => { const c = F.cush(); U.cush.dlg = { t: 'goal', m: c.monthly ? String(c.monthly).replace('.', ',') : '', n: String(c.months || 6) }; R_(); },
    fcnew: () => { U.cush.dlg = { t: 'new', name: '', amt: '', pct: String(Math.max(0, Math.round((100 - F.cushPctSum()) * 10) / 10)).replace('.', ',') }; R_(); },
    fclink: () => { U.cush.dlg = { t: 'link', aid: null, pct: String(Math.max(0, Math.round((100 - F.cushPctSum()) * 10) / 10)).replace('.', ',') }; R_(); },
    fcedit: (el) => { const x = F.cushComps().find((y) => y.k.id === el.dataset.id); if (!x) return; U.cush.dlg = { t: 'edit', kid: x.k.id, amt: String(x.a.val).replace('.', ','), pct: String(x.k.pct).replace('.', ',') }; R_(); },
    fcpick: (el) => { U.cush.dlg.aid = el.dataset.v; R_(); },
    fcclose: () => { U.cush.dlg = null; R_(); },
    fcgoalsave: () => { const D = U.cush.dlg, m = F.parseAmt(D.m), n = parseInt(D.n, 10); if (!(m > 0) || !(n >= 1 && n <= 120)) return; F.setCushGoal(m, n); U.cush.dlg = null; R_(); },
    fcaddsave: () => {
      const D = U.cush.dlg, pc = cnum(D.pct);
      if (pc === null || !(pc > 0 && pc <= 100)) return;
      if (D.t === 'new') { const am = cnum(D.amt); if (!String(D.name || '').trim() || am === null) return; F.cushAddNew(D.name, am, pc); }
      else { if (!D.aid) return; F.cushLink(D.aid, pc); }
      U.cush.dlg = null; R_();
    },
    fceditsave: () => { const D = U.cush.dlg, am = cnum(D.amt), pc = cnum(D.pct); if (am === null || pc === null || !(pc > 0 && pc <= 100)) return; F.cushUpdate(D.kid, am, pc); U.cush.dlg = null; R_(); },
    fcremove: () => { F.cushRemove(U.cush.dlg.kid); U.cush.dlg = null; R_(); },
    // Wynik finansowy
    frperiod: (el) => { U.res.period = el.dataset.v; U.cal = null; R_(); },
    frnav: (el) => { const R = U.res, d = +el.dataset.d; if (R.period === 'month') R.mk = addMonths(R.mk, d); else R.yr += d; R_(); },
    frinc: () => { U.res.incOpen = !U.res.incOpen; R_(); },
    fraddopen: () => { U.res.add = { cat: null, desc: '', amt: '', err: false }; U.res.msg = ''; R_(); },
    fraddclose: () => { U.res.add = null; R_(); },
    fredit: (el) => { const e = F.incomes().find((x) => x.id === el.dataset.id); if (!e) return; U.res.add = { id: e.id, cat: e.cat, desc: e.desc || '', amt: e.amt.toFixed(2).replace('.', ','), date: e.date, od: e.date, err: false }; U.res.msg = ''; R_(); },
    frdate: () => { const ad = U.res.add; A.datePick({ value: ad.date, min: MIN_DATE, max: today(), onPick: (k) => { ad.date = k; ad.dateErr = false; } }); },
    fraddcat: (el) => { U.res.add.cat = el.dataset.v; U.res.add.err = false; R_(); },
    fraddsave: (el) => {
      const ad = U.res.add, amt = F.parseAmt(ad.amt);
      if (!(amt > 0) || !ad.cat) { ad.err = true; ad.dateErr = false; R_(); return; }
      const dt = ad.date || today();   // v74 (Z4): data od 01.01.2000 do dziś; niezmieniona data starego wpisu zostaje przyjęta
      if (!(dt <= today() && (dt >= MIN_DATE || (ad.id && dt === ad.od)))) { ad.err = true; ad.dateErr = true; R_(); return; }
      const x = ad.id ? F.updateIncome(ad.id, { date: ad.date, cat: ad.cat, desc: ad.desc, amt }) : F.addIncome({ date: ad.date || today(), cat: ad.cat, desc: ad.desc, amt });
      U.res.add = null; U.res.undo = null; U.res.incOpen = true;
      if (x) U.res.msg = (ad.id ? 'Zapisano zmiany przychodu: ' : 'Dodano przychód: ') + (x.desc || F.icatOf(x.cat).name) + ' (' + F.money(x.amt) + ').'; R_();
    },
    // Usunięcie przychodu z „Cofnij” (decyzja właściciela – jak przy wydatkach).
    frdel: (el) => { const e = F.removeIncome(el.dataset.id); if (e) { U.res.undo = e; U.res.msg = 'Usunięto: ' + (e.desc || F.icatOf(e.cat).name) + ' (' + F.money(e.amt) + ').'; } R_(); },
    // Cele (v19)
    fgnew: () => { U.goals.dlg = { id: null, name: '', target: '', saved: '', aid: null, confirm: false }; R_(); },
    fgedit: (el) => { const g = F.goals().find((x) => x.id === el.dataset.id); if (g) U.goals.dlg = { id: g.id, name: g.name, target: String(g.target).replace('.', ','), saved: String(g.saved).replace('.', ','), aid: g.asset ? g.asset.id : null, confirm: false }; R_(); },
    // v44: wybór aktywa wypełnia kwotę wartością aktywa
    fglink: (el) => { const D = U.goals.dlg; if (!D) return; const a = el.dataset.aid ? F.items().find((i) => i.id === el.dataset.aid) : null; D.aid = a ? a.id : null; if (a) D.saved = String(a.val).replace('.', ','); R_(); },
    fgclose: () => { U.goals.dlg = null; R_(); },
    fgsave: () => { const D = U.goals.dlg, c = goalCheck(D); if (!c.ok) return; F.goalSave({ id: D.id, name: D.name, target: c.t, saved: c.s, aid: D.aid || null }); U.goals.dlg = null; R_(); },
    fgdelask: () => { U.goals.dlg.confirm = true; R_(); },
    fgdelno: () => { U.goals.dlg.confirm = false; R_(); },
    fgdelyes: () => { F.goalRemove(U.goals.dlg.id); U.goals.dlg = null; R_(); },
    // Inwestycje (v19)
    // v37: widoki Inwestycji, Historia wpłat, ROI
    fvtab: (el) => { U.inv.tab = el.dataset.v; U.inv.rd = null; R_(); },
    fvhmode: (el) => { U.inv.hmode = el.dataset.v; R_(); },
    fvhnav: (el) => {
      const V = U.inv, d = +el.dataset.d, T = today();
      if (V.hmode === 'm') { const n = addMonths(V.hym, d); if (n <= ym(T)) V.hym = n; } else { const n = V.hfy + d; if (n <= +T.slice(0, 4)) V.hfy = n; }
      R_();
    },
    fvhfrom: () => { const V = U.inv; A.datePick({ value: V.hfrom, min: MIN_DATE, max: today(), onPick: (k) => { V.hfrom = k; } }); },
    fvrdnew: () => { U.inv.rd = { t: 'new', id: null, aid: null, goals: [], val: '' }; R_(); },
    fvrdedit: (el) => { const x = F.retComps().find((c) => c.l.id === el.dataset.id); if (!x) return; U.inv.rd = { t: 'edit', id: x.l.id, aid: x.l.aid, goals: x.l.goals.slice(), val: String(x.a.val).replace('.', ',') }; R_(); },
    fvrdclose: () => { U.inv.rd = null; R_(); },
    fvrdasset: (el) => { U.inv.rd.aid = el.dataset.id; R_(); },
    fvrdgoal: (el) => { const rd = U.inv.rd, k = el.dataset.k; rd.goals = rd.goals.indexOf(k) >= 0 ? rd.goals.filter((x) => x !== k) : rd.goals.concat([k]); R_(); },
    fvrdsave: () => {
      const rd = U.inv.rd, a = F.items().find((i) => i.id === rd.aid && i.type === 'a'), nv = parseVal(rd.val);
      if (!a || !rd.goals.length || (rd.t !== 'new' && !(nv !== null && nv >= 0))) return;
      F.retSave({ id: rd.id, aid: rd.aid, goals: rd.goals });
      if (rd.t !== 'new' && F.r2(nv) !== a.val) F.updateItem(a.id, nv);   // zapis w Majątku: „Aktualizacja: … (a → b)” i punkt wykresu
      U.inv.rd = null; R_();
    },
    fvrddel: () => { F.retRemove(U.inv.rd.id); U.inv.rd = null; R_(); },
    fvdate: () => { const D = U.inv.dlg; A.datePick({ value: D.d, min: MIN_DATE, max: today(), onPick: (k) => { D.d = k; } }); },
    fvfrom: () => { const V = U.inv; A.datePick({ value: V.from, min: MIN_DATE, max: today(), onPick: (k) => { V.from = k; } }); },
    fvmode: (el) => { U.inv.mode = el.dataset.v; U.cal = null; R_(); },
    fvnav: (el) => { const V = U.inv, n = V.yr + +el.dataset.d; if (n <= +today().slice(0, 4)) V.yr = n; R_(); },
    fvnew: () => { U.inv.dlg = { id: null, amt: '', goal: '', d: today(), confirm: false, dd: false, custom: '' }; U.cal = null; R_(); },
    fvedit: (el) => { const e = F.invs().find((x) => x.id === el.dataset.id); if (e) U.inv.dlg = { id: e.id, amt: String(e.amt).replace('.', ','), goal: e.goal, d: e.d, confirm: false, dd: false, custom: '' }; U.cal = null; R_(); },
    fvclose: () => { U.inv.dlg = null; U.cal = null; R_(); },
    fvdd: () => { U.inv.dlg.dd = !U.inv.dlg.dd; R_(); },
    fvpick: (el) => { Object.assign(U.inv.dlg, { goal: el.dataset.v, dd: false }); R_(); },
    fvgdel: (el) => { const D = U.inv.dlg; F.invGoalRemove(el.dataset.v); if (F.gkey(D.goal) === F.gkey(el.dataset.v) && !F.invGoalOpts().some((o) => o.k === F.gkey(D.goal))) D.goal = ''; R_(); },
    fvgadd: () => { const D = U.inv.dlg, nm = F.invGoalAdd(D.custom); if (!nm) return; Object.assign(D, { goal: nm, dd: false, custom: '' }); R_(); },
    fvsave: () => { const D = U.inv.dlg, c = invCheck(D); if (!c.ok) return; F.invSave({ id: D.id, amt: c.a, goal: D.goal, d: D.d }); U.inv.dlg = null; U.cal = null; R_(); },
    fvdelask: () => { U.inv.dlg.confirm = true; R_(); },
    fvdelno: () => { U.inv.dlg.confirm = false; R_(); },
    fvdelyes: () => { F.invRemove(U.inv.dlg.id); U.inv.dlg = null; R_(); },
    frundo: () => { if (U.res.undo) { F.restoreIncome(U.res.undo); U.res.undo = null; U.res.msg = 'Przywrócono przychód.'; } R_(); }
  };

  const cnum = (t) => F.parseStrict(t);   // v68 (N8): ścisły zapis kwot

  // ---------- Komunikaty o zapisie kwot (v68, N8) ----------
  // Zły zapis kwoty nie jest cicho przeliczany: pole dostaje bursztynową ramkę, pod nim pojawia się komunikat z nazwą pola, a zapis jest zablokowany.
  const FMT_HINT = 'wpisz np. 1234, 1234,5 albo 1234,56.';
  const FMT = {
    'fin-amt': ['Kwota wydatku'], 'fin-iamt': ['Kwota przychodu'], 'fin-cm': ['Kwota miesięczna'], 'fin-camt': ['Kwota składnika'], 'fin-eamt': ['Kwota składnika'],
    'fin-cpct': ['Udział (%)', 'wpisz np. 50 albo 33,5.'], 'fin-wval': ['Wartość pozycji'], 'fin-wedit': ['Nowa wartość'],
    'fin-gtarget': ['Kwota docelowa'], 'fin-gsaved': ['Odłożono'], 'fin-vamt': ['Kwota inwestycji'], 'fin-rdval': ['Wartość aktywa']
  };
  const fmtText = (key) => FMT[key][0] + ': ' + (FMT[key][1] || FMT_HINT);
  const fmtBad = (key, v) => !!FMT[key] && !F.blank(v) && F.parseStrict(v) === null;
  const fmtMsg = (key, v) => (fmtBad(key, v) ? `<div class="fmtmsg" role="alert" data-fmtfor="${key}">${esc(fmtText(key))}</div>` : '');
  const fmtCls = (key, v) => (fmtBad(key, v) ? ' fmtbad' : '');
  // Odświeżenie ramek i komunikatów podczas pisania (bez przerysowania ekranu)
  function fmtSweep() {
    Object.keys(FMT).forEach((key) => {
      document.querySelectorAll('input[data-in="' + key + '"]').forEach((el) => {
        const bad = fmtBad(key, el.value), host = el.parentElement;
        el.classList.toggle('fmtbad', bad);
        let m = document.querySelector('.fmtmsg[data-fmtfor="' + key + '"]');
        if (bad && !m) {
          m = document.createElement('div'); m.className = 'fmtmsg'; m.setAttribute('role', 'alert'); m.dataset.fmtfor = key;
          if (host.tagName === 'LABEL') host.appendChild(m); else host.after(m);
        }
        if (m) { if (bad) m.textContent = fmtText(key); else m.remove(); }
      });
    });
  }

  // ---------- Pola tekstowe ----------
  const amtClean = (v, n) => v.replace(/[^\d,.]/g, '').slice(0, n);
  function onInput(el, k) {
    const v = el.value;
    if (k === 'fin-desc') U.add.draft.desc = v;
    else if (k === 'fin-amt') { el.value = amtClean(v, 9); U.add.draft.amt = el.value; }
    else if (k === 'fin-cat') { U.cats.name = v.slice(0, 24); U.cats.err = ''; }
    else if (k === 'fin-catq') { U.add.q = v.slice(0, 24); filterCats(); return; }
    else if (k === 'fin-cm') { el.value = amtClean(v, 12); U.cush.dlg.m = el.value; }
    else if (k === 'fin-cn') { el.value = v.replace(/\D/g, '').slice(0, 3); U.cush.dlg.n = el.value; }
    else if (k === 'fin-cpct') { el.value = amtClean(v, 5); U.cush.dlg.pct = el.value; }
    else if (k === 'fin-camt') { el.value = amtClean(v, 12); U.cush.dlg.amt = el.value; }
    else if (k === 'fin-cname') U.cush.dlg.name = v;
    else if (k === 'fin-eamt') { el.value = amtClean(v, 12); U.emer.dlg.amt = el.value; }
    else if (k === 'fin-ename') U.emer.dlg.name = v;
    else if (k === 'fin-wedit') { el.value = amtClean(v, 12); U.worth.edit.val = el.value; }
    else if (k === 'fin-wname') U.worth.add.name = v;
    else if (k === 'fin-wrename') U.worth.edit.name = v;
    else if (k === 'fin-wval') { el.value = amtClean(v, 12); U.worth.add.val = el.value; }
    else if (k === 'fin-gname') U.goals.dlg.name = v.slice(0, 40);
    else if (k === 'fin-gtarget') { el.value = amtClean(v, 12); U.goals.dlg.target = el.value; }
    else if (k === 'fin-gsaved') { el.value = amtClean(v, 12); U.goals.dlg.saved = el.value; }
    else if (k === 'fin-rdval') { el.value = amtClean(v, 12); U.inv.rd.val = el.value; fmtSweep(); const c = rdCalc(), h = document.querySelector('[data-rdhint]'), b = document.querySelector('[data-a=fvrdsave]'); if (h) h.textContent = c.hint; if (b) b.classList.toggle('dim', !c.ok); return; }
    else if (k === 'fin-vamt') { el.value = amtClean(v, 12); U.inv.dlg.amt = el.value; }
    else if (k === 'fin-vcustom') { U.inv.dlg.custom = v.slice(0, 30); const b = document.querySelector('[data-a=fvgadd]'); if (b) b.classList.toggle('off', !v.trim()); return; }
    else if (k === 'fin-planq') { U.plan.q = v.slice(0, 24); planFilter(); return; }
    else if (k === 'fin-plan') { el.value = v.replace(/[^\d,.\s]/g, '').slice(0, 12); el.classList.toggle('fmtbad', !F.blank(el.value) && F.parseStrict(el.value) === null); if (U.plan.msg) { U.plan.msg = ''; U.plan.err = false; planToastOff(); } return; }
    else if (k === 'fin-idesc') U.res.add.desc = v;
    else if (k === 'fin-iamt') { el.value = amtClean(v, 10); U.res.add.amt = el.value; }
    live();
  }
  // Podczas pisania odświeżamy tylko stan przycisków i podgląd – bez przerysowania ekranu,
  // żeby dotknięcie przycisku zaraz po wpisaniu kwoty nie „przepadło”.
  // Wyszukiwarka kategorii: filtrowanie listy bez przerysowania (pole zachowuje fokus i klawiaturę).
  function filterCats() {
    const q = window.FinImport.norm(U.add.q || '');
    let n = 0;
    document.querySelectorAll('.fddopt').forEach((b) => { const ok = !q || window.FinImport.norm(b.textContent).indexOf(q) >= 0; b.hidden = !ok; if (ok) n++; });
    let e = document.querySelector('.fddlist .fnone');
    if (!n && !e) { e = document.createElement('div'); e.className = 'para fnone u-p12-10'; e.textContent = 'Brak pasujących kategorii.'; const l = document.querySelector('.fddlist'); if (l) l.appendChild(e); }
    if (n && e) e.remove();
  }
  function live() {
    const q = (sel) => document.querySelector(sel);
    fmtSweep();
    if (U.cush.dlg) {   // Poduszka: stan przycisku i podgląd celu
      const D = U.cush.dlg, b = q('.modal .primary');
      if (D.t === 'goal') { const m = cnum(D.m), n = parseInt(D.n, 10), ok = m > 0 && n >= 1 && n <= 120; if (b) b.classList.toggle('dim', !ok); const pv = q('[data-cpv]'); if (pv) pv.textContent = ok ? 'Kwota docelowa: ' + F.money(F.r2(m * n)) : (fmtBad('fin-cm', D.m) ? '' : 'Podaj kwotę miesięczną i liczbę miesięcy (1–120).'); }
      else { const pv = cushPrev(D); if (b) b.classList.toggle('dim', !pv.ok); const pe = q('[data-cpv]'); if (pe) pe.textContent = pv.text; }   // v74 (Z3)
    }
    if (U.emer.dlg) { const pv = emerPrev(U.emer.dlg), b = q('.modal .primary'), pe = q('[data-epv]'); if (b) b.classList.toggle('dim', !pv.ok); if (pe) pe.textContent = pv.text; }   // v93
    if (U.goals.dlg) { const c = goalCheck(U.goals.dlg), b = q('[data-a=fgsave]'), pv = q('[data-gpv]'); if (b) b.classList.toggle('dim', !c.ok); if (pv) { pv.textContent = c.msg; pv.style.color = c.ok ? 'var(--text-2)' : '#F2D9A0'; } }
    if (U.inv.dlg) { const c = invCheck(U.inv.dlg), b = q('[data-a=fvsave]'), pv = q('[data-vpv]'); if (b) b.classList.toggle('dim', !c.ok); if (pv) pv.textContent = c.msg; }
    if (U.add) { if (window.PayFrom) window.PayFrom.live('fadd'); else addBtns(); }
    if (U.res.add) { const b = q('[data-a=fraddsave]'); if (b) b.classList.toggle('dim', !(F.parseAmt(U.res.add.amt) > 0 && !!U.res.add.cat)); }
    const W = U.worth;
    if (W.add) { const b = q('[data-a=fwaddsave]'); if (b) b.disabled = !(String(W.add.name).trim() && parseVal(W.add.val) !== null); }
    if (W.edit) {
      const its = F.items(), ed = its.find((i) => i.id === W.edit.id); if (!ed) return;
      const nv = parseVal(W.edit.val), b = q('[data-a=fweditsave]'), pv = q('[data-pv]'), one = owed(ed.id)[0];
      if (b) b.disabled = !canEdit(ed, one, nv, W.edit.name);
      if (pv) pv.innerHTML = pvHtml(editPreview(its, ed, one, nv, W.edit.val));
    }
  }
  function onChange(el, k) {
    if (k === 'fin-plan') {   // zapis planu po zatwierdzeniu pola (jak w makiecie)
      const t = String(el.value).trim(), v = t === '' ? 0 : cnum(t), P = U.plan;
      if (v === null) { P.msg = 'Plan kategorii „' + String(el.getAttribute('aria-label') || '').replace(/^Plan: /, '') + '”: ' + FMT_HINT; P.err = true; planRefresh(el); return; }
      F.planSet(P.scope === 'year' ? String(P.y) : P.ym, el.dataset.cat, v); P.msg = ''; P.err = false; planRefresh(el); return;
    }
  }
  function onKey(e) {
    if (e.key !== 'Enter') return false;
    const k = e.target.dataset.key;
    if (k === 'fin-cat') { actions.fcatadd(); return true; }
    return false;
  }
  function onEscape() {
    if (U.cal) { U.cal = null; return true; }
    if (U.cats) { U.cats = null; return true; }
    if (U.cush.dlg) { U.cush.dlg = null; return true; }
    if (U.emer.dlg) { U.emer.dlg = null; return true; }
    if (U.goals.dlg) { U.goals.dlg = null; return true; }
    if (U.inv.rd) { U.inv.rd = null; return true; }
    if (U.inv.dlg) { if (U.inv.dlg.dd) U.inv.dlg.dd = false; else U.inv.dlg = null; return true; }
    if (U.add) { U.add = null; return true; }
    if (U.worth.edit || U.worth.add) { U.worth.edit = null; U.worth.add = null; return true; }
    if (U.res.add) { U.res.add = null; return true; }
    return false;
  }
  let addNext = false;   // v57 (R18): skrót „Dodaj wydatek” – okno otwiera się po wejściu na Wydatki
  function openAdd() { addNext = true; if (A.route().name === 'fin' && A.route().arg === 'exp') { addNext = false; actions.faddopen({ dataset: { from: 'exp' } }); } else A.go('#/fin/exp'); }
  function onRoute(r) {
    const wantAdd = addNext && r.name === 'fin' && r.arg === 'exp'; addNext = false;
    U.add = null; U.cats = null; U.cal = null; U.home.msg = '';
    U.exp.msg = ''; U.exp.undo = null; U.res.msg = ''; U.res.undo = null; U.res.add = null;
    U.worth.edit = null; U.worth.add = null; U.worth.sel = null; U.cush.dlg = null; U.emer.dlg = null; U.goals.dlg = null; U.inv.dlg = null; U.inv.rd = null;
    if (r.name === 'fin' && r.arg === 'inv') invInit();
    if (r.name === 'fin' && r.arg === 'plan') { U.plan.scope = 'month'; planInit(); }
    if (r.name === 'fin' && r.arg === 'exp') U.exp.tab = r.arg2 === 'cat' ? 'cat' : 'list';
    if (wantAdd) U.add = { draft: newDraft(), drafts: [], err: false, from: 'exp' };
  }

  function view(r) {
    switch (r.arg) {
      case 'worth': return viewWorth();
      case 'exp': return viewExpenses();
      case 'result': return viewResult();
      case 'cush': return viewCushion();
      case 'ret': return viewEmerytura();
      case 'goals': return viewGoals();
      case 'inv': return viewInvest();
      case 'plan': return viewPlan();
      default: return viewHome();
    }
  }
  const navKey = (r) => (['worth', 'exp', 'plan', 'result', 'cush', 'goals', 'inv', 'ret'].indexOf(r.arg) >= 0 ? r.arg : 'home');

  window.FinUI = {
    init(app) { A = app; I = app.I; esc = app.esc; Object.assign(app.actions, actions); if (window.PayFrom) window.PayFrom.reg('fadd', { st: () => U.add && U.add.draft, amt: () => (U.add ? F.parseAmt(U.add.draft.amt) : 0), after: () => { if (U.add) addBtns(); } }); },
    view, navKey, onInput, onChange, onKey, onEscape, onRoute, planMove, worthMove, openAdd,
    catsOpen: () => !!U.cats, catsHtml: () => (U.cats ? catsOverlay() : ''),   // v65 (N1): okno kategorii także w oknach wydatku Rozliczeń
    resMonth(m) { U.res.period = 'month'; U.res.mk = m; },   // v47: kafelek „Wynik finansowy” w Podsumowaniu miesiąca
  };
})();
