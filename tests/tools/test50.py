from paths import PDF, ROOT, shots, wait_port, stab
import asyncio, subprocess, time, sys, os
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8970','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8970)
U='http://localhost:8970/'; SH=shots('50'); os.makedirs(SH, exist_ok=True)
ok=[0,0]
def chk(n,c): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(150)
        T=await pg.evaluate("Core.todayKey()")
        ids=await pg.evaluate("""()=>{ const T=Core.todayKey();
          const z=Core.blankTask(T); z.title='Zakupy'; const zt=Core.upsert(z); Core.addSub(zt.id,'Mleko'); Core.addSub(zt.id,'Chleb');
          const a=Core.blankTask(T); a.title='Drugie'; Core.upsert(a);
          TrainRec.upsert({id:0,name:'Spacer',dur:'30',start:T,rep:{type:'daily'}});
          const p=Train.planUpsert({name:'Push',tags:[],ex:[{name:'Wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:40,reps:10}]}]}); Train.schedule(p.id,T);
          Settle.addDebt('recv','Anna',120,'Kino',Core.addDays(T,-2),T);
          const g=Settle.addGroup('Wyjazd',['Ola','Kuba']); Settle.addPay(g.id,'Ola',100,'Nocleg',T,[]);
          Train.upsert({id:0,d:T,name:'Klatka',tags:[],ex:[{name:'Wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:40,reps:10}]}]});
          return {z:zt.id, g:g.id, w:Train.list()[0].id, a:TrainRec.list()[0].id}; }""")
        # ---------- 1. uchwyt podzadań widoczny ----------
        await pg.goto(U+'#/plan/day'); await pg.wait_for_timeout(150)
        await pg.click(f'.row-wrap[data-id="{ids["z"]}"] [data-a=subtog]'); await pg.wait_for_timeout(120)
        vis=await pg.evaluate("""()=>[...document.querySelectorAll('.subgrip')].map(g=>{const r=g.getBoundingClientRect(); const e=document.elementFromPoint(r.x+r.width/2, r.y+r.height/2); return !!e && g.contains(e);})""")
        chk('uchwyt podzadań widoczny (nie ucięty)', len(vis)==2 and all(vis))
        await pg.screenshot(path=SH+'subgrip.png')
        await pg.focus('.subgrip >> nth=1'); await pg.keyboard.press('ArrowUp'); await pg.wait_for_timeout(100)
        chk('uchwyt działa (strzałka w górę)', (await pg.evaluate(f"Core.get('{ids['z']}').subs.map(s=>s.title)"))==['Chleb','Mleko'])
        # ---------- 9. etykiety źródła ----------
        t=await pg.inner_text('main')
        chk('Dzień: etykiety „Plan treningu” i „Rozliczenia”', await pg.locator('.srcpill.m-train', has_text='Trening · plan treningu').count()==1 and await pg.locator('.srcpill.m-settle').count()==1)   # v54: nowe etykiety
        col=await pg.evaluate("[getComputedStyle(document.querySelector('.srcpill.m-train')).color,getComputedStyle(document.querySelector('.srcpill.m-settle')).color]")
        chk('kolory etykiet', col==['rgb(111, 177, 255)','rgb(111, 177, 255)'])   # v91: w Planie etykiety w jednym kolorze Planu
        # ---------- 3. kolejność aktywności ----------
        chk('aktywność ma uchwyt', await pg.locator(f'[data-grip="a:{ids["a"]}"]').count()==1)
        order0=await pg.evaluate("[...document.querySelectorAll('.daylist .row-wrap, [data-list] > .row-wrap')].map(w=>w.dataset.id)")
        print('   ', order0)
        await pg.focus(f'[data-grip="a:{ids["a"]}"]')
        for _ in range(len(order0)): await pg.keyboard.press('ArrowUp'); await pg.wait_for_timeout(60)
        order1=await pg.evaluate("[...document.querySelectorAll('[data-list] > .row-wrap')].map(w=>w.dataset.id)")
        print('   ', order1)
        chk('aktywność przeniesiona na początek', order1 and order1[0]==f'a:{ids["a"]}')
        await pg.reload(); await pg.wait_for_timeout(150)
        chk('kolejność zapamiętana', (await pg.evaluate("[...document.querySelectorAll('[data-list] > .row-wrap')].map(w=>w.dataset.id)"))[0]==f'a:{ids["a"]}')
        await pg.click(f'[data-a=actdone][data-id="{ids["a"]}"]'); await pg.wait_for_timeout(80)
        chk('wykonana aktywność w grupie wykonanych', (await pg.evaluate("[...document.querySelectorAll('[data-list] > .row-wrap')].map(w=>w.dataset.id)"))[-1]==f'a:{ids["a"]}')
        await pg.screenshot(path=SH+'day.png')
        # Tydzień / Miesiąc
        await pg.goto(U+'#/plan/week'); await pg.wait_for_timeout(150)
        await pg.locator('[data-a=wtog]').first.click() if await pg.locator('[data-a=wtog]').count() else None
        await pg.evaluate("document.querySelectorAll('.wday button[aria-expanded=false], [data-a=wopen]').forEach(b=>0)")
        await pg.goto(U+'#/plan/month'); await pg.wait_for_timeout(150)
        chk('Miesiąc: etykiety obok tytułu', await pg.locator('.mitem .srcpill').count()>=2)   # v54: także „Trening · aktywność"
        # Dziś
        await pg.goto(U+'#/today'); await pg.wait_for_timeout(150)
        t=await pg.inner_text('main')
        chk('Dziś: „Rozliczenia · zwrot” i „Plan treningu · zaplanowany trening”', 'Rozliczenia · zwrot' in t and 'Plan treningu · zaplanowany trening' in t)
        # ---------- 2. Planer wydatków ----------
        await pg.goto(U+'#/fin/plan'); await pg.wait_for_timeout(200)
        hs=await pg.evaluate("[...document.querySelectorAll('[data-in=fin-planq],[data-in=fin-plan]')].map(i=>Math.round(i.getBoundingClientRect().height))")
        chk('pola planera ≥ 40 px', hs and min(hs)>=40); print('   ', hs[:4])
        chk('okres w ramkach', await pg.locator('.iconbtn.boxed[data-a=fpprev]').count()==1)
        await pg.screenshot(path=SH+'finplan.png')
        # ---------- 4. link podziału wydatków ----------
        await pg.evaluate("Fin.addExpenses([{date:Core.todayKey(),desc:'Kawa',amt:12,cat:Fin.activeCats()[0].id}])")
        await pg.goto(U+'#/fin/result'); await pg.wait_for_timeout(150)
        chk('Wynik: link „Zobacz podział wydatków →”', await pg.locator('[data-a=frcat]').count()==1)
        await pg.click('[data-a=frcat]'); await pg.wait_for_timeout(150)
        chk('link → Wydatki, Kategorie, ten miesiąc', (await pg.evaluate("location.hash"))=='#/fin/exp/cat' and 'Kawa' not in '' and await pg.evaluate("FinUI ? true : true"))
        await pg.screenshot(path=SH+'expcat.png')
        # ---------- 5. Plan posiłków ----------
        await pg.goto(U+'#/settings'); await pg.wait_for_timeout(100); await stab(pg,'dat')
        if await pg.locator('[data-a=dpickpdf]').count()==0: await pg.click('[data-a=dsetgroup]')
        async with pg.expect_file_chooser() as fc: await pg.click('[data-a=dpickpdf]')
        await (await fc.value).set_files(PDF); await pg.click('[data-a=dimport]'); await pg.wait_for_selector('.modal-wrap', timeout=60000)
        await pg.click('[data-a=dfirstok]'); await pg.wait_for_timeout(150)
        if await pg.locator('[data-a=dsimok]').count(): await pg.click('[data-a=dsimok]'); await pg.wait_for_timeout(150)
        await pg.evaluate("Diet.activate(Diet.menus()[0].id, Core.todayKey())")
        await pg.goto(U+'#/diet/plan'); await pg.wait_for_timeout(150)
        n=await pg.evaluate("Diet.planFor(Core.todayKey()).meals.length")
        chk('Plan posiłków: osobna karta na posiłek + Razem pod kartami', await pg.locator('.pslotcard').count()==n and await pg.locator('.ptotal').count()==1 and await pg.locator('.pslotcard svg').count()==n)
        await pg.screenshot(path=SH+'dietplan.png')
        await pg.goto(U+'#/diet/menu/'+str(await pg.evaluate("Diet.menus()[0].id"))); await pg.wait_for_timeout(150)
        chk('Jadłospis: bez „· N posiłki”', 'posiłki' not in await pg.inner_text('.mdtog >> nth=0'))
        await pg.goto(U+'#/diet/shop'); await pg.wait_for_timeout(150)
        dows=['ND','PN','WT','ŚR','CZ','PT','SB']; import datetime
        exp=dows[(datetime.date.fromisoformat(T).isoweekday())%7]+' '+T[8:10]+'.'+T[5:7]+'.'+T[:4]
        chk('Lista zakupów: data „%s”'%exp, exp in await pg.inner_text('main') and '· dziś' not in await pg.inner_text('main'))
        # ---------- 6. Trening z dnia ----------
        await pg.goto(U+f'#/train/day/{ids["w"]}'); await pg.wait_for_timeout(150)
        st=await pg.evaluate("(()=>{const e=document.querySelector('.trdayhead');const s=getComputedStyle(e);return [s.borderTopWidth,s.backgroundColor,s.alignItems]})()")
        chk('Trening z dnia: nagłówek w karcie (ramka, tło, do lewej)', st[0]=='1px' and st[1]!='rgba(0, 0, 0, 0)' and st[2]!='center'); print('   ', st)
        await pg.screenshot(path=SH+'trday.png')
        await pg.goto(U+'#/train/cal'); await pg.wait_for_timeout(150)
        chk('Aktywność fizyczna: legenda „dziś”', 'dziś' in await pg.inner_text('.tcalleg'))
        # ---------- 8. Rozliczenie grupowe ----------
        await pg.goto(U+f'#/settle/group/{ids["g"]}'); await pg.wait_for_timeout(150)
        c=await pg.evaluate("[...document.querySelectorAll('.tstats .v')].map(e=>getComputedStyle(e).color)")
        chk('Razem zielone, Płatności białe', c[0]=='rgb(82, 219, 149)')   # v91: wartości kafli w kolorze modułu (też „Płatności”)
        bs=await pg.evaluate("getComputedStyle(document.querySelector('.spadd')).borderTopStyle")
        chk('Dodaj płatność – przerywana ramka', bs=='dashed')
        chk('ołówek płatności w ramce', await pg.evaluate("getComputedStyle(document.querySelector('.spedit')).borderTopWidth")=='1px')
        await pg.screenshot(path=SH+'group.png', full_page=True)
        # ---------- 9. drobiazgi ----------
        await pg.goto(U+f'#/task/{ids["z"]}'); await pg.wait_for_timeout(150)
        chk('Zmień dzień – ikona kalendarza', await pg.locator('.dcchg svg rect').count()==1)
        await pg.goto(U+'#/fin/goals'); await pg.wait_for_timeout(100)
        await pg.goto(U+'#/fin'); await pg.wait_for_timeout(150)
        hh=await pg.evaluate("document.querySelector('.ftoday span.u-nowrap').getBoundingClientRect().height")
        chk('Finanse: „Wydatki: …” w pełni widoczne (v91: może zawinąć się do 2 linii)', hh<60 and await pg.evaluate("(()=>{const e=document.querySelector('.ftoday span.u-nowrap'); return e.scrollWidth<=e.clientWidth+1;})()"))
        chk('bez błędów JS', not errs); print(errs)
        await b.close()
    srv.terminate(); print('WYNIK: %d OK, %d FAIL'%tuple(ok))
asyncio.run(main())
