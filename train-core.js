/* MyLife – moduł Trening: dane (v17, makieta „Trening”: TrainHome, TrainHistory, TrainProgress, TrainEdit).
   localStorage „mylife.train.v1” = { version: 1, next, list: [trening] }.
   Trening: { id, d: 'RRRR-MM-DD', name, ex: [ćwiczenie] }.
   Ćwiczenie siłowe:     { name, kind: 'str', bw (od v29: ciężar własny – kg = 0, poza Postępami), sets: [{ n (serie), kg, reps }] }.
   Ćwiczenie kondycyjne: { name, kind: 'car', min, iv, ivs: [{ work (s), rest (s), rounds }], watts (W, opcjonalnie) }.
   Od v18 (30.10): czas ALBO interwały (kilka wierszy; czas = suma rund × (praca + odpoczynek)), średnia moc.
   Moduł startuje pusty (decyzja właściciela).
   v36 (makieta v181/v182, Polar Flow): ćwiczenie kondycyjne ma opcjonalny dystans `km` (liczba, 0,1–999,9; null = brak);
   trening ma znaczniki `tags: [tekst]` (małe litery, do 6); trening z Polar: `src: 'polar'`, `pid` (identyfikator Polar),
   `pol: { kcal, hrAvg, hrMax, load }` (tylko do odczytu). Rejestr znaczników `tags` (kolejność wpisania = kolor) i zapamiętane
   identyfikatory treningów Polar `pol.seen` (usunięty trening nie wraca) są w tej samej bazie, więc w kopii modułu Trening. */
