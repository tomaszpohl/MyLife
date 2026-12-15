# v74 (Planer dnia Z10; claude/spec/planer.md, punkt 9): „Cofnij” znika po wejściu w inny dzień każdą drogą
#   (dotknięcie dnia w Tygodniu = „openday”, dzień w Miesiącu = „mpick”, „Otwórz ten dzień”, strzałki tygodnia „shift”).
#   Dni wybierane względem dzisiejszej daty z tego, co widać na ekranie – test nie zależy od dnia tygodnia ani od daty.
from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9011','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9011)
U='http://localhost:9011/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.wait_for_timeout(200)
        ev=pg.evaluate; wait=lambda ms=150: pg.wait_for_timeout(ms)
        await ev("localStorage.clear()"); await pg.reload(); await wait(250)
        T=await ev("Core.todayKey()")
        async def view(v):
            await ev(f"location.hash='#/plan/{v}'"); await wait(250)
        async def select(k):
            await ev("(k)=>{ App.S.sel=k; App.S.monthCursor=k.slice(0,7); App.S.undo=null; App.render(); }", k); await wait()
        async def swipe_delete(tid):
            box=await pg.locator(f'.row-wrap[data-id="{tid}"] .body').bounding_box()
            x,y=box['x']+box['width']/2, box['y']+box['height']/2
            await pg.mouse.move(x,y); await pg.mouse.down(); await pg.mouse.move(x+160,y,steps=10); await pg.mouse.up(); await wait(350)
        async def arm():   # zadanie dziś, usunięte w widoku Dzień → aktywne „Cofnij”
            tid=await ev("(k)=>{ const d=Core.blankTask(k); d.title='Do usunięcia'; return Core.upsert(d).id; }", T)
            await view('day'); await select(T); await swipe_delete(tid)
            return await pg.locator('[data-a=undo]').count()==1 and await ev("!!App.S.undo")
        undo=lambda: ev("App.S.undo")
        other=lambda sel: ev("([s,t])=>{ const e=[...document.querySelectorAll(s)].find(x=>x.dataset.k!==t); return e?e.dataset.k:null; }", [sel, T])

        chk('wstęp: po usunięciu zadania „Cofnij” jest aktywne', await arm())

        # Tydzień: dotknięcie numeru dnia (openday)
        await view('week'); k=await other('[data-a=openday]')
        chk('Tydzień: jest inny dzień do otwarcia', k is not None and k!=T, k)
        await pg.locator(f'[data-a=openday][data-k="{k}"]').first.click(); await wait(250)
        chk('Tydzień → dzień: „Cofnij” zniknęło', await undo() is None and await pg.locator('[data-a=undo]').count()==0, await undo())

        # Miesiąc: dotknięcie dnia (mpick)
        chk('wstęp (2): „Cofnij” znów aktywne', await arm())
        await view('month'); k=await other('[data-a=mpick]')
        await pg.locator(f'[data-a=mpick][data-k="{k}"]').first.click(); await wait(200)
        chk('Miesiąc: dotknięcie dnia – „Cofnij” zniknęło', await undo() is None, await undo())

        # Miesiąc → „Otwórz ten dzień”
        chk('wstęp (3): „Cofnij” znów aktywne', await arm())
        await view('month'); k=await other('[data-a=mpick]')
        await ev("(k)=>{ App.S.undo={fn:()=>{},kind:'delete',text:''}; }", k)   # „Cofnij” z poprzedniego dnia nadal w stanie
        await pg.locator(f'[data-a=mpick][data-k="{k}"]').first.click(); await wait(150)
        await ev("App.S.undo={fn:()=>{},kind:'delete',text:''}")
        await pg.locator('[data-a=openday]').first.click(); await wait(250)
        chk('„Otwórz ten dzień”: „Cofnij” zniknęło', await undo() is None and await pg.locator('[data-a=undo]').count()==0, await undo())

        # Strzałki tygodnia (shift)
        chk('wstęp (4): „Cofnij” znów aktywne', await arm())
        await view('week')
        if await pg.locator('[data-a=shift]').count():
            await pg.locator('[data-a=shift]').first.click(); await wait(200)
            chk('Strzałka tygodnia: „Cofnij” zniknęło', await undo() is None, await undo())
        else: chk('Strzałki tygodnia istnieją w widoku Tydzień', False)

        # kontrola: samo odświeżenie w tym samym dniu nie zdejmuje „Cofnij”
        chk('wstęp (5): „Cofnij” znów aktywne', await arm())
        await ev("App.render()"); await wait()
        chk('kontrola: odświeżenie bez zmiany dnia zostawia „Cofnij”', await pg.locator('[data-a=undo]').count()==1)
        await pg.locator('[data-a=undo]').click(); await wait(250)
        chk('kontrola: „Cofnij” przywraca usunięte zadanie', await ev("Core.forDay(Core.todayKey()).some(x=>x.task.title==='Do usunięcia')"))

        chk('brak błędów JS', errs==[], errs)
        await b.close()
asyncio.run(main())
srv.terminate()
print(f'\n{ok[0]} OK, {ok[1]} FAIL')
