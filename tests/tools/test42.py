import asyncio, subprocess, time, sys, os
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8942','-d','/home/claude/mylive'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
U='http://localhost:8942/'; SH='/home/claude/tools/shots42/'; os.makedirs(SH, exist_ok=True)
Y4M='/tmp/claude-0/-home-claude/24052ccc-dfae-5bbc-a5aa-0829743f1060/scratchpad/cam/fake.y4m'
ok=[0,0]
def chk(n,c): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--use-file-for-fake-video-capture='+Y4M])
        ctx=await b.new_context(viewport={'width':390,'height':844}, permissions=['camera'])
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(150)
        await pg.goto(U+'#/diet/body'); await pg.wait_for_timeout(150)
        chk('przyciski: Zrób zdjęcie wydruku + Dodaj z galerii', await pg.locator('[data-a=bdcam]').count()==1 and await pg.locator('[data-a=bdphoto]').count()==1)
        await pg.click('[data-a=bdcam]'); await pg.wait_for_timeout(1500)
        chk('podgląd aparatu z ramką', await pg.locator('.bcam video').count()==1 and await pg.locator('.bcamframe i').count()==4)
        chk('obraz z kamery działa', await pg.evaluate("document.querySelector('.bcam video').videoWidth")>0)
        chk('migawka aktywna, wskazówka', not await pg.locator('[data-a=x], [data-c=shot]').is_disabled() and 'w ramce' in await pg.inner_text('.bcamhint'))
        await pg.screenshot(path=SH+'cam.png')
        # Escape zamyka i zatrzymuje kamerę
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(100)
        chk('Escape zamyka podgląd', await pg.locator('.bcam').count()==0)
        # zamknięcie ✕
        await pg.click('[data-a=bdcam]'); await pg.wait_for_timeout(1200)
        await pg.click('[data-c=close]'); await pg.wait_for_timeout(100)
        chk('✕ zamyka podgląd', await pg.locator('.bcam').count()==0)
        # zmiana ekranu zamyka
        await pg.click('[data-a=bdcam]'); await pg.wait_for_timeout(1200)
        await pg.evaluate("location.hash='#/diet'"); await pg.wait_for_timeout(150)
        chk('przejście do innego ekranu zamyka podgląd', await pg.locator('.bcam').count()==0)
        await pg.goto(U+'#/diet/body'); await pg.wait_for_timeout(150)
        # zdjęcie i odczyt
        await pg.click('[data-a=bdcam]'); await pg.wait_for_timeout(1500)
        await pg.click('[data-c=shot]')
        await pg.wait_for_selector('.bcam', state='detached', timeout=15000)
        chk('po zdjęciu podgląd znika, odczyt startuje', await pg.locator('.bbusy').count()==1 or await pg.locator('[data-a=bdagain]').count()==1)
        await pg.wait_for_selector('[data-a=bdagain]', timeout=180000)
        t=await pg.inner_text('main'); print('   ', [l for l in t.split('\n') if 'Odczytano' in l or 'odczyt' in l.lower()][:3])
        vals=await pg.evaluate("[...document.querySelectorAll('input[data-in^=\"body-\"]')].map(i=>i.value).filter(Boolean)")
        print('   wartości:', vals)
        chk('komunikat „Odczytano 8 z 8 wartości”', 'Odczytano 8 z 8 wartości' in t)
        chk('odczyt ze zdjęcia z kamery: ≥ 6 wartości', len(vals)>=6)
        await pg.screenshot(path=SH+'review.png', full_page=True)
        # Zrób ponownie → znów aparat
        await pg.click('[data-a=bdagain]'); await pg.wait_for_timeout(1200)
        chk('„Zrób ponownie” otwiera znów aparat', await pg.locator('.bcam').count()==1)
        await pg.click('[data-c=gallery]'); await pg.wait_for_timeout(100)
        chk('„Galeria” zamyka podgląd', await pg.locator('.bcam').count()==0)
        chk('bez błędów JS', not errs); print(errs)
        await b.close()
    # brak zgody na kamerę → aparat systemowy + komunikat
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-fake-device-for-media-stream','--deny-permission-prompts'])
        ctx=await b.new_context(viewport={'width':390,'height':844})
        pg=await ctx.new_page()
        await pg.goto(U+'#/diet/body'); await pg.wait_for_timeout(200)
        await pg.evaluate("()=>{ navigator.mediaDevices.getUserMedia=()=>Promise.reject(Object.assign(new Error('x'),{name:'NotAllowedError'})); }")
        async with pg.expect_file_chooser(timeout=5000) as fc:
            await pg.click('[data-a=bdcam]')
        f=await fc.value
        chk('brak zgody: otwiera aparat systemowy (capture=environment)', await f.element.get_attribute('capture')=='environment')
        await pg.wait_for_timeout(100)
        chk('brak zgody: komunikat', 'nie ma dostępu do aparatu' in await pg.inner_text('main'))
        await b.close()
    srv.terminate(); print('WYNIK: %d OK, %d FAIL'%tuple(ok))
asyncio.run(main())
