# v81 (Platforma 1 i 17): błąd zapisu w pamięci telefonu – wspólna funkcja Core.saveError.
#   Brzmienie komunikatu dla każdego modułu, najwyżej jedno okno na 5 s, błąd słuchacza widoku bez okna. Dane zmyślone, zegar ustalony.
from paths import ROOT, wait_port
import asyncio, subprocess, sys
from datetime import datetime, timedelta
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9096','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9096)
U='http://localhost:9096/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

CASES=[('planu dnia','Core.save()'),
       ('finansów',"Fin.setCatMode('custom')"),
       ('diety','Diet.save()'),
       ('treningu','Train.save()'),
       ('partii mięśniowych',"TrainMus.set('Ćwiczenie zmyślone', Object.keys(TrainMus.by)[0], [])"),
       ('rozliczeń',"Settle.addGroup('Zmyślone',['Ala','Ola'])"),
       ('nawyków','Habits.wipe()'),
       ('celów','Goals.wipe()')]
def text(what): return ('Nie udało się zapisać danych '+what+'. Ostatnia zmiana mogła zostać utracona. '
                        'Zrób kopię danych w Ustawieniach i zwolnij miejsce w telefonie. (Pamięć pełna)')

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]; dialogs=[]
        pg=await b.new_page(viewport={'width':390,'height':844}, service_workers='block')
        pg.on('pageerror', lambda e: errs.append(str(e)))
        async def on_dialog(d): dialogs.append(d.message); await d.accept()
        pg.on('dialog', on_dialog)
        now=datetime.fromisoformat('2026-03-11T10:00:00')
        await pg.clock.set_fixed_time(now)
        await pg.goto(U); await pg.wait_for_timeout(300)
        await pg.evaluate("()=>{ Storage.prototype.setItem=function(){ throw new Error('Pamięć pełna'); }; }")
        async def run(js):
            dialogs.clear(); await pg.evaluate(js); await pg.wait_for_timeout(80); return list(dialogs)
        for i,(what,js) in enumerate(CASES):
            await pg.clock.set_fixed_time(now+timedelta(seconds=10*(i+1)))
            r=await run(js)
            chk(f'{what}: jedno okno z pełnym komunikatem', r==[text(what)], r)
        t=now+timedelta(seconds=200)
        await pg.clock.set_fixed_time(t); r=await run('Core.save()')
        chk('pierwszy błąd po przerwie: okno', len(r)==1, r)
        await pg.clock.set_fixed_time(t+timedelta(seconds=4)); r=await run('Core.save(); Goals.wipe()')
        chk('po 4 s: bez okna, także z innego modułu', r==[], r)
        await pg.clock.set_fixed_time(t+timedelta(seconds=6)); r=await run('Core.save()')
        chk('po 6 s: znowu okno', len(r)==1, r)
        await pg.clock.set_fixed_time(t+timedelta(seconds=30))
        await pg.evaluate("delete Storage.prototype.setItem; location.reload()"); await pg.wait_for_timeout(600)
        r=await run("Core.onChange(()=>{ throw new Error('zmyślony błąd widoku'); }); Core.save()")
        chk('błąd odświeżania widoku: bez okna o zapisie', r==[], r)
        chk('brak błędów JS', not errs, errs)
        await b.close()
    print('WYNIK', ok)
try: asyncio.run(main())
finally: srv.terminate()
