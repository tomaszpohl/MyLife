from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys, os, datetime
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8950','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8950)
U='http://localhost:8950/'; SH=shots('49'); os.makedirs(SH, exist_ok=True)
ok=[0,0]
def chk(n,c): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(150)
        T=await pg.evaluate("Core.todayKey()"); D=lambda n:(datetime.date.fromisoformat(T)+datetime.timedelta(days=n)).isoformat(); dmy=lambda k:k[8:10]+'.'+k[5:7]+'.'+k[:4]
        await pg.evaluate("""()=>{ const T=Core.todayKey();
          Train.upsert({id:0,d:Core.addDays(T,-10),name:'Stary',tags:[],ex:[{name:'Wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:40,reps:10}]}]});
          Train.upsert({id:0,d:Core.addDays(T,-3),name:'Klatka',tags:[],ex:[
            {name:'Wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:42.5,reps:10},{n:2,kg:50,reps:6}]},
            {name:'Pompki',kind:'str',bw:true,sets:[{n:2,kg:0,reps:15}]},
            {name:'Rower',kind:'car',min:15,iv:false,ivs:[],watts:150,km:null},
            {name:'Bieg',kind:'car',min:20,iv:false,ivs:[],watts:null,km:4}]});
          Train.planUpsert({name:'Push',tags:[],ex:[{name:'wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:45,reps:8}]},{name:'Rower',kind:'car',min:10,iv:false,ivs:[],watts:null,km:null}]});
        }""")
        pid=await pg.evaluate("Train.plans()[0].id")
        # ---------- Zaplanuj trening ----------
        await pg.goto(U+'#/train/plan'); await pg.wait_for_timeout(150)
        chk('przycisk „Zaplanuj trening” na karcie', await pg.locator('[data-a=trsched]').count()==1)
        await pg.click('[data-a=trsched]'); await pg.wait_for_timeout(100)
        dlg=pg.locator('[role=dialog][aria-label="Zaplanuj trening"]'); t=await dlg.inner_text()
        chk('kalendarz: tytuł i nazwa planu', 'Zaplanuj trening' in t and 'Push' in t)
        y=D(-1)
        cellY=pg.locator(f'[data-a=dppick][data-k="{y}"]')
        chk('wczoraj niedostępne', (await cellY.count()==0) or await cellY.is_disabled())
        await pg.screenshot(path=SH+'sched-cal.png')
        k=D(2); c=pg.locator(f'[data-a=dppick][data-k="{k}"]')
        if await c.count()==0: await pg.click('[data-a=dpnav][data-d="1"]'); await pg.wait_for_timeout(60)
        await pg.click(f'[data-a=dppick][data-k="{k}"]'); await pg.wait_for_timeout(120)
        t=await pg.inner_text('main')
        chk('komunikat „Zaplanowano …” z linkiem', 'Zaplanowano „Push” na' in t and 'Zobacz w planie dnia' in t)
        tk=await pg.evaluate(f"Core.all().filter(t=>t.tplan==={pid})")
        chk('zadanie w planie dnia: tytuł, data, bez godziny', len(tk)==1 and tk[0]['title']=='Push' and tk[0]['date']==k and not tk[0].get('time'))
        await pg.screenshot(path=SH+'sched-msg.png')
        await pg.click('[data-a=trsched]'); await pg.wait_for_timeout(80)
        c=pg.locator(f'[data-a=dppick][data-k="{k}"]')
        if await c.count()==0: await pg.click('[data-a=dpnav][data-d="1"]'); await pg.wait_for_timeout(60)
        await pg.click(f'[data-a=dppick][data-k="{k}"]'); await pg.wait_for_timeout(100)
        chk('ten sam dzień – „jest już zaplanowany”, bez duplikatu', 'jest już zaplanowany na' in await pg.inner_text('main') and await pg.evaluate(f"Core.all().filter(t=>t.tplan==={pid}).length")==1)
        await pg.click('[data-a=trsched]'); await pg.wait_for_timeout(80); await pg.click('[data-a=dptoday]'); await pg.wait_for_timeout(100)
        chk('Dziś – drugi wpis', await pg.evaluate(f"Core.all().filter(t=>t.tplan==={pid}).length")==2)
        await pg.click('[data-a=trschedday]'); await pg.wait_for_timeout(120)
        chk('Zobacz w planie dnia → dzień wpisu', (await pg.evaluate("location.hash"))=='#/plan/day' and 'Push' in await pg.inner_text('main'))
        # wpis w planie dnia otwiera plan
        await pg.locator('[data-a=edit]', has_text='Push').first.click(); await pg.wait_for_timeout(120)
        chk('dotknięcie wpisu → formularz planu', (await pg.evaluate("location.hash"))==f'#/train/plan/{pid}' and await pg.input_value('#p-name')=='Push')
        await pg.fill('#p-name','Push X'); await pg.click('#trpsave'); await pg.wait_for_timeout(120)
        chk('zapis wraca do planu dnia', (await pg.evaluate("location.hash"))=='#/plan/day')
        chk('zmiana nazwy aktualizuje wpisy', await pg.evaluate(f"Core.all().filter(t=>t.tplan==={pid}).every(t=>t.title==='Push X')"))
        # Dziś
        await pg.goto(U+'#/today'); await pg.wait_for_timeout(150)
        t=await pg.inner_text('main')
        chk('Dziś: podpis „Plan treningu · zaplanowany trening”', 'Plan treningu · zaplanowany trening' in t)
        await pg.locator('.tdlink', has_text='Push X').click(); await pg.wait_for_timeout(120)
        chk('Dziś: wiersz otwiera plan treningu', (await pg.evaluate("location.hash"))==f'#/train/plan/{pid}')
        await pg.click('[data-a=navback]'); await pg.wait_for_timeout(100)
        await pg.locator('.tdchk[aria-label*="Push X"]').click(); await pg.wait_for_timeout(80)
        chk('odhaczanie jak zwykłe zadanie', await pg.evaluate(f"Core.forDay(Core.todayKey()).some(x=>x.task.tplan==={pid} && x.done)"))
        # ---------- ostatnie wyniki ----------
        await pg.goto(U+'#/train/plan'); await pg.wait_for_timeout(100); await pg.click('[data-a=trplanuse]'); await pg.wait_for_timeout(150)
        l0=await pg.inner_text('[data-last="0"]'); l1=await pg.inner_text('[data-last="1"]')
        print('   ', repr(l0), repr(l1))
        chk('siłowe: OSTATNIE WYNIKI z najnowszego treningu', ('Ostatnie wyniki · '+dmy(D(-3))) in l0 and '3 serie · 10 powt. · 42,5 kg' in l0 and '2 serie · 6 powt. · 50 kg' in l0)
        chk('kondycyjne: czas i moc', '15 min · Średnia moc: 150 W' in l1)
        await pg.screenshot(path=SH+'last.png', full_page=True)
        await pg.click('[data-a=trexadd]'); await pg.wait_for_timeout(80)
        chk('nowe ćwiczenie bez nazwy – brak ramki', await pg.locator('[data-last="2"]').is_hidden())
        await pg.locator('#ex-2-name').press_sequentially('pompki'); await pg.wait_for_timeout(80)
        chk('wpisanie nazwy (bez wielkości liter) – ciężar własny na żywo', '2 serie · 15 powt. · ciężar własny' in await pg.inner_text('[data-last="2"]'))
        await pg.fill('#ex-2-name','Bieg'); await pg.dispatch_event('#ex-2-name','input'); await pg.wait_for_timeout(80)
        chk('bez mocy: „Brak zapisanej średniej mocy”', '20 min · Brak zapisanej średniej mocy' in await pg.inner_text('[data-last="2"]'))
        await pg.fill('#ex-2-name','Nieznane'); await pg.dispatch_event('#ex-2-name','input'); await pg.wait_for_timeout(80)
        chk('nieznane ćwiczenie – ramka ukryta', await pg.locator('[data-last="2"]').is_hidden())
        # edycja starego treningu: tylko wcześniejsze, nie ten sam
        wid=await pg.evaluate("Train.list().find(w=>w.name==='Klatka').id")
        await pg.goto(U+f'#/train/edit/{wid}'); await pg.wait_for_timeout(150)
        chk('edycja: wynik z wcześniejszego treningu (bez siebie)', ('Ostatnie wyniki · '+dmy(D(-10))) in await pg.inner_text('[data-last="0"]') and await pg.locator('[data-last="1"]').is_hidden())
        # (od v51 formularz planu pokazuje ostatnie i najwyższy wynik – sprawdza test51)
        await pg.goto(U+f'#/train/plan/{pid}'); await pg.wait_for_timeout(120)
        # ---------- kolejność pól serii ----------
        order=await pg.evaluate("[...document.querySelectorAll('.tset')[0].querySelectorAll('input')].map(e=>e.dataset.in)")
        chk('kolejność pól: serie, powtórzenia, ciężar', order==['train-n','train-reps','train-kg'])
        hd=await pg.evaluate("document.querySelector('.tsethead').innerText.replace(/\\s+/g,' ').trim()")
        chk('nagłówki: SERIE POWT. CIĘŻAR (KG)', hd=='Serie Powt. Ciężar (kg)')   # v57: zwykłe litery
        await pg.fill('[data-in=train-kg][data-i="0"][data-j="0"]',''); await pg.click('#trpsave'); await pg.wait_for_timeout(80)
        chk('komunikat błędu w nowej kolejności', 'Serie 1–99, powtórzenia 1–999, ciężar 0–999 kg.' in await pg.inner_text('main'))
        await pg.screenshot(path=SH+'order.png', full_page=True)
        # ---------- usunięcie planu usuwa wpisy ----------
        await pg.fill('[data-in=train-kg][data-i="0"][data-j="0"]','45')
        await pg.click('[data-a=trdelask]'); await pg.click('[data-a=trpdelyes]'); await pg.wait_for_timeout(120)
        chk('usunięcie planu usuwa wpisy z planu dnia', await pg.evaluate(f"Core.all().filter(t=>t.tplan==={pid}).length")==0)
        chk('bez błędów JS', not errs); print(errs)
        await b.close()
    srv.terminate(); print('WYNIK: %d OK, %d FAIL'%tuple(ok))
asyncio.run(main())
