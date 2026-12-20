from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8961','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8961)
U='http://localhost:8961/'; SH=shots('56')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(300)
        await pg.screenshot(path=SH+'01-home.png')
        await pg.evaluate("""()=>{ Diet.setWeight(Core.addDays(Core.todayKey(),-3),91.2); Habits.upsert({name:'Bez słodyczy',color:'#C8E26B',days:[],sync:false});
          Fin.setCushGoal && Fin.setCushGoal(5000,6); }""")
        await pg.click('a.module.goal'); await pg.wait_for_timeout(200); await pg.screenshot(path=SH+'02-empty.png')
        await pg.click('a.gadd'); await pg.wait_for_timeout(150)
        await pg.fill('#g-name','Zejść do 82 kg'); await pg.fill('#g-why','Lżej na treningach.'); await pg.click('[data-a=gfarea][data-v=Zdrowie]')
        await pg.click('[data-a=gfcol][data-v="#FF8F73"]'); await pg.select_option('#g-hab', index=1)
        await pg.screenshot(path=SH+'03-form.png')
        await pg.click('[data-a=gfsave]'); await pg.wait_for_timeout(200)
        await pg.click('[data-a=gmsnew]'); await pg.fill('#gm-name','90 kg'); await pg.click('[data-a=gmtype][data-v=link]'); await pg.wait_for_timeout(100)
        await pg.fill('#gm-from','92'); await pg.fill('#gm-to','90')
        await pg.screenshot(path=SH+'04-sheet-link.png')
        await pg.click('[data-a=gmssave]'); await pg.wait_for_timeout(150)
        await pg.click('[data-a=gmsnew]'); await pg.fill('#gm-name','Zapisać się na bieg')
        for st in ['Wybrać bieg','Opłacić start']:
            await pg.fill('#gm-step',st); await pg.click('[data-a=gstepadd]'); await pg.wait_for_timeout(50)
        await pg.screenshot(path=SH+'05-sheet-steps.png')
        await pg.click('[data-a=gmssave]'); await pg.wait_for_timeout(150)
        await pg.click('[data-a=gmsnew]'); await pg.fill('#gm-name','Wizyta u dietetyka'); await pg.click('[data-a=gmsdue]'); await pg.wait_for_timeout(100)
        await pg.click('[data-a=dptoday]'); await pg.wait_for_timeout(100); await pg.click('[data-a=gmssave]'); await pg.wait_for_timeout(150)
        await pg.click('[data-a=gmsopen]'); await pg.wait_for_timeout(100)
        await pg.screenshot(path=SH+'06-detail.png', full_page=True)
        await pg.goto(U+'#/goals'); await pg.wait_for_timeout(150); await pg.screenshot(path=SH+'07-list.png')
        await pg.goto(U+'#/plan/day'); await pg.wait_for_timeout(150)
        await pg.click('[data-s^="g|"]'); await pg.wait_for_timeout(100); await pg.screenshot(path=SH+'08-day.png')
        await pg.goto(U+'#/today'); await pg.wait_for_timeout(150); el=await pg.query_selector('.tdgoal'); await el.scroll_into_view_if_needed(); await pg.screenshot(path=SH+'09-today.png')
        await pg.goto(U+'#/summary'); await pg.wait_for_timeout(150); await pg.screenshot(path=SH+'10-summary.png')
        await pg.goto(U+'#/goals/progress'); await pg.wait_for_timeout(150); await pg.screenshot(path=SH+'11-progress.png')
        await pg.goto(U+'#/notif'); await pg.wait_for_timeout(150); await pg.click('[data-a=nttab][data-v=goal]'); await pg.wait_for_timeout(80); el=await pg.query_selector('.ntsw.teal'); await el.scroll_into_view_if_needed(); await pg.screenshot(path=SH+'12-notif.png')
        await pg.goto(U+'#/diet'); await pg.wait_for_timeout(150); await pg.screenshot(path=SH+'13-diet.png')
        await pg.goto(U+'#/settings'); await pg.wait_for_timeout(150); await pg.screenshot(path=SH+'14-settings.png')
        print('errs', errs)
        await b.close()
asyncio.run(main()); srv.kill()
