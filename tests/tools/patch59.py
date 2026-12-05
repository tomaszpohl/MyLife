p='/home/claude/mylive/train-ui.js'; s=open(p).read()
def rep(a,b,cnt=1):
    global s
    n=s.count(a); assert n==cnt,(n,a[:80]); s=s.replace(a,b)
# remove Bez partii from Historia
rep("""          ${noneCard()}
          <div class="thlist" data-thlist>""","""          <div class="thlist" data-thlist>""")
rep("""    rep: '<path d="M17 2l3 3-3 3">""","""    book: '<path d="M5 4.5A1.5 1.5 0 0 1 6.5 3H19v15H6.5A1.5 1.5 0 0 0 5 19.5z"></path><path d="M5 19.5A1.5 1.5 0 0 0 6.5 21H19v-3"></path><path d="M9 8h6M9 12h6"></path>',   // v59: Katalog ćwiczeń
    rep: '<path d="M17 2l3 3-3 3">""")
rep("""        ${fn('#/train/progress', P.trend, 'Postępy')}
        ${window.TrainRecUI""","""        ${fn('#/train/progress', P.trend, 'Postępy')}
        ${fn('#/train/catalog', P.book, 'Katalog ćwiczeń')}
        ${window.TrainRecUI""")
rep("""      if (r.arg === 'progress') return viewProgress();""","""      if (r.arg === 'progress') return viewProgress();
      if (r.arg === 'catalog') return viewCatalog();""")
