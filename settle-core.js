/* MyLife – moduł Rozliczenia: dane (v21, makieta SettleHome / SettleDebts / SettleGroups / SettleGroup / SettleCalc).
   localStorage „mylife.settle.v1” = { version: 1, debts: { next, list: [{ id, kind: 'recv'|'owe', who, amt, what, d }] },
                                      groups: { next, list: [{ id, name, people: [imię], pnext, pays: [{ id, who, amt, what, d }] }] } }.
   Zobowiązania trafiają do Finanse · Majątek: jedna pozycja-zobowiązanie na osobę (id „dbt_<imię>”), kwoty się sumują.
   Należności – tylko tutaj. Moduł startuje pusty.
   v65: wpisy można edytować (RZ6); rozliczenia grupowe w g.done = [{ from, to, c, kind: 'move'|'inst', d, side, debt?, exp? }] –
   `side` to strona, która utworzyła oznaczenie, `debt` / `exp` – powstały wpis albo wydatek (potrzebne do cofnięcia, RZ3). */
(function () {
  'use strict';
  const C = window.Core;
  const KEY = 'mylife.settle.v1';
  const empty = () => ({ version: 1, debts: { next: 1, list: [] }, groups: { next: 1, list: [] } });
  let db = empty();
  const r2 = (n) => Math.round(n * 100) / 100;
  const key = (s) => String(s || '').trim().toLocaleLowerCase('pl');
  // v65 (RZ1): kwota to cyfry i opcjonalnie przecinek albo kropka z jedną lub dwiema cyframi; spacje są pomijane.
  // Inny zapis → null (np. „1.000” nie może stać się 1 zł).
  const parseAmt = (t) => { const s = String(t).replace(/\s/g, ''); return /^\d+([.,]\d{1,2})?$/.test(s) ? r2(parseFloat(s.replace(',', '.'))) : null; };

  function norm(o) {
    const d = Object.assign(empty(), o || {});
    if (!d.debts || !Array.isArray(d.debts.list)) d.debts = { next: 1, list: [] };
    if (!d.groups || !Array.isArray(d.groups.list)) d.groups = { next: 1, list: [] };
    d.groups.list.forEach((g) => { g.people = g.people || []; g.pays = g.pays || []; g.pnext = g.pnext || (Math.max(0, ...g.pays.map((p) => p.id)) + 1); migrateDone(g); });
    return d;
  }
  function load() { try { const r = localStorage.getItem(KEY); if (r) db = norm(JSON.parse(r)); } catch (e) { console.warn('Rozliczenia: nie udało się wczytać danych', e); } }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(db)); } catch (e) { alert('Nie udało się zapisać rozliczeń na telefonie: ' + e.message); } }

  // ---------- Należności i zobowiązania ----------
  const debts = (kind) => db.debts.list.filter((e) => !kind || e.kind === kind);
  const sum = (kind) => r2(debts(kind).reduce((a, e) => a + e.amt, 0));
  const liabId = (who) => 'dbt_' + encodeURIComponent(key(who)).replace(/%/g, '_');
  function syncLiab(who) {
    if (!window.Fin || !window.Fin.liabSync) return;
    const mine = debts('owe').filter((e) => key(e.who) === key(who));
    window.Fin.liabSync(liabId(who), mine.length ? mine[0].who : who, r2(mine.reduce((a, e) => a + e.amt, 0)));
  }
  // v65 (RZ2): wpisy, które składają się na pozycję zobowiązania w Majątku.
  const owedBy = (itemId) => debts('owe').filter((e) => liabId(e.who) === itemId);
  // v65 (RZ2): po wczytaniu kopii samych Finansów pierwszeństwo mają Rozliczenia – pozycje „dbt_…” liczą się z wpisów od nowa.
  function reconcileLiabs() {
    if (!window.Fin || !window.Fin.liabSync) return;
    const names = {};
    debts('owe').forEach((e) => { const k = liabId(e.who); if (!names[k]) names[k] = e.who; });
    window.Fin.items().filter((i) => i.type === 'l' && /^dbt_/.test(i.id) && !names[i.id]).forEach((i) => window.Fin.removeItem(i.id));
    Object.keys(names).forEach((k) => syncLiab(names[k]));
  }
  // Ta sama osoba (bez rozróżniania wielkości liter) – pisownia z pierwszego wpisu.
  // v46 (makieta v211–v214): opcjonalny termin zwrotu `due` – zapis tworzy zadanie jednorazowe w planie dnia (bez godziny) powiązane z wpisem (`task.debt`, `e.tid`).
  const moneyTxt = (v) => (window.Fin && window.Fin.money ? window.Fin.money(v) : String(v).replace('.', ',') + ' zł');
  const dueTitle = (e) => (e.kind === 'owe' ? 'Oddać: ' : 'Odebrać zwrot: ') + e.who + ' – ' + moneyTxt(e.amt) + (e.what ? ' (' + e.what + ')' : '');
  const taskTitle = (e) => dueTitle(e).slice(0, 120);
  function addDueTask(e) {
    const t = window.Core.blankTask(e.due); t.title = taskTitle(e); t.debt = e.id;
    e.tid = window.Core.upsert(t).id;
  }
  function addDebt(kind, who, amt, what, d, due) {
    const ex = db.debts.list.find((e) => key(e.who) === key(who));
    const e = { id: db.debts.next++, kind, who: ex ? ex.who : String(who).trim().slice(0, 40), amt: r2(amt), what: String(what || '').trim().slice(0, 60), d };
    if (due && /^\d{4}-\d{2}-\d{2}$/.test(due) && window.Core) { e.due = due; addDueTask(e); }
    db.debts.list.push(e); placeTop(e); save();
    if (kind === 'owe') syncLiab(e.who);
    return e;
  }
  const debtById = (id) => db.debts.list.find((e) => e.id === id) || null;
  // v77: kolejność wpisów osoby (osobno w każdej zakładce). `pos` dostają dopiero wpisy osoby przestawionej uchwytem;
  // bez `pos` obowiązuje data (od najnowszego), więc stare dane i kopie działają bez migracji.
  const sortOwn = (items) => items.slice().sort((a, b) => {
    const pa = typeof a.pos === 'number' ? a.pos : -Infinity, pb = typeof b.pos === 'number' ? b.pos : -Infinity;
    if (pa !== pb) return pa < pb ? -1 : 1;
    return a.d < b.d ? 1 : a.d > b.d ? -1 : b.id - a.id;
  });
  // Wpis dochodzący do osoby (nowy, przeniesiony z grupy, przepisany) – zawsze na górę jej listy. Pole `pos` powstaje tylko wtedy,
  // gdy osoba ma już ustawioną kolejność albo sama data postawiłaby wpis niżej (data powstania starsza niż w innych wpisach).
  function placeTop(e) {
    delete e.pos;
    const rest = db.debts.list.filter((x) => x !== e && x.kind === e.kind && key(x.who) === key(e.who));
    const set = rest.filter((x) => typeof x.pos === 'number').map((x) => x.pos);
    if (set.length) e.pos = Math.min(...set) - 1;
    else if (sortOwn(rest.concat(e))[0] !== e) [e].concat(sortOwn(rest)).forEach((x, i) => { x.pos = i; });
  }
  // Przestawienie wpisu w obrębie osoby na miejsce `to` (liczone od góry); zwraca true, gdy coś się zmieniło.
  function moveDebt(id, to) {
    const e = debtById(id); if (!e) return false;
    const list = sortOwn(debts(e.kind).filter((x) => key(x.who) === key(e.who))), from = list.indexOf(e);
    if (to < 0 || to >= list.length || to === from) return false;
    list.splice(from, 1); list.splice(to, 0, e); list.forEach((x, i) => { x.pos = i; }); save();
    return true;
  }
  // v77: podpowiedzi osób – nazwa zawiera frazę (bez wielkości liter i polskich znaków), obie zakładki, najwyżej 5; bez frazy brak.
  const plain = (s) => String(s || '').toLowerCase().replace(/ł/g, 'l').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/\s+/g, ' ').trim();
  function suggestPeople(text) {
    const q = plain(text); if (!q) return [];
    const seen = {}, out = [];
    db.debts.list.forEach((e) => { const k = key(e.who); if (!seen[k] && plain(e.who).indexOf(q) >= 0) { seen[k] = 1; out.push(e.who); } });
    return out.sort((a, b) => (plain(a).indexOf(q) === 0 ? 0 : 1) - (plain(b).indexOf(q) === 0 ? 0 : 1)).slice(0, 5);
  }
  // v64 (PL8): „Zwrot do” podąża za datą zadania o zwrocie; zwraca funkcję przywracającą poprzedni termin („Cofnij”).
  function setDue(id, due) {
    const e = debtById(id); if (!e || e.due === due) return null;
    const prev = e.due; e.due = due; save();
    return () => { const x = debtById(id); if (!x) return; if (prev) x.due = prev; else delete x.due; save(); };
  }
  // v65 (RZ6): edycja wpisu – p = { who?, amt?, what?, d?, due? } ('' = bez terminu). Rodzaj (należność / zobowiązanie) się nie zmienia.
  // Zmiana samej wielkości liter w imieniu poprawia pisownię we wszystkich wpisach tej osoby; inna zmiana osoby – tylko ten wpis.
  // Tytuł zadania o zwrocie zmienia się tylko, gdy jest nadal automatyczny.
  function updateDebt(id, p) {
    const e = debtById(id); if (!e) return null;
    const oldWho = e.who, oldDue = e.due || '';
    let who = p.who !== undefined ? String(p.who).trim().slice(0, 40) : e.who;
    if (!who) who = e.who;
    const same = key(who) === key(oldWho);
    if (!same) { const ex = db.debts.list.find((x) => x !== e && key(x.who) === key(who)); if (ex) who = ex.who; }
    const touched = same && who !== oldWho ? db.debts.list.filter((x) => key(x.who) === key(oldWho)) : [e];
    const titles = touched.map((x) => ({ x, old: taskTitle(x) }));
    touched.forEach((x) => { x.who = who; });
    if (!same) placeTop(e);   // v77: przepisany na inną osobę – na górę jej listy
    if (p.amt !== undefined) e.amt = r2(p.amt);
    if (p.what !== undefined) e.what = String(p.what).trim().slice(0, 60);
    if (p.d !== undefined) e.d = p.d;
    const Co = window.Core;
    if (Co) titles.forEach(({ x, old }) => {
      const now = taskTitle(x); if (now === old) return;
      Co.all().filter((t) => t.debt === x.id && t.title === old).forEach((t) => Co.upsert(Object.assign({}, t, { title: now })));
    });
    const due = p.due !== undefined ? p.due || '' : oldDue;
    if (due !== oldDue && Co) {
      const mine = Co.all().filter((t) => t.debt === e.id);
      if (!due) { mine.forEach((t) => Co.remove(t.id)); delete e.due; delete e.tid; }
      else {
        e.due = due;
        const found = mine.find((t) => t.date === oldDue) || mine.find((t) => t.id === e.tid) || mine[0];
        if (!found) addDueTask(e);   // zadania nie ma (np. usunięte w planie) – wraca dopiero po zmianie terminu
        else {
          const t = JSON.parse(JSON.stringify(found)), from = t.date;
          t.date = due;
          if (!Co.isRecurring(t)) { Co.carrySubDone(t, from, due); if (t.done) { delete t.done[from]; delete t.done[due]; } }   // bez cichego „wykonane” (RZ4)
          Co.upsert(t);
        }
      }
    }
    save();
    if (e.kind === 'owe') { if (key(oldWho) !== key(e.who)) syncLiab(oldWho); syncLiab(e.who); }
    return e;
  }
  function settleDebts(ids) {
    const gone = db.debts.list.filter((e) => ids.indexOf(e.id) >= 0);
    db.debts.list = db.debts.list.filter((e) => ids.indexOf(e.id) < 0); save();
    // v46: uregulowanie usuwa też zadanie o zwrocie z planu dnia
    if (window.Core) gone.forEach((e) => { window.Core.all().filter((t) => t.debt === e.id).forEach((t) => window.Core.remove(t.id)); });
    const who = {};
    gone.filter((e) => e.kind === 'owe').forEach((e) => { who[key(e.who)] = e.who; });
    Object.keys(who).forEach((k) => syncLiab(who[k]));
    return gone;
  }
  // v44 (makieta v205): „Synchronizacja z wydatkami” w Zobowiązaniach – spłata dodaje wydatek w Finansach (domyślnie wyłączona)
  const syncExp = () => !!db.syncExp;
  function setSyncExp(on) { db.syncExp = !!on; save(); }

  // ---------- Rozliczenia grupowe ----------
  const groups = () => db.groups.list;
  const group = (id) => db.groups.list.find((g) => g.id === +id) || null;
  function addGroup(name, people) { const g = { id: db.groups.next++, name: String(name).trim().slice(0, 40), people: people.slice(), pnext: 1, pays: [] }; db.groups.list.unshift(g); save(); return g; }
  function removeGroup(id) { db.groups.list = db.groups.list.filter((g) => g.id !== +id); save(); }
  function addPerson(id, name) {
    const g = group(id), n = String(name || '').trim().slice(0, 30);
    if (!g || !n || g.people.some((x) => key(x) === key(n))) return false;
    g.people.push(n); save(); return true;
  }
  const personUsed = (g, p) => g.pays.some((x) => key(x.who) === key(p) || !(x.for || []).length || (x.for || []).some((k) => key(k) === key(p))) || (g.done || []).some((x) => key(x.from) === key(p) || key(x.to) === key(p));   // v23: także osoby, na które dzielono wydatek; v74 (Z7): płatność „na wszystkich” (for: []) obejmuje każdą osobę; v54.1: i z rozliczeniami
  function removePerson(id, p) { const g = group(id); if (!g || personUsed(g, p) || g.people.length <= 2) return; g.people = g.people.filter((x) => x !== p); save(); }
  function addPay(id, who, amt, what, d, forList) { const g = group(id); if (!g) return; g.pays.push({ id: g.pnext++, who, amt: r2(amt), what: String(what || '').trim().slice(0, 60), d, for: forList || [] }); save(); }
  // v23: edycja płatności – podmiana wpisu o tym samym id (kolejność id bez zmian).
  function updatePay(id, pid, who, amt, what, d, forList) { const g = group(id); if (!g) return; g.pays = g.pays.map((x) => (x.id === +pid ? { id: x.id, who, amt: r2(amt), what: String(what || '').trim().slice(0, 60), d, for: forList || [] } : x)); save(); }
  // v54.1: kwoty przeniesione do Należności / Zobowiązań i rozliczone natychmiast zapisują się jako rozliczenia w g.done
  // [{ from, to, c (grosze), kind: 'move' | 'inst', d }] i pomniejszają salda w wyliczeniu – po kolejnej płatności
  // zostaje do przeniesienia tylko różnica (wcześniej klucze „osoba|grosze” w g.moved przestawały pasować i kwota liczyła się od nowa).
  function migrateDone(g) {
    if (Array.isArray(g.done)) return;
    g.done = [];
    const me = g.me && g.people.find((p) => key(p) === key(g.me));
    if (me && Array.isArray(g.moved)) {
      const inst = g.inst || [];
      g.moved.forEach((k) => {
        const m = /^(o\|)?(.+)\|(\d+)$/.exec(k); if (!m) return;
        const who = g.people.find((p) => key(p) === m[2]); if (!who) return;
        g.done.push(m[1] ? { from: me, to: who, c: +m[3], kind: inst.indexOf(k) >= 0 ? 'inst' : 'move', d: '' } : { from: who, to: me, c: +m[3], kind: 'move', d: '' });
      });
    }
    delete g.moved; delete g.inst;
  }
  // v24: „Kim jestem w tym rozliczeniu” i przeniesienie kwot z wyliczenia do Należności / Zobowiązań (klucze w g.moved chronią przed duplikatami).
  function setMe(id, who) { const g = group(id); if (!g) return; g.me = who; save(); }
  const meOf = (g) => (g.me && g.people.some((p) => key(p) === key(g.me)) ? g.me : '');
  // Lista: najpierw rozliczone wcześniej (moved, inst – „przeniesiono ✓” / „rozliczono ✓”), potem oczekujące z bieżącego wyliczenia.
  function myTransfers(g) {
    const me = meOf(g); if (!me) return { recv: [], owe: [] };
    migrateDone(g);
    const c = calc(g), done = g.done;
    // v65 (RZ3): `i` – miejsce w g.done; „Cofnij” tylko po stronie, która utworzyła oznaczenie (starsze, bez `side` – po obu).
    const row = (x, i, who, side) => ({ who, c: x.c, moved: true, inst: x.kind === 'inst', i, undo: !x.side || x.side === side });
    const mine = (field, other, side) => done.map((x, i) => (key(x[field]) === key(me) ? row(x, i, x[other], side) : null)).filter(Boolean);
    const recv = mine('to', 'from', 'recv')
      .concat(c.tr.filter((t) => key(t.to) === key(me)).map((t) => ({ who: t.from, c: t.c, moved: false, inst: false })));
    const owe = mine('from', 'to', 'owe')
      .concat(c.tr.filter((t) => key(t.from) === key(me)).map((t) => ({ who: t.to, c: t.c, moved: false, inst: false })));
    return { recv, owe };
  }
  function markDone(g, kind, list, how, refs) {
    const me = meOf(g), T = C.todayKey();
    list.forEach((x, i) => g.done.push(Object.assign(kind === 'recv' ? { from: x.who, to: me } : { from: me, to: x.who }, { c: x.c, kind: how, d: T, side: kind }, refs ? refs(i) : {})));
  }
  function moveTransfers(id, kind) {
    const g = group(id); if (!g) return 0;
    const pend = myTransfers(g)[kind].filter((x) => !x.moved);
    const made = pend.map((x) => addDebt(kind, x.who, x.c / 100, 'Rozliczenie grupowe: ' + g.name, C.todayKey()));
    markDone(g, kind, pend, 'move', (i) => ({ debt: made[i].id })); save();
    return pend.length;
  }
  // v45 (makieta v208): rozliczenie natychmiastowe – oczekujące kwoty, które oddaję, jako jeden wydatek; bez wpisów w Zobowiązaniach.
  // Od v54.1 zapis w g.done (kind 'inst' – „rozliczono ✓”).
  function instantPending(id) { const g = group(id); if (!g) return { list: [], total: 0 }; const list = myTransfers(g).owe.filter((x) => !x.moved); return { list, total: list.reduce((a, x) => a + x.c, 0) / 100 }; }
  function settleInstant(id, expId) {
    const g = group(id); if (!g) return [];
    const pend = myTransfers(g).owe.filter((x) => !x.moved);
    markDone(g, 'owe', pend, 'inst', () => (expId ? { exp: expId } : {})); save();
    return pend;
  }
  // v65 (RZ3): co zniknie po cofnięciu oznaczenia nr i. old – rozliczenie sprzed v65 (nie wiadomo, co powstało).
  // Jeden wydatek (rozliczenie natychmiastowe) może mieć kilka oznaczeń – cofają się razem.
  function undoInfo(id, i) {
    const g = group(id), rec = g && g.done && g.done[i]; if (!rec) return null;
    const out = { rec, old: !rec.side, marks: [rec], debt: null, exp: null };
    if (out.old) return out;
    if (rec.kind === 'move') out.debt = debtById(rec.debt);
    else if (rec.exp) {
      out.marks = g.done.filter((x) => x.kind === 'inst' && x.exp === rec.exp);
      out.exp = (window.Fin && window.Fin.expenses().find((x) => x.id === rec.exp)) || null;
    }
    return out;
  }
  function undoDone(id, i) {
    const g = group(id), info = undoInfo(id, i); if (!info) return null;
    if (info.debt) settleDebts([info.debt.id]);
    if (info.exp) window.Fin.removeExpense(info.exp.id);
    g.done = g.done.filter((x) => info.marks.indexOf(x) < 0); save();
    return info;
  }
  function removePay(id, pid) { const g = group(id); if (!g) return; g.pays = g.pays.filter((p) => p.id !== +pid); save(); }
  // v23: podział każdej płatności po równo na zaznaczone osoby (`for`; puste = wszyscy uczestnicy), reszta groszy po 1 gr;
  // v65 (RZ5): najmniejsza możliwa liczba przelewów (do 20 osób z niezerowym saldem; powyżej – zachłannie jak dotąd).
  const forOf = (g, x) => { const fl = (x.for && x.for.length ? x.for : g.people).filter((k) => g.people.some((p) => key(p) === key(k))); return fl.length ? fl : g.people.slice(); };
  // Zachłannie: największy dłużnik → największy wierzyciel.
  function greedy(rows) {
    const cr = rows.filter((r) => r.bal > 0).map((r) => ({ name: r.name, v: r.bal })).sort((a, b) => b.v - a.v);
    const dbt = rows.filter((r) => r.bal < 0).map((r) => ({ name: r.name, v: -r.bal })).sort((a, b) => b.v - a.v);
    const tr = [];
    let i = 0, j = 0;
    while (i < dbt.length && j < cr.length) {
      const m = Math.min(dbt[i].v, cr[j].v);
      tr.push({ from: dbt[i].name, to: cr[j].name, c: m });
      dbt[i].v -= m; cr[j].v -= m;
      if (dbt[i].v === 0) i++;
      if (cr[j].v === 0) j++;
    }
    return tr;
  }
  // Liczba przelewów = liczba osób − liczba rozłącznych grup o sumie sald 0; szukamy podziału na najwięcej takich grup
  // (programowanie dynamiczne po podzbiorach). Ostatni wynik zapamiętany – ekran liczy wyliczenie kilka razy.
  const MAX_EXACT = 20;
  let memo = { k: '', groups: null };
  function zeroGroups(v) {
    const k = v.join(',');
    if (memo.k === k) return memo.groups;
    const n = v.length, size = 1 << n, sum = new Float64Array(size), dp = new Uint8Array(size);
    for (let m = 1; m < size; m++) {
      const low = m & -m;
      sum[m] = sum[m ^ low] + v[31 - Math.clz32(low)];
      let best = 0;
      for (let r = m; r; r &= r - 1) { const x = dp[m ^ (r & -r)]; if (x > best) best = x; }
      dp[m] = best + (sum[m] === 0 ? 1 : 0);
    }
    const groups = [];
    let m = size - 1, cur = [];
    while (m) {
      if (sum[m] === 0 && cur.length) { groups.push(cur); cur = []; }
      const want = dp[m] - (sum[m] === 0 ? 1 : 0);
      let r = m;
      while (dp[m ^ (r & -r)] !== want) r &= r - 1;
      cur.push(31 - Math.clz32(r & -r)); m ^= r & -r;
    }
    if (cur.length) groups.push(cur);
    memo = { k, groups };
    return groups;
  }
  function transfers(rows) {
    const nz = rows.filter((r) => r.bal !== 0), simple = greedy(nz);
    if (nz.length < 4 || nz.length > MAX_EXACT) return simple;
    const groups = zeroGroups(nz.map((r) => r.bal));
    if (nz.length - groups.length >= simple.length) return simple;   // dotychczasowy wynik jest już najkrótszy
    return [].concat(...groups.map((g) => greedy(g.slice().sort((a, b) => a - b).map((i) => nz[i])))).sort((a, b) => b.c - a.c);
  }
  function calc(g) {
    const idx = {};
    g.people.forEach((p, i) => { idx[key(p)] = i; });
    const paid = g.people.map(() => 0), owe = g.people.map(() => 0);
    g.pays.forEach((x) => {
      const c = Math.round(x.amt * 100), pi = idx[key(x.who)];
      if (pi !== undefined) paid[pi] += c;
      const fl = forOf(g, x).map((k) => idx[key(k)]);
      const base = Math.floor(c / fl.length), rem = c % fl.length;
      fl.forEach((k, jj) => { owe[k] += base + (jj < rem ? 1 : 0); });
    });
    const totalC = paid.reduce((a, b) => a + b, 0);
    // v54.1: rozliczenia poza grupą (przeniesione / natychmiastowe) działają jak przelew „from → to”
    const sett = g.people.map(() => 0);
    (g.done || []).forEach((x) => { const a = idx[key(x.from)], b = idx[key(x.to)]; if (a === undefined || b === undefined) return; sett[a] += x.c; sett[b] -= x.c; });
    const rows = g.people.map((p, i) => ({ name: p, paid: paid[i], share: owe[i], settled: sett[i], bal: paid[i] - owe[i] + sett[i] }));
    const tr = transfers(rows);
    return { rows, tr, totalC };
  }

  // ---------- Kopia ----------
  const exportData = () => JSON.parse(JSON.stringify(db));
  function importData(d) {
    if (!d || !d.debts || !d.groups) throw new Error('Plik nie zawiera rozliczeń.');
    const oldOwe = debts('owe').map((e) => e.who);
    db = norm(JSON.parse(JSON.stringify(d))); save();
    // Majątek: zobowiązania z kopii (i usunięcie tych, których w kopii nie ma).
    const all = {}; oldOwe.concat(debts('owe').map((e) => e.who)).forEach((w) => { all[key(w)] = w; });
    Object.keys(all).forEach((k) => syncLiab(all[k]));
  }
  // v76 (D1): sprawdzenie bez zapisu
  function checkData(d) {
    if (!d || !d.debts || !d.groups) throw new Error('Plik nie zawiera rozliczeń.');
    norm(JSON.parse(JSON.stringify(d)));
  }
  const summary = () => db.debts.list.length + ' ' + C.plural(db.debts.list.length, 'wpis', 'wpisy', 'wpisów') + ' należności i zobowiązań, ' +
    db.groups.list.length + ' ' + C.plural(db.groups.list.length, 'rozliczenie grupowe', 'rozliczenia grupowe', 'rozliczeń grupowych');

  window.Settle = { load, key, debts, sum, addDebt, setDue, settleDebts, debtById, dueTitle, syncExp, setSyncExp, instantPending, settleInstant, undoInfo, undoDone, updateDebt, owedBy, reconcileLiabs, parseAmt, sortOwn, moveDebt, suggestPeople, liabId, groups, group, addGroup, removeGroup, addPerson, removePerson, personUsed, addPay, updatePay, removePay, setMe, meOf, myTransfers, moveTransfers, calc, forOf, exportData, importData, checkData, summary };
})();
