/* MyLife – moduł Dieta: dane, jadłospisy i ich aktywacje, plan posiłków, dziennik, waga, zakupy, eksport.
   Dane tylko na telefonie (localStorage, klucz „mylife.diet.v1”). */
(function () {
  'use strict';
  const C = window.Core;
  const KEY = 'mylife.diet.v1';
  const empty = () => ({ version: 1, menus: [], acts: [], overrides: {}, journal: {}, weights: {}, shopping: { sel: {}, bought: {}, stage: 'select' }, aliases: {}, body: [], products: { next: 1, list: [] } });
  let db = empty();
  const listeners = [];

  function load() {
    try {
      const raw = localStorage.getItem(KEY);
      if (raw) { const p = JSON.parse(raw); if (p && Array.isArray(p.menus)) db = Object.assign(empty(), p); }
    } catch (e) { console.warn('Dieta: nie udało się wczytać danych', e); }
    tidy();
  }
  // v7: aplikacja nie przechowuje historii zaimportowanych plików; usunięte jadłospisy bez historii znikają całkiem.
  function tidy() {
    delete db.imports;
    // v55: baza produktów (R15) – starsze dane i kopie dostają pustą bazę
    if (!db.products || !Array.isArray(db.products.list)) db.products = { next: 1, list: [] };
    db.menus = db.menus.filter((m) => !m.deleted || db.acts.some((a) => a.menu === m.id));
  }
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(db)); }
    catch (e) { C.saveError('diety', e); }
    listeners.forEach((fn) => { try { fn(); } catch (e) {} });
  }
  const id = (p) => p + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);

  // ---------- Formatowanie ----------
  const fmtNum = (n, digits) => {
    if (n == null || isNaN(n)) return '';
    if (digits != null) return n.toFixed(digits).replace('.', ',');
    return String(Math.round(n * 10) / 10).replace('.', ',');
  };
  const DOWS = ['niedz.', 'pon.', 'wt.', 'śr.', 'czw.', 'pt.', 'sob.'];
  const dayShort = (k) => { const d = C.parse(k); return DOWS[d.getDay()] + ' ' + C.dmy(k); };
  const dateLong = (k) => C.dmy(k);
  const dateDots = (k) => { const d = C.parse(k); return C.pad(d.getDate()) + '.' + C.pad(d.getMonth() + 1) + '.' + d.getFullYear(); };
  function slotShort(name) {
    return name.replace(/śniadanie/i, 'śn.').replace(/podwieczorek/i, 'podw.').replace(/przekąska/i, 'przek.');
  }

  // ---------- Jadłospisy ----------
  // Widoczne jadłospisy (usunięte zostają w danych tylko dla historii dziennika – decyzja właściciela).
  const menus = () => db.menus.filter((m) => !m.deleted);
  const getMenu = (mid) => db.menus.find((m) => m.id === mid) || null;
  function addMenu(parsed, fileName, size, startDay) {
    const m = {
      id: id('m'),
      name: window.DietPdf.menuName(parsed.kcalTarget, fileName),
      src: fileName,
      kcalTarget: parsed.kcalTarget,
      slots: parsed.slots,
      days: parsed.days,
      dishes: parsed.dishes,
      importedAt: C.todayKey(),
      startDay: Math.min(Math.max(1, startDay || 1), parsed.days.length) // „Pierwszy dzień diety” wybrany przy imporcie
    };
    db.menus.push(m);
    save();
    return m;
  }
  // v70 (N19): duplikat po treści – te same dni (posiłek, kcal, nazwa dania) i ten sam cel kcal; nazwa pliku bez znaczenia; tylko jadłospisy z listy (bez usuniętych)
  const menuSig = (days, dishes, kcal) => JSON.stringify([kcal || null, (days || []).map((d) => (d.meals || []).map((x) => [x.slot, x.kcal, (dishes && dishes[x.dish] ? dishes[x.dish].name : '')]))]);
  const dupMenu = (parsed) => { const s = menuSig(parsed.days, parsed.dishes, parsed.kcalTarget); return menus().find((m) => menuSig(m.days, m.dishes, m.kcalTarget) === s) || null; };
  // ---------- Podobne składniki przy imporcie (v14) ----------
  // Grupy nazw składników z jednego pliku o wspólnym pierwszym słowie (decyzja właściciela: szeroko, tylko w obrębie pliku).
  // Pierwsze słowo bez wielkości liter i polskich znaków, skrócone do 5 liter („pomidor” = „pomidory”).
  const STOPW = { z: 1, w: 1, i: 1, na: 1, do: 1, bez: 1, po: 1, od: 1, typu: 1 };
  const plain = (s) => String(s).toLocaleLowerCase('pl').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ł/g, 'l');
  function simKey(name) {
    const w = plain(name).replace(/[^a-z0-9]+/g, ' ').trim().split(' ').filter((x) => x && !STOPW[x])[0] || '';
    return w.slice(0, 5);
  }
  function similarGroups(parsed) {
    const uses = {};
    Object.values(parsed.dishes).forEach((d) => d.ing.forEach((g) => { (uses[g.name] = uses[g.name] || {})[d.id] = 1; }));
    const groups = {};
    Object.keys(uses).forEach((n) => { const k = simKey(n); if (k) (groups[k] = groups[k] || []).push(n); });
    return Object.keys(groups).filter((k) => groups[k].length > 1)
      .map((k) => ({ key: k, names: groups[k].sort((a, b) => a.localeCompare(b, 'pl', { sensitivity: 'base' })).map((n) => ({ name: n, count: Object.keys(uses[n]).length })) }))
      .sort((a, b) => a.names[0].name.localeCompare(b.names[0].name, 'pl', { sensitivity: 'base' }));
  }
  // Zapamiętane połączenia (decyzja właściciela): nazwa z pliku -> wspólna nazwa; podpowiadane przy następnych importach.
  const aliasOf = (name) => (db.aliases || {})[name] || null;
  // merges: [{ names: [..], target }] – zmiana nazw składników we wszystkich daniach pliku (oryginał w `orig`).
  // offered: wszystkie nazwy pokazane w oknie – odznaczone tracą zapamiętane połączenie.
  function applyMerges(parsed, merges, offered) {
    db.aliases = db.aliases || {};
    (offered || []).forEach((n) => { delete db.aliases[n]; });
    const map = {};
    merges.forEach((m) => { const t = String(m.target || '').trim().slice(0, 80); if (!t || m.names.length < 2) return; m.names.forEach((n) => { map[n] = t; db.aliases[n] = t; }); });
    Object.values(parsed.dishes).forEach((d) => d.ing.forEach((g) => { if (map[g.name] && map[g.name] !== g.name) { g.orig = g.name; g.name = map[g.name]; } }));
    return Object.keys(map).length;
  }

  // Usunięcie jadłospisu (przeciągnięcie w prawo): aktualnego nie można usunąć. Planowana aktywacja jest anulowana,
  // minione dni (dziennik, statystyki, eksport) zachowują jego dania. Zwraca dane do „Cofnij”.
  function deleteMenu(mid) {
    const m = getMenu(mid), T = C.todayKey();
    if (!m || m.deleted) return null;
    const cur = actOn(T);
    if (cur && cur.menu === mid) return { blocked: true };
    const removed = db.acts.filter((a) => a.menu === mid && a.from > T);
    db.acts = db.acts.filter((a) => !(a.menu === mid && a.from > T));
    m.deleted = true;
    save();
    return { id: mid, acts: removed };
  }
  function restoreMenu(u) {
    const m = u && getMenu(u.id); if (!m) return;
    delete m.deleted;
    u.acts.forEach((a) => { if (!db.acts.some((x) => x.from === a.from)) db.acts.push(a); });
    save();
  }
  function renameMenu(mid, name) { const m = getMenu(mid); if (m) { m.name = name; save(); } }
  const menuInfo = (m) => (m.kcalTarget ? m.kcalTarget + ' kcal dziennie · ' : '') + m.days.length + ' ' + C.plural(m.days.length, 'dzień', 'dni', 'dni');

  // Aktywacje: lista { menu, from } – w danym dniu obowiązuje aktywacja z najpóźniejszą datą ≤ dzień.
  function actOn(k) {
    return db.acts.filter((a) => a.from <= k && getMenu(a.menu)).sort((a, b) => (a.from < b.from ? 1 : a.from > b.from ? -1 : 0))[0] || null;
  }
  function nextActAfter(from) {
    return db.acts.filter((a) => a.from > from).sort((a, b) => (a.from < b.from ? -1 : 1))[0] || null;
  }
  function status(m) {
    const T = C.todayKey();
    const cur = actOn(T);
    const planAct = db.acts.filter((a) => a.menu === m.id && a.from > T).sort((a, b) => (a.from < b.from ? -1 : 1))[0];
    const pastAct = db.acts.filter((a) => a.menu === m.id && a.from <= T).sort((a, b) => (a.from < b.from ? 1 : -1))[0];
    if (cur && cur.menu === m.id) {
      const nf = nextActAfter(cur.from);
      return { st: 'cur', label: 'Aktualny', sub: 'Obowiązuje od ' + dateLong(cur.from) + (nf ? ' · do ' + dateLong(C.addDays(nf.from, -1)) : ''), planAct };
    }
    if (planAct) return { st: 'plan', label: 'Zaplanowany', sub: 'Stanie się aktualny od ' + dateLong(planAct.from), planAct };
    if (pastAct) {
      const nf = nextActAfter(pastAct.from);
      return { st: 'old', label: 'Nieaktualny', sub: 'Obowiązywał od ' + dateLong(pastAct.from) + (nf ? ' do ' + dateLong(C.addDays(nf.from, -1)) : ''), planAct: null };
    }
    return { st: 'off', label: 'Nieaktywny', sub: 'Nie był jeszcze używany', planAct: null };
  }
  function activate(mid, from) {
    const T = C.todayKey();
    db.acts = db.acts.filter((a) => a.from !== from && !(a.menu === mid && a.from > T)).concat([{ menu: mid, from }]);
    save();
  }
  function cancelPlan(mid) { const T = C.todayKey(); db.acts = db.acts.filter((a) => !(a.menu === mid && a.from > T)); save(); }
  const currentMenu = () => { const a = actOn(C.todayKey()); return a ? getMenu(a.menu) : null; };

  // ---------- Plan posiłków ----------
  // Dzień jadłospisu liczony od daty aktywacji, zaczynając od „pierwszego dnia diety” wybranego przy imporcie;
  // po ostatnim dniu – od Dnia 1 (decyzje właściciela).
  // v71 (N21): aktywacja może mieć `day` (pierwszy dzień zamrożony dla minionych dni) i `shifts` [{ from, day }] – „od daty from wypada Dzień day”.
  function dayStart(a, m, k) {
    let day = a.day || m.startDay || 1, from = a.from;
    (a.shifts || []).forEach((s) => { if (s.from <= k && s.from >= from) { day = s.day; from = s.from; } });
    return { day, from };
  }
  // Dane do okna „Zmień pierwszy dzień”: dla aktualnego jadłospisu wybór daty od dziś do dnia przed następną aktywacją.
  function firstDayInfo(mid) {
    const m = getMenu(mid), T = C.todayKey(), a = actOn(T);
    if (a && a.menu === mid) {
      const nx = nextActAfter(a.from);
      return { cur: true, min: T, max: nx ? C.addDays(nx.from, -1) : null, pending: (a.shifts || []).find((s) => s.from > T) || null };
    }
    const st = status(m);
    return { cur: false, day: m.startDay || 1, planFrom: st.planAct ? st.planAct.from : null };
  }
  // Minione dni się nie przesuwają. Aktualny: zmiana od daty `from` (zastępuje wcześniej zaplanowaną). Pozostałe: od następnej aktywacji.
  function setFirstDay(mid, day, from) {
    const m = getMenu(mid), T = C.todayKey(), a = actOn(T);
    if (!m || !(day >= 1 && day <= m.days.length)) return;
    if (a && a.menu === mid) {
      const d = from && from > T ? from : T;
      a.shifts = (a.shifts || []).filter((s) => s.from <= T && s.from < d).concat([{ from: d, day }]);
    } else {
      db.acts.forEach((x) => { if (x.menu === mid && x.from <= T && !x.day) x.day = m.startDay || 1; });
      m.startDay = day;
    }
    save();
  }
  function planFor(k) {
    const a = actOn(k);
    if (!a) return null;
    const m = getMenu(a.menu);
    if (!m || !m.days.length) return null;
    const n = m.days.length, st = dayStart(a, m, k);
    const idx = (((st.day - 1 + C.diffDays(st.from, k)) % n) + n) % n;
    const day = m.days[idx];
    const ov = db.overrides[k] || {};
    const meals = day.meals.map((ml) => {
      const o = ov[ml.slot];
      const dishId = o && o.menu === m.id && m.dishes[o.dish] ? o.dish : ml.dish;
      return { slot: ml.slot, dishId, dish: m.dishes[dishId], base: ml.dish, changed: dishId !== ml.dish };
    });
    return { menu: m, dayN: day.n, meals, kcal: meals.reduce((t, x) => t + (x.dish ? x.dish.kcal : 0), 0), changed: meals.some((x) => x.changed) };
  }
  // Zamienniki: dania tego samego posiłku z jadłospisu obowiązującego w danym dniu (warianty osobno).
  function slotOptions(k, slot) {
    const p = planFor(k); if (!p) return [];
    return Object.values(p.menu.dishes).filter((d) => d.slots.indexOf(slot) >= 0)
      .sort((a, b) => a.name.localeCompare(b.name, 'pl') || a.kcal - b.kcal);
  }
  function setOverride(k, slot, dishId) {
    const p = planFor(k); if (!p) return;
    const meal = p.meals.find((x) => x.slot === slot); if (!meal) return;
    db.overrides[k] = db.overrides[k] || {};
    if (dishId === meal.base) delete db.overrides[k][slot];
    else db.overrides[k][slot] = { menu: p.menu.id, dish: dishId };
    if (!Object.keys(db.overrides[k]).length) delete db.overrides[k];
    save();
  }

  // ---------- Dziennik ----------
  const jday = (k) => { const d = db.journal[k]; return d ? (d.prods ? d : Object.assign({}, d, { prods: [] })) : { meals: {}, devs: [], acts: [], prods: [] }; };
  function jput(k, d) {
    if (!d.prods || !d.prods.length) delete d.prods;   // v55: wpisy z produktów tylko, gdy są (stare dni bez zmian)
    if (!Object.keys(d.meals).length && !d.devs.length && !d.acts.length && !(d.prods && d.prods.length)) delete db.journal[k];
    else db.journal[k] = d;
    save();
  }
  function markMeal(k, slot, st) {
    const d = jday(k); d.meals = Object.assign({}, d.meals);
    if (d.meals[slot] === st) delete d.meals[slot]; else d.meals[slot] = st;
    jput(k, d);
  }
  function addDev(k, text) { const d = jday(k); d.devs = d.devs.concat([{ id: id('v'), text }]); jput(k, d); }
  function removeDev(k, vid) { const d = jday(k); d.devs = d.devs.filter((x) => x.id !== vid); jput(k, d); }
  function addActivity(k, name, min, km) { const d = jday(k); d.acts = d.acts.concat([{ id: id('a'), name, min, km }]); jput(k, d); }
  // v32 (makieta 09.11.2026): edycja wpisu w tym samym miejscu listy
  function updateDev(k, vid, text) { const d = jday(k); d.devs = d.devs.map((x) => (x.id === vid ? { id: x.id, text } : x)); jput(k, d); }
  function updateActivity(k, aid, name, min, km) { const d = jday(k); d.acts = d.acts.map((x) => (x.id === aid ? { id: x.id, name, min, km } : x)); jput(k, d); }
  function removeActivity(k, aid) { const d = jday(k); d.acts = d.acts.filter((x) => x.id !== aid); jput(k, d); }
  // v31 (makieta 08.11.2026): wpis z aktywności cyklicznych odhaczonych w dniu k (czytany na bieżąco z Treningu, bez kopii w Diecie).
  const recEntry = (k) => (window.TrainRec ? window.TrainRec.journalEntry(k) : null);
  // Wszystkie wpisy aktywności dnia: najpierw wpis z aktywności cyklicznych, potem wpisy ręczne.
  // v38: plus wpisy z treningów Polar (aktywności z „Synchronizuj z Polar”), po jednym na trening, bez edycji i usuwania.
  const dayActs = (k) => { const r = recEntry(k), pe = window.TrainRec && window.TrainRec.polarEntries ? window.TrainRec.polarEntries(k) : []; return (r ? [r] : []).concat(pe, jday(k).acts); };
  // Pierwszy wpis w Dzienniku: oznaczenie posiłku, odstępstwo, aktywność ręczna albo wykonana aktywność cykliczna.
  function firstEntryDay() {
    const ks = Object.keys(db.journal).concat(window.TrainRec ? window.TrainRec.doneDays() : []).sort();
    return ks[0] || null;
  }
  // Aktywność (v7): wymagany tylko rodzaj, czas i dystans opcjonalne.
  const actText = (x, sep) => [x.name].concat(x.min > 0 ? [x.min + ' min'] : [], x.km > 0 ? [fmtNum(x.km) + ' km'] : []).join(sep || ', ');
  // Statystyki: zliczane po nazwie dania (warianty razem – decyzja właściciela).
  function stats(fromK, toK) {
    const by = {};
    let eaten = 0, skipped = 0;
    for (let k = fromK; k <= toK; k = C.addDays(k, 1)) {
      const d = db.journal[k]; if (!d) continue;
      const p = planFor(k);
      Object.keys(d.meals).forEach((slot) => {
        const st = d.meals[slot];
        const meal = p && p.meals.find((x) => x.slot === slot);
        const name = meal && meal.dish ? meal.dish.name : '(danie spoza planu)';
        const key = name.toLocaleLowerCase('pl');
        by[key] = by[key] || { name, slots: [], eaten: 0, skipped: 0 };
        if (by[key].slots.indexOf(slot) < 0) by[key].slots.push(slot);
        if (st === 'eaten') { by[key].eaten++; eaten++; } else { by[key].skipped++; skipped++; }
      });
    }
    return { items: Object.values(by), eaten, skipped };
  }

  // ---------- Waga ----------
  const weights = () => Object.keys(db.weights).sort().map((k) => ({ k, kg: db.weights[k] }));
  function setWeight(k, kg) { db.weights[k] = Math.round(kg * 10) / 10; save(); }
  function removeWeight(k) { delete db.weights[k]; save(); }

  // ---------- Lista zakupów ----------
  const shopDays = () => { const T = C.todayKey(); return [...Array(7)].map((_, i) => C.addDays(T, i)); };
  function shopping() { return db.shopping; }
  function shopSet(patch) { db.shopping = Object.assign({}, db.shopping, patch); save(); }
  // Miara domowa na liście zakupów (v7): ile gramów ma jedna miara danego składnika (z tabel PDF),
  // suma gramów przeliczona na tę miarę, zaokrąglona do 0,5 („≈ 3 łyżki”, „≈ 2 sztuki”).
  const UNITS = [
    [/łyżecz/, ['łyżeczka', 'łyżeczki', 'łyżeczek', 'łyżeczki']],
    [/łyż/, ['łyżka', 'łyżki', 'łyżek', 'łyżki']],
    [/szklan/, ['szklanka', 'szklanki', 'szklanek', 'szklanki']],
    [/ząb/, ['ząbek', 'ząbki', 'ząbków', 'ząbka']],
    [/kromk|kromek/, ['kromka', 'kromki', 'kromek', 'kromki']],
    [/plast/, ['plaster', 'plastry', 'plastrów', 'plastra']],
    [/gar[sś]/, ['garść', 'garście', 'garści', 'garści']],
    [/kul/, ['kulka', 'kulki', 'kulek', 'kulki']],
    [/kub/, ['kubek', 'kubki', 'kubków', 'kubka']],
    [/chochl/, ['chochla', 'chochle', 'chochli', 'chochli']],
    [/kostk|kostek/, ['kostka', 'kostki', 'kostek', 'kostki']],
    [/porcj/, ['porcja', 'porcje', 'porcji', 'porcji']],
    [/opakowa/, ['opakowanie', 'opakowania', 'opakowań', 'opakowania']],
    [/torebk|torebek/, ['torebka', 'torebki', 'torebek', 'torebki']],
    [/butel/, ['butelka', 'butelki', 'butelek', 'butelki']],
    [/pusz/, ['puszka', 'puszki', 'puszek', 'puszki']],
    [/sztuk|^(mał|mniej|duż|więk|średn|gruntow)/, ['sztuka', 'sztuki', 'sztuk', 'sztuki']]
  ];
  function parseMeasure(str) {
    const s = String(str || '').toLocaleLowerCase('pl').replace(/\([^)]*\)/g, ' ').replace(/,\s*[^\d\s].*$/, '').trim();
    const m = /^(\d+(?:[.,]\d+)?)(?:\s*\/\s*(\d+))?\s*(.*)$/.exec(s) || /^([½¼¾])\s*(.*)$/.exec(s);
    if (!m) return null;
    let n, rest;
    if (m.length === 3) { n = { '½': 0.5, '¼': 0.25, '¾': 0.75 }[m[1]]; rest = m[2]; }
    else { n = parseFloat(m[1].replace(',', '.')); if (m[2]) n = n / parseFloat(m[2]); rest = m[3]; }
    if (!(n > 0) || /szczypt|do smaku|listk|listek/.test(rest)) return null;
    const u = UNITS.find((x) => x[0].test(rest));
    return u ? { n, forms: u[1] } : null;
  }
  function measureText(grams, samples) {
    const list = Object.values(samples);
    if (!(grams > 0) || !list.length) return '';
    const best = list.sort((a, b) => b.cnt - a.cnt || b.n - a.n)[0];
    const gpu = best.g / best.n; if (!(gpu > 0)) return '';
    const n = Math.max(0.5, Math.round(grams / gpu * 2) / 2), f = best.forms;
    const whole = n === Math.floor(n), m10 = n % 10, m100 = n % 100;
    const form = !whole ? f[3] : n === 1 ? f[0] : (m10 >= 2 && m10 <= 4 && !(m100 >= 12 && m100 <= 14)) ? f[1] : f[2];
    return '≈ ' + fmtNum(n) + ' ' + form;
  }
  // v11: na liście liczą się tylko posiłki zaznaczone w widocznych 7 dniach (pojedynczo albo całym dniem).
  // Zaznaczenia z dni, które już minęły, albo posiłków, których nie ma w planie, są pomijane i usuwane.
  function shopSelected() {
    const days = shopDays(), out = [];
    Object.keys(db.shopping.sel).forEach((key) => {
      if (!db.shopping.sel[key]) return;
      const [k, slot] = key.split('|');
      if (days.indexOf(k) < 0) return;
      const p = planFor(k);
      if (p && p.meals.some((x) => x.slot === slot && x.dish)) out.push(key);
    });
    return out;
  }
  function shopPrune() {
    const valid = shopSelected();
    if (valid.length !== Object.keys(db.shopping.sel).length) {
      const sel = {}; valid.forEach((k) => { sel[k] = true; });
      db.shopping = Object.assign({}, db.shopping, { sel }); save();
    }
    return valid;
  }
  // v34 (makieta 10.11.2026): źródło listy – zaznaczone posiłki pogrupowane po dniach, z daniem po zmianach („Zmień”).
  function shopSource() {
    const by = {};
    shopSelected().forEach((key) => { const [k, slot] = key.split('|'); (by[k] = by[k] || []).push(slot); });
    return Object.keys(by).sort().map((k) => {
      const p = planFor(k);
      return { k, meals: p.meals.filter((m) => by[k].indexOf(m.slot) >= 0 && m.dish).map((m) => ({ slot: m.slot, name: m.dish.name })) };
    });
  }
  // v34: historia odhaczeń wygenerowanej listy (każde odhaczenie / odznaczenie = jeden krok); nowe „Generuj listę” ją czyści.
  function shopToggle(key) {
    const sh = db.shopping, b = Object.assign({}, sh.bought);
    if (b[key]) delete b[key]; else b[key] = true;
    db.shopping = Object.assign({}, sh, { bought: b, hist: (sh.hist || []).concat([key]) }); save();
  }
  function shopUndo() {
    const sh = db.shopping, h = (sh.hist || []).slice(); if (!h.length) return false;
    const key = h.pop(), b = Object.assign({}, sh.bought);
    if (b[key]) delete b[key]; else b[key] = true;
    db.shopping = Object.assign({}, sh, { bought: b, hist: h }); save(); return true;
  }
  function shopItems() {
    const agg = {};
    shopSelected().forEach((key) => {
      const [k, slot] = key.split('|');
      const p = planFor(k); if (!p) return;
      const meal = p.meals.find((x) => x.slot === slot); if (!meal || !meal.dish) return;
      meal.dish.ing.forEach((g) => {
        const nk = g.name.toLocaleLowerCase('pl');
        agg[nk] = agg[nk] || { key: nk, name: g.name, grams: 0, samples: {} };
        agg[nk].grams += g.grams || 0;
        const pm = parseMeasure(g.measure);
        if (pm && g.grams > 0) {
          const sm = agg[nk].samples[pm.forms[0]] || (agg[nk].samples[pm.forms[0]] = { g: 0, n: 0, cnt: 0, forms: pm.forms });
          sm.g += g.grams; sm.n += pm.n; sm.cnt++;
        }
      });
    });
    return Object.values(agg).map((x) => ({ key: x.key, name: x.name, grams: x.grams, measure: measureText(x.grams, x.samples) }));
  }

  // ---------- v55 (R15, makieta DietProducts): baza produktów z kcal i wpisy „z produktu” w Dzienniku ----------
  // Produkt: { id, ean, name, kcal100, unit: 'g'|'ml', pieceG (masa sztuki, opcjonalnie), src: 'off'|'own', edited, at }. Bez makroskładników (decyzja właściciela).
  // Wpis dnia: journal[k].prods = [{ id, pid, name, qty, unit: 'szt'|'g'|'ml', kcal }] – kcal liczone przy zapisie (późniejsza zmiana produktu nie zmienia historii).
  const prodList = () => db.products.list.slice();
  const prodGet = (pid) => db.products.list.find((p) => p.id === pid) || null;
  const prodByEan = (ean) => (ean ? db.products.list.find((p) => p.ean === String(ean)) || null : null);
  const eanOk = (e) => !e || /^(\d{8}|\d{12}|\d{13})$/.test(String(e));
  function prodUpsert(p) {
    const P = db.products, o = { ean: String(p.ean || ''), name: String(p.name || '').trim().slice(0, 80), kcal100: Math.round(+p.kcal100 * 10) / 10, unit: p.unit === 'ml' ? 'ml' : 'g', pieceG: p.pieceG > 0 ? Math.round(+p.pieceG * 100) / 100 : null };
    if (!o.name || !(o.kcal100 >= 0)) return null;
    if (o.ean) { const d = P.list.find((x) => x.ean === o.ean && x.id !== p.id); if (d) return { dup: d }; }
    let x = p.id ? prodGet(p.id) : null;
    if (x) {
      const changed = x.kcal100 !== o.kcal100 || x.pieceG !== o.pieceG || x.name !== o.name || x.unit !== o.unit;
      Object.assign(x, o, { edited: x.src === 'off' ? (x.edited || changed) : false });
    } else {
      x = Object.assign({ id: 'p' + (P.next++), src: p.src === 'off' ? 'off' : 'own', edited: false, at: Date.now() }, o);
      P.list.unshift(x);
    }
    save(); return x;
  }
  function prodRemove(pid) { const P = db.products, i = P.list.findIndex((x) => x.id === pid); if (i < 0) return null; const x = P.list[i]; P.list.splice(i, 1); save(); return { x, i }; }
  function prodRestore(u) { if (!u || prodGet(u.x.id)) return; db.products.list.splice(Math.min(u.i, db.products.list.length), 0, u.x); save(); }
  // kcal wpisu: sztuki – masa sztuki × kcal/100 × liczba; gramy / ml – kcal/100 × ilość / 100
  function prodKcal(p, qty, unit, pieceG) {
    const pc = pieceG || (p && p.pieceG);
    if (!p || !(qty > 0)) return null;
    if (unit === 'szt') return pc > 0 ? Math.round(p.kcal100 * pc / 100 * qty) : null;
    return Math.round(p.kcal100 * qty / 100);
  }
  function addProd(k, e) { const d = jday(k); d.prods = d.prods.concat([{ id: id('f'), pid: e.pid, name: e.name, qty: e.qty, unit: e.unit, kcal: e.kcal }]); jput(k, d); return d.prods[d.prods.length - 1]; }
  function updateProd(k, fid, e) { const d = jday(k); d.prods = d.prods.map((x) => (x.id === fid ? Object.assign({}, x, e, { id: x.id }) : x)); jput(k, d); }
  function removeProd(k, fid) { const d = jday(k), i = d.prods.findIndex((x) => x.id === fid); if (i < 0) return null; const x = d.prods[i]; d.prods = d.prods.filter((y) => y.id !== fid); jput(k, d); return { k, x, i }; }
  function restoreProd(u) { if (!u) return; const d = jday(u.k); if (d.prods.some((x) => x.id === u.x.id)) return; d.prods = d.prods.slice(); d.prods.splice(Math.min(u.i, d.prods.length), 0, u.x); jput(u.k, d); }
  const fmtQty = (n) => String(Math.round(n * 100) / 100).replace('.', ',');   // v99 (Dieta 5): ilość i masa sztuki do 2 miejsc
  const prodText = (x) => x.name + ' · ' + fmtQty(x.qty) + (x.unit === 'szt' ? ' szt.' : ' ' + x.unit);

  // ---------- v43 (makieta v204): Bilans dnia – kcal zjedzonych posiłków minus kcal spalone w treningach Polar ----------
  // Zjedzone = kcal dań z jadłospisu oznaczonych ✓; Polar = pol.kcal treningów z tego dnia (także ręcznych połączonych z Polar).
  function balance(k) {
    const p = planFor(k), j = jday(k);
    const meals = p ? p.meals : [], eatenM = meals.filter((m) => j.meals[m.slot] === 'eaten' && m.dish);
    const eat = Math.round(eatenM.reduce((t, m) => t + (m.dish.kcal || 0), 0));
    const pw = window.Train ? window.Train.list().filter((w) => w.d === k && w.pol && w.pol.kcal > 0) : [];
    const burn = Math.round(pw.reduce((t, w) => t + w.pol.kcal, 0));
    // v55 (R15): „Poza jadłospisem” – kcal wpisów z produktów; eat (dania z ✓) bez zmian, net = eat + out − burn
    const out = Math.round((j.prods || []).reduce((t, x) => t + (x.kcal || 0), 0)), nOut = (j.prods || []).length;
    return { eat, out, nOut, burn, net: eat + out - burn, nEaten: eatenM.length, nMeals: meals.length, nPolar: pw.length, has: eatenM.length > 0 || pw.length > 0 || nOut > 0 };
  }

  // ---------- Eksport dziennika do .xlsx (jeden arkusz, dzień po dniu) ----------
  const xmlEsc = (s) => String(s == null ? '' : s).replace(/[<>&"]/g, (c) => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;' }[c]));
  // Nagłówek kolumny „zjedzone” jak w przykładzie z makiety („I śn. zjedzone”, „Obiad zjedzony”, „Kolacja zjedzona”).
  function eatenHead(s) {
    const n = s.trim(), low = n.toLocaleLowerCase('pl');
    const m = /^(i{1,3}|iv)\s+śniadanie$/i.exec(n);
    if (m) return m[1].toUpperCase() + ' śn. zjedzone';
    if (low === 'śniadanie') return 'Śniadanie zjedzone';
    if (/a$/.test(low)) return n + ' zjedzona';
    if (/e$/.test(low)) return n + ' zjedzone';
    return n + ' zjedzony';
  }
  function journalRows(fromK, toK) {
    const slots = [];
    for (let k = fromK; k <= toK; k = C.addDays(k, 1)) { const p = planFor(k); if (p) p.meals.forEach((m) => { if (slots.indexOf(m.slot) < 0) slots.push(m.slot); }); }
    // v31 (makieta 08.11.2026): dla każdego posiłku dwie kolumny – zjedzone (1 / 0 / puste) i nazwa posiłku; aktywności – wpisy rozdzielone średnikiem.
    const head = ['Data', 'Dzień tygodnia'];
    slots.forEach((s) => head.push(eatenHead(s), s));
    head.push('Odstępstwa', 'Poza jadłospisem (kcal)', 'Aktywności');
    const rows = [];
    for (let k = fromK; k <= toK; k = C.addDays(k, 1)) {
      const p = planFor(k), j = jday(k);
      const row = [dateDots(k), C.DAY_NAME[C.dow(k)].toLocaleLowerCase('pl')];
      slots.forEach((slot) => {
        const meal = p && p.meals.find((x) => x.slot === slot);
        const st = j.meals[slot];
        row.push(st === 'eaten' ? 1 : st === 'skipped' ? 0 : '', meal && meal.dish ? meal.dish.name : '');
      });
      row.push(j.devs.map((x) => x.text).concat(j.prods.map((x) => prodText(x) + ' ' + x.kcal + ' kcal')).join('; '));
      row.push(j.prods.length ? Math.round(j.prods.reduce((t, x) => t + (x.kcal || 0), 0)) : '');
      row.push(dayActs(k).map((x) => actText(x, ' ') + (x.polar ? ' (Polar)' : '')).join('; '));
      rows.push(row);
    }
    return [head].concat(rows);
  }
  // Arkusz „Skład ciała”: wiersz na pomiar (od najstarszego), wartości jako liczby; puste = brak wartości.
  function bodyRows(fromK, toK) {   // v31: bez zakresu (fromK = null) – wszystkie wprowadzone wyniki
    const head = ['Data', 'Godzina'].concat(BODY.map((m) => m.name + (m.unit ? ' [' + m.unit + ']' : ''))).concat(['Zakres tłuszczu [%]', 'Zakres masy tłuszczowej [kg]']);
    const rng = (r, dec) => (r ? fmtNum(r[0], dec) + '–' + fmtNum(r[1], dec) : '');
    return [head].concat(bodyList().filter((e) => !fromK || (e.d >= fromK && e.d <= toK)).map((e) => [dateDots(e.d), e.t || ''].concat(BODY.map((m) => (e.v[m.id] == null ? '' : e.v[m.id]))).concat([rng(e.fatR, 0), rng(e.massR, 1)])));
  }
  // v55: arkusz „Produkty” – baza produktów (bez makroskładników)
  function prodRows() {
    return [['Kod EAN', 'Nazwa', 'kcal na 100 g / 100 ml', 'Jednostka', 'Masa sztuki', 'Źródło']].concat(db.products.list.map((p) => [p.ean || '', p.name, p.kcal100, p.unit, p.pieceG == null ? '' : p.pieceG, p.src === 'off' ? 'Open Food Facts' + (p.edited ? ' (zmienione)' : '') : 'własny']));
  }
  async function exportXlsx(fromK, toK, bodyInRange) {
    const rows = journalRows(fromK, toK);
    const colL = (i) => { let s = ''; i++; while (i) { const r = (i - 1) % 26; s = String.fromCharCode(65 + r) + s; i = Math.floor((i - 1) / 26); } return s; };
    // Komórka: liczba (typ liczbowy, do obliczeń w arkuszu) albo tekst.
    const cell = (v, ref, hdr) => (typeof v === 'number' && !hdr ? `<c r="${ref}" s="2"><v>${v}</v></c>` : `<c r="${ref}" t="inlineStr"${hdr ? ' s="1"' : ' s="2"'}><is><t xml:space="preserve">${xmlEsc(v == null ? '' : v)}</t></is></c>`);
    const sheetXml = (rws, widthOf) => `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols>${rws[0].map((h, i) => `<col min="${i + 1}" max="${i + 1}" width="${widthOf(i)}" customWidth="1"/>`).join('')}</cols><sheetData>${rws.map((r, ri) => `<row r="${ri + 1}">` + r.map((v, ci) => cell(v, colL(ci) + (ri + 1), ri === 0)).join('') + '</row>').join('')}</sheetData></worksheet>`;
    // v31 (makieta 08.11.2026): arkusz „Skład ciała” domyślnie ze wszystkimi wynikami; z zakresu dziennika tylko po zaznaczeniu pola.
    const body = bodyRows(bodyInRange ? fromK : null, toK);
    const zip = new window.JSZip();
    zip.file('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/worksheets/sheet3.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>');
    zip.file('_rels/.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>');
    zip.file('xl/workbook.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Dziennik" sheetId="1" r:id="rId1"/><sheet name="Skład ciała" sheetId="2" r:id="rId3"/><sheet name="Produkty" sheetId="3" r:id="rId4"/></sheets></workbook>');
    zip.file('xl/_rels/workbook.xml.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/><Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/><Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet3.xml"/></Relationships>');
    zip.file('xl/styles.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="3"><xf/><xf fontId="1" applyFont="1"><alignment wrapText="1" vertical="top"/></xf><xf applyAlignment="1"><alignment wrapText="1" vertical="top"/></xf></cellXfs></styleSheet>');
    const nh = rows[0].length;
    zip.file('xl/worksheets/sheet1.xml', sheetXml(rows, (i) => (i === 0 ? 12 : i === 1 ? 14 : i < nh - 3 ? (i % 2 === 0 ? 11 : 30) : i === nh - 2 ? 14 : 40)));
    const pr = prodRows();
    zip.file('xl/worksheets/sheet3.xml', sheetXml(pr, (i) => [16, 36, 14, 10, 12, 22][i] || 14));
    zip.file('xl/worksheets/sheet2.xml', sheetXml(body, (i) => (i === 0 ? 12 : i === 1 ? 9 : 16)));
    return zip.generateAsync({ type: 'blob', mimeType: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
  }

  // ---------- Skład ciała (v16) ----------
  // Pomiar: { d: 'RRRR-MM-DD', t: 'GG:MM' (z wydruku, opcjonalnie), v: { weight, bmi, fat, fatmass, ffm, tbw, visc, bmr }, fatR, massR }.
  // Jeden pomiar na dzień – zapis w tym samym dniu zastępuje poprzedni. Osobno od Wagi (decyzja właściciela).
  // v70 (N16): ścisły zapis liczby – cyfry, po nich opcjonalnie przecinek lub kropka i do `dec` cyfr (dec 0 = tylko liczba całkowita); inaczej null.
  const sNum = (t, dec) => { const s = String(t == null ? '' : t).replace(/\s/g, ''); return (dec ? new RegExp('^\\d+([.,]\\d{1,' + dec + '})?$') : /^\d+$/).test(s) ? parseFloat(s.replace(',', '.')) : null; };
  const fmtBadNum = (t, dec) => String(t == null ? '' : t).trim() !== '' && sNum(t, dec) === null;
  const BODY = [
    { id: 'weight', name: 'Waga', unit: 'kg', dec: 1, good: 0, min: 30, max: 250 },
    { id: 'bmi', name: 'BMI', unit: '', dec: 1, good: 0, min: 10, max: 60 },
    { id: 'fat', name: 'Tkanka tłuszczowa', unit: '%', dec: 1, good: -1, min: 3, max: 60 },
    { id: 'fatmass', name: 'Masa tłuszczowa', unit: 'kg', dec: 1, good: -1, min: 1, max: 120 },
    { id: 'ffm', name: 'Masa beztłuszczowa (FFM)', unit: 'kg', dec: 1, good: 1, min: 20, max: 150 },
    { id: 'tbw', name: 'Woda w organizmie (TBW)', unit: 'kg', dec: 1, good: 1, min: 15, max: 100 },
    { id: 'visc', name: 'Tłuszcz trzewny', unit: 'poz.', dec: 0, good: -1, min: 1, max: 30 },
    { id: 'bmr', name: 'Podstawowa przemiana materii (BMR)', unit: 'kcal', dec: 0, good: 0, min: 800, max: 4000 }
  ];
  const bodyList = () => (db.body || []).slice().sort((a, b) => (a.d < b.d ? -1 : a.d > b.d ? 1 : 0));
  function bodySave(e, origD) {
    db.body = (db.body || []).filter((x) => x.d !== e.d && x.d !== origD).concat([JSON.parse(JSON.stringify(e))]);
    save();
  }
  function bodyRemove(d) { const e = (db.body || []).find((x) => x.d === d); if (!e) return null; db.body = db.body.filter((x) => x.d !== d); save(); return e; }
  function bodyRestore(e) { if (!e) return; db.body = (db.body || []).filter((x) => x.d !== e.d).concat([e]); save(); }

  // ---------- Kopia ----------
  const exportData = () => JSON.parse(JSON.stringify(db));
  function importData(d) {
    if (!d || !Array.isArray(d.menus)) throw new Error('Plik nie zawiera danych diety.');
    db = Object.assign(empty(), d); tidy(); save();
  }
  // v76 (D1): sprawdzenie bez zapisu
  function checkData(d) {
    if (!d || !Array.isArray(d.menus)) throw new Error('Plik nie zawiera danych diety.');
    const c = Object.assign(empty(), JSON.parse(JSON.stringify(d)));
    if (!Array.isArray(c.acts)) throw new Error('Plik nie zawiera danych diety.');
  }
  const summary = () => menus().length + ' ' + C.plural(menus().length, 'jadłospis', 'jadłospisy', 'jadłospisów') + ', ' +
    Object.keys(db.journal).length + ' ' + C.plural(Object.keys(db.journal).length, 'dzień', 'dni', 'dni') + ' w dzienniku, ' + Object.keys(db.weights).length + ' ' + C.plural(Object.keys(db.weights).length, 'wpis', 'wpisy', 'wpisów') + ' wagi, ' +
    (db.body || []).length + ' ' + C.plural((db.body || []).length, 'pomiar', 'pomiary', 'pomiarów') + ' składu ciała' +
    (db.products.list.length ? ', ' + db.products.list.length + ' ' + C.plural(db.products.list.length, 'produkt', 'produkty', 'produktów') : '');

  window.Diet = {
    load, save, onChange: (fn) => listeners.push(fn),
    sNum, fmtBadNum, fmtNum, dayShort, dateLong, dateDots, slotShort,
    menus, getMenu, addMenu, dupMenu, similarGroups, applyMerges, aliasOf, simKey, deleteMenu, restoreMenu, renameMenu, actText, menuInfo, status, activate, cancelPlan, currentMenu, actOn,
    planFor, firstDayInfo, setFirstDay, slotOptions, setOverride,
    jday, markMeal, addDev, removeDev, addActivity, removeActivity, updateDev, updateActivity, stats, firstJournalDay: firstEntryDay, recEntry, dayActs, bodyCount: (fromK, toK) => bodyList().filter((e) => !fromK || (e.d >= fromK && e.d <= toK)).length,
    weights, setWeight, removeWeight,
    shopDays, shopping, shopSet, shopItems, shopSelected, shopPrune, shopSource, shopToggle, shopUndo,
    BODY, bodyList, bodySave, bodyRemove, bodyRestore, bodyRows,
    balance, exportXlsx, journalRows, exportData, importData, checkData, summary,
    prodList, prodGet, prodByEan, prodUpsert, prodRemove, prodRestore, prodKcal, eanOk, addProd, updateProd, removeProd, restoreProd, prodText, fmtQty, prodRows
  };
})();