code=r'''  // ---------- v59 (R20, makieta v308): Katalog ćwiczeń ----------
  // T.xc = { q, flt: 'all'|'none', ed: { key, name, nameIn, m, a, isNew } | null, del, tried, undo, msg }
  const XC = () => T.xc || (T.xc = { q: '', flt: 'all', ed: null, del: false, tried: false, undo: null, msg: '' });
  const xcAll = () => MU.entries(TR.list(), TR.plans());
  const useText = (e) => { const a = []; if (e.w) a.push(pl(e.w, 'trening', 'treningi', 'treningów')); if (e.p) a.push(pl(e.p, 'plan', 'plany', 'planów')); return a.length ? 'w ' + a.join(' i ') : 'jeszcze nieużywane'; };
  const useLoc = (e) => { const a = []; if (e.w) a.push(pl(e.w, 'treningu', 'treningach', 'treningach')); if (e.p) a.push(pl(e.p, 'planie', 'planach', 'planach')); return a.join(' i '); };
  const useAll = (e) => { const a = []; if (e.w) a.push(pl(e.w, 'trening', 'treningi', 'treningów')); if (e.p) a.push(pl(e.p, 'plan', 'plany', 'planów')); return a.join(' i '); };
  function viewCatalog() {
    const X = XC(), all = xcAll(), nq = MU.norm(X.q);
    const nNone = all.filter((e) => !e.part.m).length;
    const list = all.filter((e) => X.flt === 'all' || !e.part.m);
    const rows = list.map((e) => {
      const p = e.part, sub = useText(e).replace(/^w (\d+) treningi\b/, 'w $1 treningach').replace(/^w 1 trening\b/, 'w 1 treningu').replace(/ i (\d+) plany?ó?w?$/, (m0, n) => ' i ' + (n === '1' ? '1 planie' : n + ' planach')).replace(/^w (\d+) plany?ó?w?$/, (m0, n) => 'w ' + (n === '1' ? '1 planie' : n + ' planach')).replace(/^w (\d+) treningów\b/, 'w $1 treningach');
      return `<div class="mwrap xcw" data-id="${esc(e.key)}" data-xn="${esc(MU.norm(e.name))}"${nq && MU.norm(e.name).indexOf(nq) < 0 ? ' hidden' : ''}><div class="mrev" aria-hidden="true">${K.trash}<span class="lbl">Usuń</span></div>
        <div class="mcard xcrow" data-mswipe="xcat"><button class="xcopen" data-a="trxcopen" data-k="${esc(e.key)}" aria-haspopup="dialog" aria-label="${esc(e.name + ': ' + MU.desc(p) + ', ' + sub + '. Dotknij, aby edytować.')}">
          <span class="xct"><span class="n">${esc(e.name)}</span><span class="mchips">${p.m ? MU.chipsOf(p) : '<span class="xcneed">Wybierz partie</span>'}</span><span class="s">${esc(sub)}</span></span>${K.chev}</button></div></div>`;
    }).join('');
    const vis = nq ? list.filter((e) => MU.norm(e.name).indexOf(nq) >= 0).length : list.length;
    const noText = all.length === 0 ? 'Katalog jest pusty. Dodaj ćwiczenie albo zapisz trening z ćwiczeniem siłowym.' : X.flt === 'none' && !list.length ? 'Wszystkie ćwiczenia mają partie.' : 'Brak ćwiczeń pasujących do „' + X.q.trim() + '”.';
    return `<main class="screen">${topbar('Katalog ćwiczeń')}
      <div class="dscroll" data-scroll="train-cat" style="padding-top:12px">
        <div class="xcintro">Wszystkie ćwiczenia siłowe z Twoich treningów i planów oraz dodane tutaj. Dla każdego ustawiasz partię główną i pomocnicze.</div>
        <label class="xcsearch">${K.search}<input id="xc-q" type="text" maxlength="30" data-in="train-xcq" aria-label="Szukaj ćwiczenia" placeholder="Szukaj ćwiczenia" value="${esc(X.q)}" autocomplete="off"></label>
        <div class="seg tv tint" role="radiogroup" aria-label="Filtr listy">${[['all', 'Wszystkie (' + all.length + ')'], ['none', 'Bez partii (' + nNone + ')']].map(([v, l]) => `<button role="radio" aria-checked="${X.flt === v}" class="${X.flt === v ? 'on' : ''}" data-a="trxcflt" data-v="${v}">${l}</button>`).join('')}</div>
        <button class="xcadd" data-a="trxcnew" aria-haspopup="dialog">${K.plus}<span>Dodaj ćwiczenie</span></button>
        <div class="xccount"><span role="status" data-xccount>${pl(vis, 'ćwiczenie', 'ćwiczenia', 'ćwiczeń') + (vis !== all.length ? ' z ' + all.length : '')}</span>
          ${X.undo ? `<button class="xcundo" data-a="trxcundo" aria-label="${esc('Cofnij usunięcie ćwiczenia ' + X.undo.name)}"><span>${ic(13, 2.2, '<path d="M9 14 4 9l5-5"></path><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"></path>')}Cofnij</span></button>` : ''}</div>
        ${X.msg ? `<div class="xcmsg" role="status">${esc(X.msg)}</div>` : ''}
        <div class="xcempty"${vis ? ' hidden' : ''} data-xcempty>${esc(noText)}</div>
        <div class="xclist">${rows}</div>
        <div class="xcnote">Przesuń ćwiczenie w prawo, aby je usunąć z katalogu. Ćwiczenia kondycyjne i treningi z Polar nie mają partii.</div>
      </div>${xcDialog(all)}</main>`;
  }
  function xcState(all) {
    const X = XC(), ed = X.ed; if (!ed) return null;
    const cur = ed.key ? all.find((e) => e.key === ed.key) : null;
    const nm = String(ed.nameIn || '').trim(), nk = MU.norm(nm);
    const dup = !!nk && all.some((e) => e.key === nk && e.key !== ed.key);
    return { cur, nm, nk, dup, ok: !!nm && !dup, renamed: !!cur && !!nm && nm !== cur.name, used: cur ? cur.w + cur.p : 0 };
  }
  function xcDialog(all) {
    const X = XC(), ed = X.ed; if (!ed) return '';
    const st = xcState(all), cur = st.cur;
    const rows = MU.G.map((g) => {
      const isM = ed.m === g.id, isA = ed.a.indexOf(g.id) >= 0, dis = g.id === 'full' || isM || !ed.m || ed.m === 'full';
      return `<div class="tmprow"><span class="dot" style="background:${g.c}"></span><span class="nm">${esc(g.n)}</span>
          <button role="radio" class="mbt${isM ? ' on' : ''}" style="--mc:${g.c}" aria-checked="${isM}" aria-label="${esc(g.n + ': partia główna')}" data-a="trxcmain" data-m="${g.id}">Główna</button>
          <button role="checkbox" class="abt${isA ? ' on' : ''}" style="--mc:${g.c}${isA ? ';background:' + g.c + '33' : ''}" aria-checked="${isA}" aria-label="${esc(g.n + ': partia pomocnicza')}" data-a="trxcaux" data-m="${g.id}"${dis && !isA ? ' aria-disabled="true" disabled' : ''}>Pomocnicza</button></div>`;
    }).join('');
    const scope = ed.isNew ? 'Ćwiczenie trafi do katalogu i do podpowiedzi nazwy w formularzach.' : (st.used > 0 ? 'Zmiana dotyczy wszystkich: ' + useAll(cur) + ', także dawnych.' : 'Zmiana obowiązuje od razu w treningach i planach z tym ćwiczeniem.');
    const aux = !ed.m ? 'Najpierw wybierz partię główną. Pomocnicze są opcjonalne.' : ed.m === 'full' ? '„Całe ciało” działa jak partia główna bez pomocniczych' : ed.a.length ? 'Pomocnicze: ' + ed.a.length : 'Bez pomocniczych';
    const canRest = !!cur && MU.inCat(cur.name) && MU.hasOwn(cur.name);
    const delSheet = X.del && cur ? `<div class="xcdelw"><button class="xcdelbg" data-a="trxcdelno" aria-label="Zamknij okno usuwania"></button>
        <div class="xcdel" role="dialog" aria-modal="true" aria-label="Usuń ćwiczenie"><div class="grab" aria-hidden="true"></div>
          <div><h2>Usuń ćwiczenie</h2><div class="s">${esc(cur.name)}</div></div>
          <div class="t">${esc('Ćwiczenie zniknie z katalogu i straci partie.' + (st.used > 0 ? ' Dotychczasowe treningi i plany (' + useAll(cur) + ') zostają bez zmian.' : '') + ' „Cofnij” na liście je przywróci.')}</div>
          <div class="b"><button class="btn2" data-a="trxcdelno">Anuluj</button><button class="xcdelyes" data-a="trxcdelyes">Usuń ćwiczenie</button></div></div></div>` : '';
    return `<div class="tcover tmpover xcover" role="dialog" aria-modal="true" aria-label="${ed.isNew ? 'Nowe ćwiczenie' : 'Edytuj ćwiczenie'}">
        <div class="topbar" style="padding:16px 8px 0 8px"><button class="iconbtn" data-a="trxcclose" aria-label="Zamknij bez zapisu">${K.x}</button><h2 class="tmpt">${ed.isNew ? 'Nowe ćwiczenie' : 'Edytuj ćwiczenie'}</h2></div>
        <div class="tcbody" style="gap:6px">
          <div class="xcfield"><label for="xc-name">Nazwa ćwiczenia *</label>
            <input id="xc-name" class="tin xcname${X.tried && !st.ok ? ' bad' : ''}" type="text" maxlength="50" data-in="train-xcname" value="${esc(ed.nameIn)}" placeholder="np. Przysiad bułgarski" autocomplete="off">
            <div class="xcerr" role="alert" data-xcerr>${X.tried && !st.ok ? esc(st.dup ? 'Ćwiczenie o takiej nazwie już jest w katalogu.' : 'Nazwa ćwiczenia jest wymagana.') : ''}</div>
            <div class="xcnamenote" data-xcnote>${st.renamed && st.used > 0 ? esc('Nowa nazwa zastąpi starą w ' + useLoc(cur) + '.') : ''}</div></div>
          <div style="font-size:13px;color:var(--muted);line-height:1.4;padding-top:6px">Partia główna jest jedna, pomocniczych może być dowolnie wiele. ${esc(scope)}</div>
          <div class="tmphead" aria-hidden="true"><span style="flex:1">Partia</span><span class="c1">Główna</span><span class="c2">Pomocnicza</span></div>
          <div role="radiogroup" aria-label="Partia główna" style="display:contents">${rows}</div>
          <div role="status" class="tmpsum">${aux}</div>
          ${canRest ? '<button class="tmprest" data-a="trxcrest">Przywróć domyślne partie</button>' : ''}
          ${cur ? `<button class="xcdelbtn" data-a="trxcdelask">${K.trash}<span>Usuń ćwiczenie</span></button>` : ''}
        </div>
        <div class="tcfoot" style="display:flex;gap:10px"><button class="btn2" style="height:52px;padding:0 20px" data-a="trxcclose">Anuluj</button>
          <span data-xcsave style="flex:1;display:flex">${xcSaveBtn(st.ok)}</span></div>${delSheet}</div>`;
  }
  const xcSaveBtn = (ok) => (ok ? '<button class="tprimary" style="flex:1" data-a="trxcsave">Zapisz</button>' : '<button class="tprimary off" style="flex:1" data-a="trxcsave" aria-disabled="true" aria-label="Zapisz – uzupełnij nazwę">Uzupełnij nazwę</button>');
  function xcLive() {
    const X = XC(); if (!X.ed) return;
    const st = xcState(xcAll()), inp = document.getElementById('xc-name');
    const e = document.querySelector('[data-xcerr]'), n = document.querySelector('[data-xcnote]'), b = document.querySelector('[data-xcsave]');
    const bad = X.tried && !st.ok;
    if (inp) inp.classList.toggle('bad', bad);
    if (e) e.textContent = bad ? (st.dup ? 'Ćwiczenie o takiej nazwie już jest w katalogu.' : 'Nazwa ćwiczenia jest wymagana.') : '';
    if (n) n.textContent = st.renamed && st.used > 0 ? 'Nowa nazwa zastąpi starą w ' + useLoc(st.cur) + '.' : '';
    if (b) { const h = xcSaveBtn(st.ok); if (b.innerHTML !== h) b.innerHTML = h; }
  }
  function xcFilter() {
    const X = XC(), nq = MU.norm(X.q); let vis = 0, tot = 0;
    document.querySelectorAll('.xcw').forEach((w) => { const on = !nq || w.dataset.xn.indexOf(nq) >= 0; w.hidden = !on; if (on) vis += 1; });
    const all = xcAll(); tot = all.length;
    const c = document.querySelector('[data-xccount]'); if (c) c.textContent = pl(vis, 'ćwiczenie', 'ćwiczenia', 'ćwiczeń') + (vis !== tot ? ' z ' + tot : '');
    const em = document.querySelector('[data-xcempty]'); if (em) { em.hidden = vis > 0; em.textContent = tot === 0 ? 'Katalog jest pusty. Dodaj ćwiczenie albo zapisz trening z ćwiczeniem siłowym.' : (X.flt === 'none' && !nq ? 'Wszystkie ćwiczenia mają partie.' : 'Brak ćwiczeń pasujących do „' + X.q.trim() + '”.'); }
  }
  function xcDelete(key) {
    const X = XC(), e = xcAll().find((x) => x.key === key); if (!e) return;
    X.undo = MU.del(e.name); X.ed = null; X.del = false; X.msg = '';
  }
  // Karta w Ustawieniach (nad „Trening: eksport”)
  const settingsCard = () => `<a class="scard xcset" href="#/train/catalog"><span class="sgico violet">${ic(22, 1.8, P.book)}</span><span class="sgtxt"><span>Trening: katalog ćwiczeń</span><span>Ćwiczenia i ich partie mięśni</span></span>${K.chev}</a>`;

'''
anchor="  // ---------- Formularz treningu ----------\n"
assert s.count(anchor)==1
s=s.replace(anchor, code+anchor)
# actions
rep("""    trmpidx: () => { T.mpid = null; R(); },""","""    trmpidx: () => { T.mpid = null; R(); },
    // v59 (R20): Katalog ćwiczeń
    trxcflt: (el) => { const X = XC(); X.flt = el.dataset.v === 'none' ? 'none' : 'all'; X.undo = null; X.msg = ''; R(); },
    trxcnew: () => { const X = XC(); X.ed = { key: null, name: '', nameIn: '', m: null, a: [], isNew: true }; X.del = false; X.tried = false; X.undo = null; X.msg = ''; R(); const f = document.getElementById('xc-name'); if (f) f.focus(); },
    trxcopen: (el) => { const X = XC(), e = xcAll().find((x) => x.key === el.dataset.k); if (!e) return; X.ed = { key: e.key, name: e.name, nameIn: e.name, m: e.part.m, a: e.part.a.slice(), isNew: false }; X.del = false; X.tried = false; X.undo = null; X.msg = ''; R(); const f = document.querySelector('.xcover [data-a=trxcclose]'); if (f) f.focus(); },
    trxcclose: () => { const X = XC(); X.ed = null; X.del = false; R(); },
    trxcmain: (el) => { const ed = XC().ed, id = el.dataset.m; if (!ed) return; if (ed.m === id) { ed.m = null; ed.a = []; } else { ed.m = id; ed.a = id === 'full' ? [] : ed.a.filter((q) => q !== id); } R(); },
    trxcaux: (el) => { const ed = XC().ed, id = el.dataset.m; if (!ed) return; const on = ed.a.indexOf(id) >= 0; if (!on && (id === 'full' || ed.m === id || !ed.m || ed.m === 'full')) return; ed.a = on ? ed.a.filter((q) => q !== id) : ed.a.concat([id]); R(); },
    trxcsave: () => {
      const X = XC(), ed = X.ed; if (!ed) return;
      const st = xcState(xcAll()); if (!st.ok) { X.tried = true; xcLive(); const f = document.getElementById('xc-name'); if (f) f.focus(); return; }
      if (st.cur && st.nm !== st.cur.name) TR.renameEx(st.cur.key, st.nm, MU.norm);
      MU.save(st.cur ? st.cur.key : null, st.nm, ed.m, ed.a);
      X.msg = (ed.isNew ? 'Dodano ćwiczenie: ' : 'Zapisano: ') + st.nm + '.'; X.ed = null; X.undo = null; R();
    },
    trxcrest: () => { const X = XC(), ed = X.ed; if (!ed) return; const nm = ed.name; MU.restoreCat(nm); X.ed = null; X.msg = 'Przywrócono domyślne partie: ' + nm + '.'; R(); },
    trxcdelask: () => { XC().del = true; R(); const f = document.querySelector('.xcdel [data-a=trxcdelno]'); if (f) f.focus(); },
    trxcdelno: () => { XC().del = false; R(); },
    trxcdelyes: () => { const X = XC(); if (X.ed) xcDelete(X.ed.key); R(); },
    trxcundo: () => { const X = XC(); if (X.undo) MU.undel(X.undo); X.undo = null; R(); },""")
