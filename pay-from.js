/* MyLife – pole „Płatność z” w oknach zapisujących wydatek (v57, R17; makieta FinExpenses / SettleDebts / SettleCalc / DietShopping).
   Lista aktywów z Majątku (nazwa i kwota) + „Nie zmieniaj majątku”. Nowy wydatek startuje od zapamiętanego wyboru
   (`mylife.fin.spendfrom.v1`, także „Nie zmieniaj”), edycja – od aktywa wydatku. Pod polem: co się stanie po zapisie;
   gdy kwota przekracza wartość aktywa – ostrzeżenie i pole potwierdzenia, bez którego zapis jest zablokowany (decyzja 1).
   Stan pola trzyma okno-gospodarz w swoim obiekcie (st.pf – wybrane id albo undefined, st.pfConf – potwierdzenie).
   Gospodarz rejestruje kontekst: PayFrom.reg(ctx, { st: () => obiekt, amt: () => kwota, after: () => odświeżenie przycisków }). */
(function () {
  'use strict';
  const F = () => window.Fin;
  const R = {};
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  const reg = (ctx, o) => { R[ctx] = o; };
  // Wybrane aktywo ('' = nie zmieniaj); st.pf === undefined → zapamiętany wybór
  function sel(st) {
    if (!st) return '';
    if (st.pf === undefined) st.pf = F().spendFrom();
    return st.pf && F().assetById(st.pf) ? st.pf : '';
  }
  function info(st, amt) {
    const Fi = F(), a = Fi.assetById(sel(st));
    if (st && st.pfGone && !a) return { warn: false, text: 'Aktywo, z którego zapłacono, zostało usunięte – majątek nie zostanie zmieniony.' };
    if (!a) return { warn: false, text: 'Majątek nie zostanie zmieniony.' };
    const g = Fi.goalOf ? Fi.goalOf(a.id) : null;
    const extra = (Fi.inCush(a.id) ? ' Aktywo należy do Poduszki bezpieczeństwa – zmiana dotknie też Poduszki.' : '') + (g ? ' Aktywo jest powiązane z celem „' + g.name + '” – zmiana dotknie też celu.' : '');
    const avail = Fi.r2(a.val + (st && st.pfOwn && st.pfOwn.aid === a.id ? st.pfOwn.cut : 0));   // edycja: własna odjęta kwota wraca
    if (!(amt > 0)) return { warn: false, text: a.name + ': ' + Fi.money(avail) + '. Wpisz kwotę, aby zobaczyć, ile zostanie.' + extra };
    if (amt > avail) return { warn: true, avail, text: 'Kwota przekracza wartość aktywa: zostanie odjęte ' + Fi.money(avail) + ', a wydatek zostanie w pełnej kwocie ' + Fi.money(amt) + '.' + extra };
    return { warn: false, text: 'Po zapisie: ' + a.name + ' ' + Fi.money(avail) + ' → ' + Fi.money(Fi.r2(avail - amt)) + '.' + extra };
  }
  const blocked = (st, amt) => !!(info(st, amt).warn && !(st && st.pfConf));
  const confText = (i) => 'Rozumiem – odejmij tylko ' + F().money(i.avail || 0) + ', wydatek zostaje w pełnej kwocie';
  function confHtml(ctx, st, i) {
    if (!i.warn) return '';
    const on = !!(st && st.pfConf);
    return `<button class="pfconf" role="checkbox" aria-checked="${on}" data-pfconf="${ctx}"><span class="pfbox${on ? ' on' : ''}" aria-hidden="true"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#2A2415" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 5 5 9-10"></path></svg></span><span>${esc(confText(i))}</span></button>`;
  }
  // Pole w oknie (ctx – nazwa okna, unikalna na ekranie)
  function html(ctx, st, amt) {
    const Fi = F(), s = sel(st), i = info(st, amt), as = Fi.assets();
    const opt = (v, t) => `<option value="${esc(v)}"${v === s ? ' selected' : ''}>${esc(t)}</option>`;
    return `<div class="pff" data-pff="${ctx}"><label class="eyebrow" for="pf-${ctx}">Płatność z</label>
      <select id="pf-${ctx}" class="pfsel" data-pf="${ctx}">${opt('', 'Nie zmieniaj majątku')}${as.map((a) => opt(a.id, a.name + ' · ' + Fi.money(a.id === (st && st.pfOwn && st.pfOwn.aid) ? Fi.r2(a.val + st.pfOwn.cut) : a.val))).join('')}</select>
      <div class="pfnote${i.warn ? ' warn' : ''}" role="status" data-pfnote="${ctx}">${esc(i.text)}</div>
      <div data-pfc="${ctx}">${confHtml(ctx, st, i)}</div></div>`;
  }
  // Odświeżenie notki i potwierdzenia bez przerysowania (np. przy pisaniu kwoty)
  function live(ctx) {
    const r = R[ctx]; if (!r) return;
    const st = r.st(); if (!st) return;
    const amt = r.amt(), i = info(st, amt);
    if (!i.warn) st.pfConf = false;
    const n = document.querySelector(`[data-pfnote="${ctx}"]`); if (n) { n.textContent = i.text; n.classList.toggle('warn', i.warn); }
    const c = document.querySelector(`[data-pfc="${ctx}"]`); if (c) { const h = confHtml(ctx, st, i); if (c.innerHTML !== h) c.innerHTML = h; }
    if (r.after) r.after();
  }
  // Po zapisie: zapamiętanie wyboru (decyzje 2 i 6)
  const remember = (st) => F().setSpendFrom(sel(st));

  document.addEventListener('change', (e) => {
    const s = e.target.closest && e.target.closest('select[data-pf]'); if (!s) return;
    const r = R[s.dataset.pf]; if (!r) return; const st = r.st(); if (!st) return;
    st.pf = s.value; st.pfConf = false; st.pfGone = false; live(s.dataset.pf);
  });
  document.addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('[data-pfconf]'); if (!b) return;
    const r = R[b.dataset.pfconf]; if (!r) return; const st = r.st(); if (!st) return;
    st.pfConf = !st.pfConf; live(b.dataset.pfconf);
    const nb = document.querySelector(`[data-pfconf="${b.dataset.pfconf}"]`); if (nb) nb.focus();
  });

  window.PayFrom = { reg, sel, info, blocked, html, live, remember };
})();
