# Porównanie wyglądu przed i po zmianie w CSS: zrzuty ekranów i wyliczone style wszystkich elementów.
# Nie jest testem z run.py. Dane zmyślone; wyniki zapisuje poza repozytorium.
#   py tests/tools/zrzuty.py zrob <folder> [<folder aplikacji>]
#   py tests/tools/zrzuty.py porownaj <folder przed> <folder po>
import asyncio, gzip, json, os, subprocess, sys
from paths import PDF, ROOT, OUT, wait_port

PORT = 8899
TIME = '2026-12-16T10:00:00'          # stała data i godzina (środa)
SHOT = (390, 844)                     # zrzuty i style
SMALL = (360, 640)                    # tylko style: reguły @media dla małych ekranów

RANDOM = "(()=>{let s=1;Math.random=()=>(s=(s*16807)%2147483647)/2147483647;})()"
NOANIM = "*,*::before,*::after{transition:none!important;animation:none!important;caret-color:transparent!important}"

SEED = """()=>{ const T=Core.todayKey(), A=(n)=>Core.addDays(T,n);
 for (let i=0;i<14;i++){ const b=Core.blankTask(T); b.title='Zadanie numer '+(i+1)+(i%3?'':' z dłuższym tytułem'); if(i<3) b.time='1'+i+':00'; Core.upsert(b); }
 TrainRec.upsert({id:0,name:'Spacer',dur:'30',start:A(-40),rep:{type:'daily'},habit:true});
 const S=(kg,r)=>({name:'Wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:kg,reps:r}]});
 for (let i=0;i<12;i++) Train.upsert({id:0,d:A(-3*i),name:'Klatka '+i,tags:['siłowy'],ex:[S(40+i,10),{name:'Rower',kind:'car',min:20,iv:false,ivs:[],watts:150+i,km:5}]});
 const ex=[]; for(let i=0;i<30;i++) ex.push({date:A(-i),desc:'Wydatek '+i,amt:10+i,cat:Fin.activeCats()[i%5].id}); Fin.addExpenses(ex);
 Fin.addIncome({date:A(-5),desc:'Pensja',amt:8000,cat:Fin.ICATS[0].id});
 Fin.addItem && Fin.addItem('a','Konto',10000); Fin.addItem && Fin.addItem('l','Kredyt',3000);
 for(let i=0;i<6;i++) Settle.addDebt(i%2?'owe':'recv','Osoba '+i,100+i,'za coś',A(-i));
 const g=Settle.addGroup('Wyjazd',['Ja','Ania','Bartek']); for(let i=0;i<8;i++) Settle.addPay(g.id,['Ja','Ania','Bartek'][i%3],50+i,'płatność '+i,T,[]); Settle.setMe(g.id,'Ja');
 ['Woda 2 l','Czytanie 20 min','Spacer 30 min','Medytacja','Bez słodyczy','Joga'].forEach((n,i)=>Habits.upsert({name:n,color:'#5BD0E8',days:[],sync:i<3}));
 for(let i=0;i<10;i++) Diet.setWeight && Diet.setWeight(A(-i), 84-i*0.1);
 const u=Core.blankTask(T); u.title='Zadanie z podzadaniami'; u.time='08:00'; u.subs=[{id:Core.newSubId(),title:'Pierwszy krok'},{id:Core.newSubId(),title:'Drugi krok'}]; const v=Core.upsert(u);
 const plan=Train.planUpsert({id:0,name:'Plan A',tags:['siłowy'],ex:[S(50,8)]});
 localStorage.setItem('mylife.shortcuts.v1', JSON.stringify({ids:['fin:Wydatki','diet:Lista zakupów','train:Postępy'],bar:true,labels:true}));
 return { g:g.id, t:Core.all()[0].id, w:Train.list()[0].id, u:v.id };
}"""

# style każdego elementu (także ::before i ::after), klucz = ścieżka w drzewie
STYLES = """()=>{ const out={}; const names=[...getComputedStyle(document.body)].filter(n=>!n.startsWith('--'));
 const walk=(e,path)=>{ for (const ps of [null,'::before','::after','::placeholder']) {
     if (ps==='::placeholder' && !e.placeholder) continue;
     const s=getComputedStyle(e,ps); if ((ps==='::before'||ps==='::after') && (s.content==='none'||s.content==='normal')) continue;
     out[path+(ps||'')]=names.map(n=>s.getPropertyValue(n)); }
   [...e.children].forEach((c,i)=>walk(c,path+'>'+c.tagName.toLowerCase()+(typeof c.className==='string'&&c.className?'.'+c.className.trim().split(/ +/).join('.'):'')+':'+i)); };
 walk(document.body,'body'); return {names, els:out}; }"""

