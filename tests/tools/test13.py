from paths import PDF, ROOT, shots, wait_port, stab
import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8781','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8781)
U='http://localhost:8781/'
SH=shots('13')
import os; os.makedirs(SH, exist_ok=True)
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=2, has_touch=True, locale='pl-PL', timezone_id='Europe/Warsaw')
        pg = await ctx.new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U+'#/plan/day'); await pg.wait_for_timeout(300)
        # --- Nowe zadanie z podzadaniami (cykliczne co tydzień) ---
        await pg.click('[data-a=new]'); await pg.wait_for_timeout(150)
        await pg.fill('#tytul', 'Zakupy spożywcze')
        await pg.click('[data-a=replist]'); await pg.click('[data-a=reppick][data-v=weekly]')
        chk('plus nieaktywny przy pustym polu', 'on' not in (await pg.get_attribute('#subaddbtn','class') or ''))
        await pg.fill('#subnew', 'Mleko i jajka'); chk('plus aktywny po wpisaniu', 'on' in (await pg.get_attribute('#subaddbtn','class') or ''))
        await pg.click('#subaddbtn')
        await pg.fill('#subnew', 'Chleb'); await pg.press('#subnew', 'Enter')
        await pg.fill('#subnew', 'Warzywa i owoce'); await pg.press('#subnew', 'Enter')
        chk('Enter dodaje, fokus zostaje w polu', await pg.evaluate("document.activeElement.id")=='subnew')
        chk('formularz: 3 podzadania', await pg.locator('.subcard .subrow').count()==3, await pg.inner_text('.subhead .cnt'))
        await pg.click('.subcard [data-a=fsubdel] >> nth=1')
        chk('usunięcie w formularzu', await pg.locator('.subcard .subrow').count()==2)
        await pg.fill('#subnew', 'Chleb i pieczywo'); await pg.press('#subnew', 'Enter')
        await pg.screenshot(path=SH+'1_new.png')
        await pg.click('[data-a=save]'); await pg.wait_for_timeout(200)
        t = await pg.evaluate("Core.all().find(t=>t.title==='Zakupy spożywcze')")
        chk('zapisane podzadania', [x['title'] for x in t['subs']]==['Mleko i jajka','Warzywa i owoce','Chleb i pieczywo'], [x['title'] for x in t['subs']])
        # --- Dzień ---
        chk('Dzień: licznik 0/3', (await pg.inner_text('.subtog')).strip().startswith('0/3'))
        await pg.click('.subtog'); await pg.wait_for_timeout(100)
        chk('rozwinięte: 3 wiersze', await pg.locator('.subpanel .subrow').count()==3)
        await pg.click('.subpanel [data-a=subdone] >> nth=0'); await pg.wait_for_timeout(100)
        chk('odhaczenie: 1/3', (await pg.inner_text('.subtog')).strip().startswith('1/3'))
        await pg.screenshot(path=SH+'2_day.png')
        # usuń podzadanie + cofnij
        await pg.click('.subpanel [data-a=subed] >> nth=2'); await pg.click('[data-a=subdel]'); await pg.wait_for_timeout(80)   # od v32 ołówek → kosz
        await pg.click('[data-a=subdlgmode][data-v=all]'); await pg.click('[data-a=subdlgok]'); await pg.wait_for_timeout(100)   # od v41 okno dla zadania cyklicznego
        chk('usunięcie z cyklu: 1/2 i „Cofnij usunięcie podzadania”', (await pg.inner_text('.subtog')).strip().startswith('1/2') and 'podzadania' in (await pg.get_attribute('[data-a=undo]','aria-label') or ''))
        await pg.click('[data-a=undo]'); await pg.wait_for_timeout(100)
        chk('Cofnij przywraca: 1/3', (await pg.inner_text('.subtog')).strip().startswith('1/3'))
        # auto-wykonanie
        await pg.click('.subpanel [data-a=subdone] >> nth=1'); await pg.click('.subpanel [data-a=subdone] >> nth=2'); await pg.wait_for_timeout(100)
        T = await pg.evaluate("Core.todayKey()")
        chk('wszystkie podzadania → zadanie wykonane', await pg.evaluate(f"!!Core.all().find(t=>t.title==='Zakupy spożywcze').done['{T}']") and await pg.locator('.row.done').count()==1)
        await pg.click('.subpanel [data-a=subdone] >> nth=0'); await pg.wait_for_timeout(100)
        chk('odznaczenie podzadania cofa wykonanie', not await pg.evaluate(f"!!Core.all().find(t=>t.title==='Zakupy spożywcze').done['{T}']"))
        # osobno dla każdego terminu
        nk = await pg.evaluate(f"Core.addDays('{T}',7)")
        chk('następny termin: 0 z 3 (osobno dla terminu)', await pg.evaluate(f"JSON.stringify(Core.subCount(Core.all().find(t=>t.title==='Zakupy spożywcze'),'{nk}'))")=='{"done":0,"total":3}')
        # reorder collapses
        await pg.evaluate("(()=>{const t=Core.blankTask(Core.todayKey()); t.title='Drugie zadanie'; Core.upsert(t);})()")
        await pg.goto(U+'#/plan/week'); await pg.goto(U+'#/plan/day'); await pg.wait_for_timeout(200)
        chk('rozwinięte przed przeciąganiem', await pg.locator('.subpanel').count()>=1)
        g = pg.locator('[data-grip]').first; bb = await g.bounding_box()
        await pg.mouse.move(bb['x']+10, bb['y']+10); await pg.mouse.down(); await pg.mouse.move(bb['x']+10, bb['y']+90, steps=5)
        chk('przeciąganie zadania zwija podzadania', await pg.locator('.subpanel').count()==0)
        await pg.mouse.up(); await pg.wait_for_timeout(200)
        chk('kolejność po przeciągnięciu', (await pg.evaluate("Core.forDay(Core.todayKey()).map(x=>x.task.title)"))[0]=='Drugie zadanie')
        # swipe on row still works (left = przełóż sheet)
        # --- Tydzień ---
        await pg.click('a[href="#/plan/week"]'); await pg.wait_for_timeout(150)
        await pg.click('[data-a=wtoggle] >> nth=0' if True else '')
        # find today's day toggle
        await pg.evaluate("1")
        tog = pg.locator('.week-list .subtog')
        if await tog.count()==0:
            await pg.click('[data-a=wall]')
        await pg.locator('.week-list .subtog').first.click(); await pg.wait_for_timeout(100)
        chk('Tydzień: podgląd 3 podzadań, 2 wykonane', await pg.locator('.subro > div').count()==3 and await pg.locator('.subro > div.done').count()==2, [await pg.locator('.subro > div').count(), await pg.locator('.subro > div.done').count()])
        await pg.screenshot(path=SH+'3_week.png')
        # --- Miesiąc ---
        await pg.click('a[href="#/plan/month"]'); await pg.wait_for_timeout(150)
        await pg.locator('.month-panel .subtog').first.click(); await pg.wait_for_timeout(100)
        chk('Miesiąc: podgląd 3 podzadań', await pg.locator('.month-panel .subro > div').count()==3)
        await pg.screenshot(path=SH+'4_month.png')
        # --- Edytuj zadanie ---
        await pg.click('a[href="#/plan/day"]'); await pg.wait_for_timeout(150)
        await pg.click('.row .body:has-text("Zakupy")'); await pg.wait_for_timeout(150)
        chk('Edytuj: „wykonane 2 z 3”', 'wykonane 2 z 3' in await pg.inner_text('.subhead .cnt'), await pg.inner_text('.subhead .cnt'))
        await pg.click('.subcard [data-a=fsubdone] >> nth=1'); await pg.wait_for_timeout(100)
        chk('Edytuj: odhaczenie zapisuje się od razu', await pg.evaluate(f"Core.subCount(Core.all().find(t=>t.title==='Zakupy spożywcze'),'{T}').done")!=2)
        await pg.fill('#subnew', 'Kawa'); await pg.press('#subnew', 'Enter'); await pg.wait_for_timeout(100)
        await pg.click('[data-a=saddok]'); await pg.wait_for_timeout(100)   # v64: w cyklu okno z zakresem
        chk('Edytuj: nowe podzadanie zapisane od razu', await pg.evaluate("Core.all().find(t=>t.title==='Zakupy spożywcze').subs.length")==4)
        await pg.screenshot(path=SH+'5_edit.png')
        await pg.click('[data-a=cancel]'); await pg.wait_for_timeout(150)
        chk('po ✕ zmiany zostają (4 podzadania)', await pg.evaluate("Core.all().find(t=>t.title==='Zakupy spożywcze').subs.length")==4)
        # przełożenie terminu cyklicznego kopiuje podzadania i postęp
        tid = await pg.evaluate("Core.all().find(t=>t.title==='Zakupy spożywcze').id")
        await pg.evaluate(f"Core.moveOccurrence('{tid}', Core.todayKey(), Core.addDays(Core.todayKey(),1))")
        mc=await pg.evaluate(f"(()=>{{const c=Core.all().find(t=>t.movedFrom&&t.movedFrom.id==='{tid}'); return c.subs.length+' subs, '+JSON.stringify(Core.subCount(c,Core.addDays(Core.todayKey(),1)))}})()")
        chk('przełożony termin: kopia 4 podzadań z postępem', mc.startswith('4 subs'), mc)
        # kopia zapasowa zawiera podzadania
        chk('kopia zawiera podzadania', 'subs' in (await pg.evaluate("Core.exportData()"))['tasks'][0])
        # --- Dieta: przepis z dziennika ---
        await pg.goto(U+'#/settings'); await pg.wait_for_timeout(200); await stab(pg,'dat')
        await pg.click('[data-a=dsetgroup]')
        async with pg.expect_file_chooser() as fc: await pg.click('[data-a=dpickpdf]')
        await (await fc.value).set_files(PDF); await pg.click('[data-a=dimport]'); await pg.wait_for_selector('.modal-wrap', timeout=60000); await pg.click('[data-a=dfirstok]'); await pg.wait_for_timeout(150)
        if await pg.locator('[data-a=dsimok]').count(): await pg.click('[data-a=dsimok]'); await pg.wait_for_timeout(150)   # od v14 okno „Podobne składniki”
        await pg.evaluate("Diet.activate(Diet.menus()[0].id, Core.todayKey())")
        await pg.goto(U+'#/diet/journal'); await pg.wait_for_timeout(200)
        await pg.click('[data-a=djmark] >> nth=0'); await pg.wait_for_timeout(100)
        await pg.screenshot(path=SH+'6_journal.png')
        await pg.click('[data-a=djrec] >> nth=1'); await pg.wait_for_timeout(150)
        exp = await pg.evaluate("Diet.planFor(Core.todayKey()).meals[1].dish.name")
        chk('Dziennik: przepis właściwego posiłku, „Wróć do dziennika”, bez „Zmień”', (await pg.inner_text('.overlay .dish-title'))==exp and 'Wróć do dziennika' in await pg.inner_text('.overlay .footbar') and await pg.locator('.overlay [data-a=dchange]').count()==0)
        await pg.screenshot(path=SH+'7_recipe.png')
        await pg.click('.overlay .footbar [data-a=djrecclose]'); await pg.wait_for_timeout(100)
        chk('„Wróć do dziennika” zamyka, oznaczenie zostaje', await pg.locator('.overlay').count()==0 and await pg.locator('.jbtn.eat.on').count()==1)
        await pg.click('[data-a=djrec] >> nth=0'); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(100)
        chk('Escape zamyka przepis', await pg.locator('.overlay').count()==0)
        chk('bez błędów JS', not errs, errs); await b.close()
    srv.terminate()
asyncio.run(main())
print('WYNIK', ok)
