from paths import PDF, ROOT, shots, wait_port, stab
import asyncio, subprocess, time, sys, os, datetime
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8949','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8949)
U='http://localhost:8949/'
SH=shots('47'); os.makedirs(SH, exist_ok=True)
ok=[0,0]
def chk(n,c): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(150)
        T=await pg.evaluate("Core.todayKey()"); dd=lambda k: k[8:10]+'.'+k[5:7]+'.'+k[:4]
        Td=datetime.date.fromisoformat(T); PM=(Td.replace(day=1)-datetime.timedelta(days=1))  # ostatni dzień poprzedniego miesiąca
        # jadłospis
        await pg.goto(U+'#/settings'); await pg.wait_for_timeout(100); await stab(pg,'dat')
        if await pg.locator('[data-a=dpickpdf]').count()==0: await pg.click('[data-a=dsetgroup]')
        async with pg.expect_file_chooser() as fc: await pg.click('[data-a=dpickpdf]')
        await (await fc.value).set_files(PDF); await pg.click('[data-a=dimport]'); await pg.wait_for_selector('.modal-wrap', timeout=60000)
        await pg.click('[data-a=dfirstok]'); await pg.wait_for_timeout(150)
        if await pg.locator('[data-a=dsimok]').count(): await pg.click('[data-a=dsimok]'); await pg.wait_for_timeout(150)
        await pg.evaluate(f"""()=>{{ const T=Core.todayKey(), P='{PM.isoformat()}';
          Diet.activate(Diet.menus()[0].id, Core.addDays(T,-60));
          for (let i=0;i<3;i++){{ const b=Core.blankTask(T); b.title='Zadanie '+(i+1); Core.upsert(b); }}
          Fin.addExpenses([{{date:T,desc:'Kawa',amt:20,cat:Fin.activeCats()[0].id}},{{date:P,desc:'Stare',amt:100,cat:Fin.activeCats()[0].id}}]);
          Fin.addIncome({{date:T,desc:'Pensja',amt:1000,cat:Fin.ICATS[0].id}});
          Diet.setWeight(P,90); Diet.setWeight(Core.addDays(P,-5),91);
          const s=Diet.planFor(P).meals.map(m=>m.slot); Diet.markMeal(P,s[0],'eaten'); Diet.markMeal(P,s[1],'eaten'); Diet.markMeal(P,s[2],'skipped');
          Train.upsert({{id:0,d:P,name:'Siłowy A',tags:[],ex:[{{name:'Wyciskanie',kind:'str',bw:false,sets:[{{n:3,kg:50,reps:10}}]}}],pol:{{kcal:400,hrAvg:120,hrMax:150,load:50,min:61.4,start:'18:00',pid:'s1',d:P,name:'Siła',auto:true}}}});
          Train.upsert({{id:0,d:T,name:'Bieg',tags:[],ex:[{{name:'Bieganie',kind:'car',min:30,iv:false,ivs:[],watts:null,km:5}}]}});
          TrainRec.upsert({{id:0,name:'Spacer',dur:'30',start:Core.addDays(P,-2),rep:{{type:'daily'}}}});
          Settle.addDebt('owe','Ania',50,'obiad',T,T);
        }}""")
        # ---------- Ekran główny ----------
        await pg.goto(U+'#/'); await pg.wait_for_timeout(150)
        chk('kafelki modułów 2 w rzędzie (v56: + Cele na całą szerokość)', await pg.locator('.modules.grid2 .module').count()==7 and await pg.evaluate("getComputedStyle(document.querySelector('.modules.grid2')).gridTemplateColumns.split(' ').length")==2)
        chk('kafelki z liczbą zamiast opisu (v57)', await pg.locator('.modules.grid2 .mval').count()==7)
        chk('karta „Podsumowanie miesiąca” pod „Dziś”', await pg.evaluate("(()=>{const a=[...document.querySelectorAll('a.tdcard, a.smcard')].map(x=>x.getAttribute('href'));return a.join()})()")=='#/today,#/summary')
        await pg.screenshot(path=SH+'home.png')
        # ---------- Podsumowanie ----------
        await pg.click('a.smcard'); await pg.wait_for_timeout(150)
        t=await pg.evaluate("document.querySelector('main').textContent"); await pg.screenshot(path=SH+'summary.png', full_page=True)   # v91: opisy pod wartością są ukryte w CSS, czytamy textContent
        MN=['Styczeń','Luty','Marzec','Kwiecień','Maj','Czerwiec','Lipiec','Sierpień','Wrzesień','Październik','Listopad','Grudzień']
        chk('tytuł i bieżący miesiąc, następny wyłączony', 'Podsumowanie miesiąca' in t and MN[Td.month-1]+' '+str(Td.year) in t and await pg.locator('[data-a=smnav][data-d="1"]').is_disabled())
        chk('wynik finansowy bieżący', '+980,00 zł' in t)
        chk('treningi bieżący: 1, ostatni dziś', '1 trening' in t and 'Ostatni: '+dd(T) in t)
        chk('waga bieżący: brak', 'Brak wpisów wagi w tym miesiącu' in t)
        chk('lupa i zębatka w nagłówku', await pg.locator('.topbar [data-a=srch]').count()==1)
        await pg.click('[data-a=smnav][data-d="-1"]'); await pg.wait_for_timeout(100)
        t=await pg.evaluate("document.querySelector('main').textContent")
        chk('poprzedni miesiąc: wynik −100', '−100,00 zł' in t)
        chk('poprzedni: waga −1,0 kg', '−1,0 kg' in t and 'Teraz 90,0 kg' in t)
        chk('poprzedni: posiłki 67%, zjedzone 2 · niezjedzone 1', '67%' in t and 'Zjedzone 2 · niezjedzone 1' in t)
        chk('poprzedni: aktywności – terminy (0%)', 'Wykonano 0 z 3 terminów' in t)
        chk('najwcześniejszy miesiąc – poprzedni wyłączony', await pg.locator('[data-a=smnav][data-d="-1"]').is_disabled())
        await pg.screenshot(path=SH+'summary-prev.png', full_page=True)
        await pg.click('[data-a=smfin]'); await pg.wait_for_timeout(150)
        chk('Wynik finansowy → ekran wyniku z tym miesiącem', (await pg.evaluate("location.hash"))=='#/fin/result' and MN[PM.month-1] in await pg.inner_text('main'))
        await pg.go_back(); await pg.wait_for_timeout(120)
        chk('wstecz – podsumowanie na tym samym miesiącu', MN[PM.month-1] in await pg.inner_text('.summon'))
        await pg.click('[data-a=smact]'); await pg.wait_for_timeout(120)
        chk('Statystyki aktywności → zakładka Statystyki', (await pg.evaluate("location.hash"))=='#/train/recur' and await pg.locator('[data-a=tctab][data-v=stats][aria-selected=true]').count()==1)
        await pg.goto(U+'#/'); await pg.wait_for_timeout(80); await pg.click('a.smcard'); await pg.wait_for_timeout(80)
        chk('z ekranu głównego – znów bieżący miesiąc', MN[Td.month-1] in await pg.inner_text('.summon'))
        # wyszukiwarka
        await pg.click('[data-a=srch]'); await pg.fill('#srchq','podsumowanie'); await pg.wait_for_timeout(60)
        chk('Podsumowanie w wyszukiwarce', 'Podsumowanie miesiąca' in await pg.inner_text('#srlist'))
        # ---------- Dziennik: trening siłowy z Polar ----------
        await pg.evaluate(f"()=>{{}}"); await pg.goto(U+'#/diet/journal'); await pg.wait_for_timeout(120)
        for _ in range(40):
            if dd(PM.isoformat()) in await pg.inner_text('main'): break
            await pg.click('[data-a=djnav][data-d="-1"]'); await pg.wait_for_timeout(40)
        t=await pg.inner_text('main')
        chk('Dziennik: wpis „Siłowy A · 61 min” z dopiskiem', 'Siłowy A · 61 min' in t and 'Z treningu siłowego (dane z Polar Flow dołączone do treningu)' in t)
        e=await pg.evaluate(f"Diet.dayActs('{PM.isoformat()}').filter(x=>x.str).length")
        chk('wpis bez edycji i usuwania', e==1 and await pg.locator('.jentry', has_text='Siłowy A').locator('[data-a=djactdel]').count()==0)
        chk('pierwszy wpis dziennika obejmuje dzień treningu', await pg.evaluate("Diet.firstJournalDay()")<=PM.isoformat())
        await pg.evaluate("()=>{ const w=Train.list().find(x=>x.name==='Siłowy A'); delete w.pol; Train.upsert(w); }")
        chk('odłączenie Polar usuwa wpis', await pg.evaluate(f"Diet.dayActs('{PM.isoformat()}').filter(x=>x.str).length")==0)
        # ---------- Dziś: odhaczanie ----------
        await pg.goto(U+'#/today'); await pg.wait_for_timeout(150)
        await pg.screenshot(path=SH+'today.png', full_page=True)
        t=await pg.inner_text('main')
        chk('brak wiersza „Bilans dnia”', 'Bilans dnia' not in t)
        chk('zadanie o zwrocie – zablokowane', await pg.locator('.tdchk.lock').count()==1 and 'potwierdź w planie dnia' in (await pg.locator('.tdchk.lock').get_attribute('aria-label')))
        await pg.locator('.tdchk.lock').click(force=True); await pg.wait_for_timeout(60)   # aria-disabled – Playwright nie klika bez force
        chk('zablokowane nie odhacza', await pg.locator('.tdchk.lock').get_attribute('aria-pressed')=='false')
        await pg.locator('[data-a=tdtask]', has_text='').nth(1).click() if False else None
        z1=pg.locator('.tdrowx', has_text='Zadanie 1').locator('[data-a=tdtask]')
        await z1.click(); await pg.wait_for_timeout(80)
        tid=await pg.evaluate("Core.all().find(t=>t.title==='Zadanie 1').id")
        chk('odhaczenie zadania zapisuje w Planie dnia', await pg.evaluate(f"Core.forDay(Core.todayKey()).find(x=>x.task.id==='{tid}').done")==True)
        chk('wykonane na końcu, licznik', 'Zrobione 1 z 4' in await pg.inner_text('main') and (await pg.locator('.tdsec').first.locator('.tdrowx').last.inner_text()).startswith('Zadanie 1'))
        await pg.locator('.tdrowx', has_text='Zadanie 1').locator('[data-a=tdtask]').click(); await pg.wait_for_timeout(60)
        chk('ponowne dotknięcie cofa', await pg.evaluate(f"Core.forDay(Core.todayKey()).find(x=>x.task.id==='{tid}').done")==False)
        meals=pg.locator('.tdmeal')
        n=await meals.count()
        await meals.nth(0).locator('[data-a=tdmeal][data-v=eaten]').click(); await pg.wait_for_timeout(60)
        await pg.locator('.tdmeal').nth(1).locator('[data-a=tdmeal][data-v=skipped]').click(); await pg.wait_for_timeout(60)
        st=await pg.evaluate("Object.values(Diet.jday(Core.todayKey()).meals).sort().join()")
        chk('posiłki: ✓ i ✕ zapisane w Dzienniku', st=='eaten,skipped')
        chk('licznik „Zjedzone 1 z n · pominięte 1”', f'Zjedzone 1 z {n} · pominięte 1' in await pg.inner_text('main'))
        await pg.locator('.tdmeal').nth(0).locator('[data-a=tdmeal][data-v=eaten]').click(); await pg.wait_for_timeout(60)
        chk('ponowne ✓ zdejmuje oznaczenie', await pg.evaluate("Object.values(Diet.jday(Core.todayKey()).meals).join()")=='skipped')
        await pg.screenshot(path=SH+'today2.png', full_page=True)
        await pg.locator('.tdmeal').nth(0).locator('[data-a=tdrec]').click(); await pg.wait_for_timeout(100)
        chk('nazwa posiłku otwiera Dziennik', (await pg.evaluate("location.hash")).startswith('#/diet/journal'))
        chk('bez błędów JS', not errs); print(errs)
        await b.close()
    srv.terminate(); print('WYNIK: %d OK, %d FAIL'%tuple(ok))
asyncio.run(main())
