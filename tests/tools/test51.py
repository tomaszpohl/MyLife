import asyncio, subprocess, time, sys, os, datetime, openpyxl
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8971','-d','/home/claude/mylive'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
U='http://localhost:8971/'; SH='/home/claude/tools/shots51/'; os.makedirs(SH, exist_ok=True)
PDF='/home/claude/pdfs/named/Tomasz_Pohl_jadłospis_2_modyfikacja_06.07.2026.pdf'
ok=[0,0]
def chk(n,c): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={'width':390,'height':844}, accept_downloads=True)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(150)
        T=await pg.evaluate("Core.todayKey()"); D=lambda n:(datetime.date.fromisoformat(T)+datetime.timedelta(days=n)).isoformat(); dmy=lambda k:k[8:10]+'.'+k[5:7]+'.'+k[:4]
        await pg.evaluate("""()=>{ const T=Core.todayKey(), A=(n)=>Core.addDays(T,n);
          const S=(sets)=>({name:'Wyciskanie',kind:'str',bw:false,sets});
          Train.upsert({id:0,d:A(-20),name:'A',tags:['siłowy'],pol:{kcal:400,hrAvg:120,hrMax:150,load:77,min:50,pid:'q1',d:A(-20),start:'10:00',name:'S',auto:true},ex:[S([{n:3,kg:60,reps:5}]),{name:'Pompki',kind:'str',bw:true,sets:[{n:2,kg:0,reps:20}]},{name:'Rower',kind:'car',min:20,iv:false,ivs:[],watts:200,km:null}]});
          Train.upsert({id:0,d:A(-10),name:'B',tags:['siłowy'],pol:{kcal:500,hrAvg:125,hrMax:155,load:80,min:55,pid:'q2',d:A(-10),start:'10:00',name:'S',auto:true},ex:[S([{n:3,kg:50,reps:10}]),{name:'Pompki',kind:'str',bw:true,sets:[{n:2,kg:0,reps:15}]},{name:'Rower',kind:'car',min:30,iv:false,ivs:[],watts:150,km:null}]});
          Train.upsert({id:0,d:A(-3),name:'C',tags:['siłowy'],pol:{kcal:450,hrAvg:118,hrMax:150,load:70,min:52,pid:'q3',d:A(-3),start:'10:00',name:'S',auto:true},ex:[S([{n:3,kg:55,reps:8}])]});
          Train.planUpsert({name:'P',tags:[],ex:[{name:'Wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:50,reps:8}]}]});
        }""")
        # ---------- 1–2. Postępy wg kategorii ----------
        await pg.goto(U+'#/train/progress'); await pg.wait_for_timeout(150)
        if await pg.locator('[data-a=trpv][data-v=tag], [data-a=trpview][data-v=tag]').count():
            await pg.locator('[data-a=trpv][data-v=tag], [data-a=trpview][data-v=tag]').first.click(); await pg.wait_for_timeout(120)
        else:
            btn=pg.locator('button', has_text='Wg kategorii'); await btn.first.click(); await pg.wait_for_timeout(120)
        tl=await pg.evaluate("[...document.querySelectorAll('.tstats.teq .l')].map(e=>e.textContent)")
        chk('kafelki: TRENINGI · OSTATNI · ZMIANA', tl==['Treningi','Ostatni','Zmiana'])   # v57: zwykłe litery
        vals=await pg.evaluate("[...document.querySelectorAll('.tstats.teq .v')].map(e=>e.textContent)")
        print('   ', vals)
        hs=await pg.evaluate("[...document.querySelectorAll('.tstats.teq > div')].map(e=>Math.round(e.getBoundingClientRect().height))")
        chk('równa wysokość ≥ 64 px', len(set(hs))==1 and hs[0]>=64)
        # suma ciężaru: A=900+? C=3*55*8=1320, B=3*50*10=1500 → zmiana = 1320-1500 = -180
        chk('ZMIANA = ostatni − poprzedni (−180 kg)', vals[2].replace(' ',' ')=='−180 kg', )
        for tm,exp in [('kcal','−50 kcal'),('hr','−7 bpm')]:
            await pg.click(f'[data-a=trtm][data-v={tm}]'); await pg.wait_for_timeout(100)
            v=await pg.evaluate("[...document.querySelectorAll('.tstats.teq .v')].map(e=>e.textContent)"); l=await pg.evaluate("[...document.querySelectorAll('.tstats.teq .l')].map(e=>e.textContent)")
            chk(f'{tm}: etykieta OSTATNI, zmiana {exp}', l[1]=='Ostatni' and v[2].replace(' ',' ')==exp)
        await pg.screenshot(path=SH+'progress-tag.png')
        # ---------- 3. OD POPRZEDNIEGO ----------
        btn=pg.locator('button', has_text='Ćwiczenie'); await btn.first.click(); await pg.wait_for_timeout(120)
        t=await pg.inner_text('main')
        chk('Ćwiczenie: OD POPRZEDNIEGO (+5 kg)', 'Od poprzedniego' in t and 'Od pierwszego' not in t and '+5' in t)
        # ---------- 4. bez obciążenia ----------
        wid=await pg.evaluate("Train.list().find(w=>w.name==='C').id")
        await pg.goto(U+f'#/train/day/{wid}'); await pg.wait_for_timeout(150)
        chk('Trening z dnia: bez obciążenia', 'bciążeni' not in await pg.inner_text('main'))
        await pg.goto(U+f'#/train/edit/{wid}'); await pg.wait_for_timeout(150)
        chk('formularz: bez obciążenia', 'bciążeni' not in await pg.inner_text('main'))
        await pg.goto(U+'#/settings'); await pg.wait_for_timeout(150)
        await pg.click('[data-a=xltog][data-k=xt]'); await pg.wait_for_timeout(100)
        async with pg.expect_download() as dl: await pg.click('[data-a=xlexport][data-k=xt]')
        f=await dl.value; path=SH+f.suggested_filename; await f.save_as(path)
        hdr=[c.value for c in openpyxl.load_workbook(path)['Treningi'][1]]
        chk('eksport: bez kolumny obciążenia', 'Obciążenie Polar' not in hdr and hdr[-1]=='Ćwiczenia' and hdr[4]=='kcal Polar')
        chk('Ustawienia: bez „obciążenie”', 'bciążeni' not in await pg.inner_text('main'))
        # ---------- 5. najwyższy wynik ----------
        await pg.goto(U+'#/train/edit/new'); await pg.wait_for_timeout(150)
        await pg.locator('#ex-0-name').press_sequentially('wyciskanie'); await pg.wait_for_timeout(100)
        t=await pg.inner_text('[data-last="0"]'); print('   ', repr(t))
        chk('siłowe: ostatnie + NAJWYŻSZY WYNIK (60 kg, data)', ('Ostatnie wyniki · '+dmy(D(-3))) in t and ('Najwyższy wynik · '+dmy(D(-20))) in t and '3 serie · 5 powt. · 60 kg' in t)
        await pg.click('[data-a=trexadd]'); await pg.locator('#ex-1-name').press_sequentially('Pompki'); await pg.wait_for_timeout(100)
        t=await pg.inner_text('[data-last="1"]')
        chk('ciężar własny: najwięcej powtórzeń (20)', ('Najwyższy wynik · '+dmy(D(-20))) in t and '2 serie · 20 powt. · ciężar własny' in t)
        await pg.click('[data-a=trexadd]'); await pg.locator('#ex-2-name').press_sequentially('Rower'); await pg.wait_for_timeout(100)
        t=await pg.inner_text('[data-last="2"]')
        chk('kondycyjne: największa moc (200 W)', '30 min · Średnia moc: 150 W' in t and ('Najwyższy wynik · '+dmy(D(-20))) in t and '20 min · Średnia moc: 200 W' in t)
        col=await pg.evaluate("getComputedStyle(document.querySelector('.tlast .h.best')).color")
        chk('zielona etykieta', col=='rgb(123, 224, 160)')
        await pg.screenshot(path=SH+'best.png', full_page=True)
        pid=await pg.evaluate("Train.plans()[0].id")
        await pg.goto(U+f'#/train/plan/{pid}'); await pg.wait_for_timeout(150)
        t=await pg.inner_text('[data-last="0"]')
        chk('formularz planu: ostatnie i najwyższy wynik', 'Ostatnie wyniki' in t and 'Najwyższy wynik' in t)
        await pg.click('[data-a=navback]'); await pg.wait_for_timeout(100)
        # ---------- 6. Dziś → przepis ----------
        await pg.goto(U+'#/settings'); await pg.wait_for_timeout(100)
        if await pg.locator('[data-a=dpickpdf]').count()==0: await pg.click('[data-a=dsetgroup]')
        async with pg.expect_file_chooser() as fc: await pg.click('[data-a=dpickpdf]')
        await (await fc.value).set_files(PDF); await pg.click('[data-a=dimport]'); await pg.wait_for_selector('.modal-wrap', timeout=60000)
        await pg.click('[data-a=dfirstok]'); await pg.wait_for_timeout(150)
        if await pg.locator('[data-a=dsimok]').count(): await pg.click('[data-a=dsimok]'); await pg.wait_for_timeout(150)
        await pg.evaluate("Diet.activate(Diet.menus()[0].id, Core.todayKey())")
        await pg.goto(U+'#/'); await pg.wait_for_timeout(100); await pg.click('a.tdcard'); await pg.wait_for_timeout(150)
        m2=await pg.evaluate("Diet.planFor(Core.todayKey()).meals[1]")
        lab=await pg.locator('.tdmeal .tdlink').nth(1).get_attribute('aria-label')
        chk('opis czytnika „Pokaż przepis: …”', lab=='Pokaż przepis: %s, %s'%(m2['slot'],m2['dish']['name']))
        await pg.locator('.tdmeal .tdlink').nth(1).click(); await pg.wait_for_timeout(200)
        chk('dotknięcie posiłku → przepis w Dzienniku', (await pg.evaluate("location.hash"))=='#/diet/journal' and await pg.locator('.overlay[role=dialog]').count()==1 and m2['dish']['name'] in await pg.inner_text('.overlay'))
        await pg.screenshot(path=SH+'recipe.png')
        await pg.click('.overlay [data-a=djrecclose] >> nth=0'); await pg.wait_for_timeout(120)
        chk('Wróć z przepisu → Dziennik', (await pg.evaluate("location.hash"))=='#/diet/journal' and await pg.locator('.overlay').count()==0)
        await pg.click('[data-a=navback]'); await pg.wait_for_timeout(150)
        chk('Wróć z Dziennika → Dziś', (await pg.evaluate("location.hash"))=='#/today')
        await pg.locator('.tdmeal [data-a=tdmeal][data-v=eaten]').nth(2).click(); await pg.wait_for_timeout(80)
        chk('przyciski ✓/✕ bez zmian', (await pg.evaluate("location.hash"))=='#/today')
        await pg.click('[data-a=navhome]'); await pg.wait_for_timeout(300)
        await pg.click('a.module[href="#/diet"]'); await pg.wait_for_timeout(150); await pg.goto(U+'#/diet/journal'); await pg.wait_for_timeout(150)
        chk('zwykłe wejście do Dziennika – bez przepisu', await pg.locator('.overlay').count()==0)
        # ---------- 7. ikony nagłówka ----------
        async def edges(route):
            await pg.goto(U+route); await pg.wait_for_timeout(150)
            return await pg.evaluate("""(()=>{const g=document.querySelector('main .hdrbtns'); if(!g) return null; const b=[...g.children].map(e=>e.getBoundingClientRect()); return [Math.round(innerWidth-b[b.length-1].right), Math.round(b[1].left-b[0].right), Math.round(b[0].top)]})()""")
        res={r:await edges(r) for r in ['#/','#/train','#/train/plan','#/train/history','#/fin','#/diet/journal','#/plan/day','#/today']}
        print('   ', res)
        chk('koło zębate 8 px od prawej, odstęp 4 px – wszędzie', all(v and v[0]==8 and v[1]==4 for v in res.values()))
        chk('ekran główny: ikony na tej samej wysokości co w innych nagłówkach', res['#/'][2]==res['#/train'][2])
        chk('bez błędów JS', not errs); print(errs)
        await b.close()
    srv.terminate(); print('WYNIK: %d OK, %d FAIL'%tuple(ok))
asyncio.run(main())
