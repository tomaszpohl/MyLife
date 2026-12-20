# v88 (Platforma 11–12): dotąd nietestowane akcje data-a – Nawyki (hbday, hfday, hfdelno, hqopen), Cele (gfdue, gfdelno, gfull,
#   gmsdueclr, gsteptog, gstepdel), Pasek skrótów (scgo, sccatclose) i Ustawienia (askload, bktoggle, bkok). Dane zmyślone,
#   daty ustalone jawnie (bez zależności od dnia tygodnia i od daty).
from paths import ROOT, wait_port, stab
import asyncio, subprocess, sys, json
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9105','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9105)
U='http://localhost:9105/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if (x!='' and not c) else '')

def goal(i, name, extra=None):
    g={'id':i,'name':name,'color':'#38D6C0','status':'active','ms':[]}
    g.update(extra or {}); return g

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        c=await b.new_context(viewport={'width':390,'height':844}, service_workers='block')
        pg=await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        ev=pg.evaluate; w=lambda ms=250: pg.wait_for_timeout(ms)
        async def go(h): await pg.goto(U+h); await w(350)
        await pg.goto(U); await ev("localStorage.clear()"); await pg.reload(); await w(300)

        # ---- Nawyki ----
        await ev("""()=>{ Habits.upsert({name:'Woda', days:[], color:'#C8E26B', sync:false, goal:2, unit:'l'}); }""")
        hid = await ev("()=>Habits.exportData().list[0].id")
        await go('#/habits')
        ks = await ev("()=>[...document.querySelectorAll('[data-a=hbday]')].map(e=>e.dataset.k)")
        other = [x for x in ks if x != await ev("()=>Core.todayKey()")][0]
        await pg.click(f'[data-a=hbday][data-k="{other}"]'); await w()
        chk('hbday: dotknięty dzień jest zaznaczony', await ev("(k)=>document.querySelector('[data-a=hbday][data-k=\"'+k+'\"]').getAttribute('aria-pressed')", other)=='true')
        pick = await ev("()=>Core.todayKey()")
        await pg.click(f'[data-a=hbday][data-k="{pick}"]'); await w()
        chk('hbday: dotknięty dzień jest zaznaczony', await ev("(k)=>document.querySelector('[data-a=hbday][data-k=\"'+k+'\"]').getAttribute('aria-pressed')", pick)=='true')
        await pg.click('[data-a=hqopen]'); await w()
        chk('hqopen: otwiera okno wpisu ilości', await ev("()=>!!document.querySelector('[data-a=hqclose]')"))
        await pg.click('[data-a=hqclose]'); await w()
        chk('hqclose: okno się zamyka', await ev("()=>!document.querySelector('[data-a=hqclose]')"))
        await go('#/habits/edit/new')
        await pg.click('[data-a=hfmode][data-v=days]'); await w()
        before = await ev("()=>document.querySelector('[data-a=hfday][data-v=\"6\"]').getAttribute('aria-pressed')")
        await pg.click('[data-a=hfday][data-v="6"]'); await w()
        after = await ev("()=>document.querySelector('[data-a=hfday][data-v=\"6\"]').getAttribute('aria-pressed')")
        chk('hfday: dotknięcie zmienia zaznaczenie dnia tygodnia', before!=after, (before, after))
        await go('#/habits/edit/'+str(hid))
        await pg.click('[data-a=hfdelask]'); await w()
        chk('hfdelask: pokazuje pytanie o usunięcie', await ev("()=>!!document.querySelector('[data-a=hfdelno]')"))
        await pg.click('[data-a=hfdelno]'); await w()
        chk('hfdelno: anuluje usuwanie, nawyk zostaje', await ev("()=>!document.querySelector('[data-a=hfdelno]')") and await ev("()=>Habits.exportData().list.length")==1)

        # ---- Cele ----
        ms = [{'id':11,'name':'Kamień','due':'2031-03-01','done':False,'steps':[{'id':21,'name':'Krok pierwszy','done':False},{'id':22,'name':'Krok drugi','done':False}]}]
        gs = [goal(1,'Cel testowy',{'ms':ms})] + [goal(i,'Cel %d'%i) for i in range(2,6)]
        await ev("(gs)=>{ localStorage.setItem('mylife.goals.v1', JSON.stringify({version:1,next:30,goals:gs})); Goals.reload(); }", gs)
        await go('#/goals')
        chk('gfull: przy 5 aktywnych celach jest przycisk limitu', await ev("()=>!!document.querySelector('[data-a=gfull]')"))
        await pg.dispatch_event('[data-a=gfull]','click'); await w()
        chk('gfull: pokazuje komunikat o limicie i zostaje na liście', await ev("()=>/limit/i.test(document.body.innerText)") and '#/goals' in pg.url)
        await go('#/goals/g/1')
        await pg.click('[data-a=gmsopen][data-id="11"]'); await w()
        await pg.click('[data-a=gsteptog][data-id="21"]'); await w()
        chk('gsteptog: krok zaznaczony', await ev("()=>document.querySelector('[data-a=gsteptog][data-id=\"21\"]').getAttribute('aria-checked')")=='true')
        await pg.click('[data-a=gsteptog][data-id="21"]'); await w()
        chk('gsteptog: drugie dotknięcie cofa zaznaczenie', await ev("()=>document.querySelector('[data-a=gsteptog][data-id=\"21\"]').getAttribute('aria-checked')")=='false')
        await pg.click('[data-a=gmsedit][data-id="11"]'); await w()
        chk('gmsdueclr: kamień ma termin', await ev("()=>!!document.querySelector('[data-a=gmsdueclr]')"))
        await pg.click('[data-a=gmsdueclr]'); await w()
        chk('gmsdueclr: termin usunięty z formularza', await ev("()=>!document.querySelector('[data-a=gmsdueclr]')"))
        await pg.click('[data-a=gstepdel][data-id="22"]'); await w()
        chk('gstepdel: krok usunięty z formularza kamienia', await ev("()=>!document.querySelector('[data-a=gstepdel][data-id=\"22\"]') && !!document.querySelector('[data-a=gstepdel][data-id=\"21\"]')"))
        await go('#/goals/edit/1')
        a = await ev("()=>document.querySelector('[data-a=gfdue]').getAttribute('aria-checked')")
        await pg.click('[data-a=gfdue]'); await w()
        b2 = await ev("()=>document.querySelector('[data-a=gfdue]').getAttribute('aria-checked')")
        chk('gfdue: przełącza termin celu', a!=b2, (a,b2))
        await pg.click('[data-a=gfdelask]'); await w()
        await pg.click('[data-a=gfdelno]'); await w()
        chk('gfdelno: anuluje usuwanie celu, cel zostaje', await ev("()=>!document.querySelector('[data-a=gfdelno]')") and await ev("()=>Goals.exportData().goals.length")==5)

        # ---- Pasek skrótów ----
        await ev("()=>{ localStorage.removeItem('mylife.shortcuts.v1'); Shortcuts.load(); Shortcuts.add(SearchUI.keyOf(SearchUI.FUNCS[1])); }")
        await go('#/')
        k = await ev("()=>{ const e=document.querySelector('[data-a=scgo]'); return e && e.dataset.k; }")
        chk('pasek skrótów na ekranie głównym ma skrót', bool(k), k)
        await pg.click('[data-a=scgo]'); await w(500)
        chk('scgo: skrót prowadzi do funkcji (adres się zmienił)', pg.url.endswith('#/today'), pg.url)
        await go('#/shortcuts')
        await pg.click('[data-a=scaddopen]'); await w()
        chk('scaddopen: otwiera katalog', await ev("()=>!!document.querySelector('[data-a=sccatclose]')"))
        await pg.click('[data-a=sccatclose]'); await w()
        chk('sccatclose: „Gotowe” zamyka katalog', await ev("()=>!document.querySelector('[data-a=sccatclose]')"))

        # ---- Ustawienia: wybór modułów przy wczytaniu ----
        await go('#/settings'); await stab(pg,'dat')
        await pg.click('[data-a=askload]'); await w()
        n0 = await ev("()=>[...document.querySelectorAll('[data-a=bktoggle]')].filter(e=>e.getAttribute('aria-checked')==='true').length")
        tot = await ev("()=>document.querySelectorAll('[data-a=bktoggle]').length")
        chk('askload: okno wyboru zakresu, domyślnie wszystko', tot>=7 and n0==tot, (n0,tot))
        await pg.click('[data-a=bktoggle][data-k=habits]'); await w()
        chk('bktoggle: dotknięcie odznacza moduł', await ev("()=>document.querySelector('[data-a=bktoggle][data-k=habits]').getAttribute('aria-checked')")=='false')
        await pg.click('[data-a=bktoggle][data-k=habits]'); await w()
        chk('bktoggle: drugie dotknięcie zaznacza go z powrotem', await ev("()=>document.querySelector('[data-a=bktoggle][data-k=habits]').getAttribute('aria-checked')")=='true')
        async with pg.expect_file_chooser() as fc:
            await pg.click('[data-a=bkok]')
        chooser = await fc.value
        chk('bkok (wczytanie): otwiera wybór pliku', chooser is not None)
        chk('brak błędów JS', not errs, errs)
        await c.close(); await b.close()
try: asyncio.run(main())
except Exception:
    import traceback; traceback.print_exc(); chk('test przerwany wyjątkiem', False)
finally: srv.terminate()
print('WYNIK', ok); sys.exit(1 if ok[1] else 0)
