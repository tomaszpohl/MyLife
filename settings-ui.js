/* MyLife – ekran Ustawienia i kopia danych (zapis i wczytanie); do v81 część app.js. */
(function () {
  'use strict';
  const C = window.Core;
  const ST = { tab: 'gen' };   // v91: zakładka Ustawień (Ogólne / Dane / Integracje), tylko w pamięci
  let A, S, I, esc, navBtns, srchBtn, back, render, longDay, downloadBlob;

  // ---------- v88 (Platforma 11): przypomnienie o kopii danych ----------
  // Klucz `mylife.bkremind.v1` = { first, snooze }: first – dzień, w którym aplikacja pierwszy raz zobaczyła dane bez żadnej kopii;
  // snooze – dzień, do którego notka na ekranie głównym jest schowana („Później”). Poza kopią, bez migracji.
  const BK_KEY = 'mylife.bkremind.v1', BK_DAYS = 30, BK_SNOOZE = 7;
  const isDay = (x) => typeof x === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(x);
  function bkState() {
    try { const o = JSON.parse(localStorage.getItem(BK_KEY)); return { first: o && isDay(o.first) ? o.first : '', snooze: o && isDay(o.snooze) ? o.snooze : '' }; } catch (e) { return { first: '', snooze: '' }; }
  }
  function bkSave(s) { try { localStorage.setItem(BK_KEY, JSON.stringify(s)); } catch (e) { console.warn('Nie zapisano ustawienia przypomnienia o kopii', e); } }
  // Czy w którymkolwiek z siedmiu modułów są wpisy użytkownika (Pasek skrótów i ustawienia się nie liczą).
  function hasData() {
    const n = (a) => Array.isArray(a) ? a.length : 0, k = (o) => (o && typeof o === 'object') ? Object.keys(o).length : 0;
    try {
      const t = C.exportData(); if (n(t.tasks)) return true;
      if (window.Diet) { const d = window.Diet.exportData(); if (n(d.menus) || n(d.acts) || k(d.journal) || k(d.weights) || n(d.body) || (d.products && n(d.products.list))) return true; }
      if (window.Fin) { const f = window.Fin.exportData(); if (n(f.exp) || n(f.inc) || (f.worth && n(f.worth.items)) || n(f.goals) || n(f.inv) || n(f.invGoals) || (f.cush && n(f.cush.items)) || (f.emer && n(f.emer.items))) return true; }
      if (window.Train) { const r = window.Train.exportData(); if (n(r.list) || (r.rec && n(r.rec.list)) || (r.plans && n(r.plans.list))) return true; }
      if (window.Settle) { const s = window.Settle.exportData(); if ((s.debts && n(s.debts.list)) || (s.groups && n(s.groups.list))) return true; }
      if (window.Habits && n(window.Habits.exportData().list)) return true;
      if (window.Goals && n(window.Goals.exportData().goals)) return true;
    } catch (e) { console.warn('Nie sprawdzono, czy są dane do kopii', e); }
    return false;
  }
  // { due, kind: 'old' | 'none', days, hidden } – due: pokaż ostrzeżenie w Ustawieniach; hidden: notka na ekranie głównym odłożona.
  function bkStatus() {
    const T = C.todayKey(), lb = C.lastBackup(), st = bkState();
    if (!hasData()) return { due: false };
    let due = false, kind = 'old', days = 0;
    if (lb && isDay(lb)) { days = C.diffDays(lb, T); due = days >= BK_DAYS; }
    else {
      kind = 'none';
      if (!st.first) { st.first = T; bkSave(st); }
      days = C.diffDays(st.first, T); due = days >= BK_DAYS;
    }
    return { due, kind, days, hidden: !!st.snooze && T < st.snooze };
  }
  const warnIco = () => I.warn;
  function homeNote() {
    const s = bkStatus(); if (!s.due || s.hidden) return '';
    const txt = s.kind === 'old' ? `Ostatnia kopia: ${s.days} dni temu. Zapisz nową w Ustawieniach.` : 'Nie masz kopii danych. Zapisz ją, zanim zmienisz telefon.';
    return `<div class="bknote" role="status"><div class="bkrow">${warnIco()}<div class="bktx"><b>Czas na kopię danych</b><span>${esc(txt)}</span></div></div>
      <div class="bkbtns"><button class="bkgo" data-a="bkhome">Zapisz kopię</button><button class="bklater" data-a="bklater">Później</button></div></div>`;
  }
  function scrollToBackup() { setTimeout(() => { const e = document.getElementById('bkcard'); if (e && e.scrollIntoView) e.scrollIntoView({ block: 'start' }); }, 60); }

  function viewSettings() {
    const lb = C.lastBackup(), bs = bkStatus();
    const lbText = bs.due ? (bs.kind === 'none' ? 'brak' : bs.days + ' dni temu') : !lb ? 'brak' : lb === C.todayKey() ? 'dziś' : lb === C.addDays(C.todayKey(), -1) ? 'wczoraj' : longDay(lb);
    const st = S.set;
    return `<main class="screen">
      <div class="topbar">${navBtns('Wróć', 'sback')}<h1>Ustawienia</h1>${window.SearchUI ? '<span style="margin-left:auto">' + srchBtn() + '</span>' : ''}</div>
      <div class="form tight" style="gap:14px;padding-bottom:calc(20px + var(--safe-bottom))" data-scroll="settings" data-st="${ST.tab}">
        <div class="seg ntseg stseg" role="tablist">${[['gen', 'Ogólne'], ['dat', 'Dane'], ['int', 'Integracje']].map(([v, l]) => `<button role="tab" class="${(ST.tab) === v ? 'on' : ''}" aria-selected="${(ST.tab) === v}" data-a="sttab" data-v="${v}">${l}</button>`).join('')}</div>
        <div class="sttg" data-t="gen">
        ${window.NotifUI ? window.NotifUI.settingsCard() : ''}
        ${window.ShortcutsUI ? window.ShortcutsUI.settingsCard() : ''}
        <section class="scard">
          <div class="eyebrow">Przechowywanie danych</div>
          <div style="display:flex;align-items:flex-start;gap:12px">
            <div class="sico">${I.lockL}</div>
            <div style="display:flex;flex-direction:column;gap:4px">
              <div style="font-family:var(--display);font-size:17px;font-weight:600">Dane tylko na tym telefonie</div>
              <details class="mkmore"><summary>Więcej</summary><div class="para" style="line-height:1.45">Zadania i ustawienia są zapisywane w pamięci aplikacji. Aplikacja działa bez internetu i nie wysyła Twoich danych na żadne serwery${window.GCal && window.GCal.state().on ? ' – poza zadaniami z godziną i wydarzeniami synchronizowanymi z połączonym Kalendarzem Google' : ''}${window.Polar && window.Polar.state().on ? (window.GCal && window.GCal.state().on ? '; treningi z Polar Flow są tylko pobierane (przez pośrednika)' : ' – treningi z Polar Flow są tylko pobierane (przez pośrednika)') : ''}.${window.Notif && ['on', 'err', 'key'].indexOf(window.Notif.status().kind) >= 0 ? ' Przy włączonych powiadomieniach do pośrednika trafiają godziny przypomnień i adres subskrypcji.' : ''}${window.ProdUI && window.ProdUI.offOn() ? ' Przy wyszukiwaniu produktów online do Open Food Facts trafia (przez pośrednika) kod lub nazwa szukanego produktu.' : ''}</div></details>
            </div>
          </div>
          <div style="display:flex;flex-direction:column">
            <div class="kv"><span>Miejsce zapisu</span><span>Pamięć aplikacji</span></div>
            <div class="kv"><span>Ostatnia kopia</span><span${bs.due ? ' class="bad"' : ''}>${esc(lbText)}</span></div>
            <div class="kv" style="padding-bottom:0"><span>Wersja aplikacji</span><span>${A.version}</span></div>
          </div>
          ${bs.due ? `<button class="bkset" data-a="bkset">${warnIco()}<span>Zapisz kopię danych</span></button>` : ''}
          <div class="warnbox">${I.warn}<span>Odinstalowanie aplikacji lub wyczyszczenie jej danych usuwa wszystkie zadania, dietę, finanse, treningi, rozliczenia, nawyki i cele. Zrób kopię przed zmianą telefonu.</span></div>
        </section>
        </div>
        <div class="sttg" data-t="dat">
        <section class="scard" id="bkcard" style="gap:12px">
          <div class="eyebrow">Kopia danych</div>
          <button class="bigbtn" data-a="export">${I.download}<span class="two"><span>Zapisz kopię do pliku</span><span>Zapisze dane z wybranych modułów</span></span></button>
          <button class="bigbtn" data-a="askload">${I.upload}<span class="two"><span>Wczytaj kopię z pliku</span><span>Zastąpi dane na tym telefonie</span></span></button>
          <input id="importFile" class="sr-only" type="file" accept="application/json,.json" data-in="import" tabindex="-1" aria-hidden="true">
          ${S.bk ? viewBackupPicker() : ''}
          ${st.msg ? `<div class="okbox" role="status">${st.err ? I.warn : I.ok}<span>${esc(st.msg)}</span></div>` : ''}
        </section>
        ${window.DietUI ? window.DietUI.settingsSections() : ''}
        ${window.XlsxExport ? window.XlsxExport.settingsSections() : ''}
        </div>
        <div class="sttg" data-t="int">
        ${window.ProdUI ? window.ProdUI.settingsCard() : ''}
        ${window.GCalUI ? window.GCalUI.settingsSection() : ''}
        ${window.PolarUI ? window.PolarUI.settingsSection() : ''}
        </div>
      </div>
    </main>`;
  }

  // Wybór modułów kopii (zapis i wczytanie) – panel w karcie „Kopia danych”, jak w makiecie.
  function viewBackupPicker() {
    const b = S.bk, load = b.mode === 'load', none = !b.tasks && !b.diet && !b.fin && !b.train && !b.settle && !b.habits && !b.goals && !b.sc;
    const mods = [['tasks', 'Zadania'], ['diet', 'Dieta'], ['fin', 'Finanse'], ['train', 'Trening'], ['settle', 'Rozliczenia'], ['habits', 'Nawyki'], ['goals', 'Cele']].concat(window.Shortcuts ? [['sc', 'Pasek skrótów']] : []);   // v57: skróty jako osobna pozycja   // v53: szósty moduł – Nawyki; v56: siódmy – Cele
    return `<div class="bkpick${load ? ' load' : ''}" role="group" aria-label="${load ? 'Które moduły wczytać z kopii?' : 'Które moduły zapisać w kopii?'}">
      <div style="font-size:14px;font-weight:600;color:var(--text)">${load ? 'Które moduły wczytać z kopii?' : 'Które moduły zapisać w kopii?'}</div>
      ${load ? '<div style="font-size:13px;line-height:1.45;color:#F2D9A0">Zaznaczone moduły zastąpią obecne dane na tym telefonie. Pozostałe zostaną bez zmian. Najpierw zapisz kopię, jeśli chcesz zachować obecne dane.</div>' : ''}
      ${mods.map(([k, t]) => `<button class="bkmod${b[k] ? ' on' : ''}" role="checkbox" aria-checked="${!!b[k]}" data-a="bktoggle" data-k="${k}"><span class="cbox">${b[k] ? I.check : ''}</span><span>${t}</span></button>`).join('')}
      ${none ? '<div role="alert" style="font-size:13px;color:var(--danger)">Zaznacz co najmniej jeden moduł.</div>' : ''}
      <div style="display:flex;gap:10px">
        <button class="btn-cancel small" data-a="bkclose">Anuluj</button>
        <button class="${load ? 'btn-gold' : 'primary'}" style="height:48px" data-a="bkok"${none ? ' disabled' : ''}>${load ? 'Wybierz plik…' : 'Zapisz kopię'}</button>
      </div></div>`;
  }

  // ---------- Akcje ----------
  const actions = {
    sback: () => { S.set = { loadStep: 0, msg: '' }; S.bk = null; if (window.DietUI) window.DietUI.resetSettings(); if (window.GCalUI) window.GCalUI.reset(); if (window.PolarUI) window.PolarUI.reset(); if (window.XlsxExport) window.XlsxExport.reset(); back(); },
    export: () => { ST.tab = 'dat'; S.set = { loadStep: 0, msg: '' }; S.bk = { mode: 'save', tasks: true, diet: true, fin: true, train: true, settle: true, habits: true, goals: true, sc: true }; render(); },
    bktoggle: (el) => { S.bk[el.dataset.k] = !S.bk[el.dataset.k]; render(); },
    bkclose: () => { S.bk = null; render(); },
    bkok: () => {
      const b = S.bk; if (!b) return;
      if (b.mode === 'save') {
        const modules = {};
        if (b.tasks) modules.tasks = C.exportData();
        if (b.diet && window.Diet) modules.diet = window.Diet.exportData();
        if (b.fin && window.Fin) modules.fin = window.Fin.exportData();
        if (b.train && window.Train) modules.train = window.Train.exportData();
        if (b.settle && window.Settle) modules.settle = window.Settle.exportData();
        if (b.habits && window.Habits) modules.habits = window.Habits.exportData();
        if (b.goals && window.Goals) modules.goals = window.Goals.exportData();
        if (b.sc && window.Shortcuts) modules.shortcuts = window.Shortcuts.exportData();
        const name = 'mylife-kopia-' + C.todayKey() + '.json';
        downloadBlob(new Blob([JSON.stringify({ app: 'MyLife', version: 2, exported: new Date().toISOString(), modules }, null, 1)], { type: 'application/json' }), name);
        try { localStorage.setItem('mylive.lastBackup', C.todayKey()); } catch (e) {}
        S.bk = null;
        S.set = { loadStep: 0, msg: 'Zapisano plik ' + name + ' (' + [b.tasks ? 'zadania' : '', b.diet ? 'dieta' : '', b.fin ? 'finanse' : '', b.train ? 'trening' : '', b.settle ? 'rozliczenia' : '', b.habits ? 'nawyki' : '', b.goals ? 'cele' : '', b.sc ? 'pasek skrótów' : ''].filter(Boolean).join(', ').replace(/, ([^,]*)$/, ' i $1') + ')' };
      } else {
        // Wczytanie: najpierw wybór modułów, potem plik (jak w makiecie).
        const f = document.getElementById('importFile'); if (f) f.click();
        return;
      }
      render();
    },
    // v88 (Platforma 11): z notki na ekranie głównym do zapisu kopii w Ustawieniach; „Później” chowa notkę na 7 dni
    bkhome: () => { A.go('#/settings'); setTimeout(() => { actions.export(); scrollToBackup(); }, 60); },
    sttab: (el) => { ST.tab = el.dataset.v; render(); },
    bkset: () => { actions.export(); scrollToBackup(); },
    bklater: () => { const s = bkState(); s.snooze = C.addDays(C.todayKey(), BK_SNOOZE); bkSave(s); render(); },
    askload: () => { ST.tab = 'dat'; S.set = { loadStep: 0, msg: '' }; S.bk = { mode: 'load', tasks: true, diet: true, fin: true, train: true, settle: true, habits: true, goals: true, sc: true }; render(); },
  };
  // Wybrany plik kopii (zdarzenie „change” pola w karcie „Kopia danych”; delegacja w app.js).
  function onImport(el) {
    const f = el.files && el.files[0]; if (!f) return;
    const want = S.bk && S.bk.mode === 'load' ? { tasks: S.bk.tasks, diet: S.bk.diet, fin: S.bk.fin, train: S.bk.train, settle: S.bk.settle, habits: S.bk.habits, goals: S.bk.goals, sc: S.bk.sc } : { tasks: true, diet: true, fin: true, train: true, settle: true, habits: true, goals: true, sc: true };
    f.text().then((txt) => {
      let p;
      try { p = JSON.parse(txt); } catch (e) { throw new Error('Plik jest uszkodzony albo to nie jest kopia MyLife.'); }
      // Kopia v5+: { modules: { tasks, diet } }; starsza (v1–v4): same zadania.
      const data = p && p.modules ? p.modules : (p && Array.isArray(p.tasks) ? { tasks: p } : null);
      if (!data || (!data.tasks && !data.diet && !data.fin && !data.train && !data.settle && !data.habits && !data.goals && !data.shortcuts)) throw new Error('To nie jest kopia MyLife.');
      const missing = [want.tasks && !data.tasks ? 'Zadania' : '', want.diet && !data.diet ? 'Dieta' : '', want.fin && !data.fin ? 'Finanse' : '', want.train && !data.train ? 'Trening' : '', want.settle && !data.settle ? 'Rozliczenia' : '', want.habits && !data.habits ? 'Nawyki' : '', want.goals && !data.goals ? 'Cele' : '', want.sc && window.Shortcuts && !data.shortcuts ? 'Pasek skrótów' : ''].filter(Boolean);
      // v76 (D1): najpierw sprawdzenie wszystkich wybranych modułów, zapis dopiero po pozytywnym wyniku
      const chk = [[want.tasks && data.tasks, 'Zadania', () => C.checkData(data.tasks)], [want.diet && data.diet && window.Diet, 'Dieta', () => window.Diet.checkData(data.diet)],
        [want.fin && data.fin && window.Fin, 'Finanse', () => window.Fin.checkData(data.fin)], [want.train && data.train && window.Train, 'Trening', () => window.Train.checkData(data.train)],
        [want.settle && data.settle && window.Settle, 'Rozliczenia', () => window.Settle.checkData(data.settle)], [want.habits && data.habits && window.Habits, 'Nawyki', () => window.Habits.checkData(data.habits)],
        [want.goals && data.goals && window.Goals, 'Cele', () => window.Goals.checkData(data.goals)], [want.sc && data.shortcuts && window.Shortcuts, 'Pasek skrótów', () => window.Shortcuts.checkData(data.shortcuts)]].filter((x) => x[0]);
      if (!chk.length) throw new Error('W pliku nie ma wybranych modułów (' + missing.join(', ') + ').');
      chk.forEach((x) => { try { x[2](); } catch (e) { const m = String((e && e.message) || 'błędne dane.'); const er = new Error(x[1] + ' – ' + m.charAt(0).toLowerCase() + m.slice(1)); er.mod = true; throw er; } });
      const done = [];
      if (want.tasks && data.tasks) done.push('zadania: ' + C.tasksWord(C.importData(data.tasks)));
      if (want.diet && data.diet && window.Diet) { window.Diet.importData(data.diet); done.push('dieta: ' + window.Diet.summary()); }
      if (want.fin && data.fin && window.Fin) { window.Fin.importData(data.fin); done.push('finanse: ' + window.Fin.summary()); }
      if (want.train && data.train && window.Train) { window.Train.importData(data.train); done.push('trening: ' + window.Train.summary()); }
      if (want.settle && data.settle && window.Settle) { window.Settle.importData(data.settle); done.push('rozliczenia: ' + window.Settle.summary()); }
      else if (want.fin && data.fin && window.Settle) window.Settle.reconcileLiabs();   // v65 (RZ2): kopia samych Finansów
      if (want.habits && data.habits && window.Habits) { window.Habits.importData(data.habits); done.push('nawyki: ' + window.Habits.summary(data.habits)); }
      if (want.goals && data.goals && window.Goals) { window.Goals.importData(data.goals); done.push('cele: ' + window.Goals.summary(data.goals)); }
      if (want.sc && data.shortcuts && window.Shortcuts) { window.Shortcuts.importData(data.shortcuts); done.push('pasek skrótów: ' + window.Shortcuts.summary()); }
      S.set = { loadStep: 0, msg: 'Wczytano kopię – ' + done.join('; ') + '. Pozostałe moduły bez zmian.' + (missing.length ? ' W pliku nie było: ' + missing.join(', ') + '.' : '') };
      S.bk = null; render();
    }).catch((err) => { const m = String((err && err.message) || ''); S.set = { loadStep: 0, msg: 'Nic nie wczytano, dane w aplikacji bez zmian. Przyczyna: ' + (!m ? 'nieznany błąd.' : err.mod ? m : m.charAt(0).toLowerCase() + m.slice(1)), err: true }; S.bk = null; render(); });
    el.value = '';
  }

  function init(app) {
    A = app;
    ({ S, I, esc, navBtns, srchBtn, back, render, longDay, downloadBlob } = A);
    Object.assign(A.actions, actions);
  }
  window.SettingsUI = { init, view: viewSettings, onImport, homeNote, backupStatus: bkStatus, setTab: (t) => { ST.tab = t; } };
})();
