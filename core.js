/* MyLife – rdzeń: daty, powtarzanie, kolejność, zapis lokalny.
   Wszystkie dane zostają w pamięci przeglądarki na telefonie (localStorage). */
(function () {
  'use strict';

  // ---------- Daty ----------
  const DAY_SHORT = ['ND', 'PN', 'WT', 'ŚR', 'CZ', 'PT', 'SB'];
  const DAY_NAME = ['Niedziela', 'Poniedziałek', 'Wtorek', 'Środa', 'Czwartek', 'Piątek', 'Sobota'];
  const DAY_ABBR = ['niedz.', 'pon.', 'wt.', 'śr.', 'czw.', 'pt.', 'sob.'];
  const DAY_PLURAL = ['w niedziele', 'w poniedziałki', 'we wtorki', 'w środy', 'w czwartki', 'w piątki', 'w soboty'];
  const MONTH_GEN = ['stycznia', 'lutego', 'marca', 'kwietnia', 'maja', 'czerwca', 'lipca', 'sierpnia', 'września', 'października', 'listopada', 'grudnia'];
  const MONTH_NOM = ['Styczeń', 'Luty', 'Marzec', 'Kwiecień', 'Maj', 'Czerwiec', 'Lipiec', 'Sierpień', 'Wrzesień', 'Październik', 'Listopad', 'Grudzień'];
  const MONTH_SHORT = ['sty', 'lut', 'mar', 'kwi', 'maj', 'cze', 'lip', 'sie', 'wrz', 'paź', 'lis', 'gru'];

  const pad = (n) => String(n).padStart(2, '0');
  const key = (d) => d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
  const parse = (k) => { const [y, m, d] = k.split('-').map(Number); return new Date(y, m - 1, d); };
  const todayKey = () => key(new Date());
  const addDays = (k, n) => { const d = parse(k); d.setDate(d.getDate() + n); return key(d); };
  const dayNum = (k) => { const [y, m, d] = k.split('-').map(Number); return Math.round(Date.UTC(y, m - 1, d) / 86400000); };
  const diffDays = (a, b) => dayNum(b) - dayNum(a);
  const dow = (k) => parse(k).getDay();
  const mondayOf = (k) => addDays(k, -((dow(k) + 6) % 7));
  const daysInMonth = (y, m0) => new Date(y, m0 + 1, 0).getDate();
  function isoWeek(k) {
    const d = parse(k);
    const t = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()));
    const day = t.getUTCDay() || 7;
    t.setUTCDate(t.getUTCDate() + 4 - day);
    const y0 = new Date(Date.UTC(t.getUTCFullYear(), 0, 1));
    return { week: Math.ceil(((t - y0) / 86400000 + 1) / 7), year: t.getUTCFullYear() };
  }
  function plural(n, one, few, many) {
    const m10 = n % 10, m100 = n % 100;
    if (n === 1) return one;
    if (m10 >= 2 && m10 <= 4 && !(m100 >= 12 && m100 <= 14)) return few;
    return many;
  }
  const plN = (n, one, few, many) => n + ' ' + plural(n, one, few, many);
  const tasksWord = (n) => n + ' ' + plural(n, 'zadanie', 'zadania', 'zadań');

  // ---------- Model zadania ----------
  function newId() {
    return 't' + Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
  }
  function blankTask(dateK) {
    return {
      id: null,
      title: '',
      note: '',
      date: dateK || todayKey(),
      time: '',   // v35: opcjonalna godzina 'GG:MM' (makieta 11.11)
      repeat: { type: 'none', interval: 1, unit: 'week', weekdays: [], endMode: 'never', endDate: null, count: 10 },
      done: {},
      skip: {},
      subs: [],
      subDone: {}
    };
  }

  // ---------- Silnik powtórzeń ----------
  function matchesPattern(t, k) {
    const r = t.repeat || { type: 'none' };
    const start = t.date;
    if (k < start) return false;
    const n = Math.max(1, r.interval || 1);
    switch (r.type) {
      case 'none': return k === start;
      case 'daily': return true;
      case 'weekly': return dow(k) === dow(start);
      case 'monthly': return monthlyMatch(start, k, 1);
      case 'custom':
        if (r.unit === 'day') return diffDays(start, k) % n === 0;
        if (r.unit === 'month') return monthlyMatch(start, k, n);
        {
          const days = r.weekdays && r.weekdays.length ? r.weekdays : [dow(start)];
          if (days.indexOf(dow(k)) < 0) return false;
          const weeks = diffDays(mondayOf(start), mondayOf(k)) / 7;
          return weeks % n === 0;
        }
      default: return k === start;
    }
  }
  function monthlyMatch(start, k, n) {
    const s = parse(start), d = parse(k);
    const months = (d.getFullYear() - s.getFullYear()) * 12 + (d.getMonth() - s.getMonth());
    if (months < 0 || months % n !== 0) return false;
    const want = Math.min(s.getDate(), daysInMonth(d.getFullYear(), d.getMonth()));
    return d.getDate() === want;
  }
  const countCache = new Map();
  function countSet(t) {
    const sig = t.id + '|' + JSON.stringify(t.repeat) + '|' + t.date;
    if (countCache.has(sig)) return countCache.get(sig);
    const set = new Set();
    let k = t.date;
    const max = Math.max(1, t.repeat.count || 1);
    for (let i = 0; i < 366 * 30 && set.size < max; i++) {
      if (matchesPattern(t, k)) set.add(k);
      k = addDays(k, 1);
    }
    countCache.set(sig, set);
    return set;
  }
  function occursOn(t, k) {
    if (t.skip && t.skip[k]) return false;
    if (!matchesPattern(t, k)) return false;
    const r = t.repeat || {};
    if (r.type === 'none') return true;
    if (r.endMode === 'date' && r.endDate && k > r.endDate) return false;
    if (r.endMode === 'count') return countSet(t).has(k);
    return true;
  }
  const isRecurring = (t) => t.repeat && t.repeat.type !== 'none';

  function repeatLabel(t) {
    const r = t.repeat || {};
    const s = parse(t.date);
    switch (r.type) {
      case 'none': return '';
      case 'daily': return 'Codziennie';
      case 'weekly': return 'Co tydzień, ' + DAY_ABBR[s.getDay()];
      case 'monthly': return 'Co miesiąc, ' + s.getDate() + '.';
      case 'custom': return customShort(r, t.date);
    }
    return '';
  }
  function customShort(r, start) {
    const n = Math.max(1, r.interval || 1);
    if (r.unit === 'day') return n === 1 ? 'Codziennie' : 'Co ' + n + ' dni';
    if (r.unit === 'month') return (n === 1 ? 'Co miesiąc, ' : 'Co ' + n + ' mies., ') + parse(start).getDate() + '.';
    const days = (r.weekdays && r.weekdays.length ? r.weekdays : [dow(start)]).slice().sort((a, b) => ((a + 6) % 7) - ((b + 6) % 7));
    const names = days.map((d) => DAY_SHORT[d].charAt(0) + DAY_SHORT[d].slice(1).toLowerCase()).join(', ');
    return (n === 1 ? 'Co tydzień: ' : 'Co ' + n + ' tyg.: ') + names;
  }
  function repeatSummary(t) {
    const r = t.repeat || {};
    const s = parse(t.date);
    let out;
    switch (r.type) {
      case 'none': return 'Zadanie jednorazowe';
      case 'daily': out = 'Powtarza się codziennie'; break;
      case 'weekly': out = 'Powtarza się co tydzień ' + DAY_PLURAL[s.getDay()]; break;
      case 'monthly': out = 'Powtarza się co miesiąc, ' + s.getDate() + '. dnia'; break;
      default: out = customShort(r, t.date);
    }
    if (r.endMode === 'date' && r.endDate) out += ' · do ' + longDate(r.endDate);
    if (r.endMode === 'count') out += ' · ' + r.count + ' ' + plural(r.count, 'powtórzenie', 'powtórzenia', 'powtórzeń');
    return out;
  }
  // v22: wszystkie daty jako DD.MM.RRRR (makieta 01.11).
  function dmy(k) { const a = String(k).split('-'); return a[2] + '.' + a[1] + '.' + a[0]; }
  function longDate(k) { return dmy(k); }

  // ---------- Zapis ----------
  // Klucz zostaje „mylive.v1”, żeby zachować dane z wcześniejszych wersji (MyLive v1–v3).
  const STORE_KEY = 'mylive.v1';
  let db = { version: 3, tasks: [], order: {} };
  // Migracja: v4 usunęła godziny i przypomnienia (dawna godzina została jako legacyTime – tylko sortowanie).
  // v35 (makieta 11.11): godzina wraca jako opcjonalne pole `time`; dane w wersji < 3 nie mają już godzin z v1–v3.
  function migrate(d) {
    if (!d.order || typeof d.order !== 'object') d.order = {};
    const old = !(d.version >= 3);
    d.tasks.forEach((t) => {
      if (old) { if (t.time && !t.legacyTime) t.legacyTime = t.time; delete t.time; }
      delete t.reminder;
      if (typeof t.time !== 'string' || !/^([01]\d|2[0-3]):[0-5]\d$/.test(t.time)) t.time = '';
    });
    d.version = 3;
    return d;
  }
  const listeners = [];
  function load() {
    try {
      const raw = localStorage.getItem(STORE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (parsed && Array.isArray(parsed.tasks)) db = migrate(parsed);
      }
    } catch (e) { console.warn('Nie udało się wczytać danych', e); }
    try { if (navigator.storage && navigator.storage.persist) navigator.storage.persist(); } catch (e) {}
    return db;
  }
  // Błąd zapisu na telefonie (v81): jedno brzmienie dla wszystkich modułów, okno najwyżej raz na 5 s.
  let errAt = -Infinity;
  function saveError(what, e) {
    if (Date.now() - errAt < 5000) return;
    errAt = Date.now();
    alert('Nie udało się zapisać danych ' + what + '. Ostatnia zmiana mogła zostać utracona. Zrób kopię danych w Ustawieniach i zwolnij miejsce w telefonie. (' + ((e && e.message) || e) + ')');
    errAt = Date.now();   // okno wstrzymuje skrypt – odstęp liczy się od jego zamknięcia
  }
  let dry = false;
  function save() {
    if (dry) return;
    try { localStorage.setItem(STORE_KEY, JSON.stringify(db)); }
    catch (e) { saveError('planu dnia', e); }
    countCache.clear();
    listeners.forEach((fn) => { try { fn(); } catch (e) { console.warn('Błąd odświeżania widoku', e); } });
  }
  const onChange = (fn) => listeners.push(fn);
  // v65 (RZ4): próbne wykonanie operacji – zwraca zadania, jakie byłyby po niej, i przywraca stan sprzed (nic nie zapisuje).
  function trial(fn) {
    const before = JSON.stringify(db); dry = true;
    try { fn(); return JSON.parse(JSON.stringify(db.tasks)); }
    finally { db = JSON.parse(before); dry = false; countCache.clear(); }
  }
  const all = () => db.tasks;
  const get = (id) => db.tasks.find((t) => t.id === id) || null;
  function upsert(t) {
    const copy = JSON.parse(JSON.stringify(t));
    if (!copy.id) { copy.id = newId(); copy.created = Date.now(); db.tasks.push(copy); }
    else {
      const i = db.tasks.findIndex((x) => x.id === copy.id);
      if (i >= 0) db.tasks[i] = copy; else db.tasks.push(copy);
    }
    copy.updated = Date.now();
    // v66 (N3): po przywróceniu powtarzania zachowane podzadania znów podlegają tylko regułom „on” / „from”
    if (isRecurring(copy)) (copy.subs || []).forEach((x) => { delete x.off; });
    save();
    return copy;
  }
  // v64 (PL1): usuwanie i przekładanie zwracają funkcję „Cofnij”, która odwraca tylko tę jedną operację.
  function remove(id) {
    const at = db.tasks.findIndex((x) => x.id === id), task = db.tasks[at];
    const places = Object.keys(db.order).filter((k) => db.order[k].indexOf(id) >= 0).map((k) => ({ k, i: db.order[k].indexOf(id) }));
    db.tasks = db.tasks.filter((t) => t.id !== id);
    Object.keys(db.order).forEach((k) => { db.order[k] = db.order[k].filter((x) => x !== id); if (!db.order[k].length) delete db.order[k]; });
    save();
    return () => {
      if (!task || get(id)) return;
      db.tasks.splice(Math.min(at, db.tasks.length), 0, task);
      places.forEach((p) => { const o = db.order[p.k] = db.order[p.k] || []; if (o.indexOf(id) < 0) o.splice(Math.min(p.i, o.length), 0, id); });
      save();
    };
  }
  function snapshot() { return JSON.parse(JSON.stringify(db)); }
  // v64 (PL5): pole wyboru zadania odhacza albo odznacza także wszystkie podzadania (widoczne w tym terminie).
  function toggleDone(id, k) {
    const t = get(id); if (!t) return;
    t.done = t.done || {}; t.subDone = t.subDone || {};
    // v67 (N5): odhaczenia zachowanych, niewidocznych podzadań („off” w zadaniu jednorazowym) zostają przy swoim dniu
    const kept = isRecurring(t) ? [] : (t.subs || []).filter((x) => x.off).map((x) => x.id);
    const stay = pick(t.subDone[k], kept, true), any = Object.keys(stay).length;
    if (t.done[k]) { delete t.done[k]; if (any) t.subDone[k] = stay; else delete t.subDone[k]; }
    else {
      t.done[k] = true;
      const vis = subsFor(t, k);
      if (vis.length) { const m = t.subDone[k] = Object.assign({}, stay); vis.forEach((x) => { m[x.id] = true; }); }
    }
    save();
  }
  function skipOccurrence(id, k) {
    const t = get(id); if (!t) return;
    if (!isRecurring(t)) return remove(id);
    t.skip = t.skip || {}; t.skip[k] = true; t.updated = Date.now(); save();
    return () => { const x = get(id); if (!x || !x.skip) return; delete x.skip[k]; x.updated = Date.now(); save(); };
  }

  // v64: „bieżący” termin przy zmianach w cyklu – otwarty, a gdy jest miniony: dziś. Wcześniejsze terminy zostają bez zmian.
  const fromDay = (k) => (k && k > todayKey() ? k : todayKey());
  // Ostatni termin cyklu przed dniem k (od dnia „od”); null – nie ma żadnego.
  function lastTermBefore(t, k, od) {
    let last = null;
    for (let d = od && od > t.date ? od : t.date; d < k; d = addDays(d, 1)) if (occursOn(t, d)) last = d;
    return last;
  }
  // „Usuń zadanie → Cały cykl”: cykl kończy się przed bieżącym terminem; gdy wcześniejszych nie ma, zadanie znika.
  function endCycle(id, k) {
    const t = get(id); if (!t) return null;
    const last = isRecurring(t) ? lastTermBefore(t, fromDay(k)) : null;
    if (!last) return remove(id);
    const prev = JSON.stringify(t.repeat);
    t.repeat = Object.assign({}, t.repeat, { endMode: 'date', endDate: last }); t.updated = Date.now(); save();
    return () => { const x = get(id); if (!x) return; x.repeat = JSON.parse(prev); x.updated = Date.now(); save(); };
  }

  // v63 (NW9): w zadaniu jednorazowym odhaczenia podzadań idą za terminem – tak samo przy „Przełóż” i przy zmianie daty w „Edytuj zadanie”.
  // Odhaczenie całego zadania ze starego dnia nie przechodzi.
  // v64: zadanie ze wszystkimi widocznymi podzadaniami odhaczonymi jest wykonane – także po przełożeniu i zmianie daty.
  function doneIfAllTicked(t, k) {
    const v = subsFor(t, k);
    if (v.length && v.every((x) => x.done)) { t.done = t.done || {}; t.done[k] = true; }
  }
  const plainSub = (x) => ({ id: x.id, title: x.title });
  // v66 (N3): podzadanie z innego terminu cyklu („on”) albo od późniejszego dnia („from”) – nie usunięte przez użytkownika.
  const otherTerm = (x, k) => !!(x.off || (x.on && x.on !== k) || (x.from && k < x.from));
  const pick = (m, ids, keep) => Object.keys(m || {}).reduce((o, id) => { if ((ids.indexOf(id) >= 0) === keep) o[id] = m[id]; return o; }, {});
  function carrySubDone(t, fromK, toK) {
    if (fromK === toK) return;
    // v64: zadanie, które było cykliczne, zabiera na nowy dzień tylko podzadania widoczne w starym (PL2)
    // v66 (N3): podzadania z innych terminów zostają w danych, ukryte („off”) aż do przywrócenia powtarzania
    if ((t.subHide && t.subHide[fromK]) || (t.subs || []).some((x) => x.on || x.from || x.to)) {
      const vis = subsFor(t, fromK).map((x) => x.id);
      t.subs = t.subs.reduce((list, x) => {
        if (vis.indexOf(x.id) >= 0) list.push(plainSub(x));
        else if (otherTerm(x, fromK)) list.push(Object.assign({}, x, { off: true }));
        return list;
      }, []);
      if (t.subHide) delete t.subHide[fromK];
    }
    if (!t.subDone || !t.subDone[fromK]) return;
    // v66 (N3): odhaczenia ukrytych podzadań zostają przy swoich dniach
    const kept = (t.subs || []).filter((x) => x.off).map((x) => x.id);
    const moving = pick(t.subDone[fromK], kept, false), staying = pick(t.subDone[fromK], kept, true);
    if (!Object.keys(moving).length) return;
    t.subDone[toK] = Object.assign(pick(t.subDone[toK], kept, true), moving);
    if (Object.keys(staying).length) t.subDone[fromK] = staying; else delete t.subDone[fromK];
    if (t.done) delete t.done[fromK];
    doneIfAllTicked(t, toK);
  }

  // Przełożenie terminu: zadanie jednorazowe zmienia datę, w cyklicznym
  // pomijamy ten jeden termin i tworzymy jednorazową kopię na nowy dzień.
  function moveOccurrence(id, fromK, toK) {
    const t = get(id); if (!t) return null;
    if (!isRecurring(t)) {
      t.date = toK; t.updated = Date.now();
      if (t.done) delete t.done[fromK];
      carrySubDone(t, fromK, toK);
      save();
      return t;
    }
    t.skip = t.skip || {}; t.skip[fromK] = true; t.updated = Date.now();
    const copy = JSON.parse(JSON.stringify(t));
    copy.id = newId(); copy.created = Date.now(); copy.updated = Date.now(); copy.date = toK;
    delete copy.legacyTime; delete copy.g;   // v35: kopia to nowe zadanie – bez powiązania z wydarzeniem Google
    copy.repeat = { type: 'none', interval: 1, unit: 'week', weekdays: [], endMode: 'never', endDate: null, count: 10 };
    copy.done = {}; copy.skip = {}; copy.movedFrom = { id: t.id, k: fromK };
    copy.subDone = {};   // v13: kopia ma własną listę podzadań; postęp z przełożonego terminu idzie razem z nią
    if (t.subDone && t.subDone[fromK]) copy.subDone[toK] = JSON.parse(JSON.stringify(t.subDone[fromK]));
    // v64: kopia dostaje podzadania widoczne w przełożonym terminie (bez usuniętych „Tylko z tego dnia”, PL2)
    copy.subs = subsFor(t, fromK).map(plainSub);
    delete copy.subHide;
    doneIfAllTicked(copy, toK);
    db.tasks.push(copy);
    save();
    return copy;
  }
  // v64 (PL1): przełożenie razem z funkcją „Cofnij” (tylko to przełożenie).
  function moveUndoable(id, fromK, toK) {
    const t = get(id); if (!t) return null;
    const rec = isRecurring(t), date = t.date, kept = [], subsBefore = JSON.stringify(t.subs || []);
    ['done', 'subDone', 'subHide'].forEach((f) => [fromK, toK].forEach((k) => {
      kept.push({ f, k, v: t[f] && t[f][k] !== undefined ? JSON.stringify(t[f][k]) : null });
    }));
    const task = moveOccurrence(id, fromK, toK);
    const subsAfter = JSON.stringify(t.subs || []);
    const undo = () => {
      const x = get(id); if (!x) return;
      if (rec) { if (get(task.id)) remove(task.id); if (x.skip) delete x.skip[fromK]; }
      else {
        x.date = date;
        if (subsBefore !== subsAfter && JSON.stringify(x.subs || []) === subsAfter) x.subs = JSON.parse(subsBefore);
        kept.forEach((p) => { if (p.v !== null) { x[p.f] = x[p.f] || {}; x[p.f][p.k] = JSON.parse(p.v); } else if (x[p.f]) delete x[p.f][p.k]; });
      }
      x.updated = Date.now(); save();
    };
    return { task, undo };
  }

  // Lista zadań dnia: kolejność ustawiona uchwytem (db.order[k]); zadania spoza niej
  // dalej wg dawnej godziny i daty utworzenia. Ukończone zawsze na końcu.
  // v35: zadania z Kalendarza Google (t.g.src === 'g') są ukryte, gdy kalendarz jest rozłączony (makieta 11.11).
  let calHidden = false;
  const setCalHidden = (v) => { calHidden = !!v; };
  const visible = (t) => !(calHidden && t.g && t.g.src === 'g');
  function forDay(k) {
    const ord = db.order[k] || [];
    const pos = (t) => { const i = ord.indexOf(t.id); return i < 0 ? Infinity : i; };
    const list = db.tasks
      .filter((t) => visible(t) && occursOn(t, k))
      .map((t) => ({ task: t, k, done: !!(t.done && t.done[k]) }))
      .sort((a, b) => {
        const pa = pos(a.task), pb = pos(b.task);
        if (pa !== pb) return pa - pb;
        const ta = a.task.time || a.task.legacyTime || '~', tb = b.task.time || b.task.legacyTime || '~';
        if (ta !== tb) return ta < tb ? -1 : 1;
        return (a.task.created || 0) - (b.task.created || 0);
      });
    return list.filter((x) => !x.done).concat(list.filter((x) => x.done));
  }
  function setDayOrder(k, ids) { db.order[k] = ids.slice(); save(); }
  const dayOrder = (k) => (db.order[k] || []).slice();   // v50: kolejność dnia (także aktywności „a:<id>”)

  // ---------- Podzadania (v13) ----------
  // Lista podzadań należy do zadania (wspólna dla wszystkich terminów cyklu): t.subs = [{ id, title }].
  // Odhaczenie liczone osobno dla każdego terminu (decyzja właściciela): t.subDone = { 'RRRR-MM-DD': { idPodzadania: true } }.
  // Odhaczenie ostatniego podzadania oznacza zadanie jako wykonane w tym terminie; odznaczenie podzadania cofa to.
  const newSubId = () => 's' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
  // v34 (makieta 10.11.2026): podzadanie zadania cyklicznego usunięte z jednego dnia – t.subHide = { 'RRRR-MM-DD': [id] };
  // ukryte nie są pokazywane w Dniu, Tygodniu i Miesiącu tego dnia (all = true – pełna lista, np. Edytuj zadanie).
  function subsFor(t, k, all) {
    const dn = (t && t.subDone && t.subDone[k]) || {}, hid = (!all && t && t.subHide && t.subHide[k]) || [];
    // v64: podzadanie cyklu może być tylko z jednego dnia (on), od dnia (from) albo do dnia bez niego (to)
    // v66 (N3): „off” – zachowane z innego terminu; w zadaniu jednorazowym niewidoczne niezależnie od daty
    const live = (x) => all || (hid.indexOf(x.id) < 0 && (!x.off || isRecurring(t)) && (!x.on || x.on === k) && (!x.from || k >= x.from) && (!x.to || k < x.to));
    return ((t && t.subs) || []).filter(live).map((x) => ({ id: x.id, title: x.title, done: !!dn[x.id] }));
  }
  // v64 (PL1): stan „wykonane” po cofnięciu usunięcia podzadania. before / after – przed i po usunięciu;
  // gdy od usunięcia zmienił się, zostaje nowy, chyba że wracające podzadanie jest nieodhaczone.
  function undoSubDone(t, k, before, after, ticked) {
    t.done = t.done || {};
    const now = !!t.done[k];
    if (now === after ? before : ticked ? now : now && before) t.done[k] = true; else delete t.done[k];
  }
  function hideSub(id, k, sid) {
    const t = get(id); if (!t) return;
    const before = !!(t.done && t.done[k]), ticked = !!(t.subDone && t.subDone[k] && t.subDone[k][sid]);
    t.subHide = t.subHide || {}; const h = t.subHide[k] = t.subHide[k] || [];
    if (h.indexOf(sid) < 0) h.push(sid);
    if (t.subDone && t.subDone[k]) { delete t.subDone[k][sid]; if (!Object.keys(t.subDone[k]).length) delete t.subDone[k]; }
    // po ukryciu: gdy wszystkie pozostałe są odhaczone albo nie zostało żadne, zadanie jest wykonane w tym terminie (v64)
    t.done = t.done || {};
    if (subsFor(t, k).every((x) => x.done)) t.done[k] = true;
    const after = !!t.done[k];
    save();
    return () => {
      const x = get(id); if (!x || !x.subHide || !x.subHide[k]) return;
      x.subHide[k] = x.subHide[k].filter((s) => s !== sid); if (!x.subHide[k].length) delete x.subHide[k];
      if (ticked) { x.subDone = x.subDone || {}; (x.subDone[k] = x.subDone[k] || {})[sid] = true; }
      undoSubDone(x, k, before, after, ticked);
      save();
    };
  }
  // v34: kolejność po identyfikatorach widocznych podzadań – ukryte zostają na swoich miejscach.
  function reorderSubs(id, visIds) {
    const t = get(id); if (!t || !t.subs) return false;
    const pos = [], byId = {};
    t.subs.forEach((x, i) => { byId[x.id] = x; if (visIds.indexOf(x.id) >= 0) pos.push(i); });
    if (pos.length !== visIds.length) return false;
    const a = t.subs.slice(); pos.forEach((p, i) => { a[p] = byId[visIds[i]]; }); t.subs = a; save(); return true;
  }
  function subCount(t, k) { const l = subsFor(t, k); return { done: l.filter((x) => x.done).length, total: l.length }; }
  function applySubToggle(t, k, sid) {
    t.subDone = t.subDone || {};
    const m = t.subDone[k] = t.subDone[k] || {};
    const on = !m[sid];
    if (on) m[sid] = true; else delete m[sid];
    if (!Object.keys(m).length) delete t.subDone[k];
    t.done = t.done || {};
    const vis = subsFor(t, k), all = vis.length > 0 && vis.every((x) => m[x.id]);   // v34: bez podzadań ukrytych w tym dniu
    if (on && all) t.done[k] = true;
    else if (!on) delete t.done[k];
  }
  function toggleSub(id, k, sid) { const t = get(id); if (!t) return; applySubToggle(t, k, sid); save(); }
  // v64: w cyklu scope = 'day' (tylko termin k) albo 'from' (od bieżącego terminu). Do niewykonanych wracają tylko
  // terminy, które dostały nowe podzadanie.
  function addSub(id, title, scope, k) {
    const t = get(id); if (!t) return null;
    const s = { id: newSubId(), title: String(title).trim().slice(0, 60) };
    if (!s.title) return null;
    if (isRecurring(t) && scope === 'day') s.on = k;
    if (isRecurring(t) && scope === 'from') s.from = fromDay(k);
    t.subs = (t.subs || []).concat([s]);
    t.done = t.done || {};
    Object.keys(t.done).forEach((d) => { if (s.on ? d === s.on : s.from ? d >= s.from : true) delete t.done[d]; });
    save(); return s;
  }
  function stripSub(t, sid) {
    t.subs = (t.subs || []).filter((x) => x.id !== sid);
    Object.keys(t.subDone || {}).forEach((k) => { delete t.subDone[k][sid]; if (!Object.keys(t.subDone[k]).length) delete t.subDone[k]; });
  }
  // Usunięcie podzadania: w jednorazowym (i dodanego tylko do jednego terminu) – w całości; w cyklu („Z całego cyklu”) –
  // od bieżącego terminu do końca, wcześniejsze je zachowują. v64: termin, w którym po usunięciu wszystko jest odhaczone,
  // jest wykonany; gdy nie zostaje żadne podzadanie – tylko termin, z którego usunięto (k; w jednorazowym jego data).
  function removeSub(id, sid, k) {
    const t = get(id); if (!t) return null;
    const i = (t.subs || []).findIndex((x) => x.id === sid); if (i < 0) return null;
    const sub = t.subs[i], prevTo = sub.to, rec = isRecurring(t);
    const open = !rec ? t.date : sub.on || k;
    const start = rec && !sub.on ? fromDay(k) : null;   // null – bez ograniczenia
    const cut = !!start && !!lastTermBefore(t, start, sub.from);
    const inRange = (d) => !start || d >= start;
    const ticks = Object.keys(t.subDone || {}).filter((d) => t.subDone[d][sid] && (!cut || inRange(d)));
    const days = Object.keys(t.subDone || {}).filter((d) => rec && !sub.on && inRange(d));
    if (open && inRange(open) && days.indexOf(open) < 0) days.push(open);
    const changed = days.filter((d) => subsFor(t, d).some((x) => x.id === sid))
      .map((d) => ({ d, before: !!(t.done && t.done[d]), ticked: ticks.indexOf(d) >= 0 }));
    if (cut) {
      sub.to = prevTo && prevTo < start ? prevTo : start;
      ticks.forEach((d) => { delete t.subDone[d][sid]; if (!Object.keys(t.subDone[d]).length) delete t.subDone[d]; });
    } else stripSub(t, sid);
    changed.forEach((c) => {
      const v = subsFor(t, c.d);
      if ((c.d === open || v.length) && v.every((x) => x.done)) { t.done = t.done || {}; t.done[c.d] = true; }
      c.after = !!(t.done && t.done[c.d]);
    });
    const newTo = sub.to;
    save();
    return () => {
      const x = get(id); if (!x) return;
      const now = (x.subs || []).find((s) => s.id === sid);
      if (cut) { if (!now || now.to !== newTo) return; if (prevTo) now.to = prevTo; else delete now.to; }
      else { if (now) return; x.subs = (x.subs || []).slice(); x.subs.splice(Math.min(i, x.subs.length), 0, sub); }
      ticks.forEach((d) => { x.subDone = x.subDone || {}; (x.subDone[d] = x.subDone[d] || {})[sid] = true; });
      changed.forEach((c) => undoSubDone(x, c.d, c.before, c.after, c.ticked));
      save();
    };
  }
  // v32 (makieta 09.11.2026): zmiana nazwy i kolejności podzadania w zadaniu nadrzędnym (stan „wykonane” po id – bez zmian).
  function renameSub(id, sid, title) {
    const t = get(id), v = String(title).trim().slice(0, 60); if (!t || !v) return false;
    const s = (t.subs || []).find((x) => x.id === sid); if (!s) return false;
    s.title = v; save(); return true;
  }
  function moveSub(id, sid, dir) {
    const t = get(id); if (!t || !t.subs) return false;
    const i = t.subs.findIndex((x) => x.id === sid), j = i + dir;   // dir: przesunięcie o dowolną liczbę miejsc (−/+)
    if (i < 0 || j < 0 || j >= t.subs.length) return false;
    const a = t.subs.slice(); const [m] = a.splice(i, 1); a.splice(j, 0, m); t.subs = a; save(); return true;
  }

  function exportJSON() {
    const out = JSON.stringify({ app: 'MyLife', exported: new Date().toISOString(), ...db }, null, 2);
    try { localStorage.setItem('mylive.lastBackup', todayKey()); } catch (e) { console.warn('Nie zapisano daty ostatniej kopii', e); }
    return out;
  }
  function lastBackup() { try { return localStorage.getItem('mylive.lastBackup'); } catch (e) { return null; } }
  function importJSON(text) {
    const parsed = JSON.parse(text);
    if (!parsed || !Array.isArray(parsed.tasks)) throw new Error('To nie jest kopia zapasowa MyLife.');
    db = migrate({ tasks: parsed.tasks, order: parsed.order || {}, version: parsed.version });
    save();
    return db.tasks.length;
  }
  // Kopia z wyborem modułów (v5): dane zadań bez zapisu „ostatniej kopii” (robi to interfejs).
  function exportData() { return snapshot(); }
  function importData(d) {
    if (!d || !Array.isArray(d.tasks)) throw new Error('Plik nie zawiera zadań.');
    db = migrate({ tasks: d.tasks, order: d.order || {}, version: d.version });
    save();
    return db.tasks.length;
  }
  // v76 (D1): sprawdzenie danych z kopii bez zapisu – te same reguły co importData, na kopii obiektu.
  function checkData(d) {
    if (!d || !Array.isArray(d.tasks)) throw new Error('Plik nie zawiera zadań.');
    const c = JSON.parse(JSON.stringify(d));
    migrate({ tasks: c.tasks, order: c.order || {}, version: c.version });
  }
  function wipe() { db = { version: 3, tasks: [], order: {} }; save(); }

  window.Core = {
    DAY_SHORT, DAY_NAME, DAY_ABBR, MONTH_GEN, MONTH_NOM, MONTH_SHORT, dmy,
    pad, key, parse, todayKey, addDays, diffDays, dow, mondayOf, daysInMonth, isoWeek, plural, plN, tasksWord, longDate,
    saveError, blankTask, occursOn, isRecurring, repeatLabel, repeatSummary, customShort,
    setCalHidden, visible, trial,
    load, save, onChange, all, get, upsert, remove, snapshot, toggleDone, skipOccurrence, moveOccurrence, moveUndoable, carrySubDone, endCycle, fromDay, forDay, setDayOrder, dayOrder,
    newSubId, subsFor, subCount, applySubToggle, stripSub, toggleSub, addSub, removeSub, renameSub, moveSub, hideSub, reorderSubs,
    exportJSON, importJSON, exportData, importData, checkData, wipe, lastBackup
  };
})();
