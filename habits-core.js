/* MyLife – moduł Nawyki: dane (v53, makieta v263–v269: HabitsHome, HabitProgress, HabitEdit; design.md „20.11.2026”).
   localStorage['mylife.habits.v1'] = { version: 1, next, list: [{ id, name, color, days: [1–7] (puste = codziennie; 1 = pon.), from: 'RRRR-MM-DD', sync }],
                                      log: { 'RRRR-MM-DD': [id nawyku, …] }, qty: { 'RRRR-MM-DD': { id nawyku: [wpisy ilości] } } }.
   v72: w nawyku opcjonalnie rem: 'GG:MM' (N25, przypomnienie) oraz goal i unit (N26, cel dzienny z ilością). O realizacji dnia decyduje zawsze log.
   Nawyk z aktywności cyklicznej („Dodaj do nawyku” w Treningu, a.habit = true) nie jest kopiowany: terminy = terminy aktywności,
   wykonanie = wykonanie terminu aktywności (TrainRec). Reguła dnia: zrealizowany (wykonany) albo – dzień miniony i niewykonany – porzucony.
   Dane tylko na telefonie; szósty moduł kopii danych (decyzja właściciela z 20.11.2026). */
(function () {
  'use strict';
  const C = window.Core;
  const KEY = 'mylife.habits.v1';
  const ACT_COLOR = '#B9A2FF';
  const RC = () => window.TrainRec;
  const empty = () => ({ version: 1, next: 1, list: [], log: {}, qty: {} });
  // v72 (N26): cel i wpis – większe od zera, najwyżej 100 000, do 2 miejsc po przecinku
  const MAXQ = 100000;
  const r2 = (x) => Math.round(x * 100) / 100;
  const okQ = (v) => typeof v === 'number' && isFinite(v) && r2(v) > 0 && v <= MAXQ;
  function parseQty(t) {
    const s = String(t == null ? '' : t).replace(/\s/g, '');
    if (!/^\d+([.,]\d{1,2})?$/.test(s)) return null;
    const v = parseFloat(s.replace(',', '.'));
    return okQ(v) ? v : null;
  }
  const okRem = (t) => /^([01]\d|2[0-3]):[0-5][05]$/.test(t || '');
  // v72: pola opcjonalne nawyku zapisywane tylko wtedy, gdy są ustawione
  function extras(h, src) {
    if (okRem(src.rem)) h.rem = src.rem; else delete h.rem;
    if (okQ(src.goal)) { h.goal = r2(src.goal); h.unit = String(src.unit || '').trim().slice(0, 8); } else { delete h.goal; delete h.unit; }
    return h;
  }
  let db = load();

  function norm(o) {
    const d = empty();
    if (!o || typeof o !== 'object') return d;
    d.next = Math.max(1, +o.next || 1);
    d.list = (Array.isArray(o.list) ? o.list : []).filter((h) => h && h.id && h.name).map((h) => extras({
      id: +h.id, name: String(h.name).slice(0, 40), color: /^#[0-9A-Fa-f]{6}$/.test(h.color) ? h.color : '#C8E26B',
      days: (Array.isArray(h.days) ? h.days : []).map(Number).filter((x) => x >= 1 && x <= 7).sort(), from: /^\d{4}-\d{2}-\d{2}$/.test(h.from) ? h.from : C.todayKey(), sync: !!h.sync }, h));
    d.list.forEach((h) => { if (h.id >= d.next) d.next = h.id + 1; });
    if (o.log && typeof o.log === 'object') Object.keys(o.log).forEach((k) => { if (/^\d{4}-\d{2}-\d{2}$/.test(k) && Array.isArray(o.log[k])) { const v = o.log[k].map(Number).filter(Boolean); if (v.length) d.log[k] = v; } });
    if (o.qty && typeof o.qty === 'object') Object.keys(o.qty).forEach((k) => {
      const day = o.qty[k];
      if (!/^\d{4}-\d{2}-\d{2}$/.test(k) || !day || typeof day !== 'object') return;
      Object.keys(day).forEach((id) => { const v = Array.isArray(day[id]) ? day[id].filter(okQ).map(r2) : []; if (+id && v.length) (d.qty[k] = d.qty[k] || {})[+id] = v; });
    });
    return d;
  }
  function load() { try { return norm(JSON.parse(localStorage.getItem(KEY))); } catch (e) { return empty(); } }
  const listeners = [];   // v67: Cele odświeżają mierniki po zapisie
  function save() { try { localStorage.setItem(KEY, JSON.stringify(db)); } catch (e) { C.saveError('nawyków', e); } listeners.forEach((f) => { try { f(); } catch (e) {} }); if (window.Notif) window.Notif.changed(); }

  const dow = (k) => { const g = C.parse(k).getDay(); return g === 0 ? 7 : g; };
  const own = () => db.list;
  // Nawyki z aktywności cyklicznych (id 'a<id aktywności>')
  const linked = () => (RC() ? RC().list().filter((a) => a.habit).map((a) => ({ id: 'a' + a.id, act: a.id, a, name: a.name, color: ACT_COLOR, days: [], from: a.start })) : []);
  const all = () => own().concat(linked());
  const get = (id) => all().find((h) => String(h.id) === String(id)) || null;

  function sched(h, k) {
    if (k < h.from) return false;
    if (h.act) return RC().occ(h.a, k);
    return !h.days.length || h.days.indexOf(dow(k)) >= 0;
  }
  const isDone = (h, k) => (h.act ? !!(h.a.done && h.a.done[k]) : (db.log[k] || []).indexOf(h.id) >= 0);
  function mark(id, k, on) {
    const cur = (db.log[k] || []).filter((x) => x !== id);
    if (on) cur.push(id);
    if (cur.length) db.log[k] = cur; else delete db.log[k];
  }
  // v72 (N26): wpisy ilości
  const entries = (h, k) => ((db.qty[k] || {})[h.id] || []);
  const total = (list) => r2(list.reduce((a, v) => a + v, 0));
  function setEntries(id, k, list) {
    const day = db.qty[k] || {};
    if (list.length) day[id] = list; else delete day[id];
    if (Object.keys(day).length) db.qty[k] = day; else delete db.qty[k];
  }
  // Ilość pokazywana w dniu k: suma wpisów; dzień odhaczony bez wpisów (sprzed dodania celu) – pełny cel
  const amount = (h, k) => (entries(h, k).length ? total(entries(h, k)) : isDone(h, k) ? h.goal : 0);
  const fmtQ = (v) => String(r2(v)).replace('.', ',');
  const qtyText = (h, k) => fmtQ(amount(h, k)) + ' z ' + fmtQ(h.goal) + (h.unit ? ' ' + h.unit : '');
  function addQty(h, k, v) {
    if (!h || h.act || !h.goal || !okQ(v)) return;
    let list = entries(h, k).slice();
    if (!list.length && isDone(h, k)) list = [h.goal];   // dzień odhaczony bez wpisów pokazuje pełny cel – dopisujemy do niego
    list.push(r2(v));
    setEntries(h.id, k, list);
    if (total(list) >= h.goal) mark(h.id, k, true);
    save();
  }
  // Cofnięcie ostatniego wpisu. Dzień przestaje być zrealizowany, gdy ta zmiana zabiera osiągnięty cel albo ostatni wpis
  // (dzień zaliczony przed podniesieniem celu zostaje zaliczony).
  function undoQty(h, k) {
    if (!h || h.act || !h.goal) return;
    const list = entries(h, k).slice(); if (!list.length) return;
    const before = total(list);
    list.pop();
    setEntries(h.id, k, list);
    if (!list.length || (before >= h.goal && total(list) < h.goal)) mark(h.id, k, false);
    save();
  }
  function setDone(h, k, on) {
    if (h.act) { RC().setDone(h.act, [k], on); if (window.Notif) window.Notif.changed(); return; }
    // v72 (N26): zaznaczenie dopisuje brakującą do celu ilość (tylko dzień jeszcze niezaznaczony), odznaczenie zeruje ilość dnia
    if (!on) setEntries(h.id, k, []);
    else if (h.goal && !isDone(h, k)) { const miss = r2(h.goal - total(entries(h, k))); if (miss > 0) setEntries(h.id, k, entries(h, k).concat([miss])); }
    mark(h.id, k, on);
    save();
  }
  const toggle = (h, k) => setDone(h, k, !isDone(h, k));
  const forDay = (k) => all().filter((h) => sched(h, k));
  // Nawyki własne z „Synchronizuj podzadania w planie dnia” zaplanowane na dzień k (zadanie „Nawyki” w Planie dnia)
  const syncFor = (k) => own().filter((h) => h.sync && sched(h, k));

  // Seria: kolejne zaplanowane dni zakończone wykonaniem, wstecz od dziś (dzisiejszy niewykonany jeszcze nie przerywa).
  function streak(h) {
    const T = C.todayKey();
    let k = T, n = 0;
    if (sched(h, k) && !isDone(h, k)) k = C.addDays(k, -1);
    for (let i = 0; i < 4000 && k >= h.from; i++) {
      if (sched(h, k)) { if (isDone(h, k)) n++; else break; }
      k = C.addDays(k, -1);
    }
    return n;
  }
  function best(h) {
    const T = C.todayKey();
    let k = h.from, run = 0, b = 0;
    for (let i = 0; i < 4000 && k <= T; i++) {
      if (sched(h, k)) { if (isDone(h, k)) { run++; if (run > b) b = run; } else if (k < T) run = 0; }
      k = C.addDays(k, 1);
    }
    return b;
  }
  const SHORT = ['', 'Pn', 'Wt', 'Śr', 'Cz', 'Pt', 'Sb', 'Nd'];   // v61 (NW2): „Sb”
  function daysLabel(h) {
    if (h.act) return 'Trening · ' + RC().repText(h.a).replace(/^./, (c) => c.toLowerCase());
    if (!h.days.length) return 'Codziennie';
    return h.days.map((x) => SHORT[x]).join(', ');
  }
  // Zaplanowane i zrealizowane dni w zakresie [a, b]. v61 (NW1): dzisiejszy niewykonany liczy się do zaplanowanych
  // (obniża wynik), ale nie jest porzucony – dlatego zrealizowane + porzucone może być mniej niż zaplanowane.
  function range(a, b, list) {
    const T = C.todayKey();
    let s = 0, d = 0, m = 0;
    for (let k = a; k <= b; k = C.addDays(k, 1)) (list || all()).forEach((h) => { if (sched(h, k)) { s++; if (isDone(h, k)) d++; else if (k < T) m++; } });
    return { planned: s, done: d, missed: m };
  }
  // Statystyki miesiąca 'RRRR-MM' (Podsumowanie miesiąca, v53): od 1. dnia do końca miesiąca albo do dziś.
  function month(m) {
    const T = C.todayKey(), first = m + '-01', y = +m.slice(0, 4), mo = +m.slice(5, 7);
    const last = m + '-' + C.pad(new Date(y, mo, 0).getDate()), end = last < T ? last : T;
    if (first > T) return { planned: 0, done: 0, missed: 0 };
    return range(first, end);
  }

  // v61 (NW3, 4A): nawyk „codzienny” – opcja Codziennie, wszystkie 7 dni albo aktywność powtarzana każdego dnia.
  // Pozostałe (wybrane dni, inny rytm aktywności) liczą się w „terminach”.
  function isDaily(h) {
    if (h.act) {
      const r = h.a.rep || {};
      if (r.type === 'daily') return true;
      if (r.type !== 'custom' || Math.max(1, r.n || 1) !== 1) return false;
      return r.unit === 'day' || (r.unit === 'week' && (r.days || []).length === 7);
    }
    return !h.days.length || h.days.length === 7;
  }
  // Wszystkie terminy nawyku od początku do dziś (włącznie)
  function occs(h) { const T = C.todayKey(), o = []; for (let x = h.from, i = 0; x <= T && i < 4000; x = C.addDays(x, 1), i++) if (sched(h, x)) o.push(x); return o; }

  // v54 (makieta v273, pkt 13) / v61: statystyki nawyku w okresie 'w' | 'm' | 'a' (Postępy nawyków).
  // v61 (NW3): okres 7 / 30 = ostatnie 7 / 30 terminów nawyku (kwadraty, procent, liczniki, najdłuższa seria).
  // v61 (NW1): dzisiejszy niewykonany liczy się do zaplanowanych, nie jest porzucony i nie przerywa serii.
  // cal – te same liczby dla ostatnich 7 / 30 dni kalendarzowych (karta ogólna, decyzja 1B).
  function stat(h, per) {
    const T = C.todayKey(), all = occs(h);
    const win = per === 'w' ? all.slice(-7) : per === 'm' ? all.slice(-30) : all;
    const lo = per === 'w' ? C.addDays(T, -6) : per === 'm' ? C.addDays(T, -29) : h.from;
    const count = (L) => { let planned = 0, done = 0, missed = 0; L.forEach((x) => { planned++; if (isDone(h, x)) done++; else if (x < T) missed++; }); return { planned, done, missed }; };
    const c = count(win), cal = count(all.filter((x) => x >= lo));
    let run = 0, best = 0, streak = 0, started = false;
    win.forEach((x) => { if (isDone(h, x)) { run++; if (run > best) best = run; } else if (x < T) run = 0; });
    for (let i = all.length - 1; i >= 0; i--) { const x = all[i]; if (isDone(h, x)) { streak++; started = true; } else if (x === T && !started) continue; else break; }
    const dots = per === 'a' ? [] : win.map((x) => ({ k: x, st: isDone(h, x) ? 'ok' : x < T ? 'miss' : 'today' }));
    return { planned: c.planned, done: c.done, missed: c.missed, streak, best, dots, daily: isDaily(h), cal };
  }
  // v61 (NW6, 2A): realizacja dla Celów – te same 30 terminów co w Postępach, bez dzisiejszego niezaznaczonego (wtedy liczy się 29).
  function goalPct(h) {
    const T = C.todayKey(), win = occs(h).slice(-30).filter((x) => x < T || isDone(h, x));
    return win.length ? Math.round(100 * win.filter((x) => isDone(h, x)).length / win.length) : 0;
  }
  // Podpis okresu 30 w Celach (Y): „30 dni” dla codziennych, „30 terminów” dla pozostałych
  const per30 = (h) => '30 ' + (isDaily(h) ? 'dni' : 'terminów');
  const nameTaken = (name, exceptId) => own().some((h) => h.id !== exceptId && h.name.toLowerCase() === name.trim().toLowerCase());
  function upsert(e) {
    const name = String(e.name).trim().slice(0, 40), days = (e.days || []).map(Number).filter((x) => x >= 1 && x <= 7).sort();
    if (e.id) {
      const h = db.list.find((x) => x.id === +e.id); if (!h) return null;
      Object.assign(h, { name, color: e.color, days, sync: !!e.sync });
      extras(h, Object.assign({ rem: h.rem, goal: h.goal, unit: h.unit }, e));
      // v72 (N26): po zmianie celu minione dni bez zmian; dziś zalicza się, gdy suma sięga nowego celu
      const T = C.todayKey();
      if (h.goal && sched(h, T) && entries(h, T).length && total(entries(h, T)) >= h.goal) mark(h.id, T, true);
      save(); return h;
    }
    const h = extras({ id: db.next++, name, color: e.color, days, from: C.todayKey(), sync: !!e.sync }, e);
    db.list.push(h); save(); return h;
  }
  // Usunięcie nawyku własnego – zwraca dane do „Cofnij” (miejsce na liście i dni wykonania).
  function remove(id) {
    const idx = db.list.findIndex((x) => x.id === +id); if (idx < 0) return null;
    const h = db.list[idx], dates = [];
    Object.keys(db.log).forEach((k) => { if (db.log[k].indexOf(h.id) >= 0) { dates.push(k); db.log[k] = db.log[k].filter((x) => x !== h.id); if (!db.log[k].length) delete db.log[k]; } });
    const qty = {};
    Object.keys(db.qty).forEach((k) => { if (db.qty[k][h.id]) { qty[k] = db.qty[k][h.id]; setEntries(h.id, k, []); } });
    db.list.splice(idx, 1); save();
    return { h: JSON.parse(JSON.stringify(h)), idx, dates, qty };
  }
  function restore(u) {
    if (!u || !u.h || db.list.some((x) => x.id === u.h.id)) return false;
    if (nameTaken(u.h.name)) return false;   // v76 (D2): nazwa zajęta przez inny nawyk własny – bez przywracania
    db.list.splice(Math.min(u.idx, db.list.length), 0, u.h);
    u.dates.forEach((k) => { db.log[k] = (db.log[k] || []).concat([u.h.id]); });
    Object.keys(u.qty || {}).forEach((k) => setEntries(u.h.id, k, u.qty[k]));
    if (u.h.id >= db.next) db.next = u.h.id + 1;
    save();
    return true;
  }
  // Nawyk z aktywności: „usunięcie” tylko wyłącza przełącznik „Dodaj do nawyku” (aktywność i historia zostają).
  const unlink = (actId) => { RC().setHabit(actId, false); if (window.Notif) window.Notif.changed(); };
  const relink = (actId) => { RC().setHabit(actId, true); if (window.Notif) window.Notif.changed(); };

  // Kopia danych (szósty moduł)
  const exportData = () => JSON.parse(JSON.stringify(db));
  function importData(o) { db = norm(o); save(); }
  function checkData(o) {   // v88 (Platforma 12): minimalna struktura – obiekt z tablicą `list`; `log` i `qty` (jeśli są) to obiekty
    const isObj = (x) => x && typeof x === 'object' && !Array.isArray(x);
    if (!isObj(o) || !Array.isArray(o.list) || (o.log != null && !isObj(o.log)) || (o.qty != null && !isObj(o.qty))) throw new Error('Plik nie zawiera danych nawyków.');
    norm(JSON.parse(JSON.stringify(o)));
  }   // v76 (D1): sprawdzenie bez zapisu
  function summary(o) { const d = norm(o); return d.list.length + ' ' + C.plural(d.list.length, 'nawyk', 'nawyki', 'nawyków'); }
  function wipe() { db = empty(); save(); }

  window.Habits = { onChange: (f) => listeners.push(f), KEY, ACT_COLOR, all, own, linked, get, sched, isDone, setDone, toggle, forDay, syncFor, streak, best, daysLabel, range, month,
    parseQty, fmtQ, qtyText, amount, entries, addQty, undoQty, stat, isDaily, goalPct, per30, nameTaken, upsert, remove, restore, unlink, relink, exportData, importData, checkData, summary, wipe, dow, reload() { db = load(); } };
})();
