/* MyLife – Trening: aktywności cykliczne (v20, makieta „TrainRecur”, design.md „01.11 – Aktywności cykliczne”).
   Dane w bazie Treningu (mylife.train.v1 → rec = { next, list }), więc są w kopii modułu Trening.
   Aktywność: { id, name, start: 'RRRR-MM-DD', rep: { type: 'daily'|'weekly'|'monthly'|'custom', n, unit: 'day'|'week'|'month', days: [0–6], end: 'never'|'date'|'count', until, count },
                dur (od v31: czas trwania w min, tekst, puste = brak), done: { 'termin': 'data wykonania' } }.
   Od v36: `polar: [kody sportów Polar]` – trening z Polar w tym sporcie odhacza terminy (polarTick).
   Planer dnia pokazuje aktywności wg powtarzania (Dzień, Tydzień, Miesiąc). Od v53: termin zrealizowany albo porzucony – bez zaległych.
   Od v54.2: `miss: { 'termin': true }` – termin niezrealizowany w swoim dniu (po jego upływie); taki termin nie pokazuje się w planerze.
   Od v53: `habit: true` – aktywność jest też nawykiem w module Nawyki (habits-core.js). Bez godzin i przypomnień. */
(function () {
  'use strict';
  const C = window.Core, TR = window.Train;
  const DOW = ['ndz.', 'pon.', 'wt.', 'śr.', 'czw.', 'pt.', 'sob.'];
  const dm = (k) => { const a = k.split('-'); return a[2] + '.' + a[1] + '.' + a[0]; };
  const wk0 = (d) => new Date(d.getFullYear(), d.getMonth(), d.getDate() - ((d.getDay() + 6) % 7));

  const list = () => TR.recDb().list;
  const get = (id) => list().find((a) => a.id === +id) || null;

  // Termin według samego powtarzania (bez limitu liczby powtórzeń).
  function base(a, k) {
    const r = a.rep;
    if (k < a.start) return false;
    if (r.end === 'date' && r.until && k > r.until) return false;
    const s = C.parse(a.start), t = C.parse(k), dd = C.diffDays(a.start, k);
    if (r.type === 'daily') return true;
    if (r.type === 'weekly') return dd % 7 === 0;
    if (r.type === 'monthly') return t.getDate() === s.getDate();
    const n = Math.max(1, r.n || 1);
    if (r.unit === 'day') return dd % n === 0;
    if (r.unit === 'week') {
      const days = r.days && r.days.length ? r.days : [s.getDay()];
      const wk = Math.round((wk0(t) - wk0(s)) / (7 * 864e5));
      return days.indexOf(t.getDay()) >= 0 && wk % n === 0;
    }
    const mm = (t.getFullYear() - s.getFullYear()) * 12 + t.getMonth() - s.getMonth();
    return t.getDate() === s.getDate() && mm % n === 0;
  }
  // Limit „po N powtórzeniach”: ostatni dozwolony termin liczony raz (pamięć podręczna do zmiany danych).
  const lastCache = {};
  function lastOcc(a) {
    const key = a.id + '|' + a.start + '|' + JSON.stringify(a.rep);
    if (key in lastCache) return lastCache[key];
    let c = 0, x = a.start, last = null;
    const lim = Math.max(1, a.rep.count || 1);
    for (let i = 0; i < 40000 && c < lim; i++, x = C.addDays(x, 1)) if (base(a, x)) { c++; last = x; }
    return (lastCache[key] = last);
  }
  function occ(a, k) {
    if (!base(a, k)) return false;
    if (a.rep.end === 'count') { const l = lastOcc(a); if (!l || k > l) return false; }
    return !(a.skip && a.skip[k]);   // v34: termin usunięty w planie dnia – nie jest terminem (zaległe, wykonania, statystyki)
  }
  // v53 (makieta v266, 20.11.2026): jedna reguła – termin jest „zrealizowany” (wykonany w dniu terminu) albo „porzucony”
  // (w dniu terminu niewykonany). Nie ma zaległych terminów: niewykonany termin nie przechodzi na kolejne dni.
  // (do v52: zaległe z 60 dni jako podzadania z datą w najbliższym terminie)
  // Terminy do pokazania w dniu D – tylko termin tego dnia.
  const dates = (a, D) => (occ(a, D) ? [D] : []);
  // Porzucone terminy (minione, niewykonane) – z całej historii aktywności.
  function overdue(a) { const T = C.todayKey(); let n = 0; for (let x = a.start; x < T; x = C.addDays(x, 1)) if (occ(a, x) && !a.done[x]) n++; return n; }
  // Wiersze planera dla dnia k: { a, ds: [k], done }.
  // v54.2 (zgłoszenie właściciela 22.11.2026): termin niezrealizowany w swoim dniu znika z planera dnia (Dzień, Tydzień, Miesiąc –
  // minione dni pokazują tylko zrealizowane aktywności) i jest zapisywany jako niezrealizowany: a.miss[termin] = true (closePast).
  function forDay(k) {
    closePast();
    const past = k < C.todayKey();
    return list().map((a) => ({ a, ds: dates(a, k) })).filter((x) => x.ds.length && !(past && !x.ds.every((i) => !!x.a.done[i]))).map((x) => ({
      a: x.a, ds: x.ds, done: x.ds.every((i) => !!x.a.done[i])
    }));
  }
  // Zamknięcie minionych dni: niewykonane terminy → a.miss[termin] = true (raz na dzień; od startu aktywności, najwyżej 2 lata wstecz).
  let closedFor = '';
  function closePast() {
    const T = C.todayKey(); if (closedFor === T && list().every((a) => a.miss)) return; closedFor = T;   // nowe / wczytane dane bez miss – przeliczenie
    let ch = false; const lo = C.addDays(T, -730);
    list().forEach((a) => {
      a.done = a.done || {}; a.miss = a.miss || {};
      for (let x = a.start > lo ? a.start : lo; x < T; x = C.addDays(x, 1)) {
        const m = occ(a, x) && !a.done[x];
        if (m && !a.miss[x]) { a.miss[x] = true; ch = true; } else if (!m && a.miss[x]) { delete a.miss[x]; ch = true; }
      }
    });
    if (ch) TR.save();
  }
  const isMissed = (a, k) => !!(a.miss && a.miss[k]);
  // v53: odhaczenie zapisuje wykonanie w dniu terminu (done[termin] = termin) – wpis do Dziennika diety trafia do dnia terminu.
  // Wcześniejsze wykonania z opóźnieniem (done[termin] > termin) zostają zrealizowane (decyzja właściciela z 20.11.2026).
  function setDone(id, ks, on) {
    const a = get(id); if (!a) return;
    a.done = a.done || {};
    a.miss = a.miss || {};
    const T = C.todayKey();
    // v54.2: wykonanie zdejmuje znacznik „niezrealizowana” (np. trening z Polar z tego dnia pobrany później); cofnięcie minionego – znów niezrealizowana
    ks.forEach((x) => { if (on) { a.done[x] = x; delete a.miss[x]; } else { delete a.done[x]; if (x < T && occ(a, x)) a.miss[x] = true; } });
    TR.save();
  }
  // v53 (makieta v265): „Dodaj do nawyku” – aktywność z a.habit = true pokazuje się też w module Nawyki (ten sam zapis).
  function setHabit(id, on) { const a = get(id); if (!a) return; a.habit = !!on; TR.save(); }
  function repText(a) {
    const r = a.rep, s = C.parse(a.start);
    if (r.type === 'daily') return 'Codziennie';
    if (r.type === 'weekly') return 'Co tydzień, ' + DOW[s.getDay()];
    if (r.type === 'monthly') return 'Co miesiąc, ' + s.getDate() + '.';
    const n = Math.max(1, r.n || 1);
    let t;
    if (r.unit === 'day') t = n === 1 ? 'Codziennie' : 'Co ' + n + ' dni';
    else if (r.unit === 'week') {
      const ord = [1, 2, 3, 4, 5, 6, 0].filter((d) => (r.days || []).indexOf(d) >= 0);
      t = (n === 1 ? 'Co tydzień' : 'Co ' + n + ' tyg.') + ', ' + (ord.length ? ord.map((d) => DOW[d]).join(', ') : DOW[s.getDay()]);
    } else t = (n === 1 ? 'Co miesiąc' : 'Co ' + n + ' mies.') + ', ' + s.getDate() + '.';
    if (r.end === 'date' && r.until) t += ' · do ' + dm(r.until);
    if (r.end === 'count') t += ' · ' + (r.count || 1) + ' powt.';
    return t;
  }
  // v31 (makieta 08.11.2026): tekst czasu trwania i wpis do Dziennika diety z aktywności odhaczonych w dniu k
  // (dzień odhaczenia = wartość w done). Jeden wpis na dzień; kilka terminów tej samej aktywności – „×n”, czas mnożony.
  const durText = (a) => (a.dur ? ' · ' + a.dur + ' min' : '');
  // v38 (makieta v187): „Synchronizuj z Polar” (a.sync); aktywności z v36–v37 z wybranymi sportami mają ją włączoną.
  const syncOf = (a) => Array.isArray(a.polar) && a.polar.length > 0 && a.sync !== false;
  const syncCodes = () => { const c = []; list().forEach((a) => { if (syncOf(a)) a.polar.forEach((x) => { if (c.indexOf(x) < 0) c.push(x); }); }); return c; };
  // Wpisy Dziennika z treningów Polar (po jednym na trening) dla sportów aktywności z synchronizacją – zamiast wpisu z odhaczeń.
  // v47 (makieta v218): ręczny trening siłowy z dołączonymi danymi Polar (pol.min > 0) – wpis „Nazwa · N min” (czas z zegarka) przed wpisami z synchronizacji.
  const strPolar = (w) => w.src !== 'polar' && w.pol && +w.pol.min > 0 && (w.ex || []).some((x) => x.kind === 'str');
  function polarEntries(k) {
    const codes = syncCodes();
    const str = TR.list().filter((w) => w.d === k && strPolar(w)).reverse()
      .map((w) => ({ name: w.name || 'Trening siłowy', min: Math.round(+w.pol.min), km: 0, auto: true, polar: true, str: true, wid: w.id }));
    if (!codes.length) return str;
    return str.concat(TR.list().filter((w) => w.src === 'polar' && w.d === k && codes.indexOf(TR.sportOf(w)) >= 0).reverse()
      .map((w) => ({ name: w.name || 'Trening Polar', min: Math.round(w.ex.reduce((t, x) => t + (x.kind === 'car' ? +x.min || 0 : 0), 0)), km: Math.round(w.ex.reduce((t, x) => t + (+x.km || 0), 0) * 10) / 10, auto: true, polar: true, wid: w.id })));
  }
  function polarDays() { const codes = syncCodes(); return TR.list().filter((w) => strPolar(w) || (codes.length && w.src === 'polar' && codes.indexOf(TR.sportOf(w)) >= 0)).map((w) => w.d); }
  function journalEntry(k) {
    const items = list().filter((a) => !syncOf(a)).map((a) => ({ name: a.name, n: Object.keys(a.done || {}).filter((x) => a.done[x] === k).length, dur: parseInt(a.dur, 10) || 0 }))
      .filter((x) => x.n > 0).map((x) => ({ name: x.name + (x.n > 1 ? ' ×' + x.n : ''), min: x.n * x.dur }));
    if (!items.length) return null;
    const min = items.reduce((t, x) => t + x.min, 0);
    return { name: items.length === 1 ? items[0].name : 'Aktywności cykliczne (' + items.length + '): ' + items.map((x) => x.name).join(', '), min, km: 0, auto: true };
  }
  // Dni, w których odhaczono jakąkolwiek aktywność (do „pierwszego wpisu” Dziennika i eksportu).
  function doneDays() { const s = {}; list().filter((a) => !syncOf(a)).forEach((a) => Object.keys(a.done || {}).forEach((x) => { s[a.done[x]] = 1; })); polarDays().forEach((d) => { s[d] = 1; }); return Object.keys(s).sort(); }

  // v34 (makieta 10.11.2026): usunięcie jednego terminu aktywności (zaległe podzadanie z datą) – a.skip = { 'RRRR-MM-DD': true }.
  function skipTerm(id, k) { const a = get(id); if (!a) return; a.skip = a.skip || {}; a.skip[k] = true; if (a.done) delete a.done[k]; TR.save(); }
  function snapAct(id) { const a = get(id); return a ? JSON.parse(JSON.stringify(a)) : null; }
  function restoreAct(s) { if (!s) return; const R = TR.recDb(); R.list = R.list.map((x) => (x.id === s.id ? s : x)); TR.save(); }

  function upsert(e) {
    const R = TR.recDb();
    if (e.id && get(e.id)) R.list = R.list.map((x) => (x.id === e.id ? Object.assign({}, x, e) : x));
    else { e.id = R.next++; e.done = e.done || {}; R.list.push(e); }
    closedFor = ''; TR.save(); return get(e.id);   // v54.2: zmiana terminów – ponowne zamknięcie minionych dni
  }
  // v36 (Polar Flow): nowy trening z Polar w sporcie `code` z dnia d (min minut) odhacza aktywności z tym sportem w `a.polar`.
  // v53 (makieta v266): tylko termin przypadający na dzień treningu (jako zrealizowany); trening krótszy niż czas trwania – nic.
  function polarTick(code, d, min) {
    const out = [];
    list().forEach((a) => {
      if (!syncOf(a) || a.polar.indexOf(code) < 0) return;   // v38: tylko aktywności z włączoną synchronizacją z Polar
      const dur = parseInt(a.dur, 10) || 0, n = dur ? Math.floor((Math.round((min || 0) * 10) / 10) / dur) : 1;
      if (n <= 0) return;
      a.done = a.done || {};
      const ks = occ(a, d) && !a.done[d] ? [d] : [];
      if (!ks.length) return;
      ks.forEach((x) => { a.done[x] = d; if (a.miss) delete a.miss[x]; });
      out.push({ id: a.id, name: a.name, n: ks.length });
    });
    if (out.length) TR.save();
    return out;
  }
  function remove(id) { const R = TR.recDb(); R.list = R.list.filter((x) => x.id !== +id); TR.save(); }

  // Statystyki: okres 'w' (7 dni), 'm' (30 dni), 'a' (cały okres) – jak w makiecie.
  function stat(a, per) {
    const T = C.todayKey();
    const lo = per === 'w' ? C.addDays(T, -6) : per === 'm' ? C.addDays(T, -29) : a.start;
    const from = lo > a.start ? lo : a.start;
    let planned = 0, done = 0, late = 0, missed = 0;
    for (let x = from; x <= T; x = C.addDays(x, 1)) {
      if (!occ(a, x)) continue;
      if (a.done[x]) { planned++; done++; } else if (x < T) { planned++; missed++; }
    }
    const all = [];
    for (let x = a.start; x <= T; x = C.addDays(x, 1)) if (occ(a, x)) all.push(x);
    // v41: „seria teraz” od ostatniego terminu wstecz (dzisiejszy niewykonany jeszcze nie przerywa), „najdłuższa” – w oglądanym okresie.
    // v53: zrealizowany = wykonany (wcześniejsze wykonania z opóźnieniem liczą się jako zrealizowane); porzucony przerywa serię.
    const ok = (x) => !!a.done[x];
    let streak = 0, best = 0, run = 0, started = false;
    all.forEach((x) => { if (x < from) return; if (ok(x)) { run++; if (run > best) best = run; } else if (x < T) run = 0; });
    for (let i = all.length - 1; i >= 0; i--) {
      const x = all[i];
      if (ok(x)) { streak++; started = true; } else if (x === T && !a.done[x] && !started) continue; else break;
    }
    const over = missed;   // v53: kafelek „porzucone” – porzucone terminy w okresie
    // v41: ostatnie terminy – 7 dla „7 dni”, 30 dla „30 dni”, bez sekcji dla całego okresu (z całej historii aktywności)
    const dots = per === 'a' ? [] : all.slice(per === 'w' ? -7 : -30).map((x) => {
      if (a.done[x]) return { c: 'ok', tip: dm(x) + ': zrealizowana' };
      if (x < T) return { c: 'miss', tip: dm(x) + ': porzucona' };
      return { c: 'today', tip: dm(x) + ': dziś, do zrobienia' };
    });
    return { planned, done, late, missed, streak, best, over, dots, dotsLabel: per === 'w' ? 'Ostatnie 7 terminów' : 'Ostatnie 30 terminów' };
  }

  // ---------- v96 (Trening 1): Polar jako źródło danych (umowa API) – linia pod sumami i statystykami, tylko gdy dane z Polar w nich są ----------
  const POL_NOTE = 'Źródło części danych: Polar Flow';
  const polNote = (on) => (on ? '<div class="polsrc">' + POL_NOTE + '</div>' : '');
  const inRange = (k, from, to) => (!from || k >= from) && (!to || k <= to);
  // Czy w zakresie dni jest trening pobrany z Polar (liczniki i daty treningów).
  const polarAny = (from, to) => TR.list().some((w) => w.src === 'polar' && inRange(w.d, from, to));
  // Odhaczenie nie zapisuje źródła: liczy się wykonany termin, w którego dniu wykonania jest trening z Polar o sporcie przypisanym do aktywności.
  function polarDone(a, from, to) {
    if (!a || !Array.isArray(a.polar) || !a.polar.length) return false;
    const days = {}; TR.list().forEach((w) => { if (w.src === 'polar' && a.polar.indexOf(TR.sportOf(w)) >= 0) days[w.d] = 1; });
    return Object.keys(a.done || {}).some((x) => !!days[a.done[x]] && inRange(x, from, to));
  }
  const polarDoneAny = (from, to) => list().some((a) => polarDone(a, from, to));
  const polarHabits = (from, to) => list().some((a) => a.habit && polarDone(a, from, to));
  // Miernik kamienia „z modułu”: czy pokazywana wartość zawiera dane z Polar.
  function polarLink(l) {
    if (!l) return false;
    const T = C.todayKey();
    if (l.src === 'polarDist') return TR.list().some((w) => w.src === 'polar' && w.ex.some((x) => x.km > 0));
    if (l.src === 'trainCount') return polarAny(T.slice(0, 7) + '-01', T.slice(0, 7) + '-31');
    if (l.src === 'habit') return String(l.ref).charAt(0) === 'a' && polarDone(get(String(l.ref).slice(1)));
    return false;
  }

  window.TrainRec = { POL_NOTE, polNote, polarAny, polarDone, polarDoneAny, polarHabits, polarLink, closePast, isMissed, setHabit, list, get, base, occ, overdue, dates, forDay, setDone, repText, upsert, remove, stat, dm, durText, journalEntry, doneDays, skipTerm, snapAct, restoreAct, polarTick, polarEntries, syncOf };
})();
