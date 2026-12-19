# v88 (Platforma 11): przypomnienie o kopii danych – notka na ekranie głównym (po 30 dniach od ostatniej kopii albo od pierwszego
#   zauważenia danych bez kopii), „Później” na 7 dni, ostrzeżenie w Ustawieniach, bez notki dla pustej aplikacji, klucz poza kopią.
#   Daty liczone od dzisiejszej (bez zależności od dnia tygodnia).
from paths import ROOT, wait_port
import asyncio, subprocess, sys, json
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9107','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9107)
U='http://localhost:9107/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if (x!='' and not c) else '')
KEY='mylife.bkremind.v1'

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        c=await b.new_context(viewport={'width':390,'height':844}, service_workers='block', accept_downloads=True)
        pg=await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        ev=pg.evaluate; w=lambda ms=250: pg.wait_for_timeout(ms)
        async def home():
            await pg.goto(U+'#/settings'); await w(150); await pg.goto(U+'#/'); await pg.reload(); await w(350)
        note = lambda: ev("()=>{ const e=document.querySelector('.bknote'); return e ? e.innerText : ''; }")
        day = lambda n: ev("(n)=>Core.addDays(Core.todayKey(), n)", n)
        await pg.goto(U); await ev("localStorage.clear()"); await pg.reload(); await w(300)
        T = await ev("()=>Core.todayKey()")
        # 1. pusta aplikacja: bez notki, bez ostrzeżenia, bez zapisu klucza
        await ev("()=>localStorage.setItem('mylive.lastBackup', Core.addDays(Core.todayKey(), -90))")
        await home()
        chk('pusta aplikacja: brak notki mimo starej kopii', await note()=='')
        await pg.goto(U+'#/settings'); await w(300)
        chk('pusta aplikacja: brak przycisku ostrzeżenia w Ustawieniach', await ev("()=>!document.querySelector('[data-a=bkset]')"))
        # 2. dane są, kopii nigdy nie było: najpierw brak notki, zapamiętany dzień pierwszego zauważenia
        await ev("()=>{ localStorage.removeItem('mylive.lastBackup'); const t=Core.blankTask(Core.todayKey()); t.title='Zadanie'; Core.upsert(t); }")
        await home()
        chk('dane bez kopii: pierwszego dnia bez notki', await note()=='')
        st = json.loads(await ev("()=>localStorage.getItem('mylife.bkremind.v1')") or '{}')
        chk('zapamiętany dzień pierwszego zauważenia danych bez kopii', st.get('first')==T, st)
        # 29 dni: bez notki; 30 dni: notka „Nie masz kopii danych”
        await ev("(d)=>localStorage.setItem('mylife.bkremind.v1', JSON.stringify({first:d}))", await day(-29)); await home()
        chk('bez kopii od 29 dni: bez notki', await note()=='')
        await ev("(d)=>localStorage.setItem('mylife.bkremind.v1', JSON.stringify({first:d}))", await day(-30)); await home()
        t = await note()
        chk('bez kopii od 30 dni: notka „Nie masz kopii danych…”', 'Czas na kopię danych' in t and 'Nie masz kopii danych. Zapisz ją, zanim zmienisz telefon.' in t, t)
        chk('notka jest między paskiem skrótów/nagłówkiem a kartą „Dziś”', await ev("()=>{ const n=document.querySelector('.bknote'), d=document.querySelector('.tdcard'); return !!n && !!d && (n.compareDocumentPosition(d) & Node.DOCUMENT_POSITION_FOLLOWING)>0; }"))
        chk('przyciski notki mają co najmniej 44 px wysokości', await ev("()=>[...document.querySelectorAll('.bknote button')].every(e=>e.getBoundingClientRect().height>=44)"))
        # 3. Później: ukrywa na 7 dni, po przeładowaniu dalej ukryta, po upływie wraca
        await pg.click('[data-a=bklater]'); await w()
        chk('„Później”: notka znika', await note()=='')
        st = json.loads(await ev("()=>localStorage.getItem('mylife.bkremind.v1')"))
        chk('„Później”: odłożenie o 7 dni', st.get('snooze')==await day(7), st)
        await pg.reload(); await w(350)
        chk('po przeładowaniu notka dalej schowana', await note()=='')
        st['snooze']=await day(0); await ev("(s)=>localStorage.setItem('mylife.bkremind.v1', JSON.stringify(s))", st); await home()
        chk('po upływie odłożenia notka wraca', 'Nie masz kopii danych' in await note())
        # 4. Ustawienia: ostrzeżenie mimo odłożenia, przycisk otwiera wybór zakresu zapisu
        st['snooze']=await day(5); await ev("(s)=>localStorage.setItem('mylife.bkremind.v1', JSON.stringify(s))", st)
        await pg.goto(U+'#/settings'); await w(300)
        txt = await pg.inner_text('#app')
        chk('Ustawienia: „Ostatnia kopia” = brak, ostrzeżenie widoczne mimo odłożenia', await ev("()=>{ const e=document.querySelector('.kv .bad'); return !!e && e.innerText==='brak' && !!document.querySelector('[data-a=bkset]'); }"))
        await pg.click('[data-a=bkset]'); await w(300)
        chk('„Zapisz kopię danych”: otwiera wybór zakresu zapisu', await ev("()=>!!document.querySelector('.bkpick [data-a=bkok]') && document.querySelector('.bkpick [data-a=bkok]').innerText==='Zapisz kopię'"))
        # 5. Zapis kopii: ostrzeżenie i notka znikają
        async with pg.expect_download() as dl: await pg.click('.bkpick [data-a=bkok]')
        await dl.value; await w(300)
        chk('po zapisie kopii: „Ostatnia kopia” = dziś, bez ostrzeżenia', await ev("()=>{ const k=[...document.querySelectorAll('.kv')].find(e=>e.innerText.startsWith('Ostatnia kopia')); return !!k && k.innerText.includes('dziś') && !document.querySelector('[data-a=bkset]'); }"))
        await home(); chk('po zapisie kopii: bez notki', await note()=='')
        # 6. Stara kopia: 29 dni – bez notki; 34 dni – notka z liczbą dni
        await ev("(d)=>{ localStorage.setItem('mylive.lastBackup', d); localStorage.removeItem('mylife.bkremind.v1'); }", await day(-29)); await home()
        chk('kopia sprzed 29 dni: bez notki', await note()=='')
        await ev("(d)=>localStorage.setItem('mylive.lastBackup', d)", await day(-30)); await home()
        chk('kopia sprzed 30 dni: notka', 'Ostatnia kopia: 30 dni temu. Zapisz nową w Ustawieniach.' in await note(), await note())
        await ev("(d)=>localStorage.setItem('mylive.lastBackup', d)", await day(-34)); await home()
        chk('kopia sprzed 34 dni: „34 dni temu”', 'Ostatnia kopia: 34 dni temu.' in await note(), await note())
        # 7. „Zapisz kopię” w notce: Ustawienia z oknem zapisu, karta „Kopia danych” w widoku
        await pg.click('.bknote [data-a=bkhome]'); await w(700)
        chk('„Zapisz kopię” w notce: Ustawienia z wyborem zakresu zapisu', pg.url.endswith('#/settings') and await ev("()=>!!document.querySelector('.bkpick [data-a=bkok]')"), pg.url)
        chk('karta „Kopia danych” jest w widoku', await ev("()=>{ const r=document.getElementById('bkcard').getBoundingClientRect(); return r.top < innerHeight && r.bottom > 0; }"))
        chk('Ustawienia: „34 dni temu” w kolorze ostrzeżenia', await ev("()=>{ const e=document.querySelector('.kv .bad'); return !!e && e.innerText==='34 dni temu'; }"))
        # 8. Klucz poza kopią
        mods = await ev("()=>JSON.stringify({a:Core.exportData(), b:Habits.exportData(), c:Goals.exportData(), d:Shortcuts.exportData()})")
        chk('klucz przypomnienia nie wchodzi do kopii', 'bkremind' not in mods and 'snooze' not in mods)
        chk('brak błędów JS', not errs, errs)
        await c.close(); await b.close()
try: asyncio.run(main())
except Exception:
    import traceback; traceback.print_exc(); chk('test przerwany wyjątkiem', False)
finally: srv.terminate()
print('WYNIK', ok); sys.exit(1 if ok[1] else 0)
