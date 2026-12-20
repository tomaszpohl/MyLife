# v80 (Platforma 12): błędy Kalendarza Google – 401, 403, 429, 5xx i brak sieci; ekran „Błędy synchronizacji”, „Ponów”.
#   Atrapa Google: gcal_mock.py. Dane zmyślone; zegar i strefa ustalone, więc test nie zależy od dnia tygodnia ani od daty.
from paths import ROOT, shots, wait_port, stab
from gcal_mock import GCalMock
import asyncio, subprocess, sys
from datetime import datetime
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9018','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9018)
U='http://localhost:9018/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

TODAY='2026-03-11'
G=GCalMock()
CASES=[(401,'Sesja Google wygasła','zaloguj się ponownie'),
       (403,'Brak dostępu do Kalendarza Google','Rozłącz i połącz'),
       (429,'Kalendarz Google chwilowo nie odpowiada','za kilka minut'),
       (500,'Kalendarz Google chwilowo nie odpowiada','za kilka minut'),
       (503,'Kalendarz Google chwilowo nie odpowiada','za kilka minut'),
       (0,'Nie udało się połączyć z Kalendarzem Google.','')]

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        ctx=await b.new_context(viewport={'width':390,'height':844}, service_workers='block', timezone_id='Europe/Warsaw')
        pg=await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.clock.set_fixed_time(datetime.fromisoformat('2026-03-11T10:00:00+01:00'))
        await G.install(pg)
        wait=lambda ms=200: pg.wait_for_timeout(ms)
        async def click(sel): await pg.click(sel); await wait()
        rows=lambda: pg.evaluate("[...document.querySelectorAll('.gerr')].map(e=>({t:e.querySelector('.t').textContent,o:e.querySelector('.o').textContent,r:e.querySelector('.r').textContent,h:e.querySelector('.h').textContent}))")
        errn=lambda: pg.evaluate("GCal.state().err.length")
        tok=lambda: pg.evaluate("localStorage.getItem('mylife.cal.tok')")
        async def add_task(title, time):
            await pg.evaluate("([n,t,k])=>{ const d=Core.blankTask(k); d.title=n; d.time=t; Core.upsert(d); }", [title,time,TODAY])
        async def connected(mode='both'):
            G.reset()
            await pg.goto(U); await pg.evaluate("localStorage.clear()")
            await pg.evaluate("""([mode,k])=>{ localStorage.setItem('mylife.cal.v1', JSON.stringify({on:true,cid:'x.apps.googleusercontent.com',since:k,mode,known:{},err:[],ign:{}}));
                localStorage.setItem('mylife.cal.tok', JSON.stringify({t:'atrapa-0',exp:Date.now()+3600000})); }""", [mode,TODAY])
            await pg.goto(U+'#/settings'); await pg.reload(); await stab(pg,'int')
            await pg.wait_for_function("GCal.state().last && !GCal.isBusy()", timeout=8000)   # synchronizacja przy uruchomieniu
            await click('[data-a=gtog]')
        def broken(code, methods=None):
            G.offline = code==0; G.fail = code or None; G.fail_methods = methods
        def works(): broken(None); G.offline=False
        async def on_errors():
            await pg.wait_for_function("location.hash==='#/syncerr' && !GCal.isBusy()", timeout=8000); await wait()
        async def clean():
            await pg.wait_for_selector('.gnoerr', timeout=8000); await wait()

        # 1. Błąd pobierania listy: jeden wpis, przyczyna i podpowiedź; „Ponów” po ustąpieniu błędu
        for code, reason, hint in CASES:
            name=str(code) if code else 'brak sieci'
            await connected()
            broken(code, {'GET'})
            await pg.click('[data-a=gsync]'); await on_errors()
            r=await rows()
            chk(f'{name}: jeden wpis „Pobieranie z Google”', len(r)==1 and r[0]['o']=='Pobieranie z Google' and r[0]['t']=='Kalendarz Google', r)
            chk(f'{name}: przyczyna i podpowiedź', bool(r) and r[0]['r']==reason and hint in r[0]['h'], r)
            chk(f'{name}: nagłówek z liczbą błędów', '1 element nie został zsynchronizowany' in await pg.inner_text('.gerrsum'))
            chk(f'{name}: token '+('usunięty' if code==401 else 'zostaje'), (await tok() is None) == (code==401))
            works(); await pg.click('[data-a=gretry][data-i="0"]'); await clean()
            chk(f'{name}: „Ponów” czyści błędy', await errn()==0)
            chk(f'{name}: logowanie przy „Ponów” '+('jest' if code==401 else 'nie jest potrzebne'), len(G.logins)==(1 if code==401 else 0), len(G.logins))

        # 2. Błąd wysyłania: wpis na każde zadanie, „Ponów wszystkie”
        for code, reason, _ in CASES:
            name=str(code) if code else 'brak sieci'
            await connected('send')
            broken(code, {'POST'})
            await add_task('Dentysta','11:00'); await add_task('Fryzjer','12:00')
            await pg.click('[data-a=gsync]'); await on_errors()
            r=await rows()
            chk(f'wysyłanie, {name}: dwa wpisy z tytułami', sorted(x['t'] for x in r)==['Dentysta','Fryzjer'] and all(x['o']=='Wysyłanie do Google' and x['r']==reason for x in r), r)
            if not code: chk('brak sieci: podpowiedź o następnej synchronizacji', all('przy następnej synchronizacji' in x['h'] for x in r), r)
            chk(f'wysyłanie, {name}: nic nie trafiło do Google, zadania zostają', not G.events and await pg.evaluate("Core.all().length")==2)
            works(); await pg.click('button.primary[data-a=gretry]'); await clean()
            chk(f'wysyłanie, {name}: „Ponów wszystkie” wysyła oba', sorted(e['summary'] for e in G.events.values())==['Dentysta','Fryzjer'] and await errn()==0, list(G.events))

        # 3. Ponowienie, gdy błąd trwa; liczba błędów i przejście z Ustawień
        await connected()
        broken(503)
        await pg.click('[data-a=gsync]'); await on_errors()
        n=len(G.calls)
        await pg.click('[data-a=gretry][data-i="0"]'); await pg.wait_for_function("!GCal.isBusy()"); await wait()
        chk('błąd trwa: „Ponów” próbuje i wpis zostaje', len(G.calls)>n and len(await rows())==1, (n,len(G.calls)))
        await pg.screenshot(path=shots('95')+'bledy.png')
        await pg.goto(U+'#/settings'); await wait(); await stab(pg,'int')
        if not await pg.locator('.gerrlink').count(): await click('[data-a=gtog]')
        chk('Ustawienia: „Błędy synchronizacji: 1”', 'Błędy synchronizacji: 1' in await pg.inner_text('.gerrlink'))

        # 4. Błąd usuwania w Google
        await connected()
        await add_task('Dentysta','11:00')
        await pg.click('[data-a=gsync]'); await pg.wait_for_selector('.okbox'); await wait()
        chk('(przygotowanie) zadanie ma wydarzenie', len(G.events)==1)
        broken(500, {'DELETE'})
        await pg.evaluate("void Core.remove(Core.all()[0].id)")
        await pg.click('[data-a=gsync]'); await on_errors()
        r=await rows()
        chk('usuwanie, 500: wpis „Usuwanie w Google”', len(r)==1 and r[0]['o']=='Usuwanie w Google' and r[0]['t']=='Dentysta', r)
        chk('wydarzenie zostaje w Google, zadanie nie wraca', len(G.events)==1 and await pg.evaluate("Core.all().length")==0)
        works(); await pg.click('[data-a=gretry][data-i="0"]'); await clean()
        chk('„Ponów” usuwa wydarzenie', not G.events and await errn()==0)

        # 5. Brak sieci w telefonie i wygasłe logowanie: przycisk nie przechodzi do Google
        await connected()
        await pg.evaluate("localStorage.removeItem('mylife.cal.tok')")
        await ctx.set_offline(True)
        await pg.click('[data-a=gsync]'); await on_errors()
        r=await rows()
        chk('offline bez tokenu: komunikat o braku internetu', len(r)==1 and 'Brak połączenia z internetem' in r[0]['r'], r)
        chk('offline bez tokenu: bez przejścia do Google', not G.logins)
        await ctx.set_offline(False)

        chk('brak nieznanych żądań do Google', not G.unexpected, G.unexpected)
        chk('brak błędów JS', not errs, errs)
        await ctx.close(); await b.close()

try: asyncio.run(main())
except Exception:
    import traceback; traceback.print_exc(); chk('test przerwany wyjątkiem', False)
finally:
    srv.terminate()
print('WYNIK', ok)
sys.exit(1 if ok[1] else 0)
