/* MyLife – powiadomienia (v53, makieta: Notifications, decyzja właściciela: przez Worker Cloudflare).
   Ustawienia w localStorage['mylife.notif.v1'] = { dayList, dayH, dayM, task, hab, habH, habM, goal (v56) } (domyślnie wszystko włączone, 08:00).
   Jak to działa (aplikacja w przeglądarce nie może sama zaplanować powiadomienia na później):
   1. Telefon układa plan na 7 dni naprzód: lista zadań dnia (o dayH:dayM, tylko gdy są zadania), każde zadanie z godziną
      (o jego godzinie), lista nawyków (o habH:habM, tylko gdy są nawyki), przypomnienia nawyków z własną godziną (v72, N25). Pusty dzień – bez powiadomienia (decyzja 20.11.2026).
   2. Treść planu zostaje na telefonie – w pamięci Cache Storage „mylife-notif” (czyta ją service worker).
   3. Do pośrednika (ten sam Worker co dla Polar) trafiają tylko godziny (znaczniki czasu) i adres subskrypcji push.
      O czasie worker wysyła pusty „push” (bez treści), a service worker pokazuje powiadomienia, których pora właśnie minęła.
   Stan subskrypcji: localStorage['mylife.notif.push'] = { on, id, key, sig, at, err, ek } (ek, v97: '' | 'none' | 'bad' | 'srv' – kłopot z kluczem).
   Plan wysyłany jest tylko po zmianie listy godzin (np. nowe zadanie z godziną, zmiana ustawień, nowy dzień). */