BOTTOM = "()=>{ let n=0; document.querySelectorAll('#app, #app *').forEach(e=>{ if(/(auto|scroll)/.test(getComputedStyle(e).overflowY) && e.scrollHeight>e.clientHeight+2){ e.scrollTop=e.scrollHeight; n++; } }); return n; }"


def act(name):
    # selektor składany, żeby raport pokrycia akcji w run.py nie liczył tego narzędzia jako testu
    return f'[data-{"a"}={name}]'


def screens(ids, mid):
    """(nazwa, adres, akcje do kliknięcia)"""
    r = lambda name, url, *clicks: (name, url, list(clicks))
    plain = ['', 'today', 'summary', 'plan/day', 'plan/week', 'plan/month', 'task/new', f"task/{ids['t']}", 'settings', 'syncerr', 'notif', 'search', 'shortcuts',
             'diet', 'diet/menus', f'diet/menu/{mid}', 'diet/plan', 'diet/shop', 'diet/journal', 'diet/weight', 'diet/body',
             'fin', 'fin/worth', 'fin/exp', 'fin/exp/cat', 'fin/plan', 'fin/cush', 'fin/goals', 'fin/inv', 'fin/result',
             'train', 'train/plan', 'train/plan/new', 'train/cal', 'train/history', 'train/progress', 'train/recur', 'train/edit/new', f"train/day/{ids['w']}",
             'settle', 'settle/debts', 'settle/debts/owe', 'settle/groups', f"settle/group/{ids['g']}", f"settle/calc/{ids['g']}",
             'habits', 'habits/progress', 'habits/edit/new', 'goals', 'goals/edit/new']
    out = [r(u.replace('/', '_') or 'glowny', '#/' + u) for u in plain]
    out += [r('okno_kopia', '#/settings', act('export')),
            r('okno_wydatek', '#/fin/exp', act('faddopen')),
            r('okno_wiecej_fin', '#/fin', act('nbmore')),
            r('okno_wiecej_dieta', '#/diet', act('nbmore')),
            r('zakupy_lista', '#/diet/shop', act('dshopall'), act('dshopgen')),
            r('zakupy_zrodlo', '#/diet/shop', act('dshopall'), act('dshopgen'), act('dshopsrc')),
            r('kategorie', '#/fin/exp', act('faddopen'), act('fcatsopen')),
            r('zadanie_podzadania', f"#/task/{ids['u']}"),
            r('dzien_podzadania', '#/plan/day', f".row-wrap[data-id='{ids['u']}'] " + act('subtog')),
            r('trening_ostatnie', f"#/train/edit/{ids['w']}"),
            r('trening_zaplanuj', '#/train/plan', act('trsched')),
            r('katalog', '#/train/catalog'),
            r('trening_blad', f"#/train/edit/{ids['w']}", ('fill', 'input.tin.n', ''), act('trsave'))]
    return out


