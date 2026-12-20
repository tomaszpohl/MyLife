from paths import PDF, ROOT, shots, wait_port, stab
import asyncio, subprocess, time, sys, os, datetime, openpyxl
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8943','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8943)
U='http://localhost:8943/'; SH=shots('43'); os.makedirs(SH, exist_ok=True)
ok=[0,0]
def chk(n,c): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        ctx=await b.new_context(viewport={'width':390,'height':844}, accept_downloads=True)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(150)
        # ---- jadłospis z PDF (test zakładał wcześniej zaimportowany jadłospis) ----
        await pg.goto(U+'#/settings'); await pg.wait_for_timeout(100); await stab(pg,'dat')
        if await pg.locator('[data-a=dpickpdf]').count()==0: await pg.click('[data-a=dsetgroup]')
        async with pg.expect_file_chooser() as fc: await pg.click('[data-a=dpickpdf]')
        await (await fc.value).set_files(PDF); await pg.click('[data-a=dimport]'); await pg.wait_for_selector('.modal-wrap', timeout=60000)
        await pg.click('[data-a=dfirstok]'); await pg.wait_for_timeout(150)
        if await pg.locator('[data-a=dsimok]').count(): await pg.click('[data-a=dsimok]'); await pg.wait_for_timeout(150)
        await pg.goto(U); await pg.wait_for_timeout(100)
        # ---- dane ----
        await pg.evaluate("""()=>{ const T=Core.todayKey();
          for (let i=0;i<7;i++){ const b=Core.blankTask(T); b.title='Zadanie '+(i+1); if(i===0) b.time='08:00'; const t=Core.upsert(b); if(i===1) Core.toggleDone ? 0:0; }
          Diet.activate(Diet.menus()[0].id, Core.addDays(T,-10));
          const s=Diet.planFor(T).meals.map(m=>m.slot); Diet.markMeal(T,s[0],'eaten'); Diet.markMeal(T,s[1],'eaten');
          Diet.markMeal(Core.addDays(T,-1),s[0],'eaten');
          TrainRec.upsert({id:0,name:'Spacer',dur:'40',start:T,rep:{type:'daily'}});
          const S=(kg,reps)=>({name:'Wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:kg,reps:reps}]});
          Train.upsert({id:0,d:Core.addDays(T,-40),name:'Klatka A',tags:['siłowy'],ex:[S(50,10)]});
          Train.upsert({id:0,d:Core.addDays(T,-3),name:'Klatka B',tags:['siłowy'],ex:[S(55,8),{name:'Pompki',kind:'str',bw:true,sets:[{n:2,kg:0,reps:15}]}]});
          Train.upsert({id:0,d:T,name:'Bieganie',src:'polar',pid:'p1',pol:{kcal:420,hrAvg:140,hrMax:165,load:60,min:47},tags:['kondycja'],ex:[{name:'Bieganie',kind:'car',min:47,iv:false,ivs:[],watts:null,km:8.2}]});
          const c=Fin.activeCats()[0].id;
          Fin.addExpenses([{date:T,desc:'Kolacja',amt:118,cat:c},{date:T,desc:'Kawa',amt:12.5,cat:c},{date:Core.addDays(T,-50),desc:'Stare',amt:30,cat:c}]);
          Fin.addIncome({date:Core.addDays(T,-5),desc:'Pensja',amt:8000,cat:Fin.ICATS[0].id});
        }""")
        T=await pg.evaluate("Core.todayKey()"); d=lambda n:(datetime.date.fromisoformat(T)+datetime.timedelta(days=n))
        # ---- karta Dziś ----
        await pg.goto(U+'#/'); await pg.wait_for_timeout(150)
        chk('karta „Dziś” na ekranie głównym', await pg.locator('a.tdcard[href="#/today"]').count()==1)
        await pg.click('a.tdcard'); await pg.wait_for_timeout(150)
        t=await pg.inner_text('main'); await pg.screenshot(path=SH+'today.png', full_page=True)
        chk('ekran Dziś: 6 sekcji (v56: Cele, v72: Nawyki)', await pg.locator('.tdsec').count()==6)
        chk('zadania: maks. 5 + „Jeszcze 2 zadania”', 'Jeszcze 2 zadania w planie dnia' in t and 'Zrobione 0 z 7' in t)
        chk('posiłki: zjedzone 2', 'Zjedzone 2 z' in t)
        bal=await pg.evaluate("Diet.balance(Core.todayKey())")
        chk('bilans dnia: Polar 420 kcal, zjedzone 2 (Diet.balance)', bal['burn']==420 and bal['nEaten']==2)   # od v47 bez wiersza „Bilans dnia” na „Dziś”
        chk('aktywności: Spacer 40 min', 'Spacer' in t and '40 min' in t)
        chk('wydatki: suma 130,50', '130,50' in t)
        # przejścia z wierszy „Dziś” (od v47 odhaczanie i linki) – w test47
        # ---- Bilans w dzienniku ----
        await pg.goto(U+'#/diet/journal'); await pg.wait_for_timeout(150)
        t=await pg.inner_text('main'); await pg.screenshot(path=SH+'bal.png', full_page=True)
        chk('bilans dnia w dzienniku', 'Bilans' in t and 'Spalone' in t and '420' in t)
        await pg.click('[data-a=djbalweek]'); await pg.wait_for_timeout(100)
        n=await pg.locator('[data-a=djbalday]').count(); chk('ostatnie dni: 7 wierszy', n==7)
        await pg.locator('[data-a=djbalday]').nth(1).click(); await pg.wait_for_timeout(120)
        chk('wiersz dnia przechodzi do dnia', d(-1).strftime('%d.%m') in await pg.inner_text('main'))
        # ---- eksport Finanse ----
        await pg.goto(U+'#/settings'); await pg.wait_for_timeout(150); await stab(pg,'dat')
        await pg.click('[data-a=xltog][data-k=xf]'); await pg.wait_for_timeout(100)
        t=await pg.inner_text('main')
        chk('Finanse: zakres od pierwszego wpisu', 'Zakres: od '+d(-50).strftime('%d.%m.%Y')+' (pierwszy wpis)' in t)
        chk('Finanse: liczniki', '3 wiersze' in t and '1 wiersz' in t)
        await pg.screenshot(path=SH+'xf.png', full_page=True)
        async with pg.expect_download() as dl: await pg.click('[data-a=xlexport][data-k=xf]')
        f=await dl.value; path=SH+f.suggested_filename; await f.save_as(path)
        chk('nazwa pliku finanse', f.suggested_filename=='finanse-%s_%s.xlsx'%(d(-50).isoformat(),T))
        wb=openpyxl.load_workbook(path); chk('arkusze finansów', wb.sheetnames==['Wydatki','Przychody','Majątek','Inwestycje','Planer wydatków'])   # v71 (N23)
        ws=wb['Wydatki']; chk('kwoty jako liczby', ws.max_row==4 and isinstance(ws['D2'].value,(int,float)))
        await pg.wait_for_timeout(100); t=await pg.inner_text('main')
        chk('komunikat finanse', 'Zapisano plik finanse-' in t and 'Wydatki: 3, Przychody: 1' in t)
        # wybrany miesiąc
        await pg.click('[data-a=xlmode][data-k=xf][data-v=month]'); await pg.wait_for_timeout(80)
        chk('miesiąc: następny wyłączony (bieżący)', await pg.locator('[data-a=xlmon][data-k=xf][data-d="1"]').is_disabled())
        # odznacz wszystkie
        for s in ['exp','inc','wh','inv','plan']: await pg.click('[data-a=xlsheet][data-k=xf][data-s=%s]'%s); await pg.wait_for_timeout(50)
        t=await pg.inner_text('main')
        chk('brak arkuszy: komunikat + przycisk wyłączony', 'Zaznacz co najmniej jeden arkusz' in t and await pg.locator('[data-a=xlexport][data-k=xf]').is_disabled())
        # ---- eksport Trening ----
        await pg.click('[data-a=xltog][data-k=xt]'); await pg.wait_for_timeout(100)
        async with pg.expect_download() as dl: await pg.click('[data-a=xlexport][data-k=xt]')
        f=await dl.value; path=SH+f.suggested_filename; await f.save_as(path)
        wb=openpyxl.load_workbook(path); chk('arkusze treningu', wb.sheetnames==['Treningi','Postępy'])
        ws=wb['Treningi']; rows=[[c.value for c in r] for r in ws.iter_rows()]
        chk('treningi od najstarszego + Polar', ws.max_row==4 and rows[3][4]==420 and rows[1][1]=='Klatka A')
        pr=[[c.value for c in r] for r in wb['Postępy'].iter_rows()]
        chk('postępy: 3 wiersze, maks. ciężar', len(pr)==4 and pr[1][0]=='Pompki' and pr[1][4]=='' and sorted(r[4] for r in pr[2:])==[50,55])
        await pg.wait_for_timeout(100); t=await pg.inner_text('main')
        chk('komunikat trening', 'Zapisano plik trening-' in t and 'Treningi: 3, Postępy: 3' in t)
        await pg.screenshot(path=SH+'xt.png', full_page=True)
        chk('bez błędów JS', not errs); print(errs)
        await b.close()
    srv.terminate(); print('WYNIK: %d OK, %d FAIL'%tuple(ok))
asyncio.run(main())