(function () {
  'use strict';
  const C = window.Core;
  const KEY = 'mylife.train.v1';
  const empty = () => ({ version: 1, next: 1, list: [], rec: { next: 1, list: [] }, tags: [], tagCol: {}, pol: { seen: {}, q: [], sq: {} }, plans: { next: 1, list: [] } });   // v48: plans – plany (szablony) treningów   // v20: rec – aktywności cykliczne
  let db = empty();

  // v18: migracja kondycji z jednym interwałem (work/rest przy czasie) na wiersze interwałów z liczbą rund (jak w makiecie).
  function norm(d) {
    if (!d.rec || !Array.isArray(d.rec.list)) d.rec = { next: 1, list: [] };
    if (!Array.isArray(d.tags)) d.tags = [];
    if (!d.plans || !Array.isArray(d.plans.list)) d.plans = { next: 1, list: [] };   // v48 (makieta v222): plany treningu
    d.plans.list.forEach((p) => { p.tags = Array.isArray(p.tags) ? p.tags : []; p.ex = Array.isArray(p.ex) ? p.ex : []; p.tags.forEach((t) => { if (d.tags.indexOf(t) < 0) d.tags.push(t); }); });
    if (!d.tagCol || typeof d.tagCol !== 'object') d.tagCol = {};   // v38: kolory kategorii z palety (nazwa → #kolor)
    if (!d.pol || typeof d.pol !== 'object') d.pol = { seen: {} };
    if (!d.pol.seen || typeof d.pol.seen !== 'object') d.pol.seen = {};
    if (!Array.isArray(d.pol.q)) d.pol.q = [];                                  // v39: sesje siłowe z Polar do przypisania
    if (!d.pol.sq || typeof d.pol.sq !== 'object') d.pol.sq = {};               // v39: sesje siłowe już obsłużone (w kolejce, połączone, pominięte)
    (d.list || []).forEach((w) => {
      w.tags = Array.isArray(w.tags) ? w.tags : [];
      w.tags.forEach((t) => { if (d.tags.indexOf(t) < 0) d.tags.push(t); });   // rejestr = wpisane + użyte w treningach
      if (w.src === 'polar' && w.pid) d.pol.seen[w.pid] = 1;
    });
    (d.list || []).forEach((w) => (w.ex || []).forEach((x) => {
      if (x.kind === 'str') { x.bw = !!x.bw; return; }
      if (x.kind !== 'car') return;
      if (!Array.isArray(x.ivs)) {
        x.ivs = [];
        if (x.iv && x.work) { const sec = (x.work || 0) + (x.rest || 0); x.ivs.push({ work: x.work, rest: x.rest || 0, rounds: Math.max(1, Math.round((x.min || 0) * 60 / (sec || 1))) }); }
      }
      delete x.work; delete x.rest;
      if (!x.ivs.length) x.iv = false;
      if (x.watts === undefined) x.watts = null;
      if (x.km === undefined) x.km = null;
    }));
    return d;
  }
  const ivMinutes = (ivs) => Math.round((ivs || []).reduce((t, v) => t + (v.rounds || 0) * ((v.work || 0) + (v.rest || 0)), 0) / 60 * 10) / 10;
  function load() {
    try { const r = localStorage.getItem(KEY); if (r) { const o = JSON.parse(r); if (o && Array.isArray(o.list)) db = norm(Object.assign(empty(), o)); } } catch (e) { console.warn('Trening: nie udało się wczytać danych', e); }
    // v37 (decyzja właściciela 11.11.2026): jednorazowo usuń treningi z Polar o sporcie „Trening siłowy” pobrane przez v36
    // i niezmienione w aplikacji (jedno ćwiczenie kondycyjne „Trening siłowy”, bez znaczników); identyfikatory zostają w pol.seen.
    if (!db.pol.c37) {
      const bad = (w) => w.src === 'polar' && (w.sport === 'STRENGTH_TRAINING' || (!w.sport && (w.tags || []).length === 0 && (w.ex || []).length === 1 && w.ex[0].kind === 'car' && w.ex[0].name === 'Trening siłowy' && !w.ex[0].iv && !w.ex[0].watts));
      const n = db.list.length; db.list = db.list.filter((w) => !bad(w)); db.pol.c37 = 1;
      if (db.list.length !== n || localStorage.getItem(KEY)) { try { save(); } catch (e) {} }
    }
    if (adoptMuscles() && localStorage.getItem(KEY)) { try { save(); } catch (e) {} }
  }
  // v77: partie ćwiczeń z treningów i planów zapisanych przed v77 trafiają raz do własnego słownika
  // (znacznik musOwn w mylife.train.v1 – jedzie w kopii, więc starsza kopia jest przepisywana przy wczytaniu).
  function adoptMuscles() {
    if (db.musOwn || !window.TrainMus) return false;
    const names = [], scan = (w) => (w.ex || []).forEach((x) => { if (x.kind === 'str') names.push(x.name); });
    db.list.forEach(scan); db.plans.list.forEach(scan);
    window.TrainMus.adopt(names); db.musOwn = 1;
    return true;
  }
  const listeners = [];   // v67: Cele odświeżają mierniki po zapisie
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(db)); } catch (e) { C.saveError('treningu', e); }
    listeners.forEach((f) => { try { f(); } catch (e) {} });
  }
  // Najnowsze najpierw (ta sama data – później dodany wyżej).
  const list = () => db.list.slice().sort((a, b) => (a.d < b.d ? 1 : a.d > b.d ? -1 : b.id - a.id));
  const get = (id) => db.list.find((w) => w.id === +id) || null;
  function upsert(w) {
    const e = JSON.parse(JSON.stringify(w));
    e.tags = Array.isArray(e.tags) ? e.tags : [];
    e.tags.forEach((t) => { if (db.tags.indexOf(t) < 0) db.tags.push(t); });
    if (e.src === 'polar' && e.pid) db.pol.seen[e.pid] = 1;
    if (e.id && get(e.id)) db.list = db.list.map((x) => (x.id === e.id ? e : x));
    else { e.id = db.next++; db.list.push(e); }
    save(); return e;
  }
  // v39: usunięcie treningu połączonego z Polar oddaje sesję do kolejki „Z Polar do przypisania” (Cofnij ją zabiera).
  function remove(id) { const w = get(id); if (!w) return null; db.list = db.list.filter((x) => x.id !== w.id); if (linked(w)) qBack(w); save(); return w; }
  function restore(w) { if (!w) return; db.list = db.list.filter((x) => x.id !== w.id).concat([w]); if (linked(w)) db.pol.q = db.pol.q.filter((z) => z.pid !== w.pol.pid); if (db.next <= w.id) db.next = w.id + 1; save(); }

  // Podsumowanie treningu: liczba ćwiczeń, serii i minut kondycji.
  // Podsumowanie treningu: liczba ćwiczeń, serii, minut kondycji i suma ciężaru (Σ serie × powt. × kg, tylko siłowe).
  function stats(w) {
    const str = w.ex.filter((x) => x.kind === 'str');
    const sets = str.reduce((s, x) => s + x.sets.reduce((t, r) => t + (r.n || 0), 0), 0);
    const vol = str.reduce((s, x) => s + volOf(x), 0);
    const mins = w.ex.filter((x) => x.kind === 'car').reduce((s, x) => s + (x.min || 0), 0);
    return { ex: w.ex.length, sets, mins, vol };
  }
  const volOf = (x) => (x.kind === 'str' && !x.bw ? x.sets.reduce((t, r) => t + (r.n || 0) * (r.reps || 0) * (r.kg || 0), 0) : 0);
  // Dni od ostatniego treningu (null = brak treningów).
  function daysSinceLast() { const l = list()[0]; return l ? C.diffDays(l.d, C.todayKey()) : null; }

  // Postępy: ćwiczenia siłowe po nazwie (bez rozróżniania wielkości liter), dla każdego treningu największy ciężar z serii
  // (przy remisie więcej powtórzeń). Masa ciała (0 kg) liczy się jako 0.
  // Postępy: ćwiczenia siłowe – największy ciężar w treningu; v25 (makieta 03.11.2026): ćwiczenia kondycyjne z podaną średnią
  // mocą – najwyższa moc tego ćwiczenia w treningu (kg = moc w W, reps = czas w min); bez mocy nie trafiają na listę.
  function progress() {
    const map = {};
    db.list.forEach((w) => w.ex.forEach((x) => {
      const nm = x.name.trim(), k0 = nm.toLocaleLowerCase('pl');
      if (x.kind === 'car') {
        if (!(x.watts > 0)) return;
        const k = 'c|' + k0;
        if (!map[k]) map[k] = { key: k, name: nm, card: true, rows: {} };
        const min = x.iv && x.ivs && x.ivs.length ? ivMinutes(x.ivs) : (x.min || 0);
        const cur = map[k].rows[w.id];
        if (!cur || x.watts > cur.kg) map[k].rows[w.id] = { id: w.id, d: w.d, kg: x.watts, reps: min };
        return;
      }
      if (x.kind !== 'str' || !x.sets.length || x.bw) return;   // v29: ćwiczenia z ciężarem własnym poza Postępami
      const k = k0;
      if (!map[k]) map[k] = { key: k, name: nm, rows: {} };
      const top = x.sets.reduce((a, b) => (b.kg > a.kg || (b.kg === a.kg && b.reps > a.reps) ? b : a), x.sets[0]);
      const cur = map[k].rows[w.id];
      if (!cur || top.kg > cur.kg || (top.kg === cur.kg && top.reps > cur.reps)) map[k].rows[w.id] = { id: w.id, d: w.d, kg: top.kg, reps: top.reps };
    }));
    return Object.values(map).map((m) => ({ key: m.key, name: m.name, card: !!m.card, rows: Object.values(m.rows).sort((a, b) => (a.d < b.d ? -1 : a.d > b.d ? 1 : a.id - b.id)) }))
      .sort((a, b) => a.name.localeCompare(b.name, 'pl', { sensitivity: 'base' }) || (a.card ? 1 : 0) - (b.card ? 1 : 0));
  }
  // v30 (makieta 05.11.2026, v165): znane ćwiczenia do podpowiedzi nazwy – z zapisanych treningów (od najnowszego), bez powtórzeń nazw.
  function known() {
    const seen = {}, out = [];
    list().forEach((w) => w.ex.forEach((x) => { const k = x.name.trim().toLocaleLowerCase('pl'); if (!k || seen[k]) return; seen[k] = 1; out.push({ name: x.name.trim(), kind: x.kind, bw: x.kind === 'str' && !!x.bw }); }));
    return out;
  }

  // ---------- Kopia ----------
  // v58 (R19): własny słownik partii (mylife.train.muscles.v1) jedzie w kopii razem z Treningiem jako pole „muscles”.
  const exportData = () => { const o = JSON.parse(JSON.stringify(db)); if (window.TrainMus) o.muscles = window.TrainMus.exportDict(); return o; };
  function importData(d) {
    if (!d || !Array.isArray(d.list)) throw new Error('Plik nie zawiera treningów.');
    const c = JSON.parse(JSON.stringify(d)), mus = c.muscles; delete c.muscles;
    if (mus && window.TrainMus) window.TrainMus.importDict(mus);   // starsze kopie bez pola – słownik bez zmian
    db = norm(Object.assign(empty(), c));
    db.next = Math.max(db.next || 1, ...db.list.map((w) => w.id + 1), 1);
    adoptMuscles();
    save();
  }
  // v76 (D1): sprawdzenie bez zapisu
  function checkData(d) {
    if (!d || !Array.isArray(d.list)) throw new Error('Plik nie zawiera treningów.');
    const c = JSON.parse(JSON.stringify(d)); delete c.muscles;
    const n = norm(Object.assign(empty(), c)); Math.max(1, ...n.list.map((w) => w.id + 1));
  }
  const summary = () => db.list.length + ' ' + C.plural(db.list.length, 'trening', 'treningi', 'treningów') +
    (db.rec.list.length ? ', ' + db.rec.list.length + ' ' + C.plural(db.rec.list.length, 'aktywność cykliczna', 'aktywności cykliczne', 'aktywności cyklicznych') : '') +
    (db.plans.list.length ? ', ' + db.plans.list.length + ' ' + C.plural(db.plans.list.length, 'plan', 'plany', 'planów') : '');
  const recDb = () => db.rec;
  // v36: rejestr znaczników (kolejność wpisania – od niej zależy kolor) i treningi z Polar Flow.
  const tags = () => db.tags.slice();
  // v38 (makieta v187/v190): kategorie treningów – kolory z palety 32 kolorów, dodawanie i usuwanie (także z treningów).
  const tagColors = () => Object.assign({}, db.tagCol);
  function tagAdd(t, col, colors) { if (colors) db.tagCol = Object.assign({}, colors); if (db.tags.indexOf(t) < 0) db.tags.push(t); if (col) db.tagCol[t] = col; save(); }
  function tagRemove(t, colors) {
    if (colors) db.tagCol = Object.assign({}, colors);
    db.tags = db.tags.filter((x) => x !== t); delete db.tagCol[t];
    db.list.forEach((w) => { if ((w.tags || []).indexOf(t) >= 0) w.tags = w.tags.filter((x) => x !== t); });
    db.plans.list.forEach((p) => { if ((p.tags || []).indexOf(t) >= 0) p.tags = p.tags.filter((x) => x !== t); });   // v48: także z planów
    save();
  }
  // Kod sportu treningu z Polar (od v37 zapisany; dla treningów z v36 – z polskiej nazwy sportu w ćwiczeniu).
  function sportOf(w) {
    if (w.sport) return w.sport;
    const PS = window.PolarSports, n = w.ex && w.ex[0] && w.ex[0].name;
    if (!PS || !n) return '';
    const s = PS.list().find((x) => x.name === n); return s ? s.code : '';
  }
  const polSeen = (pid) => !!db.pol.seen[pid];

  // ---------- v39 (makieta v194, decyzje właściciela 12.11.2026): Polar Flow wzbogaca ręczne treningi ----------
  // Sesja siłowa z Polar nie tworzy treningu – czeka w kolejce db.pol.q = [{ pid, d, start, name, min, kcal, hrAvg, hrMax, load }],
  // aż zostanie połączona z ręcznym treningiem (w.pol = { kcal, hrAvg, hrMax, load, min, start, pid, d, name, auto }, bez src).
  const linked = (w) => !!(w && w.src !== 'polar' && w.pol && w.pol.pid);
  const free = (w) => w.src !== 'polar' && !w.pol;
  const QF = ['pid', 'd', 'start', 'name', 'min', 'kcal', 'hrAvg', 'hrMax', 'load'];
  const qItem = (o) => { const r = {}; QF.forEach((k) => { r[k] = o[k] != null ? o[k] : null; }); return r; };
  function qBack(w) { const p = w.pol; if (!db.pol.q.some((z) => z.pid === p.pid)) db.pol.q.push(qItem(Object.assign({}, p, { d: p.d || w.d }))); }
  const polQ = () => db.pol.q.slice().sort((a, b) => (a.d < b.d ? 1 : a.d > b.d ? -1 : String(b.start || '').localeCompare(String(a.start || ''))));
  const polFree = () => list().filter(free);
  // Dodaje sesję do kolejki (raz na identyfikator; pomija sesje już połączone i treningi z Polar z v36 o tym identyfikatorze).
  function polQAdd(o) {
    if (!o || !o.pid || db.pol.sq[o.pid]) return false;
    db.pol.sq[o.pid] = 1;
    if (db.list.some((w) => (w.src === 'polar' && w.pid === o.pid) || (w.pol && w.pol.pid === o.pid))) { save(); return false; }
    db.pol.q.push(qItem(o)); save(); return true;
  }
  function polLink(wid, pid, auto) {
    const w = get(wid), q = db.pol.q.find((z) => z.pid === pid);
    if (!w || !q || !free(w)) return false;
    w.pol = { kcal: q.kcal, hrAvg: q.hrAvg, hrMax: q.hrMax, load: q.load, min: q.min, start: q.start, pid: q.pid, d: q.d, name: q.name, auto: !!auto };
    db.pol.q = db.pol.q.filter((z) => z.pid !== pid); save(); return true;
  }
  function polUnlink(wid) { const w = get(wid); if (!linked(w)) return false; qBack(w); delete w.pol; save(); return true; }
  function polSkip(pid) { const n = db.pol.q.length; db.pol.q = db.pol.q.filter((z) => z.pid !== pid); if (db.pol.q.length !== n) save(); return db.pol.q.length !== n; }
  // ---------- v96 (Trening 2): usunięcie wszystkiego, co przyszło z Polar ----------
  const polCounts = () => ({ tr: db.list.filter((w) => w.src === 'polar').length, att: db.list.filter((w) => w.src !== 'polar' && w.pol).length, q: db.pol.q.length, ids: Object.keys(db.pol.seen).length + Object.keys(db.pol.sq).length });
  // Treningi z Polar (także edytowane), dane dołączone do ręcznych treningów, kolejka i zapamiętane identyfikatory. Odhaczenia zostają.
  function polPurge() {
    db.list = db.list.filter((w) => w.src !== 'polar');
    db.list.forEach((w) => { delete w.pol; });
    db.pol.q = []; db.pol.seen = {}; db.pol.sq = {};
    save();
  }
  // Automatycznie: tylko gdy tego dnia jest dokładnie jeden ręczny trening bez danych z Polar i dokładnie jedna sesja w kolejce.
  function polAuto() {
    let n = 0;
    db.pol.q.slice().forEach((q) => {
      if (db.pol.q.filter((z) => z.d === q.d).length !== 1) return;
      const cs = db.list.filter((w) => free(w) && w.d === q.d);
      if (cs.length === 1 && polLink(cs[0].id, q.pid, true)) n++;
    });
    return n;
  }

  // ---------- v48 (makieta v222–v227): Plan treningu – szablony { id, name, tags, ex } (ćwiczenia jak w treningu, bez daty) ----------
  // v59 (R20): zmiana nazwy ćwiczenia siłowego w treningach (bez Polar) i planach – klucz po normalizacji z TrainMus.
  function renameEx(oldKey, newName, normF) {
    let n = 0; const nm = String(newName).trim().slice(0, 50);
    const fix = (x) => { if (x.kind === 'str' && normF(x.name) === oldKey && x.name !== nm) { x.name = nm; n += 1; } };
    db.list.forEach((w) => { if (w.src !== 'polar') (w.ex || []).forEach(fix); });
    db.plans.list.forEach((p) => (p.ex || []).forEach(fix));
    if (n) save();
    return n;
  }
  const plans = () => db.plans.list.slice().sort((a, b) => a.name.localeCompare(b.name, 'pl', { sensitivity: 'base' }) || a.id - b.id);
  const plan = (id) => db.plans.list.find((p) => p.id === +id) || null;
  function planUpsert(p) {
    const e = JSON.parse(JSON.stringify(p));
    e.tags = Array.isArray(e.tags) ? e.tags : [];
    e.tags.forEach((t) => { if (db.tags.indexOf(t) < 0) db.tags.push(t); });
    if (e.id && plan(e.id)) db.plans.list = db.plans.list.map((x) => (x.id === e.id ? e : x));
    else { e.id = db.plans.next++; db.plans.list.push(e); }
    save();
    // v49: zmiana nazwy planu aktualizuje tytuły zaplanowanych treningów w planie dnia
    planTasks(e.id).filter((t) => t.title !== e.name).forEach((t) => { t.title = e.name; window.Core.upsert(t); });
    return e;
  }
  function planRemove(id) {
    const p = plan(id); if (!p) return null; db.plans.list = db.plans.list.filter((x) => x.id !== p.id); save();
    planTasks(p.id).forEach((t) => window.Core.remove(t.id));   // v49: usunięcie planu usuwa jego wpisy w planie dnia
    return p;
  }
  // v49 (makieta v229): „Zaplanuj trening” – zadanie jednorazowe w planie dnia (bez godziny) z polem `tplan`; jeden wpis planu na dzień.
  const planTasks = (pid) => (window.Core ? window.Core.all().filter((t) => t.tplan === pid).map((t) => JSON.parse(JSON.stringify(t))) : []);
  function schedule(pid, k) {
    const p = plan(pid); if (!p || !window.Core) return null;
    if (planTasks(p.id).some((t) => t.date === k)) return { dup: true, plan: p };
    const t = window.Core.blankTask(k); t.title = p.name; t.tplan = p.id;
    return { dup: false, plan: p, task: window.Core.upsert(t) };
  }
  // Plany z takimi samymi ćwiczeniami jak trening: ten sam zbiór nazw (bez wielkości liter, kolejności, serii i ciężarów).
  const nameSet = (ex) => Array.from(new Set((ex || []).map((x) => String(x.name || '').trim().toLocaleLowerCase('pl')).filter(Boolean))).sort();
  function planDups(ex) {
    const k = nameSet(ex); if (!k.length) return [];
    return plans().filter((p) => { const q = nameSet(p.ex); return q.length === k.length && q.every((n, i) => n === k[i]); });
  }

  window.Train = { onChange: (f) => listeners.push(f), renameEx, plans, plan, planUpsert, planRemove, planDups, schedule, planTasks, load, save, list, get, upsert, remove, restore, stats, volOf, ivMinutes, norm, daysSinceLast, progress, known, exportData, importData, checkData, summary, recDb, tags, polSeen, tagColors, tagAdd, tagRemove, sportOf,
    linked, polQ, polFree, polQAdd, polLink, polUnlink, polSkip, polAuto, polCounts, polPurge };
})();
