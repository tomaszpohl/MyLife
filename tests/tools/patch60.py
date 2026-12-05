p='/home/claude/mylive/train-ui.js'; s=open(p).read()
def rep(a,b,cnt=1):
    global s
    n=s.count(a); assert n==cnt,(n,a[:90]); s=s.replace(a,b)
# planMus rewrite
i=s.index("  function planMus(D) {"); j=s.index("  // Karta „Bez partii (n)”")
s=s[:i]+r'''  // v60 (makiety v313–v314): karta podglądu partii z mapą ciepła (serie) i zwijaniem; stan zwinięcia tylko do zmiany ekranu.
  const FOLD = () => T.fold || (T.fold = {});
  const foldBtn = (k, title) => { const f = !!FOLD()[k]; return `<button class="tmusfold" data-a="trmfold" data-k="${k}" aria-expanded="${!f}" aria-label="${esc(title + ' – ' + (f ? 'rozwiń' : 'zwiń'))}"><span>${title}</span><span class="ar${f ? '' : ' up'}">${K.down}</span></button>`; };
  const heatChip = (h, id) => `<span class="mhchip"><span class="d" style="background:${h.col(id)}" aria-hidden="true"></span>${esc(MU.by[id].n + ' · ' + h.txt(id))}</span>`;
  // Trening z dnia i formularz treningu
  function trainHeatCard(exs, k) {
    const sm = MU.sum(exs); if (!sm.has) return '';
    const h = MU.heatOf(exs), f = !!FOLD()[k];
    return `<div class="dcard tmuscard">${foldBtn(k, 'Partie w tym treningu')}
        ${f ? '' : `<div class="mchips">${h.ids.map((id) => heatChip(h, id)).join('')}</div>${MU.sil(h.fills, { label: 'Mapa ciepła partii w tym treningu, przód i tył' })}${MU.legend(h.note)}`}</div>`;
  }
  function liveTrainHeat() { const D = T.draft, el = document.querySelector('[data-tmus]'); if (D && !D.plan && el) el.innerHTML = trainHeatCard(D.ex, 'edit'); }
  // „Partie w tym planie” (formularz planu): chipy i sylwetka włączają filtr listy ćwiczeń.
  function planMus(D) {
    const sm = MU.sum(D.ex);
    if (!sm.has) return '';
    const h = MU.heatOf(D.ex), f = !!FOLD().plan;
    const mf = T.mf && (sm.mains.indexOf(T.mf) >= 0 || sm.auxs.indexOf(T.mf) >= 0) ? T.mf : null;
    const chipB = (id) => `<button class="tmfchip${mf === id ? ' on' : ''}" data-a="trmf" data-m="${id}" aria-pressed="${mf === id}" aria-label="${esc(MU.by[id].n + ': ' + h.txt(id) + (mf === id ? ' – filtr włączony' : ''))}"><span class="mhchip big"><span class="d" style="background:${h.col(id)}" aria-hidden="true"></span>${esc(MU.by[id].n + ' · ' + h.txt(id))}</span></button>`;
    return `<div class="dcard tmuscard">${foldBtn('plan', 'Partie w tym planie')}
        ${f ? '' : `<div class="tmfchips" role="group" aria-label="Partie w tym planie – dotknij, aby pokazać tylko ich ćwiczenia">${h.ids.map(chipB).join('')}</div>
        ${MU.sil(h.fills, { tap: 'trmf', label: 'Mapa ciepła partii w tym planie, przód i tył' })}${MU.legend(h.note)}`}
        ${mf ? `<button class="tmfclear" data-a="trmf" data-m="">Filtr: ${esc(MU.by[mf].n)} · pokaż wszystkie ćwiczenia</button>` : ''}
        ${f ? '' : `<div class="tmusnote">Dotknij partii albo obszaru sylwetki, aby pokazać tylko ćwiczenia z tą partią.${sm.none ? ' Bez partii: ' + pl(sm.none, 'ćwiczenie', 'ćwiczenia', 'ćwiczeń') + '.' : ''}</div>`}</div>`;
  }
'''+s[j:]
# viewDay card
i=s.index("        ${(() => { const sm = isPol(w) ? null : MU.sum(w.ex); return sm && sm.has ? `<div class=\"dcard tmuscard\"><div class=\"tmush\">Partie w tym treningu</div>")
j=s.index("\n",i)
s=s[:i]+"        ${isPol(w) ? '' : trainHeatCard(w.ex, 'day')}"+s[j:]
# edit form: card at top
rep("""        <div class="eyebrow" style="margin-top:2px">Ćwiczenia</div>
        ${exs}""","""        ${P2 ? '' : `<div data-tmus>${D.src === 'polar' ? '' : trainHeatCard(D.ex, 'edit')}</div>`}
        <div class="eyebrow" style="margin-top:2px">Ćwiczenia</div>
        ${exs}""")
# live updates
rep("""      else if (k === 'train-n') x.sets[j].n = clean(false, 2);""","""      else if (k === 'train-n') { x.sets[j].n = clean(false, 2); liveTrainHeat(); livePlanMus(); }""")
rep("""liveMus(i); livePlanMus(); }""","""liveMus(i); livePlanMus(); liveTrainHeat(); }""")
# action fold
rep("""    trmpidx: () => { T.mpid = null; R(); },""","""    trmpidx: () => { T.mpid = null; R(); },
    trmfold: (el) => { const F = FOLD(), k = el.dataset.k; F[k] = !F[k]; R(); const b = document.querySelector('[data-a=trmfold][data-k="' + k + '"]'); if (b) b.focus(); },""")
rep("""      T.cat = null; T.tdd = false; T.dup = null; T.smsg = null; T.mp = null;""","""      T.cat = null; T.tdd = false; T.dup = null; T.smsg = null; T.mp = null; T.fold = {};   // v60: zwinięcie kart partii nie jest pamiętane""")
open(p,'w').write(s); print('ok')