rep("""      if (k === 'train-catname') { if (T.cat) T.cat.name = el.value.slice(0, 20); return; }""","""      if (k === 'train-catname') { if (T.cat) T.cat.name = el.value.slice(0, 20); return; }
      if (k === 'train-xcq') { XC().q = el.value.slice(0, 30); xcFilter(); return; }
      if (k === 'train-xcname') { const X = XC(); if (X.ed) { X.ed.nameIn = el.value.slice(0, 50); xcLive(); } return; }""")
rep("""      if (T.mp) { T.mp = null; return true; }
      if (T.cat)""","""      if (T.mp) { T.mp = null; return true; }
      if (T.xc && T.xc.del) { T.xc.del = false; return true; }
      if (T.xc && T.xc.ed) { T.xc.ed = null; return true; }
      if (T.cat)""")
rep("""      T.qMsg = ''; T.pk = false;""","""      T.qMsg = ''; T.pk = false;
      if (T.xc) { T.xc.ed = null; T.xc.del = false; T.xc.undo = null; T.xc.msg = ''; if (!(r.name === 'train' && r.arg === 'catalog')) T.xc = null; }""")
rep("""    view(r) {""","""    settingsCard,
    swipeDelete(key) { xcDelete(key); A.render(); },
    view(r) {""")
open(p,'w').write(s); print('ok')
