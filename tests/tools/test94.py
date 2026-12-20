# v80 (Platforma 12): akcje Kalendarza Google (gcal-ui.js) – łączenie z logowaniem, data i tryby, synchronizacja, rozłączenie.
#   Atrapa Google: gcal_mock.py. Dane zmyślone; zegar i strefa ustalone, więc test nie zależy od dnia tygodnia ani od daty.
from paths import ROOT, shots, wait_port, stab
from gcal_mock import GCalMock
import asyncio, subprocess, sys
from datetime import datetime
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9017','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9017)
U='http://localhost:9017/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

CID='123-abc.apps.googleusercontent.com'
TODAY, SINCE = '2026-03-11', '2026-03-09'
G=GCalMock()

def event(title, day=TODAY, hour='15'):
    return G.add(summary=title, start={'dateTime':f'{day}T{hour}:00:00+01:00'}, end={'dateTime':f'{day}T{hour}:30:00+01:00'})

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        ctx=await b.new_context(viewport={'width':390,'height':844}, service_workers='block', timezone_id='Europe/Warsaw')
        pg=await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.clock.set_fixed_time(datetime.fromisoformat('2026-03-11T10:00:00+01:00'))
        await G.install(pg)
        wait=lambda ms=200: pg.wait_for_timeout(ms)
        async def click(sel): await pg.click(sel); await wait()
        text=lambda sel: pg.locator(sel).inner_text()
        state=lambda: pg.evaluate("GCal.state()")
        titles=lambda: pg.evaluate("Core.all().map(t=>t.title).sort()")
        dlg=lambda name: pg.locator(f'.modal-wrap[aria-label="{name}"]')
        msg=lambda: text('.okbox')
        async def add_task(title, time='11:00'):
            await pg.evaluate("([n,t,k])=>{ const d=Core.blankTask(k); d.title=n; d.time=t; Core.upsert(d); }", [title,time,TODAY])
        async def fresh():
            G.reset()
            await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.goto(U+'#/settings'); await pg.reload(); await wait(300); await stab(pg,'int')
        async def done(word='Synchronizacja zakończona'):
            await pg.wait_for_selector(f'.okbox:has-text("{word}")', timeout=8000); await wait()
        async def connect(mode):
            await click('[data-a=gtog]'); await pg.fill('#gcid', CID); await click('[data-a=gaskconn]')
            await click(f'[data-a=gmode][data-v={mode}]'); await click('[data-a=gsince]'); await click(f'[data-a=dppick][data-k="{SINCE}"]')
            await pg.click('[data-a=gconn]'); await done()

        # 1. Rozwijanie karty, identyfikator klienta, okno połączenia
        await fresh()
        head=pg.locator('[data-a=gtog]')
        chk('karta zwinięta: „Nie połączono”', 'Nie połączono' in await head.inner_text() and await head.get_attribute('aria-expanded')=='false')
        await click('[data-a=gtog]')
        chk('karta rozwinięta: pole identyfikatora', await head.get_attribute('aria-expanded')=='true' and await pg.locator('#gcid').count()==1)
        await click('[data-a=gtog]')
        chk('drugie dotknięcie zwija kartę', await pg.locator('#gcid').count()==0)
        await click('[data-a=gtog]'); await pg.fill('#gcid','zly-identyfikator'); await click('[data-a=gaskconn]')
        chk('zły identyfikator: komunikat, bez okna', 'Wpisz poprawny identyfikator' in await msg() and await dlg('Połącz z Kalendarzem Google').count()==0, await msg())
        await pg.fill('#gcid', CID); await click('[data-a=gaskconn]')
        chk('poprawny identyfikator: okno połączenia', await dlg('Połącz z Kalendarzem Google').count()==1)
        chk('domyślnie „Jedno i drugie” od dzisiaj', await pg.get_attribute('[data-a=gmode][data-v=both]','aria-checked')=='true' and '11.03.2026' in await text('[data-a=gsince]'), await text('[data-a=gsince]'))
        for v in ('send','get','both'):
            await click(f'[data-a=gmode][data-v={v}]')
            on=await pg.evaluate("[...document.querySelectorAll('[data-a=gmode][aria-checked=true]')].map(e=>e.dataset.v)")
            chk(f'tryb {v}: zaznaczony tylko on', on==[v], on)
        await click('[data-a=gdlgno]')
        chk('„Anuluj” zamyka okno, bez logowania i połączenia', await dlg('Połącz z Kalendarzem Google').count()==0 and not G.logins and not (await state())['on'])

        # 2. Łączenie w obie strony: przekierowanie do Google i powrót
        await fresh()
        await add_task('Dentysta'); event('Spotkanie')
        await connect('both')
        q=G.logins[0] if G.logins else {}
        chk('jedno logowanie', len(G.logins)==1, len(G.logins))
        chk('logowanie: identyfikator, adres powrotu, zakres', q.get('client_id')==CID and q.get('redirect_uri')==U and q.get('scope')=='https://www.googleapis.com/auth/calendar.events', q)
        chk('logowanie: response_type=token, prompt=consent, state', q.get('response_type')=='token' and q.get('prompt')=='consent' and len(q.get('state',''))>8, q)
        chk('powrót: adres „#/settings” bez tokenu', pg.url==U+'#/settings', pg.url)
        s=await state()
        chk('stan: połączono, oba kierunki, wybrana data', s['on'] and s['mode']=='both' and s['since']==SINCE, {k:s[k] for k in ('on','mode','since')})
        chk('komunikat o udanej synchronizacji', 'Wszystko jest aktualne' in await msg(), await msg())
        chk('nagłówek karty: „Połączono”', 'Połączono' in await head.inner_text())
        chk('wydarzenie z Google w planerze', await titles()==['Dentysta','Spotkanie'], await titles())
        chk('zadanie z godziną w Google', sorted(e['summary'] for e in G.events.values())==['Dentysta','Spotkanie'], [e['summary'] for e in G.events.values()])
        chk('API z tokenem z logowania', bool(G.calls) and all(c['auth']=='Bearer atrapa-1' for c in G.calls))
        kv=await text('.gkv')
        chk('karta: data, kierunek, ostatnia synchronizacja', '09.03.2026' in kv and 'W obie strony' in kv and s['last'] in kv, kv.replace('\n',' | '))

        # 3. „Synchronizuj teraz” z ważnym tokenem
        event('Przegląd auta', hour='17')
        n=len(G.logins)
        await pg.click('[data-a=gsync]'); await done()
        chk('„Synchronizuj teraz” pobiera nowe wydarzenie', 'Przegląd auta' in await titles(), await titles())
        chk('z ważnym tokenem bez ponownego logowania', len(G.logins)==n)

        # 4. „Synchronizuj teraz” po wygaśnięciu tokenu
        await pg.evaluate("localStorage.removeItem('mylife.cal.tok')")
        event('Basen', hour='18')
        await pg.click('[data-a=gsync]'); await done()
        chk('bez tokenu: ponowne logowanie bez prompt=consent', len(G.logins)==n+1 and 'prompt' not in G.logins[-1], G.logins[-1])
        chk('po powrocie synchronizacja pobrała wydarzenie', 'Basen' in await titles(), await titles())

        # 5. Rozłączenie: potwierdzenie, anulowanie, rozłączenie
        await click('[data-a=gaskdisc]')
        chk('okno „Rozłączyć Kalendarz Google?”', await dlg('Rozłączyć Kalendarz Google?').count()==1)
        await pg.screenshot(path=shots('94')+'rozlaczenie.png')
        await click('[data-a=gdlgno]')
        chk('„Anuluj” zostawia połączenie', await dlg('Rozłączyć Kalendarz Google?').count()==0 and (await state())['on'] and not G.revoked)
        before=len(G.events)
        await click('[data-a=gaskdisc]'); await click('[data-a=gdisc]')
        chk('rozłączono: stan i komunikat', not (await state())['on'] and 'Rozłączono' in await msg() and 'Nie połączono' in await head.inner_text())
        chk('token unieważniony i usunięty', G.revoked==['atrapa-2'] and await pg.evaluate("localStorage.getItem('mylife.cal.tok')") is None, G.revoked)
        chk('nic nie usunięto w Google ani z zadań', len(G.events)==before and len(await titles())==4, (len(G.events), await titles()))

        # 6. Tylko wysyłanie
        await fresh()
        await add_task('Dentysta'); event('Spotkanie')
        await connect('send')
        chk('wysyłanie: wydarzenie z Google nie trafia do planera', await titles()==['Dentysta'], await titles())
        chk('wysyłanie: zadanie trafia do Google', sorted(e['summary'] for e in G.events.values())==['Dentysta','Spotkanie'] and G.count('POST')==1, G.count('POST'))
        chk('wysyłanie: kierunek na karcie', 'Wysyłanie zadań do Google' in await text('.gkv'))

        # 7. Tylko pobieranie
        await fresh()
        await add_task('Dentysta'); event('Spotkanie')
        await connect('get')
        chk('pobieranie: wydarzenie w planerze', await titles()==['Dentysta','Spotkanie'], await titles())
        chk('pobieranie: nic nie wysłano', G.count('POST')+G.count('PATCH')+G.count('DELETE')==0 and len(G.events)==1)
        chk('pobieranie: kierunek na karcie', 'Pobieranie wydarzeń z Google' in await text('.gkv'))

        # 8. Odmowa dostępu i nieprawidłowa odpowiedź logowania
        for result, part in (('access_denied','Nie zezwolono na dostęp'), ('bad_state','nieprawidłowa odpowiedź')):
            await fresh(); G.login=result
            await click('[data-a=gtog]'); await pg.fill('#gcid', CID); await click('[data-a=gaskconn]')
            await pg.click('[data-a=gconn]'); await done(part)
            chk(f'{result}: komunikat, bez połączenia i tokenu', not (await state())['on'] and await pg.evaluate("localStorage.getItem('mylife.cal.tok')") is None and not G.calls, await msg())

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
