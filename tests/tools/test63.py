# v63: NW9 – zadanie jednorazowe z odhaczonym podzadaniem: po zmianie daty w „Edytuj zadanie” odhaczenia widać w oknie i przechodzą na nowy dzień. Dane zmyślone.
from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys
from datetime import datetime
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9003','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9003)
U='http://localhost:9003/'
SH=shots('63')
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

# Zadanie z terminem T+off, trzy podzadania, odhaczone pierwsze `n`; rec = codzienne od tego dnia.
MAKE = """([title,off,n,rec])=>{ const k=Core.addDays(Core.todayKey(),off); const d=Core.blankTask(k); d.title=title; if(rec) d.repeat.type='daily';
  const t=Core.upsert(d); ['Chleb','Mleko','Masło'].forEach(x=>Core.addSub(t.id,x)); Core.get(t.id).subs.slice(0,n).forEach(s=>Core.toggleSub(t.id,k,s.id)); return t.id; }"""
# Zapisane dane: data, dni z odhaczeniami (z liczbą), dni z wykonanym zadaniem
DATA = "(i)=>{ const t=Core.get(i); return {date:t.date, sub:Object.fromEntries(Object.entries(t.subDone||{}).map(([k,v])=>[k,Object.keys(v).length])), done:Object.keys(t.done||{})}; }"
# Okno: [aria-pressed pól], nagłówek karty, [zablokowane]
FORM = "()=>[[...document.querySelectorAll('.subcard .subchk')].map(b=>b.getAttribute('aria-pressed')==='true'), document.querySelector('.subcard .cnt').textContent, [...document.querySelectorAll('.subcard .subchk')].map(b=>b.classList.contains('lock'))]"

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.clock.set_fixed_time(datetime(2026,12,15,12,0))   # stała data: wynik nie zależy od dnia uruchomienia
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(250)
        day=lambda off: pg.evaluate("(o)=>Core.addDays(Core.todayKey(),o)", off)
        Y,T,M,F,G=[await day(o) for o in (-1,0,1,3,5)]
        wait=lambda: pg.wait_for_timeout(120)
        data=lambda i: pg.evaluate(DATA,i)
        form=lambda: pg.evaluate(FORM)
        async def open_task(i,k):
            await pg.goto(U+'#/plan/day'); await wait()
            await pg.evaluate("(k)=>{ App.S.sel=k; App.render(); }", k); await wait()
            await pg.click(f'[data-a=edit][data-id="{i}"][data-k="{k}"]'); await wait()
        async def pick(k):   # „Zmień dzień” → dzień w kalendarzu
            await pg.click('[data-a=fdate]'); await wait()
            for _ in range(3):
                if await pg.locator(f'[data-a=dppick][data-k="{k}"]').count(): break
                await pg.click('[data-a=dpnav][data-d="1"]'); await wait()
            await pg.click(f'[data-a=dppick][data-k="{k}"]'); await wait()
        async def save():
            await pg.click('[data-a=save]'); await wait()
        async def tick(n):
            await pg.locator('.subcard .subchk').nth(n).click(force=True); await wait()

        # ---- dziś → jutro (przyszłość): ptaszki widać przed zapisem, po zapisie idą z zadaniem i są zablokowane ----
        a=await pg.evaluate(MAKE,['Zakupy',0,1,False])
        await open_task(a,T); await pick(M)
        x=await form()
        chk('przed zapisem: ptaszek zostaje w oknie, nagłówek 1 z 3', x[0]==[True,False,False] and x[1]=='wykonane 1 z 3', x)
        chk('przed zapisem: dane bez zmian', await data(a)=={'date':T,'sub':{T:1},'done':[]}, await data(a))
        await pg.screenshot(path=SH+'before_save.png')
        await tick(1); x=await form(); d=await data(a)
        chk('przed zapisem: kliknięcie widać w oknie i w zapisanym terminie', x[0]==[True,True,False] and d['sub']=={T:2}, [x,d])
        await tick(0); x=await form(); d=await data(a)
        chk('przed zapisem: odznaczenie widoczne w oknie', x[0]==[False,True,False] and d['sub']=={T:1}, [x,d])
        await save(); d=await data(a)
        chk('po zapisie: odhaczenie przeszło na nowy dzień', d=={'date':M,'sub':{M:1},'done':[]}, d)
        await open_task(a,M); x=await form()
        chk('po zapisie na przyszły dzień: ptaszek widoczny i zablokowany', x[0]==[False,True,False] and all(x[2]), x)
        await tick(1); chk('zablokowane: kliknięcie nic nie zmienia', (await data(a))['sub']=={M:1})
        await pg.screenshot(path=SH+'after_save_future.png')

        # ---- przyszłość → dziś: 2A (blokada do zapisu), potem odblokowane ----
        await pick(T); x=await form()
        chk('przyszłość → dziś przed zapisem: ptaszek jest, pola zablokowane (2A)', x[0]==[False,True,False] and all(x[2]), x)
        await save(); await open_task(a,T); x=await form()
        chk('po zapisie na dziś: ptaszek jest, bez blokady', x[0]==[False,True,False] and not any(x[2]), x)

        # ---- kilka zmian daty przed zapisem; zamknięcie bez zapisu ----
        c=await pg.evaluate(MAKE,['Kilka zmian',3,0,False])
        await pg.evaluate("([i,k])=>Core.toggleSub(i,k,Core.get(i).subs[2].id)", [c,F])
        await open_task(c,F); await pick(G); await pick(M); x=await form()
        chk('dwie zmiany daty przed zapisem: ptaszek zostaje', x[0]==[False,False,True], x)
        await pg.click('[data-a=cancel]'); await wait()
        chk('zamknięcie bez zapisu: nic się nie zmienia', await data(c)=={'date':F,'sub':{F:1},'done':[]}, await data(c))
        await open_task(c,F); await pick(G); await save()
        chk('po zapisie: przyszłość → przyszłość', await data(c)=={'date':G,'sub':{G:1},'done':[]}, await data(c))

        # ---- miniony dzień → dziś ----
        y=await pg.evaluate(MAKE,['Wczorajsze',-1,2,False])
        await open_task(y,Y); await pick(T); await save()
        chk('wczoraj → dziś: dwa odhaczenia przeszły', await data(y)=={'date':T,'sub':{T:2},'done':[]}, await data(y))

        # ---- komplet odhaczeń: wynik taki sam jak przy „Przełóż” ----
        e=await pg.evaluate(MAKE,['Komplet edycja',0,3,False])
        s=await pg.evaluate(MAKE,['Komplet przełóż',0,3,False])
        chk('przed zmianą daty zadanie z kompletem jest wykonane', (await data(e))['done']==[T])
        await pg.evaluate("([i,a,b])=>{ Core.moveOccurrence(i,a,b); }", [s,T,M])
        await open_task(e,T); await pick(M); x=await form()
        chk('komplet przed zapisem: 3 z 3', x[0]==[True,True,True] and x[1]=='wykonane 3 z 3', x)
        await save()
        de,ds=await data(e),await data(s)
        chk('Edytuj zadanie i „Przełóż” dają to samo', de==ds=={'date':M,'sub':{M:3},'done':[M]}, [de,ds])

        # ---- zapis bez zmiany daty nie rusza odhaczeń ----
        n=await pg.evaluate(MAKE,['Bez zmiany daty',0,3,False])
        await open_task(n,T); await pg.fill('#tytul','Nowy tytuł'); await save()
        chk('zapis bez zmiany daty: odhaczenia i wykonanie zostają', await data(n)=={'date':T,'sub':{T:3},'done':[T]}, await data(n))

        # ---- zadanie cykliczne: odhaczenia zostają przy swoich terminach ----
        r=await pg.evaluate(MAKE,['Codzienne',0,1,True])
        await open_task(r,T); await pick(M); await save()
        d=await data(r)
        chk('cykliczne: zmiana daty początku nie przenosi odhaczeń', d['date']==M and d['sub']=={T:1}, d)

        chk('bez błędów JS', not errs, errs)
        await b.close()
    srv.terminate()

asyncio.run(main())
print('WYNIK', ok)
