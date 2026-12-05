p='/home/claude/mylive/train-ui.js'; s=open(p).read()
anchor="  // ---------- Formularz treningu ----------\n"
assert s.count(anchor)==1
code=r'''  // v58 (R19, makieta v304): Postępy „Wg partii” – tydzień pon.–niedz., Serie / Objętość (kg), mapa cieplna, lista 12 partii,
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
        ${cur.any ? `<div style="font-size:12px;color:var(--muted)">Im mocniejszy kolor, tym więcej pracy partii w tym tygodniu. Dotknij partii, aby zobaczyć szczegóły.</div>${MU.sil(MU.heat(hv), { tap: 'trmpid', label: 'Mapa cieplna partii w tygodniu, przód i tył' })}`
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

'''
s=s.replace(anchor, code+anchor)
open(p,'w').write(s)
