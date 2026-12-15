# v54.2: niezrealizowana aktywność cykliczna znika z planera dnia (minione dni) i jest zapisana jako niezrealizowana (a.miss).
from paths import ROOT, wait_port
import asyncio, subprocess, time, sys, os
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8955','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8955)
U='http://localhost:8955/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':412,'height':915}); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(150)
        T=await pg.evaluate("Core.todayKey()"); A=lambda n: pg.evaluate("(n)=>Core.addDays(Core.todayKey(),n)", n)
        m3,m2,m1=await A(-3),await A(-2),await A(-1)
        await pg.evaluate("""()=>{ const T=Core.todayKey(), A=(n)=>Core.addDays(T,n);
          TrainRec.upsert({id:0,name:'Spacer',dur:'30',start:A(-3),rep:{type:'daily'},habit:true,sync:true,polar:['WALKING']});
          const a=TrainRec.list()[0]; TrainRec.setDone(a.id,[A(-2)],true); }""")
        acts=lambda k: pg.evaluate("(k)=>TrainRec.forDay(k).map(x=>x.a.name+':'+x.done)", k)
        chk('wczoraj (niezrealizowana) – brak w planerze', await acts(m1)==[])
        chk('przedwczoraj (zrealizowana) – zostaje jako wykonana', await acts(m2)==['Spacer:true'])
        chk('dziś – aktywność do zrobienia', await acts(T)==['Spacer:false'])
        miss=await pg.evaluate("TrainRec.list()[0].miss")
        chk('zapisane jako niezrealizowane: -3 i -1', sorted(miss.keys())==sorted([m3,m1]), miss)
        chk('zapis trwały (localStorage)', sorted(await pg.evaluate("Object.keys(JSON.parse(localStorage['mylife.train.v1']).rec.list[0].miss)"))==sorted([m3,m1]))
        # Dzień wczoraj w UI
        await pg.goto(U+'#/plan/day'); await pg.wait_for_timeout(100)
        # v68: w poniedziałek wczoraj jest poza paskiem tygodnia, więc dzień wybieramy wprost (sprawdzenia bez zmian)
        await pg.evaluate("(k)=>{ App.S.sel=k; App.render(); }", m1); await pg.wait_for_timeout(100)
        chk('Dzień (wczoraj): brak wiersza aktywności, „0 zadań”', await pg.locator('.act-wrap[data-act]').count()==0)
        await pg.evaluate("(k)=>{ App.S.sel=k; App.render(); }", T); await pg.wait_for_timeout(100)
        chk('Dzień (dziś): aktywność widoczna', await pg.locator('.act-wrap[data-act]').count()==1)
        # Miesiąc: dzień z samą niezrealizowaną aktywnością nie jest „zaległy”
        await pg.goto(U+'#/plan/month'); await pg.wait_for_timeout(120)
        if m1[:7]==T[:7]:
            cls=await pg.get_attribute(f'.mcell[data-k="{m1}"]','class')
            chk('Miesiąc: wczoraj bez czerwonego „zaległe”', 'late' not in cls, cls)
        # Tydzień: wczoraj bez aktywności
        wk=await pg.evaluate("(k)=>{ const n=TrainRec.forDay(k).length; return n; }", m1)
        chk('Tydzień/Miesiąc korzystają z tych samych danych (0 dla wczoraj)', wk==0)
        # Statystyki: porzucone 2
        st=await pg.evaluate("TrainRec.stat(TrainRec.list()[0],'w')")
        chk('statystyki: porzucone 2, zrealizowane 1', st['over']==2 and st['ok']==1 if 'ok' in st else st['over']==2, {k:st[k] for k in st if k in ('over','ok','done','planned')})
        # Nawyki: odhaczenie wczoraj (nawyk z aktywności) → zrealizowana, znika „niezrealizowana”, wraca do planera jako wykonana
        await pg.evaluate("(k)=>{ const h=Habits.linked()[0]; Habits.setDone(h,k,true); }", m1)
        chk('odhaczenie z Nawyków: miss zdjęte, w planerze jako wykonana', m1 not in await pg.evaluate("TrainRec.list()[0].miss") and await acts(m1)==['Spacer:true'])
        await pg.evaluate("(k)=>{ const h=Habits.linked()[0]; Habits.setDone(h,k,false); }", m1)
        chk('cofnięcie: znów niezrealizowana i poza planerem', m1 in await pg.evaluate("TrainRec.list()[0].miss") and await acts(m1)==[])
        # Polar: trening z dnia -3 pobrany później → zrealizowana
        r=await pg.evaluate("(k)=>TrainRec.polarTick('WALKING',k,40)", m3)
        chk('trening z Polar z tego dnia: zrealizowana, miss zdjęte', len(r)==1 and m3 not in await pg.evaluate("TrainRec.list()[0].miss") and await acts(m3)==['Spacer:true'])
        # zmiana startu aktywności – przeliczenie
        await pg.evaluate("(k)=>{ const a=TrainRec.list()[0]; TrainRec.upsert(Object.assign({},a,{start:k})); }", m1)
        await acts(T)
        chk('zmiana startu na wczoraj: wcześniejsze dni bez znacznika', sorted(await pg.evaluate("Object.keys(TrainRec.list()[0].miss)"))==[m1])
        # dane sprzed v54.2 (bez miss) – przeliczane przy wczytaniu
        await pg.evaluate("()=>{ const d=JSON.parse(localStorage['mylife.train.v1']); delete d.rec.list[0].miss; localStorage['mylife.train.v1']=JSON.stringify(d); }")
        await pg.reload(); await pg.wait_for_timeout(150)
        await acts(T)
        chk('stare dane bez miss – uzupełnione', sorted(await pg.evaluate("Object.keys(TrainRec.list()[0].miss||{})"))==[m1])
        chk('bez błędów JS', not errs, errs)
        await b.close()
asyncio.run(main()); srv.kill()
print('WYNIK', ok)
