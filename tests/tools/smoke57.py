import asyncio, subprocess, time, sys, os
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8963','-d','/home/claude/mylive'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
U='http://localhost:8963/'; SH='/home/claude/tools/shots57/'; os.makedirs(SH,exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(300)
        await pg.evaluate("""()=>{const T=Core.todayKey();Fin.addItem('a','Konto osobiste',500);Fin.addItem('a','Oszczędności',3000);
          Fin.addExpenses([{date:T,desc:'Chleb',amt:12.5,cat:'food'}]); Fin.planSet(T.slice(0,7),'food',800);
          ['plan:Nowe zadanie','fin:Dodaj wydatek','diet:Waga','train:Nowy trening','goal:Postępy celów','habit:Nawyki – dziś'].forEach(k=>Shortcuts.add(k));
          Core.upsert ? 0:0; }""")
        await pg.goto(U+'#/'); await pg.wait_for_timeout(200); await pg.screenshot(path=SH+'home.png', full_page=True)
        for h in ['#/search','#/shortcuts','#/fin','#/fin/plan','#/fin/inv','#/diet','#/settings','#/goals/edit/new','#/habits/edit/new']:
            await pg.goto(U+h); await pg.wait_for_timeout(200); await pg.screenshot(path=SH+(h.replace('#/','').replace('/','_') or 'x')+'.png')
        await pg.goto(U+'#/fin/inv'); await pg.wait_for_timeout(100); await pg.click('[data-a=nbmore]'); await pg.wait_for_timeout(100); await pg.screenshot(path=SH+'more.png')
        await pg.goto(U+'#/search'); await pg.wait_for_timeout(100); await pg.click('[data-a=srtab][data-v=short]'); await pg.wait_for_timeout(100); await pg.screenshot(path=SH+'srshort.png')
        await pg.click('[data-a=scgo][data-k="fin:Dodaj wydatek"]'); await pg.wait_for_timeout(200)
        await pg.fill('#famt','4000'); await pg.select_option('#pf-fadd', label='Oszczędności · 3 000,00 zł'); await pg.wait_for_timeout(100)
        await pg.screenshot(path=SH+'addover.png', full_page=True)
        print('url',pg.url,'errs',errs)
        await b.close()
asyncio.run(main()); srv.terminate()
