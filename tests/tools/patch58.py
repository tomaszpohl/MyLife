p='/home/claude/mylive/train-ui.js'; s=open(p).read()
def rep(a,b,cnt=1):
    global s
    n=s.count(a)
    assert n==cnt, (n,a[:80])
    s=s.replace(a,b)

# state
rep("pk: false, tm: 'main', cm: null, csel: '' };", "pk: false, tm: 'main', cm: null, csel: '', mp: null, mf: null, mwk: 0, mm: 'sets', mpid: null };\n  const MU = window.TrainMus;")

# helpers after flashBar
rep("  // ---------- Historia treningów ----------\n", r'''  // ---------- v58 (R19, makieta v304): partie mięśniowe ----------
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
  function planMus(D) {
    const sm = MU.sum(D.ex);
    if (!sm.has) return '';
    const mf = T.mf && (sm.mains.indexOf(T.mf) >= 0 || sm.auxs.indexOf(T.mf) >= 0) ? T.mf : null;
    const chipB = (id, main) => `<button class="tmfchip${mf === id ? ' on' : ''}" data-a="trmf" data-m="${id}" aria-pressed="${mf === id}" aria-label="${esc(MU.by[id].n + (main ? ' (główna)' : ' (pomocnicza)') + (mf === id ? ' – filtr włączony' : ''))}">${MU.chip(id, main)}</button>`;
    return `<div class="dcard tmuscard"><div class="tmush">Partie w tym planie</div>
        <div class="tmfchips" role="group" aria-label="Partie w tym planie – dotknij, aby pokazać tylko ich ćwiczenia">${sm.mains.map((id) => chipB(id, true)).join('')}${sm.auxs.map((id) => chipB(id, false)).join('')}</div>
        ${MU.sil(MU.levels(sm.parts), { tap: 'trmf' })}
        ${mf ? `<button class="tmfclear" data-a="trmf" data-m="">Filtr: ${esc(MU.by[mf].n)} · pokaż wszystkie ćwiczenia</button>` : ''}
        <div class="tmusnote">Dotknij partii albo obszaru sylwetki, aby pokazać tylko ćwiczenia z tą partią.${sm.none ? ' Bez partii: ' + pl(sm.none, 'ćwiczenie', 'ćwiczenia', 'ćwiczeń') + '.' : ''}</div></div>`;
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
          <button role="checkbox" class="abt${isA ? ' on' : ''}" style="--mc:${g.c}" aria-checked="${isA}" aria-label="${esc(g.n + ': partia pomocnicza')}" data-a="trmpaux" data-m="${g.id}"${dis && !isA ? ' aria-disabled="true" disabled' : ''}>Pomocnicza</button></div>`;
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
''')

# tCard: chips + small silhouette (Historia), chips per line
rep("""    const s = TR.stats(w), chips = chipsOf(s);
    return `<a class="dcard tcard\"""","""    const s = TR.stats(w), chips = chipsOf(s), sm = lines && !isPol(w) ? MU.sum(w.ex) : null;
    return `<a class="dcard tcard\"""")
rep("""          <div class="tchips">${chips.map((c) => `<span>${esc(c)}</span>`).join('')}</div>
          ${lines ? `<div class="tlines">${w.ex.map((x) => `<div><span>${esc(x.name)}</span><span class="d">${esc(exDetail(x))}</span></div>`).join('')}</div>` : ''}</a>`;""","""          <div class="tchips">${chips.map((c) => `<span>${esc(c)}</span>`).join('')}</div>
          ${sm && sm.has ? `<div class="thmus"><div class="mchips">${MU.chipsSum(sm, 'sm')}</div><div class="thsil">${MU.sil(MU.levels(sm.parts), { max: 112 })}</div></div>` : ''}
          ${lines ? `<div class="tlines">${w.ex.map((x) => { const p = isPol(w) ? null : MU.ofEx(x); return `<div><span>${esc(x.name)}${p && p.m ? `<span class="mchips xs">${MU.chipsOf(p, 'xs')}</span>` : ''}</span><span class="d">${esc(exDetail(x))}</span></div>`; }).join('')}</div>` : ''}</a>`;""")

# Historia: none card + dialog
rep("""          <div class="thlist" data-thlist>${histCards()}</div>`""","""          ${noneCard()}
          <div class="thlist" data-thlist>${histCards()}</div>`""")
rep("""      </div>${catOverlay()}</main>`;
  }
  // v38 (makieta v187/v190)""","""      </div>${catOverlay()}${musDialog()}</main>`;
  }
  // v38 (makieta v187/v190)""")

# viewDay
rep("""      return `<div class="dcard tdex"><div class="tdh"><div class="nm">${esc(x.name)}</div><span class="kind">${x.kind === 'str' ? 'Siłowe' : 'Kondycyjne'}</span></div>""","""      const mp = isPol(w) ? null : MU.ofEx(x);
      return `<div class="dcard tdex"><div class="tdh"><div class="nm">${esc(x.name)}</div><span class="kind">${x.kind === 'str' ? 'Siłowe' : 'Kondycyjne'}</span></div>
          ${mp && mp.m ? `<div class="mchips">${MU.chipsOf(mp, 'sm')}</div>` : ''}""")
