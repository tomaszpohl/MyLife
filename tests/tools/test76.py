from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys, json
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8976','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8976)
U='http://localhost:8976/'; SH=shots('76')
ok=[0,0]
def chk(n,c): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(channel='chromium')
        ctx=await b.new_context(viewport={'width':390,'height':844})
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(300)
        ev=pg.evaluate
        async def go(h):
            await pg.goto(U+'#/'); await pg.goto(U+h); await pg.wait_for_timeout(150)
        async def click(s):
            await pg.click(s); await pg.wait_for_timeout(80)
        # v72 (N24): sekcja „Nawyki” w „Dziś”
        await go('#/today')
        chk('pusty stan', 'Brak nawyków na dziś. Dodasz je w Nawykach.' in await pg.inner_text('.tdhabsec'))
        chk('nagłówek 0 z 0', 'Zrealizowane 0 z 0' in await pg.inner_text('.tdhabsec .tdhead'))
        labels = await pg.locator('.tdsec .tdhead .eyebrow').all_text_contents()
        chk('Nawyki po Zadaniach, przed Posiłkami', labels[:3]==['Zadania','Nawyki','Posiłki'])
        chk('nowa stopka', 'Zadania, posiłki i nawyki odhaczysz tutaj. Dotknięcie wiersza otwiera moduł.' in await pg.inner_text('.tdfoot'))
        # 7 własnych (bez limitu), jeden spoza dzisiejszego dnia, jeden z aktywności
        await ev("""(()=>{ for(let i=1;i<=7;i++) Habits.upsert({name:'N'+i,color:'#C8E26B',days:[],sync:false});
          const d=Habits.dow(Core.todayKey()); Habits.upsert({name:'Inny dzień',color:'#5BD0E8',days:[d%7+1],sync:false}); })()""")
        await go('#/today')
        chk('wszystkie nawyki dnia, bez limitu', await pg.locator('.tdhab').count()==7)
        chk('kolejność jak w module', (await pg.locator('.tdhab .tdtxt .t').all_text_contents())==['N%d'%i for i in range(1,8)])
        await click('.tdhab >> nth=0 >> .tdchk')
        chk('odhaczenie zapisane w Nawykach', await ev("Habits.isDone(Habits.own()[0], Core.todayKey())"))
        chk('zostaje na „Dziś”, licznik 1 z 7', pg.url.endswith('#/today') and 'Zrealizowane 1 z 7' in await pg.inner_text('.tdhabsec .tdhead'))
        chk('seria w wierszu', 'Seria: 1 dzień' in await pg.inner_text('.tdhab >> nth=0'))
        await click('.tdhab >> nth=0 >> .tdchk')
        chk('ponowne dotknięcie zdejmuje', await ev("!Habits.isDone(Habits.own()[0], Core.todayKey())"))
        await pg.screenshot(path=SH+'today.png', full_page=True)
        await click('.tdhab >> nth=1 >> .tdlink')
        chk('wiersz otwiera Nawyki', pg.url.endswith('#/habits'))
        await go('#/today'); await click('.tdhabsec .tdhead')
        chk('nagłówek otwiera Nawyki', pg.url.endswith('#/habits'))
        await ev("TrainRec.upsert({id:0,name:'Spacer',dur:'30',start:Core.todayKey(),rep:{type:'daily'},habit:true})")
        await go('#/today')
        chk('nawyk z aktywności w sekcji, bez „+”', await pg.locator('.tdhab').count()==8 and 'Spacer' in await pg.inner_text('.tdhab >> nth=7') and await pg.locator('.tdhab .hqplus').count()==0)
        await click('.tdhab >> nth=7 >> .tdchk')
        chk('odhaczenie zapisuje wykonanie aktywności', await ev("!!TrainRec.list()[0].done[Core.todayKey()]"))
        chk('bez błędów JS', not errs)
        if errs: print(errs)
        await b.close()
try:
    asyncio.run(main())
finally:
    srv.terminate()
print('WYNIK', ok)
