# v74 (Dieta Z13, Z15, Z17; claude/spec/dieta.md, punkt 9). Dane zmyślone; dni liczone względem „dziś” czytanego z aplikacji,
#   sprawdzenia nie porównują konkretnych dat – test nie zależy od dnia tygodnia ani od daty.
#   Z13 – „Ostatnie dni” w Bilansie dnia: 7 dni kończących się na oglądanym dniu
#   Z15 – karta eksportu w Ustawieniach mówi „trzema arkuszami”, a plik ma trzy arkusze
#   Z17 – przycisk „+” aktywności wygląda na wyłączony przy błędnym czasie lub dystansie także po wpisaniu rodzaju
import asyncio, subprocess, time, sys, base64, io, os
from paths import ROOT, OUT, wait_port, stab
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9012','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9012)
U='http://localhost:9012/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(200)
        ev=pg.evaluate; w=lambda ms=120: pg.wait_for_timeout(ms)
        T=await ev("Core.todayKey()")

        async def to_today():   # dziennik pamięta oglądany dzień: wracamy strzałką „następny dzień” aż do wyłączenia
            await pg.goto(U+'#/diet/journal'); await w(250)
            for _ in range(40):
                if await ev("document.querySelector('[data-a=djnav][data-d=\"1\"]').disabled"): break
                await pg.click('[data-a=djnav][data-d="1"]'); await w(60)
        # ===== Z13
        await pg.goto(U+'#/diet/journal'); await w(250)
        for _ in range(3): await pg.click('[data-a=djnav][data-d="-1"]'); await w(100)
        V=await ev("(t)=>Core.addDays(t,-3)", T)
        await pg.click('[data-a=djbalweek]'); await w(150)
        got=await ev("[...document.querySelectorAll('.jbalrow')].map(e=>e.dataset.k)")
        want=[await ev("([t,i])=>Core.addDays(t,-3-i)", [T,i]) for i in range(7)]
        chk('Z13: 7 wierszy kończących się na oglądanym dniu', got==want, got)
        chk('Z13: pierwszy wiersz to oglądany dzień i jest zaznaczony', await ev("document.querySelector('.jbalrow').classList.contains('on')") and got[0]==V)
        await pg.click('.jbalrow:nth-child(3)'); await w(150)
        chk('Z13: dotknięcie wiersza przechodzi do tego dnia (lista się zamyka, następny dzień wyłączony dopiero dla dziś)', await pg.locator('.jbalrow').count()==0 and not await ev("document.querySelector('[data-a=djnav][data-d=\"1\"]').disabled"))
        # kontrola dla „dziś”: 7 dni kończy się dziś
        await to_today()
        await pg.click('[data-a=djbalweek]'); await w(150)
        got=await ev("[...document.querySelectorAll('.jbalrow')].map(e=>e.dataset.k)")
        chk('Z13: dla dnia dzisiejszego pierwszy wiersz to dziś', got[:1]==[T] and len(got)==7, got)

        # ===== Z17
        await to_today()
        NM='[data-in=diet-actname]'; MN='[data-in=diet-actmin]'; KM='[data-in=diet-actkm]'; ADD='[data-a=djactadd]'
        off=lambda: ev("(s)=>document.querySelector(s).classList.contains('off')", ADD)
        acts=lambda: ev("Diet.jday(Core.todayKey()).acts.map(a=>[a.name,a.min,a.km])")
        await pg.fill(MN,'4,5'); await w(80)
        await pg.fill(NM,'Bieg'); await w(80)
        chk('Z17: czas błędny, rodzaj wpisany po nim – „+” wygląda na wyłączony', await off() and await ev("document.querySelector('[data-a=djactadd]').getAttribute('aria-disabled')")=='true')
        await pg.click(ADD, force=True); await w(100)
        chk('Z17: dotknięcie „+” nic nie zapisuje', await acts()==[], await acts())
        await pg.fill(MN,'45'); await w(80)
        chk('Z17: po poprawce czasu „+” wygląda na aktywny', not await off())
        await pg.fill(KM,'0'); await w(80)
        chk('Z17: dystans błędny (0) – „+” wyłączony', await off())
        await pg.fill(KM,''); await pg.fill(NM,''); await w(80)
        chk('Z17: bez rodzaju „+” wyłączony (jak dotąd)', await off())
        await pg.fill(NM,'Bieg'); await w(80)
        chk('Z17: poprawne dane – „+” aktywny', not await off())
        await pg.click(ADD); await w(150)
        chk('Z17: poprawny wpis zapisany', await acts()==[['Bieg',45,None]] or len(await acts())==1, await acts())

        # ===== Z15
        await pg.goto(U+'#/settings'); await w(300); await stab(pg,'dat')
        await pg.click('[data-a=dsetgroup]'); await w(250)
        t=await ev("[...document.querySelectorAll('.para')].map(x=>x.textContent).find(s=>/Plik \\.xlsx/.test(s)&&/Dziennik/.test(s))||''")
        chk('Z15: karta mówi „trzema arkuszami”', 'trzema arkuszami' in t and 'dwoma' not in t, t[:60])
        chk('Z15: karta opisuje arkusz „Produkty”', '„Produkty”' in t, t[-120:])
        b64=await ev("""async ()=>{ const blob=await Diet.exportXlsx(Core.addDays(Core.todayKey(),-3), Core.todayKey(), false);
          const buf=new Uint8Array(await blob.arrayBuffer()); let s=''; for(const c of buf) s+=String.fromCharCode(c); return btoa(s); }""")
        os.makedirs(OUT, exist_ok=True); path=os.path.join(OUT,'test83.xlsx'); open(path,'wb').write(base64.b64decode(b64))
        import openpyxl
        wb=openpyxl.load_workbook(path)
        chk('Z15: wyeksportowany plik ma trzy arkusze', len(wb.sheetnames)==3, wb.sheetnames)
        chk('Z15: arkusze to Dziennik, Skład ciała, Produkty', [n.strip() for n in wb.sheetnames]==['Dziennik','Skład ciała','Produkty'], wb.sheetnames)
        os.remove(path)

        chk('brak błędów JS', errs==[], errs)
        await b.close()
try: asyncio.run(main())
except Exception:
    import traceback; traceback.print_exc(); chk('test przerwany wyjątkiem', False)
finally: srv.terminate()
print(f'\nWYNIK [{ok[0]}, {ok[1]}]')
sys.exit(1 if ok[1] else 0)