async def make(dest, app):
    from playwright.async_api import async_playwright
    os.makedirs(dest, exist_ok=True)
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '-d', app], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, PORT)
    U = f'http://localhost:{PORT}/'
    errs, skipped = [], []
    async with async_playwright() as p:
        b = await p.chromium.launch()

        async def page(size, state=None):
            ctx = await b.new_context(viewport={'width': size[0], 'height': size[1]}, service_workers='block', locale='pl-PL', timezone_id='Europe/Warsaw')
            await ctx.route('https://fonts.*/**', lambda route: route.abort())
            await ctx.clock.set_fixed_time(TIME)
            await ctx.add_init_script(RANDOM)
            q = await ctx.new_page(); q.on('pageerror', lambda e: errs.append(str(e)))
            await q.goto(U)
            if state is not None:
                await q.evaluate("(s)=>{ localStorage.clear(); const o=JSON.parse(s); Object.keys(o).forEach(k=>localStorage.setItem(k,o[k])); }", state)
                await q.reload()
            await q.wait_for_timeout(200)
            return ctx, q

        ctx, pg = await page(SHOT)
        await pg.goto(U + '#/settings'); await pg.wait_for_timeout(100)
        if await pg.locator(act('dpickpdf')).count() == 0: await pg.click(act('dsetgroup'))
        async with pg.expect_file_chooser() as fc: await pg.click(act('dpickpdf'))
        await (await fc.value).set_files(PDF); await pg.click(act('dimport')); await pg.wait_for_selector('.modal-wrap', timeout=60000)
        await pg.click(act('dfirstok')); await pg.wait_for_timeout(150)
        if await pg.locator(act('dsimok')).count(): await pg.click(act('dsimok')); await pg.wait_for_timeout(150)
        await pg.evaluate("Diet.activate(Diet.menus()[0].id, Core.addDays(Core.todayKey(),-3))")
        ids = await pg.evaluate(SEED)
        state = await pg.evaluate("JSON.stringify(Object.fromEntries(Object.keys(localStorage).map(k=>[k,localStorage[k]])))")
        mid = await pg.evaluate("Diet.menus()[0].id")
        await ctx.close()

        empty = [(f'pusty_{n}', u, []) for n, u in (('glowny', '#/'), ('dzis', '#/today'), ('dzien', '#/plan/day'), ('fin', '#/fin'), ('fin_wydatki', '#/fin/exp'),
                                                    ('rozliczenia', '#/settle'), ('nawyki', '#/habits'), ('cele', '#/goals'), ('trening', '#/train'), ('dieta', '#/diet'), ('podsumowanie', '#/summary'))]
        for tag, size in (('390', SHOT), ('360', SMALL)):
            styles = {}
            for st, lst in ((state, screens(ids, mid)), ('{}', empty)):
                for name, url, clicks in lst:
                    ctx, q = await page(size, st)          # każdy ekran od świeżego stanu
                    await q.goto(U + url); await q.wait_for_timeout(200)
                    for sel in clicks:
                        if isinstance(sel, tuple):
                            await q.locator(sel[1]).first.fill(sel[2]); await q.wait_for_timeout(100); continue
                        if await q.locator(sel).count() == 0:
                            skipped.append(f'{name}: {sel}'); continue
                        await q.locator(sel).first.click(); await q.wait_for_timeout(150)
                    await q.add_style_tag(content=NOANIM)
                    await q.evaluate("()=>document.activeElement && document.activeElement.blur()")
                    await q.wait_for_timeout(150)
                    for suffix in ('', '_dol'):
                        if suffix and not await q.evaluate(BOTTOM): break
                        await q.wait_for_timeout(50)
                        styles[name + suffix] = await q.evaluate(STYLES)
                        if tag == '390': await q.screenshot(path=os.path.join(dest, name + suffix + '.png'))
                    await ctx.close()
            with gzip.open(os.path.join(dest, f'style{tag}.json.gz'), 'wt', encoding='utf-8') as f:
                json.dump(styles, f)
            print(f'{tag}: ekranów ze stylami {len(styles)}')
        await b.close()
    srv.kill()
    print('błędy JS:', errs[:3], '| pominięte kliknięcia:', sorted(set(skipped)))


def compare(a, b):
    from PIL import Image, ImageChops
    pa, pb = ({f for f in os.listdir(d) if f.endswith('.png')} for d in (a, b))
    bad = sorted(pa ^ pb)
    for f in bad: print('BRAK PARY', f)
    for f in sorted(pa & pb):
        x, y = Image.open(os.path.join(a, f)).convert('RGB'), Image.open(os.path.join(b, f)).convert('RGB')
        box = ImageChops.difference(x, y).getbbox() if x.size == y.size else (0, 0) + x.size
        if box: bad.append(f); print('RÓŻNY ZRZUT', f, box)
    print(f'zrzutów: {len(pa & pb)}, różnych lub bez pary: {len(bad)}')
    total = 0
    for tag in ('390', '360'):
        x, y = (json.load(gzip.open(os.path.join(d, f'style{tag}.json.gz'), 'rt', encoding='utf-8')) for d in (a, b))
        diff, n = [], 0
        for s in sorted(set(x) | set(y)):
            if s not in x or s not in y: diff.append(f'{s}: brak ekranu'); continue
            names, ex, ey = x[s]['names'], x[s]['els'], y[s]['els']
            n += len(ex)
            for k in sorted(set(ex) | set(ey)):
                if ex.get(k) == ey.get(k): continue
                if k not in ex or k not in ey: diff.append(f'{s}: inne drzewo {k[-80:]}'); continue
                diff.append(f'{s}: {k[-80:]} ' + ', '.join(f'{nm}: {u} → {v}' for nm, u, v in zip(names, ex[k], ey[k]) if u != v))
        for line in diff[:30]: print('RÓŻNY STYL', tag, line[:300])
        print(f'style {tag}: ekranów {len(x)}, elementów {n}, różnic {len(diff)}')
        total += len(diff)
    sys.exit(1 if bad or total else 0)


if sys.argv[1:2] == ['zrob']:
    if not os.path.exists(PDF):
        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mkmenu.py')], check=True)
    asyncio.run(make(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else ROOT))
elif sys.argv[1:2] == ['porownaj']:
    compare(sys.argv[2], sys.argv[3])
else:
    sys.exit('Użycie: zrzuty.py zrob <folder> [<folder aplikacji>] | porownaj <przed> <po>')