rep("""        ${dayPolar(w)}
        <div class="eyebrow" style="margin-top:2px">Wykonane ćwiczenia</div>""","""        ${dayPolar(w)}
        ${(() => { const sm = isPol(w) ? null : MU.sum(w.ex); return sm && sm.has ? `<div class="dcard tmuscard"><div class="tmush">Partie w tym treningu</div><div class="mchips">${MU.chipsSum(sm, 'sm')}</div>${MU.sil(MU.levels(sm.parts))}</div>` : ''; })()}
        <div class="eyebrow" style="margin-top:2px">Wykonane ćwiczenia</div>""")

# viewPlan card
rep("""          <a class="tplpen" href="#/train/plan/${p.id}" aria-label="${esc('Edytuj plan ' + p.name)}">${K.pencil}</a></div>""","""          <a class="tplpen" href="#/train/plan/${p.id}" aria-label="${esc('Edytuj plan ' + p.name)}">${K.pencil}</a></div>
        ${(() => { const sm = MU.sum(p.ex); return sm.has ? `<div class="thmus"><div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:6px"><div style="font-size:12px;color:var(--muted)">Partie w tym planie</div><div class="mchips">${MU.chipsSum(sm, 'sm')}</div></div><div class="thsil">${MU.sil(MU.levels(sm.parts), { max: 112 })}</div></div>` : ''; })()}""")

# editForm: mus row + filter
rep("""              ${(() => { const h = lastHtml(D, i); return `<div class="tlast" data-last="${i}"${h ? '' : ' hidden'}>${h}</div>`; })()}</div>""","""              ${(() => { const h = musRow(x, i); return `<div class="tmus" data-mus="${i}"${h ? '' : ' hidden'}>${h}</div>`; })()}
              ${(() => { const h = lastHtml(D, i); return `<div class="tlast" data-last="${i}"${h ? '' : ' hidden'}>${h}</div>`; })()}</div>""")
rep("""      return `<div class="dcard tex">""","""      return `<div class="dcard tex"${D.plan && T.mf && !exMatch(x, T.mf) ? ' hidden' : ''}>""")
rep("""          ${tagBlock(D)}</div>` : '';""","""          ${tagBlock(D)}</div><div data-pmus>${planMus(D)}</div>` : '';""")
rep("""      ${catOverlay()}</main>`;
  }
  // v38 (makieta v190): pole „Kategorie”""","""      ${catOverlay()}${musDialog()}</main>`;
  }
  // v38 (makieta v190): pole „Kategorie”""")

# suggestions: catalog names + main partia
rep("""    TR.known().forEach(add);
    const c = all.filter""","""    TR.known().forEach(add);
    MU.names().forEach(add);   // v58: także ćwiczenia z katalogu partii i słownika własnego
    const c = all.filter""")
rep("""<span class="s">${k.kind === 'car' ? 'Kondycyjne' : k.bw ? 'Siłowe · ciężar własny' : 'Siłowe'}</span></button>`""","""<span class="s">${(k.kind === 'car' ? 'Kondycyjne' : k.bw ? 'Siłowe · ciężar własny' : 'Siłowe') + (() => { const p = k.kind === 'str' ? MU.part(k.name) : null; return p && p.m ? ' · ' + MU.by[p.m].n : ''; })()}</span></button>`""")

# input live
rep("""      else if (k === 'train-name') { x.name = el.value.slice(0, 50); T.sg = i; showSugg(i); liveLast(i); }""","""      else if (k === 'train-name') { x.name = el.value.slice(0, 50); T.sg = i; showSugg(i); liveLast(i); liveMus(i); livePlanMus(); }""")

# progress tabs
rep("""[['ex', 'Ćwiczenie'], ['tag', 'Wg kategorii']].map""","""[['ex', 'Ćwiczenie'], ['tag', 'Wg kategorii'], ['mus', 'Wg partii']].map""")
rep("""      <div class="dscroll" data-scroll="train-prog">${tabs}${T.pview === 'tag' ? progTag() : progEx()}</div></main>`;""","""      <div class="dscroll" data-scroll="train-prog">${tabs}${T.pview === 'tag' ? progTag() : T.pview === 'mus' ? progMus() : progEx()}</div>${musDialog()}</main>`;""")
rep("""    trpview: (el) => { T.pview = el.dataset.v === 'tag' ? 'tag' : 'ex'; R(); },""","""    trpview: (el) => { T.pview = ['tag', 'mus'].indexOf(el.dataset.v) >= 0 ? el.dataset.v : 'ex'; R(); },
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
    trmpidx: () => { T.mpid = null; R(); },""")

# escape + route
rep("""      if (T.cat) { T.cat = null; return true; }
      if (T.dup)""","""      if (T.mp) { T.mp = null; return true; }
      if (T.cat) { T.cat = null; return true; }
      if (T.dup)""")
rep("""      T.cat = null; T.tdd = false; T.dup = null; T.smsg = null;""","""      T.cat = null; T.tdd = false; T.dup = null; T.smsg = null; T.mp = null;
      if (!(r.name === 'train' && r.arg === 'plan' && r.arg2)) T.mf = null;""")
rep("""{ T.pview = 'ex'; T.ptag = null; T.tday = null; T.tm = 'main'; }""","""{ T.pview = 'ex'; T.ptag = null; T.tday = null; T.tm = 'main'; T.mwk = 0; T.mm = 'sets'; T.mpid = null; }""")
open(p,'w').write(s)
print('ok')
