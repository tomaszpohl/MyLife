/* MyLife – ekran „Dziś” (v43, makieta v204 – Today). Trasa #/today, karta „Dziś” na ekranie głównym.
   Sekcje w kolorach modułów: Zadania (Plan dnia), Nawyki (v72, N24), Posiłki (Dieta · Dziennik + Bilans dnia), Aktywności (Trening),
   Wydatki (Finanse). Dane czytane na żywo z modułów; wiersze są tylko przejściami – zmiany robi się w module. */
(function () {
  'use strict';
  const C = window.Core;
  let A, esc;
  const ic = (w, sw, body) => `<svg width="${w}" height="${w}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${body}</svg>`;
  const P = {
    sun: '<circle cx="12" cy="12" r="4"></circle><path d="M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6l1.4 1.4M17 17l1.4 1.4M5.6 18.4 7 17M17 7l1.4-1.4"></path>',
    plan: '<rect x="3.5" y="5" width="17" height="15" rx="3"></rect><path d="M8 3v4M16 3v4M3.5 10h17"></path><path d="m9 15 2 2 4-4"></path>',
    apple: '<path d="M12 7c-1-2-3-3-5-2.5C4.5 5.2 3.5 8 4 11c.6 4 3.2 8 5.5 8 1 0 1.7-.5 2.5-.5s1.5.5 2.5.5c2.3 0 4.9-4 5.5-8 .5-3-.5-5.8-3-6.5C15 4 13 5 12 7Z"></path><path d="M12 7c0-1.5.7-3 2-4"></path>',
    dumb: '<path d="M6.5 6.5v11M17.5 6.5v11M3.5 9v6M20.5 9v6M6.5 12h11"></path>',
    wallet: '<path d="M4 7.5A2.5 2.5 0 0 1 6.5 5H18a2 2 0 0 1 2 2v2"></path><path d="M4 7.5V17a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-6a2 2 0 0 0-2-2H6.5A2.5 2.5 0 0 1 4 7.5Z"></path><circle cx="16" cy="14" r="1"></circle>'
  };
  const CHEV = ic(18, 2, '<path d="m9 6 6 6-6 6"></path>');
  const CHECK = ic(13, 3, '<path d="m5 12 5 5 9-10"></path>');
  const CHECKL = ic(22, 2.6, '<path d="M5 12.5l4.5 4.5L19 7.5"></path>');
  const XL = ic(20, 2.6, '<path d="M6 6l12 12M18 6 6 18"></path>');
  const MAX_T = 5;

  // Wiersz z kółkiem stanu (zadania, posiłki, aktywności) albo bez (wydatki); każdy jest przejściem do modułu.
  const row = (o) => `<button class="tdrow${o.done ? ' done' : ''}" data-a="${o.act}"${o.k ? ` data-k="${esc(o.k)}"` : ''} aria-label="${esc(o.aria)}">
      ${o.dot ? `<span class="tddot" style="${o.done ? '' : 'border-color:' + o.dot}">${o.done ? CHECK : ''}</span>` : ''}
      <span class="tdtxt"><span class="t">${esc(o.title)}</span>${o.sub ? `<span class="s">${esc(o.sub)}</span>` : ''}</span>
      ${o.right ? `<span class="tdright${o.strong ? ' strong' : ''}">${esc(o.right)}</span>` : ''}
      <span class="tdchev">${CHEV}</span></button>`;
  const head = (act, color, icon, label, count) => `<button class="tdhead" data-a="${act}" aria-label="${esc('Otwórz moduł: ' + label)}">
      <span style="color:${color};display:flex">${ic(20, 1.8, icon)}</span><span class="eyebrow">${esc(label)}</span><span class="tdcount">${esc(count)}</span><span style="color:${color};display:flex">${CHEV}</span></button>`;
  const empty = (t) => `<div class="tdempty">${esc(t)}</div>`;

  function tasksSection(T) {
    const list = C.forDay(T), done = list.filter((x) => x.done).length;   // forDay: niewykonane, potem wykonane
    const rows = list.slice(0, MAX_T).map((x) => {
      const t = x.task, sc = C.subCount(t, T), parts = [];
      if (t.time) parts.push(t.time);
      if (t.g && t.g.src === 'g') parts.push('z kalendarza');
      const tp = t.tplan && window.Train && window.Train.plan(t.tplan);   // v49: zaplanowany trening – wiersz otwiera plan treningu
      if (tp) parts.push('Plan treningu · zaplanowany trening');
      else if (t.debt) parts.push('Rozliczenia · zwrot');   // v50 (makieta v232–v233)
      if (sc.total) parts.push('Podzadania: ' + sc.done + ' z ' + sc.total);
      else if (C.isRecurring(t) && !(t.g && t.g.src === 'g')) parts.push(C.repeatLabel(t));
      // v47 (makieta v220): kółko przed zadaniem odhacza je (te same dane co Plan dnia); zadania o zwrocie potwierdza się w Planie dnia
      const debt = !!(t.debt && window.Settle && window.Settle.debtById && window.Settle.debtById(t.debt));
      const lbl = debt ? 'Zadanie o zwrocie – potwierdź w planie dnia: ' + t.title : (x.done ? 'Odznacz zadanie: ' : 'Oznacz jako zrobione: ') + t.title;
      return `<div class="tdrow tdrowx${x.done ? ' done' : ''}"><button class="tdchk${debt ? ' lock' : ''}" data-a="tdtask" data-id="${esc(t.id)}" data-k="${esc(x.k)}" aria-pressed="${x.done}"${debt ? ' aria-disabled="true"' : ''} aria-label="${esc(lbl)}"><span class="tddot" style="${x.done ? '' : 'border-color:var(--accent)'}">${x.done ? CHECK : ''}</span></button>
        <button class="tdlink" data-a="${tp ? 'tdtplan' : 'tdplan'}"${tp ? ` data-id="${tp.id}"` : ''} aria-label="${esc((x.done ? 'Zrobione: ' : 'Do zrobienia: ') + t.title + (tp ? '. Otwórz plan treningu' : '. Otwórz plan dnia'))}"><span class="tdtxt"><span class="t">${esc(t.title)}</span>${parts.length ? `<span class="s">${esc(parts.join(' · '))}</span>` : ''}</span><span class="tdchev">${CHEV}</span></button></div>`;
    }).join('');
    const more = list.length - MAX_T;
    return `<section class="tdsec" style="border-color:var(--accent-line, #3A6AA6)">
        ${head('tdplan', 'var(--accent)', P.plan, 'Zadania', 'Zrobione ' + done + ' z ' + list.length)}
        ${list.length ? rows : empty('Brak zadań na dziś.')}
        ${more > 0 ? `<button class="tdmore" data-a="tdplan"><span>${esc('Jeszcze ' + more + ' ' + C.plural(more, 'zadanie', 'zadania', 'zadań') + ' w planie dnia')}</span>${CHEV}</button>` : ''}
      </section>`;
  }

  // v72 (N24): nawyki na dziś (własne i z aktywności) – pole odhacza od razu w Nawykach, reszta wiersza otwiera moduł
  function habitsSection(T) {
    const H = window.Habits, UI = window.HabitsUI; if (!H || !UI) return '';
    const list = H.forDay(T), done = list.filter((h) => H.isDone(h, T)).length;
    const rows = list.map((h) => {
      const dn = H.isDone(h, T), st = H.streak(h);
      const sub = (h.goal ? H.qtyText(h, T) + ' · ' : '') + (st > 0 ? 'Seria: ' + st + ' ' + C.plural(st, 'dzień', 'dni', 'dni') : 'Bez serii');
      return `<div class="tdrow tdrowx tdhab${dn ? ' done' : ''}"><button class="tdchk" role="checkbox" aria-checked="${dn}" data-a="tdhabtog" data-id="${h.id}" aria-label="${esc((dn ? 'Odznacz nawyk: ' : 'Oznacz jako zrobiony: ') + h.name)}"><span class="tdbox" style="border-color:${h.color};background:${dn ? h.color : 'transparent'}">${dn ? CHECK : ''}</span></button>
        <button class="tdlink" data-a="tdhabits" aria-label="${esc((dn ? 'Zrobione: ' : 'Do zrobienia: ') + h.name + '. Otwórz Nawyki')}"><span class="tdtxt"><span class="t">${esc(h.name)}</span>${h.goal ? UI.qtyBar(h, T) : ''}<span class="s">${esc(sub)}</span></span></button>
        ${h.goal ? UI.plusBtn(h, T) : ''}<span class="tdchev" aria-hidden="true">${CHEV}</span></div>`;
    }).join('');
    return `<section class="tdsec tdhabsec" style="border-color:var(--lime-line)">
        ${head('tdhabits', 'var(--lime)', UI.icon, 'Nawyki', 'Zrealizowane ' + done + ' z ' + list.length)}
        ${list.length ? rows : empty('Brak nawyków na dziś. Dodasz je w Nawykach.')}
        ${window.TrainRec ? window.TrainRec.polNote(list.some((h) => h.act && window.TrainRec.polarDone(h.a))) : ''}
      </section>`;
  }

  function mealsSection(T) {
    const D = window.Diet; if (!D) return '';
    const p = D.planFor(T), j = D.jday(T), meals = p ? p.meals.filter((m) => m.dish) : [];
    const b = D.balance(T), nE = meals.filter((m) => j.meals[m.slot] === 'eaten').length, nS = meals.filter((m) => j.meals[m.slot] === 'skipped').length;
    // v47 (makieta v220): przyciski ✓ (zjedzone) i ✕ (pominięte) jak w Dzienniku – zapis w Dzienniku diety; ponowne dotknięcie zdejmuje oznaczenie
    const rows = meals.map((m) => {
      const st = j.meals[m.slot], done = st === 'eaten';
      return `<div class="tdrow tdrowx tdmeal${done ? ' done' : ''}"><button class="tdlink" data-a="tdrec" data-slot="${esc(m.slot)}" aria-label="${esc('Pokaż przepis: ' + m.slot + ', ' + m.dish.name)}"><span class="tdtxt"><span class="t">${esc(m.dish.name)}</span><span class="s">${esc(m.slot + ' · ' + Math.round(m.dish.kcal || 0) + ' kcal')}</span></span></button>
        <button class="jbtn eat${done ? ' on' : ''}" data-a="tdmeal" data-slot="${esc(m.slot)}" data-v="eaten" aria-pressed="${done}" aria-label="${esc(m.slot + ': zjedzone')}">${CHECKL}</button>
        <button class="jbtn skip${st === 'skipped' ? ' on' : ''}" data-a="tdmeal" data-slot="${esc(m.slot)}" data-v="skipped" aria-pressed="${st === 'skipped'}" aria-label="${esc(m.slot + ': pominięte')}">${XL}</button></div>`;
    }).join('');
    return `<section class="tdsec" style="border-color:#6A3A2C">
        ${head('tddiet', 'var(--coral)', P.apple, 'Posiłki', 'Zjedzone ' + nE + ' z ' + meals.length + (nS ? ' · pominięte ' + nS : '') + ' · ' + (b.eat + (b.out || 0)) + ' kcal')}
        ${meals.length ? rows : empty('Brak jadłospisu na dziś.')}
      </section>`;
  }

  function actsSection(T) {
    const R = window.TrainRec; if (!R) return '';
    const list = R.forDay(T), done = list.filter((x) => x.done).length;
    const rows = list.map((x) => row({
      act: 'tdacts', dot: 'var(--violet)', done: x.done, title: x.a.name,   // v53: bez „(+N zaległe)” – termin zrealizowany albo porzucony
      sub: R.syncOf(x.a) ? 'Cykliczna · uzupełni się z Polar' : 'Cykliczna · do zaliczenia w Treningu',
      right: x.a.dur ? x.a.dur + ' min' : '', aria: (x.done ? 'Zrobione: ' : 'Do zrobienia: ') + x.a.name + (x.a.dur ? ', ' + x.a.dur + ' minut' : '') + '. Otwórz aktywności'
    })).join('');
    return `<section class="tdsec" style="border-color:var(--violet-line)">
        ${head('tdtrain', 'var(--violet)', P.dumb, 'Aktywności', 'Zrobione ' + done + ' z ' + list.length)}
        ${list.length ? rows : empty('Brak aktywności na dziś. Możesz dodać aktywność w Treningu.')}
        ${R.polNote(list.some((x) => x.done && R.polarDone(x.a, T, T)))}
      </section>`;
  }

  function expSection(T) {
    const F = window.Fin; if (!F) return '';
    const list = F.expIn(T, T), sum = F.sum(list);
    const rows = list.map((e) => row({ act: 'tdexp', title: e.desc || F.catOf(e.cat).name, sub: F.catOf(e.cat).name, right: F.money(e.amt), strong: true, aria: 'Wydatek: ' + (e.desc || F.catOf(e.cat).name) + ', ' + F.money(e.amt) + '. Otwórz wydatki' })).join('');
    return `<section class="tdsec" style="border-color:#5A4A1F">
        ${head('tdexp', 'var(--gold)', P.wallet, 'Wydatki', F.money(sum))}
        ${list.length ? rows : empty('Brak wydatków dziś. Dodasz je w Finansach.')}
      </section>`;
  }

  // v56 (R16f, makieta Today): Cele – do 3 aktywnych celów z postępem i tempem; wiersz otwiera cel
  function goalsSection() {
    const G = window.Goals; if (!G) return '';
    G.refresh();
    const a = G.byStatus('active');
    const rows = a.slice(0, 3).map((g) => {
      const t = G.tempo(g), nx = G.nextMs(g), p = G.pct(G.gP(g));
      return `<button class="tdrow tdgoal" data-a="tdgoal" data-id="${g.id}" aria-label="${esc('Otwórz cel: ' + g.name)}">
          <span aria-hidden="true" class="gdot" style="background:${g.color};margin-top:0"></span>
          <span style="flex:1;min-width:0;display:flex;flex-direction:column;gap:5px"><span style="font-size:14px;line-height:1.3">${esc(g.name)}</span><span class="gbar" style="height:5px" aria-hidden="true"><span style="width:${p}%;background:${g.color}"></span></span><span style="font-size:12px;color:${t.c}">${esc(t.t + (nx && nx.due ? ' · następny: ' + nx.name + ', ' + C.dmy(nx.due).slice(0, 5) : ''))}</span></span>
          <span style="flex:none;font-family:var(--display);font-size:16px;font-weight:700;color:${g.color}">${p}%</span></button>`;
    }).join('');
    return `<section class="tdsec" style="border-color:var(--teal-line)">
        ${head('tdgoals', 'var(--teal)', '<circle cx="12" cy="12" r="9"></circle><circle cx="12" cy="12" r="5"></circle><circle cx="12" cy="12" r="1.2"></circle>', 'Cele', a.length + ' z 5 aktywnych')}
        ${a.length ? rows : empty('Brak aktywnych celów. Dodaj pierwszy w module Cele.')}
      </section>`;
  }

  function view() {
    const T = C.todayKey(), d = C.parse(T);
    return `<main class="screen" style="position:relative"><div class="topbar">${A.navBtns()}
        <div style="display:flex;flex-direction:column;gap:1px"><h1>Dziś</h1><div style="font-size:12px;color:var(--muted)">${esc(C.DAY_NAME[d.getDay()] + ', ' + C.dmy(T))}</div></div>${A.gearLink('margin-left:auto')}</div>
      <div class="dscroll tdscroll" data-scroll="today">
        ${tasksSection(T)}${habitsSection(T)}${mealsSection(T)}${actsSection(T)}${expSection(T)}${goalsSection()}
        <div class="tdfoot">Zadania, posiłki i nawyki odhaczysz tutaj. Dotknięcie wiersza otwiera moduł.</div>
      </div>${window.HabitsUI ? window.HabitsUI.qtySheet() : ''}</main>`;
  }
  // Karta „Dziś” na ekranie głównym (nad „Moduły”)
  const homeCard = () => `<a class="module tdcard" href="#/today">
      <div class="ico" style="background:#1A232F;color:var(--text)">${ic(26, 1.8, P.sun)}</div>
      <div class="txt"><div class="name">Dziś</div><div class="desc">Zadania, posiłki, aktywności i wydatki na dziś</div></div>
      <div style="color:var(--text);flex:none;display:flex">${ic(22, 2, '<path d="m9 6 6 6-6 6"></path>')}</div></a>`;

  const actions = {
    tdtask: (el) => { if (el.getAttribute('aria-disabled') === 'true') return; C.toggleDone(el.dataset.id, el.dataset.k); A.render(); },
    // v51 (makieta v236): posiłek otwiera swój przepis (w Dzienniku diety); „Wróć” z przepisu zostawia w Dzienniku
    tdrec: (el) => { if (window.DietUI && window.DietUI.openRecipe) window.DietUI.openRecipe(C.todayKey(), el.dataset.slot); A.go('#/diet/journal'); },
    tdmeal: (el) => { window.Diet.markMeal(C.todayKey(), el.dataset.slot, el.dataset.v); A.render(); },
    tdhabtog: (el) => { const H = window.Habits, h = H.get(el.dataset.id); if (h) H.toggle(h, C.todayKey()); A.render(); },
    tdhabits: () => A.go('#/habits'),
    tdplan: () => { A.S.sel = C.todayKey(); A.go('#/plan/day'); },
    tdtplan: (el) => A.go('#/train/plan/' + el.dataset.id),
    tddiet: () => { location.hash = '#/diet'; },
    tdacts: () => { location.hash = '#/train/cal'; },   // makieta: wiersz aktywności → „Aktywność fizyczna”
    tdtrain: () => { location.hash = '#/train'; },
    tdgoals: () => A.go('#/goals'),
    tdgoal: (el) => A.go('#/goals/g/' + el.dataset.id),
    tdexp: () => { if (A.actions.fhometoday) A.actions.fhometoday(); else location.hash = '#/fin/exp'; }
  };
  function init(app) { A = app; esc = A.esc; Object.assign(A.actions, actions); }
  window.TodayUI = { init, view, homeCard };
})();
