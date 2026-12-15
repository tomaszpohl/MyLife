/* MyLife – interfejs aplikacji (ekrany z makiety „Planer – makieta”). */
(function () {
  'use strict';
  const C = window.Core;
  const app = document.getElementById('app');
  // Numer wersji widoczny w Ustawieniach (zmieniany razem z VERSION w sw.js).
  const APP_VERSION = 'v81 · 15.12.2026';
  const TITLE_MAX = 30;   // v78 (Planer 3): tytuł zadania w jednej linijce

  // ---------- Ikony (kreskowe SVG z makiety) ----------
  const svg = (w, sw, body, extra) => `<svg width="${w}" height="${w}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"${extra || ''}>${body}</svg>`;
  const I = {
    back: svg(24, 2, '<path d="m15 6-6 6 6 6"></path>'),
    home: svg(22, 1.8, '<path d="M4 11.5 12 5l8 6.5"></path><path d="M6 10v9h12v-9"></path><path d="M10 19v-5h4v5"></path>'),
    prev: svg(22, 2, '<path d="m15 6-6 6 6 6"></path>'),
    next: svg(22, 2, '<path d="m9 6 6 6-6 6"></path>'),
    close: svg(24, 2, '<path d="M6 6l12 12M18 6 6 18"></path>'),
    closeS: svg(18, 2, '<path d="M6 6l12 12M18 6 6 18"></path>'),
    plus: svg(24, 2.5, '<path d="M12 5v14M5 12h14"></path>'),
    plusM: svg(22, 2.5, '<path d="M12 5v14M5 12h14"></path>'),
    plusS: svg(13, 2.4, '<path d="M12 5v14M5 12h14"></path>'),
    minusS: svg(18, 2.5, '<path d="M5 12h14"></path>'),
    plusR: svg(18, 2.5, '<path d="M12 5v14M5 12h14"></path>'),
    check: svg(16, 3, '<path d="m5 12 5 5 9-10"></path>'),
    checkO: svg(18, 2.6, '<path d="m5 12 5 5 9-10"></path>'),
    repeat: svg(12, 2, '<path d="M17 2l3 3-3 3"></path><path d="M4 11V9a4 4 0 0 1 4-4h12"></path><path d="M7 22l-3-3 3-3"></path><path d="M20 13v2a4 4 0 0 1-4 4H4"></path>'),
    repeatM: svg(14, 2, '<path d="M17 2l3 3-3 3"></path><path d="M4 11V9a4 4 0 0 1 4-4h12"></path><path d="M7 22l-3-3 3-3"></path><path d="M20 13v2a4 4 0 0 1-4 4H4"></path>'),
    trash: svg(22, 2, '<path d="M4 7h16"></path><path d="M10 11v6M14 11v6"></path><path d="M6 7l1 12a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2l1-12"></path><path d="M9 7V4h6v3"></path>'),
    undo: svg(13, 2.2, '<path d="M9 14 4 9l5-5"></path><path d="M4 9h10a6 6 0 0 1 0 12h-3"></path>'),
    expand: svg(13, 2.2, '<path d="M7 4l5 5 5-5"></path><path d="M7 20l5-5 5 5"></path>'),
    arrow: svg(13, 2.2, '<path d="M5 12h14"></path><path d="M13 6l6 6-6 6"></path>'),
    down: svg(20, 2, '<path d="m6 9 6 6 6-6"></path>'),
    up: svg(20, 2, '<path d="m6 15 6-6 6 6"></path>'),
    pen: svg(18, 1.8, '<path d="M4 20h4L19 9a2.8 2.8 0 0 0-4-4L4 16v4Z"></path>'),
    chevR: svg(22, 2, '<path d="m9 6 6 6-6 6"></path>'),
    chevRS: svg(18, 2, '<path d="m9 6 6 6-6 6"></path>'),
    clock: svg(20, 1.8, '<circle cx="12" cy="12" r="8.5"></circle><path d="M12 7.5V12l3 2"></path>'),
    bell: svg(20, 1.8, '<path d="M6 9a6 6 0 0 1 12 0c0 6 2.5 7.5 2.5 7.5h-17S6 15 6 9Z"></path><path d="M10 20a2 2 0 0 0 4 0"></path>'),
    lock: svg(16, 1.8, '<rect x="5" y="11" width="14" height="9" rx="2.5"></rect><path d="M8 11V8a4 4 0 0 1 8 0v3"></path>'),
    plan: svg(26, 1.8, '<rect x="3.5" y="5" width="17" height="15" rx="3"></rect><path d="M8 3v4M16 3v4M3.5 10h17"></path><path d="m9 15 2 2 4-4"></path>'),
    wallet: svg(26, 1.8, '<path d="M4 7.5A2.5 2.5 0 0 1 6.5 5H18a2 2 0 0 1 2 2v2"></path><path d="M4 7.5V17a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-6a2 2 0 0 0-2-2H6.5A2.5 2.5 0 0 1 4 7.5Z"></path><circle cx="16" cy="14" r="1"></circle>'),
    apple: svg(26, 1.8, '<path d="M12 7c-1-2-3-3-5-2.5C4.5 5.2 3.5 8 4 11c.6 4 3.2 8 5.5 8 1 0 1.7-.5 2.5-.5s1.5.5 2.5.5c2.3 0 4.9-4 5.5-8 .5-3-.5-5.8-3-6.5C15 4 13 5 12 7Z"></path><path d="M12 7c0-1.5.7-3 2-4"></path>'),
    download: svg(22, 1.8, '<path d="M12 4v11"></path><path d="m7 10 5 5 5-5"></path><path d="M5 20h14"></path>'),
    upload: svg(22, 1.8, '<path d="M12 15V4"></path><path d="m7 9 5-5 5 5"></path><path d="M5 20h14"></path>'),
    gear: svg(22, 1.8, '<circle cx="12" cy="12" r="3"></circle><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1Z"></path>'),
    moveCal: svg(22, 2, '<rect x="3.5" y="5" width="17" height="15" rx="3"></rect><path d="M8 3v4M16 3v4M3.5 10h17"></path><path d="M9 15h6M13 12l3 3-3 3"></path>'),
    lockL: svg(22, 1.8, '<rect x="5" y="11" width="14" height="9" rx="2.5"></rect><path d="M8 11V8a4 4 0 0 1 8 0v3"></path>'),
    warn: svg(18, 2, '<path d="M12 3 2 20h20L12 3Z"></path><path d="M12 10v5M12 18h0"></path>', ' style="flex:none;margin-top:1px;color:var(--gold)"'),
    grip: '<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><circle cx="9" cy="6" r="1.8"></circle><circle cx="15" cy="6" r="1.8"></circle><circle cx="9" cy="12" r="1.8"></circle><circle cx="15" cy="12" r="1.8"></circle><circle cx="9" cy="18" r="1.8"></circle><circle cx="15" cy="18" r="1.8"></circle></svg>',
    trashS: svg(18, 2, '<path d="M4 7h16"></path><path d="M10 11v6M14 11v6"></path><path d="M6 7l1 12a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2l1-12"></path><path d="M9 7V4h6v3"></path>'),
    ok: svg(18, 2.4, '<path d="m5 12 5 5 9-10"></path>', ' style="flex:none;color:var(--accent)"'),
    // v35: zadanie z Kalendarza Google i stan synchronizacji (makieta 11.11)
    calS: svg(14, 2, '<rect x="3.5" y="5" width="17" height="15" rx="3"></rect><path d="M8 3v4M16 3v4M3.5 10h17"></path>'),
    cloudOk: svg(14, 2, '<path d="M17.5 19H7a4.5 4.5 0 0 1-.7-8.95A6 6 0 0 1 17.8 9a5 5 0 0 1-.3 10z"></path><path d="m9.5 14 2 2 3.5-4"></path>'),
    cloudOff: svg(14, 2, '<path d="M17.5 19H7a4.5 4.5 0 0 1-.7-8.95A6 6 0 0 1 17.8 9a5 5 0 0 1-.3 10z"></path><path d="M4 4l16 16"></path>')
  };
  // Strzałka wstecz (poprzedni widok) i przycisk „Pulpit główny” – na wszystkich ekranach poza głównym (v7).
  const backBtn = (label, act, icon) => `<button class="iconbtn" data-a="${act || 'navback'}" aria-label="${label || 'Wróć'}">${icon || I.back}</button>`;
  const homeBtn = () => `<button class="iconbtn soft" data-a="navhome" aria-label="Pulpit główny">${I.home}</button>`;
  const navBtns = (label, act, icon) => backBtn(label, act, icon) + homeBtn();
  // Dolny pasek szybkiej nawigacji w modułach Dieta i Finanse (v8, makieta 22.10 wieczór).
  const NB = {
    diet: { cls: 'coral', items: [
      ['home', '#/diet', 'Dieta', '<path d="M12 7c-1-2-3-3-5-2.5C4.5 5.2 3.5 8 4 11c.6 4 3.2 8 5.5 8 1 0 1.7-.5 2.5-.5s1.5.5 2.5.5c2.3 0 4.9-4 5.5-8 .5-3-.5-5.8-3-6.5C15 4 13 5 12 7Z"></path><path d="M12 7c0-1.5.7-3 2-4"></path>'],
      ['menus', '#/diet/menus', 'Jadłospis', '<path d="M9 6h11M9 12h11M9 18h11"></path><path d="M4.5 6h.01M4.5 12h.01M4.5 18h.01"></path>'],
      ['plan', '#/diet/plan', 'Plan', '<rect x="3.5" y="5" width="17" height="15" rx="3"></rect><path d="M8 3v4M16 3v4M3.5 10h17"></path>'],
      ['shop', '#/diet/shop', 'Zakupy', '<path d="M6 7h13l-1.5 8h-10L6 7Z"></path><path d="M6 7 5 4H3"></path><circle cx="9" cy="19" r="1.3"></circle><circle cx="16" cy="19" r="1.3"></circle>'],
      ['journal', '#/diet/journal', 'Dziennik', '<path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3V4Z"></path><path d="M5 17a3 3 0 0 1 3-3h11"></path>'],
      ['weight', '#/diet/weight', 'Waga', '<rect x="3.5" y="4" width="17" height="16" rx="4"></rect><path d="M8.5 9.5a4.5 3 0 0 1 7 0"></path><path d="m12 9.5 1.5-1.5"></path>'],
      ['body', '#/diet/body', 'Skład', '<circle cx="12" cy="5" r="2"></circle><path d="M12 8v6M8 11h8"></path><path d="m10 21 2-7 2 7"></path>']
    ] },
    fin: { cls: 'gold', items: [
      ['home', '#/fin', 'Finanse', '<path d="M4 7.5A2.5 2.5 0 0 1 6.5 5H18a2 2 0 0 1 2 2v2"></path><path d="M4 7.5V17a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-6a2 2 0 0 0-2-2H6.5A2.5 2.5 0 0 1 4 7.5Z"></path><circle cx="16" cy="14" r="1"></circle>'],
      ['worth', '#/fin/worth', 'Majątek', '<path d="M4 18 9 12l4 3 7-9"></path><path d="M15 6h5v5"></path>'],
      ['exp', '#/fin/exp', 'Wydatki', '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2V3Z"></path><path d="M9 8h6M9 12h6"></path>'],
      ['plan', '#/fin/plan', 'Plan', '<rect x="4" y="3.5" width="16" height="17" rx="3"></rect><path d="M8 8h8M8 12h3M8 16h3"></path><path d="m13.5 14.5 1.5 1.5 3-3.5"></path>'],
      ['cush', '#/fin/cush', 'Poduszka', '<path d="M12 3 4.5 6v5.5c0 4.6 3.1 8.2 7.5 9.5 4.4-1.3 7.5-4.9 7.5-9.5V6L12 3Z"></path><path d="m8.8 12.2 2.3 2.3 4.2-4.7"></path>'],
      ['goals', '#/fin/goals', 'Cele', '<circle cx="12" cy="12" r="8"></circle><circle cx="12" cy="12" r="4"></circle><circle cx="12" cy="12" r="0.8"></circle>'],
      ['inv', '#/fin/inv', 'Inwestycje', '<path d="M3.5 20h17"></path><path d="M6 20v-6M12 20V8M18 20v-9"></path><path d="m5 9 5-4 4 2 5-4"></path>'],
      ['result', '#/fin/result', 'Wynik', '<rect x="3.5" y="6" width="17" height="12" rx="3"></rect><circle cx="12" cy="12" r="2.5"></circle>']
    ] }
  };
  // v17: pasek przewijany poziomo (pozycje min. 60 px), aktywna pozycja wyśrodkowana; Trening ma własny pasek (fiolet).
  // v57 (przegląd designu, pkt 4): Finanse i Dieta – 5 pozycji + „Więcej” (arkusz nad paskiem z pozostałymi pozycjami)
  const MORE = { fin: ['cush', 'goals', 'inv'], diet: ['menus', 'body'] };
  const MORE_LBL = { goals: 'Cele finansowe', body: 'Skład ciała' };
  const MORE_IC = '<circle cx="5" cy="12" r="1.6"></circle><circle cx="12" cy="12" r="1.6"></circle><circle cx="19" cy="12" r="1.6"></circle>';
  function navbar(mod, active) {
    const m = mod === 'train' ? { cls: 'violet', items: window.TrainUI.navItems } : mod === 'settle' ? { cls: 'green', items: window.SettleUI.navItems } : mod === 'habit' ? { cls: 'lime', items: window.HabitsUI.navItems } : mod === 'goal' ? { cls: 'teal', items: window.GoalsUI.navItems } : NB[mod];
    const more = MORE[mod] || [], main = m.items.filter((x) => more.indexOf(x[0]) < 0), extra = m.items.filter((x) => more.indexOf(x[0]) >= 0);
    const inMore = more.indexOf(active) >= 0, open = S.moreOpen === mod;
    const item = ([k, href, label, body]) => k === active
      ? `<div class="nb on" aria-current="page">${svg(22, 1.8, body)}<span>${label}</span></div>`
      : `<a class="nb" href="${href}">${svg(22, 1.8, body)}<span>${label}</span></a>`;
    const moreBtn = more.length ? `<button class="nb nbmore${inMore || open ? ' on' : ''}" data-a="nbmore" data-m="${mod}" aria-expanded="${open}" aria-haspopup="true" aria-label="${esc('Więcej: ' + extra.map((x) => MORE_LBL[x[0]] || x[2]).join(', '))}">${svg(22, 1.8, MORE_IC)}<span>Więcej</span></button>` : '';
    const sheet = open ? `<div class="nbmorebg" data-a="nbmoreclose" aria-hidden="true"></div><div class="nbsheet ${m.cls}" role="group" aria-label="Więcej">${extra.map(([k, href, label, body]) => `<a class="nbsi${k === active ? ' on' : ''}" href="${href}"${k === active ? ' aria-current="page"' : ''}>${svg(22, 1.8, body)}<span>${esc(MORE_LBL[k] || label)}</span>${k === active ? svg(18, 2.4, '<path d="m5 12 5 5 9-10"></path>') : ''}</a>`).join('')}</div>` : '';
    return `${sheet}<nav class="navbar ${m.cls}${more.length ? ' fixed' : ''}" aria-label="Szybka nawigacja">${main.map(item).join('')}${moreBtn}</nav>`;
  }
  // Wstawia pasek na koniec ekranu modułu (okna pełnoekranowe leżą nad nim).
  function withNavbar(html, mod, active) {
    const i = html.lastIndexOf('</main>');
    if (i < 0) return html;
    return html.slice(0, i).replace('<main class="screen', '<main class="screen withnav') + navbar(mod, active) + html.slice(i);
  }
  // v44: lupa „Szukaj funkcji” przed zębatką w nagłówku każdego ekranu
  const srchBtn = () => `<button class="iconbtn soft" data-a="srch" aria-label="Szukaj funkcji i skróty">${svg(22, 2, '<circle cx="11" cy="11" r="7"></circle><path d="m20 20-3.5-3.5"></path>')}</button>`;
  const gearLink = (extra) => `<span class="hdrbtns"${extra ? ' style="' + extra + '"' : ''}>${window.SearchUI ? srchBtn() : ''}<a class="iconbtn soft" href="#/settings" aria-label="Ustawienia">${I.gear}</a></span>`;

  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  // ---------- Stan interfejsu ----------
  const S = {
    sel: C.todayKey(),
    monthCursor: null,
    weekOpen: {},
    subOpen: {},        // v13: rozwinięte podzadania (klucz: widok|id|termin)
    lastPlan: 'day',
    draft: null,        // edytowane zadanie (formularz)
    rdraft: null,       // kopia robocza dla „Własne powtarzanie”
    ui: {},             // rozwinięte listy w formularzu
    undo: null,
    sheet: null,        // panel „Przełóż zadanie”
    del: null,          // panel „Usuń zadanie cykliczne”
    sdel: null,         // v41: okno „Usuń podzadanie” (zakres: dzień / cały cykl)
    sadd: null,         // v64: okno „Dodaj podzadanie” w cyklu (tylko ten termin / ten i przyszłe)
    editK: null,        // termin, z którego otwarto edycję
    set: { loadStep: 0, msg: '' },
    toast: null
  };
  try { S.lastPlan = localStorage.getItem('mylive.lastPlan') || 'day'; } catch (e) {}

  // ---------- Formatowanie ----------
  const dayTitle = (k) => { const d = C.parse(k); return C.DAY_NAME[d.getDay()] + ', ' + C.dmy(k); };
  function relDate(k) {
    const d = C.parse(k);
    const base = C.dmy(k);
    const diff = C.diffDays(C.todayKey(), k);
    if (diff === 0) return 'Dziś, ' + base;
    if (diff === 1) return 'Jutro, ' + base;
    if (diff === -1) return 'Wczoraj, ' + base;
    return C.DAY_SHORT[d.getDay()].charAt(0) + C.DAY_SHORT[d.getDay()].slice(1).toLowerCase() + ', ' + base;
  }
  const repLine = (t) => { const r = C.repeatLabel(t); return r ? `<div class="rep">${I.repeat}<span>${esc(r)}</span></div>` : ''; };
  // v35 (makieta 11.11): ikona „Z Kalendarza Google” przy tytule; pod tytułem godzina i stan synchronizacji z Google.
  const GC = () => window.GCal;
  // v50 (makieta v232–v233): źródło wpisu – „Plan treningu” (zaplanowany trening) albo „Rozliczenia” (termin zwrotu)
  // v54 (makieta v273, pkt 12): zadania z innych modułów w kolorze modułu – etykieta, lewy pasek karty i pole wyboru.
  // Rejestr modułów: fin i diet zarezerwowane (zadanie z polem mod: 'fin'|'diet' dostaje kolor i etykietę automatycznie).
  const MODS = { train: 'Trening', habit: 'Nawyki', goal: 'Cele', settle: 'Rozliczenia', fin: 'Finanse', diet: 'Dieta' };
  const srcOf = (t) => (t.tplan && window.Train && window.Train.plan(t.tplan) ? ['Trening · plan treningu', 'train'] : t.debt ? ['Rozliczenia', 'settle'] : MODS[t.mod] ? [MODS[t.mod], t.mod] : null);
  const modPill = (txt, mod) => `<span class="srcpill m-${mod}">${txt}</span>`;
  const srcPill = (t) => { const x = srcOf(t); return x ? modPill(x[0], x[1]) : ''; };
  const modCls = (t) => { const x = srcOf(t); return x ? ' mod mod-' + x[1] : ''; };
  const calMark = (t) => (GC() && GC().fromCal(t) ? `<span class="calic" role="img" aria-label="Z Kalendarza Google" title="Z Kalendarza Google">${I.calS}</span>` : '');
  function tLine(t) {
    if (!t.time) return '';
    const s = GC() ? GC().status(t) : null;
    const ic = !s ? '' : `<span class="syic ${s.ok ? 'ok' : 'bad'}" role="img" aria-label="${esc(s.label)}" title="${esc(s.label)}">${s.ok ? I.cloudOk : I.cloudOff}</span>`;
    return `<div class="tline"><span>${esc(t.time)}</span>${ic}</div>`;
  }

  // ---------- Wybór daty z kalendarza (v22, makieta 01.11: okno z kalendarzem, „Dziś”, dni spoza zakresu wyszarzone) ----------
  // A.datePick({ value, min, max, onPick(k) }) – okno nad bieżącym ekranem; A.dateBtn(...) – przycisk z datą.
  const DSH = ['niedz.', 'pon.', 'wt.', 'śr.', 'czw.', 'pt.', 'sob.'];
  const calFmt = (k) => (/^\d{4}-\d{2}-\d{2}$/.test(String(k)) ? DSH[C.parse(k).getDay()] + ', ' + C.dmy(k) : 'Wybierz datę');
  function datePick(o) {
    const v = /^\d{4}-\d{2}-\d{2}$/.test(String(o.value)) ? o.value : (o.max && C.todayKey() > o.max ? o.max : C.todayKey());
    S.dp = { y: +v.slice(0, 4), m: +v.slice(5, 7) - 1, sel: o.value || '', min: o.min || '', max: o.max || '', cb: o.onPick, title: o.title || '', sub: o.sub || '' };   // v49: opcjonalny tytuł i podpis okna
    render();
  }
  const dateBtn = (k, act, data, label) => `<button type="button" class="dpbtn" data-a="${act}"${data || ''} aria-haspopup="dialog" aria-label="${esc((label ? label + ': ' : '') + calFmt(k))}"><span>${esc(calFmt(k))}</span>${svg(18, 2, '<rect x="3.5" y="5" width="17" height="15" rx="3"></rect><path d="M8 3v4M16 3v4M3.5 10h17"></path>')}</button>`;
  function viewDatePicker() {
    const P = S.dp, T = C.todayKey(), mk = P.y + '-' + C.pad(P.m + 1);
    const first = mk + '-01', lead = (C.dow(first) + 6) % 7, dim = C.daysInMonth(P.y, P.m);
    const out = (k) => (P.min && k < P.min) || (P.max && k > P.max);
    let cells = '<span></span>'.repeat(lead);
    for (let d = 1; d <= dim; d++) {
      const k = mk + '-' + C.pad(d), off = out(k);
      cells += `<button class="dpc${k === P.sel ? ' sel' : ''}${k === T ? ' today' : ''}" data-a="dppick" data-k="${k}"${off ? ' disabled' : ''} aria-label="${esc(calFmt(k))}"${k === P.sel ? ' aria-pressed="true"' : ''}><span>${d}</span></button>`;
    }
    const prevOff = P.min && first <= P.min, nextOff = P.max && mk + '-' + C.pad(dim) >= P.max;
    return `<div class="dpwrap"><div class="dpbox" role="dialog" aria-modal="true" aria-label="${esc(P.title || 'Wybierz datę')}">
      ${P.title ? `<div class="dphead"><div class="dpht">${esc(P.title)}</div>${P.sub ? `<div class="dphs">${esc(P.sub)}</div>` : ''}</div>` : ''}
      <div class="dpnav"><button class="dparr" data-a="dpnav" data-d="-1" aria-label="Poprzedni miesiąc"${prevOff ? ' disabled' : ''}>${I.prev}</button>
        <div class="dpt">${C.MONTH_NOM[P.m]} ${P.y}</div>
        <button class="dparr" data-a="dpnav" data-d="1" aria-label="Następny miesiąc"${nextOff ? ' disabled' : ''}>${I.next}</button></div>
      <div class="dpdow" aria-hidden="true"><span>PN</span><span>WT</span><span>ŚR</span><span>CZ</span><span>PT</span><span>SB</span><span>ND</span></div>
      <div class="dpgrid">${cells}</div>
      <div style="display:flex;gap:10px;margin-top:4px"><button class="btn-cancel small" data-a="dpclose">Anuluj</button><button class="dptoday" data-a="dptoday"${out(T) ? ' disabled' : ''}>Dziś</button></div>
    </div></div>`;
  }

  // ---------- Aktywności cykliczne Treningu w planerze (v20) ----------
  const RCx = () => window.TrainRec;
  const actsFor = (k) => (RCx() ? RCx().forDay(k) : []);
  // v54: zamiast dopisku „· aktywność” – etykieta „Trening · aktywność” w kolorze Treningu
  const actRep = (a) => `<span class="srcrow">${modPill('Trening · aktywność', 'train')}</span><div class="rep">${I.repeat}<span>${esc(RCx().repText(a) + RCx().durText(a))}</span></div>`;
  // v61 (NW5, decyzje W i Z): w przyszłym dniu niczego nie da się odhaczyć ani odznaczyć – pole wygaszone (bez podpisu),
  // wcześniej odhaczone ma szary ptaszek. Odblokowuje się w dniu terminu. Pozostałe czynności (edycja, przełożenie, kolejność) bez zmian.
  const future = (k) => k > C.todayKey();
  const lockCls = (k) => (future(k) ? ' lock' : '');
  const lockAttr = (k) => (future(k) ? ' aria-disabled="true"' : '');
  const lockTxt = (k) => (future(k) ? ' (zmiana możliwa od ' + C.dmy(k) + ')' : '');
  function actRow(x, k) {
    const a = x.a;
    // v50: aktywność ma uchwyt kolejności jak zadanie (kolejność dnia zapisuje „a:<id>”); bez przesuwania w bok.
    // v53 (makieta v266): bez zaległych terminów – w dniu jest tylko termin tego dnia (zrealizowany albo – po dniu – porzucony).
    return `<div class="act-wrap row-wrap mod mod-train" data-act="${a.id}" data-id="a:${a.id}" data-k="${k}" data-done="${x.done ? 1 : 0}">
        <div class="row${x.done ? ' done' : ''}">
          <button class="grip actgrip" data-grip="a:${a.id}" aria-label="Zmień kolejność: ${esc(a.name)} (aktywność)" aria-describedby="grip-help">${I.grip}</button>
          <button class="body" data-a="actopen" data-id="${a.id}" aria-label="Edytuj aktywność: ${esc(a.name)}"><span class="title">${esc(a.name)}</span>${actRep(a)}</button>
          <button class="check${lockCls(k)}" data-a="actdone" data-id="${a.id}" data-k="${k}" aria-pressed="${x.done}"${lockAttr(k)} aria-label="${x.done ? 'Oznacz jako niewykonane' : 'Oznacz jako wykonane'}: ${esc(a.name)}${lockTxt(k)}"><span class="box">${x.done ? I.check : ''}</span></button>
        </div></div>`;
  }
  // ---------- v53 (makieta v269): zadanie „Nawyki” w Planie dnia – podzadania = nawyki z „Synchronizuj podzadania w planie dnia” ----------
  // Odhaczanie działa w obie strony (moduł Nawyki ↔ Plan dnia); zadanie główne odhacza wszystkie. Bez przesuwania w bok,
  // podzadania bez uchwytu, edycji i usuwania; ołówek (treść wiersza) otwiera moduł Nawyki. Kolejność dnia: id „hab”.
  const habsFor = (k) => (window.Habits ? window.Habits.syncFor(k) : []);
  function habRow(list, k) {
    const H = window.Habits, nd = list.filter((h) => H.isDone(h, k)).length, done = nd === list.length, key = 'h|' + k, open = !!S.subOpen[key];
    return `<div class="act-wrap row-wrap hab-wrap mod mod-habit" data-id="hab" data-k="${k}" data-done="${done ? 1 : 0}">
        <div class="row${done ? ' done' : ''}">
          <button class="grip actgrip" data-grip="hab" aria-label="Zmień kolejność: Nawyki" aria-describedby="grip-help">${I.grip}</button>
          <button class="body" data-a="habopen" aria-label="Otwórz moduł Nawyki"><span class="title">Nawyki</span><span class="srcrow">${modPill('Nawyki · podzadania', 'habit')}</span><div class="rep">${I.repeat}<span>Codziennie</span></div></button>
          <button class="subtog" data-a="subtog" data-s="${key}" aria-expanded="${open}" aria-label="${open ? 'Zwiń' : 'Rozwiń'} nawyki, wykonane ${nd} z ${list.length}"><span class="cnt">${nd}/${list.length}</span><span class="chev${open ? ' up' : ''}">${I.down}</span></button>
          <button class="check${lockCls(k)}" data-a="habdone" data-k="${k}" aria-pressed="${done}"${lockAttr(k)} aria-label="${done ? 'Oznacz wszystkie nawyki jako niewykonane' : 'Oznacz wszystkie nawyki jako wykonane'}${lockTxt(k)}"><span class="box">${done ? I.check : ''}</span></button>
        </div>${open ? `<div class="subpanel" role="group" aria-label="Nawyki">${list.map((h) => { const on = H.isDone(h, k); return `<div><div class="subrow hsub${on ? ' done' : ''}"><button class="subchk${lockCls(k)}" data-a="habsub" data-id="${h.id}" data-k="${k}" aria-pressed="${on}"${lockAttr(k)} aria-label="${on ? 'Oznacz jako niewykonane' : 'Oznacz jako wykonane'}: ${esc(h.name)}${lockTxt(k)}"><span class="box">${on ? I.check : ''}</span></button><div class="st">${esc(h.name)}</div></div></div>`; }).join('')}</div>` : ''}</div>`;
  }

  // v56 (R16, makieta Day): wiersz zbiorczy „Cele” – dziś kroki kamieni ręcznych i kamienie z terminem do 14 dni, w przyszłe dni kamień
  // w dniu terminu (decyzja właściciela 27.11.2026). Odhaczenie zapisuje się w module Cele; treść wiersza otwiera Cele. Kolejność dnia: id „goal”.
  const goalsFor = (k) => (window.Goals ? window.Goals.dayItems(k) : []);
  function goalRow(list, k) {
    const nd = list.filter((x) => x.done).length, done = nd === list.length, key = 'g|' + k, open = !!S.subOpen[key];
    return `<div class="act-wrap row-wrap hab-wrap mod mod-goal" data-id="goal" data-k="${k}" data-done="${done ? 1 : 0}">
        <div class="row${done ? ' done' : ''}">
          <button class="grip actgrip" data-grip="goal" aria-label="Zmień kolejność: Cele" aria-describedby="grip-help">${I.grip}</button>
          <button class="body" data-a="goalopen" aria-label="Otwórz moduł Cele"><span class="title">Cele</span><span class="srcrow">${modPill('Cele · kamienie i kroki', 'goal')}</span><div class="rep">${I.repeat}<span>Kamienie milowe</span></div></button>
          <button class="subtog" data-a="subtog" data-s="${key}" aria-expanded="${open}" aria-label="${open ? 'Zwiń' : 'Rozwiń'} cele, wykonane ${nd} z ${list.length}"><span class="cnt">${nd}/${list.length}</span><span class="chev${open ? ' up' : ''}">${I.down}</span></button>
          <button class="check${lockCls(k)}" data-a="goaldone" data-k="${k}" aria-pressed="${done}"${lockAttr(k)} aria-label="${done ? 'Oznacz wszystkie kroki celów jako niewykonane' : 'Oznacz wszystkie kroki celów jako wykonane'}${lockTxt(k)}"><span class="box">${done ? I.check : ''}</span></button>
        </div>${open ? `<div class="subpanel" role="group" aria-label="Cele">${list.map((x) => `<div><div class="subrow hsub${x.done ? ' done' : ''}"><button class="subchk${lockCls(k)}" data-a="goalsub" data-id="${x.id}" data-k="${k}" aria-pressed="${x.done}"${lockAttr(k)} aria-label="${x.done ? 'Oznacz jako niewykonane' : 'Oznacz jako wykonane'}: ${esc(x.title)}${lockTxt(k)}"><span class="box">${x.done ? I.check : ''}</span></button><div class="st">${esc(x.title)}</div></div></div>`).join('')}</div>` : ''}</div>`;
  }

  // ---------- Podzadania (v13) ----------
  const subKey = (p, id, k) => p + '|' + id + '|' + k;
  // Licznik „wykonane/wszystkie” ze strzałką rozwijania (Dzień, Tydzień, Miesiąc).
  function subToggle(t, k, p) {
    const c = C.subCount(t, k); if (!c.total) return '';
    const key = subKey(p, t.id, k), open = !!S.subOpen[key];
    return `<button class="subtog" data-a="subtog" data-s="${esc(key)}" aria-expanded="${open}" aria-label="${open ? 'Zwiń' : 'Rozwiń'} podzadania: ${esc(t.title)}, wykonane ${c.done} z ${c.total}"><span class="cnt">${c.done}/${c.total}</span><span class="chev${open ? ' up' : ''}">${I.down}</span></button>`;
  }
  const subOpenFor = (t, k, p) => C.subCount(t, k).total > 0 && !!S.subOpen[subKey(p, t.id, k)];
  // Podgląd podzadań (Tydzień, Miesiąc): tylko odhaczenie wykonanych, bez zmian.
  function subPreview(t, k) {
    return `<div class="subro" role="group" aria-label="Podzadania: ${esc(t.title)}">${C.subsFor(t, k).map((u) => `<div class="${u.done ? 'done' : ''}"><span class="b" aria-hidden="true">${u.done ? I.check : ''}</span><span class="tt">${esc(u.title)}</span>${u.done ? '<span class="sr-only">, wykonane</span>' : ''}</div>`).join('')}</div>`;
  }
  // v34: tło przeciągania podzadania w prawo (kosz + napis; po progu „Puść, aby usunąć”)
  const swBg = (t) => `<div class="subswbg" aria-hidden="true">${I.trashS}<span data-t="${t}">${t}</span></div>`;
  // Lista podzadań w widoku Dzień: odhaczanie, od v32 kolejność (↑/↓) i edycja nazwy w karcie (tam też usuwanie z „Cofnij”).
  function subPanel(t, k) {
    const list = C.subsFor(t, k), n = list.length, E = S.subEdit;
    return `<div class="subpanel${modCls(t)}" role="group" aria-label="Podzadania: ${esc(t.title)}">${list.map((u, i) => {
      if (E && E.id === t.id && E.sid === u.id) {
        const off = !E.text.trim();
        return `<div class="subedit" role="group" aria-label="Edycja podzadania">
        <input id="subedit" class="finput" type="text" maxlength="60" aria-label="Nazwa podzadania" value="${esc(E.text)}" autocomplete="off">
        <div class="subedbar"><button class="subdel" data-a="subdel" data-id="${t.id}" data-k="${k}" data-sid="${u.id}" aria-label="Usuń podzadanie: ${esc(u.title)}">${I.trashS}</button><span style="flex:1"></span>
          <button class="btn-cancel small" data-a="subedno">Anuluj</button><button class="subedok${off ? ' off' : ''}" data-a="subedok" aria-disabled="${off}">Zapisz</button></div></div>`;
      }
      return `<div class="subsw g" data-subsw="${u.id}" data-id="${t.id}" data-k="${k}" data-kind="${C.isRecurring(t) ? 'rec' : 'one'}">${swBg('Usuń')}<div class="subrow${u.done ? ' done' : ''}" data-sid="${u.id}">
        <button class="subgrip" data-sgrip="${u.id}" data-id="${t.id}" aria-label="Zmień kolejność: ${esc(u.title)} (${i + 1} z ${n})" aria-describedby="subgrip-hint">${I.grip}</button>
        <button class="subchk${lockCls(k)}" data-a="subdone" data-id="${t.id}" data-k="${k}" data-sid="${u.id}" aria-pressed="${u.done}"${lockAttr(k)} aria-label="${u.done ? 'Oznacz jako niewykonane' : 'Oznacz jako wykonane'}: ${esc(u.title)}${lockTxt(k)}"><span class="box">${u.done ? I.check : ''}</span></button>
        <div class="st">${esc(u.title)}</div>
        <button class="subdel" data-a="subed" data-id="${t.id}" data-sid="${u.id}" aria-label="Edytuj podzadanie: ${esc(u.title)}">${I.pen}</button></div></div>`;
    }).join('')}<span id="subgrip-hint" hidden>Przeciągnij albo użyj strzałek w górę i w dół, aby zmienić kolejność podzadań.</span></div>`;
  }
  // Termin, którego dotyczy odhaczanie w Edytuj zadanie: dzień, z którego otwarto edycję, albo najbliższy termin od dziś.
  function occKey(t) {
    if (!C.isRecurring(t)) return t.date;
    if (S.editK && C.occursOn(t, S.editK)) return S.editK;
    let k = C.todayKey() < t.date ? t.date : C.todayKey();
    for (let i = 0; i < 800 && !C.occursOn(t, k); i++) k = C.addDays(k, 1);
    return k;
  }
  function syncDraftSubs() {
    const t = S.draft && C.get(S.draft.id); if (!t) return;
    S.draft.subs = JSON.parse(JSON.stringify(t.subs || []));
    S.draft.subDone = JSON.parse(JSON.stringify(t.subDone || {}));
    S.draft.done = JSON.parse(JSON.stringify(t.done || {}));
    S.draft.subHide = JSON.parse(JSON.stringify(t.subHide || {}));   // v41: ukrycie w dniu widoczne od razu w formularzu
  }

  // ---------- Router ----------
  function route() {
    const h = location.hash.replace(/^#\/?/, '');
    const parts = h.split('/').filter(Boolean);
    return { name: parts[0] || 'home', arg: parts[1] || '', arg2: parts[2] || '' };
  }
  function go(hash) { if (location.hash === hash) render(); else { navMode = 'push'; location.hash = hash; } }

  // ---------- Nawigacja (v7): „wstecz” prowadzi do poprzedniego widoku ----------
  // Stos odwiedzonych ekranów odpowiada historii przeglądarki (przycisk wstecz telefonu działa tak samo).
  // Przełączniki Dzień / Tydzień / Miesiąc podmieniają bieżący wpis (jak w makiecie – nie są krokiem wstecz).
  const NAV_KEY = 'mylife.nav';
  let nav = [], navMode = null;
  const curHash = () => (location.hash && location.hash !== '#' && location.hash !== '#/' ? location.hash : '#/');
  try { nav = JSON.parse(sessionStorage.getItem(NAV_KEY)) || []; } catch (e) { nav = []; }
  if (!Array.isArray(nav) || nav[nav.length - 1] !== curHash()) nav = [curHash()];
  function navSync() {
    const h = curHash(), mode = navMode; navMode = null;
    if (mode === 'replace') { if (nav.length) nav[nav.length - 1] = h; else nav.push(h); }
    else if (mode === 'push') { if (nav[nav.length - 1] !== h) nav.push(h); }
    else { const j = nav.lastIndexOf(h); if (j >= 0) nav = nav.slice(0, j + 1); else nav.push(h); }
    try { sessionStorage.setItem(NAV_KEY, JSON.stringify(nav.slice(-60))); } catch (e) {}
  }
  function parentOf(h) {
    const r = h.replace(/^#\/?/, '').split('/').filter(Boolean);
    if (r[0] === 'task') return '#/plan/' + S.lastPlan;
    if (r[0] === 'settings' || r[0] === 'data') return '#/plan/day';
    if (r[0] === 'syncerr') return '#/settings';
    if (r[0] === 'diet' && r[1] === 'menu') return '#/diet/menus';
    if (r[0] === 'diet' && r[1]) return '#/diet';
    if (r[0] === 'fin' && r[1]) return '#/fin';
    if (r[0] === 'train' && r[1] === 'plan' && r[2]) return '#/train/plan';   // v48: formularz planu → lista planów
    if (r[0] === 'train' && r[1]) return '#/train';
    if (r[0] === 'settle' && (r[1] === 'group' || r[1] === 'calc')) return r[1] === 'calc' ? '#/settle/group/' + r[2] : '#/settle/groups';
    if (r[0] === 'settle' && r[1]) return '#/settle';
    if (r[0] === 'habits' && r[1]) return '#/habits';   // v53: Nawyki
    if (r[0] === 'goals' && r[1] === 'edit' && r[2] && r[2] !== 'new') return '#/goals/g/' + r[2];   // v56: Cele
    if (r[0] === 'goals' && r[1]) return '#/goals';
    if (r[0] === 'notif' || r[0] === 'shortcuts') return '#/settings';   // v57: Pasek skrótów
    return '#/';
  }
  function navReplace(h) { if (curHash() === h) { render(); return; } navMode = 'replace'; location.replace(h); }
  function back() {
    if (nav.length >= 2) { history.back(); return; }
    navReplace(parentOf(curHash()));
  }
  // v50.1: powrót na ekran główny. Skok w historii (history.go) zachowuje „wstecz” telefonu, ale w aplikacji zainstalowanej
  // na ekranie głównym (zwłaszcza iOS) potrafi nic nie zrobić albo zatrzymać się na innym ekranie, gdy historia przeglądarki
  // rozjedzie się z zapamiętanym stosem `nav`. Dlatego po krótkiej chwili sprawdzamy wynik i w razie potrzeby przechodzimy wprost.
  let homeWait = null;   // { timer } – czekamy na wynik skoku history.go
  function homeDirect() { if (homeWait) { clearTimeout(homeWait.timer); homeWait = null; } if (curHash() !== '#/') { nav = [curHash()]; navReplace('#/'); } }
  // Wywoływane przy każdej zmianie adresu: skok trafił na ekran główny – koniec; trafił gdzie indziej – przejście wprost.
  function homeCheck() { if (!homeWait) return; if (curHash() === '#/') { clearTimeout(homeWait.timer); homeWait = null; } else homeDirect(); }
  function home() {
    if (curHash() === '#/') return;
    const j = nav.indexOf('#/'), d = j >= 0 ? j - (nav.length - 1) : 0;
    if (d < 0 && history.length > -d) {
      if (homeWait) clearTimeout(homeWait.timer);
      homeWait = { timer: setTimeout(homeDirect, 600) };   // skok nic nie zrobił
      history.go(d);
    } else homeDirect();
  }

  // ---------- Renderowanie ----------
  const scrollMem = {};
  let renderedDay = null, renderedHash = null;
  // v52: render wywołany w trakcie podmiany widoku (np. „change” przy utracie fokusu pola) – odkładany na koniec bieżącego
  let rendering = false, renderAgain = false;
  function render() {
    if (rendering) { renderAgain = true; return; }
    rendering = true;
    try { renderNow(); } finally { rendering = false; }
    if (renderAgain) { renderAgain = false; render(); }
  }
  function renderNow() {
    renderedDay = C.todayKey();
    app.querySelectorAll('[data-scroll]').forEach((el) => { scrollMem[el.dataset.scroll] = el.scrollTop; if (el.dataset.autoend) { scrollMem[el.dataset.scroll + ':x'] = el.scrollLeft; scrollMem[el.dataset.scroll + ':w'] = el.scrollWidth; } });
    // v25: wykresy przewijane w poziomie – po wejściu na ekran zawsze od najnowszego końca (pozycja pamiętana tylko na tym samym ekranie)
    if (location.hash !== renderedHash) { Object.keys(scrollMem).forEach((k) => { if (/:[xw]$/.test(k)) delete scrollMem[k]; }); renderedHash = location.hash; }
    const r = route();
    let html;
    if (r.name === 'plan') {
      const v = ['day', 'week', 'month'].includes(r.arg) ? r.arg : 'day';
      S.lastPlan = v;
      try { localStorage.setItem('mylive.lastPlan', v); } catch (e) {}
      html = v === 'day' ? viewDay() : v === 'week' ? viewWeek() : viewMonth();
    } else if (r.name === 'task') {
      if (r.arg === 'repeat') html = S.rdraft ? viewRecurrence() : (navMode = 'replace', location.replace('#/task/new'), '');
      else html = viewForm(r.arg);
    } else if (r.name === 'settings' || r.name === 'data') html = viewSettings();
    else if (r.name === 'today' && window.TodayUI) html = window.TodayUI.view();
    else if (r.name === 'search' && window.SearchUI) html = window.SearchUI.view();
    else if (r.name === 'summary' && window.SummaryUI) html = window.SummaryUI.view();   // v47: „Podsumowanie miesiąca”   // v44: „Szukaj funkcji”   // v43: ekran „Dziś”
    else if (r.name === 'syncerr' && window.GCalUI) html = window.GCalUI.viewErrors();
    else if (r.name === 'diet' && window.DietUI) html = withNavbar(window.DietUI.view(r), 'diet', window.DietUI.navKey(r));
    else if (r.name === 'fin' && window.FinUI) html = withNavbar(window.FinUI.view(r), 'fin', window.FinUI.navKey(r));
    else if (r.name === 'train' && window.TrainUI) { const k = window.TrainUI.navKey(r); html = k ? withNavbar(window.TrainUI.view(r), 'train', k) : window.TrainUI.view(r); }
    else if (r.name === 'settle' && window.SettleUI) html = withNavbar(window.SettleUI.view(r), 'settle', window.SettleUI.navKey(r));
    else if (r.name === 'habits' && window.HabitsUI) { const k = window.HabitsUI.navKey(r); html = k ? withNavbar(window.HabitsUI.view(r), 'habit', k) : window.HabitsUI.view(r); }   // v53: Nawyki
    else if (r.name === 'goals' && window.GoalsUI) { const k = window.GoalsUI.navKey(r); html = k ? withNavbar(window.GoalsUI.view(r), 'goal', k) : window.GoalsUI.view(r); }   // v56: Cele
    else if (r.name === 'shortcuts' && window.ShortcutsUI) html = window.ShortcutsUI.view();   // v57 (R18)
    else if (r.name === 'notif' && window.NotifUI) html = window.NotifUI.view();   // v53: Powiadomienia
    else html = viewHome();
    app.innerHTML = html + (S.dp ? viewDatePicker() : '') + (S.toast ? `<div class="toast" role="status">${esc(S.toast)}</div>` : '');
    app.querySelectorAll('[data-scroll]').forEach((el) => {
      if (scrollMem[el.dataset.scroll]) el.scrollTop = scrollMem[el.dataset.scroll];
      // nowy punkt (inna szerokość wykresu) albo pierwsze wejście – najnowszy koniec; inaczej pozycja sprzed odświeżenia
      if (el.dataset.autoend) el.scrollLeft = scrollMem[el.dataset.scroll + ':x'] != null && scrollMem[el.dataset.scroll + ':w'] === el.scrollWidth ? scrollMem[el.dataset.scroll + ':x'] : el.scrollWidth;
    });
    const nb = app.querySelector('.navbar'), on = nb && nb.querySelector('.nb.on');
    if (on && nb.scrollWidth > nb.clientWidth) nb.scrollLeft = on.offsetLeft - (nb.clientWidth - on.offsetWidth) / 2;
    // v52: długi tytuł, który nie mieści się w jednej linii – 18 px (jak w makiecie)
    // jak w makiecie: tytuł od 15 znaków przy pełnym nagłówku (lupa i zębatka) albo tytuł, który się zawija
    app.querySelectorAll('.topbar h1').forEach((h) => { if ((h.textContent.trim().length >= 15 && h.parentElement.querySelector('a[href="#/settings"]')) || h.getBoundingClientRect().height > 34) h.classList.add('fit'); });
  }
  let toastTimer;
  function toast(msg) {
    S.toast = msg; render();
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { S.toast = null; render(); }, 2600);
  }

  // ---------- Ekran główny ----------
  // v57 (przegląd designu, makieta Main v289): karta „Dziś” z czterema liczbami, cienkie „Podsumowanie miesiąca”,
  // kafelki modułów z jedną liczbą zamiast opisu (moduł bez danych – „—”), pasek skrótów nad kartą „Dziś”.
  function homeStats() {
    const T = C.todayKey(), m = T.slice(0, 7), o = {}, F = window.Fin, D = window.Diet;
    const ts = C.forDay(T), tDone = ts.filter((x) => x.done).length;
    o.td = { tasks: ts.length ? tDone + ' z ' + ts.length : '—', meals: '—', acts: '—', spent: F ? F.money(F.sum(F.expIn(T, T))) : '—' };
    o.plan = ts.length ? [tDone + ' z ' + ts.length, C.plural(ts.length, 'zadania zrobionego', 'zadań zrobionych', 'zadań zrobionych')] : ['—', 'brak zadań na dziś'];
    if (D) {
      const p = D.planFor(T), j = D.jday(T), meals = p ? p.meals.filter((x) => x.dish) : [];
      if (meals.length) o.td.meals = meals.filter((x) => j.meals[x.slot] === 'eaten').length + ' z ' + meals.length;
      // v76 (D3): kcal z Polar to spalone, nie zjedzone – kafla nie zasilają
      const b = D.balance(T), plan = meals.reduce((t, x) => t + (x.kcal || 0), 0);
      o.diet = plan ? [Math.round(b.eat + (b.out || 0)) + ' kcal', 'zjedzone z ' + Math.round(plan)] : (b.nEaten || b.nOut) ? [Math.round(b.eat + (b.out || 0)) + ' kcal', 'zjedzone dziś'] : ['—', 'brak jadłospisu na dziś'];
    } else o.diet = ['—', 'brak danych'];
    if (window.TrainRec) { const a = window.TrainRec.forDay(T); if (a.length) o.td.acts = a.filter((x) => x.done).length + ' z ' + a.length; }
    if (F) {
      const v = F.planView(m);
      o.fin = v.plan > 0 ? (v.left >= 0 ? [F.money(v.left), 'zostało w planie'] : [F.money(-v.left), 'ponad plan']) : [F.money(F.sum(F.expIn(m + '-01', T))), 'wydano w tym miesiącu'];
      if (!(v.plan > 0) && !F.expIn(m + '-01', T).length) o.fin = ['—', 'brak wydatków w tym miesiącu'];
      const ex = F.sum(F.expIn(m + '-01', T)), inc = F.sum(F.incIn(m + '-01', T)), r = F.r2(inc - ex);
      o.sum = F.expIn(m + '-01', T).length || F.incIn(m + '-01', T).length ? 'Wynik ' + (r > 0 ? '+' : '') + F.money(r) : 'Wynik —';
    } else { o.fin = ['—', 'brak danych']; o.sum = 'Wynik —'; }
    if (window.Train) {
      const l = window.Train.list().filter((w) => w.d.slice(0, 7) === m);
      o.train = l.length ? [l.length + ' ' + C.plural(l.length, 'trening', 'treningi', 'treningów'), 'ostatni ' + C.dmy(l[0].d).slice(0, 5)] : ['—', 'brak treningów w tym miesiącu'];
      o.sum += ' · ' + l.length + ' ' + C.plural(l.length, 'trening', 'treningi', 'treningów');
    } else o.train = ['—', 'brak danych'];
    if (window.Settle) {
      const r = window.Settle.sum('recv'), w = window.Settle.sum('owe');
      o.settle = r > 0 ? [F ? F.money(r) : r, 'należy Ci się'] : w > 0 ? [F ? F.money(w) : w, 'jesteś winien'] : ['—', 'brak należności i zobowiązań'];
    } else o.settle = ['—', 'brak danych'];
    if (window.Habits) { const h = window.Habits.forDay(T); o.habit = h.length ? [h.filter((x) => window.Habits.isDone(x, T)).length + ' z ' + h.length, C.plural(h.length, 'nawyku dziś', 'nawyków dziś', 'nawyków dziś')] : ['—', 'brak nawyków na dziś']; } else o.habit = ['—', 'brak danych'];
    if (window.Goals) { const n = window.Goals.byStatus('active').length; o.goal = n ? [n + ' ' + C.plural(n, 'aktywny', 'aktywne', 'aktywnych'), 'z limitu ' + window.Goals.LIMIT] : ['—', 'brak aktywnych celów']; } else o.goal = ['—', 'brak danych'];
    return o;
  }
  function viewHome() {
    const T = C.todayKey(), st = homeStats();
    const tile = (cls, href, bg, col, body, name, v) => `<a class="module ${cls}" href="${href}">
          <span class="mhead"><span class="ico" style="background:${bg};color:${col}">${svg(20, 1.8, body)}</span><span class="name">${name}</span></span>
          <span class="mval"><span class="v" style="color:${col}">${esc(v[0])}</span><span class="l">${esc(v[1])}</span></span></a>`;
    const num = (v, l) => `<span class="tdn"><span class="v">${esc(v)}</span><span class="l">${l}</span></span>`;
    return `<main class="screen home">
      <div class="hometop"><div style="display:flex;flex-direction:column;gap:6px">
        <div class="homedate">${esc(dayTitle(T))}</div>
        <h1>MyLife</h1>
      </div>${gearLink('margin-top:-8px')}</div>
      ${window.ShortcutsUI ? window.ShortcutsUI.homeBar() : ''}
      ${window.TodayUI ? `<a class="module tdcard tdbig" href="#/today" aria-label="${esc('Dziś: zadania ' + st.td.tasks + ', posiłki ' + st.td.meals + ', aktywności ' + st.td.acts + ', wydano ' + st.td.spent)}">
        <span class="tdtitle"><span>Dziś</span>${svg(22, 2, '<path d="m9 6 6 6-6 6"></path>')}</span>
        <span class="tdnums">${num(st.td.tasks, 'zadania zrobione')}${num(st.td.meals, 'posiłki zjedzone')}${num(st.td.acts, 'aktywności zrobione')}${num(st.td.spent, 'wydano dziś')}</span></a>` : ''}
      ${window.SummaryUI ? `<a class="module smcard smslim" href="#/summary"><span class="txt"><span class="name">Podsumowanie miesiąca</span><span class="desc">${esc(st.sum)}</span></span><span style="color:var(--muted);flex:none;display:flex">${svg(22, 2, '<path d="m9 6 6 6-6 6"></path>')}</span></a>` : ''}
      <div class="homelbl">Moduły</div>
      <div class="modules grid2 num">
        ${tile('active', '#/plan/' + S.lastPlan, 'var(--accent-bg)', 'var(--accent)', '<rect x="3.5" y="5" width="17" height="15" rx="3"></rect><path d="M8 3v4M16 3v4M3.5 10h17"></path><path d="m9 15 2 2 4-4"></path>', 'Plan dnia', st.plan)}
        ${tile('fin', '#/fin', 'var(--gold-bg)', 'var(--gold)', '<path d="M4 7.5A2.5 2.5 0 0 1 6.5 5H18a2 2 0 0 1 2 2v2"></path><path d="M4 7.5V17a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-6a2 2 0 0 0-2-2H6.5A2.5 2.5 0 0 1 4 7.5Z"></path><circle cx="16" cy="14" r="1"></circle>', 'Finanse', st.fin)}
        ${tile('diet', '#/diet', 'var(--coral-bg)', 'var(--coral)', '<path d="M12 7c-1-2-3-3-5-2.5C4.5 5.2 3.5 8 4 11c.6 4 3.2 8 5.5 8 1 0 1.7-.5 2.5-.5s1.5.5 2.5.5c2.3 0 4.9-4 5.5-8 .5-3-.5-5.8-3-6.5C15 4 13 5 12 7Z"></path><path d="M12 7c0-1.5.7-3 2-4"></path>', 'Dieta', st.diet)}
        ${tile('train', '#/train', 'var(--violet-bg)', 'var(--violet)', window.TrainUI ? window.TrainUI.icon : '', 'Trening', st.train)}
        ${window.SettleUI ? tile('settle', '#/settle', 'var(--green-bg)', 'var(--ok)', window.SettleUI.icon, 'Rozliczenia', st.settle) : ''}
        ${window.HabitsUI ? tile('habit', '#/habits', 'var(--lime-bg)', 'var(--lime)', window.HabitsUI.icon, 'Nawyki', st.habit) : ''}
        ${window.GoalsUI ? tile('goal wide', '#/goals', 'var(--teal-bg)', 'var(--teal)', window.GoalsUI.icon, 'Cele', st.goal) : ''}
      </div>
      <div class="home-foot">${I.lock}<span>Dane tylko na tym telefonie · działa offline</span></div>
    </main>`;
  }

  // ---------- Wspólne części planera ----------
  function planTop() {
    return `<div class="topbar">${navBtns()}<h1>Planer dnia</h1>${gearLink('margin-left:auto')}</div>`;
  }
  function seg(active) {
    const b = (v, label) => v === active ? `<div class="on" aria-current="page">${label}</div>` : `<a href="#/plan/${v}" data-nav="replace">${label}</a>`;
    return `<nav class="seg" aria-label="Widok">${b('day', 'Dzień')}${b('week', 'Tydzień')}${b('month', 'Miesiąc')}</nav>`;
  }
  const addFooter = () => `<div class="footbar"><button class="primary" data-a="new">${I.plusM}<span>Dodaj zadanie</span></button></div>`;

  // ---------- Dzień ----------
  function viewDay() {
    const k = S.sel, today = C.todayKey(), mon = C.mondayOf(k);
    let strip = '';
    for (let i = 0; i < 7; i++) {
      const dk = C.addDays(mon, i), d = C.parse(dk);
      const cls = [dk === k ? 'sel' : '', dk === today ? 'today' : ''].join(' ');
      strip += `<button class="${cls}" data-a="pick" data-k="${dk}" aria-label="${esc(dayTitle(dk))}"${dk === k ? ' aria-current="date"' : ''}><span class="d">${C.DAY_SHORT[d.getDay()]}</span><span class="n">${d.getDate()}</span></button>`;
    }
    const items = C.forDay(k), acts = actsFor(k), habs = habsFor(k), habDone = habs.length > 0 && habs.every((h) => window.Habits.isDone(h, k));
    const gls = goalsFor(k), glDone = gls.length > 0 && gls.every((x) => x.done);
    const n = items.filter((x) => x.done).length;   // v64 (PL6): liczniki obejmują tylko zadania
    const isMove = S.undo && S.undo.kind === 'move';
    const extra = isMove ? ' · przełożono na ' + S.undo.text : (S.undo && S.undo.text ? ' · ' + S.undo.text : '');
    const summary = C.tasksWord(items.length) + ' · ' + n + ' ' + C.plural(n, 'wykonane', 'wykonane', 'wykonanych') + extra;
    let pill = '';
    if (S.undo) pill = `<button class="pillbtn" data-a="undo" aria-label="${isMove ? 'Cofnij przełożenie zadania' : S.undo.kind === 'sub' ? 'Cofnij usunięcie podzadania' : 'Cofnij usunięcie zadania'}"><span class="pill">${I.undo}<span>Cofnij</span></span></button>`;
    else if (k !== today) pill = `<button class="pillbtn" data-a="pick" data-k="${today}"><span class="pill">${I.arrow}<span>Dziś</span></span></button>`;
    const taskRow = (x) => {
      const t = x.task;
      return `<div class="row-wrap${modCls(t)}" data-id="${t.id}" data-k="${x.k}" data-done="${x.done ? 1 : 0}">
        <div class="row-del" aria-hidden="true">${I.trash}<span class="lbl">Usuń</span></div>
        <div class="row-move" aria-hidden="true"><span class="lbl">Przełóż</span>${I.moveCal}</div>
        <div class="row${x.done ? ' done' : ''}" data-swipe>
          <button class="grip" data-grip="${t.id}" aria-label="Zmień kolejność: ${esc(t.title)}" aria-describedby="grip-help">${I.grip}</button>
          <button class="body" data-a="edit" data-id="${t.id}" data-k="${x.k}" aria-label="Edytuj zadanie: ${esc(t.title)}${t.time ? ', ' + t.time : ''}"><span class="tirow">${calMark(t)}<span class="title one">${esc(t.title)}</span></span>${srcOf(t) ? `<span class="srcrow">${srcPill(t)}</span>` : ''}${tLine(t)}${repLine(t)}</button>
          ${subToggle(t, x.k, 'd')}
          <button class="check${lockCls(x.k)}" data-a="done" data-id="${t.id}" data-k="${x.k}" aria-pressed="${x.done}"${lockAttr(x.k)} aria-label="${x.done ? 'Oznacz jako niewykonane' : 'Oznacz jako wykonane'}: ${esc(t.title)}${lockTxt(x.k)}"><span class="box">${x.done ? I.check : ''}</span></button>
        </div>${subOpenFor(t, x.k, 'd') ? subPanel(t, x.k) : ''}</div>`;
    };
    // v20: aktywności po zadaniach; v50 (makieta): aktywności z uchwytem – wspólna kolejność dnia z zadaniami (db.order: id zadania albo „a:<id>”).
    const ord = C.dayOrder(k), opos = (id) => { const i = ord.indexOf(id); return i < 0 ? Infinity : i; };
    const merged = (done) => items.filter((x) => x.done === done).map((x, i) => ({ id: x.task.id, i, html: () => taskRow(x) }))
      .concat(acts.filter((x) => !!x.done === done).map((x, i) => ({ id: 'a:' + x.a.id, i: 1000 + i, html: () => actRow(x, k) })))
      .concat(habs.length && habDone === done ? [{ id: 'hab', i: 2000, html: () => habRow(habs, k) }] : [])
      .concat(gls.length && glDone === done ? [{ id: 'goal', i: 2001, html: () => goalRow(gls, k) }] : [])
      .map((e) => Object.assign(e, { p: opos(e.id) }))
      .sort((a, b) => (a.p !== b.p ? a.p - b.p : a.i - b.i));
    const rows = merged(false).map((e) => e.html()).join('') + merged(true).map((e) => e.html()).join('');
    return `<main class="screen">${planTop()}
      <div class="head-pad">${seg('day')}
        <div class="strip" data-strip>${strip}</div>
        <div class="wkrow"><span>${esc(C.dmy(mon) + ' – ' + C.dmy(C.addDays(mon, 6)))}</span>${mon !== C.mondayOf(today) ? '<button class="wkback" data-a="pick" data-k="' + today + '">Wróć do bieżącego tygodnia</button>' : ''}</div>
        <div class="dayhead"><div class="t">${esc(dayTitle(k))}</div>${pill}</div>
        <div class="sub">${esc(summary)}</div>
      </div>
      <div class="list" data-scroll="day" data-list="${k}">${rows || `<p class="empty">Brak zadań na ten dzień.<br>Dodaj pierwsze poniżej.</p>`}</div>
      <span id="grip-help" class="sr-only">Przeciągnij albo użyj strzałek w górę i w dół, aby przenieść zadanie.</span>
      <div class="footbar">
        <label class="sr-only" for="quick">Szybko dodaj zadanie</label>
        <input id="quick" class="quick" type="text" maxlength="${TITLE_MAX}" enterkeyhint="done" autocomplete="off" placeholder="${k === today ? 'Szybko dodaj zadanie na dziś' : 'Szybko dodaj zadanie na ten dzień'}">
        <button class="plus" data-a="new" aria-label="Dodaj zadanie ze szczegółami">${I.plus}</button>
      </div>
      ${S.sheet ? viewSheet() : ''}
      ${S.del ? viewDelSheet() : ''}${S.sdel ? viewSubDelSheet() : ''}${window.SettleUI ? window.SettleUI.dueOverlay() : ''}
    </main>`;
  }

  // v64 (PL7): Tydzień i Miesiąc w tej samej kolejności co widok Dzień (zadania i aktywności razem, wykonane na końcu).
  function dayOrdered(k, items, acts) {
    const ord = C.dayOrder(k), opos = (id) => { const i = ord.indexOf(id); return i < 0 ? Infinity : i; };
    const part = (done) => items.filter((x) => x.done === done).map((x, i) => ({ x, act: false, p: opos(x.task.id), i }))
      .concat(acts.filter((x) => !!x.done === done).map((x, i) => ({ x, act: true, p: opos('a:' + x.a.id), i: 1000 + i })))
      .sort((a, b) => (a.p !== b.p ? a.p - b.p : a.i - b.i));
    return part(false).concat(part(true));
  }

  // ---------- Panel „Usuń zadanie cykliczne” ----------
  function viewDelSheet() {
    const sd = S.del, t = C.get(sd.id);
    if (!t) { S.del = null; return ''; }
    const one = sd.mode === 'one';
    const opt = (mode, title, sub) => `<button class="sheet-opt${sd.mode === mode ? ' on' : ''}${mode === 'all' ? ' danger' : ''}" role="radio" aria-checked="${sd.mode === mode}" data-a="dmode" data-v="${mode}">
        <span class="dot"></span><span style="display:flex;flex-direction:column;gap:2px"><span style="font-size:15px;font-weight:600">${title}</span><span style="font-size:13px;color:var(--muted)">${esc(sub)}</span></span></button>`;
    const anim = sd.anim ? ' anim' : ''; sd.anim = false;
    return `<div class="sheet-wrap${anim}">
      <button class="sheet-scrim" data-a="dclose" aria-label="Zamknij okno usuwania"></button>
      <div class="sheet" role="dialog" aria-modal="true" aria-label="Usuń zadanie cykliczne">
        <div class="grab" aria-hidden="true"></div>
        <div style="display:flex;flex-direction:column;gap:3px">
          <h2>Usuń zadanie</h2>
          <div style="font-size:13px;color:var(--muted)">${esc(t.title + ' · ' + C.repeatLabel(t))}</div>
        </div>
        <div role="radiogroup" aria-label="Zakres usuwania" style="display:flex;flex-direction:column;gap:12px">
          ${opt('one', 'Tylko ten termin', 'Pozostałe terminy zostają')}
          ${opt('all', 'Cały cykl', 'od ' + C.dmy(C.fromDay(sd.k)) + ' do końca cyklu – wcześniejsze bez zmian')}
        </div>
        <div style="display:flex;gap:10px;margin-top:2px">
          <button class="btn-cancel" data-a="dclose">Anuluj</button>
          <button class="primary danger" data-a="dok">${one ? 'Usuń ten termin' : 'Usuń cały cykl'}</button>
        </div>
      </div>
    </div>`;
  }

  // ---------- v41 (makieta v199): okno „Usuń podzadanie” (zadanie cykliczne) ----------
  function askSubDel(id, sid, k, from) { S.sdel = { anim: true, id, sid: String(sid), k, from, mode: 'day' }; render(); }
  function viewSubDelSheet() {
    const q = S.sdel, t = q && C.get(q.id), u = t && (t.subs || []).find((x) => x.id === q.sid);
    if (!u) { S.sdel = null; return ''; }
    const opt = (mode, title, sub) => `<button class="sheet-opt${q.mode === mode ? ' on' : ''}${mode === 'all' ? ' danger' : ''}" role="radio" aria-checked="${q.mode === mode}" data-a="subdlgmode" data-v="${mode}">
        <span class="dot"></span><span style="display:flex;flex-direction:column;gap:2px"><span style="font-size:15px;font-weight:600">${title}</span><span style="font-size:13px;color:var(--muted)">${esc(sub)}</span></span></button>`;
    const anim = q.anim ? ' anim' : ''; q.anim = false;
    return `<div class="sheet-wrap${anim}">
      <button class="sheet-scrim" data-a="subdlgclose" aria-label="Zamknij okno usuwania podzadania"></button>
      <div class="sheet" role="dialog" aria-modal="true" aria-label="Usuń podzadanie">
        <div class="grab" aria-hidden="true"></div>
        <div style="display:flex;flex-direction:column;gap:3px">
          <h2>Usuń podzadanie</h2>
          <div style="font-size:13px;color:var(--muted)">${esc(u.title + ' · ' + t.title + ' · ' + C.repeatLabel(t))}</div>
        </div>
        <div role="radiogroup" aria-label="Zakres usuwania" style="display:flex;flex-direction:column;gap:12px">
          ${opt('day', 'Tylko z tego dnia', C.dmy(q.k) + ' – w pozostałych terminach zostaje')}
          ${opt('all', 'Z całego cyklu', 'od ' + C.dmy(C.fromDay(q.k)) + ' do końca cyklu – wcześniejsze bez zmian')}
        </div>
        <div style="display:flex;gap:10px;margin-top:2px">
          <button class="btn-cancel" data-a="subdlgclose">Anuluj</button>
          <button class="primary danger" data-a="subdlgok">${q.mode === 'all' ? 'Usuń z całego cyklu' : 'Usuń z tego dnia'}</button>
        </div>
      </div>
    </div>`;
  }

  // ---------- v64: okno „Dodaj podzadanie” (zadanie cykliczne) ----------
  function viewSubAddSheet() {
    const q = S.sadd, t = q && C.get(q.id);
    if (!t) { S.sadd = null; return ''; }
    const opt = (mode, title, sub) => `<button class="sheet-opt${q.mode === mode ? ' on' : ''}" role="radio" aria-checked="${q.mode === mode}" data-a="saddmode" data-v="${mode}">
        <span class="dot"></span><span style="display:flex;flex-direction:column;gap:2px"><span style="font-size:15px;font-weight:600">${title}</span><span style="font-size:13px;color:var(--muted)">${esc(sub)}</span></span></button>`;
    const anim = q.anim ? ' anim' : ''; q.anim = false;
    return `<div class="sheet-wrap${anim}">
      <button class="sheet-scrim" data-a="saddclose" aria-label="Zamknij okno dodawania podzadania"></button>
      <div class="sheet" role="dialog" aria-modal="true" aria-label="Dodaj podzadanie">
        <div class="grab" aria-hidden="true"></div>
        <div style="display:flex;flex-direction:column;gap:3px">
          <h2>Dodaj podzadanie</h2>
          <div style="font-size:13px;color:var(--muted)">${esc(q.title + ' · ' + t.title + ' · ' + C.repeatLabel(t))}</div>
        </div>
        <div role="radiogroup" aria-label="Zakres dodawania" style="display:flex;flex-direction:column;gap:12px">
          ${opt('day', 'Tylko do tego terminu', C.dmy(q.k) + ' – w innych terminach go nie będzie')}
          ${opt('from', 'Do tego i przyszłych terminów', 'od ' + C.dmy(C.fromDay(q.k)) + ' – wcześniejsze bez zmian')}
        </div>
        <div style="display:flex;gap:10px;margin-top:2px">
          <button class="btn-cancel" data-a="saddclose">Anuluj</button>
          <button class="primary" data-a="saddok">Dodaj podzadanie</button>
        </div>
      </div>
    </div>`;
  }
  // Podzadanie cyklu dodane tylko do jednego terminu usuwa się od razu, bez pytania o zakres.
  const askScope = (t, sid) => C.isRecurring(t) && !(t.subs || []).some((x) => x.id === sid && x.on);

  // ---------- Panel „Przełóż zadanie” ----------
  function longDay(k) { return C.dmy(k); }
  function viewSheet() {
    const sh = S.sheet, t = C.get(sh.id);
    if (!t) { S.sheet = null; return ''; }
    const today = C.todayKey();
    const tomorrow = C.addDays(sh.k < today ? today : sh.k, 1);
    sh.tomorrow = tomorrow;
    const future = sh.k > today;   // v64 (PL9): termin w przyszłości – tylko „Inna data”
    if (future) sh.mode = 'other';
    const other = sh.mode === 'other';
    const td = C.parse(tomorrow);
    let cal = '';
    if (other) {
      const [y, m] = sh.month.split('-').map(Number);
      const first = y + '-' + C.pad(m) + '-01';
      const lead = (C.dow(first) + 6) % 7;
      let cells = '<div style="height:40px"></div>'.repeat(lead);
      const minMonth = today.slice(0, 7);
      for (let d = 1; d <= C.daysInMonth(y, m - 1); d++) {
        const k = y + '-' + C.pad(m) + '-' + C.pad(d);
        if (k < today || k === sh.k) cells += `<div class="cal-off" aria-hidden="true">${d}</div>`;
        else cells += `<button class="cal-day${sh.pick === k ? ' on' : ''}" data-a="spick" data-k="${k}" aria-pressed="${sh.pick === k}" aria-label="${esc(longDay(k))}"><span>${d}</span></button>`;
      }
      cal = `<div class="cal">
        <div class="navrow">
          <button class="iconbtn soft" data-a="smonth" data-d="-1" aria-label="Poprzedni miesiąc"${sh.month <= minMonth ? ' disabled' : ''}>${I.prev}</button>
          <div style="font-family:var(--display);font-size:16px;font-weight:600">${C.MONTH_NOM[m - 1]} ${y}</div>
          <button class="iconbtn soft" data-a="smonth" data-d="1" aria-label="Następny miesiąc">${I.next}</button>
        </div>
        <div class="dow-row" aria-hidden="true"><div>PN</div><div>WT</div><div>ŚR</div><div>CZ</div><div>PT</div><div>SB</div><div>ND</div></div>
        <div class="cal-grid">${cells}</div>
      </div>`;
    }
    const okDisabled = other && !sh.pick;
    const okLabel = other ? (sh.pick ? 'Przełóż na ' + longDay(sh.pick) : 'Wybierz datę') : 'Przełóż na jutro';
    const opt = (mode, title, sub) => `<button class="sheet-opt${sh.mode === mode ? ' on' : ''}" role="radio" aria-checked="${sh.mode === mode}" data-a="smode" data-v="${mode}">
        <span class="dot"></span><span style="display:flex;flex-direction:column;gap:2px"><span style="font-size:15px;font-weight:600">${title}</span><span style="font-size:13px;color:var(--muted)">${esc(sub)}</span></span></button>`;
    const anim = sh.anim ? ' anim' : ''; sh.anim = false;
    return `<div class="sheet-wrap${anim}">
      <button class="sheet-scrim" data-a="sclose" aria-label="Zamknij okno przekładania"></button>
      <div class="sheet" role="dialog" aria-modal="true" aria-label="Przełóż zadanie">
        <div class="grab" aria-hidden="true"></div>
        <div style="display:flex;flex-direction:column;gap:3px">
          <h2>Przełóż zadanie</h2>
          <div style="font-size:13px;color:var(--muted)">${esc(t.title)}${C.isRecurring(t) ? ' · tylko ten termin' : ''}</div>
        </div>
        <div role="radiogroup" aria-label="Nowy termin" style="display:flex;flex-direction:column;gap:12px">
          ${future ? '' : opt('tomorrow', 'Jutro', C.DAY_NAME[td.getDay()].toLowerCase() + ', ' + longDay(tomorrow))}
          ${opt('other', 'Inna data', sh.pick ? longDay(sh.pick) : 'wybierz w kalendarzu')}
        </div>
        ${cal}
        <div style="display:flex;gap:10px;margin-top:2px">
          <button class="btn-cancel" data-a="sclose">Anuluj</button>
          <button class="primary" data-a="sok"${okDisabled ? ' disabled' : ''}>${esc(okLabel)}</button>
        </div>
      </div>
    </div>`;
  }

  // ---------- Tydzień ----------
  function viewWeek() {
    const mon = C.mondayOf(S.sel), sun = C.addDays(mon, 6), today = C.todayKey();
    const a = C.parse(mon), b = C.parse(sun);
    const range = a.getMonth() === b.getMonth()
      ? C.dmy(mon) + ' – ' + C.dmy(sun)
      : C.dmy(mon) + ' – ' + C.dmy(sun);
    const wk = C.isoWeek(mon);
    const days = [];
    let total = 0;
    for (let i = 0; i < 7; i++) { const k = C.addDays(mon, i); const it = C.forDay(k), ac = actsFor(k); total += it.length; days.push({ k, it, ac }); }
    const allOpen = days.every((d) => S.weekOpen[d.k]);
    const cards = days.map(({ k, it, ac }) => {
      const d = C.parse(k), open = !!S.weekOpen[k], nAll = it.length + ac.length;
      const ordered = dayOrdered(k, it, ac);
      const names = ordered.map((e) => ({ t: e.act ? e.x.a.name : e.x.task.title, done: e.x.done }));
      const badge = `<div class="dbadge${k === today ? ' today' : ''}"><div class="d">${C.DAY_SHORT[d.getDay()]}</div><div class="n">${d.getDate()}</div></div>`;
      let lines;
      if (open) lines = `<div style="font-size:14px;font-weight:500;padding-top:8px">${C.tasksWord(it.length)}</div>`;
      else if (!nAll) lines = `<div style="font-size:14px;color:var(--muted);padding-top:8px">Brak zadań</div>`;
      else {
        lines = names.slice(0, 2).map((x) => `<div class="wline${x.done ? ' done' : ''}"><div class="nm">${esc(x.t)}</div></div>`).join('');
        if (nAll > 2) lines += `<div class="more">+${nAll - 2} więcej</div>`;
      }
      const actItem = (x) => `<div class="subwrap"><div class="subline"><button class="witem${x.done ? ' done' : ''}" data-a="actopen" data-id="${x.a.id}"><div class="c"><div class="ti">${esc(x.a.name)}</div>${actRep(x.a)}</div></button></div></div>`;
      const taskItem = (x) => `<div class="subwrap"><div class="subline"><button class="witem${x.done ? ' done' : ''}" data-a="edit" data-id="${x.task.id}" data-k="${x.k}"><div class="c"><div class="tirow"><div class="ti">${esc(x.task.title)}</div>${srcPill(x.task)}${calMark(x.task)}</div>${tLine(x.task)}${repLine(x.task)}</div></button>${subToggle(x.task, x.k, 'w')}</div>${subOpenFor(x.task, x.k, 'w') ? subPreview(x.task, x.k) : ''}</div>`;
      const items = open ? `<div class="items">${nAll ? ordered.map((e) => (e.act ? actItem(e.x) : taskItem(e.x))).join('') : '<div style="font-size:13px;color:var(--muted)">Brak zadań</div>'}</div>` : '';
      return `<div class="wday"><div class="top">
          <button class="open" data-a="openday" data-k="${k}" aria-label="Otwórz dzień: ${esc(dayTitle(k))}">${badge}</button>
          <button class="tog" data-a="wtoggle" data-k="${k}" aria-expanded="${open}" aria-label="${open ? 'Zwiń zadania' : 'Rozwiń wszystkie zadania'}: ${esc(dayTitle(k))}">
            <div class="lines">${lines}</div><div class="chev">${open ? I.up : I.down}</div>
          </button></div>${items}</div>`;
    }).join('');
    return `<main class="screen">${planTop()}
      <div class="head-pad tight">${seg('week')}
        <div class="navrow">
          <button class="iconbtn soft" data-a="shift" data-d="-7" aria-label="Poprzedni tydzień">${I.prev}</button>
          <div class="mid"><div class="big">${esc(range)}</div><div class="small">Tydzień ${wk.week} · ${wk.year}</div></div>
          <button class="iconbtn soft" data-a="shift" data-d="7" aria-label="Następny tydzień">${I.next}</button>
        </div>
        <div class="navrow">
          <div class="sub">7 dni · ${C.tasksWord(total)}</div>
          <button class="pillbtn" style="margin:0" data-a="wall"><span class="pill">${I.expand}<span>${allOpen ? 'Zwiń wszystko' : 'Rozwiń wszystko'}</span></span></button>
        </div>
      </div>
      <div class="week-list" data-scroll="week">${cards}</div>
      ${addFooter()}
    </main>`;
  }

  // ---------- Miesiąc ----------
  function viewMonth() {
    const today = C.todayKey();
    if (!S.monthCursor) S.monthCursor = S.sel.slice(0, 7);
    const [y, m] = S.monthCursor.split('-').map(Number);
    const first = y + '-' + C.pad(m) + '-01';
    if (S.sel.slice(0, 7) !== S.monthCursor) S.sel = today.slice(0, 7) === S.monthCursor ? today : first;
    const start = C.mondayOf(first);
    const dim = C.daysInMonth(y, m - 1);
    const last = y + '-' + C.pad(m) + '-' + C.pad(dim);
    const end = C.addDays(C.mondayOf(last), 6);
    let cells = '';
    for (let k = start; k <= end; k = C.addDays(k, 1)) {
      const d = C.parse(k), inMonth = k.slice(0, 7) === S.monthCursor;
      // v9: jedna kropka, gdy są zadania do zrobienia; dzień przed dziś z niewykonanymi zadaniami – czerwony (zaległe).
      const its = C.forDay(k), ac = actsFor(k), n = its.length + ac.length, open = its.some((x) => !x.done) || ac.some((x) => !x.done);
      const late = inMonth && open && k < today;
      const cls = [!inMonth ? 'muted' : k === today ? 'today' : '', inMonth && k === S.sel && k !== today ? 'sel' : '', late ? 'late' : ''].join(' ');
      const dots = open ? '<i></i>' : '';
      const st = !n ? '' : late ? ', zaległe zadania' : open ? ', do zrobienia' : ', wszystko wykonane';
      cells += `<button class="mcell ${cls}" data-a="mpick" data-k="${k}" aria-label="${C.dmy(k)}, ${C.tasksWord(its.length)}${st}"${k === S.sel ? ' aria-current="date"' : ''}><span class="num">${d.getDate()}</span><span class="dots">${dots}</span></button>`;
    }
    const items = C.forDay(S.sel), macts = actsFor(S.sel);
    const actItem = (x) => `<div class="subwrap"><div class="subline"><button class="mitem${x.done ? ' done' : ''}" data-a="actopen" data-id="${x.a.id}" aria-label="${esc(x.a.name)}, aktywność${x.done ? ', wykonane' : ''}"><span class="mchk" aria-hidden="true">${x.done ? I.check : ''}</span><div class="c"><div class="ti">${esc(x.a.name)}</div>${actRep(x.a)}</div></button></div></div>`;
    const nAll = items.length + macts.length, nDone = items.filter((x) => x.done).length;
    const taskItem = (x) => `<div class="subwrap"><div class="subline"><button class="mitem${x.done ? ' done' : ''}" data-a="edit" data-id="${x.task.id}" data-k="${x.k}" aria-label="${esc(x.task.title)}${x.done ? ', wykonane' : ''}"><span class="mchk" aria-hidden="true">${x.done ? I.check : ''}</span><div class="c"><div class="tirow"><div class="ti">${esc(x.task.title)}</div>${srcPill(x.task)}${calMark(x.task)}</div>${tLine(x.task)}${repLine(x.task)}</div></button>${subToggle(x.task, x.k, 'm')}</div>${subOpenFor(x.task, x.k, 'm') ? `<div style="padding-left:32px">${subPreview(x.task, x.k)}</div>` : ''}</div>`;
    const list = nAll
      ? dayOrdered(S.sel, items, macts).map((e) => (e.act ? actItem(e.x) : taskItem(e.x))).join('')
      : '<div style="font-size:14px;color:var(--muted)">Brak zadań tego dnia. Dodaj je przyciskiem „Dodaj zadanie”.</div>';
    return `<main class="screen">${planTop()}
      <div class="mscroll" data-scroll="mcal"><div class="head-pad tight">${seg('month')}
        <div class="navrow">
          <button class="iconbtn soft" data-a="mshift" data-d="-1" aria-label="Poprzedni miesiąc">${I.prev}</button>
          <div class="big l" style="font-family:var(--display);font-size:20px;font-weight:600">${C.MONTH_NOM[m - 1]} ${y}</div>
          <button class="iconbtn soft" data-a="mshift" data-d="1" aria-label="Następny miesiąc">${I.next}</button>
        </div>
        <div class="dow-row" aria-hidden="true"><div>PN</div><div>WT</div><div>ŚR</div><div>CZ</div><div>PT</div><div>SB</div><div>ND</div></div>
        <div class="mgrid">${cells}</div>
        <div class="mlegend"><span><i class="ld"></i>do zrobienia</span><span><i class="ll"></i>zaległe zadania</span></div>
      </div>
      <div class="month-panel" data-scroll="month"><div class="card">
        <div class="hdr"><div class="t">${esc(dayTitle(S.sel))}</div><div class="c">${items.length ? nDone + ' z ' + items.length + ' wykonane' : C.tasksWord(0)}</div></div>
        <button class="pillbtn" style="align-self:flex-start;margin:-8px 0 -10px 0" data-a="openday" data-k="${S.sel}"><span class="pill">${I.arrow}<span>Otwórz ten dzień</span></span></button>
        ${list}
      </div></div></div>
      ${addFooter()}
    </main>`;
  }

  // ---------- Nowe / edytuj zadanie ----------
  function ensureDraft(arg) {
    if (arg === 'new') {
      if (!S.draft || S.draft.id) { S.draft = C.blankTask(S.sel); S.ui = {}; }
    } else if (!S.draft || S.draft.id !== arg) {
      const t = C.get(arg);
      if (!t) { S.draft = null; return false; }
      S.draft = JSON.parse(JSON.stringify(t)); S.ui = {};
    }
    return true;
  }
  // v77: bez godziny – przycisk „Dodaj godzinę”; pole pokazuje się po dotknięciu albo gdy zadanie ma już godzinę.
  // W zadaniu pobranym z Kalendarza Google godziny nie da się usunąć.
  function timeCard(d, fromCalD) {
    const hint = fromCalD ? 'Wydarzenie z Kalendarza Google. Zmiany wyślemy do Google przy następnej synchronizacji.' : 'Bez godziny zadanie trwa cały dzień. Zadanie z godziną trafia do Kalendarza Google, gdy synchronizacja jest włączona.';
    // v78 (Planer 1): pole pokazuje się dopiero, gdy zegar zwróci godzinę – anulowanie i wyczyszczenie zostawiają przycisk.
    // Po dotknięciu przycisku w karcie jest niewidoczne pole, na którym otwiera się zegar.
    if (!d.time && !S.ui.time) return `<div class="panel tmcard">
          <button type="button" class="select tmadd" data-a="ftimeadd">${I.plus}<span>Dodaj godzinę</span></button>
          ${S.ui.pick ? '<input id="godzina" class="tmghost" type="time" value="" data-in="time" tabindex="-1" aria-hidden="true">' : ''}
          <div class="para tmhint">${hint}</div>
        </div>`;
    return `<div class="panel tmcard">
          <div class="tmhead"><label class="eyebrow" for="godzina">Godzina</label>${fromCalD ? '' : '<button type="button" class="tmclr" data-a="ftimeclr">Usuń godzinę</button>'}</div>
          <input id="godzina" class="finput tminput" type="time" value="${esc(d.time || '')}" data-in="time" aria-label="Godzina zadania">
          <div class="para tmhint">${hint}</div>
        </div>`;
  }
  // v78 (Planer 1): pusta wartość z zegara (wyczyszczenie) nie usuwa godziny – zostaje poprzednia;
  // godzinę usuwa tylko „Usuń godzinę”.
  function setTime(d, el) {
    if (/^([01]\d|2[0-3]):[0-5]\d$/.test(el.value)) d.time = el.value;
    else if (d.time) el.value = d.time;
  }
  function viewForm(arg) {
    if (!ensureDraft(arg)) return `<main class="screen"><div class="topbar">${navBtns()}<h1>Nie ma takiego zadania</h1></div></main>`;
    const d = S.draft, editing = !!d.id, fromCalD = !!(window.GCal && window.GCal.fromCal(d));
    const rt = d.repeat.type;
    const repLabel = rt === 'custom' ? C.customShort(d.repeat, d.date) : { none: 'Nie powtarzaj', daily: 'Codziennie', weekly: 'Co tydzień', monthly: 'Co miesiąc' }[rt];
    const repOpen = !!S.ui.rep;
    const presets = [['none', 'Nie powtarzaj'], ['daily', 'Codziennie'], ['weekly', 'Co tydzień'], ['monthly', 'Co miesiąc']];
    return `<main class="screen">
      <div class="topbar">${navBtns('Zamknij bez zapisywania', 'cancel', I.close)}<h1>${editing ? 'Edytuj zadanie' : 'Nowe zadanie'}</h1>${gearLink('margin-left:auto')}</div>
      <div class="form" data-scroll="form">
        <div class="field"><label class="eyebrow" for="tytul">Tytuł</label>
          <input id="tytul" class="title-input" type="text" maxlength="${TITLE_MAX}" autocomplete="off" placeholder="Co masz do zrobienia?" value="${esc(d.title)}" data-in="title"></div>
        <div class="group">
          <button type="button" class="datecard dcbtn" data-a="fdate" aria-haspopup="dialog" aria-label="${esc('Data zadania: ' + calFmt(d.date) + '. Zmień dzień')}"><div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:6px;text-align:left"><div class="eyebrow">${C.isRecurring(d) ? 'Data (początek)' : 'Data'}</div><div class="v">${esc(relDate(d.date))}</div></div>
            <span class="dcchg">Zmień dzień${svg(16, 2, '<rect x="3.5" y="5" width="17" height="15" rx="3"></rect><path d="M8 3v4M16 3v4M3.5 10h17"></path>')}</span></button>
        </div>
        ${timeCard(d, fromCalD)}
        ${fromCalD ? `<div class="panel"><div class="eyebrow">Powtarzanie</div><div class="hint">${I.calS}<span>Wydarzenie z Kalendarza Google – powtarzanie zmienisz w Google.</span></div></div>` : `<div class="panel">
          <div class="eyebrow">Powtarzanie</div>
          <div style="display:flex;flex-direction:column;gap:6px">
            <button class="select" data-a="replist" aria-haspopup="listbox" aria-expanded="${repOpen}"><span>${esc(repLabel)}</span><span style="color:var(--muted);display:flex">${repOpen ? I.up : I.down}</span></button>
            ${repOpen ? `<div class="options" role="listbox" aria-label="Powtarzanie">
              ${presets.map(([id, l]) => `<button role="option" aria-selected="${rt === id}" data-a="reppick" data-v="${id}"><span class="${rt === id ? 'on' : ''}">${l}</span>${rt === id ? `<span style="color:var(--accent);display:flex">${I.checkO}</span>` : ''}</button>`).join('')}
              <button class="link" data-a="custom"><span>${rt === 'custom' ? 'Własne: ' + esc(repLabel) : 'Własne…'}</span><span style="display:flex">${I.chevRS}</span></button>
            </div>` : ''}
          </div>
          <div class="hint">${I.repeatM}<span>${esc(C.repeatSummary(d))}</span></div>
        </div>`}
        ${subCard(d, editing)}
        <div class="field"><label class="eyebrow" for="notatka">Notatka</label>
          <textarea id="notatka" class="note-input" placeholder="Opcjonalnie" data-in="note">${esc(d.note)}</textarea></div>
      </div>
      <div class="footbar">${editing
        ? `<div style="flex:1;display:flex;flex-direction:column;gap:10px">
            <button class="btn-del" data-a="delete">${I.trashS}<span>Usuń zadanie</span></button>
            <button class="primary" style="flex:none" data-a="save">Zapisz zmiany</button></div>`
        : `<button class="primary" data-a="save">Zapisz zadanie</button>`}</div>
      ${S.del ? viewDelSheet() : ''}${S.sdel ? viewSubDelSheet() : ''}${S.sadd ? viewSubAddSheet() : ''}
      ${window.SettleUI ? window.SettleUI.dueOverlay() : ''}
    </main>`;
  }

  // Karta „Podzadania” (v13): Nowe zadanie – lista zapisywana razem z zadaniem;
  // Edytuj zadanie – dodatkowo „wykonane”, a każda zmiana zapisuje się od razu.
  function subCard(d, editing) {
    // v63 (NW9): w zadaniu jednorazowym odhaczenia są pod zapisanym terminem do „Zapisz zmiany” – okno czyta je stamtąd także po zmianie daty.
    const sv = editing ? C.get(d.id) : null;
    const fk = !editing ? null : sv && !C.isRecurring(sv) && !C.isRecurring(d) ? sv.date : occKey(d);
    // v62 (NW7, decyzja 2A): o blokadzie podzadań decyduje zapisany termin – data zmieniona w formularzu liczy się po „Zapisz zmiany”.
    const lk = editing ? occKey(C.get(d.id) || d) : null;
    // v41 (makieta v199): bez podzadań ukrytych w edytowanym dniu; kolejność uchwytem (wspólna dla całego zadania)
    const list = editing ? C.subsFor(d, fk) : (d.subs || []).map((x) => ({ id: x.id, title: x.title, done: false }));
    const fid = editing ? d.id : 'draft';
    const n = list.length, dn = list.filter((x) => x.done).length;
    const head = !n ? '' : editing ? 'wykonane ' + dn + ' z ' + n + (C.isRecurring(d) ? ' · ' + relDate(fk) : '') : n + ' ' + C.plural(n, 'podzadanie', 'podzadania', 'podzadań');
    const draft = S.ui.subDraft || '';
    return `<div class="panel subcard${editing ? modCls(d) : ''}">
        <div class="subhead"><div class="eyebrow">Podzadania</div><div class="cnt">${esc(head)}</div></div>
        ${n ? '' : '<div class="empty-s">Brak podzadań. Dodaj pierwsze poniżej.</div>'}
        <div class="subflist">${list.map((u, i) => `<div class="subsw" data-subsw="${u.id}" data-id="${fid}"><div class="subrow${u.done ? ' done' : ''}" data-sid="${u.id}">
          <button class="subgrip" data-sgrip="${u.id}" data-id="${fid}" aria-label="Zmień kolejność: ${esc(u.title)} (${i + 1} z ${n})" aria-describedby="subgrip-hint">${I.grip}</button>
          ${editing ? `<button class="subchk${lockCls(lk)}" data-a="fsubdone" data-sid="${u.id}" aria-pressed="${u.done}"${lockAttr(lk)} aria-label="${u.done ? 'Oznacz jako niewykonane' : 'Oznacz jako wykonane'}: ${esc(u.title)}${lockTxt(lk)}"><span class="box">${u.done ? I.check : ''}</span></button>` : `<span class="num" aria-hidden="true">${i + 1}</span>`}
          <div class="st">${esc(u.title)}</div>
          <button class="subdel" data-a="fsubdel" data-sid="${u.id}" aria-label="Usuń podzadanie: ${esc(u.title)}">${I.trashS}</button></div></div>`).join('')}</div>
        ${n > 1 ? '<span id="subgrip-hint" hidden>Przeciągnij albo użyj strzałek w górę i w dół, aby zmienić kolejność podzadań.</span>' : ''}
        <div class="subadd"><input id="subnew" type="text" maxlength="60" autocomplete="off" enterkeyhint="done" aria-label="Nowe podzadanie" placeholder="Dodaj podzadanie" value="${esc(draft)}" data-in="subdraft">
          <button id="subaddbtn" class="subplus${draft.trim() ? ' on' : ''}" data-a="fsubadd" aria-label="Dodaj podzadanie do listy">${I.plus}</button></div>
      </div>`;
  }

  // ---------- Własne powtarzanie ----------
  function nextDates(t, n) {
    const out = [];
    let k = C.todayKey() > t.date ? C.todayKey() : t.date;
    for (let i = 0; i < 800 && out.length < n; i++) { if (C.occursOn(t, k)) out.push(k); k = C.addDays(k, 1); }
    return out;
  }
  function viewRecurrence() {
    const d = S.rdraft, r = d.repeat;
    const units = [['day', 'Dzień'], ['week', 'Tydzień'], ['month', 'Miesiąc']];
    const wd = [1, 2, 3, 4, 5, 6, 0];
    const ends = [['never', 'Nigdy'], ['date', 'Do dnia'], ['count', 'Po ilości powtórzeń']];
    return `<main class="screen">
      <div class="topbar">${navBtns('Wróć do zadania bez zmian', 'rback')}<h1>Własne powtarzanie</h1>${gearLink('margin-left:auto')}</div>
      <div class="form tight" data-scroll="rec">
        <div class="panel"><div class="eyebrow">Powtarzaj co</div>
          <div class="stepper">
            <button class="round" data-a="int" data-d="-1" aria-label="Zmniejsz">${I.minusS}</button>
            <div class="val" aria-live="polite">${r.interval}</div>
            <button class="round" data-a="int" data-d="1" aria-label="Zwiększ">${I.plusR}</button>
            <div class="seg small" style="flex:1">${units.map(([u, l]) => `<button class="${r.unit === u ? 'on' : ''}" data-a="unit" data-u="${u}" aria-pressed="${r.unit === u}">${l}</button>`).join('')}</div>
          </div></div>
        ${r.unit === 'week' ? `<div class="panel"><div class="eyebrow">W dni tygodnia</div>
          <div class="wdays">${wd.map((i) => `<button class="${r.weekdays.includes(i) ? 'on' : ''}" data-a="wd" data-i="${i}" aria-pressed="${r.weekdays.includes(i)}" aria-label="${C.DAY_NAME[i]}">${C.DAY_SHORT[i]}</button>`).join('')}</div></div>` : ''}
        ${r.unit === 'month' ? `<div class="panel"><div class="eyebrow">Dzień miesiąca</div><div class="para">${C.parse(d.date).getDate()}. dnia miesiąca (wg daty początku). W krótszych miesiącach – ostatniego dnia.</div></div>` : ''}
        <div class="panel" style="padding-bottom:8px;gap:2px"><div class="eyebrow" style="padding-bottom:6px">Koniec</div>
          ${ends.map(([id, l]) => `<div class="radio-row">
            <button class="radio" role="radio" aria-checked="${r.endMode === id}" data-a="end" data-v="${id}"><span class="dot"></span><span>${l}</span></button>
            ${id === 'date' && r.endMode === 'date' ? dateBtn(r.endDate, 'renddate', '', 'Data końca') : ''}
            ${id === 'count' ? `<input class="num-in" style="width:68px;height:44px;border-radius:12px" type="text" inputmode="numeric" maxlength="3" aria-label="Liczba powtórzeń" value="${r.count}" data-in="count">` : ''}
          </div>`).join('')}
        </div>
      </div>
      <div class="footbar"><button class="primary" data-a="rdone">Gotowe</button></div>
    </main>`;
  }

  // ---------- Ustawienia ----------
  function viewSettings() {
    const lb = C.lastBackup();
    const lbText = !lb ? 'brak' : lb === C.todayKey() ? 'dziś' : lb === C.addDays(C.todayKey(), -1) ? 'wczoraj' : longDay(lb);
    const st = S.set;
    return `<main class="screen">
      <div class="topbar">${navBtns('Wróć', 'sback')}<h1>Ustawienia</h1>${window.SearchUI ? '<span style="margin-left:auto">' + srchBtn() + '</span>' : ''}</div>
      <div class="form tight" style="gap:14px;padding-bottom:calc(20px + var(--safe-bottom))" data-scroll="settings">
        ${window.NotifUI ? window.NotifUI.settingsCard() : ''}
        ${window.ShortcutsUI ? window.ShortcutsUI.settingsCard() : ''}
        <section class="scard">
          <div class="eyebrow">Przechowywanie danych</div>
          <div style="display:flex;align-items:flex-start;gap:12px">
            <div class="sico">${I.lockL}</div>
            <div style="display:flex;flex-direction:column;gap:4px">
              <div style="font-family:var(--display);font-size:17px;font-weight:600">Dane tylko na tym telefonie</div>
              <div class="para" style="line-height:1.45">Zadania i ustawienia są zapisywane w pamięci aplikacji. Aplikacja działa bez internetu i nie wysyła Twoich danych na żadne serwery${window.GCal && window.GCal.state().on ? ' – poza zadaniami z godziną i wydarzeniami synchronizowanymi z połączonym Kalendarzem Google' : ''}${window.Polar && window.Polar.state().on ? (window.GCal && window.GCal.state().on ? '; treningi z Polar Flow są tylko pobierane (przez pośrednika)' : ' – treningi z Polar Flow są tylko pobierane (przez pośrednika)') : ''}.${window.Notif && ['on', 'err'].indexOf(window.Notif.status().kind) >= 0 ? ' Przy włączonych powiadomieniach do pośrednika trafiają godziny przypomnień i adres subskrypcji.' : ''}${window.ProdUI && window.ProdUI.offOn() ? ' Przy wyszukiwaniu produktów online do Open Food Facts trafia (przez pośrednika) kod lub nazwa szukanego produktu.' : ''} Przy pierwszym uruchomieniu pobiera czcionki z Google Fonts.</div>
            </div>
          </div>
          <div style="display:flex;flex-direction:column">
            <div class="kv"><span>Miejsce zapisu</span><span>Pamięć aplikacji</span></div>
            <div class="kv"><span>Ostatnia kopia</span><span>${esc(lbText)}</span></div>
            <div class="kv" style="padding-bottom:0"><span>Wersja aplikacji</span><span>${APP_VERSION}</span></div>
          </div>
          <div class="warnbox">${I.warn}<span>Odinstalowanie aplikacji lub wyczyszczenie jej danych usuwa wszystkie zadania, dietę, finanse, treningi, rozliczenia, nawyki i cele. Zrób kopię przed zmianą telefonu.</span></div>
        </section>
        <section class="scard" style="gap:12px">
          <div class="eyebrow">Kopia danych</div>
          <button class="bigbtn" data-a="export">${I.download}<span class="two"><span>Zapisz kopię do pliku</span><span>Zapisze dane z wybranych modułów</span></span></button>
          <button class="bigbtn" data-a="askload">${I.upload}<span class="two"><span>Wczytaj kopię z pliku</span><span>Zastąpi dane na tym telefonie</span></span></button>
          <input id="importFile" class="sr-only" type="file" accept="application/json,.json" data-in="import" tabindex="-1" aria-hidden="true">
          ${S.bk ? viewBackupPicker() : ''}
          ${st.msg ? `<div class="okbox" role="status">${st.err ? I.warn : I.ok}<span>${esc(st.msg)}</span></div>` : ''}
        </section>
        ${window.DietUI ? window.DietUI.settingsSections() : ''}
        ${window.XlsxExport ? window.XlsxExport.settingsSections() : ''}
        ${window.ProdUI ? window.ProdUI.settingsCard() : ''}
        ${window.GCalUI ? window.GCalUI.settingsSection() : ''}
        ${window.PolarUI ? window.PolarUI.settingsSection() : ''}
      </div>
    </main>`;
  }

  // Wybór modułów kopii (zapis i wczytanie) – panel w karcie „Kopia danych”, jak w makiecie.
  function viewBackupPicker() {
    const b = S.bk, load = b.mode === 'load', none = !b.tasks && !b.diet && !b.fin && !b.train && !b.settle && !b.habits && !b.goals && !b.sc;
    const mods = [['tasks', 'Zadania'], ['diet', 'Dieta'], ['fin', 'Finanse'], ['train', 'Trening'], ['settle', 'Rozliczenia'], ['habits', 'Nawyki'], ['goals', 'Cele']].concat(window.Shortcuts ? [['sc', 'Pasek skrótów']] : []);   // v57: skróty jako osobna pozycja   // v53: szósty moduł – Nawyki; v56: siódmy – Cele
    return `<div class="bkpick${load ? ' load' : ''}" role="group" aria-label="${load ? 'Które moduły wczytać z kopii?' : 'Które moduły zapisać w kopii?'}">
      <div style="font-size:14px;font-weight:600;color:var(--text)">${load ? 'Które moduły wczytać z kopii?' : 'Które moduły zapisać w kopii?'}</div>
      ${load ? '<div style="font-size:13px;line-height:1.45;color:#F2D9A0">Zaznaczone moduły zastąpią obecne dane na tym telefonie. Pozostałe zostaną bez zmian. Najpierw zapisz kopię, jeśli chcesz zachować obecne dane.</div>' : ''}
      ${mods.map(([k, t]) => `<button class="bkmod${b[k] ? ' on' : ''}" role="checkbox" aria-checked="${!!b[k]}" data-a="bktoggle" data-k="${k}"><span class="cbox">${b[k] ? I.check : ''}</span><span>${t}</span></button>`).join('')}
      ${none ? '<div role="alert" style="font-size:13px;color:var(--danger)">Zaznacz co najmniej jeden moduł.</div>' : ''}
      <div style="display:flex;gap:10px">
        <button class="btn-cancel small" data-a="bkclose">Anuluj</button>
        <button class="${load ? 'btn-gold' : 'primary'}" style="height:48px" data-a="bkok"${none ? ' disabled' : ''}>${load ? 'Wybierz plik…' : 'Zapisz kopię'}</button>
      </div></div>`;
  }

  // ---------- Akcje ----------
  const digits = (v, n) => String(v).replace(/\D/g, '').slice(0, n || 2);

  const actions = {
    pick: (el) => { S.sel = el.dataset.k; S.undo = null; render(); },
    nbmore: (el) => { S.moreOpen = S.moreOpen === el.dataset.m ? null : el.dataset.m; render(); const b = document.querySelector('.nbsheet a'); if (S.moreOpen && b) b.focus(); },
    nbmoreclose: () => { S.moreOpen = null; render(); },
    openday: (el) => { S.sel = el.dataset.k; S.undo = null; go('#/plan/day'); },
    shift: (el) => { S.sel = C.addDays(S.sel, +el.dataset.d); S.undo = null; render(); },
    mshift: (el) => {
      const [y, m] = S.monthCursor.split('-').map(Number);
      const d = new Date(y, m - 1 + +el.dataset.d, 1);
      S.monthCursor = d.getFullYear() + '-' + C.pad(d.getMonth() + 1);
      render();
    },
    mpick: (el) => { S.sel = el.dataset.k; S.undo = null; S.monthCursor = S.sel.slice(0, 7); render(); },
    wtoggle: (el) => { S.weekOpen[el.dataset.k] = !S.weekOpen[el.dataset.k]; render(); },
    wall: () => {
      const mon = C.mondayOf(S.sel); const keys = [...Array(7)].map((_, i) => C.addDays(mon, i));
      const all = keys.every((k) => S.weekOpen[k]); keys.forEach((k) => { S.weekOpen[k] = !all; }); render();
    },
    done: (el) => {
      // v46: zadanie o zwrocie (Rozliczenia) – odhaczenie pyta „Uregulować wpis?” zamiast zwykłego odhaczenia
      const t = C.get(el.dataset.id), k = el.dataset.k;
      if (future(k)) return;   // v61 (NW5)
      if (t && t.debt && !(t.done && t.done[k]) && window.SettleUI && window.SettleUI.askDue(t.id, k)) { render(); return; }
      C.toggleDone(el.dataset.id, k); render();
    },
    // Podzadania (v13)
    dpnav: (el) => { const P = S.dp, x = new Date(P.y, P.m + +el.dataset.d, 1); P.y = x.getFullYear(); P.m = x.getMonth(); render(); },
    dppick: (el) => { const P = S.dp; S.dp = null; if (P && P.cb) P.cb(el.dataset.k); render(); },
    dptoday: () => { const P = S.dp; S.dp = null; if (P && P.cb) P.cb(C.todayKey()); render(); },
    dpclose: () => { S.dp = null; render(); },
    // Nowe / Edytuj zadanie: data z kalendarza („Zmień dzień”, od dziś wzwyż); Własne powtarzanie: koniec „Do dnia” od daty początku.
    ftimeclr: () => { if (S.draft) { S.draft.time = ''; S.ui.time = false; S.ui.pick = false; render(); const b = app.querySelector('[data-a=ftimeadd]'); if (b) b.focus(); } },
    // v77: od razu zegar telefonu (showPicker wymaga, aby wywołanie było wprost z dotknięcia)
    // v78 (Planer 1): pole widoczne dopiero po wyborze godziny; bez showPicker – pole od razu, jak dotąd
    ftimeadd: () => {
      if (!S.draft) return; S.ui.pick = true; render();
      const i = document.getElementById('godzina'); if (!i) return;
      try { i.showPicker(); } catch (e) { S.ui.time = true; render(); const f = document.getElementById('godzina'); if (f) f.focus(); }
    },
    fdate: () => { const d = S.draft, T = C.todayKey(); datePick({ value: d.date, min: d.date < T ? d.date : T, onPick: (k) => { d.date = k; } }); },
    renddate: () => { const r = S.rdraft; datePick({ value: r.repeat.endDate || r.date, min: r.date, onPick: (k) => { r.repeat.endDate = k; } }); },
    subtog: (el) => { const key = el.dataset.s; S.subOpen[key] = !S.subOpen[key]; render(); },
    // v20: aktywności cykliczne w planerze – odhaczenie wspólne z ekranem Treningu; dotknięcie nazwy otwiera edycję aktywności.
    actdone: (el) => { if (future(el.dataset.k)) return; const x = actsFor(el.dataset.k).find((y) => y.a.id === +el.dataset.id); if (x) RCx().setDone(x.a.id, x.ds, !x.done); render(); },
    actsub: (el) => { if (future(el.dataset.k)) return; const a = RCx().get(el.dataset.id); if (a) RCx().setDone(a.id, [el.dataset.k], !a.done[el.dataset.k]); render(); },
    actopen: (el) => go('#/train/recur/' + el.dataset.id),
    habopen: () => go('#/habits'),
    goalopen: () => go('#/goals'),   // v56: Cele
    goaldone: (el) => { if (future(el.dataset.k)) return; const k = el.dataset.k, L = goalsFor(k), on = !L.every((x) => x.done); L.forEach((x) => window.Goals.setItem(x.id, on)); render(); },
    goalsub: (el) => { if (future(el.dataset.k)) return; window.Goals.setItem(el.dataset.id); render(); },
    habdone: (el) => { if (future(el.dataset.k)) return; const H = window.Habits, k = el.dataset.k, L = habsFor(k), on = !L.every((h) => H.isDone(h, k)); L.forEach((h) => H.setDone(h, k, on)); render(); },
    habsub: (el) => { if (future(el.dataset.k)) return; const H = window.Habits, h = H.get(el.dataset.id); if (h) H.toggle(h, el.dataset.k); render(); },
    subdone: (el) => {
      if (future(el.dataset.k)) return;
      const { id, k, sid } = el.dataset, op = () => C.toggleSub(id, k, sid);
      if (!asksFirst(id, k, op)) op();
      render();
    },
    subdel: (el) => {
      const t = C.get(el.dataset.id); if (!t) return;
      S.subEdit = null;
      if (askScope(t, el.dataset.sid)) { askSubDel(t.id, el.dataset.sid, el.dataset.k || S.sel, 'day'); return; }   // v41: zakres usunięcia
      const sid = el.dataset.sid;
      if (!asksFirst(t.id, el.dataset.k || S.sel, () => C.removeSub(t.id, sid))) setUndo(C.removeSub(t.id, sid), 'sub', '');
      render();
    },
    // v41 (makieta v199): okno „Usuń podzadanie” – Tylko z tego dnia / Z całego cyklu
    subdlgmode: (el) => { if (S.sdel) { S.sdel.mode = el.dataset.v; render(); } },
    subdlgclose: () => { S.sdel = null; render(); },
    subdlgok: () => {
      const q = S.sdel; if (!q) return; S.sdel = null;
      const t = C.get(q.id); if (!t) { render(); return; }
      const op = () => (q.mode === 'all' ? C.removeSub(q.id, q.sid, q.k) : C.hideSub(q.id, q.k, q.sid));
      if (!asksFirst(q.id, q.k, op, q.from === 'form' ? leaveForm : null)) {
        const undo = op();
        if (q.from === 'form') syncDraftSubs(); else setUndo(undo, 'sub', '');
      }
      render();
    },
    // v32: kolejność i edycja podzadania w widoku Dzień
    subed: (el) => { const t = C.get(el.dataset.id), s = t && (t.subs || []).find((x) => x.id === el.dataset.sid); if (!s) return; S.subEdit = { id: t.id, sid: s.id, text: s.title }; render(); const f = document.getElementById('subedit'); if (f) { f.focus(); f.setSelectionRange(f.value.length, f.value.length); } },
    subedno: () => { S.subEdit = null; render(); },
    subedok: () => { const E = S.subEdit; if (!E || !E.text.trim()) return; C.renameSub(E.id, E.sid, E.text); S.subEdit = null; render(); },
    fsubadd: () => {
      const v = (S.ui.subDraft || '').trim(); if (!v || !S.draft) return;
      const saved = S.draft.id && C.get(S.draft.id);
      if (saved && C.isRecurring(saved)) { S.sadd = { anim: true, id: saved.id, title: v.slice(0, 60), k: occKey(saved), mode: 'day' }; render(); return; }   // v64
      if (saved) { C.addSub(S.draft.id, v); syncDraftSubs(); }
      else S.draft.subs = (S.draft.subs || []).concat([{ id: C.newSubId(), title: v.slice(0, 60) }]);
      S.ui.subDraft = ''; render();
      const inp = document.getElementById('subnew'); if (inp) inp.focus();
    },
    saddmode: (el) => { if (S.sadd) { S.sadd.mode = el.dataset.v; render(); } },
    saddclose: () => { S.sadd = null; render(); },
    saddok: () => {
      const q = S.sadd; if (!q) return; S.sadd = null;
      if (S.draft && C.get(q.id)) { C.addSub(q.id, q.title, q.mode, q.k); syncDraftSubs(); S.ui.subDraft = ''; }
      render();
    },
    fsubdone: (el) => {
      const d = S.draft; if (!d || !d.id) return;
      const k = occKey(C.get(d.id) || d), sid = el.dataset.sid; if (future(k)) return;
      const op = () => C.toggleSub(d.id, k, sid);
      if (!asksFirst(d.id, k, op, leaveForm)) { op(); syncDraftSubs(); }
      render();
    },
    fsubdel: (el) => {
      const d = S.draft; if (!d) return;
      const saved = d.id && C.get(d.id);
      if (saved && askScope(saved, el.dataset.sid)) { askSubDel(saved.id, el.dataset.sid, occKey(saved), 'form'); return; }   // v41
      if (saved) {
        const sid = el.dataset.sid, op = () => C.removeSub(d.id, sid);
        if (!asksFirst(d.id, occKey(saved), op, leaveForm)) { op(); syncDraftSubs(); }
      }
      else d.subs = (d.subs || []).filter((x) => x.id !== el.dataset.sid);
      render();
    },
    undo: () => { if (S.undo) { S.undo.fn(); S.undo = null; render(); } },
    new: () => { S.draft = null; go('#/task/new'); },
    edit: (el) => {
      // v49 (makieta v229): zaplanowany trening (zadanie z `tplan`) otwiera swój plan treningu
      const t = C.get ? C.get(el.dataset.id) : null;
      if (t && t.tplan && window.Train && window.Train.plan(t.tplan)) { go('#/train/plan/' + t.tplan); return; }
      S.draft = null; S.editK = el.dataset.k || null; go('#/task/' + el.dataset.id);
    },
    cancel: () => { S.draft = null; back(); },
    navback: () => back(),
    navhome: () => home(),
    replist: () => { S.ui.rep = !S.ui.rep; render(); },
    reppick: (el) => { const r = S.draft.repeat; r.type = el.dataset.v; if (r.type !== 'custom') { r.endMode = 'never'; } S.ui.rep = false; render(); },
    custom: () => {
      const d = JSON.parse(JSON.stringify(S.draft));
      if (d.repeat.type !== 'custom') {
        d.repeat = { type: 'custom', interval: 1, unit: 'week', weekdays: [C.dow(d.date)], endMode: d.repeat.endMode || 'never', endDate: d.repeat.endDate || null, count: d.repeat.count || 10 };
      }
      S.rdraft = d; S.ui.rep = false; go('#/task/repeat');
    },
    save: () => saveDraft(),
    delete: () => {
      const d = S.draft, saved = C.get(d.id);
      if (saved && C.isRecurring(saved)) {
        let k = S.editK && C.occursOn(saved, S.editK) ? S.editK : null;
        if (!k) { k = C.todayKey() < saved.date ? saved.date : C.todayKey(); for (let i = 0; i < 800 && !C.occursOn(saved, k); i++) k = C.addDays(k, 1); }
        S.del = { anim: true, id: d.id, k, mode: 'one', from: 'form' };
        render(); return;
      }
      const undo = C.remove(d.id); S.draft = null; setUndo(undo); back();
    },
    dmode: (el) => { S.del.mode = el.dataset.v; render(); },
    dclose: () => { S.del = null; render(); },
    dok: () => {
      const sd = S.del; if (!sd) return;
      const t = C.get(sd.id); if (!t) { S.del = null; render(); return; }
      if (sd.mode === 'all') setUndo(C.endCycle(sd.id, sd.k), 'delete', 'usunięto cały cykl „' + t.title + '”');
      else setUndo(C.skipOccurrence(sd.id, sd.k), 'delete', '');
      S.del = null;
      if (sd.from === 'form') { S.draft = null; S.sel = sd.k; back(); } else render();
    },
    // Własne powtarzanie
    rback: () => { S.rdraft = null; back(); },
    rdone: () => {
      const r = S.rdraft;
      if (r.repeat.unit === 'week' && !r.repeat.weekdays.length) { toast('Wybierz co najmniej jeden dzień tygodnia'); return; }
      if (r.repeat.endMode === 'date' && !r.repeat.endDate) { toast('Wybierz datę końca'); return; }
      S.draft.repeat = r.repeat;
      S.rdraft = null; back();
    },
    int: (el) => { const r = S.rdraft.repeat; r.interval = Math.max(1, Math.min(99, r.interval + +el.dataset.d)); render(); },
    unit: (el) => { S.rdraft.repeat.unit = el.dataset.u; render(); },
    wd: (el) => { const w = S.rdraft.repeat.weekdays, i = +el.dataset.i; const at = w.indexOf(i); if (at >= 0) w.splice(at, 1); else w.push(i); render(); },
    end: (el) => {
      const r = S.rdraft.repeat; r.endMode = el.dataset.v;
      if (r.endMode === 'date' && !r.endDate) { const d = C.parse(S.rdraft.date); r.endDate = d.getFullYear() + '-12-31'; }
      render();
    },
    // Ustawienia
    sback: () => { S.set = { loadStep: 0, msg: '' }; S.bk = null; if (window.DietUI) window.DietUI.resetSettings(); if (window.GCalUI) window.GCalUI.reset(); if (window.PolarUI) window.PolarUI.reset(); if (window.XlsxExport) window.XlsxExport.reset(); back(); },
    export: () => { S.set = { loadStep: 0, msg: '' }; S.bk = { mode: 'save', tasks: true, diet: true, fin: true, train: true, settle: true, habits: true, goals: true, sc: true }; render(); },
    bktoggle: (el) => { S.bk[el.dataset.k] = !S.bk[el.dataset.k]; render(); },
    bkclose: () => { S.bk = null; render(); },
    bkok: () => {
      const b = S.bk; if (!b) return;
      if (b.mode === 'save') {
        const modules = {};
        if (b.tasks) modules.tasks = C.exportData();
        if (b.diet && window.Diet) modules.diet = window.Diet.exportData();
        if (b.fin && window.Fin) modules.fin = window.Fin.exportData();
        if (b.train && window.Train) modules.train = window.Train.exportData();
        if (b.settle && window.Settle) modules.settle = window.Settle.exportData();
        if (b.habits && window.Habits) modules.habits = window.Habits.exportData();
        if (b.goals && window.Goals) modules.goals = window.Goals.exportData();
        if (b.sc && window.Shortcuts) modules.shortcuts = window.Shortcuts.exportData();
        const name = 'mylife-kopia-' + C.todayKey() + '.json';
        downloadBlob(new Blob([JSON.stringify({ app: 'MyLife', version: 2, exported: new Date().toISOString(), modules }, null, 1)], { type: 'application/json' }), name);
        try { localStorage.setItem('mylive.lastBackup', C.todayKey()); } catch (e) {}
        S.bk = null;
        S.set = { loadStep: 0, msg: 'Zapisano plik ' + name + ' (' + [b.tasks ? 'zadania' : '', b.diet ? 'dieta' : '', b.fin ? 'finanse' : '', b.train ? 'trening' : '', b.settle ? 'rozliczenia' : '', b.habits ? 'nawyki' : '', b.goals ? 'cele' : '', b.sc ? 'pasek skrótów' : ''].filter(Boolean).join(', ').replace(/, ([^,]*)$/, ' i $1') + ')' };
      } else {
        // Wczytanie: najpierw wybór modułów, potem plik (jak w makiecie).
        const f = document.getElementById('importFile'); if (f) f.click();
        return;
      }
      render();
    },
    askload: () => { S.set = { loadStep: 0, msg: '' }; S.bk = { mode: 'load', tasks: true, diet: true, fin: true, train: true, settle: true, habits: true, goals: true, sc: true }; render(); },
    // Przełóż
    smode: (el) => { S.sheet.mode = el.dataset.v; render(); },
    smonth: (el) => {
      const [y, m] = S.sheet.month.split('-').map(Number);
      const d = new Date(y, m - 1 + +el.dataset.d, 1);
      const nm = d.getFullYear() + '-' + C.pad(d.getMonth() + 1);
      if (nm < C.todayKey().slice(0, 7)) return;
      S.sheet.month = nm; render();
    },
    spick: (el) => { S.sheet.pick = el.dataset.k; render(); },
    sclose: () => { S.sheet = null; render(); },
    sok: () => {
      const sh = S.sheet; if (!sh) return;
      const to = sh.mode === 'other' ? sh.pick : sh.tomorrow;
      if (!to) return;
      S.sheet = null;
      if (asksFirst(sh.id, sh.k, () => C.moveUndoable(sh.id, sh.k, to))) { render(); return; }   // v65 (RZ4)
      const m = C.moveUndoable(sh.id, sh.k, to);
      if (m) {
        const dueBack = m.task.debt && window.Settle ? window.Settle.setDue(m.task.debt, to) : null;   // v64 (PL8)
        setUndo(() => { m.undo(); if (dueBack) dueBack(); }, 'move', longDay(to));
      }
      render();
    }
  };

  function downloadBlob(blob, name) {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  }

  // v64 (PL1): fn odwraca tylko ostatnie usunięcie albo przełożenie.
  function setUndo(fn, kind, text) {
    if (!fn) return;
    clearTimeout(S.undoTimer);
    S.undo = { fn, kind: kind || 'delete', text: text || '' };
    S.undoTimer = setTimeout(() => { S.undo = null; if (route().name === 'plan') render(); }, 8000);
  }

  // v65 (RZ4): jeśli operacja na podzadaniach albo dacie uczyniłaby zadanie o zwrocie wykonanym, zamiast niej otwiera się
  // „Uregulować wpis?”. Operacja jest tylko sprawdzana na kopii: „Anuluj” nie ma czego cofać, potwierdzenie usuwa wpis i zadanie.
  function asksFirst(id, k, op, after) {
    const t = C.get(id), U = window.SettleUI;
    if (!t || !t.debt || !U || !window.Settle || !window.Settle.debtById(t.debt)) return false;
    const debt = t.debt;
    const count = (list) => list.reduce((n, x) => n + (x.debt === debt ? Object.keys(x.done || {}).filter((d) => x.done[d]).length : 0), 0);
    const was = count(C.all());
    if (count(C.trial(op)) <= was) return false;
    return U.askDue(id, k, after);
  }
  function leaveForm() { if (route().name !== 'task') return; S.draft = null; back(); }
  function saveDraft() {
    const d = S.draft;
    d.title = d.title.trim();
    if (!d.title) { toast('Wpisz tytuł zadania'); const t = document.getElementById('tytul'); if (t) t.focus(); return; }
    // v78 (Planer 3): tytuł do TITLE_MAX znaków; zadanie zapisane wcześniej z dłuższym tytułem zapisuje się bez zmiany tytułu
    const old = d.id ? C.get(d.id) : null;
    if (d.title.length > TITLE_MAX && !(old && String(old.title || '').trim() === d.title)) { toast('Tytuł: najwyżej ' + TITLE_MAX + ' znaków.'); const t = document.getElementById('tytul'); if (t) t.focus(); return; }
    if (!d.date) d.date = S.sel;
    if (!/^([01]\d|2[0-3]):[0-5]\d$/.test(d.time || '')) d.time = '';
    // v77: zadanie z Kalendarza Google, które miało godzinę, nie może zostać bez niej
    if (!d.time && old && old.time && window.GCal && window.GCal.fromCal(old)) { toast('Zadanie z Kalendarza Google musi mieć godzinę. Ustaw godzinę albo usuń zadanie.'); const t = document.getElementById('godzina'); if (t) t.focus(); return; }
    if (d.g && d.g.src === 'g') d.repeat = C.blankTask().repeat;   // v35: wydarzenie z Google – bez powtarzania w MyLife
    const prev = d.id ? C.get(d.id) : null;
    if (prev && !C.isRecurring(prev) && !C.isRecurring(d)) {
      // v65 (RZ4): zmiana daty, po której zadanie o zwrocie byłoby wykonane – najpierw pytanie; „Anuluj” zostawia formularz bez zapisu
      const next = () => { const c = JSON.parse(JSON.stringify(d)); C.carrySubDone(c, prev.date, c.date); C.upsert(c); };
      if (asksFirst(prev.id, prev.date, next, leaveForm)) { render(); return; }
      C.carrySubDone(d, prev.date, d.date);   // v63 (NW9)
    }
    const saved = C.upsert(d);
    if (prev && saved.debt && prev.date !== saved.date && window.Settle) window.Settle.setDue(saved.debt, saved.date);   // v64 (PL8)
    S.sel = saved.date >= C.todayKey() || !C.isRecurring(saved) ? saved.date : S.sel;
    if (!C.occursOn(saved, S.sel)) { const n = nextDates(saved, 1)[0]; if (n) S.sel = n; }
    S.draft = null;
    back();
  }

  // Delegacja zdarzeń
  let suppressClick = false;
  app.addEventListener('click', (e) => {
    if (suppressClick) { suppressClick = false; e.preventDefault(); e.stopPropagation(); return; }
    const lnk = e.target.closest('a[href^="#"]');
    if (lnk) {
      const h = lnk.getAttribute('href');
      if (lnk.dataset.nav === 'replace') { e.preventDefault(); navReplace(h); return; }
      if (h !== location.hash) navMode = 'push';
    }
    const el = e.target.closest('[data-a]');
    if (el && actions[el.dataset.a]) { e.preventDefault(); actions[el.dataset.a](el, e); }
  });
  app.addEventListener('input', (e) => {
    const el = e.target, k = el.dataset.in; if (!k) return;
    const d = S.draft, r = S.rdraft;
    switch (k) {
      case 'title': d.title = el.value; break;
      case 'note': d.note = el.value; break;
      case 'time': setTime(d, el); break;
      case 'subdraft': { S.ui.subDraft = el.value.slice(0, 60); const b = document.getElementById('subaddbtn'); if (b) b.classList.toggle('on', !!S.ui.subDraft.trim()); break; }
      case 'count': el.value = digits(el.value, 3); break;
      default:
        if (k.indexOf('diet-') === 0 && window.DietUI) window.DietUI.onInput(el, k);
        else if (k.indexOf('body-') === 0 && window.BodyUI) window.BodyUI.onInput(el, k);
        else if (k.indexOf('train-') === 0 && window.TrainUI) window.TrainUI.onInput(el, k);
        else if (k.indexOf('settle-') === 0 && window.SettleUI) window.SettleUI.onInput(el, k);
        else if (k.indexOf('habit-') === 0 && window.HabitsUI) window.HabitsUI.onInput(el, k);
        else if (k.indexOf('goal-') === 0 && window.GoalsUI) window.GoalsUI.onInput(el, k);
        else if (k.indexOf('fin-') === 0 && window.FinUI) window.FinUI.onInput(el, k);
        else if (k.indexOf('gcal-') === 0 && window.GCalUI) window.GCalUI.onInput(el, k);
        else if (k.indexOf('polar-') === 0 && window.PolarUI) window.PolarUI.onInput(el, k);
    }
  });
  app.addEventListener('change', (e) => {
    const el = e.target, k = el.dataset.in; if (!k) return;
    const d = S.draft, r = S.rdraft;
    switch (k) {
      case 'date': if (el.value) { d.date = el.value; render(); } break;
      case 'time': setTime(d, el); render(); break;
      case 'enddate': r.repeat.endDate = el.value || null; render(); break;
      case 'count': {   // v73: bez przerysowania – inaczej „Gotowe” dotknięte zaraz po wpisaniu przepadało
        r.repeat.count = Math.max(1, parseInt(el.value, 10) || 1); r.repeat.endMode = 'count'; el.value = r.repeat.count;
        app.querySelectorAll('[data-a=end]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.v === 'count')));
        const dp = app.querySelector('[data-a=renddate]'); if (dp) dp.remove();
        break;
      }
      case 'import': {
        const f = el.files && el.files[0]; if (!f) return;
        const want = S.bk && S.bk.mode === 'load' ? { tasks: S.bk.tasks, diet: S.bk.diet, fin: S.bk.fin, train: S.bk.train, settle: S.bk.settle, habits: S.bk.habits, goals: S.bk.goals, sc: S.bk.sc } : { tasks: true, diet: true, fin: true, train: true, settle: true, habits: true, goals: true, sc: true };
        f.text().then((txt) => {
          let p;
          try { p = JSON.parse(txt); } catch (e) { throw new Error('Plik jest uszkodzony albo to nie jest kopia MyLife.'); }
          // Kopia v5+: { modules: { tasks, diet } }; starsza (v1–v4): same zadania.
          const data = p && p.modules ? p.modules : (p && Array.isArray(p.tasks) ? { tasks: p } : null);
          if (!data || (!data.tasks && !data.diet && !data.fin && !data.train && !data.settle && !data.habits && !data.goals && !data.shortcuts)) throw new Error('To nie jest kopia MyLife.');
          const missing = [want.tasks && !data.tasks ? 'Zadania' : '', want.diet && !data.diet ? 'Dieta' : '', want.fin && !data.fin ? 'Finanse' : '', want.train && !data.train ? 'Trening' : '', want.settle && !data.settle ? 'Rozliczenia' : '', want.habits && !data.habits ? 'Nawyki' : '', want.goals && !data.goals ? 'Cele' : '', want.sc && window.Shortcuts && !data.shortcuts ? 'Pasek skrótów' : ''].filter(Boolean);
          // v76 (D1): najpierw sprawdzenie wszystkich wybranych modułów, zapis dopiero po pozytywnym wyniku
          const chk = [[want.tasks && data.tasks, 'Zadania', () => C.checkData(data.tasks)], [want.diet && data.diet && window.Diet, 'Dieta', () => window.Diet.checkData(data.diet)],
            [want.fin && data.fin && window.Fin, 'Finanse', () => window.Fin.checkData(data.fin)], [want.train && data.train && window.Train, 'Trening', () => window.Train.checkData(data.train)],
            [want.settle && data.settle && window.Settle, 'Rozliczenia', () => window.Settle.checkData(data.settle)], [want.habits && data.habits && window.Habits, 'Nawyki', () => window.Habits.checkData(data.habits)],
            [want.goals && data.goals && window.Goals, 'Cele', () => window.Goals.checkData(data.goals)], [want.sc && data.shortcuts && window.Shortcuts, 'Pasek skrótów', () => window.Shortcuts.checkData(data.shortcuts)]].filter((x) => x[0]);
          if (!chk.length) throw new Error('W pliku nie ma wybranych modułów (' + missing.join(', ') + ').');
          chk.forEach((x) => { try { x[2](); } catch (e) { const m = String((e && e.message) || 'błędne dane.'); const er = new Error(x[1] + ' – ' + m.charAt(0).toLowerCase() + m.slice(1)); er.mod = true; throw er; } });
          const done = [];
          if (want.tasks && data.tasks) done.push('zadania: ' + C.tasksWord(C.importData(data.tasks)));
          if (want.diet && data.diet && window.Diet) { window.Diet.importData(data.diet); done.push('dieta: ' + window.Diet.summary()); }
          if (want.fin && data.fin && window.Fin) { window.Fin.importData(data.fin); done.push('finanse: ' + window.Fin.summary()); }
          if (want.train && data.train && window.Train) { window.Train.importData(data.train); done.push('trening: ' + window.Train.summary()); }
          if (want.settle && data.settle && window.Settle) { window.Settle.importData(data.settle); done.push('rozliczenia: ' + window.Settle.summary()); }
          else if (want.fin && data.fin && window.Settle) window.Settle.reconcileLiabs();   // v65 (RZ2): kopia samych Finansów
          if (want.habits && data.habits && window.Habits) { window.Habits.importData(data.habits); done.push('nawyki: ' + window.Habits.summary(data.habits)); }
          if (want.goals && data.goals && window.Goals) { window.Goals.importData(data.goals); done.push('cele: ' + window.Goals.summary(data.goals)); }
          if (want.sc && data.shortcuts && window.Shortcuts) { window.Shortcuts.importData(data.shortcuts); done.push('pasek skrótów: ' + window.Shortcuts.summary()); }
          S.set = { loadStep: 0, msg: 'Wczytano kopię – ' + done.join('; ') + '. Pozostałe moduły bez zmian.' + (missing.length ? ' W pliku nie było: ' + missing.join(', ') + '.' : '') };
          S.bk = null; render();
        }).catch((err) => { const m = String((err && err.message) || ''); S.set = { loadStep: 0, msg: 'Nic nie wczytano, dane w aplikacji bez zmian. Przyczyna: ' + (!m ? 'nieznany błąd.' : err.mod ? m : m.charAt(0).toLowerCase() + m.slice(1)), err: true }; S.bk = null; render(); });
        el.value = '';
        break;
      }
      default:
        if (k.indexOf('diet-') === 0 && window.DietUI) window.DietUI.onChange(el, k);
        else if (k.indexOf('body-') === 0 && window.BodyUI) window.BodyUI.onChange(el, k);
        else if (k.indexOf('train-') === 0 && window.TrainUI) window.TrainUI.onChange(el, k);
        else if (k.indexOf('fin-') === 0 && window.FinUI) window.FinUI.onChange(el, k);
    }
  });
  app.addEventListener('input', (e) => {
    if (e.target.id !== 'subedit' || !S.subEdit) return;
    S.subEdit.text = e.target.value.slice(0, 60);
    const b = app.querySelector('[data-a=subedok]'), off = !S.subEdit.text.trim(); if (b) { b.classList.toggle('off', off); b.setAttribute('aria-disabled', off); }
  });
  document.addEventListener('keydown', (e) => {   // v54: na dokumencie – Escape działa też, gdy fokus wypadł poza #app (np. po przeciągnięciu)
    // v32: karta edycji podzadania – Enter zapisuje, Escape anuluje
    if (e.target.id === 'subedit' && (e.key === 'Enter' || e.key === 'Escape')) { e.preventDefault(); if (e.key === 'Enter') actions.subedok(); else actions.subedno(); return; }
    if (e.key === 'Escape' && S.dp) { S.dp = null; render(); return; }
    if (e.key === 'Escape' && window.ShortcutsUI && route().name === 'shortcuts' && window.ShortcutsUI.onEscape()) { render(); return; }
    if (e.key === 'Escape' && S.moreOpen) { S.moreOpen = null; render(); const b = document.querySelector('.nbmore'); if (b) b.focus(); return; }
    if (e.key === 'Escape' && window.SettleUI && (route().name === 'plan' || route().name === 'task') && window.SettleUI.dueEsc()) { render(); return; }
    if (e.key === 'Escape' && (S.sheet || S.del || S.bk || S.sdel || S.sadd)) { S.sheet = null; S.del = null; S.bk = null; S.sdel = null; S.sadd = null; render(); return; }
    if (e.key === 'Escape' && window.GCalUI && route().name === 'settings' && window.GCalUI.onEscape()) { render(); return; }
    if (e.key === 'Escape' && window.PolarUI && route().name === 'settings' && window.PolarUI.onEscape()) { render(); return; }
    if (e.key === 'Escape' && window.DietUI && window.DietUI.onEscape()) { render(); return; }
    if (e.key === 'Escape' && window.FinUI && window.FinUI.onEscape()) { render(); return; }
    if (e.key === 'Escape' && window.TrainUI && route().name === 'train' && window.TrainUI.onEscape()) { render(); return; }
    if (e.key === 'Escape' && window.SettleUI && route().name === 'settle' && window.SettleUI.onEscape()) { render(); return; }
    if (e.key === 'Escape' && window.HabitsUI && (route().name === 'habits' || route().name === 'today') && window.HabitsUI.onEscape()) { render(); return; }
    if (e.key === 'Escape' && window.GoalsUI && route().name === 'goals' && window.GoalsUI.onEscape()) { render(); return; }
    if (e.key === 'Enter' && window.GoalsUI && route().name === 'goals' && window.GoalsUI.onKey(e)) { e.preventDefault(); return; }
    if (window.SettleUI && e.target.dataset && e.target.dataset.key && window.SettleUI.onKey(e)) return;
    if (window.DietUI && e.target.dataset && e.target.dataset.key && window.DietUI.onKey(e)) return;
    if (window.FinUI && e.target.dataset && e.target.dataset.key && window.FinUI.onKey(e)) return;
    if (e.target.id === 'h-qty' && e.key === 'Enter') { e.preventDefault(); actions.hqadd(); return; }
    if (e.target.id === 'subnew' && e.key === 'Enter') { e.preventDefault(); S.ui.subDraft = e.target.value.slice(0, 60); actions.fsubadd(); return; }
    if (e.target.id === 'quick' && e.key === 'Enter') {
      const v = e.target.value.trim().slice(0, TITLE_MAX); if (!v) return;   // v78 (Planer 3)
      const t = C.blankTask(S.sel); t.title = v; C.upsert(t);
      e.target.value = '';
      render();
      const q = document.getElementById('quick'); if (q) q.focus();
    }
  });

  // ---------- v28: Planer wydatków – kolejność kategorii za uchwyt (wspólna dla miesięcy i roku) ----------
  let pd = null;
  // v78 (Finanse 1): ten sam mechanizm dla pozycji Majątku – w obrębie swojej sekcji (Aktywa albo Zobowiązania)
  const PG = '[data-pgrip], [data-wgrip]';
  const pRows = (g) => (g.hasAttribute('data-wgrip') ? [...g.closest('.wrow').parentElement.querySelectorAll('.wrow')] : [...app.querySelectorAll('.fplist .fprow:not([data-locked])')]);
  const pMove = (row, to) => !!window.FinUI && (row.classList.contains('wrow') ? window.FinUI.worthMove(row.dataset.wid, to) : window.FinUI.planMove(row.dataset.pid, to));
  app.addEventListener('pointerdown', (e) => {
    const g = e.target.closest(PG);
    if (!g || (e.pointerType === 'mouse' && e.button !== 0)) return;
    e.preventDefault(); e.stopPropagation();
    const row = g.closest('.fprow, .wrow'), rows = pRows(g), from = rows.indexOf(row);
    if (from < 0) return;
    const pitch = rows.length > 1 ? rows[1].getBoundingClientRect().top - rows[0].getBoundingClientRect().top : row.offsetHeight + 12;
    pd = { row, rows, from, to: from, y0: e.clientY, pitch };
    try { g.setPointerCapture(e.pointerId); } catch (err) {}
    row.classList.add('lifting');
    rows.forEach((r) => { if (r !== row) r.style.transition = 'transform .15s ease'; });
  }, true);
  app.addEventListener('pointermove', (e) => {
    if (!pd) return;
    e.preventDefault();
    const n = pd.rows.length, cdy = Math.max(-pd.from * pd.pitch, Math.min((n - 1 - pd.from) * pd.pitch, e.clientY - pd.y0));
    pd.row.style.transform = 'translateY(' + cdy + 'px)';
    pd.to = Math.max(0, Math.min(n - 1, Math.round(pd.from + cdy / pd.pitch)));
    pd.rows.forEach((r, i) => {
      if (r === pd.row) return;
      let ty = 0;
      if (pd.from < pd.to && i > pd.from && i <= pd.to) ty = -pd.pitch;
      else if (pd.from > pd.to && i >= pd.to && i < pd.from) ty = pd.pitch;
      r.style.transform = ty ? 'translateY(' + ty + 'px)' : '';
    });
  }, true);
  function endPlanDrag(cancel) {
    if (!pd) return;
    const r = pd; pd = null;
    suppressClick = true; setTimeout(() => { suppressClick = false; }, 50);
    if (!cancel && r.to !== r.from) pMove(r.row, r.to);
    render();
  }
  app.addEventListener('pointerup', (e) => { if (pd) { e.stopPropagation(); endPlanDrag(false); } }, true);
  app.addEventListener('pointercancel', (e) => { if (pd) { e.stopPropagation(); endPlanDrag(true); } }, true);
  app.addEventListener('keydown', (e) => {
    const g = e.target.closest && e.target.closest(PG);
    if (!g || (e.key !== 'ArrowUp' && e.key !== 'ArrowDown')) return;
    e.preventDefault();
    const row = g.closest('.fprow, .wrow'), from = pRows(g).indexOf(row), att = g.hasAttribute('data-wgrip') ? 'data-wgrip' : 'data-pgrip', id = g.getAttribute(att);
    if (pMove(row, from + (e.key === 'ArrowUp' ? -1 : 1))) {
      render();
      const ng = app.querySelector('[' + att + '="' + id + '"]'); if (ng) ng.focus();
    }
  });

  // ---------- Zmiana kolejności za uchwyt (w obrębie grupy: nieukończone / ukończone) ----------
  let rd = null;
  function groupOf(wrap) {
    const all = [...wrap.parentElement.querySelectorAll('.row-wrap')];
    return all.filter((w) => w.dataset.done === wrap.dataset.done);
  }
  function saveOrder(listEl, movedId, group, to) {
    const all = [...listEl.querySelectorAll('.row-wrap')].map((w) => w.dataset.id);
    const ids = group.map((w) => w.dataset.id).filter((id) => id !== movedId);
    ids.splice(to, 0, movedId);
    const firstIdx = all.indexOf(group[0].dataset.id);
    const out = all.slice();
    out.splice(firstIdx, group.length, ...ids);
    C.setDayOrder(listEl.dataset.list, out);
  }
  app.addEventListener('pointerdown', (e) => {
    let g = e.target.closest('[data-grip]');
    if (!g || (e.pointerType === 'mouse' && e.button !== 0)) return;
    e.preventDefault(); e.stopPropagation();
    // v13: rozpoczęcie zmiany kolejności zwija rozwinięte podzadania (wiersze mają wtedy równą wysokość).
    const openKeys = Object.keys(S.subOpen).filter((x) => (x.indexOf('d|') === 0 || x.indexOf('a|') === 0 || x.indexOf('h|') === 0 || x.indexOf('g|') === 0) && S.subOpen[x]);
    if (openKeys.length) {
      openKeys.forEach((x) => { delete S.subOpen[x]; });
      const gid = g.dataset.grip; render();
      g = app.querySelector('[data-grip="' + gid + '"]'); if (!g) return;
    }
    const wrap = g.closest('.row-wrap');
    const group = groupOf(wrap);
    const pitch = group.length > 1 ? group[1].getBoundingClientRect().top - group[0].getBoundingClientRect().top : wrap.offsetHeight + 8;
    rd = { wrap, group, from: group.indexOf(wrap), to: group.indexOf(wrap), y0: e.clientY, pitch, listEl: wrap.parentElement };
    try { g.setPointerCapture(e.pointerId); } catch (err) {}
    wrap.classList.add('lifting');
    group.forEach((w) => { if (w !== wrap) w.style.transition = 'transform .15s ease'; });
  }, true);
  app.addEventListener('pointermove', (e) => {
    if (!rd) return;
    e.preventDefault();
    const dy = e.clientY - rd.y0;
    const min = -rd.from * rd.pitch, max = (rd.group.length - 1 - rd.from) * rd.pitch;
    const cdy = Math.max(min, Math.min(max, dy));
    rd.wrap.style.transform = 'translateY(' + cdy + 'px)';
    rd.to = Math.max(0, Math.min(rd.group.length - 1, Math.round(rd.from + cdy / rd.pitch)));
    rd.group.forEach((w, i) => {
      if (w === rd.wrap) return;
      let ty = 0;
      if (rd.from < rd.to && i > rd.from && i <= rd.to) ty = -rd.pitch;
      else if (rd.from > rd.to && i >= rd.to && i < rd.from) ty = rd.pitch;
      w.style.transform = ty ? 'translateY(' + ty + 'px)' : '';
    });
  }, true);
  function endReorder() {
    if (!rd) return;
    const r = rd; rd = null;
    suppressClick = true; setTimeout(() => { suppressClick = false; }, 50);
    if (r.to !== r.from) saveOrder(r.listEl, r.wrap.dataset.id, r.group, r.to);
    render();
  }
  app.addEventListener('pointerup', (e) => { if (rd) { e.stopPropagation(); endReorder(); } }, true);
  app.addEventListener('pointercancel', (e) => { if (rd) { e.stopPropagation(); rd.to = rd.from; endReorder(); } }, true);
  app.addEventListener('keydown', (e) => {
    const g = e.target.closest && e.target.closest('[data-grip]');
    if (!g || (e.key !== 'ArrowUp' && e.key !== 'ArrowDown')) return;
    e.preventDefault();
    const wrap = g.closest('.row-wrap'), group = groupOf(wrap), from = group.indexOf(wrap);
    const to = from + (e.key === 'ArrowUp' ? -1 : 1);
    if (to < 0 || to >= group.length) return;
    const id = wrap.dataset.id;
    saveOrder(wrap.parentElement, id, group, to);
    render();
    const ng = app.querySelector('[data-grip="' + id + '"]'); if (ng) ng.focus();
  });

  // ---------- v32 (makieta v171): kolejność podzadań za uchwyt – przeciąganie (skok 44 px) i strzałki ↑/↓ na uchwycie ----------
  let sd = null;
  app.addEventListener('pointerdown', (e) => {
    let g = e.target.closest('[data-sgrip]');
    if (!g || (e.pointerType === 'mouse' && e.button !== 0)) return;
    e.preventDefault(); e.stopPropagation();
    const sid = g.dataset.sgrip;
    if (S.subEdit) { S.subEdit = null; render(); g = app.querySelector('[data-sgrip="' + sid + '"]'); if (!g) return; }   // rozpoczęcie przeciągania zamyka edycję
    const panel = g.closest('.subpanel, .subflist'), rows = [...panel.querySelectorAll('.subsw')], row = g.closest('.subsw'), from = rows.indexOf(row);
    const pitch = rows.length > 1 ? rows[1].getBoundingClientRect().top - rows[0].getBoundingClientRect().top : row.offsetHeight;
    sd = { id: g.dataset.id, sid, row, rows, from, to: from, y0: e.clientY, pitch };
    try { g.setPointerCapture(e.pointerId); } catch (err) {}
    row.classList.add('lifting');
    rows.forEach((r) => { if (r !== row) r.style.transition = 'transform .15s ease'; });
  }, true);
  app.addEventListener('pointermove', (e) => {
    if (!sd) return;
    e.preventDefault();
    const n = sd.rows.length, dy = Math.max(-sd.from * sd.pitch, Math.min((n - 1 - sd.from) * sd.pitch, e.clientY - sd.y0));
    sd.row.style.transform = 'translateY(' + dy + 'px)';
    sd.to = Math.max(0, Math.min(n - 1, Math.round(sd.from + dy / sd.pitch)));
    sd.rows.forEach((r, i) => {
      if (r === sd.row) return;
      let ty = 0;
      if (sd.from < sd.to && i > sd.from && i <= sd.to) ty = -sd.pitch;
      else if (sd.from > sd.to && i >= sd.to && i < sd.from) ty = sd.pitch;
      r.style.transform = ty ? 'translateY(' + ty + 'px)' : '';
    });
  }, true);
  // v41: kolejność w formularzu zadania – zapisane zadanie od razu (jak w Dniu), nowe – w szkicu
  function reorderAny(id, ids) {
    if (id === 'draft') { const d = S.draft; if (!d) return false; const by = {}; (d.subs || []).forEach((x) => { by[x.id] = x; }); if (ids.some((x) => !by[x]) || ids.length !== (d.subs || []).length) return false; d.subs = ids.map((x) => by[x]); return true; }
    const ok = C.reorderSubs(id, ids); if (ok && S.draft && String(S.draft.id) === String(id)) syncDraftSubs(); return ok;
  }
  function endSubDrag(cancel) {
    if (!sd) return;
    const r = sd; sd = null;
    suppressClick = true; setTimeout(() => { suppressClick = false; }, 50);
    if (!cancel && r.to !== r.from) { const ids = r.rows.map((x) => x.dataset.subsw); const [m] = ids.splice(r.from, 1); ids.splice(r.to, 0, m); reorderAny(r.id, ids); }
    render();
  }
  app.addEventListener('pointerup', (e) => { if (sd) { e.stopPropagation(); endSubDrag(false); } }, true);
  app.addEventListener('pointercancel', (e) => { if (sd) { e.stopPropagation(); endSubDrag(true); } }, true);
  app.addEventListener('keydown', (e) => {
    const g = e.target.closest && e.target.closest('[data-sgrip]');
    if (!g || (e.key !== 'ArrowUp' && e.key !== 'ArrowDown')) return;
    e.preventDefault();
    const sid = g.dataset.sgrip;
    const ids = [...g.closest('.subpanel, .subflist').querySelectorAll('.subsw')].map((x) => x.dataset.subsw), i = ids.indexOf(sid), j = i + (e.key === 'ArrowUp' ? -1 : 1);
    if (j >= 0 && j < ids.length) { ids.splice(i, 1); ids.splice(j, 0, sid); }
    if (j >= 0 && j < ids.length && reorderAny(g.dataset.id, ids)) { S.subEdit = null; render(); const ng = app.querySelector('[data-sgrip="' + sid + '"]'); if (ng) ng.focus(); }
  });

  // ---------- v34 (makieta 10.11.2026): podzadanie przeciągnięte w prawo za tytuł (≥ 100 px) – usunięcie z „Cofnij” ----------
  let ss = null;
  app.addEventListener('pointerdown', (e) => {
    const st = e.target.closest('.subsw[data-kind] .st');
    if (!st || (e.pointerType === 'mouse' && e.button !== 0)) return;
    const w = st.closest('.subsw');
    ss = { w, fg: w.querySelector('.subrow'), x0: e.clientX, y0: e.clientY, dx: 0, on: false, id: e.pointerId };
  });
  app.addEventListener('pointermove', (e) => {
    if (!ss) return;
    const dx = e.clientX - ss.x0, dy = e.clientY - ss.y0;
    if (!ss.on) {
      if (Math.abs(dy) > 10 && Math.abs(dy) > Math.abs(dx)) { ss = null; return; }
      if (dx < 10) return;
      ss.on = true; ss.w.classList.add('swiping'); try { ss.w.setPointerCapture(ss.id); } catch (err) {}
    }
    e.preventDefault();
    ss.dx = Math.max(0, Math.min(160, dx));
    ss.fg.style.transform = 'translateX(' + ss.dx + 'px)';
    const armed = ss.dx >= 100, t = ss.w.querySelector('.subswbg span');
    ss.w.classList.toggle('armed', armed); t.textContent = armed ? 'Puść, aby usunąć' : t.dataset.t;
  });
  function endSubSwipe(ok) {
    if (!ss) return;
    const r = ss; ss = null;
    if (!r.on) return;
    suppressClick = true; setTimeout(() => { suppressClick = false; }, 50);
    if (ok && r.dx >= 100) { subSwipeDel(r.w.dataset); return; }
    r.fg.style.transition = 'transform .15s ease'; r.fg.style.transform = '';
    setTimeout(() => { r.w.classList.remove('swiping', 'armed'); r.fg.style.transition = ''; }, 160);
  }
  app.addEventListener('pointerup', () => endSubSwipe(true));
  app.addEventListener('pointercancel', () => endSubSwipe(false));
  // Skutek zależy od rodzaju: zadanie cykliczne – tylko z tego dnia; jednorazowe – usunięcie; aktywność – ten jeden termin.
  function subSwipeDel(d) {
    S.subEdit = null;
    if (d.kind === 'act') {
      const R = RCx(), snap = R.snapAct(+d.id); R.skipTerm(+d.id, d.k);
      setUndo(() => R.restoreAct(snap), 'sub', '');
    } else {
      if (d.kind === 'rec' && C.get(d.id) && askScope(C.get(d.id), d.subsw)) { askSubDel(d.id, d.subsw, d.k, 'day'); return; }   // v41: zakres w oknie
      if (!asksFirst(d.id, d.k, () => C.removeSub(d.id, d.subsw, d.k))) setUndo(C.removeSub(d.id, d.subsw, d.k), 'sub', '');
    }
    render();
  }

  // ---------- Przesunięcie: w prawo = usuń, w lewo = przełóż (jak w makiecie) ----------
  let sw = null;
  app.addEventListener('pointerdown', (e) => {
    if (e.target.closest('[data-grip], [data-sgrip], [data-scgrip], [data-msgrip], [data-dgrip]')) return;
    const strip = e.target.closest('[data-strip]');
    if (strip) { sw = { strip: true, el: strip, x0: e.clientX, y0: e.clientY, dx: 0 }; return; }
    const row = e.target.closest('.row[data-swipe], .mcard[data-mswipe]');
    if (!row || (e.pointerType === 'mouse' && e.button !== 0) || e.target.closest('.actbox')) return;
    sw = { row, wrap: row.parentElement, menu: row.hasAttribute('data-mswipe'), x0: e.clientX, y0: e.clientY, dx: 0, active: false };
  });
  app.addEventListener('pointermove', (e) => {
    // v24.1: pasek tygodnia przesuwa się za palcem (jak w makiecie); bez przewijania przez przeglądarkę (touch-action: pan-y).
    if (sw && sw.strip) {
      const dx = e.clientX - sw.x0, dy = e.clientY - sw.y0;
      if (Math.abs(dx) > 8 && Math.abs(dx) > Math.abs(dy)) { sw.dx = dx; sw.el.style.transition = 'none'; sw.el.style.transform = 'translateX(' + Math.max(-120, Math.min(120, dx)) + 'px)'; }
      return;
    }
    if (!sw) return;
    const dx = e.clientX - sw.x0, dy = e.clientY - sw.y0;
    if (!sw.active) {
      if (Math.abs(dy) > 10 && Math.abs(dy) > Math.abs(dx)) { sw = null; return; }
      if (Math.abs(dx) > 8 && Math.abs(dx) > Math.abs(dy)) {
        sw.active = true;
        try { sw.row.setPointerCapture(e.pointerId); } catch (err) {}
        sw.row.style.transition = 'none';
      } else return;
    }
    sw.dx = Math.max(sw.menu ? 0 : -240, Math.min(240, dx));
    sw.row.style.transform = 'translateX(' + sw.dx + 'px)';
    if (sw.menu) {
      // Lista jadłospisów (v7): tylko w prawo = usuń; aktualnego nie można usunąć.
      sw.wrap.classList.toggle('swiping', sw.dx > 0);
      if (!sw.wrap.classList.contains('blocked')) sw.wrap.querySelector('.mrev .lbl').textContent = sw.dx >= 100 ? 'Puść, aby usunąć' : 'Usuń';
      return;
    }
    sw.wrap.classList.toggle('swiping', sw.dx > 0);
    sw.wrap.classList.toggle('swiping-l', sw.dx < 0);
    sw.wrap.querySelector('.row-del .lbl').textContent = sw.dx >= 100 ? 'Puść, aby usunąć' : 'Usuń';
    sw.wrap.querySelector('.row-move .lbl').textContent = sw.dx <= -100 ? 'Puść, aby przełożyć' : 'Przełóż';
  });
  function endSwipe(e, cancelled) {
    if (!sw) return;
    if (sw.strip) {
      const st = sw; sw = null;
      const dx = cancelled ? st.dx : e.clientX - st.x0, dy = cancelled ? 0 : e.clientY - st.y0;
      st.el.style.transition = 'transform .2s ease'; st.el.style.transform = '';
      if (Math.abs(dx) > 60 && Math.abs(dx) > Math.abs(dy) * 1.5) { suppressClick = true; setTimeout(() => { suppressClick = false; }, 50); S.sel = C.addDays(S.sel, dx < 0 ? 7 : -7); S.undo = null; render(); }
      return;
    }
    const s = sw; sw = null;
    if (!s.active) return;
    suppressClick = true; setTimeout(() => { suppressClick = false; }, 50);
    s.row.style.transition = 'transform .2s ease';
    if (s.menu) {
      const id = s.wrap.dataset.id, blocked = s.wrap.classList.contains('blocked');
      // v21: lista rozliczeń grupowych – wiersz wraca, a przeciągnięcie ≥100 px otwiera okno potwierdzenia.
      const kind = s.row.dataset.mswipe || '';
      if (kind === 'sc') { if (!cancelled && s.dx >= 100) { s.row.style.transform = 'translateX(110%)'; setTimeout(() => window.ShortcutsUI.swipeDelete(id), 180); } else { s.row.style.transform = 'translateX(0)'; setTimeout(() => s.wrap.classList.remove('swiping'), 200); } return; }   // v57: Pasek skrótów (z „Cofnij”)
      if (kind === 'xcat') { if (!cancelled && s.dx >= 100) { s.row.style.transform = 'translateX(110%)'; setTimeout(() => window.TrainUI.swipeDelete(id), 180); } else { s.row.style.transform = 'translateX(0)'; setTimeout(() => s.wrap.classList.remove('swiping'), 200); } return; }   // v59: Katalog ćwiczeń (z „Cofnij”)
      if (kind === 'habit') { if (!cancelled && s.dx >= 100) { s.row.style.transform = 'translateX(110%)'; setTimeout(() => window.HabitsUI.swipeDelete(id), 180); } else { s.row.style.transform = 'translateX(0)'; setTimeout(() => s.wrap.classList.remove('swiping'), 200); } return; }   // v53: Nawyki (bez okna, z „Cofnij”)
      if (kind.indexOf('settle') === 0) { s.row.style.transform = 'translateX(0)'; setTimeout(() => { s.wrap.classList.remove('swiping'); if (!cancelled && s.dx >= 100) window.SettleUI.swipeDelete(id, kind); }, 200); return; }
      if (!cancelled && s.dx >= 100 && !blocked) { s.row.style.transform = 'translateX(110%)'; setTimeout(() => window.DietUI.swipeDelete(id), 180); }
      else {
        s.row.style.transform = 'translateX(0)';
        setTimeout(() => { s.wrap.classList.remove('swiping'); if (!cancelled && s.dx >= 100 && blocked) window.DietUI.swipeDelete(id); }, 200);
      }
      return;
    }
    if (!cancelled && s.dx >= 100) {
      s.row.style.transform = 'translateX(110%)';
      const id = s.wrap.dataset.id, k = s.wrap.dataset.k;
      const t = C.get(id);
      if (t && C.isRecurring(t)) {
        s.row.style.transform = 'translateX(0)';
        setTimeout(() => { S.del = { anim: true, id, k, mode: 'one', from: 'day' }; render(); }, 180);
      } else setTimeout(() => { setUndo(C.skipOccurrence(id, k)); render(); }, 180);
    } else if (!cancelled && s.dx <= -100) {
      const id = s.wrap.dataset.id, k = s.wrap.dataset.k;
      S.sheet = { anim: true, id, k, mode: 'tomorrow', month: (k < C.todayKey() ? C.todayKey() : k).slice(0, 7), pick: null };
      render();
    } else {
      s.row.style.transform = 'translateX(0)';
      setTimeout(() => s.wrap.classList.remove('swiping', 'swiping-l'), 200);
    }
  }
  app.addEventListener('pointerup', (e) => endSwipe(e, false));
  app.addEventListener('pointercancel', (e) => endSwipe(e, true));

  // ---------- Start ----------
  C.load();
  // v52: dymek wykresu przy zaznaczonym punkcie (jak w makiecie) – nad punktem, a gdy brak miejsca – pod nim
  function chartTip(x, y, w, l1, l2, col) {
    const tw = 150, left = Math.max(0, Math.min(w - tw, x - tw / 2)), top = y - 58 >= 0 ? y - 58 : y + 16;
    return `<div class="wtip pt" role="status" style="left:${left.toFixed(1)}px;top:${top.toFixed(1)}px;width:${tw}px;--tc:${col || 'var(--accent)'}"><div>${l1}</div><div class="v">${l2}</div></div>`;
  }
  window.App = { chartTip, I, svg, esc, datePick, dateBtn, calFmt, gearLink, srchBtn, navBtns, homeBtn, back, home, go, replace: navReplace, render, toast, route, actions, S, downloadBlob, longDay };
  if (window.Diet) { window.Diet.load(); }
  if (window.DietUI) { window.DietUI.init(window.App); }
  if (window.BodyUI) { window.BodyUI.init(window.App); }
  if (window.ProdUI) { window.ProdUI.init(window.App); }
  if (window.Fin) { window.Fin.load(); }
  if (window.FinUI) { window.FinUI.init(window.App); }
  if (window.Train) { window.Train.load(); }
  if (window.TrainUI) { window.TrainUI.init(window.App); }
  if (window.Settle) { window.Settle.load(); }
  if (window.TodayUI) { window.TodayUI.init(window.App); }
  if (window.XlsxExport) { window.XlsxExport.init(window.App); }
  if (window.SearchUI) { window.SearchUI.init(window.App); }
  if (window.SummaryUI) { window.SummaryUI.init(window.App); }
  if (window.SettleUI) { window.SettleUI.init(window.App); }
  if (window.HabitsUI) { window.HabitsUI.init(window.App); }
  if (window.GoalsUI) { window.GoalsUI.init(window.App); }
  if (window.NotifUI) { window.NotifUI.init(window.App); }
  if (window.ShortcutsUI) { window.ShortcutsUI.init(window.App); }
  if (window.Notif) { window.Notif.init(); }
  // v35: Kalendarz Google – stan połączenia (ukrywa wydarzenia z Google, gdy rozłączony), ekran ustawień i automatyczna synchronizacja.
  if (window.GCal) { window.GCal.load(); }
  if (window.GCalUI) { window.GCalUI.init(window.App); }
  if (window.PolarUI) { window.PolarUI.init(window.App); }
  if (window.Polar) setTimeout(() => window.Polar.auto(), 2500);   // v36: pobranie nowych treningów przy otwarciu (co najwyżej co 15 min)
  if (window.GCal && window.GCal.state().on) { window.GCal.preload(); window.GCal.schedule(1500); }
  if (window.Goals) window.Goals.refresh(true);   // v67 (CE2): mierniki celów z modułów także przy starcie
  window.addEventListener('online', () => { if (window.GCal) window.GCal.schedule(1000); });
  window.addEventListener('hashchange', () => {
    navSync();
    if (homeWait) { homeCheck(); if (curHash() !== '#/' && navMode === 'replace') return; }   // v50.1: wynik skoku „domek”
    const r = route();
    if (r.name !== 'plan') S.sheet = null;
    S.del = null; S.bk = null; S.dp = null; S.sdel = null; S.sadd = null; S.moreOpen = null;
    if (window.DietUI) window.DietUI.onRoute(r);
    if (window.FinUI) window.FinUI.onRoute(r);
    if (window.TrainUI) window.TrainUI.onRoute(r);
    if (window.SettleUI) window.SettleUI.onRoute(r);
    if (window.HabitsUI) window.HabitsUI.onRoute(r);
    if (window.GoalsUI) window.GoalsUI.onRoute(r);
    if (window.ShortcutsUI) window.ShortcutsUI.onRoute(r);
    if (r.name === 'home' && window.SummaryUI) window.SummaryUI.reset();   // v47: podsumowanie wraca na bieżący miesiąc
    window.scrollTo(0, 0); render();
  });
  document.addEventListener('visibilitychange', () => {
    // v12: po powrocie do aplikacji następnego dnia wszystkie ekrany liczą się od nowa (także lista zakupów).
    // v15: tylko gdy zmienił się dzień. Na Androidzie wybór pliku (PDF, .xlsx, kopia) chowa aplikację; przerysowanie
    // po powrocie podmieniało pole pliku, zanim telefon przekazał wybrany plik – plik „znikał” i importu nie dało się zacząć.
    if (document.visibilityState === 'visible' && renderedDay !== C.todayKey()) render();
    // v35: po powrocie do aplikacji pobierz zmiany z Kalendarza Google (gdy logowanie jest jeszcze ważne).
    if (document.visibilityState === 'visible' && window.GCal) window.GCal.schedule(800);
    if (document.visibilityState === 'visible' && window.Polar) window.Polar.auto();
  });
  render();

  // v12: po wgraniu nowej wersji service worker przejmuje stronę – przeładowanie, żeby od razu działał nowy kod.
  if ('serviceWorker' in navigator && location.protocol !== 'file:') {
    const hadController = !!navigator.serviceWorker.controller;
    let reloaded = false;
    navigator.serviceWorker.addEventListener('controllerchange', () => { if (hadController && !reloaded) { reloaded = true; location.reload(); } });
    navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).then((r) => { r.update().catch(() => {}); }).catch(() => {});
  }
})();
