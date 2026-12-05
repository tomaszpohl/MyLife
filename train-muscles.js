/* MyLife – moduł Trening: partie mięśniowe (v58, R19, makieta v304).
   Katalog ćwiczeń siłowych (nazwa → partia główna i pomocnicze), własny słownik korekt w localStorage
   „mylife.train.muscles.v1” = { klucz: { m, a: [], n } } (klucz = nazwa bez wielkości liter i polskich znaków, n = nazwa wyświetlana).
   Kolejność: własna korekta → katalog → brak. Partie nie są zapisywane w treningach – liczone z nazwy przy wyświetlaniu.
   Sylwetka: schematyczne SVG (przód i tył), 11 obszarów (bez „Całe ciało”). */
(function () {
  'use strict';
  const KEY = 'mylife.train.muscles.v1';
  const G = [
    { id: 'chest', n: 'Klatka', c: '#FF8F73' },
    { id: 'back', n: 'Plecy', c: '#5BD0E8' },
    { id: 'shoulders', n: 'Barki', c: '#F2B94B' },
    { id: 'biceps', n: 'Biceps', c: '#B9A2FF' },
    { id: 'triceps', n: 'Triceps', c: '#FF9CC8' },
    { id: 'forearms', n: 'Przedramiona', c: '#7BE0A0' },
    { id: 'abs', n: 'Brzuch', c: '#C8E26B' },
    { id: 'glutes', n: 'Pośladki', c: '#FF7A90' },
    { id: 'quads', n: 'Uda (przód)', c: '#38D6C0' },
    { id: 'hams', n: 'Uda (tył)', c: '#8FB4FF' },
    { id: 'calves', n: 'Łydki', c: '#E0A56B' },
    { id: 'full', n: 'Całe ciało', c: '#C9D3DF' }
  ];
  const by = {}; G.forEach((g) => { by[g.id] = g; });
  const R = G.filter((g) => g.id !== 'full').map((g) => g.id);   // 11 obszarów sylwetki
  const T = (s) => String(s || '').toLowerCase().replace(/ł/g, 'l').normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/\s+/g, ' ').trim();

  // Katalog: [nazwa, główna, pomocnicze, ciężar własny (1)]
  const C = [
    // Klatka
    ['Wyciskanie sztangi leżąc', 'chest', 'triceps,shoulders'],
    ['Wyciskanie leżąc', 'chest', 'triceps,shoulders'],
    ['Wyciskanie sztangi na skosie', 'chest', 'shoulders,triceps'],
    ['Wyciskanie sztangi na skosie w dół', 'chest', 'triceps'],
    ['Wyciskanie hantli leżąc', 'chest', 'triceps,shoulders'],
    ['Wyciskanie hantli na skosie', 'chest', 'shoulders,triceps'],
    ['Wyciskanie na maszynie', 'chest', 'triceps,shoulders'],
    ['Rozpiętki z hantlami', 'chest', 'shoulders'],
    ['Rozpiętki na wyciągu', 'chest', 'shoulders'],
    ['Rozpiętki na maszynie', 'chest', 'shoulders'],
    ['Przenoszenie hantla za głowę', 'chest', 'back,triceps'],
    ['Pompki', 'chest', 'triceps,shoulders,abs', 1],
    ['Pompki na poręczach', 'chest', 'triceps,shoulders', 1],
    ['Pompki szerokie', 'chest', 'shoulders,triceps', 1],
    // Plecy
    ['Martwy ciąg', 'back', 'hams,glutes,forearms'],
    ['Martwy ciąg sumo', 'glutes', 'back,quads,hams,forearms'],
    ['Podciąganie na drążku', 'back', 'biceps,forearms', 1],
    ['Podciąganie', 'back', 'biceps,forearms', 1],
    ['Podciąganie podchwytem', 'back', 'biceps,forearms', 1],
    ['Podciąganie australijskie', 'back', 'biceps', 1],
    ['Wiosłowanie sztangą', 'back', 'biceps,forearms,hams'],
    ['Wiosłowanie hantlą', 'back', 'biceps,shoulders'],
    ['Wiosłowanie T-sztangą', 'back', 'biceps,forearms'],
    ['Wiosłowanie na wyciągu dolnym', 'back', 'biceps,forearms'],
    ['Wiosłowanie na maszynie', 'back', 'biceps'],
    ['Ściąganie drążka wyciągu górnego', 'back', 'biceps'],
    ['Ściąganie drążka do klatki', 'back', 'biceps'],
    ['Ściąganie drążka prostymi rękami', 'back', 'triceps'],
    ['Prostowanie tułowia na ławce rzymskiej', 'back', 'glutes,hams', 1],
    ['Szrugsy', 'back', 'shoulders,forearms'],
    // Barki
    ['Wyciskanie żołnierskie', 'shoulders', 'triceps,chest'],
    ['Wyciskanie hantli nad głowę', 'shoulders', 'triceps'],
    ['Wyciskanie hantli siedząc', 'shoulders', 'triceps'],
    ['Wyciskanie nad głowę na maszynie', 'shoulders', 'triceps'],
    ['Arnoldki', 'shoulders', 'triceps'],
    ['Unoszenie hantli bokiem', 'shoulders', ''],
    ['Unoszenie ramion bokiem na wyciągu', 'shoulders', ''],
    ['Unoszenie hantli w przód', 'shoulders', 'chest'],
    ['Odwrotne rozpiętki', 'shoulders', 'back'],
    ['Wiosłowanie sztangą do brody', 'shoulders', 'back,biceps'],
    ['Face pull', 'shoulders', 'back'],
    // Biceps
    ['Uginanie ramion z hantlami', 'biceps', 'forearms'],
    ['Uginanie ramion ze sztangą', 'biceps', 'forearms'],
    ['Uginanie ramion ze sztangą łamaną', 'biceps', 'forearms'],
    ['Uginanie ramion na modlitewniku', 'biceps', 'forearms'],
    ['Uginanie ramion na wyciągu', 'biceps', 'forearms'],
    ['Uginanie koncentryczne', 'biceps', ''],
    ['Uginanie młotkowe', 'biceps', 'forearms'],
    // Triceps
    ['Prostowanie ramion na wyciągu', 'triceps', ''],
    ['Prostowanie ramion nad głową', 'triceps', ''],
    ['Prostowanie ramienia z hantlą w opadzie', 'triceps', ''],
    ['Wyciskanie francuskie', 'triceps', ''],
    ['Wyciskanie wąskim chwytem', 'triceps', 'chest,shoulders'],
    ['Pompki na ławce', 'triceps', 'chest,shoulders', 1],
    ['Pompki diamentowe', 'triceps', 'chest,shoulders', 1],
    // Przedramiona
    ['Zginanie nadgarstków', 'forearms', ''],
    ['Spacer farmera', 'forearms', 'back,shoulders,abs'],
    ['Zwis na drążku', 'forearms', 'back', 1],
    // Brzuch
    ['Plank', 'abs', 'shoulders', 1],
    ['Plank boczny', 'abs', 'shoulders', 1],
    ['Brzuszki', 'abs', '', 1],
    ['Brzuszki na wyciągu', 'abs', ''],
    ['Unoszenie nóg w zwisie', 'abs', 'forearms', 1],
    ['Unoszenie nóg leżąc', 'abs', '', 1],
    ['Skręty rosyjskie', 'abs', '', 1],
    ['Scyzoryki', 'abs', '', 1],
    ['Rowerek', 'abs', '', 1],
    ['Martwy robak', 'abs', '', 1],
    ['Rollout z kółkiem', 'abs', 'shoulders,back', 1],
    ['Wspinaczka górska', 'abs', 'shoulders,quads', 1],
    // Nogi i pośladki
    ['Przysiad ze sztangą', 'quads', 'glutes,hams'],
    ['Przysiad', 'quads', 'glutes', 1],
    ['Przysiad przedni', 'quads', 'glutes,abs'],
    ['Przysiad z hantlą', 'quads', 'glutes'],
    ['Przysiad goblet', 'quads', 'glutes,abs'],
    ['Przysiad bułgarski', 'quads', 'glutes,hams'],
    ['Hack przysiad', 'quads', 'glutes'],
    ['Przysiad ze skokiem', 'quads', 'glutes,calves', 1],
    ['Pistolet', 'quads', 'glutes,abs', 1],
    ['Wykroki', 'quads', 'glutes,hams'],
    ['Wykroki chodzone', 'quads', 'glutes,hams'],
    ['Wejścia na skrzynię', 'quads', 'glutes,hams'],
    ['Wypychanie na suwnicy', 'quads', 'glutes'],
    ['Prostowanie nóg na maszynie', 'quads', ''],
    ['Uginanie nóg leżąc', 'hams', 'calves'],
    ['Uginanie nóg siedząc', 'hams', ''],
    ['Martwy ciąg na prostych nogach', 'hams', 'glutes,back'],
    ['Martwy ciąg rumuński', 'hams', 'glutes,back'],
    ['Skłony ze sztangą na karku', 'hams', 'back,glutes'],
    ['Hip thrust', 'glutes', 'hams'],
    ['Mostek biodrowy', 'glutes', 'hams', 1],
    ['Odwodzenie nóg na maszynie', 'glutes', ''],
    ['Odwodzenie nogi na wyciągu', 'glutes', ''],
    ['Swing kettlebell', 'glutes', 'hams,back,shoulders'],
    ['Wspięcia na palce', 'calves', ''],
    ['Wspięcia na palce siedząc', 'calves', ''],
    // Całe ciało
    ['Burpees', 'full', '', 1],
    ['Zarzut sztangi', 'full', ''],
    ['Rwanie', 'full', ''],
    ['Podrzut', 'full', ''],
    ['Thruster', 'full', ''],
    ['Tureckie wstawanie', 'full', '']
  ];
  const cat = {};
  C.forEach((r) => { cat[T(r[0])] = { m: r[1], a: r[2] ? r[2].split(',') : [] }; });

  // ---------- Słownik własny ----------
  let dictCache = null;
  function dict() {
    if (dictCache) return dictCache;
    let d = {};
    try { const o = JSON.parse(localStorage.getItem(KEY) || 'null'); if (o && typeof o === 'object' && !Array.isArray(o)) d = o; } catch (e) {}
    dictCache = clean(d);
    return dictCache;
  }
  function clean(d) {
    const out = {};
    Object.keys(d || {}).forEach((k) => {
      const v = d[k]; if (!v || typeof v !== 'object') return;
      const kk = T(k); if (!kk) return;
      if (v.x) { out[kk] = { x: true, m: null, a: [], n: String(v.n || k).slice(0, 50) }; return; }   // v59: usunięte z katalogu
      const m = by[v.m] ? v.m : null;
      if (!m && !v.n) return;
      const a = !m || m === 'full' ? [] : (Array.isArray(v.a) ? v.a : []).filter((id, i, arr) => by[id] && id !== 'full' && id !== m && arr.indexOf(id) === i);
      out[kk] = { m, a, n: String(v.n || k).slice(0, 50) };
    });
    return out;
  }
  function saveDict(d) { dictCache = d; try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) { alert('Nie udało się zapisać partii na telefonie: ' + e.message); } }

  function part(name) {
    const k = T(name); if (!k) return { m: null, a: [], src: 'none' };
    const d = dict();
    if (d[k]) {
      if (!d[k].m) return { m: null, a: [], src: 'none' };   // v59: x / dodane bez partii
      const c = cat[k], same = c && c.m === d[k].m && c.a.slice().sort().join() === d[k].a.slice().sort().join();
      return { m: d[k].m, a: d[k].a.slice(), src: same ? 'cat' : 'own' };
    }
    if (cat[k]) return { m: cat[k].m, a: cat[k].a.slice(), src: 'cat' };
    return { m: null, a: [], src: 'none' };
  }
  const ofEx = (x) => (x && x.kind === 'str' ? part(x.name) : { m: null, a: [], src: 'none' });
  // Zapis wyboru: gdy równy katalogowi – korekta znika (zostaje katalog).
  function set(name, m, a) {
    const nm = String(name || '').trim(), k = T(nm); if (!k || !by[m]) return;
    const aa = m === 'full' ? [] : a.filter((id, i, arr) => by[id] && id !== 'full' && id !== m && arr.indexOf(id) === i);
    const d = Object.assign({}, dict()), c = cat[k];
    if (c && c.m === m && c.a.slice().sort().join(',') === aa.slice().sort().join(',')) delete d[k];
    else d[k] = { m, a: aa, n: nm.slice(0, 50) };
    saveDict(d);
  }
  function restore(name) { const k = T(name), d = Object.assign({}, dict()); if (d[k]) { delete d[k]; saveDict(d); } }
  const hasOwn = (name) => part(name).src === 'own';
  const inCat = (name) => !!cat[T(name)];

  // ---------- Podsumowanie ćwiczeń (trening, plan) ----------
  function sum(exs) {
    const parts = []; let none = 0;
    (exs || []).forEach((x) => { if (!x || x.kind !== 'str' || !String(x.name || '').trim()) return; const p = part(x.name); if (p.m) parts.push(p); else none += 1; });
    const mains = [], auxs = [];
    parts.forEach((p) => { if (mains.indexOf(p.m) < 0) mains.push(p.m); });
    parts.forEach((p) => p.a.forEach((id) => { if (mains.indexOf(id) < 0 && auxs.indexOf(id) < 0) auxs.push(id); }));
    const ord = (l) => l.sort((x, y) => G.findIndex((g) => g.id === x) - G.findIndex((g) => g.id === y));
    return { parts, none, has: parts.length > 0, mains: ord(mains), auxs: ord(auxs) };
  }
  // Poziomy obszarów sylwetki: 2 główna, 1 pomocnicza; „Całe ciało” lekko podświetla resztę.
  function levels(parts) {
    const lv = {}; let full = false;
    parts.forEach((p) => { if (p.m === 'full') full = true; else lv[p.m] = 2; });
    parts.forEach((p) => p.a.forEach((id) => { if (id !== 'full' && !lv[id]) lv[id] = 1; }));
    const o = {};
    R.forEach((id) => { const c = by[id].c; o[id] = lv[id] === 2 ? c : lv[id] === 1 ? c + '73' : full ? by.full.c + '52' : '#2A3544'; });
    return o;
  }
  function heat(vals) {   // vals: id → 0..1
    const o = {};
    R.forEach((id) => { const v = vals[id] || 0; o[id] = v <= 0 ? '#2A3544' : by[id].c + Math.round(51 + 204 * Math.min(1, v)).toString(16).padStart(2, '0'); });
    return o;
  }

  // ---------- v60 (makieta v314): mapa ciepła obciążenia partii (serie: główna 1, pomocnicza 0,5) ----------
  const HEAT_GRAD = 'linear-gradient(90deg, #7A5A2E, #F2B94B, #FF5A3C)';
  function heatCol(t) {
    const st = [[0, [122, 90, 46]], [0.5, [242, 185, 75]], [1, [255, 90, 60]]];
    t = Math.max(0, Math.min(1, t)); const i = t < 0.5 ? 0 : 1, a = st[i], b = st[i + 1], k = (t - a[0]) / (b[0] - a[0]);
    return '#' + a[1].map((v, j) => Math.round(v + (b[1][j] - v) * k).toString(16).padStart(2, '0')).join('');
  }
  const tOf = (h) => (h <= 0 ? 0 : 0.15 + 0.85 * h);
  // vals: id → 0..1 (względem najbardziej obciążonej partii) → kolory sylwetki
  function heatFills(vals) { const o = {}; R.forEach((id) => { const v = vals[id] || 0; o[id] = v > 0 ? heatCol(tOf(v)) : '#2A3544'; }); return o; }
  function setsTxt(v) {
    const r = Math.round(v * 10) / 10;
    if (Math.abs(r - Math.round(r)) < 1e-9) { const n = Math.round(r), l = n % 10, h = n % 100; return n + ' ' + (n === 1 ? 'seria' : (l >= 2 && l <= 4 && !(h >= 12 && h <= 14) ? 'serie' : 'serii')); }
    return String(r).replace('.', ',') + ' serii';
  }
  const num = (x) => { const n = parseFloat(String(x == null ? '' : x).replace(',', '.')); return isFinite(n) && n > 0 ? n : 0; };
  function heatOf(exs) {
    const v = {}; G.forEach((g) => { v[g.id] = 0; });
    (exs || []).forEach((x) => { if (!x || x.kind !== 'str') return; const p = part(x.name); if (!p.m) return; const n = (x.sets || []).reduce((t, r) => t + num(r.n), 0); v[p.m] += n; p.a.forEach((id) => { if (id !== p.m) v[id] += n * 0.5; }); });
    const max = Math.max(0, ...G.map((g) => v[g.id]));
    const hv = {}; R.forEach((id) => { hv[id] = max > 0 ? v[id] / max : 0; });
    if (max > 0 && v.full > 0) R.forEach((id) => { hv[id] = Math.max(hv[id], 0.25 * v.full / max); });
    const ids = G.map((g) => g.id).filter((id) => v[id] > 0).sort((a, b) => v[b] - v[a]);
    return { v, max, fills: heatFills(hv), ids, col: (id) => heatCol(tOf(max > 0 ? v[id] / max : 0)), txt: (id) => setsTxt(v[id]),
      note: max > 0 ? 'Im cieplejszy kolor, tym więcej serii na partię. Seria z partii głównej liczy się za 1, z pomocniczej za 0,5.' : 'Wpisz liczbę serii, aby zobaczyć obciążenie partii.' };
  }
  const legend = (note) => `<div class="mheatleg"><div class="bar" aria-hidden="true"><span>mniej</span><span class="g" style="background:${HEAT_GRAD}"></span><span>więcej</span></div><div class="n">${esc(note)}</div></div>`;

  // ---------- HTML ----------
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  function chip(id, main, cls) {
    const g = by[id]; if (!g) return '';
    return `<span class="mchip${cls ? ' ' + cls : ''}${main ? ' main' : ''}" style="${main ? `background:${g.c};color:#0A0E13;border-color:${g.c}` : `background:${g.c}2E;color:${g.c};border-color:${g.c}73`}">${esc(g.n)}</span>`;
  }
  const chipsOf = (p, cls) => (p && p.m ? chip(p.m, true, cls) + p.a.map((id) => chip(id, false, cls)).join('') : '');
  const chipsSum = (s, cls) => s.mains.map((id) => chip(id, true, cls)).join('') + s.auxs.map((id) => chip(id, false, cls)).join('');
  const desc = (p) => (p && p.m ? by[p.m].n + ' (główna)' + p.a.map((id) => ', ' + by[id].n).join('') : 'brak');
  const BODY = '<g fill="#18212D" stroke="#2B394B" stroke-width="1"><circle cx="50" cy="12" r="9"/><rect x="45" y="20" width="10" height="9" rx="3"/><rect x="29" y="28" width="42" height="76" rx="14"/><rect x="13" y="40" width="14" height="76" rx="7"/><rect x="73" y="40" width="14" height="76" rx="7"/><rect x="32" y="100" width="18" height="52" rx="8"/><rect x="50" y="100" width="18" height="52" rx="8"/><rect x="34" y="148" width="13" height="44" rx="6"/><rect x="53" y="148" width="13" height="44" rx="6"/></g>';
  const FRONT = [['e', 'shoulders', 27, 38, 10, 8], ['e', 'shoulders', 73, 38, 10, 8], ['r', 'chest', 33, 34, 34, 22, 8], ['r', 'abs', 39, 58, 22, 38, 7], ['r', 'biceps', 16, 46, 11, 28, 5], ['r', 'biceps', 73, 46, 11, 28, 5], ['r', 'forearms', 15, 77, 10, 34, 5], ['r', 'forearms', 75, 77, 10, 34, 5], ['r', 'quads', 33, 102, 16, 44, 7], ['r', 'quads', 51, 102, 16, 44, 7]];
  const BACK = [['e', 'shoulders', 27, 38, 10, 8], ['e', 'shoulders', 73, 38, 10, 8], ['r', 'back', 33, 34, 34, 44, 8], ['r', 'glutes', 33, 80, 34, 20, 9], ['r', 'triceps', 16, 46, 11, 28, 5], ['r', 'triceps', 73, 46, 11, 28, 5], ['r', 'forearms', 15, 77, 10, 34, 5], ['r', 'forearms', 75, 77, 10, 34, 5], ['r', 'hams', 33, 102, 16, 44, 7], ['r', 'hams', 51, 102, 16, 44, 7], ['r', 'calves', 34, 150, 13, 40, 6], ['r', 'calves', 53, 150, 13, 40, 6]];
  // fills: id → kolor; o.tap: nazwa akcji (data-a) dla obszarów; o.max: szerokość maks. (px); o.label
  function sil(fills, o) {
    o = o || {};
    const at = (id) => (o.tap ? ` data-a="${o.tap}" data-m="${id}" class="msarea"` : '');
    const shape = (s) => (s[0] === 'e'
      ? `<ellipse cx="${s[2]}" cy="${s[3]}" rx="${s[4]}" ry="${s[5]}" fill="${fills[s[1]]}"${at(s[1])}><title>${esc(by[s[1]].n)}</title></ellipse>`
      : `<rect x="${s[2]}" y="${s[3]}" width="${s[4]}" height="${s[5]}" rx="${s[6]}" fill="${fills[s[1]]}"${at(s[1])}><title>${esc(by[s[1]].n)}</title></rect>`);
    return `<svg class="msil" viewBox="0 0 210 196" role="img" aria-label="${esc(o.label || 'Sylwetka z zaznaczonymi partiami, przód i tył')}" style="max-width:${o.max || 300}px">${BODY}${FRONT.map(shape).join('')}<g transform="translate(110 0)">${BODY}${BACK.map(shape).join('')}</g></svg>`;
  }

  // ---------- „Bez partii” – ćwiczenia siłowe z zapisanych treningów (bez Polar) bez partii ----------
  function noneList(list) {
    const acc = {};
    (list || []).filter((w) => w.src !== 'polar').forEach((w) => {
      const seen = {};
      (w.ex || []).forEach((x) => {
        if (x.kind !== 'str') return;
        const nm = String(x.name || '').trim(), k = T(nm); if (!k || seen[k]) return; seen[k] = 1;
        if (part(nm).m) return;
        (acc[k] = acc[k] || { name: nm, n: 0 }).n += 1;
      });
    });
    return Object.keys(acc).map((k) => acc[k]).sort((a, b) => a.name.localeCompare(b.name, 'pl'));
  }
  // Nazwy do podpowiedzi: katalog i słownik własny (z ciężarem własnym z katalogu)
  function names() {
    const out = C.map((r) => ({ name: r[0], kind: 'str', bw: !!r[3] }));
    const d = dict(); Object.keys(d).forEach((k) => { if (!cat[k] && !d[k].x) out.push({ name: d[k].n, kind: 'str', bw: false }); });
    return out;
  }

  // ---------- v59 (R20, makieta v308): Katalog ćwiczeń ----------
  // Wpisy: ćwiczenia siłowe z treningów (bez Polar) i planów + wpisy słownika z nazwą; bez usuniętych (x). Bez katalogu wbudowanego.
  function entries(list, plans) {
    const d = dict(), map = {};
    const add = (name, f) => { const nm = String(name || '').trim(), k = T(nm); if (!k || (d[k] && d[k].x)) return; const e = map[k] || (map[k] = { key: k, name: nm, w: 0, p: 0 }); e[f] += 1; };
    const scan = (exs, f) => { const seen = {}; (exs || []).forEach((x) => { if (x.kind !== 'str') return; const k = T(x.name); if (!k || seen[k]) return; seen[k] = 1; add(x.name, f); }); };
    (list || []).filter((w) => w.src !== 'polar').forEach((w) => scan(w.ex, 'w'));
    (plans || []).forEach((p) => scan(p.ex, 'p'));
    Object.keys(d).forEach((k) => { const v = d[k]; if (v.x || !v.n) return; if (!map[k]) map[k] = { key: k, name: v.n, w: 0, p: 0 }; });
    return Object.keys(map).map((k) => { const e = map[k]; e.part = part(e.name); return e; }).sort((a, b) => a.name.localeCompare(b.name, 'pl', { sensitivity: 'base' }));
  }
  // Zapis z katalogu: nazwa (nowa albo zmieniona) + partie (m może być null). oldKey – klucz przed zmianą nazwy.
  function save(oldKey, name, m, a) {
    const nm = String(name || '').trim().slice(0, 50), k = T(nm); if (!k) return;
    const d = Object.assign({}, dict());
    if (oldKey && oldKey !== k) delete d[oldKey];
    const mm = by[m] ? m : null;
    d[k] = { m: mm, a: !mm || mm === 'full' ? [] : a.filter((id, i, arr) => by[id] && id !== 'full' && id !== mm && arr.indexOf(id) === i), n: nm };
    saveDict(d);
  }
  // Usunięcie: wpis x; zwraca dane do „Cofnij”.
  function del(name) {
    const nm = String(name || '').trim(), k = T(nm); if (!k) return null;
    const d = Object.assign({}, dict()), prev = d[k] ? Object.assign({}, d[k]) : null;
    d[k] = { x: true, m: null, a: [], n: nm }; saveDict(d);
    return { key: k, prev, name: nm };
  }
  function undel(u) { if (!u) return; const d = Object.assign({}, dict()); if (u.prev) d[u.key] = u.prev; else delete d[u.key]; saveDict(d); }
  // „Przywróć domyślne partie” – wpis z katalogu wbudowanego, nazwa zostaje
  function restoreCat(name) { const k = T(name), c = cat[k]; if (!c) return; const d = Object.assign({}, dict()); if (d[k] && d[k].n && T(d[k].n) === k && d[k].n !== (C.find((r) => T(r[0]) === k) || [''])[0]) d[k] = { m: c.m, a: c.a.slice(), n: d[k].n }; else delete d[k]; saveDict(d); }
  const catPart = (name) => { const c = cat[T(name)]; return c ? { m: c.m, a: c.a.slice() } : null; };

  // ---------- Kopia (w module Trening) ----------
  const exportDict = () => JSON.parse(JSON.stringify(dict()));
  function importDict(d) { if (d && typeof d === 'object' && !Array.isArray(d)) saveDict(clean(d)); }
  function reload() { dictCache = null; }

  window.TrainMus = { heatCol, heatFills, setsTxt, heatOf, legend, HEAT_GRAD, entries, save, del, undel, restoreCat, catPart, G, by, R, KEY, norm: T, catalog: C, part, ofEx, set, restore, hasOwn, inCat, sum, levels, heat, chip, chipsOf, chipsSum, desc, sil, noneList, names, exportDict, importDict, reload, dict };
})();
