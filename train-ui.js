/* MyLife – moduł Trening: ekrany (v17).
   #/train – Trening (liczba treningów, czas od ostatniego, „Dodaj trening”, funkcje),
   #/train/cal – Aktywność fizyczna (kalendarz, v41), #/train/history – Historia treningów, #/train/progress – Postępy, #/train/edit/<id|new> – formularz.
   Kolor modułu: fiolet #B9A2FF (tło ikon #221C3A, ramka #4A3F7A).
   v36 (makieta v181/v182): dystans w kondycji, znaczniki treningu (kolor wg kolejności w rejestrze), wyszukiwarka i filtr znacznika
   w Historii, treningi z Polar Flow (ikona „Polar”, karta danych tylko do odczytu, edycja zachowuje src/pid/pol). */
(function () {
  'use strict';
  const C = window.Core, TR = window.Train;
  let A, I, esc;
  const R = () => A.render();
  const ic = (w, sw, body) => `<svg width="${w}" height="${w}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${body}</svg>`;
  const P = {
    cal: '<rect x="3.5" y="5" width="17" height="15" rx="2.5"></rect><path d="M3.5 10h17M8 3v4M16 3v4"></path><path d="M8 14h2M14 14h2M8 17h2"></path>',
    dumbbell: '<path d="M6.5 6.5v11M17.5 6.5v11M3.5 9v6M20.5 9v6M6.5 12h11"></path>',
    clock: '<path d="M3.5 12a8.5 8.5 0 1 0 2.6-6.1"></path><path d="M3.5 4.5v4h4"></path><path d="M12 8v4.5l3 1.5"></path>',
    trend: '<path d="M4 18 9 12l4 3 7-9"></path><path d="M15 6h5v5"></path>',
    plan: '<rect x="5" y="4" width="14" height="17" rx="2"></rect><path d="M9 4h6v3H9zM9 12h6M9 16h4"></path>',   // v48: Plan treningu (kartka z listą)
    book: '<path d="M5 4.5A1.5 1.5 0 0 1 6.5 3H19v15H6.5A1.5 1.5 0 0 0 5 19.5z"></path><path d="M5 19.5A1.5 1.5 0 0 0 6.5 21H19v-3"></path><path d="M9 8h6M9 12h6"></path>',   // v59: Katalog ćwiczeń
    rep: '<path d="M17 2l3 3-3 3"></path><path d="M4 11V9a4 4 0 0 1 4-4h12"></path><path d="M7 22l-3-3 3-3"></path><path d="M20 13v2a4 4 0 0 1-4 4H4"></path>'
  };
  const K = {
    plus: ic(20, 2, '<path d="M12 5v14M5 12h14"></path>'),
    chev: ic(20, 2, '<path d="m9 6 6 6-6 6"></path>'),
    down: ic(20, 2, '<path d="m6 9 6 6 6-6"></path>'),
    pencil: ic(18, 1.8, '<path d="M4 20h4L19 9a2.8 2.8 0 0 0-4-4L4 16v4Z"></path>'),
    trash: ic(18, 1.8, '<path d="M4 7h16"></path><path d="M10 11v6M14 11v6"></path><path d="M6 7l1 12a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2l1-12"></path><path d="M9 7V4h6v3"></path>'),
    x: ic(18, 2, '<path d="M6 6l12 12M18 6 6 18"></path>'),
    check: ic(16, 3, '<path d="m5 12 5 5L20 7"></path>'),
    search: ic(20, 2, '<circle cx="11" cy="11" r="7"></circle><path d="m20 20-3.5-3.5"></path>'),
    big: (p) => ic(26, 1.8, p)
  };
  const T = { draft: null, tried: false, confirm: false, flash: null, sel: null, day: null, dd: false, tabOpen: false, sg: null, sugg: [], q: '', tq: '', hideP: false, pview: 'ex', ptag: null, tday: null, tdd: false, cat: null, dup: null, smsg: null, qOpen: false, qMsg: '', pk: false, tm: 'main', cm: null, csel: '', mp: null, mf: null, mwk: 0, mm: 'sets', mpid: null };
  const MU = window.TrainMus;

  // ---------- Formatowanie ----------
  const MS = ['sty', 'lut', 'mar', 'kwi', 'maj', 'cze', 'lip', 'sie', 'wrz', 'paź', 'lis', 'gru'];
  const DS = ['ndz.', 'pon.', 'wt.', 'śr.', 'czw.', 'pt.', 'sob.'];
  const dl = (iso) => DS[C.parse(iso).getDay()] + ', ' + C.dmy(iso);
  const fmt = (n) => String(Math.round(n * 100) / 100).replace('.', ',');
  const num = (t) => { const v = parseFloat(String(t).replace(/\s/g, '').replace(',', '.')); return isFinite(v) ? v : null; };
  const pl = (n, a, b, c) => n + ' ' + C.plural(n, a, b, c);
  const kgTxt = (kg, bw) => (bw || kg === 0 ? 'ciężar własny' : fmt(kg) + ' kg');   // v29: „ciężar własny” zamiast „masa ciała”
  const norm = (t) => String(t).toLowerCase().replace(/ł/g, 'l').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  const grp = (n) => { const p = fmt(n).split(','); return p[0].replace(/\B(?=(\d{3})+(?!\d))/g, ' ') + (p[1] ? ',' + p[1] : ''); };
  const ivs = (x) => (x.iv && x.ivs ? x.ivs : []);
  function exDetail(x) {
    if (x.kind === 'str') return x.sets.map((r) => r.n + '×' + r.reps + ' · ' + kgTxt(r.kg, x.bw)).join('  +  ');
    return fmt(x.min) + ' min' + (ivs(x).length ? ' · interwał ' + ivs(x).map((v) => v.rounds + '×(' + v.work + ' s / ' + v.rest + ' s)').join(' + ') : '') + (x.watts ? ' · śr. ' + x.watts + ' W' : '') + (x.km ? ' · ' + fmt(x.km) + ' km' : '');
  }
  // v36: znaczniki – kolor wg miejsca w rejestrze (obrót odcienia o 137,508° z pominięciem 322°–22°, zarezerwowanych dla plakietki Polar).
  function hue(idx) { let k = -1; for (let i = 0; i < 4000; i++) { const h = (i * 137.508) % 360; if (h >= 322 || h <= 22) continue; k++; if (k === idx) return Math.round(h); } return 200; }
  // v38 (makieta v187): kolor kategorii z konfiguracji (paleta 32 kolorów), a bez niego – jak dotąd z obrotu odcienia.
  const tagCol = (reg, t) => TR.tagColors()[t] || 'hsl(' + hue(Math.max(0, reg.indexOf(t))) + ', 70%, 68%)';
  const PAL = ['#7BE0A0', '#5BD0E8', '#F2B94B', '#B79CFF', '#FF8F73', '#93A1B2', '#8FD14F', '#4FC3B8', '#6FA8FF', '#E58BE8', '#FFC27A', '#C8E26B', '#9AD1F0', '#D2B48C', '#3FD6A8', '#A5E86B', '#E8D44D', '#FFA24D', '#FF7B5C', '#C792EA', '#8E9BFF', '#4DA3FF', '#4DD0E1', '#80CBC4', '#B5C99A', '#E6B8A2', '#BCAAA4', '#CFD8DC', '#9FA8DA', '#D4E157', '#FFB74D', '#7986CB'];
  const frozen = () => { const reg = TR.tags(), c = TR.tagColors(); reg.forEach((t) => { if (!c[t]) c[t] = tagCol(reg, t); }); return c; };   // utrwala bieżące kolory przed zmianą
  const POLI = ic(13, 2.2, '<path d="M20 11a8 8 0 0 0-14-4.5L4 9"></path><path d="M4 4v5h5"></path><path d="M4 13a8 8 0 0 0 14 4.5l2-2.5"></path><path d="M20 20v-5h-5"></path>');
  const polBadge = () => `<span class="tpolb" title="Zsynchronizowany z Polar Flow">${POLI}Polar</span>`;
  // v39 (makieta v194/v195): trening ręczny wzbogacony danymi z Polar – plakietka „Polar” z ikoną splecionych ogniw łańcucha
  const LINKI = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="Połączony z Polar"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"></path><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"></path></svg>';
  const linkBadge = () => `<span class="tpolb tlinkb" title="Wzbogacony danymi z Polar Flow">${POLI}Polar${LINKI}</span>`;
  const metaRow = (w, reg) => (w.src === 'polar' || TR.linked(w) || (w.tags || []).length
    ? `<div class="tmeta">${w.src === 'polar' ? polBadge() : ''}${TR.linked(w) ? linkBadge() : ''}${(w.tags || []).map((t) => `<span class="ttag" style="--tc:${tagCol(reg, t)}">${esc(t)}</span>`).join('')}</div>` : '');
  const polRows = (p) => [['Kalorie', p.kcal != null ? p.kcal + ' kcal' : '—'], ['Tętno średnie / maks.', (p.hrAvg != null ? p.hrAvg : '—') + ' / ' + (p.hrMax != null ? p.hrMax : '—') + ' bpm']];   // v51 (makieta v236): bez obciążenia treningowego
  const polRowsL = (p) => polRows(p).concat(p.min ? [['Czas z zegarka', fmt(p.min) + ' min']] : [], p.start ? [['Start', p.start]] : []);
  const nv = (v) => (v != null ? v : '—');
  const qSub = (q) => (q.start ? 'start ' + q.start + ' · ' : '') + fmt(q.min || 0) + ' min · ' + nv(q.kcal) + ' kcal · tętno ' + nv(q.hrAvg) + '/' + nv(q.hrMax);
  const pairTxt = (q) => 'Polar ' + dl(q.d) + (q.start ? ', ' + q.start : '');
  const chipsOf = (s) => [pl(s.ex, 'ćwiczenie', 'ćwiczenia', 'ćwiczeń')].concat(s.sets ? [pl(s.sets, 'seria', 'serie', 'serii')] : []).concat(s.mins ? [fmt(s.mins) + ' min kondycji'] : []);
  const topbar = (title, back) => `<div class="topbar">${A.navBtns(back)}<h1>${esc(title)}</h1>${A.gearLink('margin-left:auto')}</div>`;
  const flashBar = () => (T.flash ? `<div class="bmsg tmsg" role="status"><span style="flex:1;min-width:0">${esc(T.flash.text)}</span>${T.flash.undo ? '<button data-a="trundo">Cofnij</button>' : ''}</div>` : '');

  // ---------- Trening (hub) ----------
  function viewHome() {
    const all = TR.list(), n = all.length, last = all[0];
    // v48 (makieta v223–v225): funkcje jako kafelki 2 w rzędzie (ikona i nazwa wyśrodkowane, bez opisu)
    const fn = (href, p, t) => `<a class="dfn ftile tfn" href="${href}"><div class="dico tico">${K.big(p)}</div><div class="t">${t}</div></a>`;
    return `<main class="screen">${topbar('Trening')}
      <div class="dscroll" data-scroll="train-home" style="padding-top:12px">
        ${flashBar()}
        <div class="tstats"><a class="dcard" href="#/train/history" aria-label="Liczba treningów: ${n}. Zobacz historię treningów"><div class="eyebrow">Liczba treningów</div><div class="v">${n}</div></a>
          ${last ? `<a class="dcard" href="#/train/day/${last.id}" aria-label="Ostatni trening: ${esc(dl(last.d))}. Zobacz ćwiczenia"><div class="eyebrow">Ostatni trening</div><div class="v">${esc(dl(last.d).replace(/^[^,]+, /, ''))}</div></a>`
            : '<div class="dcard"><div class="eyebrow">Ostatni trening</div><div class="v">—</div></div>'}</div>
        <button class="tprimary" data-a="trnew">${K.plus}<span>Dodaj trening</span></button>
        <div class="eyebrow" style="margin-top:4px">Funkcje</div>
        <div class="ftiles">${fn('#/train/plan', P.plan, 'Plan treningu')}
        ${fn('#/train/cal', P.cal, 'Aktywność fizyczna')}
        ${fn('#/train/history', P.clock, 'Historia treningów')}
        ${fn('#/train/progress', P.trend, 'Postępy')}
        ${fn('#/train/catalog', P.book, 'Katalog ćwiczeń')}
        ${window.TrainRecUI ? fn('#/train/recur', P.rep, 'Aktywności cykliczne') : ''}</div>
      </div></main>`;
  }

  // ---------- v58 (R19, makieta v304): partie mięśniowe ----------
  const isPol = (w) => w && w.src === 'polar';
  // Rząd „Partie” pod nazwą ćwiczenia siłowego w formularzu (albo notka „Wybierz partie” dla ćwiczenia spoza katalogu).
  function musRow(x, i) {
    if (!x || x.kind !== 'str' || !String(x.name || '').trim()) return '';
    const p = MU.part(x.name);
    if (!p.m) return `<div class="tmusneed"><span>Tego ćwiczenia nie ma w katalogu. Wybierz jego partie.</span><button data-a="trmpopen" data-i="${i}" aria-haspopup="dialog">Wybierz partie</button></div>`;
    return `<button class="tmusrow" data-a="trmpopen" data-i="${i}" aria-haspopup="dialog" aria-label="${esc('Partie ćwiczenia: ' + MU.desc(p) + '. Dotknij, aby zmienić.')}"><span class="l">Partie</span>${MU.chipsOf(p)}<span class="src">${p.src === 'own' ? 'ustawione przez Ciebie' : 'z katalogu'}</span></button>`;
  }
  function liveMus(i) {
    const D = T.draft, el = document.querySelector('[data-mus="' + i + '"]'); if (!el || !D || !D.ex[i]) return;
    const h = musRow(D.ex[i], i); el.innerHTML = h; el.hidden = !h;
  }
  const exMatch = (x, id) => { if (!id) return true; if (x.kind !== 'str') return false; const p = MU.part(x.name); return p.m === id || p.a.indexOf(id) >= 0; };
  // „Partie w tym planie” (formularz planu): chipy i sylwetka włączają filtr listy ćwiczeń.
  // v60 (makiety v313–v314): karta podglądu partii z mapą ciepła (serie) i zwijaniem; stan zwinięcia tylko do zmiany ekranu.
  const FOLD = () => T.fold || (T.fold = {});
  const foldBtn = (k, title) => { const f = !!FOLD()[k]; return `<button class="tmusfold" data-a="trmfold" data-k="${k}" aria-expanded="${!f}" aria-label="${esc(title + ' – ' + (f ? 'rozwiń' : 'zwiń'))}"><span>${title}</span><span class="ar${f ? '' : ' up'}">${K.down}</span></button>`; };
  const heatChip = (h, id) => `<span class="mhchip"><span class="d" style="background:${h.col(id)}" aria-hidden="true"></span>${esc(MU.by[id].n + ' · ' + h.txt(id))}</span>`;
  // Trening z dnia i formularz treningu
  function trainHeatCard(exs, k) {
    const sm = MU.sum(exs); if (!sm.has) return '';
    const h = MU.heatOf(exs), f = !!FOLD()[k];
    return `<div class="dcard tmuscard">${foldBtn(k, 'Partie w tym treningu')}
        ${f ? '' : `<div class="mchips">${h.ids.map((id) => heatChip(h, id)).join('')}</div>${MU.sil(h.fills, { label: 'Mapa ciepła partii w tym treningu, przód i tył' })}${MU.legend(h.note)}`}</div>`;
  }
  function liveTrainHeat() { const D = T.draft, el = document.querySelector('[data-tmus]'); if (D && !D.plan && el) el.innerHTML = trainHeatCard(D.ex, 'edit'); }
  // „Partie w tym planie” (formularz planu): chipy i sylwetka włączają filtr listy ćwiczeń.
  function planMus(D) {
    const sm = MU.sum(D.ex);
    if (!sm.has) return '';
    const h = MU.heatOf(D.ex), f = !!FOLD().plan;
    const mf = T.mf && (sm.mains.indexOf(T.mf) >= 0 || sm.auxs.indexOf(T.mf) >= 0) ? T.mf : null;
    const chipB = (id) => `<button class="tmfchip${mf === id ? ' on' : ''}" data-a="trmf" data-m="${id}" aria-pressed="${mf === id}" aria-label="${esc(MU.by[id].n + ': ' + h.txt(id) + (mf === id ? ' – filtr włączony' : ''))}"><span class="mhchip big"><span class="d" style="background:${h.col(id)}" aria-hidden="true"></span>${esc(MU.by[id].n + ' · ' + h.txt(id))}</span></button>`;
    return `<div class="dcard tmuscard">${foldBtn('plan', 'Partie w tym planie')}
        ${f ? '' : `<div class="tmfchips" role="group" aria-label="Partie w tym planie – dotknij, aby pokazać tylko ich ćwiczenia">${h.ids.map(chipB).join('')}</div>
        ${MU.sil(h.fills, { tap: 'trmf', label: 'Mapa ciepła partii w tym planie, przód i tył' })}${MU.legend(h.note)}`}
        ${mf ? `<button class="tmfclear" data-a="trmf" data-m="">Filtr: ${esc(MU.by[mf].n)} · pokaż wszystkie ćwiczenia</button>` : ''}
        ${f ? '' : `<div class="tmusnote">Dotknij partii albo obszaru sylwetki, aby pokazać tylko ćwiczenia z tą partią.${sm.none ? ' Bez partii: ' + pl(sm.none, 'ćwiczenie', 'ćwiczenia', 'ćwiczeń') + '.' : ''}</div>`}</div>`;
  }
  // Karta „Bez partii (n)” – Historia i Postępy „Wg partii”.
  function noneCard() {
    const l = MU.noneList(TR.list()); if (!l.length) return '';
    return `<div class="dcard tnonecard"><div class="h">Bez partii (${l.length})</div>
        <div class="s">Tych ćwiczeń nie ma w katalogu, więc nie liczą się w partiach. Jeden wybór dotyczy wszystkich treningów z taką nazwą.</div>
        ${l.map((e) => { const sub = e.n === 1 ? 'w 1 treningu' : 'w ' + e.n + ' treningach'; return `<button class="tnonerow" data-a="trmpopen" data-nm="${esc(e.name)}" aria-haspopup="dialog" aria-label="${esc(e.name + ', ' + sub + '. Dotknij, aby wybrać partie.')}"><span class="n">${esc(e.name)}</span><span class="c">${sub}</span>${K.chev}</button>`; }).join('')}</div>`;
  }
  // Okno „Partie: nazwa ćwiczenia” (pełny ekran).
  function musDialog() {
    const mp = T.mp; if (!mp) return '';
    const nm = mp.nm, c = MU.inCat(nm), own = MU.hasOwn(nm);
    const rows = MU.G.map((g) => {
      const isM = mp.m === g.id, isA = mp.a.indexOf(g.id) >= 0, dis = g.id === 'full' || isM || mp.m === 'full';
      return `<div class="tmprow"><span class="dot" style="background:${g.c}"></span><span class="nm">${esc(g.n)}</span>
          <button role="radio" class="mbt${isM ? ' on' : ''}" style="--mc:${g.c}" aria-checked="${isM}" aria-label="${esc(g.n + ': partia główna')}" data-a="trmpmain" data-m="${g.id}">Główna</button>
          <button role="checkbox" class="abt${isA ? ' on' : ''}" style="--mc:${g.c}${isA ? ';background:' + g.c + '33' : ''}" aria-checked="${isA}" aria-label="${esc(g.n + ': partia pomocnicza')}" data-a="trmpaux" data-m="${g.id}"${dis && !isA ? ' aria-disabled="true" disabled' : ''}>Pomocnicza</button></div>`;
    }).join('');
    return `<div class="tcover tmpover" role="dialog" aria-modal="true" aria-label="Partie ćwiczenia">
        <div class="topbar" style="padding:16px 8px 0 8px"><button class="iconbtn" data-a="trmpclose" aria-label="Zamknij bez zapisu">${K.x}</button><h2 class="tmpt">${esc('Partie: ' + nm)}</h2></div>
        <div class="tcbody" style="gap:4px">
          <div style="font-size:13px;color:var(--muted);line-height:1.4">${esc('Wybierz jedną partię główną i dowolnie wiele pomocniczych. Zmiana dotyczy wszystkich treningów i planów z ćwiczeniem „' + nm + '”, także dawnych.')}</div>
          <div class="tmphead" aria-hidden="true"><span style="flex:1">Partia</span><span class="c1">Główna</span><span class="c2">Pomocnicza</span></div>
          <div role="radiogroup" aria-label="Partia główna" style="display:contents">${rows}</div>
          <div role="status" class="tmpsum">${(mp.a.length ? 'Pomocnicze: ' + mp.a.length : 'Bez pomocniczych') + (mp.m === 'full' ? ' · „Całe ciało” działa jak partia główna bez pomocniczych' : '')}</div>
          ${own && c ? '<button class="tmprest" data-a="trmprest">Przywróć z katalogu</button>' : ''}
        </div>
        <div class="tcfoot" style="display:flex;gap:10px"><button class="btn2" style="height:52px;padding:0 20px" data-a="trmpclose">Anuluj</button>
          ${mp.m ? '<button class="tprimary" style="flex:1" data-a="trmpsave">Zapisz partie</button>' : '<button class="tprimary off" style="flex:1" data-a="trmpsave" aria-disabled="true" aria-label="Zapisz partie – najpierw wybierz partię główną">Wybierz partię główną</button>'}</div></div>`;
  }
  // Odświeżenie miejsc z partiami w formularzu po zmianie słownika (bez przerysowania pól nazw).
  function liveMusAll() { const D = T.draft; if (!D) return; D.ex.forEach((x, i) => liveMus(i)); }

  // ---------- Historia treningów ----------
  // v36: wyszukiwarka po nazwie (fragment, bez wielkości liter i polskich znaków) i filtr znacznika – łączą się.
  function histCards() {
    // v37 (makieta v183): znacznik wyszukiwany frazą (fragment), suwak ukrywa treningi z Polar
    const reg = TR.tags(), nq = norm(T.q.trim()), nt = norm(T.tq.trim());
    const list = TR.list().filter((w) => (!nq || norm(w.name || 'Trening').indexOf(nq) >= 0) && (!nt || (w.tags || []).some((t) => norm(t).indexOf(nt) >= 0)) && !(T.hideP && w.src === 'polar'));
    if (!list.length) return '<div class="dcard tnores" role="status">Brak treningów dla wybranych kryteriów.</div>';
    return list.map((w) => tCard(w, reg, true)).join('');
  }
  // Karta treningu (Historia; v41 – także „Aktywność fizyczna”, bez listy ćwiczeń)
  function tCard(w, reg, lines) {
    const s = TR.stats(w), chips = chipsOf(s), sm = lines && !isPol(w) ? MU.sum(w.ex) : null;
    return `<a class="dcard tcard" href="#/train/day/${w.id}" aria-label="Pokaż ćwiczenia z dnia ${esc(dl(w.d))}">
          <div style="display:flex;align-items:center;gap:8px"><div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:2px"><div class="tdate">${esc(dl(w.d))}</div><div class="tname">${esc(w.name || 'Trening')}</div>${s.vol > 0 ? `<div class="tvol">Suma ciężaru: ${grp(s.vol)} kg</div>` : ''}</div><div style="color:var(--dim);display:flex">${K.chev}</div></div>
          ${metaRow(w, reg)}
          <div class="tchips">${chips.map((c) => `<span>${esc(c)}</span>`).join('')}</div>
          ${sm && sm.has ? `<div class="thmus"><div class="mchips">${MU.chipsSum(sm, 'sm')}</div><div class="thsil">${MU.sil(MU.levels(sm.parts), { max: 112 })}</div></div>` : ''}
          ${lines ? `<div class="tlines">${w.ex.map((x) => { const p = isPol(w) ? null : MU.ofEx(x); return `<div><span>${esc(x.name)}${p && p.m ? `<span class="mchips xs">${MU.chipsOf(p, 'xs')}</span>` : ''}</span><span class="d">${esc(exDetail(x))}</span></div>`; }).join('')}</div>` : ''}</a>`;
  }

  // ---------- v41 (makieta v200): Aktywność fizyczna – kalendarz miesięczny i wpisy ----------
  const MN = ['Styczeń', 'Luty', 'Marzec', 'Kwiecień', 'Maj', 'Czerwiec', 'Lipiec', 'Sierpień', 'Wrzesień', 'Październik', 'Listopad', 'Grudzień'];
  const MG = ['stycznia', 'lutego', 'marca', 'kwietnia', 'maja', 'czerwca', 'lipca', 'sierpnia', 'września', 'października', 'listopada', 'grudnia'];
  function viewCal() {
    const td = C.todayKey(), cm = T.cm || td.slice(0, 7), Y = +cm.slice(0, 4), M = +cm.slice(5, 7);
    const sel = T.csel && T.csel.slice(0, 7) === cm ? T.csel : '';
    const all = TR.list(), reg = TR.tags(), byDay = {};
    all.forEach((w) => { (byDay[w.d] = byDay[w.d] || []).push(w); });
    const lead = (new Date(Y, M - 1, 1).getDay() + 6) % 7, dim = new Date(Y, M, 0).getDate(), total = Math.ceil((lead + dim) / 7) * 7;
    const pad = (n) => String(n).padStart(2, '0');
    let cells = '';
    for (let i = 0; i < total; i++) {
      const d = i - lead + 1;
      if (d < 1 || d > dim) { cells += '<span class="tcalc empty" aria-hidden="true"></span>'; continue; }
      const k = cm + '-' + pad(d), ws = byDay[k] || [], on = k === sel;
      const dots = ws.slice(0, 3).map((w) => `<span class="${w.src === 'polar' || w.pol ? 'p' : ''}"></span>`).join('');
      cells += `<button class="tcalc${ws.length ? ' has' : ''}${on ? ' on' : ''}${k === td ? ' today' : ''}" data-a="trcpick" data-k="${k}" aria-pressed="${on}" aria-label="${esc(dl(k) + (ws.length ? ', ' + pl(ws.length, 'trening', 'treningi', 'treningów') : ', brak treningów') + (k === td ? ', dziś' : ''))}"><span class="n">${d}</span><span class="dots">${dots}</span></button>`;
    }
    const items = all.filter((w) => w.d.slice(0, 7) === cm && (!sel || w.d === sel));   // TR.list(): od najnowszego
    const cnt = pl(items.length, 'trening', 'treningi', 'treningów');
    return `<main class="screen">${topbar('Aktywność fizyczna')}
      <div class="dscroll" data-scroll="train-cal">
        <div class="dcard tcalcard"><div class="tcalhead"><button class="dparr" data-a="trcnav" data-d="-1" aria-label="Poprzedni miesiąc">${I.prev}</button><div role="status" aria-live="polite" class="tcalm">${MN[M - 1]} ${Y}</div><button class="dparr" data-a="trcnav" data-d="1" aria-label="Następny miesiąc">${I.next}</button></div>
          <div class="tcalgrid tcalwd">${['Pn', 'Wt', 'Śr', 'Cz', 'Pt', 'Sb', 'Nd'].map((x) => `<span>${x}</span>`).join('')}</div>
          <div class="tcalgrid">${cells}</div>
          <div class="tcalleg"><span><i></i>trening</span><span><i class="p"></i>z Polar</span><span><i class="t"></i>dziś</span></div></div>
        <div class="tcallist"><div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:2px"><div class="eyebrow">${sel ? 'Wybrany dzień' : 'Wpisy w miesiącu'}</div><div class="tcalt">${esc(sel ? dl(sel) + ' · ' + cnt : MN[M - 1] + ' · ' + cnt)}</div></div>
          ${sel ? '<button class="tcalall" data-a="trcall">Cały miesiąc</button>' : ''}</div>
        ${items.length ? items.map((w) => tCard(w, reg, false)).join('')
          : `<div class="dcard tnores" role="status">${esc(sel ? 'Brak treningów w dniu ' + (+sel.slice(8)) + ' ' + MG[M - 1] + '. Wybierz inny dzień albo wróć do całego miesiąca.' : 'Brak treningów w tym miesiącu.')}</div>`}
      </div></main>`;
  }
  // v39 (makieta v194): karta „Z Polar do przypisania: N” – dopasowanie automatyczne, do 3 najbliższych datą ręcznych treningów, pominięcie.
  function queueCard() {
    const PQ = TR.polQ(); if (!PQ.length) return '';
    const dd = (a, b) => Math.abs(C.diffDays(a, b)), free = TR.polFree();
    const items = PQ.map((q) => {
      const cs = free.slice().sort((a, b) => dd(a.d, q.d) - dd(b.d, q.d) || b.id - a.id).slice(0, 3);
      return `<div class="tqitem"><div style="font-size:14px;font-weight:600">${esc(q.name + ' · ' + dl(q.d) + (q.start ? ', start ' + q.start : ''))}</div>
          <div style="font-size:12px;color:var(--muted)">${esc(fmt(q.min || 0) + ' min · ' + nv(q.kcal) + ' kcal · tętno śr./maks. ' + nv(q.hrAvg) + '/' + nv(q.hrMax) )}</div>
          <div class="tqeb">Połącz z treningiem</div>
          ${cs.length ? cs.map((w) => `<button class="tqcand${w.d === q.d ? ' same' : ''}" data-a="trqpick" data-p="${esc(q.pid)}" data-id="${w.id}" aria-label="${esc('Połącz z treningiem ' + (w.name || 'Trening') + ' ' + dl(w.d))}"><span style="flex:1;min-width:0;display:flex;flex-direction:column"><span style="font-size:14px">${esc(w.name || 'Trening')}</span><span style="font-size:12px;color:var(--muted)">${esc(dl(w.d))}</span></span>${w.d === q.d ? '<span class="tqsame">ten sam dzień</span>' : ''}</button>`).join('')
            : '<div style="font-size:13px;color:var(--muted)">Brak ręcznych treningów bez danych z Polar.</div>'}
          <button class="tqskip" data-a="trqskip" data-p="${esc(q.pid)}">Pomiń tę sesję</button></div>`;
    }).join('');
    return `<div class="dcard tqcard"><button class="tqhead" data-a="trqtog" aria-expanded="${T.qOpen}"><span style="color:var(--polar);display:flex">${POLI}</span><span style="flex:1;min-width:0;display:flex;flex-direction:column;gap:2px"><span style="font-size:15px;font-weight:600">Z Polar do przypisania: ${PQ.length}</span><span style="font-size:12px;color:var(--muted)">Sesje z zegarka, które nie trafiły do żadnego treningu</span></span><span class="frot${T.qOpen ? ' up' : ''}" style="display:flex;color:var(--muted)">${K.down}</span></button>
        ${T.qOpen ? `<div class="tqbody"><button class="tqauto" data-a="trqauto">Dopasuj automatycznie (po dacie)</button>
          ${T.qMsg ? `<div role="status" style="font-size:13px;line-height:1.4;color:var(--ok)">${esc(T.qMsg)}</div>` : ''}
          ${items}
          <div style="font-size:12px;line-height:1.4;color:var(--dim)">Automat łączy tylko wtedy, gdy tego dnia jest dokładnie jeden ręczny trening bez danych z Polar (i jedna sesja z zegarka). W pozostałych przypadkach wybierasz sam.</div></div>` : ''}</div>`;
  }
  function viewHistory() {
    const all = TR.list(), reg = TR.tags();
    return `<main class="screen">${topbar('Historia treningów')}
      <div class="dscroll" data-scroll="train-hist">${flashBar()}${queueCard()}
        ${all.length ? `<div class="thfind"><div class="thsearch"><span aria-hidden="true">${K.search}</span><input id="th-q" type="search" autocomplete="off" maxlength="40" placeholder="Szukaj po nazwie treningu" aria-label="Szukaj treningu po nazwie" value="${esc(T.q)}" data-in="train-q"></div>
            <input id="th-tq" class="thsel" type="search" autocomplete="off" maxlength="20" placeholder="Szukaj po kategorii (wpisz frazę)" aria-label="Szukaj po kategorii" value="${esc(T.tq)}" data-in="train-tq">
            <button class="thsw thcfg" data-a="trcatopen" data-m="hist" aria-haspopup="dialog">${CATI}<span style="flex:1">Konfiguracja kategorii</span><span style="font-size:12px;color:var(--muted)">${reg.length}</span></button>
            <button class="thsw" role="switch" aria-checked="${T.hideP}" data-a="trhidep"><span class="sw${T.hideP ? ' on' : ''}" aria-hidden="true"><span></span></span><span style="flex:1">Ukryj treningi z synchronizacji (Polar)</span></button></div>
          <div class="thlist" data-thlist>${histCards()}</div>`
        : `<div class="dcard tempty"><div style="color:var(--violet)">${K.big(P.dumbbell)}</div><div style="font-size:16px;font-weight:600">Brak treningów</div><div class="para" style="text-align:center">Dodaj pierwszy trening: wybierz datę i zapisz wykonane ćwiczenia.</div></div>`}
      </div>${catOverlay()}${musDialog()}</main>`;
  }
  // v38 (makieta v187/v190): „Konfiguracja kategorii” – wspólny ekran dla Historii (lista, usuwanie, dodawanie) i formularza
  // treningu (to samo + pola wyboru kategorii treningu; nowa kategoria od razu zaznaczona). Usunięcie znika też z treningów.
  const CATI = ic(18, 2, '<path d="M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L3 13V3h10l7.6 7.6a2 2 0 0 1 0 2.8z"></path><circle cx="7.5" cy="7.5" r="1.5"></circle>');
  function catOverlay() {
    const c = T.cat; if (!c) return '';
    const reg = TR.tags(), all = TR.list(), D = c.m === 'edit' ? T.draft : null;
    const usedC = reg.map((t) => tagCol(reg, t)), cur = c.col && PAL.indexOf(c.col) >= 0 ? c.col : (PAL.find((x) => usedC.indexOf(x) < 0) || PAL[0]);
    const rows = reg.map((t) => {
      const col = tagCol(reg, t), cnt = pl(all.filter((w) => (w.tags || []).indexOf(t) >= 0).length, 'trening', 'treningi', 'treningów');
      const del = `<button class="iconbtn soft tcdel" data-a="trcatdel" data-t="${esc(t)}" aria-label="${esc('Usuń kategorię ' + t)}">${K.x || '×'}</button>`;
      if (D) { const on = D.tags.indexOf(t) >= 0; return `<div class="tcrow"><button class="tccheck" role="checkbox" aria-checked="${on}" data-a="trcattog" data-t="${esc(t)}"><span class="box" style="border-color:${col};background:${on ? col : 'transparent'}">${on ? '✓' : ''}</span><span style="flex:1;min-width:0;font-size:15px;word-break:break-word">${esc(t)}</span></button>${del}</div>`; }
      return `<div class="tcrow"><span style="flex:none;width:10px;height:10px;border-radius:5px;background:${col}"></span><span style="flex:1;min-width:0;font-size:15px;word-break:break-word">${esc(t)}</span><span style="flex:none;font-size:12px;color:var(--muted)">${cnt}</span>${del}</div>`;
    }).join('');
    return `<div class="tcover" role="dialog" aria-modal="true" aria-label="Konfiguracja kategorii">
        <div class="topbar" style="padding:16px 8px 0 8px"><button class="iconbtn" data-a="trcatclose" aria-label="Zamknij">${K.x || '×'}</button><h1 style="font-size:22px">Konfiguracja kategorii</h1></div>
        <div class="tcbody">
          <div style="font-size:13px;color:var(--muted);line-height:1.4">${D ? 'Zaznacz kategorie tego ' + (D.plan ? 'planu' : 'treningu') + '. Własne kategorie dodajesz i usuwasz tutaj, a kolor wybierasz z palety.' : 'Własne kategorie treningów. Sam dodajesz je i usuwasz, a kolor wybierasz z palety.'}</div>
          ${reg.length ? rows : '<div style="font-size:13px;color:var(--muted);line-height:1.4">Brak kategorii. Wpisz nazwę poniżej i dodaj pierwszą.</div>'}
          <div class="eyebrow" style="padding-top:6px">Kolor nowej kategorii</div>
          <div class="tcpal" role="radiogroup" aria-label="Kolor nowej kategorii">${PAL.map((x, i) => `<button role="radio" aria-checked="${x === cur}" aria-label="Kolor ${i + 1}" data-a="trcatcol" data-c="${x}"><span style="background:${x};box-shadow:0 0 0 2px ${x === cur ? 'var(--text)' : 'transparent'}"></span></button>`).join('')}</div>
          <div style="display:flex;gap:8px;padding-top:4px"><input id="tc-catname" class="tin txt" style="flex:1;min-width:0" type="text" maxlength="20" autocomplete="off" enterkeyhint="done" placeholder="Nazwa kategorii" aria-label="Nazwa nowej kategorii" value="${esc(c.name)}" data-in="train-catname"><button class="tcadd" data-a="trcatadd">Dodaj</button></div>
          ${c.err ? `<div role="alert" style="font-size:13px;color:var(--danger)">${esc(c.err)}</div>` : ''}
          <div style="font-size:12px;color:var(--dim);line-height:1.4">Po usunięciu kategorii znika ona ze wszystkich treningów i planów. Kolory kategorii z palety nie obejmują różu synchronizacji z Polar.</div>
        </div>
        <div class="tcfoot"><button class="primary" style="background:#5BD0E8;color:#06222A" data-a="trcatclose">Gotowe</button></div></div>`;
  }

  // ---------- Trening z dnia (v18, makieta TrainDay) ----------
  function viewDay(arg) {
    const all = TR.list();
    const w = TR.get(arg) || all[0] || null;
    if (!w) return `<main class="screen">${topbar('Trening z dnia')}<div class="dscroll">${flashBar()}<div class="dcard tempty"><div class="para" style="text-align:center">Brak zapisanych treningów.</div></div></div></main>`;
    const s = TR.stats(w);
    const exs = w.ex.map((x) => {
      let rows, sum = '';
      if (x.kind === 'str') {
        rows = x.sets.map((r) => [r.n + ' × ' + r.reps + ' powt.', kgTxt(r.kg, x.bw)]);
        const n = x.sets.reduce((t, r) => t + r.n, 0), v = TR.volOf(x);
        sum = 'Razem: ' + pl(n, 'seria', 'serie', 'serii') + (v > 0 ? ' · suma ciężaru ' + grp(v) + ' kg' : '');
      } else {
        rows = [['Czas', fmt(x.min) + ' min']].concat(ivs(x).map((v) => ['Interwał: ' + pl(v.rounds, 'runda', 'rundy', 'rund'), v.work + ' s / ' + v.rest + ' s'])).concat(x.watts ? [['Średnia moc', x.watts + ' W']] : []).concat(x.km ? [['Dystans', fmt(x.km) + ' km']] : []);
      }
      const mp = isPol(w) ? null : MU.ofEx(x);
      return `<div class="dcard tdex"><div class="tdh"><div class="nm">${esc(x.name)}</div><span class="kind">${x.kind === 'str' ? 'Siłowe' : 'Kondycyjne'}</span></div>
          ${mp && mp.m ? `<div class="mchips">${MU.chipsOf(mp, 'sm')}</div>` : ''}
          <div class="tdrows">${rows.map((r) => `<div><span>${esc(r[0])}</span><span class="b">${esc(r[1])}</span></div>`).join('')}</div>
          ${sum ? `<div class="tsum">${esc(sum)}</div>` : ''}</div>`;
    }).join('');
    return `<main class="screen">${topbar('Trening z dnia')}
      <div class="dscroll" data-scroll="train-day">${flashBar()}
        <div class="dcard trdayhead"><div class="tdate">${esc(dl(w.d))}</div><div class="tname" style="font-size:20px">${esc(w.name || 'Trening')}</div>
          ${s.vol > 0 ? `<div class="tvol" style="font-size:14px">Suma ciężaru: ${grp(s.vol)} kg</div>` : ''}
          ${metaRow(w, TR.tags())}
          <div class="tchips">${chipsOf(s).map((c) => `<span>${esc(c)}</span>`).join('')}</div></div>
        ${w.src === 'polar' && w.pol ? `<div class="dcard tpolcard"><div class="h">Dane z Polar Flow (tylko do odczytu)</div>${polRows(w.pol).map((r) => `<div class="r"><span>${esc(r[0])}</span><span class="b">${esc(r[1])}</span></div>`).join('')}</div>` : ''}
        ${dayPolar(w)}
        ${isPol(w) ? '' : trainHeatCard(w.ex, 'day')}
        <div class="eyebrow" style="margin-top:2px">Wykonane ćwiczenia</div>
        ${exs}
        <a class="taddex" style="height:48px" href="#/train/edit/${w.id}">${K.pencil}<span>Edytuj trening</span></a>
        <button class="tplcopy" data-a="trplancopy" data-id="${w.id}">${ic(20, 1.8, P.plan)}<span>Skopiuj do planu treningowego</span></button>
      </div>${dupDialog()}</main>`;
  }

  // v48 (makieta v227): okno „Taki plan już istnieje” (plany z takimi samymi nazwami ćwiczeń)
  function dupDialog() {
    const d = T.dup; if (!d) return '';
    return `<div class="modal-wrap tdupwrap"><div class="modal tdup" role="alertdialog" aria-modal="true" aria-label="Plan już istnieje">
        <div class="tduph">${ic(20, 2, '<path d="M12 3 2 20h20L12 3Z"></path><path d="M12 10v4M12 17h.01"></path>')}Taki plan już istnieje</div>
        <div style="font-size:14px;line-height:1.45;color:var(--text-2)">${d.names.length === 1 ? 'W planach jest już plan z takimi samymi ćwiczeniami jak ten trening:' : 'W planach są już plany z takimi samymi ćwiczeniami jak ten trening:'}</div>
        ${d.names.map((n) => `<div class="tdupn">${esc(n)}</div>`).join('')}
        <div style="display:flex;flex-direction:column;gap:8px;padding-top:4px"><button class="tdupyes" data-a="trdupyes">Skopiuj mimo to</button><button class="btn2" style="height:48px" data-a="trdupno">Anuluj</button></div></div></div>`;
  }

  // ---------- v48 (makieta v222): Plan treningu – lista szablonów ----------
  function viewPlan() {
    const reg = TR.tags(), ps = TR.plans();
    const line = (x) => `<div class="tplline"><span>${esc(x.name)}</span><span class="d">${esc(x.kind === 'str' ? pl(x.sets.reduce((t, q) => t + (q.n || 0), 0), 'seria', 'serie', 'serii') : fmt(x.min || 0) + ' min')}</span></div>`;
    const card = (p) => `<div class="dcard tplcard"><div style="display:flex;align-items:flex-start;gap:8px"><div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:6px">
          <div class="tplname">${esc(p.name)}</div><div style="font-size:12px;color:var(--muted)">${pl(p.ex.length, 'ćwiczenie', 'ćwiczenia', 'ćwiczeń')}</div>
          ${p.tags.length ? `<div class="tmeta">${p.tags.map((t) => `<span class="ttag" style="--tc:${tagCol(reg, t)}">${esc(t)}</span>`).join('')}</div>` : ''}</div>
          <a class="tplpen" href="#/train/plan/${p.id}" aria-label="${esc('Edytuj plan ' + p.name)}">${K.pencil}</a></div>
        ${(() => { const sm = MU.sum(p.ex); return sm.has ? `<div class="thmus"><div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:6px"><div style="font-size:12px;color:var(--muted)">Partie w tym planie</div><div class="mchips">${MU.chipsSum(sm, 'sm')}</div></div><div class="thsil">${MU.sil(MU.levels(sm.parts), { max: 112 })}</div></div>` : ''; })()}
        ${p.ex.length ? `<div class="tpllines">${p.ex.slice(0, 4).map(line).join('')}${p.ex.length > 4 ? `<div style="font-size:12px;color:var(--dim)">+ ${p.ex.length - 4} więcej</div>` : ''}</div>` : ''}
        <button class="tpluse" data-a="trplanuse" data-id="${p.id}">${ic(20, 2, '<path d="M8 5v14l11-7z"></path>')}<span>Użyj jako trening</span></button>
        <button class="tplsched" data-a="trsched" data-id="${p.id}" aria-haspopup="dialog">${ic(20, 1.8, '<rect x="3.5" y="5" width="17" height="15" rx="3"></rect><path d="M8 3v4M16 3v4M3.5 10h17M12 13v4M10 15h4"></path>')}<span>Zaplanuj trening</span></button></div>`;
    return `<main class="screen">${topbar('Plan treningu')}
      <div class="dscroll" data-scroll="train-plan">${flashBar()}
        <div style="font-size:13px;line-height:1.4;color:var(--muted)">Szablony treningów: skonfiguruj ćwiczenia raz i używaj ich jako nowego treningu. Plan nie ma daty i nie trafia do historii, dopóki nie użyjesz go jako treningu.</div>
        <button class="tprimary" data-a="trplannew">${K.plus}<span>Nowy plan</span></button>
        ${T.smsg ? `<div class="tplmsg" role="status"><span>${esc(T.smsg.text)}</span><button data-a="trschedday" data-k="${T.smsg.k}">Zobacz w planie dnia</button></div>` : ''}
        <div class="eyebrow" style="margin-top:4px">Zapisane plany · ${ps.length}</div>
        ${ps.length ? ps.map(card).join('') : '<div class="dcard" style="font-size:14px;line-height:1.4;color:var(--muted)">Brak planów. Dotknij „Nowy plan”, żeby zapisać pierwszy szablon.</div>'}
      </div></main>`;
  }

  // v39 (makieta v194): „Trening z dnia” – dane z Polar dołączone (Odłącz) albo wybór sesji z kolejki (te z tego samego dnia na górze).
  function dayPolar(w) {
    if (w.src === 'polar') return '';
    if (TR.linked(w)) {
      return `<div class="dcard tpolcard"><div class="h" style="display:flex;align-items:center;gap:6px">${POLI}Dane z Polar Flow dołączone do treningu</div>${polRowsL(w.pol).map((r) => `<div class="r"><span>${esc(r[0])}</span><span class="b">${esc(r[1])}</span></div>`).join('')}
          <div style="font-size:12px;line-height:1.4;color:var(--muted)">${w.pol.auto ? 'Dopasowano automatycznie po dacie treningu.' : 'Połączono ręcznie.'} Ćwiczenia, serie i ciężary zostają Twoje – dane z Polar są tylko do odczytu.</div>
          <button class="tqunl" data-a="trqunlink" data-id="${w.id}">Odłącz od Polar</button></div>`;
    }
    const PQ = TR.polQ();
    if (!PQ.length && !(window.Polar && window.Polar.state().on)) return '';
    const pq = PQ.slice().sort((a, b) => ((b.d === w.d) - (a.d === w.d)) || (a.d < b.d ? 1 : a.d > b.d ? -1 : 0));
    return `<div class="dcard tpolcard tpollink"><div class="h" style="display:flex;align-items:center;gap:6px">${POLI}Polar Flow</div>
        <div style="font-size:13px;line-height:1.4;color:var(--muted)">Ten trening nie ma danych z zegarka. Połącz go z sesją z Polar Flow (kalorie, tętno), a ćwiczenia zostaną bez zmian.</div>
        <button class="tqauto" data-a="trqpk" aria-expanded="${T.pk}">${T.pk ? 'Zwiń listę sesji' : 'Połącz z treningiem z Polar'}</button>
        ${T.pk ? `<div class="tqlist">${pq.length ? pq.map((q) => `<button class="tqses${q.d === w.d ? ' same' : ''}" data-a="trqpick" data-p="${esc(q.pid)}" data-id="${w.id}" aria-label="${esc('Połącz z sesją ' + q.name + ' ' + dl(q.d))}"><span style="flex:1;min-width:0;display:flex;flex-direction:column;gap:2px"><span style="font-size:14px;font-weight:600">${esc(q.name + ' · ' + dl(q.d))}</span><span style="font-size:12px;color:var(--muted)">${esc(qSub(q))}</span></span>${q.d === w.d ? '<span class="tqsame">ten sam dzień</span>' : ''}</button>`).join('')
          : '<div style="padding:12px 14px;font-size:13px;color:var(--muted);line-height:1.4">Brak sesji z Polar do przypisania. Pobierzesz je w Ustawieniach → Polar Flow („Synchronizuj teraz”).</div>'}</div>` : ''}</div>`;
  }

  // ---------- Postępy ----------
  // v37 (makieta v185/v186): przełącznik Ćwiczenie · Wg znacznika (stan nie jest pamiętany po wyjściu z ekranu)
  function viewProgress() {
    const tabs = `<div class="seg tv tint" role="radiogroup" aria-label="Widok postępów">${[['ex', 'Ćwiczenie'], ['tag', 'Wg kategorii'], ['mus', 'Wg partii']].map(([v, l]) => `<button role="radio" aria-checked="${T.pview === v}" class="${T.pview === v ? 'on' : ''}" data-a="trpview" data-v="${v}">${l}</button>`).join('')}</div>`;
    return `<main class="screen">${topbar('Postępy')}
      <div class="dscroll" data-scroll="train-prog">${tabs}${T.pview === 'tag' ? progTag() : T.pview === 'mus' ? progMus() : progEx()}</div>${musDialog()}</main>`;
  }
  // Postępy wg kategorii (v37, v38 – makieta v187): wybór z listy rozwijanej (kropka koloru, liczba treningów); tylko treningi
  // wpisane w aplikacji (bez Polar); miara – suma ciężaru, a gdy żaden trening kategorii nie ma ćwiczeń siłowych – czas kondycji.
  // Wykres jak w „Ćwiczenie”: przewijany poziomo, punkt wybiera wynik (dymek); wiersz tabeli otwiera „Trening z dnia”.
  function progTag() {
    const reg = TR.tags(), own = TR.list().filter((w) => w.src !== 'polar');
    const used = reg.filter((t) => own.some((w) => (w.tags || []).indexOf(t) >= 0));
    const note = '<div style="font-size:12px;line-height:1.4;color:var(--dim);padding-top:6px;border-top:1px solid var(--line)">Liczone są tylko treningi wpisane w aplikacji. Treningi zsynchronizowane z Polar Flow nie są brane pod uwagę. Dla treningów z ćwiczeniami siłowymi miarą jest suma ciężaru (serie × powtórzenia × kg, bez ciężaru własnego), dla samej kondycji – czas (min).</div>';
    if (!used.length) return `<div class="dcard" style="gap:10px"><div class="eyebrow">Postępy wg kategorii</div><div class="para" style="font-size:13px;line-height:1.45">Brak kategorii. Dodaj kategorię przy treningu (np. „siłowy”), a tu zobaczysz postępy treningów z tą kategorią.</div></div>`;
    const sel = used.indexOf(T.ptag) >= 0 ? T.ptag : used[0], col = tagCol(reg, sel);
    const cnt = (t) => own.filter((w) => (w.tags || []).indexOf(t) >= 0).length;
    const ws0 = own.filter((w) => (w.tags || []).indexOf(sel) >= 0).sort((a, b) => (a.d < b.d ? -1 : a.d > b.d ? 1 : a.id - b.id));
    // v39 (makieta v194): miara Ciężar / czas · Kalorie · Śr. tętno (dwie ostatnie – tylko treningi z danymi z Polar)
    const tm = T.tm || 'main', pk = tm === 'kcal' ? 'kcal' : 'hrAvg';
    const ws = tm === 'main' ? ws0 : ws0.filter((w) => TR.linked(w) && w.pol[pk] != null);
    const vol = (w) => TR.stats(w).vol, mins = (w) => Math.round(TR.stats(w).mins * 10) / 10;
    const hasVol = ws.some((w) => vol(w) > 0);
    const val = (w) => (tm !== 'main' ? w.pol[pk] : hasVol ? vol(w) : mins(w)), unit = tm === 'kcal' ? ' kcal' : tm === 'hr' ? ' bpm' : hasVol ? ' kg' : ' min';
    const lbl = tm === 'kcal' ? ['Ostatni (kalorie)', 'Kalorie z Polar', 'kcal (Polar)', 'Kalorie'] : tm === 'hr' ? ['Ostatni (śr. tętno)', 'Średnie tętno z Polar', 'bpm (Polar)', 'Śr. tętno']
      : hasVol ? ['Ostatni (suma ciężaru)', 'Suma ciężaru', 'kg (suma ciężaru)', 'Suma ciężaru'] : ['Ostatni (czas)', 'Czas kondycji', 'min (czas)', 'Czas'];
    const tmSeg = `<div class="seg tv tint tmseg" role="radiogroup" aria-label="Miara">${[['main', 'Ciężar / czas'], ['kcal', 'Kalorie'], ['hr', 'Śr. tętno']].map(([v, l]) => `<button role="radio" aria-checked="${tm === v}" class="${tm === v ? 'on' : ''}" data-a="trtm" data-v="${v}">${l}</button>`).join('')}</div>`
      + (tm !== 'main' ? `<div style="font-size:12px;line-height:1.4;color:var(--polar)">Liczone tylko treningi z danymi z Polar: ${ws.length} z ${ws0.length}. Dane z zegarka dołączasz w „Trening z dnia” albo automatycznie po synchronizacji.</div>` : '');
    const n = ws.length, prev = n > 1 ? val(ws[n - 2]) : 0, last = n ? val(ws[n - 1]) : 0, g = Math.round((last - prev) * 100) / 100;   // v51 (makieta v236): ZMIANA = ostatni − poprzedni
    const si = T.tday != null && ws.some((w) => w.id === T.tday) ? ws.findIndex((w) => w.id === T.tday) : n - 1;
    const gc = (v) => (v > 0 ? 'g' : v < 0 ? 'b' : 'n'), sgn = (v) => (v > 0 ? '+' : v < 0 ? '−' : '') + grp(Math.abs(v));
    let chart = '';
    if (n >= 2) {
      const vs = ws.map(val), hi = Math.max(...vs, 1), lo = Math.min(...vs, hi), rg = Math.max(hi - lo, 1);
      const H = 176, W = Math.max(300, 56 + (n - 1) * 72), px = (i) => 28 + (W - 56) * i / (n - 1), py = (v) => 146 - 106 * (v - lo) / rg;
      const grid = [hi, (hi + lo) / 2, lo], sw = ws[si];
      chart = `<div style="display:flex;flex-direction:column;gap:4px"><div class="dhead"><div class="eyebrow">${lbl[1]}</div><div style="font-size:12px;color:var(--muted)">${lbl[2]}</div></div>
          <div class="wchart tchart">
          <div class="wy" aria-hidden="true">${grid.map((v) => `<div style="top:${py(v) - 8}px">${grp(Math.round(v * 10) / 10)}</div>`).join('')}</div>
          <div class="wscroll" tabindex="0" aria-label="${esc('Wykres treningów z kategorią ' + sel + ', przewijany w poziomie')}" data-scroll="train-tchart" data-autoend="1"><div style="position:relative;width:${W}px;height:${H}px">
            ${grid.map((v) => `<div class="wgrid" style="top:${py(v)}px"></div>`).join('')}
            <svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" aria-hidden="true" style="position:absolute;inset:0"><polyline points="${ws.map((w, i) => px(i).toFixed(1) + ',' + py(val(w)).toFixed(1)).join(' ')}" fill="none" stroke="${col}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"></polyline></svg>
            ${A.chartTip(px(si), py(val(sw)), W, esc(dl(sw.d)), esc(grp(val(sw)) + unit), col)}
            ${ws.map((w, i) => `<button class="wdot tgd${i === si ? ' on' : ''}" style="left:${(px(i) - 14).toFixed(1)}px;top:${(py(val(w)) - 14).toFixed(1)}px;--tc:${col}" data-a="trtday" data-id="${w.id}" aria-label="${esc(dl(w.d) + ': ' + grp(val(w)) + unit)}"><span></span></button>`).join('')}
          </div></div>
          <div style="display:flex;justify-content:space-between;font-size:11px;color:var(--muted)"><span>${esc(dl(ws[0].d).replace(/^[^,]+, /, ''))}</span><span>${esc(dl(ws[n - 1].d).replace(/^[^,]+, /, ''))}</span></div></div></div>`;
    }
    const mx = Math.max(1, ...ws.map(val));
    const rows = ws.map((w, i) => {
      const v = val(w), d = i ? Math.round((v - val(ws[i - 1])) * 100) / 100 : null;
      return `<a class="tgrow${i === si ? ' on' : ''}" href="#/train/day/${w.id}" aria-label="${esc('Otwórz trening z dnia ' + dl(w.d))}"><div style="display:flex;align-items:center;gap:8px"><span style="flex:1;min-width:0;font-size:13px;color:var(--text-2)">${esc(dl(w.d))}<span style="display:block;font-size:12px;color:var(--muted)">${esc(w.name || 'Trening')}</span></span><span class="v">${grp(v) + unit}</span><span class="d ${d == null ? '' : gc(d)}">${d == null ? 'pierwszy' : sgn(d)}</span></div>
          <div class="bar"><div style="width:${Math.round(100 * v / mx)}%;background:${col}"></div></div></a>`;
    }).reverse().join('');
    return `<div class="dcard" style="gap:10px"><div class="eyebrow">Postępy wg kategorii</div>
        <div class="ddrop"><button class="select${T.tdd ? ' open tv' : ''}" data-a="trtdd" aria-haspopup="listbox" aria-expanded="${T.tdd}" aria-label="${esc('Kategoria: ' + sel)}"><span style="min-width:0;display:flex;align-items:center;gap:8px"><span class="tgdotc" style="background:${col}"></span>${esc(sel)}</span><span class="frot${T.tdd ? ' up' : ''}" style="display:flex">${K.down}</span></button>
          ${T.tdd ? `<div class="bdlist" role="listbox" aria-label="Kategorie">${used.map((t) => `<button role="option" class="bdopt tv${t === sel ? ' on' : ''}" aria-selected="${t === sel}" data-a="trptag" data-t="${esc(t)}"><span style="display:flex;align-items:center;gap:8px"><span class="tgdotc" style="background:${tagCol(reg, t)}"></span>${esc(t)}</span><span class="sub">${pl(cnt(t), 'trening', 'treningi', 'treningów')}</span></button>`).join('')}</div>` : ''}</div>
        ${tmSeg}
        <div class="tstats in tg3 teq"><div><div class="l">Treningi</div><div class="v">${n}</div></div><div><div class="l">Ostatni</div><div class="v">${n ? grp(last) + unit : '—'}</div></div><div><div class="l">Zmiana</div><div class="v ${n > 1 ? gc(g) : ''}">${n > 1 ? sgn(g) + unit : '—'}</div></div></div>
        ${chart}
        <div style="font-size:12px;color:var(--muted)">Dotknij punktu, aby zobaczyć wynik. Dotknij wiersza, aby przejść do treningu.</div>
        <div style="display:flex;flex-direction:column"><div class="bhcols" aria-hidden="true"><span style="flex:1">Data</span><span style="width:84px;text-align:right">${lbl[3]}</span><span style="width:62px;text-align:right">Zmiana</span></div>${rows}</div>
        ${note}</div>`;
  }
  function progEx() {
    const all = TR.progress();
    if (!all.length) return `<div class="dcard tempty"><div class="para" style="text-align:center">Brak ćwiczeń do śledzenia. Dodaj trening z ćwiczeniem siłowym albo kondycyjnym ze średnią mocą, aby śledzić postępy.</div></div>`;
    // v20/v25: domyślnie ćwiczenie z najnowszym wynikiem (siłowe albo kondycyjne z mocą) – wykres na najnowszych danych.
    const newest = () => { let b = null, bk = null; all.forEach((x) => x.rows.forEach((r) => { if (!b || r.d > b.d || (r.d === b.d && r.id > b.id)) { b = r; bk = x.key; } })); return bk; };
    const cur = all.find((x) => x.key === T.sel) || all.find((x) => x.key === newest()) || all[0];
    const rows = cur.rows, n = rows.length, kgs = rows.map((r) => r.kg), best = Math.max(...kgs);
    const card = cur.card, unit = card ? 'W' : 'kg', step = card ? 10 : 2.5;
    const vt = (v) => fmt(v) + ' ' + unit, rt = (r) => (card ? (r.reps ? fmt(r.reps) + ' min' : '—') : String(r.reps));
    const si = T.day != null && rows.some((r) => r.id === T.day) ? rows.findIndex((r) => r.id === T.day) : n - 1;
    const sel = rows[si];
    const sg = (v) => (v > 0 ? '+' : v < 0 ? '−' : '') + fmt(Math.abs(v)) + ' ' + unit;
    const dc = (v) => (v > 0 ? 'g' : v < 0 ? 'b' : 'n');
    const gain = n > 1 ? Math.round((rows[n - 1].kg - rows[n - 2].kg) * 100) / 100 : null;   // v51 (makieta v236): od poprzedniego treningu
    let chart = '<div class="para" style="padding:12px 0">Do wykresu potrzebne są co najmniej dwa treningi z tym ćwiczeniem.</div>';
    if (n >= 2) {
      const lo = Math.floor((Math.min(...kgs) - step) / step) * step, hi = Math.ceil((Math.max(...kgs) + step) / step) * step;
      const H = 176, W = Math.max(300, 56 + (n - 1) * 72), X0 = 28, X1 = W - 28, Y0 = 24, Y1 = 150;
      const px = (i) => X0 + (X1 - X0) * i / (n - 1), py = (v) => Y1 - (Y1 - Y0) * (v - lo) / ((hi - lo) || 1);
      const grid = [hi, (hi + lo) / 2, lo];
      chart = `<div class="wchart tchart">
          <div class="wy" aria-hidden="true">${grid.map((g) => `<div style="top:${py(g) - 8}px">${fmt(g)}</div>`).join('')}</div>
          <div class="wscroll" tabindex="0" aria-label="${card ? 'Wykres średniej mocy' : 'Wykres największego ciężaru'}, przewijany w poziomie" data-scroll="train-chart" data-autoend="1"><div style="position:relative;width:${W}px;height:${H}px">
            ${grid.map((g) => `<div class="wgrid" style="top:${py(g)}px"></div>`).join('')}
            <svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" aria-hidden="true" style="position:absolute;inset:0"><polyline points="${rows.map((r, i) => px(i).toFixed(1) + ',' + py(r.kg).toFixed(1)).join(' ')}" fill="none" stroke="var(--violet)" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"></polyline></svg>
            ${A.chartTip(px(si), py(sel.kg), W, esc(dl(sel.d)), esc(vt(sel.kg) + (card ? ' · ' : ' × ') + rt(sel)), 'var(--violet)')}
            ${rows.map((r, i) => `<button class="wdot${i === si ? ' on' : ''}${r.kg === best ? ' best' : ''}" style="left:${(px(i) - 14).toFixed(1)}px;top:${(py(r.kg) - 14).toFixed(1)}px" data-a="trday" data-id="${r.id}" aria-label="${esc(dl(r.d) + ': ' + vt(r.kg))}"><span></span></button>`).join('')}
          </div></div>
          <div style="display:flex;justify-content:space-between;font-size:11px;color:var(--muted)"><span>${esc(dl(rows[0].d).replace(/^[^,]+, /, ''))}</span><span>${esc(dl(rows[n - 1].d).replace(/^[^,]+, /, ''))}</span></div></div>`;
    }
    const tab = rows.map((r, i) => {
      const d = i === 0 ? null : Math.round((r.kg - rows[i - 1].kg) * 100) / 100;
      return `<a class="bhrow trow${i === si ? ' on' : ''}" href="#/train/day/${r.id}" aria-label="Otwórz trening z dnia ${esc(dl(r.d))}"><span class="dt">${esc(dl(r.d))}</span><span class="v">${fmt(r.kg)}</span><span class="r">${esc(rt(r))}</span><span class="d ${d == null ? '' : dc(d)}">${d == null ? 'pierwszy' : d === 0 ? '0' : sg(d)}</span></a>`;   // v38: wiersz otwiera „Trening z dnia”
    }).reverse().join('');
    return `
        <div class="dcard" style="gap:8px"><div class="eyebrow">Ćwiczenie</div>
          <div class="ddrop"><button class="select${T.dd ? ' open tv' : ''}" data-a="trdd" aria-haspopup="listbox" aria-expanded="${T.dd}" aria-label="Ćwiczenie: ${esc(cur.name + (card ? ' · moc' : ''))}"><span style="min-width:0">${esc(cur.name + (card ? ' · moc' : ''))}</span><span class="frot${T.dd ? ' up' : ''}" style="display:flex">${K.down}</span></button>
            ${T.dd ? `<div class="bdlist" role="listbox" aria-label="Ćwiczenia">${all.map((x) => `<button role="option" class="bdopt tv${x.key === cur.key ? ' on' : ''}" aria-selected="${x.key === cur.key}" data-a="trpick" data-k="${esc(x.key)}"><span>${esc(x.name + (x.card ? ' · moc' : ''))}</span><span class="sub">${pl(x.rows.length, 'trening', 'treningi', 'treningów')}</span></button>`).join('')}</div>` : ''}</div>
          <div class="tstats in"><div><div class="l">Rekord</div><div class="v" style="color:var(--violet)">${esc(vt(best))}</div></div>
            <div><div class="l">Od poprzedniego</div><div class="v ${gain == null ? '' : dc(gain)}">${gain == null ? '—' : sg(gain)}</div></div></div></div>
        <div class="dcard" style="gap:4px"><div class="dhead"><div class="eyebrow">${card ? 'Średnia moc' : 'Największy ciężar'}</div><div style="font-size:12px;color:var(--muted)">${unit}</div></div>${chart}</div>
        <div class="dcard tight"><button class="bhhead" data-a="trtab" aria-expanded="${T.tabOpen}"><span class="eyebrow" style="text-align:left">Tabela wyników</span><span class="cnt">${pl(n, 'trening', 'treningi', 'treningów')}<span class="frot${T.tabOpen ? ' up' : ''}" style="display:flex">${K.down}</span></span></button>
          ${T.tabOpen ? `<div style="font-size:12px;color:var(--muted);padding:2px 0 6px">Dotknij punktu, aby zobaczyć wynik. Dotknij wiersza, aby przejść do treningu.</div><div class="bhcols" aria-hidden="true"><span style="flex:1">Data</span><span style="width:74px;text-align:right">${card ? 'Śr. moc' : 'Maks. ciężar'}</span><span style="width:54px;text-align:right">${card ? 'Czas' : 'Powt.'}</span><span style="width:58px;text-align:right">Zmiana</span></div>${tab}
            <div style="font-size:12px;line-height:1.4;color:var(--dim);padding:8px 0 4px;border-top:1px solid var(--line)">${card ? 'Dla każdego treningu bierzemy średnią moc podaną przy tym ćwiczeniu kondycyjnym. Ćwiczenia bez podanej mocy nie pojawiają się na liście.' : 'Dla każdego treningu bierzemy największy ciężar z serii tego ćwiczenia; „Powt.” to powtórzenia w tej serii. Ćwiczenia z zaznaczonym „Ciężarem własnym” nie pojawiają się na liście.'}</div>` : ''}</div>`;
  }

  // v58 (R19, makieta v304): Postępy „Wg partii” – tydzień pon.–niedz., Serie / Objętość (kg), mapa cieplna, lista 12 partii,
  // wykres ostatnich tygodni i ćwiczenia partii (wiersz otwiera trening). Tylko treningi wpisane w aplikacji, tylko siłowe.
  function musWeek(own, k) {
    const s = C.addDays(C.mondayOf(C.todayKey()), 7 * k), e = C.addDays(s, 6);
    const vals = {}, by = {}; let none = 0, any = 0;
    MU.G.forEach((g) => { vals[g.id] = { sets: 0, vol: 0 }; by[g.id] = {}; });
    own.forEach((w) => { if (w.d < s || w.d > e) return; (w.ex || []).forEach((x) => {
      if (x.kind !== 'str') return;
      const p = MU.part(x.name); if (!p.m) { none += 1; return; }
      any += 1;
      const n = (x.sets || []).reduce((t, r) => t + (+r.n || 0), 0), v = x.bw ? 0 : TR.volOf(x);
      const add = (id, sh, role) => {
        vals[id].sets += n * sh; vals[id].vol += v * sh;
        const kk = MU.norm(x.name), c = by[id][kk] || (by[id][kk] = { name: String(x.name).trim(), role, sets: 0, vol: 0, wid: w.id, d: w.d });
        c.sets += n * sh; c.vol += v * sh; if (w.d > c.d || (w.d === c.d && w.id > c.wid)) { c.wid = w.id; c.d = w.d; }
      };
      add(p.m, 1, 'main'); p.a.forEach((id) => { if (id !== p.m) add(id, 0.5, 'aux'); });
    }); });
    return { s, e, vals, by, none, any };
  }
  function progMus() {
    const own = TR.list().filter((w) => w.src !== 'polar'), mm = T.mm === 'vol' ? 'vol' : 'sets', off = Math.min(0, T.mwk || 0);
    const cur = musWeek(own, off), prev = musWeek(own, off - 1);
    const dm = (k) => k.slice(8) + '.' + k.slice(5, 7);
    const f1 = (n) => fmt(Math.round(n * 10) / 10), g0 = (n) => grp(Math.round(n));
    const show = (v) => (mm === 'sets' ? f1(v) + (Math.abs(v - 1) < 1e-9 ? ' seria' : ' serii') : g0(v) + ' kg');
    const num1 = (v) => (mm === 'sets' ? f1(v) : g0(v));
    const get = (a, id) => a.vals[id][mm];
    const max = Math.max(0, ...MU.G.map((g) => get(cur, g.id)));
    const hv = {}; MU.R.forEach((id) => { hv[id] = max > 0 ? get(cur, id) / max : 0; });
    if (max > 0 && get(cur, 'full') > 0) MU.R.forEach((id) => { hv[id] = Math.max(hv[id], 0.25 * get(cur, 'full') / max); });
    const sel = T.mpid && MU.by[T.mpid] ? T.mpid : null;
    const rows = MU.G.map((g) => {
      const v = get(cur, g.id), pv = get(prev, g.id), d = Math.round((v - pv) * 10) / 10, z = v === 0 && pv === 0;
      const dt = z ? '—' : pv === 0 ? 'nowa' : d > 0 ? '+' + num1(d) : d < 0 ? '−' + num1(-d) : '0';
      const dc = z ? 'n' : d > 0 || pv === 0 ? 'g' : d < 0 ? 'b' : 'n';
      return `<button class="tmrow${sel === g.id ? ' on' : ''}" data-a="trmpid" data-m="${g.id}" aria-pressed="${sel === g.id}" aria-label="${esc(g.n + ': ' + show(v) + (z ? '' : ', zmiana ' + dt))}">
          <span class="t"><span class="dot" style="background:${g.c}"></span><span class="nm">${esc(g.n)}</span><span class="v">${esc(show(v))}</span><span class="d ${dc}">${dt}</span></span>
          <span class="bar"><span style="width:${max > 0 ? Math.round(100 * v / max) : 0}%;background:${g.c}"></span></span></button>`;
    }).join('');
    const hasOlder = own.some((w) => w.d < cur.s && w.ex.some((x) => x.kind === 'str'));
    const head = `<div class="dcard tmusprog">
        <div class="tmweek"><button class="dparr" data-a="trmwk" data-k="${off - 1}" aria-label="Poprzedni tydzień">${I.prev}</button>
          <div class="c" role="status" aria-live="polite"><div class="w">${dm(cur.s)} – ${dm(cur.e)}.${cur.e.slice(0, 4)}</div><div class="s">${off === 0 ? 'Bieżący tydzień (pon.–niedz.)' : off === -1 ? 'Poprzedni tydzień' : (-off) + ' tyg. temu'}</div></div>
          <button class="dparr" data-a="trmwk" data-k="${off + 1}" aria-label="Następny tydzień"${off >= 0 ? ' disabled aria-disabled="true"' : ''}>${I.next}</button></div>
        <div class="seg tv tint" role="radiogroup" aria-label="Miara">${[['sets', 'Serie'], ['vol', 'Objętość (kg)']].map(([v, l]) => `<button role="radio" aria-checked="${mm === v}" class="${mm === v ? 'on' : ''}" data-a="trmm" data-v="${v}">${l}</button>`).join('')}</div>
        ${cur.any ? `<div style="font-size:12px;color:var(--muted)">Im cieplejszy kolor, tym więcej pracy partii w tym tygodniu. Dotknij partii, aby zobaczyć szczegóły.</div>${MU.sil(MU.heatFills(hv), { tap: 'trmpid', label: 'Mapa cieplna partii w tygodniu, przód i tył' })}<div class="mheatleg"><div class="bar" aria-hidden="true"><span>mniej</span><span class="g" style="background:${MU.HEAT_GRAD}"></span><span>więcej</span></div></div>`
          : `<div class="tmempty">W tym tygodniu nie ma jeszcze treningów siłowych z partiami.${hasOlder ? `<button data-a="trmwk" data-k="${off - 1}">Pokaż poprzedni tydzień</button>` : ''}</div>`}
        <div class="tmrows">${rows}</div>
        ${cur.none ? `<div style="font-size:12px;line-height:1.4;color:var(--danger)">${esc('Bez partii: ' + pl(cur.none, 'ćwiczenie', 'ćwiczenia', 'ćwiczeń') + ' w tym tygodniu (nie liczą się).')}</div>` : ''}
        <div class="tmusnote" style="padding-top:6px;border-top:1px solid var(--line)">${mm === 'sets' ? 'Seria z partii głównej liczy się za 1, z pomocniczej za 0,5. Liczone tylko treningi wpisane w aplikacji; treningi z Polar Flow i ćwiczenia kondycyjne nie są brane pod uwagę.' : 'Objętość to serie × powtórzenia × ciężar, z tymi samymi udziałami (główna 1, pomocnicza 0,5). Ćwiczenia z ciężarem własnym nie mają objętości, więc liczą się tylko w trybie Serie.'}</div></div>`;
    let det = '';
    if (sel) {
      const g = MU.by[sel], ks = []; for (let k = 0; k >= -9; k--) ks.push(k);
      const bv = ks.map((k) => get(musWeek(own, k), sel)), bmax = Math.max(1e-9, ...bv);
      const bars = ks.map((k, i) => { const v = bv[i], on = k === off; return `<button class="tmbar${on ? ' on' : ''}" data-a="trmwk" data-k="${k}" aria-pressed="${on}" aria-label="${esc('Tydzień od ' + dm(C.addDays(C.mondayOf(C.todayKey()), 7 * k)) + ': ' + show(v))}"><span class="v">${v ? num1(v) : ''}</span><span class="b" style="height:${v ? Math.max(6, Math.round(88 * v / bmax)) : 3}px;background:${on ? g.c : g.c + '40'};border-color:${g.c}"></span><span class="l">${dm(C.addDays(C.mondayOf(C.todayKey()), 7 * k))}</span></button>`; }).join('');
      const ex = Object.keys(cur.by[sel]).map((k) => cur.by[sel][k]).sort((a, b) => b[mm] - a[mm]);
      det = `<div class="dcard tmdet"><div class="hd"><span class="dot" style="background:${g.c}"></span><div class="t">${esc(g.n)}</div><button class="iconbtn soft" data-a="trmpidx" aria-label="Zamknij szczegóły partii">${K.x}</button></div>
          <div style="display:flex;justify-content:space-between;gap:8px"><div class="eyebrow">Ostatnie tygodnie</div><div style="font-size:12px;color:var(--muted)">${mm === 'sets' ? 'serie' : 'kg'}</div></div>
          <div class="tmbars" tabindex="0" aria-label="Wykres tygodni, przewijany w poziomie">${bars}</div>
          <div class="eyebrow">Ćwiczenia w tym tygodniu</div>
          ${ex.length ? ex.map((c) => `<a class="tmex" href="#/train/day/${c.wid}" aria-label="${esc('Otwórz trening z ćwiczeniem ' + c.name)}"><span class="n"><span>${esc(c.name)}</span><span class="r">${c.role === 'main' ? 'partia główna' : 'pomocnicza (liczona za 0,5)'}</span></span><span class="v">${esc(show(c[mm]))}</span>${K.chev}</a>`).join('')
            : '<div style="font-size:13px;color:var(--muted)">Ta partia nie była w tym tygodniu ćwiczona.</div>'}</div>`;
    }
    return head + noneCard() + det;
  }
  function livePlanMus() { const D = T.draft, el = document.querySelector('[data-pmus]'); if (D && D.plan && el) el.innerHTML = planMus(D); }

  // ---------- v59 (R20, makieta v308): Katalog ćwiczeń ----------
  // T.xc = { q, flt: 'all'|'none', ed: { key, name, nameIn, m, a, isNew } | null, del, tried, undo, msg }
  const XC = () => T.xc || (T.xc = { q: '', flt: 'all', ed: null, del: false, tried: false, undo: null, msg: '' });
  const xcAll = () => MU.entries(TR.list(), TR.plans());
  const useText = (e) => { const a = []; if (e.w) a.push(pl(e.w, 'trening', 'treningi', 'treningów')); if (e.p) a.push(pl(e.p, 'plan', 'plany', 'planów')); return a.length ? 'w ' + a.join(' i ') : 'jeszcze nieużywane'; };
  const useLoc = (e) => { const a = []; if (e.w) a.push(pl(e.w, 'treningu', 'treningach', 'treningach')); if (e.p) a.push(pl(e.p, 'planie', 'planach', 'planach')); return a.join(' i '); };
  const useAll = (e) => { const a = []; if (e.w) a.push(pl(e.w, 'trening', 'treningi', 'treningów')); if (e.p) a.push(pl(e.p, 'plan', 'plany', 'planów')); return a.join(' i '); };
  function viewCatalog() {
    const X = XC(), all = xcAll(), nq = MU.norm(X.q);
    const nNone = all.filter((e) => !e.part.m).length;
    const list = all.filter((e) => X.flt === 'all' || !e.part.m);
    const rows = list.map((e) => {
      const p = e.part, sub = e.w || e.p ? 'w ' + useLoc(e) : 'jeszcze nieużywane';
      return `<div class="mwrap xcw" data-id="${esc(e.key)}" data-xn="${esc(MU.norm(e.name))}"${nq && MU.norm(e.name).indexOf(nq) < 0 ? ' hidden' : ''}><div class="mrev" aria-hidden="true">${K.trash}<span class="lbl">Usuń</span></div>
        <div class="mcard xcrow" data-mswipe="xcat"><button class="xcopen" data-a="trxcopen" data-k="${esc(e.key)}" aria-haspopup="dialog" aria-label="${esc(e.name + ': ' + MU.desc(p) + ', ' + sub + '. Dotknij, aby edytować.')}">
          <span class="xct"><span class="n">${esc(e.name)}</span><span class="mchips">${p.m ? MU.chipsOf(p) : '<span class="xcneed">Wybierz partie</span>'}</span><span class="s">${esc(sub)}</span></span>${K.chev}</button></div></div>`;
    }).join('');
    const vis = nq ? list.filter((e) => MU.norm(e.name).indexOf(nq) >= 0).length : list.length;
    const noText = all.length === 0 ? 'Katalog jest pusty. Dodaj ćwiczenie albo zapisz trening z ćwiczeniem siłowym.' : X.flt === 'none' && !list.length ? 'Wszystkie ćwiczenia mają partie.' : 'Brak ćwiczeń pasujących do „' + X.q.trim() + '”.';
    return `<main class="screen">${topbar('Katalog ćwiczeń')}
      <div class="dscroll" data-scroll="train-cat" style="padding-top:12px">
        <div class="xcintro">Wszystkie ćwiczenia siłowe z Twoich treningów i planów oraz dodane tutaj. Dla każdego ustawiasz partię główną i pomocnicze.</div>
        <label class="xcsearch">${K.search}<input id="xc-q" type="text" maxlength="30" data-in="train-xcq" aria-label="Szukaj ćwiczenia" placeholder="Szukaj ćwiczenia" value="${esc(X.q)}" autocomplete="off"></label>
        <div class="seg tv tint" role="radiogroup" aria-label="Filtr listy">${[['all', 'Wszystkie (' + all.length + ')'], ['none', 'Bez partii (' + nNone + ')']].map(([v, l]) => `<button role="radio" aria-checked="${X.flt === v}" class="${X.flt === v ? 'on' : ''}" data-a="trxcflt" data-v="${v}">${l}</button>`).join('')}</div>
        <button class="xcadd" data-a="trxcnew" aria-haspopup="dialog">${K.plus}<span>Dodaj ćwiczenie</span></button>
        <div class="xccount"><span role="status" data-xccount>${pl(vis, 'ćwiczenie', 'ćwiczenia', 'ćwiczeń') + (vis !== all.length ? ' z ' + all.length : '')}</span>
          ${X.undo ? `<button class="xcundo" data-a="trxcundo" aria-label="${esc('Cofnij usunięcie ćwiczenia ' + X.undo.name)}"><span>${ic(13, 2.2, '<path d="M9 14 4 9l5-5"></path><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"></path>')}Cofnij</span></button>` : ''}</div>
        ${X.msg ? `<div class="xcmsg" role="status">${esc(X.msg)}</div>` : ''}
        <div class="xcempty"${vis ? ' hidden' : ''} data-xcempty>${esc(noText)}</div>
        <div class="xclist">${rows}</div>
        <div class="xcnote">Przesuń ćwiczenie w prawo, aby je usunąć z katalogu. Ćwiczenia kondycyjne i treningi z Polar nie mają partii.</div>
      </div>${xcDialog(all)}</main>`;
  }
  function xcState(all) {
    const X = XC(), ed = X.ed; if (!ed) return null;
    const cur = ed.key ? all.find((e) => e.key === ed.key) : null;
    const nm = String(ed.nameIn || '').trim(), nk = MU.norm(nm);
    const dup = !!nk && all.some((e) => e.key === nk && e.key !== ed.key);
    return { cur, nm, nk, dup, ok: !!nm && !dup, renamed: !!cur && !!nm && nm !== cur.name, used: cur ? cur.w + cur.p : 0 };
  }
  function xcDialog(all) {
    const X = XC(), ed = X.ed; if (!ed) return '';
    const st = xcState(all), cur = st.cur;
    const rows = MU.G.map((g) => {
      const isM = ed.m === g.id, isA = ed.a.indexOf(g.id) >= 0, dis = g.id === 'full' || isM || !ed.m || ed.m === 'full';
      return `<div class="tmprow"><span class="dot" style="background:${g.c}"></span><span class="nm">${esc(g.n)}</span>
          <button role="radio" class="mbt${isM ? ' on' : ''}" style="--mc:${g.c}" aria-checked="${isM}" aria-label="${esc(g.n + ': partia główna')}" data-a="trxcmain" data-m="${g.id}">Główna</button>
          <button role="checkbox" class="abt${isA ? ' on' : ''}" style="--mc:${g.c}${isA ? ';background:' + g.c + '33' : ''}" aria-checked="${isA}" aria-label="${esc(g.n + ': partia pomocnicza')}" data-a="trxcaux" data-m="${g.id}"${dis && !isA ? ' aria-disabled="true" disabled' : ''}>Pomocnicza</button></div>`;
    }).join('');
    const scope = ed.isNew ? 'Ćwiczenie trafi do katalogu i do podpowiedzi nazwy w formularzach.' : (st.used > 0 ? 'Zmiana dotyczy wszystkich: ' + useAll(cur) + ', także dawnych.' : 'Zmiana obowiązuje od razu w treningach i planach z tym ćwiczeniem.');
    const aux = !ed.m ? 'Najpierw wybierz partię główną. Pomocnicze są opcjonalne.' : ed.m === 'full' ? '„Całe ciało” działa jak partia główna bez pomocniczych' : ed.a.length ? 'Pomocnicze: ' + ed.a.length : 'Bez pomocniczych';
    const canRest = !!cur && MU.inCat(cur.name) && MU.hasOwn(cur.name);
    const delSheet = X.del && cur ? `<div class="xcdelw"><button class="xcdelbg" data-a="trxcdelno" aria-label="Zamknij okno usuwania"></button>
        <div class="xcdel" role="dialog" aria-modal="true" aria-label="Usuń ćwiczenie"><div class="grab" aria-hidden="true"></div>
          <div><h2>Usuń ćwiczenie</h2><div class="s">${esc(cur.name)}</div></div>
          <div class="t">${esc('Ćwiczenie zniknie z katalogu i straci partie.' + (st.used > 0 ? ' Dotychczasowe treningi i plany (' + useAll(cur) + ') zostają bez zmian.' : '') + ' „Cofnij” na liście je przywróci.')}</div>
          <div class="b"><button class="btn2" data-a="trxcdelno">Anuluj</button><button class="xcdelyes" data-a="trxcdelyes">Usuń ćwiczenie</button></div></div></div>` : '';
    return `<div class="tcover tmpover xcover" role="dialog" aria-modal="true" aria-label="${ed.isNew ? 'Nowe ćwiczenie' : 'Edytuj ćwiczenie'}">
        <div class="topbar" style="padding:16px 8px 0 8px"><button class="iconbtn" data-a="trxcclose" aria-label="Zamknij bez zapisu">${K.x}</button><h2 class="tmpt">${ed.isNew ? 'Nowe ćwiczenie' : 'Edytuj ćwiczenie'}</h2></div>
        <div class="tcbody" style="gap:6px">
          <div class="xcfield"><label for="xc-name">Nazwa ćwiczenia *</label>
            <input id="xc-name" class="tin xcname${X.tried && !st.ok ? ' bad' : ''}" type="text" maxlength="50" data-in="train-xcname" value="${esc(ed.nameIn)}" placeholder="np. Przysiad bułgarski" autocomplete="off">
            <div class="xcerr" role="alert" data-xcerr>${X.tried && !st.ok ? esc(st.dup ? 'Ćwiczenie o takiej nazwie już jest w katalogu.' : 'Nazwa ćwiczenia jest wymagana.') : ''}</div>
            <div class="xcnamenote" data-xcnote>${st.renamed && st.used > 0 ? esc('Nowa nazwa zastąpi starą w ' + useLoc(cur) + '.') : ''}</div></div>
          <div style="font-size:13px;color:var(--muted);line-height:1.4;padding-top:6px">Partia główna jest jedna, pomocniczych może być dowolnie wiele. ${esc(scope)}</div>
          <div class="tmphead" aria-hidden="true"><span style="flex:1">Partia</span><span class="c1">Główna</span><span class="c2">Pomocnicza</span></div>
          <div role="radiogroup" aria-label="Partia główna" style="display:contents">${rows}</div>
          <div role="status" class="tmpsum">${aux}</div>
          ${canRest ? '<button class="tmprest" data-a="trxcrest">Przywróć domyślne partie</button>' : ''}
          ${cur ? `<button class="xcdelbtn" data-a="trxcdelask">${K.trash}<span>Usuń ćwiczenie</span></button>` : ''}
        </div>
        <div class="tcfoot" style="display:flex;gap:10px"><button class="btn2" style="height:52px;padding:0 20px" data-a="trxcclose">Anuluj</button>
          <span data-xcsave style="flex:1;display:flex">${xcSaveBtn(st.ok)}</span></div>${delSheet}</div>`;
  }
  const xcSaveBtn = (ok) => (ok ? '<button class="tprimary" style="flex:1" data-a="trxcsave">Zapisz</button>' : '<button class="tprimary off" style="flex:1" data-a="trxcsave" aria-disabled="true" aria-label="Zapisz – uzupełnij nazwę">Uzupełnij nazwę</button>');
  function xcLive() {
    const X = XC(); if (!X.ed) return;
    const st = xcState(xcAll()), inp = document.getElementById('xc-name');
    const e = document.querySelector('[data-xcerr]'), n = document.querySelector('[data-xcnote]'), b = document.querySelector('[data-xcsave]');
    const bad = X.tried && !st.ok;
    if (inp) inp.classList.toggle('bad', bad);
    if (e) e.textContent = bad ? (st.dup ? 'Ćwiczenie o takiej nazwie już jest w katalogu.' : 'Nazwa ćwiczenia jest wymagana.') : '';
    if (n) n.textContent = st.renamed && st.used > 0 ? 'Nowa nazwa zastąpi starą w ' + useLoc(st.cur) + '.' : '';
    if (b) { const h = xcSaveBtn(st.ok); if (b.innerHTML !== h) b.innerHTML = h; }
  }
  function xcFilter() {
    const X = XC(), nq = MU.norm(X.q); let vis = 0, tot = 0;
    document.querySelectorAll('.xcw').forEach((w) => { const on = !nq || w.dataset.xn.indexOf(nq) >= 0; w.hidden = !on; if (on) vis += 1; });
    const all = xcAll(); tot = all.length;
    const c = document.querySelector('[data-xccount]'); if (c) c.textContent = pl(vis, 'ćwiczenie', 'ćwiczenia', 'ćwiczeń') + (vis !== tot ? ' z ' + tot : '');
    const em = document.querySelector('[data-xcempty]'); if (em) { em.hidden = vis > 0; em.textContent = tot === 0 ? 'Katalog jest pusty. Dodaj ćwiczenie albo zapisz trening z ćwiczeniem siłowym.' : (X.flt === 'none' && !nq ? 'Wszystkie ćwiczenia mają partie.' : 'Brak ćwiczeń pasujących do „' + X.q.trim() + '”.'); }
  }
  function xcDelete(key) {
    const X = XC(), e = xcAll().find((x) => x.key === key); if (!e) return;
    X.undo = MU.del(e.name); X.ed = null; X.del = false; X.msg = 'Usunięto ćwiczenie „' + e.name + '”.';   // v74 (Z20): komunikat z „Cofnij”
  }
  // Karta w Ustawieniach (nad „Trening: eksport”)
  const settingsCard = () => `<a class="scard xcset" href="#/train/catalog"><span class="sgico violet">${ic(22, 1.8, P.book)}</span><span class="sgtxt"><span>Trening: katalog ćwiczeń</span><span>Ćwiczenia i ich partie mięśni</span></span>${K.chev}</a>`;

  // ---------- Formularz treningu ----------
  const blankIv = () => ({ work: '', rest: '', rounds: '' });
  const blankEx = () => ({ name: '', kind: 'str', bw: false, sets: [{ n: '3', kg: '', reps: '10' }], min: '', iv: false, ivs: [blankIv()], watts: '', km: '' });
  // Ćwiczenie zapisane → pola formularza (tekst) i z powrotem (v48: wspólne dla treningu i planu).
  const exToDraft = (x) => ({ name: x.name, kind: x.kind, bw: x.kind === 'str' && !!x.bw, sets: x.kind === 'str' ? x.sets.map((s) => ({ n: String(s.n), kg: x.bw ? '' : fmt(s.kg), reps: String(s.reps) })) : [{ n: '3', kg: '', reps: '10' }],
    min: x.kind === 'car' && !x.iv ? fmt(x.min) : '', minOrig: x.kind === 'car' && !x.iv ? fmt(x.min) : null, iv: !!x.iv, ivs: x.iv && x.ivs && x.ivs.length ? x.ivs.map((v) => ({ work: String(v.work), rest: String(v.rest), rounds: String(v.rounds) })) : [blankIv()], watts: x.watts ? String(x.watts) : '', km: x.km ? fmt(x.km) : '' });
  const exOut = (D) => D.ex.map((x) => (x.kind === 'str'
    ? { name: x.name.trim(), kind: 'str', bw: !!x.bw, sets: x.sets.map((s) => ({ n: num(s.n), kg: x.bw ? 0 : sNum(s.kg, 2), reps: num(s.reps) })) }
    : (() => { const iv = !!x.iv, list = iv ? x.ivs.map((v) => ({ work: num(v.work), rest: num(v.rest), rounds: num(v.rounds) })) : [];
        return { name: x.name.trim(), kind: 'car', min: iv ? TR.ivMinutes(list) : minVal(x), iv, ivs: list, watts: String(x.watts || '') !== '' ? num(x.watts) : null, km: String(x.km || '') !== '' ? Math.round(sNum(x.km, 2) * 10) / 10 : null }; })()));
  function draftFor(arg) {
    if (arg && arg !== 'new') {
      const w = TR.get(arg); if (!w) return null;
      return { id: w.id, d: w.d, name: w.name, tags: (w.tags || []).slice(), tagIn: '', src: w.src || '', sport: w.sport || '', pid: w.pid || '', pol: w.pol || null, ex: w.ex.map(exToDraft) };
    }
    return { id: null, d: C.todayKey(), name: '', tags: [], tagIn: '', src: '', pid: '', pol: null, ex: [blankEx()] };
  }
  // v48: nowy trening z planu (data dziś; plan bez zmian) i formularz planu (nowy, z istniejącego albo kopia treningu z historii)
  const trainFromPlan = (p) => ({ id: null, d: C.todayKey(), name: p.name, tags: (p.tags || []).slice(), tagIn: '', src: '', pid: '', pol: null, ex: p.ex.length ? p.ex.map(exToDraft) : [blankEx()], fromPlan: p.name });
  const planDraft = (p, fromDay) => ({ plan: true, pid: p && p.id ? p.id : null, id: null, d: '', name: p ? p.name || '' : '', tags: p ? (p.tags || []).slice() : [], tagIn: '', src: '', pol: null, ex: p && p.ex.length ? p.ex.map(exToDraft) : [blankEx()], fromDay: fromDay || null });
  const inRange = (t, lo, hi, int) => { const v = num(t); return v !== null && v >= lo && v <= hi && (!int || Math.floor(v) === v); };
  // v69 (N13): ścisły zapis liczb dziesiętnych – cyfry, po nich opcjonalnie przecinek lub kropka i do `dec` cyfr (dec 0 = tylko liczba całkowita).
  const sNum = (t, dec) => { const s = String(t == null ? '' : t).replace(/\s/g, ''); return (dec ? new RegExp('^\\d+([.,]\\d{1,' + dec + '})?$') : /^\d+$/).test(s) ? parseFloat(s.replace(',', '.')) : null; };
  const inRangeS = (t, lo, hi, dec) => { const v = sNum(t, dec); return v !== null && v >= lo && v <= hi; };
  const fmtBad = (t, dec) => String(t == null ? '' : t).trim() !== '' && sNum(t, dec) === null;
  // Czas cardio: tylko liczba całkowita; zapisany wcześniej czas z ułamkiem (np. z Polar), niezmieniony w polu, zostaje przyjęty bez zmian.
  const minVal = (x) => (x.minOrig != null && x.min === x.minOrig && num(x.min) !== null ? num(x.min) : sNum(x.min, 0));
  const FMTMSG = {
    kg: 'Ciężar: cyfry, ewentualnie przecinek i do 2 miejsc po przecinku (np. 42,5).',
    min: 'Czas: liczba całkowita minut (np. 45).',
    km: 'Dystans: cyfry, ewentualnie przecinek i do 2 miejsc po przecinku (np. 5,25). Zapisze się zaokrąglony do 0,1 km.'
  };
  function check(D) {
    const dateOk = D.plan || (/^\d{4}-\d{2}-\d{2}$/.test(D.d) && D.d <= C.todayKey() && D.d >= '2020-01-01');
    const nameOk = !D.plan || D.name.trim() !== '';   // v48: nazwa planu wymagana
    const ex = D.ex.map((x) => {
      const r = { name: x.name.trim() !== '' };
      if (x.kind === 'str') {
        r.sets = x.sets.map((s) => { const kgFmt = !x.bw && fmtBad(s.kg, 2); return { n: inRange(s.n, 1, 99, true), kgFmt, kg: x.bw || (!kgFmt && inRangeS(s.kg, 0, 999, 2)), reps: inRange(s.reps, 1, 999, true) }; });
        r.ok = r.name && r.sets.length > 0 && r.sets.every((s) => s.n && s.kg && s.reps);
      } else {
        // v18: czas ALBO interwały (praca 1–3600 s, odpoczynek 0–3600 s, rundy 1–999); moc 1–2000 W albo puste
        r.ivRows = x.ivs.map((v) => inRange(v.work, 1, 3600, true) && inRange(v.rest, 0, 3600, true) && inRange(v.rounds, 1, 999, true));
        r.ivOk = !x.iv || (x.ivs.length > 0 && r.ivRows.every(Boolean));
        r.minFmt = !x.iv && String(x.min).trim() !== '' && minVal(x) === null;
        r.min = x.iv ? true : (minVal(x) !== null && minVal(x) >= 1 && minVal(x) <= 600);
        r.wattsOk = String(x.watts || '') === '' || inRange(x.watts, 1, 2000, true);
        r.kmFmt = fmtBad(x.km, 2);
        r.kmOk = String(x.km || '') === '' || (!r.kmFmt && inRangeS(x.km, 0.1, 999.9, 2));   // v36: dystans 0,1–999,9 km albo puste
        r.ok = r.name && r.min && r.ivOk && r.wattsOk && r.kmOk;
      }
      return r;
    });
    return { dateOk, nameOk, ex, ok: dateOk && nameOk && D.ex.length > 0 && ex.every((r) => r.ok) };
  }
  // Czas łącznie z interwałów (rundy × (praca + odpoczynek)), gdy jest co liczyć.
  function ivTotal(x) {
    if (!x.iv) return '';
    const m = TR.ivMinutes(x.ivs.map((v) => ({ work: num(v.work) || 0, rest: num(v.rest) || 0, rounds: num(v.rounds) || 0 })));
    return m > 0 ? fmt(m) + ' min' : '';
  }
  function sumTxt(x) {
    if (x.kind !== 'str' || !x.sets.length || !x.sets.every((s) => inRange(s.n, 1, 99, true) && (x.bw || inRangeS(s.kg, 0, 999, 2)) && inRange(s.reps, 1, 999, true))) return '';
    const ns = x.sets.reduce((t, s) => t + num(s.n), 0), vol = x.bw ? 0 : x.sets.reduce((t, s) => t + num(s.n) * num(s.reps) * sNum(s.kg, 2), 0);
    return 'Razem: ' + pl(ns, 'seria', 'serie', 'serii') + (vol > 0 ? ' · objętość ' + fmt(vol) + ' kg' : '');
  }
  function viewEdit(arg) {
    if (!T.draft || T.draft.plan || String(T.draft.id || 'new') !== String(arg || 'new')) { T.draft = draftFor(arg); T.tried = false; T.confirm = false; }
    const D = T.draft;
    if (!D) return `<main class="screen">${topbar('Nie ma takiego treningu')}</main>`;
    return editForm(D);
  }
  // v48 (makieta v222): formularz planu – jak formularz treningu, bez daty; nazwa planu wymagana.
  function viewPlanEdit(arg) {
    if (!T.draft || !T.draft.plan || String(T.draft.pid || 'new') !== String(arg || 'new')) {
      const p = arg && arg !== 'new' ? TR.plan(arg) : null;
      T.draft = arg && arg !== 'new' && !p ? null : planDraft(p); T.tried = false; T.confirm = false;
    }
    const D = T.draft;
    if (!D) return `<main class="screen">${topbar('Nie ma takiego planu')}</main>`;
    return editForm(D);
  }
  function editForm(D) {
    const ck = check(D), bad = (b) => (T.tried && b ? ' bad' : '');
    const err = (show, text, key) => `<div class="terr" role="alert" data-err="${key}"${show ? '' : ' hidden'}>${text}</div>`;
    const exs = D.ex.map((x, i) => {
      const r = ck.ex[i], isStr = x.kind === 'str';
      const sets = isStr ? x.sets.map((s, j) => {
        const q = r.sets[j];
        return `<div class="tsetwrap"><div class="tset">
            <input class="tin n${bad(!q.n)}" type="text" inputmode="numeric" maxlength="2" value="${esc(s.n)}" placeholder="0" data-in="train-n" data-i="${i}" data-j="${j}" aria-label="Liczba serii, rząd ${j + 1}">
            <input class="tin r${bad(!q.reps)}" type="text" inputmode="numeric" maxlength="3" value="${esc(s.reps)}" placeholder="0" data-in="train-reps" data-i="${i}" data-j="${j}" aria-label="Powtórzenia w serii, rząd ${j + 1}">
            <input class="tin kg${bad(!q.kg)}${q.kgFmt ? ' fmtbad' : ''}" type="text" inputmode="decimal" maxlength="6" value="${x.bw ? '' : esc(s.kg)}" placeholder="${x.bw ? '—' : '0'}" data-in="train-kg" data-i="${i}" data-j="${j}" aria-label="Ciężar w kg, rząd ${j + 1}"${x.bw ? ' disabled' : ''}>
            <button class="iconbtn soft" data-a="trsetdel" data-i="${i}" data-j="${j}" aria-label="Usuń rząd ${j + 1}">${K.x}</button></div>
            <div class="terr tfmt" role="alert" data-fmt="kg-${i}-${j}"${q.kgFmt ? '' : ' hidden'}>${FMTMSG.kg}</div>
            ${err(T.tried && !(q.n && q.reps && (q.kg || q.kgFmt)), (x.bw ? 'Serie 1–99, powtórzenia 1–999.' : 'Serie 1–99, powtórzenia 1–999, ciężar 0–999 kg.'), 's' + i + '-' + j)}</div>`;
      }).join('') : '';
      const sum = sumTxt(x);
      return `<div class="dcard tex"${D.plan && T.mf && !exMatch(x, T.mf) ? ' hidden' : ''}>
          <div style="display:flex;align-items:flex-start;gap:6px"><div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:4px">
              <label for="ex-${i}-name" style="font-size:12px;color:var(--muted)">Nazwa ćwiczenia *</label>
              <input id="ex-${i}-name" class="tin txt${bad(!r.name)}" type="text" maxlength="50" autocomplete="off" value="${esc(x.name)}" placeholder="np. Przysiad ze sztangą" data-in="train-name" data-i="${i}" aria-autocomplete="list" aria-controls="sugg-${i}">
              <div class="tsugg" id="sugg-${i}" role="listbox" aria-label="Podpowiedzi ćwiczeń" data-sugg="${i}" hidden></div>
              ${err(T.tried && !r.name, 'Nazwa ćwiczenia jest wymagana.', 'n' + i)}
              ${(() => { const h = musRow(x, i); return `<div class="tmus" data-mus="${i}"${h ? '' : ' hidden'}>${h}</div>`; })()}
              ${(() => { const h = lastHtml(D, i); return `<div class="tlast" data-last="${i}"${h ? '' : ' hidden'}>${h}</div>`; })()}</div>
            <button class="bdico del" style="margin-top:20px;flex:none" data-a="trexdel" data-i="${i}" aria-label="Usuń ćwiczenie ${esc(x.name || String(i + 1))}">${K.trash}</button></div>
          <div class="tkind" role="radiogroup" aria-label="Rodzaj ćwiczenia"><button role="radio" class="${isStr ? 'on' : ''}" aria-checked="${isStr}" data-a="trkind" data-i="${i}" data-v="str">Siłowe</button><button role="radio" class="${isStr ? '' : 'on'}" aria-checked="${!isStr}" data-a="trkind" data-i="${i}" data-v="car">Kondycyjne</button></div>
          ${isStr ? `<div style="display:flex;flex-direction:column;gap:6px">
              <button class="tbw" role="checkbox" aria-checked="${!!x.bw}" data-a="trbw" data-i="${i}"><span class="bx${x.bw ? ' on' : ''}" aria-hidden="true">${x.bw ? K.check : ''}</span><span>Ciężar własny <span style="color:var(--muted);font-size:12px">(opcjonalnie)</span></span></button>
              ${x.bw ? '<div style="font-size:12px;line-height:1.4;color:var(--muted);margin-top:-2px">Ćwiczenie z masą ciała – bez ciężaru, nie jest uwzględniane w postępie.</div>' : ''}
              <div class="tsethead" aria-hidden="true"><span style="width:58px">Serie</span><span style="width:76px">Powt.</span><span style="flex:1">Ciężar (kg)</span><span style="width:44px"></span></div>
              ${sets}
              <button class="taddset" data-a="trsetadd" data-i="${i}">${K.plus}<span>Dodaj serię</span></button>
              <div class="tsum" data-sum="${i}"${sum ? '' : ' hidden'}>${esc(sum)}</div></div>`
            : `<div style="display:flex;flex-direction:column;gap:10px">
              <div class="para" style="font-size:12px;line-height:1.4">Wpisz czas albo włącz interwał – wtedy czas ćwiczenia zsumuje się z interwałów.</div>
              ${x.iv ? '' : `<div class="bfrow"><label for="ex-${i}-min" style="flex:1;min-width:0;font-size:14px">Czas</label><input id="ex-${i}-min" class="tin w96${bad(!r.min)}${r.minFmt ? ' fmtbad' : ''}" type="text" inputmode="decimal" maxlength="5" value="${esc(x.min)}" placeholder="0" data-in="train-min" data-i="${i}" aria-label="Czas w minutach"><span class="bfu">min</span></div>
              <div class="terr tfmt" role="alert" data-fmt="min-${i}"${r.minFmt ? '' : ' hidden'}>${FMTMSG.min}</div>
              ${err(T.tried && !r.min && !r.minFmt, 'Podaj czas od 1 do 600 minut albo włącz interwał.', 'm' + i)}`}
              <button class="tswitch${x.iv ? ' on' : ''}" role="switch" aria-checked="${!!x.iv}" data-a="triv" data-i="${i}"><span>Interwał<span class="s">praca i odpoczynek na zmianę</span></span><span class="tr" aria-hidden="true"><span></span></span></button>
              ${x.iv ? `<div style="display:flex;flex-direction:column;gap:6px">
                  <div class="tsethead" aria-hidden="true"><span style="flex:1">Praca (s)</span><span style="flex:1">Odpocz. (s)</span><span style="width:64px">Rundy</span><span style="width:44px"></span></div>
                  ${x.ivs.map((v, j) => `<div class="tset">
                    <input class="tin kg${bad(!r.ivRows[j])}" type="text" inputmode="numeric" maxlength="4" value="${esc(v.work)}" placeholder="0" data-in="train-ivwork" data-i="${i}" data-j="${j}" aria-label="Praca w sekundach, interwał ${j + 1}">
                    <input class="tin kg${bad(!r.ivRows[j])}" type="text" inputmode="numeric" maxlength="4" value="${esc(v.rest)}" placeholder="0" data-in="train-ivrest" data-i="${i}" data-j="${j}" aria-label="Odpoczynek w sekundach, interwał ${j + 1}">
                    <input class="tin w64${bad(!r.ivRows[j])}" type="text" inputmode="numeric" maxlength="3" value="${esc(v.rounds)}" placeholder="0" data-in="train-ivrounds" data-i="${i}" data-j="${j}" aria-label="Liczba rund, interwał ${j + 1}">
                    <button class="iconbtn soft" data-a="trivdel" data-i="${i}" data-j="${j}" aria-label="Usuń interwał ${j + 1}">${K.x}</button></div>`).join('')}
                  ${err(T.tried && !r.ivOk, 'Dodaj interwał: praca 1–3600 s, odpoczynek 0–3600 s, rundy 1–999.', 'i' + i)}
                  <button class="taddset" data-a="trivadd" data-i="${i}">${K.plus}<span>Dodaj interwał</span></button>
                  <div class="ttotal" data-total="${i}"${ivTotal(x) ? '' : ' hidden'}>Czas łącznie: ${ivTotal(x)}</div></div>` : ''}
              <div class="bfrow"><label for="ex-${i}-watts" style="flex:1;min-width:0;font-size:14px">Średnia moc <span style="color:var(--muted);font-size:12px">(opcjonalnie)</span></label><input id="ex-${i}-watts" class="tin w96${bad(!r.wattsOk)}" type="text" inputmode="numeric" maxlength="4" value="${esc(x.watts)}" placeholder="—" data-in="train-watts" data-i="${i}" aria-label="Średnia moc w watach"><span class="bfu">W</span></div>
              ${err(T.tried && !r.wattsOk, 'Moc: 1–2000 W albo zostaw puste.', 'w' + i)}
              <div class="bfrow"><label for="ex-${i}-km" style="flex:1;min-width:0;font-size:14px">Dystans <span style="color:var(--muted);font-size:12px">(opcjonalnie)</span></label><input id="ex-${i}-km" class="tin w96${bad(!r.kmOk)}${r.kmFmt ? ' fmtbad' : ''}" type="text" inputmode="decimal" maxlength="6" value="${esc(x.km)}" placeholder="—" data-in="train-km" data-i="${i}" aria-label="Dystans w kilometrach"><span class="bfu">km</span></div>
              <div class="terr tfmt" role="alert" data-fmt="km-${i}"${r.kmFmt ? '' : ' hidden'}>${FMTMSG.km}</div>
              ${err(T.tried && !r.kmOk && !r.kmFmt, 'Dystans: 0,1–999,9 km albo zostaw puste.', 'k' + i)}</div>`}
        </div>`;
    }).join('');
    const P2 = D.plan;
    const head = P2 ? `<div class="dcard" style="gap:10px"><div style="font-size:12px;line-height:1.4;color:var(--muted)">Plan to szablon treningu bez daty. Zapisz go na później albo od razu użyj jako nowego treningu – ćwiczenia, serie i ciężary przepiszą się do formularza treningu.</div>
          <div style="display:flex;flex-direction:column;gap:4px"><label for="p-name" style="font-size:14px">Nazwa planu *</label>
            <input id="p-name" class="tin txt${bad(!ck.nameOk)}" type="text" maxlength="40" autocomplete="off" value="${esc(D.name)}" placeholder="np. Trening A – klatka" data-in="train-wname">
            ${err(T.tried && !ck.nameOk, 'Nazwa planu jest wymagana.', 'pname')}</div>
          ${tagBlock(D)}</div><div data-pmus>${planMus(D)}</div>` : '';
    return `<main class="screen">${topbar(P2 ? (D.pid ? 'Edytuj plan' : 'Nowy plan') : D.id ? 'Edytuj trening' : 'Nowy trening')}
      <div class="dscroll" data-scroll="${P2 ? 'train-planedit' : 'train-edit'}">
        ${P2 ? head : `${D.fromPlan ? `<div class="dcard tplnote" role="note">${ic(18, 1.8, P.plan)}<span>${esc('Ćwiczenia z planu „' + D.fromPlan + '”. Ustaw datę i popraw ciężary lub powtórzenia – plan zostaje bez zmian.')}</span></div>` : ''}
        <div class="dcard" style="gap:10px"><div class="bfrow"><div style="flex:1;min-width:0;font-size:14px">Data treningu</div>
            ${A.dateBtn(D.d, 'trdate', '', 'Data treningu')}</div>
          ${err(T.tried && !ck.dateOk, 'Podaj poprawną datę (nie późniejszą niż dziś).', 'date')}
          <div style="display:flex;flex-direction:column;gap:4px"><label for="t-name" style="font-size:14px">Nazwa treningu <span style="color:var(--muted);font-size:12px">(opcjonalnie)</span></label>
            <input id="t-name" class="tin txt" type="text" maxlength="40" value="${esc(D.name)}" placeholder="np. Trening A – klatka" data-in="train-wname"></div>
          ${tagBlock(D)}
          ${D.src === 'polar' ? `<div class="tpolinfo"><div class="h">${polBadge()}<span>Zsynchronizowany z Polar Flow</span></div>
            ${D.pol ? `<div class="s">Dane tylko do odczytu: ${esc((D.pol.kcal != null ? D.pol.kcal : '—') + ' kcal · tętno śr./maks. ' + (D.pol.hrAvg != null ? D.pol.hrAvg : '—') + '/' + (D.pol.hrMax != null ? D.pol.hrMax : '—'))}</div>` : ''}
            <div class="s">Możesz zmienić nazwę, ćwiczenia i kategorie – kolejna synchronizacja nie nadpisze Twoich zmian.</div></div>` : ''}
          ${D.src !== 'polar' && D.pol && D.pol.pid ? `<div class="tpolinfo"><div class="h" style="display:flex;align-items:center;gap:6px;color:var(--polar)">${POLI}<span>Dane z Polar Flow dołączone</span></div>
            <div class="s">${esc('Dane tylko do odczytu: ' + nv(D.pol.kcal) + ' kcal · tętno śr./maks. ' + nv(D.pol.hrAvg) + '/' + nv(D.pol.hrMax))}</div>
            <div class="s">Dane z zegarka są tylko do odczytu. Odłączysz je w „Trening z dnia”.</div></div>` : ''}</div>`}
        ${P2 ? '' : `<div data-tmus>${D.src === 'polar' ? '' : trainHeatCard(D.ex, 'edit')}</div>`}
        <div class="eyebrow" style="margin-top:2px">Ćwiczenia</div>
        ${exs}
        <button class="taddex" data-a="trexadd">${K.plus}<span>Dodaj ćwiczenie</span></button>
        ${err(T.tried && !D.ex.length, 'Dodaj co najmniej jedno ćwiczenie.', 'noex')}
        ${(P2 ? D.pid : D.id) ? (T.confirm
          ? `<div class="dcard" role="alert" style="border-color:#6A2F36;gap:10px"><div style="font-size:14px">${P2 ? 'Usunąć ten plan? Zapisane treningi nie zmienią się. Tej operacji nie można cofnąć.' : 'Usunąć ten trening wraz z ćwiczeniami?'}</div>
              <div style="display:flex;gap:8px"><button class="btn2" style="flex:1" data-a="trdelno">Anuluj</button><button class="tdelyes" data-a="${P2 ? 'trpdelyes' : 'trdelyes'}">Tak, usuń</button></div></div>`
          : `<button class="tdel" data-a="trdelask">${K.trash}<span>${P2 ? 'Usuń plan' : 'Usuń trening'}</span></button>`) : ''}
      </div>
      ${P2 ? `<div class="footbar" style="gap:8px"><button class="btn2" style="height:52px;padding:0 14px" data-a="navback">Anuluj</button>
        <button id="trpuse" class="tpluse2${ck.ok ? '' : ' off'}" data-a="trpluse">Użyj jako trening</button>
        <button id="trpsave" class="tprimary${ck.ok ? '' : ' off'}" style="flex:1;min-width:0;font-size:15px" data-a="trpsave">Zapisz plan</button></div>`
      : `<div class="footbar" style="gap:10px"><button class="btn2" style="height:52px;padding:0 18px" data-a="navback">Anuluj</button>
        <button id="trsave" class="tprimary${ck.ok ? '' : ' off'}" style="flex:1" data-a="trsave">Zapisz trening</button></div>`}
      ${catOverlay()}${musDialog()}</main>`;
  }
  // v38 (makieta v190): pole „Kategorie” – przycisk z wybranymi kategoriami otwiera „Konfigurację kategorii” z polami wyboru.
  function tagBlock(D) {
    const reg = TR.tags();
    return `<div class="ttags"><div style="font-size:14px">Kategorie <span style="color:var(--muted);font-size:12px">(opcjonalnie)</span></div>
        <button class="tcfield" data-a="trcatopen" data-m="edit" aria-haspopup="dialog" aria-label="${D.plan ? 'Wybierz kategorie planu' : 'Wybierz kategorie treningu'}"><span class="ttagrow" style="flex:1;min-width:0">${D.tags.length ? D.tags.map((t) => `<span class="ttag" style="--tc:${tagCol(reg, t)}">${esc(t)}</span>`).join('') : '<span style="font-size:14px;color:var(--muted)">Wybierz kategorie</span>'}</span><span style="flex:none;color:var(--muted);display:flex">${K.chev}</span></button></div>`;
  }

  // v30 (makieta 05.11.2026, v165): podpowiedzi nazwy ćwiczenia (do 5) z nazw z tego formularza i z zapisanych treningów;
  // fragment nazwy bez wielkości liter i polskich znaków, najpierw dopasowania od początku; bez nazwy identycznej z wpisaną.
  // v49 (makieta v229–v230): „Ostatnie wyniki” – najnowszy inny trening (data nie późniejsza niż edytowana) z ćwiczeniem o tej samej nazwie.
  function lastFor(D, x) {
    const k = String(x.name || '').trim().toLocaleLowerCase('pl'); if (!k) return null;
    let best = null, bx = null; const all = [];
    TR.list().forEach((w) => {
      if (!D.plan && D.id && w.id === D.id) return;
      if (!D.plan && /^\d{4}-\d{2}-\d{2}$/.test(D.d) && w.d > D.d) return;
      const e = (w.ex || []).find((q) => String(q.name || '').trim().toLocaleLowerCase('pl') === k); if (!e) return;
      all.push({ w, e });
      if (!best || w.d > best.d || (w.d === best.d && w.id > best.id)) { best = w; bx = e; }
    });
    if (!best) return null;
    // v51 (makieta v236): najwyższy wynik – siłowe: seria z największym ciężarem (ciężar własny – najwięcej powtórzeń),
    // kondycyjne: największa średnia moc (bez mocy – brak); remis – nowszy trening.
    let top = null, tq = null, tv = -1;
    const newer = (a) => top && (a.w.d > top.w.d || (a.w.d === top.w.d && a.w.id > top.w.id));
    all.forEach((a) => {
      if (bx.kind === 'str') {
        if (a.e.kind !== 'str') return;
        (a.e.sets || []).forEach((q) => { const v = a.e.bw ? (+q.reps || 0) : (+q.kg || 0); if (v > tv || (v === tv && newer(a))) { tv = v; top = a; tq = q; } });
      } else {
        if (a.e.kind === 'str') return;
        const v = +a.e.watts || 0;
        if (v > 0 && (v > tv || (v === tv && newer(a)))) { tv = v; top = a; tq = null; }
      }
    });
    return { w: best, x: bx, top: top && tv > 0 ? { w: top.w, x: top.e, q: tq } : null };
  }
  function lastHtml(D, i) {
    const r = lastFor(D, D.ex[i]); if (!r) return '';
    const setTxt = (q, bw) => pl(q.n || 0, 'seria', 'serie', 'serii') + ' · ' + q.reps + ' powt. · ' + (bw ? 'ciężar własny' : fmt(q.kg) + ' kg');
    const carTxt = (x) => (x.min ? fmt(x.min) + ' min · ' : '') + (x.watts ? 'Średnia moc: ' + x.watts + ' W' : 'Brak zapisanej średniej mocy');
    const x = r.x, lines = x.kind === 'str' ? (x.sets || []).map((q) => setTxt(q, x.bw)) : [carTxt(x)];
    if (!lines.length) return '';
    const t = r.top;
    return `<div class="h">Ostatnie wyniki · ${esc(C.dmy(r.w.d))}</div>${lines.map((l) => `<div>${esc(l)}</div>`).join('')}`
      + (t ? `<div class="sep"></div><div class="h best">Najwyższy wynik · ${esc(C.dmy(t.w.d))}</div><div>${esc(x.kind === 'str' ? setTxt(t.q, t.x.bw) : carTxt(t.x))}</div>` : '');
  }
  function liveLast(i) {
    const el = document.querySelector('[data-last="' + i + '"]'), D = T.draft; if (!el || !D) return;
    const h = lastHtml(D, i); el.innerHTML = h; el.hidden = !h;
  }
  function suggFor(i) {
    const D = T.draft; if (!D || !D.ex[i]) return [];
    const qn = norm(D.ex[i].name.trim()); if (!qn) return [];
    const seen = {}, all = [], add = (x) => { const k = norm(x.name.trim()); if (!k || seen[k]) return; seen[k] = 1; all.push({ name: x.name.trim(), kind: x.kind, bw: x.kind === 'str' && !!x.bw }); };
    D.ex.forEach((x, j) => { if (j !== i) add(x); });
    TR.known().forEach(add);
    MU.names().forEach(add);   // v58: także ćwiczenia z katalogu partii i słownika własnego
    const c = all.filter((k) => norm(k.name) !== qn && norm(k.name).indexOf(qn) >= 0);
    c.sort((a, b) => (norm(a.name).indexOf(qn) === 0 ? 0 : 1) - (norm(b.name).indexOf(qn) === 0 ? 0 : 1));
    return c.slice(0, 5);
  }
  // Lista podpowiedzi odświeżana bez przerysowania ekranu (pole zachowuje fokus i klawiaturę).
  function showSugg(i) {
    document.querySelectorAll('.tsugg').forEach((b) => { if (+b.dataset.sugg !== i) { b.hidden = true; b.innerHTML = ''; } });
    const box = document.querySelector('.tsugg[data-sugg="' + i + '"]'); if (!box) return;
    const list = T.sg === i ? suggFor(i) : [];
    T.sugg = list;
    box.innerHTML = list.map((k, n) => `<button role="option" data-a="trsugg" data-i="${i}" data-k="${n}"><span class="n">${esc(k.name)}</span><span class="s">${(k.kind === 'car' ? 'Kondycyjne' : k.bw ? 'Siłowe · ciężar własny' : 'Siłowe') + (() => { const p = k.kind === 'str' ? MU.part(k.name) : null; return p && p.m ? ' · ' + MU.by[p.m].n : ''; })()}</span></button>`).join('');
    box.hidden = !list.length;
  }

  // Po wpisaniu: przycisk zapisu, obramowania i komunikaty bez przerysowania ekranu (kolejne dotknięcie nie przepada).
  function live() {
    const D = T.draft; if (!D) return;
    const ck = check(D), q = (s) => document.querySelector(s);
    ['#trsave', '#trpsave', '#trpuse'].forEach((x) => { const b = q(x); if (b) b.classList.toggle('off', !ck.ok); });
    D.ex.forEach((x, i) => {
      const s = q('[data-sum="' + i + '"]'); if (s) { const t = sumTxt(x); s.textContent = t; s.hidden = !t; }
      const tt = q('[data-total="' + i + '"]'); if (tt) { const t = ivTotal(x); tt.textContent = 'Czas łącznie: ' + t; tt.hidden = !t; }
    });
    // v69 (N13): ramka i komunikat o złym zapisie liczby pojawiają się od razu, bez dotykania „Zapisz”
    const setFmt = (sel, msg, on) => { const el = q(sel), m = q('[data-fmt="' + msg + '"]'); if (el) el.classList.toggle('fmtbad', on); if (m) m.hidden = !on; };
    D.ex.forEach((x, i) => {
      const r = ck.ex[i];
      if (x.kind === 'str') x.sets.forEach((s, j) => setFmt('[data-in="train-kg"][data-i="' + i + '"][data-j="' + j + '"]', 'kg-' + i + '-' + j, !!r.sets[j].kgFmt));
      else { setFmt('#ex-' + i + '-min', 'min-' + i, !!r.minFmt); setFmt('#ex-' + i + '-km', 'km-' + i, !!r.kmFmt); }
    });
    if (!T.tried) return;
    const setBad = (sel, b2) => { const el = q(sel); if (el) el.classList.toggle('bad', b2); };
    const showErr = (k, on) => { const el = q('[data-err="' + k + '"]'); if (el) el.hidden = !on; };
    setBad('#t-date', !ck.dateOk); showErr('date', !ck.dateOk); setBad('#p-name', !ck.nameOk); showErr('pname', !ck.nameOk);
    D.ex.forEach((x, i) => {
      const r = ck.ex[i];
      setBad('#ex-' + i + '-name', !r.name); showErr('n' + i, !r.name);
      if (x.kind === 'str') x.sets.forEach((s, j) => {
        const z = r.sets[j];
        setBad('[data-in="train-n"][data-i="' + i + '"][data-j="' + j + '"]', !z.n);
        setBad('[data-in="train-kg"][data-i="' + i + '"][data-j="' + j + '"]', !z.kg);
        setBad('[data-in="train-reps"][data-i="' + i + '"][data-j="' + j + '"]', !z.reps);
        showErr('s' + i + '-' + j, !(z.n && z.reps && (z.kg || z.kgFmt)));
      });
      else {
        setBad('#ex-' + i + '-min', !r.min); showErr('m' + i, !r.min && !r.minFmt);
        x.ivs.forEach((v, j) => ['ivwork', 'ivrest', 'ivrounds'].forEach((f) => setBad('[data-in="train-' + f + '"][data-i="' + i + '"][data-j="' + j + '"]', !r.ivRows[j])));
        showErr('i' + i, !r.ivOk); setBad('#ex-' + i + '-watts', !r.wattsOk); showErr('w' + i, !r.wattsOk);
        setBad('#ex-' + i + '-km', !r.kmOk); showErr('k' + i, !r.kmOk && !r.kmFmt);
      }
    });
  }

  // ---------- Akcje ----------
  const ed = (fn) => { fn(T.draft); R(); };
  const actions = {
    trnew: () => { T.draft = null; A.go('#/train/edit/new'); },
    trexadd: () => ed((D) => { D.ex.push(blankEx()); }),
    // v30: wybór podpowiedzi – nazwa, rodzaj i ciężar własny jak w znanym ćwiczeniu
    trsugg: (el) => {
      const k = T.sugg[+el.dataset.k], D = T.draft, x = D && D.ex[+el.dataset.i]; if (!k || !x) return;
      x.name = k.name; x.kind = k.kind; x.bw = k.kind === 'str' && !!k.bw;
      if (x.kind === 'str' && !x.sets.length) x.sets.push({ n: '3', kg: '', reps: '10' });
      T.sg = null; T.sugg = []; R();
    },
    trbw: (el) => ed((D) => { const x = D.ex[+el.dataset.i]; x.bw = !x.bw; }),
    trexdel: (el) => ed((D) => { D.ex.splice(+el.dataset.i, 1); }),
    trkind: (el) => ed((D) => { const x = D.ex[+el.dataset.i]; x.kind = el.dataset.v; if (x.kind === 'str' && !x.sets.length) x.sets.push({ n: '3', kg: '', reps: '10' }); }),
    trsetadd: (el) => ed((D) => { const x = D.ex[+el.dataset.i], l = x.sets[x.sets.length - 1]; x.sets.push({ n: '3', kg: l ? l.kg : '', reps: l ? l.reps : '10' }); }),
    trsetdel: (el) => ed((D) => { D.ex[+el.dataset.i].sets.splice(+el.dataset.j, 1); }),
    triv: (el) => ed((D) => { const x = D.ex[+el.dataset.i]; x.iv = !x.iv; if (x.iv && !x.ivs.length) x.ivs.push(blankIv()); }),
    trivadd: (el) => ed((D) => { const x = D.ex[+el.dataset.i], l = x.ivs[x.ivs.length - 1]; x.ivs.push(l ? { work: l.work, rest: l.rest, rounds: l.rounds } : blankIv()); }),
    trivdel: (el) => ed((D) => { D.ex[+el.dataset.i].ivs.splice(+el.dataset.j, 1); }),
    trsave: () => {
      const D = T.draft; if (!D) return;
      const ck = check(D);
      if (!ck.ok) { T.tried = true; R(); const f = document.querySelector('.terr:not([hidden])'); if (f) f.scrollIntoView({ block: 'center' }); return; }
      const cur = D.id ? TR.get(D.id) : null;
      const extra = D.src === 'polar' ? { src: 'polar', pid: D.pid, pol: D.pol, sport: D.sport || '' }   // v36: trening z Polar zostaje oznaczony
        : (cur && TR.linked(cur) ? { pol: cur.pol } : {});   // v39: zapis zachowuje dołączone dane z Polar
      TR.upsert(Object.assign({ id: D.id, d: D.d, name: D.name.trim(), tags: D.tags.slice(), ex: exOut(D) }, extra));
      T.flash = { text: (D.id ? 'Zapisano zmiany treningu z ' : 'Zapisano trening z ') + dl(D.d) + '.', fresh: true };
      T.draft = null; A.back();
    },
    // v48 (makieta v222–v227): Plan treningu
    trplannew: () => { T.draft = null; A.go('#/train/plan/new'); },
    trplanuse: (el) => { const p = TR.plan(el.dataset.id); if (!p) return; T.draft = trainFromPlan(p); T.tried = false; A.go('#/train/edit/new'); },
    trpluse: () => {
      const D = T.draft; if (!D || !D.plan) return;
      if (!check(D).ok) { T.tried = true; R(); const f = document.querySelector('.terr:not([hidden])'); if (f) f.scrollIntoView({ block: 'center' }); return; }
      T.draft = trainFromPlan({ name: D.name.trim(), tags: D.tags, ex: exOut(D) }); T.tried = false; A.replace('#/train/edit/new');
    },
    trpsave: () => {
      const D = T.draft; if (!D || !D.plan) return;
      if (!check(D).ok) { T.tried = true; R(); const f = document.querySelector('.terr:not([hidden])'); if (f) f.scrollIntoView({ block: 'center' }); return; }
      const p = TR.planUpsert({ id: D.pid, name: D.name.trim(), tags: D.tags.slice(), ex: exOut(D) });
      T.flash = { text: (D.pid ? 'Zapisano zmiany planu „' : 'Zapisano plan „') + p.name + '”.', fresh: true };
      const fromDay = D.fromDay; T.draft = null;
      if (fromDay) A.replace('#/train/plan'); else A.back();
    },
    trpdelyes: () => {
      const D = T.draft, p = D && D.plan && TR.planRemove(D.pid); if (!p) return;
      T.flash = { text: 'Usunięto plan „' + p.name + '”.', fresh: true }; T.draft = null; T.confirm = false; A.back();
    },
    trplancopy: (el) => {
      const w = TR.get(el.dataset.id); if (!w) return;
      const d = TR.planDups(w.ex);
      if (d.length) { T.dup = { wid: w.id, names: d.map((p) => p.name) }; R(); const f = document.querySelector('[data-a=trdupyes]'); if (f) f.focus(); return; }
      copyToPlan(w);
    },
    trdupyes: () => { const w = T.dup && TR.get(T.dup.wid); T.dup = null; if (w) copyToPlan(w); else R(); },
    trdupno: () => { T.dup = null; R(); },
    // v49 (makieta v229): „Zaplanuj trening” – kalendarz od dziś, wpis z nazwą planu w planie dnia
    trsched: (el) => {
      const p = TR.plan(el.dataset.id); if (!p) return;
      T.smsg = null;
      A.datePick({ value: C.todayKey(), min: C.todayKey(), title: 'Zaplanuj trening', sub: p.name, onPick: (k) => {
        const r = TR.schedule(p.id, k); if (!r) return;
        const day = A.calFmt(k);
        T.smsg = { k, text: r.dup ? 'Plan „' + p.name + '” jest już zaplanowany na ' + day + '.' : 'Zaplanowano „' + p.name + '” na ' + day + '. Wpis z nazwą planu jest w planie dnia – dotknięcie otwiera ten plan.' };
      } });
    },
    trschedday: (el) => { A.S.sel = el.dataset.k; T.smsg = null; A.go('#/plan/day'); },
    trdelask: () => { T.confirm = true; R(); },
    trdelno: () => { T.confirm = false; R(); },
    trdelyes: () => {
      const w = TR.remove(T.draft && T.draft.id); if (!w) return;
      T.flash = { text: 'Usunięto trening z ' + dl(w.d) + '.', undo: w, fresh: true };
      T.draft = null; T.confirm = false; A.replace('#/train/history');   // v74 (Z20): po usunięciu zawsze Historia (z komunikatem i „Cofnij”), także gdy formularz otwarto z „Trening z dnia”
    },
    trundo: () => { const f = T.flash; if (!f || !f.undo) return; TR.restore(f.undo); T.flash = { text: 'Przywrócono trening z ' + dl(f.undo.d) + '.' }; R(); },
    trdd: () => { T.dd = !T.dd; R(); },
    trpick: (el) => { T.sel = el.dataset.k; T.dd = false; T.day = null; R(); },
    trday: (el) => { T.day = +el.dataset.id; R(); },
    trdate: () => { const D = T.draft; if (D) A.datePick({ value: D.d, min: '2020-01-01', max: C.todayKey(), onPick: (k) => { D.d = k; } }); },
    trtab: () => { T.tabOpen = !T.tabOpen; R(); },
    trpview: (el) => { T.pview = ['tag', 'mus'].indexOf(el.dataset.v) >= 0 ? el.dataset.v : 'ex'; R(); },
    // v58 (R19): partie mięśniowe
    trmpopen: (el) => {
      let nm = el.dataset.nm;
      if (nm == null) { const D = T.draft, x = D && D.ex[+el.dataset.i]; if (!x) return; nm = x.name; }
      nm = String(nm || '').trim(); if (!nm) return;
      const p = MU.part(nm); T.mp = { nm, m: p.m, a: p.a.slice() }; T.sg = null; R();
      const f = document.querySelector('.tmpover [data-a=trmpclose]'); if (f) f.focus();
    },
    trmpmain: (el) => { const mp = T.mp, id = el.dataset.m; if (!mp || mp.m === id) return; mp.m = id; mp.a = id === 'full' ? [] : mp.a.filter((q) => q !== id); R(); },
    trmpaux: (el) => { const mp = T.mp, id = el.dataset.m; if (!mp) return; const on = mp.a.indexOf(id) >= 0; if (!on && (id === 'full' || mp.m === id || mp.m === 'full')) return; mp.a = on ? mp.a.filter((q) => q !== id) : mp.a.concat([id]); R(); },
    trmpclose: () => { T.mp = null; R(); },
    trmpsave: () => { const mp = T.mp; if (!mp || !mp.m) return; MU.set(mp.nm, mp.m, mp.a); T.mp = null; R(); },
    trmprest: () => { const mp = T.mp; if (!mp) return; MU.restore(mp.nm); T.mp = null; R(); },
    trmf: (el) => { const id = el.dataset.m || null; T.mf = id && T.mf !== id ? id : null; R(); },
    trmwk: (el) => { T.mwk = Math.min(0, (+el.dataset.k || 0)); R(); },
    trmm: (el) => { T.mm = el.dataset.v === 'vol' ? 'vol' : 'sets'; R(); },
    trmpid: (el) => { const id = el.dataset.m; T.mpid = T.mpid === id ? null : id; R(); },
    trmpidx: () => { T.mpid = null; R(); },
    trmfold: (el) => { const F = FOLD(), k = el.dataset.k; F[k] = !F[k]; R(); const b = document.querySelector('[data-a=trmfold][data-k="' + k + '"]'); if (b) b.focus(); },
    // v59 (R20): Katalog ćwiczeń
    trxcflt: (el) => { const X = XC(); X.flt = el.dataset.v === 'none' ? 'none' : 'all'; X.undo = null; X.msg = ''; R(); },
    trxcnew: () => { const X = XC(); X.ed = { key: null, name: '', nameIn: '', m: null, a: [], isNew: true }; X.del = false; X.tried = false; X.undo = null; X.msg = ''; R(); const f = document.getElementById('xc-name'); if (f) f.focus(); },
    trxcopen: (el) => { const X = XC(), e = xcAll().find((x) => x.key === el.dataset.k); if (!e) return; X.ed = { key: e.key, name: e.name, nameIn: e.name, m: e.part.m, a: e.part.a.slice(), isNew: false }; X.del = false; X.tried = false; X.undo = null; X.msg = ''; R(); const f = document.querySelector('.xcover [data-a=trxcclose]'); if (f) f.focus(); },
    trxcclose: () => { const X = XC(); X.ed = null; X.del = false; R(); },
    trxcmain: (el) => { const ed = XC().ed, id = el.dataset.m; if (!ed) return; if (ed.m === id) { ed.m = null; ed.a = []; } else { ed.m = id; ed.a = id === 'full' ? [] : ed.a.filter((q) => q !== id); } R(); },
    trxcaux: (el) => { const ed = XC().ed, id = el.dataset.m; if (!ed) return; const on = ed.a.indexOf(id) >= 0; if (!on && (id === 'full' || ed.m === id || !ed.m || ed.m === 'full')) return; ed.a = on ? ed.a.filter((q) => q !== id) : ed.a.concat([id]); R(); },
    trxcsave: () => {
      const X = XC(), ed = X.ed; if (!ed) return;
      const st = xcState(xcAll()); if (!st.ok) { X.tried = true; xcLive(); const f = document.getElementById('xc-name'); if (f) f.focus(); return; }
      if (st.cur && st.nm !== st.cur.name) TR.renameEx(st.cur.key, st.nm, MU.norm);
      MU.save(st.cur ? st.cur.key : null, st.nm, ed.m, ed.a);
      X.msg = (ed.isNew ? 'Dodano ćwiczenie: ' : 'Zapisano: ') + st.nm + '.'; X.ed = null; X.undo = null; R();
    },
    trxcrest: () => { const X = XC(), ed = X.ed; if (!ed) return; const nm = ed.name; MU.restoreCat(nm); X.ed = null; X.msg = 'Przywrócono domyślne partie: ' + nm + '.'; R(); },
    trxcdelask: () => { XC().del = true; R(); const f = document.querySelector('.xcdel [data-a=trxcdelno]'); if (f) f.focus(); },
    trxcdelno: () => { XC().del = false; R(); },
    trxcdelyes: () => { const X = XC(); if (X.ed) xcDelete(X.ed.key); R(); },
    trxcundo: () => { const X = XC(); if (X.undo) { MU.undel(X.undo); X.msg = 'Przywrócono ćwiczenie „' + X.undo.name + '”.'; } X.undo = null; R(); },
    trptag: (el) => { T.ptag = el.dataset.t; T.tday = null; T.tdd = false; R(); },
    trtdd: () => { T.tdd = !T.tdd; R(); },
    trtday: (el) => { T.tday = +el.dataset.id; R(); },
    // v41: kalendarz „Aktywność fizyczna”
    trcnav: (el) => { const td = C.todayKey(), cm = T.cm || td.slice(0, 7), n = new Date(+cm.slice(0, 4), +cm.slice(5, 7) - 1 + (+el.dataset.d), 1); T.cm = n.getFullYear() + '-' + String(n.getMonth() + 1).padStart(2, '0'); T.csel = ''; R(); },
    trcpick: (el) => { const k = el.dataset.k; T.cm = k.slice(0, 7); T.csel = T.csel === k ? '' : k; R(); },
    trcall: () => { T.csel = ''; R(); },
    trtm: (el) => { T.tm = el.dataset.v; T.tday = null; R(); },
    // v39 (makieta v194): kolejka „Z Polar do przypisania”
    trqtog: () => { T.qOpen = !T.qOpen; T.qMsg = ''; R(); },
    trqauto: () => { const n = TR.polAuto(), left = TR.polQ().length; T.qMsg = n ? 'Dopasowano automatycznie: ' + n + '. Do przypisania zostało: ' + left + '.' : 'Nie znaleziono jednoznacznego dopasowania – wybierz trening ręcznie.'; R(); },
    trqpick: (el) => {
      const w = TR.get(el.dataset.id), q = TR.polQ().find((z) => z.pid === el.dataset.p);
      if (!w || !q || !TR.polLink(w.id, q.pid, false)) return;
      T.qMsg = 'Połączono z treningiem „' + (w.name || 'Trening') + '” (' + dl(w.d) + ').'; T.pk = false;
      if (A.route().arg === 'day') T.flash = { text: 'Połączono z sesją z Polar Flow (' + pairTxt(q).replace(/^Polar /, '') + ').' };
      R();
    },
    trqskip: (el) => { const q = TR.polQ().find((z) => z.pid === el.dataset.p); if (q && TR.polSkip(q.pid)) T.qMsg = 'Pominięto sesję z ' + dl(q.d) + '.'; R(); },
    trqpk: () => { T.pk = !T.pk; R(); },
    trqunlink: (el) => { if (TR.polUnlink(el.dataset.id)) T.flash = { text: 'Odłączono dane z Polar Flow. Sesja wróciła do listy „Z Polar do przypisania”.' }; T.pk = false; R(); },
    trhidep: () => { T.hideP = !T.hideP; R(); },
    // v38: konfiguracja kategorii (Historia i formularz treningu)
    trcatopen: (el) => { T.cat = { m: el.dataset.m === 'edit' ? 'edit' : 'hist', name: '', col: null, err: '' }; R(); },
    trcatclose: () => { T.cat = null; R(); },
    trcatcol: (el) => { if (T.cat) { T.cat.col = el.dataset.c; R(); } },
    trcattog: (el) => { const D = T.draft, t = el.dataset.t; if (!D) return; D.tags = D.tags.indexOf(t) >= 0 ? D.tags.filter((x) => x !== t) : D.tags.concat([t]); R(); },
    trcatdel: (el) => {
      const t = el.dataset.t; TR.tagRemove(t, frozen());
      if (T.draft) T.draft.tags = T.draft.tags.filter((x) => x !== t);
      if (T.ptag === t) T.ptag = null;
      if (T.cat) T.cat.err = ''; R();
    },
    trcatadd: () => {
      const c = T.cat; if (!c) return; const f = document.getElementById('tc-catname'); if (f) c.name = f.value.slice(0, 20);
      const nm = c.name.trim().replace(/\s+/g, ' ').toLowerCase(), reg = TR.tags();
      if (!nm) { c.err = 'Wpisz nazwę kategorii.'; R(); return; }
      if (reg.some((r) => r.toLowerCase() === nm)) { c.err = 'Taka kategoria już istnieje.'; R(); return; }
      const usedC = reg.map((t) => tagCol(reg, t)), col = c.col && PAL.indexOf(c.col) >= 0 ? c.col : (PAL.find((x) => usedC.indexOf(x) < 0) || PAL[0]);
      TR.tagAdd(nm, col, frozen());
      if (c.m === 'edit' && T.draft && T.draft.tags.indexOf(nm) < 0) T.draft.tags.push(nm);   // nowa kategoria od razu zaznaczona
      c.name = ''; c.col = null; c.err = ''; R();
    }
  };
  // v48 (makieta v226): kopia treningu z historii jako nowy plan (bez danych z zegarka); Wróć/Anuluj wracają do „Trening z dnia”.
  function copyToPlan(w) {
    T.draft = planDraft({ name: w.name || '', tags: w.tags || [], ex: w.ex }, w.id); T.draft.pid = null; T.tried = false; T.confirm = false;
    A.go('#/train/plan/new');
  }
  // v36: odświeżenie samej listy Historii podczas pisania (pole zachowuje fokus i klawiaturę).
  function liveHist() { const l = document.querySelector('[data-thlist]'); if (l) l.innerHTML = histCards(); }

  window.TrainUI = {
    init(app) {
      A = app; I = app.I; esc = app.esc; Object.assign(app.actions, actions);
      // v30: podpowiedzi przy fokusie pola nazwy; znikają po opuszczeniu pola (z opóźnieniem, żeby zdążył zadziałać wybór)
      document.addEventListener('focusin', (e) => { const t = e.target; if (t && t.dataset && t.dataset.in === 'train-name' && T.draft) { T.sg = +t.dataset.i; showSugg(T.sg); } });
      document.addEventListener('keydown', (e) => { if (e.key === 'Enter' && e.target && e.target.id === 'tc-catname' && T.cat) { e.preventDefault(); A.actions.trcatadd(); } });
      document.addEventListener('focusout', (e) => { const t = e.target; if (t && t.dataset && t.dataset.in === 'train-name') { const i = +t.dataset.i; setTimeout(() => { if (T.sg === i && !(document.activeElement && document.activeElement.dataset && document.activeElement.dataset.in === 'train-name' && +document.activeElement.dataset.i === i)) { T.sg = null; showSugg(-1); } }, 200); } }); if (window.TrainRecUI) window.TrainRecUI.init(app); },
    settingsCard,
    swipeDelete(key) { xcDelete(key); A.render(); },
    view(r) {
      if (r.arg === 'recur' && window.TrainRecUI) return window.TrainRecUI.view();
      if (r.arg === 'history') return viewHistory();
      if (r.arg === 'cal') return viewCal();
      if (r.arg === 'progress') return viewProgress();
      if (r.arg === 'catalog') return viewCatalog();
      if (r.arg === 'plan') return r.arg2 ? viewPlanEdit(r.arg2) : viewPlan();
      if (r.arg === 'edit') return viewEdit(r.arg2);
      if (r.arg === 'day') return viewDay(r.arg2);
      return viewHome();
    },
    // Dolny pasek: Trening · Historia · Postępy; formularz bez paska.
    navKey: (r) => (r.arg === 'edit' || (r.arg === 'plan' && r.arg2) ? null : ['plan', 'cal', 'history', 'progress', 'recur'].indexOf(r.arg) >= 0 ? r.arg : 'home'),
    navItems: [['home', '#/train', 'Trening', P.dumbbell], ['plan', '#/train/plan', 'Plan', P.plan], ['cal', '#/train/cal', 'Kalendarz', P.cal], ['history', '#/train/history', 'Historia', P.clock], ['progress', '#/train/progress', 'Postępy', P.trend], ['recur', '#/train/recur', 'Aktywności', P.rep]],
    icon: P.dumbbell,
    onInput(el, k) {
      if (window.TrainRecUI && window.TrainRecUI.onInput(el, k)) return;
      if (k === 'train-q') { T.q = el.value.slice(0, 40); liveHist(); return; }
      if (k === 'train-tq') { T.tq = el.value.slice(0, 20); liveHist(); return; }
      if (k === 'train-catname') { if (T.cat) T.cat.name = el.value.slice(0, 20); return; }
      if (k === 'train-xcq') { XC().q = el.value.slice(0, 30); xcFilter(); return; }
      if (k === 'train-xcname') { const X = XC(); if (X.ed) { X.ed.nameIn = el.value.slice(0, 50); xcLive(); } return; }
      const D = T.draft; if (!D) return;
      const i = +el.dataset.i, j = +el.dataset.j, x = D.ex[i];
      const clean = (dec, max) => { el.value = el.value.replace(dec ? /[^0-9,.]/g : /[^0-9]/g, '').slice(0, max); return el.value; };
      if (k === 'train-wname') D.name = el.value.slice(0, 40);
      else if (k === 'train-name') { x.name = el.value.slice(0, 50); T.sg = i; showSugg(i); liveLast(i); liveMus(i); livePlanMus(); liveTrainHeat(); }
      else if (k === 'train-n') { x.sets[j].n = clean(false, 2); liveTrainHeat(); livePlanMus(); }
      else if (k === 'train-kg') x.sets[j].kg = clean(true, 6);
      else if (k === 'train-reps') x.sets[j].reps = clean(false, 3);
      else if (k === 'train-min') x.min = clean(true, 5);
      else if (k === 'train-ivwork') x.ivs[j].work = clean(false, 4);
      else if (k === 'train-ivrest') x.ivs[j].rest = clean(false, 4);
      else if (k === 'train-ivrounds') x.ivs[j].rounds = clean(false, 3);
      else if (k === 'train-watts') x.watts = clean(false, 4);
      else if (k === 'train-km') x.km = clean(true, 6);
      live();
    },
    onChange(el, k) { if (k === 'train-cuntil' && window.TrainRecUI) { window.TrainRecUI.onInput(el, k); return; } if (k === 'train-date' && T.draft) { T.draft.d = el.value; live(); } },
    onEscape() {
      if (window.TrainRecUI && window.TrainRecUI.onEscape()) return true;
      if (T.mp) { T.mp = null; return true; }
      if (T.xc && T.xc.del) { T.xc.del = false; return true; }
      if (T.xc && T.xc.ed) { T.xc.ed = null; return true; }
      if (T.cat) { T.cat = null; return true; }
      if (T.dup) { T.dup = null; return true; }
      if (T.tdd) { T.tdd = false; return true; }
      if (T.sg != null) { T.sg = null; T.sugg = []; return true; }
      if (T.confirm) { T.confirm = false; return true; }
      if (T.dd) { T.dd = false; return true; }
      return false;
    },
    onRoute(r) {
      if (T.flash && T.flash.fresh) T.flash.fresh = false; else T.flash = null;
      T.dd = false; T.confirm = false; T.sg = null; T.sugg = [];
      if (r.name === 'train' && r.arg === 'progress') { T.sel = null; T.day = null; }   // v25: Postępy zawsze od najnowszego wyniku
      if (window.TrainRecUI) window.TrainRecUI.onRoute(r);
      if (!(r.name === 'train' && (r.arg === 'edit' || (r.arg === 'plan' && r.arg2)))) T.draft = null;
      T.cat = null; T.tdd = false; T.dup = null; T.smsg = null; T.mp = null; T.fold = {};   // v60: zwinięcie kart partii nie jest pamiętane
      if (!(r.name === 'train' && r.arg === 'plan' && r.arg2)) T.mf = null;
      if (!(r.name === 'train' && ['history', 'day', 'edit'].indexOf(r.arg) >= 0)) { T.q = ''; T.tq = ''; T.hideP = false; }   // filtr Historii do wyjścia z niej
      if (!(r.name === 'train' && ['progress', 'day', 'edit'].indexOf(r.arg) >= 0)) { T.pview = 'ex'; T.ptag = null; T.tday = null; T.tm = 'main'; T.mwk = 0; T.mm = 'sets'; T.mpid = null; }
      if (!(r.name === 'train' && ['history', 'day', 'edit'].indexOf(r.arg) >= 0)) { T.qOpen = false; }
      T.qMsg = ''; T.pk = false;
      if (T.xc) { T.xc.ed = null; T.xc.del = false; T.xc.undo = null; T.xc.msg = ''; if (!(r.name === 'train' && r.arg === 'catalog')) T.xc = null; }
      if (!(r.name === 'train' && ['cal', 'day', 'edit'].indexOf(r.arg) >= 0)) { T.cm = null; T.csel = ''; }   // v41: miesiąc i dzień kalendarza zostają przy powrocie z „Trening z dnia”   // v37: widok Postępów do wyjścia z nich (powrót z „Trening z dnia” go zachowuje)
    }
  };
})();
