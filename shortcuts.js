/* MyLife – pasek skrótów (v57, R18; makieta Shortcuts, Search, Main, Settings).
   Skrót = funkcja z katalogu „Szukaj funkcji” (klucz „moduł:Nazwa”), najwyżej 10. Dane lokalnie:
   localStorage['mylife.shortcuts.v1'] = { ids: [klucz], bar: true | false | null (null – włączony po dodaniu pierwszego), labels }.
   Ekran #/shortcuts (Ustawienia → „Pasek skrótów”, ołówek w zakładce „Skróty”): przełączniki, lista z uchwytem kolejności
   (przeciągnięcie albo strzałki ↑/↓), przeciągnięcie w prawo usuwa z „Cofnij”, „Dodaj skrót” – katalog z wyszukiwaniem i ✓.
   Pasek na ekranie głównym (rząd przewijany poziomo), zakładka „Skróty” pod lupą, gwiazdki w wyszukiwarce, kopia danych. */
(function () {
  'use strict';
  const KEY = 'mylife.shortcuts.v1', LIMIT = 10;
  let A, esc, db = { ids: [], bar: null, labels: true };
  const SU = () => window.SearchUI;

  // ---------- Dane ----------
  function norm(o) {
    const d = { ids: [], bar: null, labels: true };
    if (o && typeof o === 'object') {
      if (Array.isArray(o.ids)) o.ids.forEach((x) => { const k = typeof x === 'string' ? x : x && x.k; if (k && d.ids.indexOf(k) < 0 && d.ids.length < LIMIT) d.ids.push(String(k)); });
      d.bar = o.bar === true ? true : o.bar === false ? false : null;
      d.labels = o.labels !== false;
    }
    return d;
  }
  function load() { try { db = norm(JSON.parse(localStorage.getItem(KEY))); } catch (e) { db = norm(null); } }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(db)); } catch (e) {} }
  // Tylko funkcje, które są w katalogu (skrót do funkcji, której już nie ma – pomijany)
  const valid = (k) => !SU() || !!SU().byKey(k);
  const ids = () => db.ids.filter(valid);
  const has = (k) => ids().indexOf(k) >= 0;
  const full = () => ids().length >= LIMIT;
  function add(k) {
    if (has(k) || full() || !valid(k)) return false;
    db.ids = ids().concat([k]); if (db.bar === null) db.bar = true; save(); return true;
  }
  function remove(k) { const l = ids(), i = l.indexOf(k); if (i < 0) return null; l.splice(i, 1); db.ids = l; save(); return { k, i }; }
  function restore(u) { if (!u || has(u.k) || full()) return; const l = ids(); l.splice(Math.min(u.i, l.length), 0, u.k); db.ids = l; save(); }
  function move(k, to) { const l = ids(), i = l.indexOf(k); if (i < 0) return; to = Math.max(0, Math.min(l.length - 1, to)); if (to === i) return; l.splice(i, 1); l.splice(to, 0, k); db.ids = l; save(); }
  const barOn = () => db.bar !== false && ids().length > 0;
  const barSet = () => db.bar !== false;
  function setBar(v) { db.bar = !!v; save(); }
  function setLabels(v) { db.labels = !!v; save(); }
  const exportData = () => ({ ids: ids(), bar: db.bar, labels: db.labels });
  function importData(o) { db = norm(o); db.ids = ids(); save(); }
  function checkData(o) {   // v88 (Platforma 12): minimalna struktura – obiekt z tablicą `ids`
    if (!o || typeof o !== 'object' || !Array.isArray(o.ids)) throw new Error('Plik nie zawiera danych paska skrótów.');
    norm(JSON.parse(JSON.stringify(o)));
  }   // v76 (D1): sprawdzenie bez zapisu
  const summary = (o) => { const n = (o && Array.isArray(o.ids) ? norm(o) : db).ids.filter(valid).length; return n + ' ' + (n === 1 ? 'skrót' : n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 12 || n % 100 > 14) ? 'skróty' : 'skrótów'); };
  load();

  // ---------- Wspólne ----------
  const U = { msg: '', undo: null, cat: null, keep: false };
  const info = (k) => SU() && SU().byKey(k);
  const tile = (x, w, cls) => `<span class="${cls || 'scico'}" aria-hidden="true" style="background:${x.m[2]}22;color:${x.m[2]}">${SU().ic(w, x.f[5])}</span>`;
  const go = (k) => { const x = info(k); if (x) SU().go(x.f); };
  const sw = (on, a, t, s) => `<button class="thsw scsw" role="switch" aria-checked="${on}" data-a="${a}"><span style="flex:1;min-width:0;display:flex;flex-direction:column;gap:2px"><span style="font-size:15px;font-weight:600">${t}</span><span style="font-size:12px;line-height:1.35;color:var(--muted)">${s}</span></span><span class="sw${on ? ' on' : ''}" aria-hidden="true"><span></span></span></button>`;

  // Gwiazdka w wyszukiwarce
  function star(k) {
    const on = has(k), lim = !on && full(), x = info(k), n = x ? x.f[1] : k;
    return `<button class="srstar${on ? ' on' : ''}" data-a="scstar" data-k="${esc(k)}" aria-pressed="${on}"${lim ? ' aria-disabled="true"' : ''} aria-label="${esc((on ? 'Usuń ze skrótów: ' : lim ? 'Limit 10 skrótów – nie można dodać: ' : 'Dodaj do skrótów: ') + n)}">${A.svg(20, 1.8, `<path d="${SU().ICON.star}"></path>`)}</button>`;
  }

  // Pasek na ekranie głównym (między nagłówkiem a kartą „Dziś”)
  function homeBar() {
    if (!SU()) return '';
    const l = ids();
    if (!l.length) return barSet() ? `<a class="schint" href="#/shortcuts">${A.svg(18, 1.8, `<path d="${SU().ICON.star}"></path>`)}<span>Dodaj skróty do najczęściej używanych funkcji</span></a>` : '';
    if (!barOn()) return '';
    const lb = db.labels;
    return `<nav class="scbar${lb ? '' : ' nolbl'}${l.length > 5 ? ' fade' : ''}" aria-label="Skróty">${l.map((k) => { const x = info(k); return `<button class="scb" data-a="scgo" data-k="${esc(k)}" aria-label="${esc(x.f[1])}">${tile(x, 22)}${lb ? `<span class="scl">${esc(x.f[1])}</span>` : ''}</button>`; }).join('')}</nav>`;
  }
  // Zakładka „Skróty” na ekranie „Szukaj i skróty”
  function tabHtml() {
    const l = ids();
    return `<div class="sctabhead"><div class="eyebrow">Moje skróty · ${l.length} z ${LIMIT}</div><a class="iconbtn soft" href="#/shortcuts" aria-label="Edytuj skróty">${A.svg(20, 1.8, '<path d="M4 20h4L19 9l-4-4L4 16v4Z"></path><path d="m13.5 6.5 4 4"></path>')}</a></div>
      ${l.length ? `<div class="scgrid">${l.map((k) => { const x = info(k); return `<button class="scg" data-a="scgo" data-k="${esc(k)}">${tile(x, 22)}<span class="scl">${esc(x.f[1])}</span></button>`; }).join('')}</div>`
        : `<div class="scempty"><div>Nie masz jeszcze skrótów. Dodaj najczęściej używane funkcje albo oznacz je gwiazdką w zakładce Szukaj.</div><a class="scaddlink" href="#/shortcuts">Dodaj skrót</a></div>`}
      <div class="scnote">Skrót otwiera funkcję z katalogu „Szukaj funkcji”. Wstecz wraca na ekran, z którego otwarto lupę.</div>`;
  }
  // Karta w Ustawieniach (obok „Powiadomienia”)
  function settingsCard() {
    const n = ids().length;
    return `<a class="ntset sccard" href="#/shortcuts"><div class="ico" style="background:#16253A;color:var(--accent)">${A.svg(22, 1.8, `<path d="${SU() ? SU().ICON.star : ''}"></path>`)}</div>
      <div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:3px"><div style="font-family:var(--display);font-size:17px;font-weight:600">Pasek skrótów</div><div style="font-size:13px;line-height:1.4;color:var(--muted)">${n ? n + ' z ' + LIMIT + ' · ' + (barOn() ? 'widoczny na ekranie głównym' : 'ukryty na ekranie głównym') : 'Najczęściej używane funkcje w jednym miejscu'}</div></div>
      <div style="flex:none;color:var(--muted);display:flex">${A.svg(18, 2, '<path d="m9 6 6 6-6 6"></path>')}</div></a>`;
  }
  // ---------- Ekran „Pasek skrótów” ----------
  function view() {
    const l = ids(), lim = full();
    const rows = l.map((k, i) => {
      const x = info(k);
      return `<div class="mwrap scw" data-id="${esc(k)}"><div class="mrev" aria-hidden="true">${A.svg(18, 2, '<path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3"></path>')}<span class="lbl">Usuń</span></div>
        <div class="mcard scrow" data-mswipe="sc" data-k="${esc(k)}"><button class="scgrip" data-scgrip="${esc(k)}" aria-label="${esc('Zmień kolejność: ' + x.f[1] + ' (pozycja ' + (i + 1) + ' z ' + l.length + '). Strzałki w górę i w dół przesuwają.')}">${A.svg(20, 2, '<circle cx="9" cy="6" r="1"></circle><circle cx="15" cy="6" r="1"></circle><circle cx="9" cy="12" r="1"></circle><circle cx="15" cy="12" r="1"></circle><circle cx="9" cy="18" r="1"></circle><circle cx="15" cy="18" r="1"></circle>')}</button>
          ${tile(x, 20, 'scico sm')}<span class="sct"><span class="n">${esc(x.f[1])}</span><span class="m">${esc(x.m[1])}</span></span>
          <button class="iconbtn soft" data-a="scdel" data-k="${esc(k)}" aria-label="${esc('Usuń skrót: ' + x.f[1])}">${A.svg(18, 2, '<path d="M6 6l12 12M18 6 6 18"></path>')}</button></div></div>`;
    }).join('');
    return `<main class="screen"><div class="topbar">${A.navBtns()}<h1>Pasek skrótów</h1><span class="hdrbtns" style="margin-left:auto"><a class="iconbtn soft" href="#/settings" aria-label="Ustawienia">${A.I.gear}</a></span></div>
      <div class="dscroll sclist" data-scroll="shortcuts">
        ${U.msg ? `<div class="okbox scmsg" role="status"><span style="flex:1">${esc(U.msg)}</span>${U.undo ? '<button class="linkbtn" data-a="scundo" aria-label="Cofnij usunięcie skrótu">Cofnij</button>' : ''}</div>` : ''}
        ${sw(barSet(), 'scbar', 'Pokaż pasek na ekranie głównym', 'Rząd ikon między nagłówkiem a kartą „Dziś”. Bez skrótów pasek się nie pokazuje.')}
        ${sw(db.labels, 'sclbl', 'Pokaż etykiety', 'Nazwa funkcji pod ikoną na pasku.')}
        <div class="eyebrow">Skróty · ${l.length} z ${LIMIT}</div>
        ${l.length ? `<div class="scrows" id="scrows">${rows}</div><div class="schelp" id="scgrip-hint">Przeciągnij uchwyt, aby zmienić kolejność. Przeciągnięcie w prawo usuwa skrót.</div>` : '<div class="scempty">Nie masz skrótów. Dodaj pierwszy przyciskiem poniżej.</div>'}
        <button class="scaddbtn${lim ? ' off' : ''}" data-a="scaddopen"${lim ? ' aria-disabled="true"' : ''}>${A.svg(20, 2, '<path d="M12 5v14M5 12h14"></path>')}<span>${lim ? 'Dodaj skrót (limit 10)' : 'Dodaj skrót'}</span></button>
        <div class="scnote">Skrótem może być dowolna funkcja z katalogu „Szukaj funkcji”. Ekran „Szukaj i skróty” (lupa) otwiera się zawsze na zakładce Szukaj; skróty są w drugiej zakładce. Skróty trafiają do kopii danych.</div>
      </div>${U.cat ? catOverlay() : ''}</main>`;
  }
  // Katalog funkcji (okno „Dodaj skrót”)
  function catRows() {
    const S = SU(), q = S.norm(U.cat.q || '').trim();
    const list = S.FUNCS.filter((f) => !q || S.norm(f[1] + ' ' + f[3] + ' ' + f[4] + ' ' + S.byKey(S.keyOf(f)).m[1]).indexOf(q) >= 0);
    const lim = full();
    return list.map((f) => { const k = S.keyOf(f), x = S.byKey(k), on = has(k), off = !on && lim; return `<button class="sccat${on ? ' on' : ''}" role="checkbox" aria-checked="${on}" data-a="sccatpick" data-k="${esc(k)}"${off ? ' aria-disabled="true"' : ''}>${tile(x, 20, 'scico sm')}<span class="sct"><span class="n">${esc(f[1])}</span><span class="m" style="color:${x.m[2]}">${esc(x.m[1])}</span></span><span class="sccheck" aria-hidden="true">${on ? A.svg(16, 3, '<path d="m5 12 5 5 9-10"></path>') : ''}</span></button>`; }).join('')
      + (list.length ? '' : '<div class="scempty">Brak pasujących funkcji.</div>');
  }
  const catCap = () => 'Skróty: ' + ids().length + ' z ' + LIMIT + (full() ? ' – limit osiągnięty. Usuń skrót, aby dodać inny.' : '');
  function catOverlay() {
    return `<div class="overlay" style="z-index:25" role="dialog" aria-modal="true" aria-label="Dodaj skrót">
      <div class="topbar"><h1 style="padding-left:6px">Dodaj skrót</h1><button class="iconbtn soft" style="margin-left:auto;width:auto;padding:0 12px;font-weight:600;color:var(--accent)" data-a="sccatclose">Gotowe</button></div>
      <div class="srtop"><div class="srfield"><label for="scq" class="sr-only">Szukaj funkcji</label><span class="srlens" aria-hidden="true">${A.svg(18, 2, '<circle cx="11" cy="11" r="7"></circle><path d="m20 20-3.5-3.5"></path>')}</span>
        <input id="scq" type="text" maxlength="40" autocomplete="off" placeholder="Szukaj funkcji" value="${esc(U.cat.q || '')}"></div>
        <div class="srcap" id="sccap" role="status">${esc(catCap())}</div></div>
      <div class="dscroll sccatlist" id="sccatlist" data-scroll="sc-cat">${catRows()}</div></div>`;
  }
  function onType(e) {
    if (!e.target || e.target.id !== 'scq' || !U.cat) return;
    U.cat.q = e.target.value.slice(0, 40);
    const l = document.getElementById('sccatlist'); if (l) { l.innerHTML = catRows(); l.scrollTop = 0; }
  }
  function swipeDelete(k) {
    const u = remove(k); if (!u) { A.render(); return; }
    const x = info(k); U.undo = u; U.msg = 'Usunięto skrót: ' + (x ? x.f[1] : k) + '.'; A.render();
  }

  // ---------- Kolejność: uchwyt (przeciąganie i strzałki) ----------
  let dr = null;
  function onDown(e) {
    const g = e.target.closest('[data-scgrip]'); if (!g || (e.pointerType === 'mouse' && e.button !== 0)) return;
    const list = document.getElementById('scrows'); if (!list) return;
    const wraps = Array.from(list.querySelectorAll('.scw')), me = g.closest('.scw');
    dr = { k: g.dataset.scgrip, y0: e.clientY, from: wraps.indexOf(me), wraps, me, h: me.getBoundingClientRect().height + 8, to: wraps.indexOf(me) };
    me.classList.add('lifting'); try { g.setPointerCapture(e.pointerId); } catch (err) {}
    e.preventDefault(); e.stopPropagation();
  }
  function onMove(e) {
    if (!dr) return;
    const dy = e.clientY - dr.y0, n = dr.wraps.length;
    dr.to = Math.max(0, Math.min(n - 1, dr.from + Math.round(dy / dr.h)));
    dr.me.style.transform = 'translateY(' + dy + 'px)';
    dr.wraps.forEach((w, i) => { if (w === dr.me) return; let s = 0; if (dr.to > dr.from && i > dr.from && i <= dr.to) s = -dr.h; if (dr.to < dr.from && i < dr.from && i >= dr.to) s = dr.h; w.style.transition = 'transform .15s'; w.style.transform = s ? 'translateY(' + s + 'px)' : ''; });
  }
  function onUp() {
    if (!dr) return; const d = dr; dr = null;
    if (d.to !== d.from) move(d.k, d.to);
    A.render(); const g = document.querySelector(`[data-scgrip="${CSS.escape(d.k)}"]`); if (g) g.focus();
  }
  function onKey(e) {
    const g = e.target.closest && e.target.closest('[data-scgrip]'); if (!g || (e.key !== 'ArrowUp' && e.key !== 'ArrowDown')) return;
    e.preventDefault(); const k = g.dataset.scgrip, i = ids().indexOf(k);
    move(k, i + (e.key === 'ArrowUp' ? -1 : 1)); A.render();
    const ng = document.querySelector(`[data-scgrip="${CSS.escape(k)}"]`); if (ng) ng.focus();
  }

  const refreshSearch = () => { if (SU() && A.route().name === 'search') SU().refresh(); else A.render(); };
  const actions = {
    scgo: (el) => go(el.dataset.k),
    scstar: (el) => {
      const k = el.dataset.k;
      if (has(k)) remove(k);
      else if (full()) { if (A.toast) A.toast('Limit 10 skrótów. Usuń skrót w „Pasek skrótów”, aby dodać inny.'); return; }
      else add(k);
      refreshSearch();
      const b = document.querySelector(`[data-a=scstar][data-k="${CSS.escape(k)}"]`); if (b) b.focus();
    },
    scbar: () => { setBar(!barSet()); A.render(); },
    sclbl: () => { setLabels(!db.labels); A.render(); },
    scdel: (el) => swipeDelete(el.dataset.k),
    scundo: () => { if (U.undo) { restore(U.undo); U.undo = null; U.msg = 'Przywrócono skrót.'; } A.render(); },
    scaddopen: (el) => { if (el.getAttribute('aria-disabled') === 'true') { U.msg = 'Limit 10 skrótów. Usuń skrót, aby dodać inny.'; U.undo = null; A.render(); return; } U.cat = { q: '' }; U.msg = ''; U.undo = null; A.render(); setTimeout(() => { const i = document.getElementById('scq'); if (i) i.focus(); }, 30); },
    sccatclose: () => { U.cat = null; A.render(); },
    sccatpick: (el) => {
      const k = el.dataset.k;
      if (has(k)) remove(k); else if (!full()) add(k); else return;
      const l = document.getElementById('sccatlist'), st = l ? l.scrollTop : 0;
      A.render(); const l2 = document.getElementById('sccatlist'); if (l2) l2.scrollTop = st;
      const c = document.getElementById('sccap'); if (c) c.textContent = catCap();
      const b = document.querySelector(`[data-a=sccatpick][data-k="${CSS.escape(k)}"]`); if (b) b.focus();
    }
  };
  function onEscape() { if (U.cat) { U.cat = null; return true; } return false; }
  function onRoute(r) { if (r.name !== 'shortcuts') { U.cat = null; U.msg = ''; U.undo = null; } }
  function init(app) {
    A = app; esc = app.esc; Object.assign(app.actions, actions);
    document.addEventListener('input', onType);
    document.addEventListener('pointerdown', onDown, true); document.addEventListener('pointermove', onMove); document.addEventListener('pointerup', onUp); document.addEventListener('pointercancel', onUp);
    document.addEventListener('keydown', onKey);
  }
  window.Shortcuts = { LIMIT, ids, has, add, remove, restore, move, barOn, setBar, setLabels, exportData, importData, checkData, summary, load };
  window.ShortcutsUI = { init, view, homeBar, tabHtml, settingsCard, star, swipeDelete, onEscape, onRoute };
})();
