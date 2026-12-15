# v74 (Trening Z20; claude/spec/trening.md, punkt 9). Dane zmyślone, daty stałe – test nie zależy od dnia tygodnia ani od daty.
#   Z20 – usunięcie treningu otwartego z „Trening z dnia”: wracamy do Historii z komunikatem i „Cofnij”;
#         usunięcie ćwiczenia z Katalogu pokazuje komunikat z „Cofnij”
import asyncio, subprocess, time, sys
from paths import ROOT, wait_port
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9013','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9013)
U='http://localhost:9013/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(200)
        ev=pg.evaluate; w=lambda ms=200: pg.wait_for_timeout(ms)
        mk="(a)=>Train.upsert({d:a[0],name:a[1],tags:[],ex:[{name:a[2],kind:'str',bw:false,sets:[{n:1,kg:50,reps:5}]}]}).id"
        ia=await ev(mk,['2026-01-10','Trening A','Przysiad']); ib=await ev(mk,['2026-01-11','Trening B','Martwy ciąg'])
        hash_=lambda: ev("location.hash")
        flash=lambda: ev("(document.querySelector('.tmsg')||{}).textContent||''")

        # ----- z „Trening z dnia”: Historia → dzień → Edytuj → Usuń → Tak
        await pg.goto(U+'#/train/history'); await w()
        await pg.goto(U+f'#/train/day/{ia}'); await w()
        await pg.click('a[href*="#/train/edit"], [data-a=tredit]'); await w()
        await pg.click('[data-a=trdelask]'); await w(); await pg.click('[data-a=trdelyes]'); await w(300)
        chk('Z20: po usunięciu adres to Historia', await hash_()=='#/train/history', await hash_())
        chk('Z20: komunikat „Usunięto trening z …” z „Cofnij”', 'Usunięto trening z' in await flash() and await pg.locator('[data-a=trundo]').count()==1, await flash())
        chk('Z20: trening usunięty z danych', await ev("Train.list().length")==1)
        await pg.click('[data-a=trundo]'); await w(250)
        chk('Z20: „Cofnij” przywraca trening', await ev("Train.list().length")==2 and 'Przywrócono trening z' in await flash(), await flash())

        # ----- usunięcie z formularza otwartego prosto z Historii (dotychczasowe zachowanie)
        await pg.goto(U+'#/train/history'); await w()
        await pg.goto(U+f'#/train/edit/{ib}'); await w()
        await pg.click('[data-a=trdelask]'); await w(); await pg.click('[data-a=trdelyes]'); await w(300)
        chk('Z20: usunięcie prosto z formularza – też Historia z komunikatem', await hash_()=='#/train/history' and 'Usunięto trening z' in await flash() and await pg.locator('[data-a=trundo]').count()==1, [await hash_(), await flash()])

        # ----- Katalog ćwiczeń
        await pg.goto(U+'#/train/catalog'); await w(300)
        await pg.locator('[data-a=trxcopen]').first.click(); await w(200)
        nm=await ev("document.querySelector('#xc-name') ? document.querySelector('#xc-name').value : ''")
        await pg.click('[data-a=trxcdelask]'); await w(150); await pg.click('[data-a=trxcdelyes]'); await w(250)
        msg=await ev("(document.querySelector('.xcmsg')||{}).textContent||''")
        chk('Z20 Katalog: komunikat „Usunięto ćwiczenie …”', msg.startswith('Usunięto ćwiczenie „') and nm in msg, [nm,msg])
        chk('Z20 Katalog: „Cofnij” widoczne', await pg.locator('[data-a=trxcundo]').count()==1)
        await pg.click('[data-a=trxcundo]'); await w(250)
        msg=await ev("(document.querySelector('.xcmsg')||{}).textContent||''")
        chk('Z20 Katalog: „Cofnij” przywraca ćwiczenie i zmienia komunikat', msg.startswith('Przywrócono ćwiczenie „') and await pg.locator('[data-a=trxcundo]').count()==0, msg)
        # usunięcie gestem (przeciągnięcie) też z komunikatem
        row=pg.locator('.xclist [data-a=trxcopen]').first; box=await row.bounding_box()
        x,y=box['x']+box['width']/2, box['y']+box['height']/2
        await pg.mouse.move(x,y); await pg.mouse.down(); await pg.mouse.move(x+200,y,steps=12); await pg.mouse.up(); await w(400)
        msg=await ev("(document.querySelector('.xcmsg')||{}).textContent||''")
        chk('Z20 Katalog: usunięcie gestem też z komunikatem i „Cofnij”', msg.startswith('Usunięto ćwiczenie „') and await pg.locator('[data-a=trxcundo]').count()==1, msg)

        chk('brak błędów JS', errs==[], errs)
        await b.close()
try: asyncio.run(main())
except Exception:
    import traceback; traceback.print_exc(); chk('test przerwany wyjątkiem', False)
finally: srv.terminate()
print(f'\nWYNIK [{ok[0]}, {ok[1]}]')
sys.exit(1 if ok[1] else 0)