(function () {
  'use strict';
  const C = window.Core;
  // v97 (Platforma 1): klucz właściciela do pośrednika (sekret PUSH_KEY w Cloudflare); tylko na telefonie, poza kopią danych
  const SKEY = 'mylife.notif.key';
  const KEY = 'mylife.notif.v1', PKEY = 'mylife.notif.push';
  const CACHE = 'mylife-notif', PLAN = 'notif-plan.json';
  const DAYS = 7, MAXT = 200;
  const DEF = { dayList: true, dayH: 8, dayM: 0, task: true, hab: true, habH: 8, habM: 0, goal: true };   // v56: goal – przypomnienia o terminach kamieni
  let cfg = load(), ps = loadP(), timer = null, busy = false;
  const listeners = [];
  const KEYTXT = {
    none: 'Powiadomienia działają, ale brakuje klucza. Bez niego pośrednik nie przyjmie nowych godzin i w ciągu 7 dni powiadomienia przestaną przychodzić.',
    bad: 'Pośrednik odrzucił klucz. Sprawdź, czy jest taki sam jak PUSH_KEY w Cloudflare. Nowe godziny nie zostały wysłane.',
    srv: 'W pośredniku nie ustawiono klucza (PUSH_KEY). Dodaj go w Cloudflare.'
  };
  const secret = () => { try { return localStorage.getItem(SKEY) || ''; } catch (e) { return ''; } };

  function load() {
    try { const o = JSON.parse(localStorage.getItem(KEY)); if (o && typeof o.dayList === 'boolean') return Object.assign({}, DEF, o); } catch (e) {}
    return Object.assign({}, DEF);
  }
  function loadP() { try { return Object.assign({ on: false, id: '', key: '', sig: '', at: 0, err: '' }, JSON.parse(localStorage.getItem(PKEY)) || {}); } catch (e) { return { on: false, id: '', key: '', sig: '', at: 0, err: '' }; } }
  function saveP() { try { localStorage.setItem(PKEY, JSON.stringify(ps)); } catch (e) {} notify(); }
  const notify = () => listeners.forEach((f) => { try { f(); } catch (e) {} });
  const get = () => Object.assign({}, cfg);
  function set(patch) {
    cfg = Object.assign({}, cfg, patch);
    cfg.dayH = ((+cfg.dayH % 24) + 24) % 24; cfg.habH = ((+cfg.habH % 24) + 24) % 24;
    cfg.dayM = ((Math.round(+cfg.dayM / 5) * 5 % 60) + 60) % 60; cfg.habM = ((Math.round(+cfg.habM / 5) * 5 % 60) + 60) % 60;
    try { localStorage.setItem(KEY, JSON.stringify(cfg)); } catch (e) {}
    changed();
  }
  // v72 (N25): przypomnienie ustawione w nawyku działa niezależnie od przełączników na ekranie Powiadomienia
  const anyOn = () => cfg.dayList || cfg.task || cfg.hab || cfg.goal || !!(window.Habits && window.Habits.own().some((h) => h.rem));
  const supported = () => 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window && location.protocol !== 'file:';
  const perm = () => ('Notification' in window ? Notification.permission : 'denied');
  const workerUrl = () => String((window.Polar && window.Polar.state().url) || (window.Polar && window.Polar.DEF_URL) || '').trim().replace(/\/+$/, '');
  const pad = C.pad;
  const at = (k, h, m) => { const d = C.parse(k); d.setHours(h, m, 0, 0); return d.getTime(); };
  const names = (arr) => { const s = arr.slice(0, 6).join(', '); return arr.length > 6 ? s + ' i ' + (arr.length - 6) + ' więcej' : s; };

  // ---------- Plan na 7 dni ----------
  function plan() {
    const T = C.todayKey(), now = Date.now(), out = [];
    for (let i = 0; i < DAYS; i++) {
      const k = C.addDays(T, i), when = i === 0 ? 'dziś' : i === 1 ? 'jutro' : C.dmy(k);
      const tasks = C.forDay(k).filter((x) => !x.done);
      if (cfg.dayList) {
        const L = tasks.map((x) => x.task.title);   // v64 (PL6): tylko zadania
        const t = at(k, cfg.dayH, cfg.dayM);
        if (L.length && t > now) out.push({ id: 'd|' + k, t, title: 'Plan dnia: ' + C.tasksWord(L.length), body: names(L), url: '#/plan/day', tag: 'mylife-day' });
      }
      if (cfg.task) tasks.forEach((x) => {
        const tm = /^(\d{1,2}):(\d{2})$/.exec(x.task.time || ''); if (!tm) return;
        const t = at(k, +tm[1], +tm[2]);
        if (t > now) out.push({ id: 't|' + x.task.id + '|' + k, t, title: x.task.title, body: 'Zadanie z planu dnia · ' + when + ', ' + pad(+tm[1]) + ':' + tm[2], url: '#/plan/day', tag: 'mylife-t' + x.task.id });
      });
      if (cfg.hab && window.Habits) {
        const H = window.Habits.forDay(k).filter((h) => !h.rem && !window.Habits.isDone(h, k));   // v72: z własną godziną – osobno
        const t = at(k, cfg.habH, cfg.habM);
        if (H.length && t > now) out.push({ id: 'h|' + k, t, title: 'Nawyki na dziś: ' + H.length, body: names(H.map((h) => h.name)), url: '#/habits', tag: 'mylife-hab' });
      }
      if (window.Habits) window.Habits.forDay(k).filter((h) => h.rem && !window.Habits.isDone(h, k)).forEach((h) => {
        const t = at(k, +h.rem.slice(0, 2), +h.rem.slice(3));
        if (t > now) out.push({ id: 'r|' + h.id + '|' + k, t, title: h.name, body: 'Przypomnienie o nawyku' + (h.goal ? ' · ' + window.Habits.qtyText(h, k) : ''), url: '#/habits', tag: 'mylife-hab' + h.id });
      });
    }
    // v56 (R16f, makieta Notifications): o 9:00 dzień przed terminem kamienia milowego aktywnego celu i w dniu terminu
    if (cfg.goal && window.Goals) window.Goals.reminders(T, C.addDays(T, DAYS - 1)).forEach((r) => {
      const t = at(r.k, 9, 0);
      if (t > now) out.push({ id: 'g|' + r.m.id + '|' + r.k, t, title: (r.when === 'jutro' ? 'Jutro' : 'Dziś') + ' termin kamienia: ' + r.m.name, body: 'Cel: ' + r.g.name, url: '#/goals/g/' + r.g.id, tag: 'mylife-goal' + r.m.id });
    });
    return out.sort((a, b) => a.t - b.t).slice(0, MAXT);
  }
  // Godziny do wysłania – pełne minuty, bez powtórzeń
  const times = (p) => [...new Set(p.map((x) => Math.floor(x.t / 60000) * 60000))].sort((a, b) => a - b);

  async function writePlan(p) {
    if (!('caches' in window)) return;
    try { const c = await caches.open(CACHE); await c.put(new Request(new URL(PLAN, location.href).href), new Response(JSON.stringify({ at: Date.now(), items: p }), { headers: { 'Content-Type': 'application/json' } })); } catch (e) {}
  }

  // ---------- Pośrednik ----------
  const b64u = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  function unb64u(s) { const b = atob(s.replace(/-/g, '+').replace(/_/g, '/') + '='.repeat((4 - s.length % 4) % 4)); const u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
  async function call(path, body) {
    let r;
    try { r = await fetch(workerUrl() + path, body ? { method: 'POST', headers: Object.assign({ 'Content-Type': 'application/json' }, path === '/push/sub' && secret() ? { Authorization: 'Bearer ' + secret() } : {}), body: JSON.stringify(body) } : {}); }
    catch (e) { throw new Error('Nie udało się połączyć z usługą powiadomień. Sprawdź internet i spróbuj ponownie.'); }
    let j = {}; try { j = await r.json(); } catch (e) {}
    const ek = r.status === 401 && j.error === 'bad_key' ? (secret() ? 'bad' : 'none') : j.error === 'no_push_key' ? 'srv' : '';
    if (ek) throw Object.assign(new Error(KEYTXT[ek]), { ek });
    if (!r.ok) throw new Error(j.error === 'no_kv' ? 'W workerze brakuje powiązania KV „PUSH” (zob. INSTALACJA.md, punkt 5).' : 'Pośrednik odpowiedział błędem ' + r.status + (j.error ? ' (' + j.error + ')' : '') + '.');
    return j;
  }
  async function subscription(force) {
    const reg = await navigator.serviceWorker.ready;
    let sub = await reg.pushManager.getSubscription();
    const k = await call('/push/key');
    if (!k.key) throw new Error('Pośrednik nie podał klucza powiadomień.');
    if (sub && (force || ps.key !== k.key)) { try { await sub.unsubscribe(); } catch (e) {} sub = null; }
    if (!sub) sub = await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: unb64u(k.key) });
    ps.key = k.key;
    return sub;
  }
  async function upload(force) {
    if (!ps.on || busy) return;
    const p = plan(), tm = times(p);
    await writePlan(p);
    const sig = tm.join(',');
    if (!force && sig === ps.sig) return;
    if (navigator.onLine === false) { ps.err = 'Brak połączenia z internetem. Godziny powiadomień zostaną wysłane po połączeniu.'; saveP(); return; }
    busy = true;
    try {
      const sub = await subscription(false);
      if (!ps.id) ps.id = b64u(crypto.getRandomValues(new Uint8Array(16)));
      await call('/push/sub', { id: ps.id, sub: sub.toJSON(), times: tm });
      ps.sig = sig; ps.at = Date.now(); ps.err = ''; ps.ek = '';
    } catch (e) { ps.err = e.message || String(e); ps.ek = e.ek || ps.ek || ''; }
    busy = false; saveP();
  }
  function changed() {
    clearTimeout(timer);
    timer = setTimeout(() => {
      if (!ps.on) { writePlan(plan()); return; }
      if (!anyOn()) { writePlan([]); if (ps.sig !== 'off') disable(true); return; }
      upload(false);
    }, 1500);
  }
  // Włączenie na tym telefonie – wymaga dotknięcia (zgoda na powiadomienia)
  async function enable() {
    if (!supported()) throw new Error('Ta przeglądarka nie obsługuje powiadomień push. Zainstaluj aplikację na ekranie głównym (Chrome na Androidzie).');
    const r = await Notification.requestPermission();
    if (r !== 'granted') throw new Error('Brak zgody na powiadomienia. Zezwól na nie w ustawieniach przeglądarki lub telefonu.');
    ps.on = true; ps.err = ''; ps.ek = ''; ps.sig = ''; saveP();
    await upload(true);
    if (ps.err) throw new Error(ps.err);
  }
  // v97: zapis klucza (puste pole = zapisany klucz, tylko sprawdzenie); przy włączonych powiadomieniach od razu wysyła godziny, żeby sprawdzić klucz
  async function setKey(v) {
    const k = String(v || '').trim() || secret(), bad = (t) => Object.assign(new Error(t), { field: true });   // field: błąd wpisu, klucz nie jest zapisywany
    if (!k) throw bad('Wpisz klucz powiadomień.');
    if (k.length < 16) throw bad('Klucz ma co najmniej 16 znaków.');
    if (!/^[!-~]+$/.test(k)) throw bad('Klucz może mieć tylko litery bez polskich znaków, cyfry i znaki, bez spacji.');
    try { localStorage.setItem(SKEY, k); } catch (e) { throw new Error('Nie udało się zapisać klucza w pamięci telefonu.'); }
    if (!ps.on) return;
    while (busy) await new Promise((r) => setTimeout(r, 100));   // trwa wysyłanie ze starym kluczem
    ps.ek = ''; ps.err = ''; ps.sig = ''; saveP();   // pusty podpis: bez sieci wyśle się po jej odzyskaniu
    await upload(true);
    if (ps.err) throw new Error(ps.err);
  }
  // Kłopot z kluczem przy włączonych powiadomieniach: '' | 'none' | 'bad' | 'srv' (notka na ekranie głównym i karta „Na tym telefonie”)
  const keyIssue = () => (!ps.on || !supported() || perm() !== 'granted' ? '' : !secret() ? 'none' : ps.ek || '');
  async function disable(keepOn) {
    const id = ps.id;
    if (!keepOn) ps.on = false;
    ps.sig = keepOn ? 'off' : ''; saveP();
    try { if (id) await call('/push/off', { id }); } catch (e) {}
    if (!keepOn) { try { const reg = await navigator.serviceWorker.ready; const s = await reg.pushManager.getSubscription(); if (s) await s.unsubscribe(); } catch (e) {} }
  }
  function status() {
    if (!supported()) return { kind: 'unsup' };
    if (perm() === 'denied') return { kind: 'denied' };
    if (!ps.on || perm() !== 'granted') return { kind: 'off' };
    if (keyIssue()) return { kind: 'key', issue: keyIssue(), err: KEYTXT[keyIssue()] };
    if (ps.err) return { kind: 'err', err: ps.err };
    return { kind: 'on', at: ps.at, n: times(plan()).length };
  }
  function init() {
    if (C.onChange) C.onChange(changed);
    window.addEventListener('hashchange', changed);
    document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') changed(); });
    window.addEventListener('online', () => { if (ps.err) changed(); });
    changed();
  }
  const onChange = (f) => listeners.push(f);

  window.Notif = { KEY, DEF, get, set, plan, times, init, changed, enable, disable, status, supported, onChange, isBusy: () => busy, retry: () => upload(true), setKey, hasKey: () => !!secret(), keyIssue };
})();
