from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys, json
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9008','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9008)
U='http://localhost:9008/'; SH=shots('78')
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
        # v72 (N26): cel dzienny z ilością
        # 1. stare dane (sprzed v72) – bez migracji
        old = await ev("""(()=>{const T=Core.todayKey(), y=Core.addDays(T,-1);
          const o={version:1,next:2,list:[{id:1,name:'Woda',color:'#5BD0E8',days:[],from:Core.addDays(T,-10),sync:true}],log:{[y]:[1]}};
          localStorage.setItem('mylife.habits.v1',JSON.stringify(o)); return o;})()""")
        await pg.reload(); await pg.wait_for_timeout(300)
        chk('stare dane: nawyk i historia', await ev("Habits.own().length===1 && Habits.isDone(Habits.own()[0],Core.addDays(Core.todayKey(),-1))"))
        chk('stare dane: bez celu i przypomnienia', await ev("!('goal' in Habits.own()[0]) && !('rem' in Habits.own()[0])"))
        await ev("(o)=>Habits.importData(o)", old)
        chk('stara kopia wczytuje się', await ev("Habits.own().length===1 && Habits.streak(Habits.own()[0])===1"))
        # 2. formularz
        await go('#/habits/edit/1'); await click('[data-a=hfgoal]')
        chk('pusty cel blokuje zapis', 'off' in await pg.get_attribute('[data-a=hfsave]','class'))
        for bad in ['0','1,234','100001','2l','-1']:
            await pg.fill('#h-goal',bad); await pg.wait_for_timeout(30)
            chk('błędny cel: '+bad, 'do 2 miejsc po przecinku' in await pg.inner_text('[data-hgerr]'))
        await pg.fill('#h-goal','2'); await pg.fill('#h-unit','l'); await pg.wait_for_timeout(30)
        await click('[data-a=hfsave]')
        chk('zapis celu i jednostki', await ev("Habits.own()[0].goal===2 && Habits.own()[0].unit==='l'"))
        # 3. dzień sprzed celu pokazuje pełny cel, bez dopisywania danych
        H="Habits.own()[0]"; T="Core.todayKey()"; Y="Core.addDays(Core.todayKey(),-1)"
        chk('wczoraj: 2 z 2 l', await ev(f"Habits.qtyText({H},{Y})")=='2 z 2 l')
        chk('bez dopisanych danych', await ev("Object.keys(Habits.exportData().qty).length")==0)
        # 4. lista i okno wpisu
        await go('#/habits')
        chk('opis: 0 z 2 l', '0 z 2 l' in await pg.inner_text('.hrow'))
        await click('.hrow .hqplus')
        chk('okno wpisu bez „Cofnij” przy braku wpisów', await pg.locator('.hqsheet').count()==1 and await pg.locator('[data-a=hqundo]').count()==0)
        await pg.fill('#h-qty','0,255'); await click('[data-a=hqadd]')
        chk('błąd ilości pod polem', 'Ilość: liczba większa od zera' in await pg.inner_text('.hqsheet'))
        await pg.fill('#h-qty','0,75'); await pg.press('#h-qty','Enter'); await pg.wait_for_timeout(80)
        chk('suma 0,75', await ev(f"Habits.amount({H},{T})")==0.75 and 'brakuje 1,25 l' in await pg.inner_text('.hqsheet'))
        await pg.screenshot(path=SH+'sheet.png')
        await click('[data-a=hqlast]'); chk('jak ostatnio: 1,5', await ev(f"Habits.amount({H},{T})")==1.5)
        chk('poniżej celu – niezrealizowany', await ev(f"!Habits.isDone({H},{T})"))
        await pg.fill('#h-qty','0.5'); await click('[data-a=hqadd]')
        chk('suma = cel → zrealizowany, seria 2', await ev(f"Habits.isDone({H},{T}) && Habits.streak({H})===2"))
        await click('[data-a=hqundo]')
        chk('cofnięcie ostatniego wpisu odznacza', await ev(f"!Habits.isDone({H},{T}) && Habits.amount({H},{T})===1.5"))
        await click('[data-a=hqundo]'); await click('[data-a=hqundo]')
        chk('cofanie można powtarzać do zera', await ev(f"Habits.amount({H},{T})")==0)
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(80)
        chk('Escape zamyka okno', await pg.locator('.hqsheet').count()==0)
        # 5. pole odhaczenia: dopisuje brakującą ilość / zeruje
        await ev(f"Habits.addQty({H},{T},0.5)"); await go('#/habits')
        await click('.hrow [data-a=hbtog]')
        chk('zaznaczenie dopisuje brakującą', await ev(f"JSON.stringify(Habits.entries({H},{T}))")=='[0.5,1.5]')
        await click('.hrow [data-a=hbtog]')
        chk('odznaczenie zeruje', await ev(f"Habits.amount({H},{T})===0 && !Habits.isDone({H},{T})"))
        # 6. Plan dnia
        await go('#/plan/day'); await click('.hab-wrap .subtog'); await click('.hab-wrap [data-a=habsub]')
        chk('Plan dnia: podzadanie wpisuje cel', await ev(f"Habits.amount({H},{T})===2 && Habits.isDone({H},{T})"))
        await click('.hab-wrap [data-a=habsub]')
        chk('Plan dnia: odznaczenie zeruje', await ev(f"Habits.amount({H},{T})")==0)
        # 7. „Dziś”
        await go('#/today')
        chk('Dziś: ilość i „+”', '0 z 2 l' in await pg.inner_text('.tdhab') and await pg.locator('.tdhab .hqplus').count()==1)
        await click('.tdhab .hqplus'); await pg.fill('#h-qty','2'); await click('[data-a=hqadd]'); await click('[data-a=hqclose] >> nth=1')
        chk('Dziś: wpis zalicza dzień', 'Zrealizowane 1 z 1' in await pg.inner_text('.tdhabsec .tdhead'))
        await pg.screenshot(path=SH+'today.png')
        # 8. zmiana celu
        upd="(g)=>{const h=Habits.own()[0]; Habits.upsert({id:h.id,name:h.name,color:h.color,days:h.days,sync:h.sync,goal:g,unit:'l'});}"
        await ev(upd, 3)
        chk('wyższy cel: dziś zostaje zrealizowany', await ev(f"Habits.isDone({H},{T})") and await ev(f"Habits.qtyText({H},{T})")=='2 z 3 l')
        await ev(f"Habits.addQty({H},{T},0.1); Habits.undoQty({H},{T})")
        chk('dopisek i cofnięcie nie odbierają zaliczenia', await ev(f"Habits.isDone({H},{T})"))
        d2="Core.addDays(Core.todayKey(),-2)"
        await ev(f"Habits.addQty({H},{d2},1); Habits.addQty({H},{T},0)")
        await ev(f"Habits.setDone({H},{T},false); Habits.addQty({H},{T},1)")
        await ev(upd, 1)
        chk('niższy cel: dziś się zalicza', await ev(f"Habits.isDone({H},{T})"))
        chk('niższy cel: miniony dzień bez zmian', await ev(f"!Habits.isDone({H},{d2})"))
        # 9. dopisanie do dnia zaliczonego bez wpisów
        await ev(upd, 2); await ev(f"Habits.addQty({H},{Y},0.25)")
        chk('dzień bez wpisów: dopisek do pełnego celu', await ev(f"Habits.amount({H},{Y})")==2.25)
        # 10. ułamki
        await ev(f"Habits.setDone({H},{d2},false)"); await ev(upd, 0.3); await ev(f"Habits.addQty({H},{d2},0.1); Habits.addQty({H},{d2},0.2)")
        chk('0,1 + 0,2 = 0,3 zalicza', await ev(f"Habits.isDone({H},{d2})"))
        # 11. usunięcie i „Cofnij”, kopia
        before = await ev("JSON.stringify(Habits.exportData())")
        await ev("window.__u=Habits.remove(1)")
        chk('usunięcie czyści wpisy', await ev("Object.keys(Habits.exportData().qty).length")==0)
        await ev("Habits.restore(window.__u)")
        chk('„Cofnij” przywraca wpisy', json.loads(await ev("JSON.stringify(Habits.exportData())"))['qty']==json.loads(before)['qty'])
        await ev("(s)=>{Habits.wipe(); Habits.importData(JSON.parse(s));}", before)
        chk('kopia v72 wraca w całości', json.loads(await ev("JSON.stringify(Habits.exportData())"))==json.loads(before))
        # 12. wyłączenie celu zostawia historię; przypomnienie z postępem
        await ev(upd, 2)
        await ev("(()=>{const h=Habits.own()[0]; Habits.upsert({id:h.id,name:h.name,color:h.color,days:[],sync:true,rem:'23:55'});})()")
        chk('przypomnienie z postępem', await ev("Notif.plan().find(x=>x.id.startsWith('r|')&&x.id.slice(-10)===Core.addDays(Core.todayKey(),1)).body")=='Przypomnienie o nawyku · 0 z 2 l')
        await ev(upd, None)
        chk('bez celu: historia zostaje', await ev(f"!('goal' in {H}) && Habits.isDone({H},{Y})"))
        # 13. układ: długa nazwa i duże liczby bez poziomego przewijania
        await ev("Habits.wipe(); Habits.upsert({name:'Bardzo długa nazwa nawyku z wieloma słow',color:'#C8E26B',days:[],sync:false,goal:100000,unit:'kroków12'})")
        for h in ['#/habits','#/today','#/habits/edit/1']:
            await go(h)
            chk('bez poziomego przewijania '+h, await ev("[...document.querySelectorAll('.dscroll,.screen')].every(e=>e.scrollWidth<=e.clientWidth)"))
        await go('#/habits'); await click('.hqplus')
        chk('okno bez poziomego przewijania', await ev("(()=>{const e=document.querySelector('.hqsheet');return e.scrollWidth<=e.clientWidth})()"))
        chk('bez błędów JS', not errs)
        if errs: print(errs)
        await b.close()
try:
    asyncio.run(main())
finally:
    srv.terminate()
print('WYNIK', ok)
