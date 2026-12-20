# v76 (Platforma D1, Dieta D3; claude/spec/platforma.md i dieta.md). Wczytanie kopii z kilku modułów jest atomowe:
#   błąd w którymkolwiek wybranym module (albo uszkodzony plik) nie zmienia żadnego modułu, komunikat „Nic nie wczytano…”
#   z przyczyną; poprawna kopia zastępuje moduły jak dotąd. Kafel Diety na ekranie głównym nie liczy kcal z Polar jako zjedzonych.
#   Dane zmyślone; test nie zależy od dnia tygodnia ani od daty (dzień danych = dzień uruchomienia, bez reguł zależnych od dnia).
from paths import ROOT, wait_port, stab
import asyncio, subprocess, time, sys, json
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8990','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8990)
U='http://localhost:8990/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if (x!='' and not c) else '')

KEYS = ['mylive.v1','mylife.diet.v1','mylife.fin.v1','mylife.train.v1','mylife.settle.v1','mylife.habits.v1','mylife.goals.v1','mylife.shortcuts.v1']

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        c=await b.new_context(viewport={'width':390,'height':844}, service_workers='block')
        pg=await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        ev=pg.evaluate; w=lambda ms=200: pg.wait_for_timeout(ms)
        await pg.goto(U); await ev("localStorage.clear()"); await pg.reload(); await w(300)
        # Stan wyjściowy: zadanie, nawyk, wydatek
        await ev("""()=>{ const t=Core.blankTask(Core.todayKey()); t.title='Zadanie przed kopią'; Core.upsert(t);
          Habits.upsert({name:'Nawyk przed kopią', days:[], color:'#C8E26B', sync:false});
          Fin.addExpenses([{date:Core.todayKey(), amt:12.5, cat:Fin.CATS[0].id, desc:'Wydatek przed kopią'}]); }""")
        snap=lambda: ev("(ks)=>ks.map(k=>localStorage.getItem(k))", KEYS)
        before=await snap()
        chk('stan wyjściowy zapisany', before[0] and 'Zadanie przed kopią' in before[0] and before[5] and 'Nawyk przed kopią' in before[5], before[0][:60] if before[0] else '')

        async def load(payload):
            await pg.goto(U+'#/settings'); await w(300); await stab(pg,'dat')
            await pg.set_input_files('#importFile', files=[{'name':'kopia.json','mimeType':'application/json','buffer':payload.encode('utf-8')}])
            await w(500)
            return await pg.inner_text('#app')

        newTasks = {'version':3,'tasks':[{'id':'zz1','title':'Zadanie z kopii','date':'2030-01-07','time':'','repeat':{'type':'none'},'done':{},'skip':[],'subs':[],'subDone':{},'created':1,'updated':1}],'order':{}}
        newHab = {'version':1,'next':5,'list':[{'id':4,'name':'Nawyk z kopii','color':'#C8E26B','days':[],'from':'2030-01-01','sync':False}],'log':{},'qty':{}}
        # 1. Zadania i Nawyki poprawne, Finanse błędne (Zadania są w kolejności przed Finansami, Nawyki po nich)
        bad = json.dumps({'app':'MyLife','version':2,'exported':'x','modules':{'tasks':newTasks,'fin':{'exp':'zle'},'habits':newHab}})
        txt = await load(bad)
        chk('błąd modułu: komunikat „Nic nie wczytano” z przyczyną', 'Nic nie wczytano, dane w aplikacji bez zmian. Przyczyna: Finanse – plik nie zawiera danych finansów.' in txt, txt[-300:])
        chk('błąd modułu: żaden moduł się nie zmienił (także Zadania przed Finansami)', await snap()==before)
        # 2. Uszkodzony plik
        txt = await load('{"app":"MyLife", "modules": {')
        chk('uszkodzony plik: komunikat po polsku', 'Nic nie wczytano, dane w aplikacji bez zmian. Przyczyna: plik jest uszkodzony albo to nie jest kopia MyLife.' in txt, txt[-300:])
        chk('uszkodzony plik: dane bez zmian', await snap()==before)
        # 3. Plik bez modułów
        txt = await load(json.dumps({'app':'MyLife','modules':{}}))
        chk('plik bez modułów: przyczyna „to nie jest kopia MyLife.”', 'Przyczyna: to nie jest kopia MyLife.' in txt, txt[-300:])
        chk('plik bez modułów: dane bez zmian', await snap()==before)
        # 4. Błąd w ostatnim module (Rozliczenia bez struktury) przy poprawnych Zadaniach
        txt = await load(json.dumps({'app':'MyLife','version':2,'modules':{'tasks':newTasks,'settle':{'debts':None}}}))
        chk('błąd Rozliczeń: komunikat z nazwą modułu', 'Przyczyna: Rozliczenia – plik nie zawiera rozliczeń.' in txt, txt[-300:])
        chk('błąd Rozliczeń: dane bez zmian', await snap()==before)
        # 5. Poprawna kopia: wybrane moduły zastąpione, reszta bez zmian
        good = json.dumps({'app':'MyLife','version':2,'modules':{'tasks':newTasks,'habits':newHab}})
        txt = await load(good)
        after = await snap()
        chk('poprawna kopia: komunikat „Wczytano kopię”', 'Wczytano kopię' in txt and 'Nic nie wczytano' not in txt, txt[-300:])
        chk('poprawna kopia: Zadania i Nawyki zastąpione', 'Zadanie z kopii' in after[0] and 'Zadanie przed kopią' not in after[0] and 'Nawyk z kopii' in after[5])
        chk('poprawna kopia: Finanse bez zmian (brak w pliku)', after[2]==before[2])

        # D3: kafel Diety – Polar to spalone, nie zjedzone
        await ev("localStorage.clear()")
        await ev("""()=>{ const T=Core.todayKey();
          localStorage.setItem('mylife.train.v1', JSON.stringify({version:1,next:2,list:[{id:1,d:T,name:'Bieg',tags:[],ex:[],pol:{id:'p1',kcal:640}}],rec:{next:1,list:[]},tags:[],tagCol:{},pol:{seen:{},q:[],sq:{}},plans:{next:1,list:[]}}));
          localStorage.setItem('mylife.diet.v1', JSON.stringify({version:1,menus:[],acts:[],overrides:{},journal:{},weights:{},shopping:{},aliases:{},products:{next:1,list:[]}})); }""")
        await pg.goto(U+'#/'); await pg.reload(); await w(400)
        tile = lambda: pg.inner_text('a.module.diet .mval')
        t1 = await tile()
        chk('kafel Diety: sam trening Polar → „—” i „brak jadłospisu na dziś”', '—' in t1 and 'brak jadłospisu na dziś' in t1 and 'kcal' not in t1, t1)
        chk('Bilans dnia nadal liczy Polar jako spalone', await ev("Diet.balance(Core.todayKey()).burn")==640)
        await ev("""()=>{ const T=Core.todayKey(), d=JSON.parse(localStorage.getItem('mylife.diet.v1'));
          d.journal[T]={meals:{},devs:[],acts:[],prods:[{id:'x1',pid:1,name:'Jogurt',qty:1,unit:'szt',kcal:150}]}; localStorage.setItem('mylife.diet.v1', JSON.stringify(d)); }""")
        await pg.reload(); await w(400)
        t2 = await tile()
        chk('kafel Diety: wpis z produktu → „150 kcal” i „zjedzone dziś” (bez Polar)', '150 kcal' in t2 and 'zjedzone dziś' in t2, t2)
        chk('brak błędów JS', not errs, errs)
        await c.close(); await b.close()
try: asyncio.run(main())
except Exception:
    import traceback; traceback.print_exc(); chk('test przerwany wyjątkiem', False)
finally: srv.terminate()
print('WYNIK', ok); sys.exit(1 if ok[1] else 0)
