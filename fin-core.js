/* MyLife – moduł Finanse: majątek (aktywa, zobowiązania, historia), wydatki z kategoriami, przychody, wynik.
   Dane tylko na telefonie (localStorage, klucz „mylife.fin.v1”). Waluta wyłącznie PLN. Start bez danych (decyzja właściciela). */
(function () {
  'use strict';
  const C = window.Core;
  const KEY = 'mylife.fin.v1';
  // Kategorie jak w makiecie (decyzja właściciela z 22.10.2026).
  const CATS = [
    { id: 'food', name: 'Jedzenie', color: '#52DB95' },
    { id: 'home', name: 'Dom i rachunki', color: '#6FB1FF' },
    { id: 'trans', name: 'Transport', color: '#FFC93E' },
    { id: 'health', name: 'Zdrowie', color: '#FF9CC8' },
    { id: 'fun', name: 'Rozrywka', color: '#B79CFF' },
    { id: 'cloth', name: 'Ubrania', color: '#FF8566' },
    { id: 'other', name: 'Inne', color: '#93A1B2' }
  ];
  const ICATS = [
    { id: 'sal', name: 'Wynagrodzenie', color: '#52DB95' },
    { id: 'bon', name: 'Premia', color: '#6FB1FF' },
    { id: 'inv', name: 'Inwestycje i odsetki', color: '#FFC93E' },
    { id: 'oth', name: 'Inne', color: '#B79CFF' }
  ];
  const NONE = { id: 'none', name: 'Bez kategorii', color: '#8896A8' };
  // Paleta 32 kolorów kategorii (v10, jak w makiecie).
  const PAL = ['#7BE0A0', '#5BD0E8', '#F2B94B', '#FF9CC8', '#B79CFF', '#FF8F73', '#93A1B2', '#8FD14F', '#4FC3B8', '#6FA8FF', '#E58BE8', '#FFC27A', '#C8E26B', '#FF7A90', '#9AD1F0', '#D2B48C',
    '#3FD6A8', '#A5E86B', '#E8D44D', '#FFA24D', '#FF6F6F', '#F27BB5', '#C792EA', '#8E9BFF', '#4DA3FF', '#4DD0E1', '#80CBC4', '#B5C99A', '#E6B8A2', '#BCAAA4', '#CFD8DC', '#9FA8DA'];
  // Pierwszy kolor nieużyty przez własne kategorie; gdy wszystkie zajęte – cyklicznie.
  const freeColors = () => { const used = db.cats.custom.map((c) => c.color); return PAL.filter((p) => used.indexOf(p) < 0); };
  const nextColor = () => freeColors()[0] || PAL[db.cats.custom.length % PAL.length];

  const empty = () => ({ version: 1, exp: [], inc: [], worth: { items: [], hist: [] }, cats: { mode: 'default', custom: [] }, cush: { monthly: 0, months: 6, items: [] }, emer: { items: [] }, goals: [], inv: [], invGoals: [], plan: { m: {}, y: {}, order: [] }, invRet: { links: [] } });
  let db = empty();
  const id = (p) => p + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
  const r2 = (n) => Math.round(n * 100) / 100;

  function load() {
    try {
      const raw = localStorage.getItem(KEY);
      if (raw) { const p = JSON.parse(raw); if (p && Array.isArray(p.exp)) db = norm(p); }
    } catch (e) { console.warn('Finanse: nie udało się wczytać danych', e); }
  }
  function norm(p) {
    const d = Object.assign(empty(), p);
    d.worth = Object.assign({ items: [], hist: [] }, d.worth || {});
    d.cats = Object.assign({ mode: 'default', custom: [] }, d.cats || {});
    d.cush = Object.assign({ monthly: 0, months: 6, items: [] }, d.cush || {});
    d.emer = { items: (d.emer && Array.isArray(d.emer.items)) ? d.emer.items : [] };   // v93 (Finanse 1): Emerytura; starsze dane i kopie bez pola dostają pustą listę (bez migracji)
    ['goals', 'inv', 'invGoals'].forEach((k) => { if (!Array.isArray(d[k])) d[k] = []; });   // v19: cele i inwestycje
    d.invRet = { links: (d.invRet && Array.isArray(d.invRet.links)) ? d.invRet.links : [] };   // v37: zwrot z inwestycji (aktywo ↔ cele)
    const hadY = !!(d.plan && d.plan.y && typeof d.plan.y === 'object');
    d.plan = { m: (d.plan && d.plan.m && typeof d.plan.m === 'object') ? d.plan.m : {}, y: hadY ? d.plan.y : {}, order: (d.plan && Array.isArray(d.plan.order)) ? d.plan.order : [] };
    // v52 (makieta FinPlan): osobny plan roku wpisywany dla kategorii. Przy pierwszym uruchomieniu plan roku = suma dotychczasowych planów miesięcy (bez utraty wartości).
    if (!hadY) Object.keys(d.plan.m).forEach((k) => { const y = k.slice(0, 4), b = d.plan.m[k] || {}; d.plan.y[y] = d.plan.y[y] || {}; Object.keys(b).forEach((cid) => { d.plan.y[y][cid] = Math.round(((d.plan.y[y][cid] || 0) + b[cid]) * 100) / 100; }); });   // v27: planer wydatków (plany miesięczne); v28: kolejność kategorii
    // v10: własne kategorie z powtórzonym kolorem (stara paleta 8 kolorów) dostają pierwszy wolny kolor – decyzja właściciela.
    if (!d.cats.recolored) {
      const seen = [];
      d.cats.custom.forEach((c) => {
        if (seen.indexOf(c.color) >= 0 || PAL.indexOf(c.color) < 0) { const f = PAL.find((p) => seen.indexOf(p) < 0 && !d.cats.custom.some((x) => x !== c && x.color === p)); if (f) c.color = f; }
        seen.push(c.color);
      });
      d.cats.recolored = true;
    }
    return d;
  }
  const listeners = [];   // v67: Cele odświeżają mierniki po zapisie
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(db)); }
    catch (e) { C.saveError('finansów', e); }
    listeners.forEach((f) => { try { f(); } catch (e) {} });
  }

  // ---------- Formatowanie ----------
  // v10: kwoty zawsze z groszami („100,00 zł”).
  function money(n) {
    const neg = n < 0 && r2(n) !== 0, a = Math.abs(r2(n));
    const [i, f] = a.toFixed(2).split('.');
    return (neg ? '−' : '') + i.replace(/\B(?=(\d{3})+(?!\d))/g, ' ') + ',' + f + ' zł';
  }
  const signed = (n) => (n > 0 ? '+' : '') + money(n);
  // v68 (N8): ścisły zapis kwot jak w Rozliczeniach i w Cele (1234, 1234,5, 1234,56): cyfry, spacje, jeden przecinek lub kropka
  // i najwyżej dwie cyfry po nim. Inny zapis (np. „1.000,50”, „1,5,5”, „12,345”) to null – nic nie jest cicho przeliczane.
  const blank = (t) => String(t == null ? '' : t).replace(/\s/g, '') === '';
  const parseStrict = (t) => { const s = String(t == null ? '' : t).replace(/\s/g, ''); return /^\d+([.,]\d{1,2})?$/.test(s) ? r2(parseFloat(s.replace(',', '.'))) : null; };
  const parseAmt = (t) => { const v = parseStrict(t); return v !== null && v > 0 ? v : 0; };
  const DOWS = ['niedz.', 'pon.', 'wt.', 'śr.', 'czw.', 'pt.', 'sob.'];
  const dlabel = (k) => { const d = C.parse(k); return DOWS[d.getDay()] + ' ' + C.dmy(k); };
  const dlabelY = (k) => dlabel(k);   // v22: data zawsze z rokiem (DD.MM.RRRR)
  const sum = (arr) => r2(arr.reduce((t, e) => t + e.amt, 0));

  // ---------- Kategorie wydatków ----------
  const catMode = () => db.cats.mode;
  const customCats = () => db.cats.custom;
  const activeCats = () => (db.cats.mode === 'custom' ? db.cats.custom : CATS);
  // Wydatki zachowują swoją kategorię po zmianie trybu; usunięta własna kategoria = „Bez kategorii”.
  const catOf = (cid) => CATS.find((c) => c.id === cid) || db.cats.custom.find((c) => c.id === cid) || NONE;
  const icatOf = (cid) => ICATS.find((c) => c.id === cid) || ICATS[ICATS.length - 1];
  function setCatMode(m) { db.cats.mode = m === 'custom' ? 'custom' : 'default'; save(); }
  function addCustomCat(name, color) {
    const nm = String(name || '').trim().slice(0, 24);
    if (!nm) return 'Wpisz nazwę kategorii.';
    if (db.cats.custom.some((c) => c.name.toLocaleLowerCase('pl') === nm.toLocaleLowerCase('pl'))) return 'Taka kategoria już istnieje.';
    const free = freeColors();
    db.cats.custom.push({ id: id('c'), name: nm, color: color && free.indexOf(color) >= 0 ? color : nextColor() });
    save(); return '';
  }
  function removeCustomCat(cid) { db.cats.custom = db.cats.custom.filter((c) => c.id !== cid); save(); }

  // ---------- Wydatki ----------
  const expenses = () => db.exp;
  // v57 (R17): wydatek może pomniejszyć aktywo z Majątku („Płatność z”). Wydatek zapamiętuje pay = { aid, cut }:
  // identyfikator aktywa i dokładnie odjętą kwotę (aktywo nie schodzi poniżej zera – przy za małym saldzie cut < amt).
  const assetById = (aid) => db.worth.items.find((i) => i.id === aid && i.type === 'a') || null;
  // Zmiana wartości aktywa o delta (ujemna – wydatek, dodatnia – zwrot), jeden wpis historii; zwraca faktyczną zmianę.
  function adjAsset(aid, delta, note) {
    const it = assetById(aid); if (!it || !delta) return 0;
    const old = it.val, nv = r2(Math.max(0, old + delta)); if (nv === old) return 0;
    it.val = nv;
    pushHist(note + ' (' + it.name + ': ' + money(old) + ' → ' + money(nv) + ')', hx('upd', it, old, nv));
    return r2(nv - old);
  }
  const expLabel = (e) => e.desc || catOf(e.cat).name;
  // list: [{ date, desc, amt, cat, from? }] – „Zapisz wszystkie”: jeden wpis historii na aktywo
  function addExpenses(list) {
    const add = list.map((e) => ({ id: id('e'), date: e.date, desc: String(e.desc || '').trim(), amt: r2(e.amt), cat: e.cat, _from: e.from || '' }));
    const by = {};
    add.forEach((e) => { if (e._from && assetById(e._from)) (by[e._from] = by[e._from] || []).push(e); });
    Object.keys(by).forEach((aid) => {
      const g = by[aid], it = assetById(aid); let left = it.val;
      g.forEach((e) => { const c = r2(Math.min(left, e.amt)); left = r2(left - c); e.pay = { aid, cut: c }; });
      const tot = r2(g.reduce((t, e) => t + e.pay.cut, 0));
      const note = g.length === 1 ? 'Wydatek: ' + expLabel(g[0]) : 'Wydatki (' + g.length + '): ' + g.map(expLabel).join(', ').slice(0, 80);
      if (tot > 0) adjAsset(aid, -tot, note);
    });
    add.forEach((e) => { delete e._from; });
    db.exp = db.exp.concat(add); save(); return add;
  }
  // v28: edycja wydatku (data, opis, kwota, kategoria) – ten sam id; v57: e.from – aktywo („” = nie zmieniaj majątku,
  // undefined = bez zmiany powiązania). Zmiana kwoty lub aktywa koryguje różnicę, sama data / opis / kategoria – nie.
  function updateExpense(eid, e) {
    const x = db.exp.find((y) => y.id === eid); if (!x) return null;
    const out = { id: x.id, date: e.date, desc: String(e.desc || '').trim(), amt: r2(e.amt), cat: e.cat };
    const old = x.pay || null, nf = e.from === undefined ? (old ? old.aid : '') : (e.from || '');
    const lbl = expLabel(out);
    if (old && !assetById(old.aid)) {   // aktywo usunięte – bez zwrotu
      if (e.from === undefined || nf === old.aid) out.pay = old;
      else if (nf && assetById(nf)) { const c = -adjAsset(nf, -out.amt, 'Wydatek: ' + lbl); out.pay = { aid: nf, cut: c }; }
    } else if (old && nf === old.aid) {
      const it = assetById(nf), avail = r2(it.val + old.cut), c = r2(Math.min(avail, out.amt));
      if (c !== old.cut) adjAsset(nf, r2(old.cut - c), 'Korekta wydatku: ' + lbl);
      out.pay = { aid: nf, cut: c };
    } else {
      if (old && old.cut) adjAsset(old.aid, old.cut, 'Zwrot: ' + lbl);
      if (nf && assetById(nf)) { const c = -adjAsset(nf, -out.amt, 'Wydatek: ' + lbl); out.pay = { aid: nf, cut: c }; }
    }
    db.exp = db.exp.map((y) => (y.id === eid ? out : y)); save(); return out;
  }
  // Usunięcie zwraca odjętą kwotę do aktywa („Zwrot: …”); „Cofnij” odejmuje ją ponownie.
  function removeExpense(eid) {
    const e = db.exp.find((x) => x.id === eid); if (!e) return null;
    db.exp = db.exp.filter((x) => x.id !== eid);
    if (e.pay && e.pay.cut && assetById(e.pay.aid)) adjAsset(e.pay.aid, e.pay.cut, 'Zwrot: ' + expLabel(e));
    save(); return e;
  }
  function restoreExpense(e) {
    if (!e || db.exp.some((x) => x.id === e.id)) return;
    if (e.pay && assetById(e.pay.aid)) e.pay = { aid: e.pay.aid, cut: -adjAsset(e.pay.aid, -e.pay.cut, 'Wydatek: ' + expLabel(e)) };
    db.exp.push(e); save();
  }
  const payState = (e) => (!e || !e.pay ? null : assetById(e.pay.aid) ? { aid: e.pay.aid, cut: e.pay.cut, name: assetById(e.pay.aid).name } : { aid: e.pay.aid, cut: e.pay.cut, gone: true });
  // Zapamiętany wybór pola „Płatność z” (wspólny dla wszystkich okien wydatku; „” = Nie zmieniaj majątku)
  const SF = 'mylife.fin.spendfrom.v1';
  function spendFrom() { let v = ''; try { v = localStorage.getItem(SF) || ''; } catch (e) {} return assetById(v) ? v : ''; }
  function setSpendFrom(v) { try { localStorage.setItem(SF, v || ''); } catch (e) {} }
  const assets = () => db.worth.items.filter((i) => i.type === 'a');
  const expIn = (a, b) => db.exp.filter((e) => e.date >= a && e.date <= b);

  // ---------- Przychody ----------
  const incomes = () => db.inc;
  function addIncome(e) { const x = { id: id('i'), date: e.date, cat: e.cat, desc: String(e.desc || '').trim(), amt: r2(e.amt) }; db.inc.push(x); save(); return x; }
  // v28: edycja przychodu (data, kategoria, opis, kwota)
  function updateIncome(iid, e) { let out = null; db.inc = db.inc.map((x) => (x.id === iid ? (out = { id: x.id, date: e.date, cat: e.cat, desc: String(e.desc || '').trim(), amt: r2(e.amt) }) : x)); save(); return out; }
  function removeIncome(iid) { const e = db.inc.find((x) => x.id === iid); db.inc = db.inc.filter((x) => x.id !== iid); save(); return e || null; }
  function restoreIncome(e) { if (e && !db.inc.some((x) => x.id === e.id)) { db.inc.push(e); save(); } }
  const incIn = (a, b) => db.inc.filter((e) => e.date >= a && e.date <= b);
  function result(a, b) { const inc = sum(incIn(a, b)), exp = sum(expIn(a, b)); return { inc, exp, res: r2(inc - exp) }; }

  // ---------- Majątek ----------
  const items = () => db.worth.items;
  const hist = () => db.worth.hist;
  const netOf = (list) => r2(list.reduce((t, i) => t + (i.type === 'a' ? i.val : -i.val), 0));
  const net = () => netOf(db.worth.items);
  const sumType = (t) => r2(db.worth.items.filter((i) => i.type === t).reduce((a, i) => a + i.val, 0));
  // Każda zmiana dopisuje wpis historii (data dziś, majątek netto po zmianie, opis) – od v10 także pozycja
  // i wartości przed/po (kind: add|upd|del, iid, iname, ity, from, to) dla filtra historii.
  const pushHist = (note, x) => db.worth.hist.push(Object.assign({ d: C.todayKey(), net: net(), note }, x || {}));
  const hx = (kind, it, from, to) => ({ kind, iid: it.id, iname: it.name, ity: it.type, from: r2(from), to: r2(to) });
  function addItem(type, name, val, noSave) {
    const it = { id: id('w'), type: type === 'l' ? 'l' : 'a', name: String(name).trim().slice(0, 40), val: r2(val) };
    db.worth.items.push(it);
    pushHist('Dodano ' + (it.type === 'a' ? 'aktywo' : 'zobowiązanie') + ': ' + it.name, hx('add', it, 0, it.val));
    if (!noSave) save();
    return it;
  }
  function updateItem(wid, val) {
    const it = db.worth.items.find((i) => i.id === wid); if (!it) return;
    const old = it.val; it.val = r2(val);
    if (old === it.val) return;
    pushHist('Aktualizacja: ' + it.name + ' (' + money(old) + ' → ' + money(it.val) + ')', hx('upd', it, old, it.val));
    save();
  }
  function removeItem(wid) {
    const it = db.worth.items.find((i) => i.id === wid); if (!it) return;
    db.worth.items = db.worth.items.filter((i) => i.id !== wid);
    db.cush.items = db.cush.items.filter((k) => k.aid !== wid);   // usunięte aktywo znika też z poduszki
    db.emer.items = db.emer.items.filter((k) => k.aid !== wid);   // v93: i z emerytury
    db.invRet.links = db.invRet.links.filter((l) => l.aid !== wid);   // v37: i z powiązań zwrotu z inwestycji
    db.goals.forEach((g) => { if (g.aid === wid) { g.saved = r2(it.val); delete g.aid; } });   // v44: cel zostaje z ostatnią wartością, bez powiązania
    pushHist('Usunięto pozycję: ' + it.name, hx('del', it, it.val, 0));
    save();
  }
  // v78 (Finanse 1): nowe miejsce pozycji wśród pozycji tego samego rodzaju; miejsca drugiego rodzaju zostają.
  // Zmienia tylko kolejność tablicy (bez nowych pól i bez wpisu historii).
  function moveItem(wid, to) {
    const it = db.worth.items.find((i) => i.id === wid); if (!it) return false;
    const list = db.worth.items.filter((i) => i.type === it.type), from = list.indexOf(it);
    if (to < 0 || to >= list.length || to === from) return false;
    list.splice(from, 1); list.splice(to, 0, it);
    let n = 0;
    db.worth.items = db.worth.items.map((i) => (i.type === it.type ? list[n++] : i));
    save(); return true;
  }
  // v78 (Finanse 2): zmiana nazwy (nie dla pozycji z Rozliczeń – ich nazwę ustawia liabSync).
  // Wpis `ren` jest w historii zmian, ale nie na wykresie (histDays).
  function renameItem(wid, name) {
    const it = db.worth.items.find((i) => i.id === wid); if (!it || /^dbt_/.test(it.id)) return;
    const n = String(name).trim().slice(0, 40), old = it.name; if (!n || n === old) return;
    it.name = n;
    pushHist('Zmiana nazwy: ' + old + ' → ' + n, { kind: 'ren', iid: it.id, iname: n, ity: it.type });
    save();
  }
  // v21: zobowiązanie z modułu Rozliczenia – jedna pozycja na osobę (id `dbt_…`), kwota = suma zobowiązań wobec tej osoby.
  // Brak pozycji → „Dodano zobowiązanie: Imię”; zmiana kwoty → „Aktualizacja: …”; suma 0 → usunięcie pozycji (jak w makiecie).
  function liabSync(iid, who, total) {
    const name = ('Zobowiązanie: ' + String(who).trim()).slice(0, 40), it = db.worth.items.find((i) => i.id === iid);
    total = r2(total);
    if (total > 0 && !it) {
      const n = { id: iid, type: 'l', name, val: total };
      db.worth.items.push(n);
      pushHist('Dodano zobowiązanie: ' + String(who).trim(), hx('add', n, 0, total)); save();
    } else if (total > 0) {
      it.name = name;
      if (it.val !== total) updateItem(iid, total); else save();
    } else if (it) removeItem(iid);
  }
  // Wykres: jeden punkt na dzień (ostatnia wartość dnia).
  function histDays() {
    const out = [];
    db.worth.hist.forEach((h) => { if (h.kind === 'ren') return; if (out.length && out[out.length - 1].d === h.d) out[out.length - 1] = h; else out.push(h); });
    return out;
  }
  // Wpisy dotyczące danej pozycji (starsze wpisy bez pozycji – po nazwie w opisie); tylko z wartościami przed/po.
  const itemHist = (it) => db.worth.hist.filter((h) => (h.iid ? h.iid === it.id : h.note.indexOf(': ' + it.name) >= 0) && (h.to !== undefined || h.kind === 'ren'));

  // ---------- Poduszka bezpieczeństwa (v10) ----------
  // Cel = kwota miesięczna × liczba miesięcy. Składniki to aktywa z Majątku (kwota zapisana tylko w Majątku) z udziałem w %.
  const cush = () => db.cush;
  const cushTarget = () => r2(db.cush.monthly * db.cush.months);
  const cushComps = () => db.cush.items.map((k) => ({ k, a: db.worth.items.find((i) => i.id === k.aid && i.type === 'a') })).filter((x) => x.a);
  const cushSum = () => r2(cushComps().reduce((t, x) => t + x.a.val, 0));
  const cushPctSum = () => Math.round(cushComps().reduce((t, x) => t + x.k.pct, 0) * 10) / 10;
  const inCush = (aid) => db.cush.items.some((k) => k.aid === aid);
  function setCushGoal(monthly, months) { db.cush.monthly = r2(monthly); db.cush.months = Math.round(months); save(); }
  function cushAddNew(name, amt, pct) {
    const it = addItem('a', name, amt, true);
    db.cush.items.push({ id: id('k'), aid: it.id, pct });
    save(); return it;
  }
  function cushLink(aid, pct) { if (!inCush(aid) && !inEmer(aid)) { db.cush.items.push({ id: id('k'), aid, pct }); save(); } }
  function cushUpdate(kid, amt, pct) {
    const k = db.cush.items.find((x) => x.id === kid); if (!k) return;
    k.pct = pct;
    const a = db.worth.items.find((i) => i.id === k.aid);
    if (a && r2(amt) !== a.val) updateItem(a.id, amt);   // zapis kwoty w Majątku (wpis historii i punkt wykresu)
    save();
  }
  function cushRemove(kid) { db.cush.items = db.cush.items.filter((x) => x.id !== kid); save(); }

  // ---------- Emerytura (v93, Finanse 1) ----------
  // Składnik to aktywo z Majątku w całości (bez udziału %); suma = suma kwot składników. Bez celu i paska. Kwota jest zapisana tylko w Majątku.
  // „Jedno aktywo = jedno przeznaczenie”: aktywo emerytury nie może być w Poduszce ani przy celu finansowym, i odwrotnie.
  const emerComps = () => db.emer.items.map((k) => ({ k, a: db.worth.items.find((i) => i.id === k.aid && i.type === 'a') })).filter((x) => x.a);
  const emerSum = () => r2(emerComps().reduce((t, x) => t + x.a.val, 0));
  const inEmer = (aid) => db.emer.items.some((k) => k.aid === aid);
  const emerFreeAssets = () => db.worth.items.filter((i) => i.type === 'a' && !inCush(i.id) && !inEmer(i.id) && !db.goals.some((g) => g.aid === i.id));
  function emerAddNew(name, amt) {
    const it = addItem('a', name, amt, true);
    db.emer.items.push({ id: id('e'), aid: it.id });
    save(); return it;
  }
  function emerLink(aid) {
    if (!emerFreeAssets().some((i) => i.id === aid)) return false;
    db.emer.items.push({ id: id('e'), aid }); save(); return true;
  }
  function emerUpdate(eid, amt) {
    const k = db.emer.items.find((x) => x.id === eid); if (!k) return;
    const a = db.worth.items.find((i) => i.id === k.aid);
    if (a && r2(amt) !== a.val) updateItem(a.id, amt);   // zapis kwoty w Majątku (wpis historii i punkt wykresu)
    save();
  }
  function emerRemove(eid) { db.emer.items = db.emer.items.filter((x) => x.id !== eid); save(); }

  // ---------- Cele (v19, makieta FinGoals) – kwota „odłożono” wpisywana ręcznie ----------
  // v44 (makieta v205): cel może być powiązany z jednym aktywem z Majątku (`aid`) – „odłożono” = wartość aktywa, zmiana w obie strony.
  const assetOf = (aid) => (aid ? db.worth.items.find((i) => i.id === aid && i.type === 'a') || null : null);
  const goals = () => db.goals.map((g) => { const a = assetOf(g.aid); return a ? Object.assign({}, g, { saved: a.val, asset: a }) : g; });
  const goalOf = (aid) => db.goals.find((g) => g.aid === aid && assetOf(g.aid)) || null;
  // Aktywa wolne do powiązania: nie w Poduszce i nie przy innym celu (jedno aktywo = jeden cel).
  const goalFreeAssets = (gid) => db.worth.items.filter((i) => i.type === 'a' && !inCush(i.id) && !inEmer(i.id) && !db.goals.some((g) => g.aid === i.id && g.id !== gid));
  function goalSave(g) {
    const a = inEmer(g.aid) ? null : assetOf(g.aid);   // v93: aktywo emerytury nie może być przy celu
    const e = { id: g.id || id('g'), name: String(g.name).trim().slice(0, 40), target: r2(g.target), saved: r2(g.saved || 0) };
    if (a) e.aid = a.id;
    if (g.id && db.goals.some((x) => x.id === g.id)) db.goals = db.goals.map((x) => (x.id === g.id ? e : x)); else db.goals.push(e);
    if (a && a.val !== e.saved) updateItem(a.id, e.saved);   // zapis kwoty w Majątku (wpis historii „Aktualizacja: …” i punkt wykresu)
    save(); return e;
  }
  function goalRemove(gid) { db.goals = db.goals.filter((x) => x.id !== gid); save(); }
  // Łączna realizacja: nadwyżki ponad cel nie zawyżają sumy.
  function goalsTotal() {
    const L = goals(), t = r2(L.reduce((a, g) => a + g.target, 0)), s = r2(L.reduce((a, g) => a + Math.min(g.saved, g.target), 0));
    return { target: t, saved: s, pct: t > 0 ? s / t * 100 : 0, done: L.filter((g) => g.saved >= g.target).length };
  }

  // ---------- Inwestycje (v19, makieta FinInvest) – osobny rejestr, nie wpływa na wydatki, wynik ani majątek (decyzja właściciela) ----------
  const INV_DEF = ['ETF', 'Obligacje', 'Akcje', 'Złoto', 'Kryptowaluty', 'Nieruchomości', 'Lokata', 'Fundusze inwestycyjne'];
  const gkey = (t) => String(t || '').trim().toLocaleLowerCase('pl');
  const invs = () => db.inv.slice();
  const invIn = (a, b) => db.inv.filter((e) => e.d >= a && e.d <= b);
  function invSave(e) {
    const x = { id: e.id || id('v'), amt: r2(e.amt), goal: String(e.goal).trim().slice(0, 30), d: e.d };
    if (e.id && db.inv.some((y) => y.id === e.id)) db.inv = db.inv.map((y) => (y.id === e.id ? x : y)); else db.inv.push(x);
    save(); return x;
  }
  function invRemove(vid) { db.inv = db.inv.filter((x) => x.id !== vid); save(); }
  const invGoals = () => db.invGoals.slice();
  // Własny cel: duplikat (bez rozróżniania wielkości liter) wybiera istniejący – zwraca nazwę do wyboru.
  function invGoalAdd(name) {
    const nm = String(name || '').trim().slice(0, 30); if (!nm) return '';
    const ex = invGoalOpts().find((o) => o.k === gkey(nm));
    if (ex) return ex.name;
    db.invGoals.push(nm); save(); return nm;
  }
  function invGoalRemove(name) { db.invGoals = db.invGoals.filter((x) => gkey(x) !== gkey(name)); save(); }
  // Lista wyboru: domyślne, własne, z istniejących wpisów (bez powtórzeń).
  function invGoalOpts() {
    const out = [], seen = {};
    const add = (n, tag) => { const k = gkey(n); if (k && !seen[k]) { seen[k] = 1; out.push({ k, name: String(n).trim(), tag }); } };
    INV_DEF.forEach((n) => add(n, 'domyślny')); db.invGoals.forEach((n) => add(n, 'własny')); db.inv.forEach((e) => add(e.goal, 'z wpisów'));
    return out;
  }
  // Stałe kolory celów (kolejność alfabetyczna wszystkich celów z wpisów).
  const INV_PAL = ['#F2B94B', '#5BD0E8', '#7BE0A0', '#FF8F73', '#B79CFF', '#FF9CC8', '#93A1B2', '#8FD14F'];
  function invColors() {
    const names = {};
    db.inv.forEach((e) => { const k = gkey(e.goal); if (!names[k]) names[k] = e.goal.trim(); });
    const keys = Object.keys(names).sort();
    return { names, color: (k) => INV_PAL[Math.max(0, keys.indexOf(k)) % INV_PAL.length] };
  }

  // ---------- Zwrot z inwestycji (v37, makieta v183/v184) ----------
  // Powiązanie = aktywo z Majątku + cele inwestycji (klucze `gkey`; jeden cel tylko przy jednym aktywie).
  // Zysk/strata = wartość aktywa − suma wszystkich wpłat na wybrane cele (bez względu na okres).
  const retLinks = () => db.invRet.links.slice();
  const retInvested = (goals) => r2(db.inv.filter((e) => goals.indexOf(gkey(e.goal)) >= 0).reduce((t, e) => t + e.amt, 0));
  function retComps() {
    return db.invRet.links.map((l) => ({ l, a: db.worth.items.find((i) => i.id === l.aid && i.type === 'a') })).filter((x) => x.a)
      .map((x) => { const inv = retInvested(x.l.goals); return Object.assign(x, { inv, gain: r2(x.a.val - inv) }); });
  }
  function retSave(o) {   // { id?, aid, goals }
    const goals = (o.goals || []).map(gkey).filter((k, i, a) => k && a.indexOf(k) === i);
    if (o.id && db.invRet.links.some((l) => l.id === o.id)) db.invRet.links = db.invRet.links.map((l) => (l.id === o.id ? { id: l.id, aid: l.aid, goals } : l));
    else db.invRet.links.push({ id: id('r'), aid: o.aid, goals });
    save();
  }
  function retRemove(rid) { db.invRet.links = db.invRet.links.filter((l) => l.id !== rid); save(); }

  // ---------- Kopia ----------
  const exportData = () => JSON.parse(JSON.stringify(db));
  function importData(d) {
    if (!d || !Array.isArray(d.exp)) throw new Error('Plik nie zawiera danych finansów.');
    db = norm(d); save();
  }
  // v76 (D1): sprawdzenie bez zapisu
  function checkData(d) {
    if (!d || !Array.isArray(d.exp)) throw new Error('Plik nie zawiera danych finansów.');
    norm(JSON.parse(JSON.stringify(d)));
  }
  const summary = () => db.exp.length + ' ' + C.plural(db.exp.length, 'wydatek', 'wydatki', 'wydatków') + ', ' +
    db.inc.length + ' ' + C.plural(db.inc.length, 'przychód', 'przychody', 'przychodów') + ', ' +
    db.worth.items.length + ' ' + C.plural(db.worth.items.length, 'pozycja', 'pozycje', 'pozycji') + ' majątku' +
    (db.goals.length ? ', ' + db.goals.length + ' ' + C.plural(db.goals.length, 'cel', 'cele', 'celów') : '') +
    (db.inv.length ? ', ' + db.inv.length + ' ' + C.plural(db.inv.length, 'inwestycja', 'inwestycje', 'inwestycji') : '') +
    (Object.keys(db.plan.m).length ? ', plan wydatków: ' + Object.keys(db.plan.m).length + ' ' + C.plural(Object.keys(db.plan.m).length, 'miesiąc', 'miesiące', 'miesięcy') : '');

  // ---------- Planer wydatków (v27, makieta FinPlan 03.11.2026) ----------
  // db.plan.m = { 'RRRR-MM': { <id kategorii>: kwota } }, db.plan.y = { 'RRRR': { <id kategorii>: kwota } } – od v52 plan roku wpisywany osobno (makieta).
  const planMonth = (ym) => db.plan.m[ym] || {};
  const planKeys = () => Object.keys(db.plan.m).concat(Object.keys(db.plan.y || {}));   // v71 (N23): miesiące i lata z planem (eksport)
  const planYear = (y) => (db.plan.y || {})[String(y)] || {};
  function planSet(key, cid, v) {
    if (!db.plan.y) db.plan.y = {};
    const grp = String(key).length === 4 ? db.plan.y : db.plan.m;
    const b = Object.assign({}, grp[key] || {});
    if (v > 0) b[cid] = r2(v); else delete b[cid];
    if (Object.keys(b).length) grp[key] = b; else delete grp[key];
    save();
  }
  // v28: jedna kolejność kategorii dla wszystkich miesięcy i roku; nowe kategorie na końcu
  function planOrder() { const ids = activeCats().map((c) => c.id), o = db.plan.order.filter((x) => ids.indexOf(x) >= 0); return o.concat(ids.filter((x) => o.indexOf(x) < 0)); }
  function planSetOrder(list) { const keep = db.plan.order.filter((x) => list.indexOf(x) < 0); db.plan.order = list.concat(keep); save(); }
  function planCopy(from, to) { if (db.plan.m[from]) { db.plan.m[to] = Object.assign({}, db.plan.m[from]); save(); } }
  // Wiersze planera dla okresu: key = 'RRRR-MM' albo 'RRRR'. Aktywne kategorie + „Pozostałe (bez kategorii z listy)”.
  function planView(key) {
    const yr = key.length === 4, bucket = yr ? planYear(key) : planMonth(key);
    const spentBy = {};
    db.exp.forEach((e) => { if (e.date.slice(0, key.length) === key) spentBy[e.cat] = r2((spentBy[e.cat] || 0) + e.amt); });
    const cats = activeCats(), ids = cats.map((c) => c.id), ord = planOrder();
    const rows = ord.map((cid) => cats.find((c) => c.id === cid)).map((c) => ({ id: c.id, name: c.name, color: c.color, plan: bucket[c.id] || 0, spent: spentBy[c.id] || 0, locked: false }));
    let other = 0, foreign = 0;   // foreign (v68, N10): część „Pozostałych” z kategorii drugiego trybu (nie „Bez kategorii”)
    const alt = db.cats.mode === 'custom' ? CATS : db.cats.custom;
    Object.keys(spentBy).forEach((cid) => { if (ids.indexOf(cid) < 0) { other = r2(other + spentBy[cid]); if (alt.some((c) => c.id === cid)) foreign = r2(foreign + spentBy[cid]); } });
    if (other > 0) rows.push({ id: '_other', name: 'Pozostałe (bez kategorii z listy)', color: '#8896A8', plan: 0, spent: other, locked: true });
    const plan = r2(rows.reduce((t, r) => t + r.plan, 0)), spent = r2(rows.reduce((t, r) => t + r.spent, 0));
    return { rows, plan, spent, left: r2(plan - spent), empty: !Object.keys(bucket).length, otherMode: foreign > 0 ? (db.cats.mode === 'custom' ? 'default' : 'custom') : null };
  }

  window.Fin = {
    onChange: (f) => listeners.push(f),
    load, CATS, ICATS, NONE, money, signed, parseAmt, parseStrict, blank, dlabel, dlabelY, sum, r2,
    catMode, customCats, activeCats, catOf, icatOf, setCatMode, addCustomCat, removeCustomCat,
    expenses, addExpenses, removeExpense, restoreExpense, expIn, assetById, assets, adjAsset, payState, spendFrom, setSpendFrom,
    incomes, addIncome, removeIncome, restoreIncome, incIn, result,
    items, hist, histDays, liabSync, itemHist, net, netOf, sumType, addItem, updateItem, removeItem, moveItem, renameItem,
    PAL, freeColors, nextColor,
    cush, cushTarget, cushComps, cushSum, cushPctSum, inCush, setCushGoal, cushAddNew, cushLink, cushUpdate, cushRemove,
    emerComps, emerSum, inEmer, emerFreeAssets, emerAddNew, emerLink, emerUpdate, emerRemove,
    goals, goalSave, goalRemove, goalsTotal, goalOf, goalFreeAssets, INV_DEF, gkey, invs, invIn, invSave, invRemove, invGoals, invGoalAdd, invGoalRemove, invGoalOpts, invColors,
    retLinks, retInvested, retComps, retSave, retRemove,
    planKeys, planMonth, planYear, planSet, planCopy, planView, planOrder, planSetOrder, updateExpense, updateIncome,
    exportData, importData, checkData, summary
  };
})();
