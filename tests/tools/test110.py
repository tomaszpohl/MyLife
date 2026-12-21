# v94 (Finanse 1): kwoty ujemne w Finansach na czerwono (#FF9C8A = --danger), tylko kolor tekstu.
#   Stare dane (bez migracji): ujemny majątek netto, ujemny wynik miesiąca, stara pozycja Majątku z ujemną wartością.
#   Miejsca: ekran główny Finansów (kwota „Majątek netto”, cała linia „… od poprzedniej aktualizacji”, wiersze „Majątek” i „Wynik finansowy” w „Funkcjach”),
#   Majątek (karta, wiersz pozycji, „Historia zmian”, podgląd w oknie „Zaktualizuj” także po wpisaniu nowej kwoty).
#   Bez koloru: wartości dodatnie i zerowe, dymek wykresu, reszta napisu „w tym miesiącu”, różnica w nawiasie podglądu.
#   Dane zmyślone; test nie zależy od dnia tygodnia ani od daty (daty względem „dziś”). Nowych akcji data-a brak.
from paths import ROOT, wait_port
import asyncio, datetime, subprocess, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9110','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9110)
U='http://localhost:9110/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')
RED='rgb(255, 156, 138)'
t=datetime.date.today(); dk=lambda n:(t-datetime.timedelta(days=n)).isoformat()
def data(neg):
    items=[{'id':'w1','type':'a','name':'Konto','val':800},{'id':'w3','type':'l','name':'Kredyt','val':4500 if neg else 300}]
    if neg: items.insert(1,{'id':'w2','type':'a','name':'Stary debet','val':-50})
    hist=[{'d':dk(6),'net':800,'note':'Dodano aktywo: Konto'},{'d':dk(3),'net':-3700 if neg else 1000,'note':'Dodano zobowiązanie: Kredyt'}]
    if neg: hist.append({'d':dk(1),'net':-3750,'note':'Stary wpis'})
    return {'version':1,'exp':[{'id':'e1','date':t.isoformat(),'desc':'Zakupy','amt':1500 if neg else 100,'cat':'food'}],
            'inc':[{'id':'i1','date':t.isoformat(),'cat':'sal','desc':'Zlecenie','amt':300}],
            'worth':{'items':items,'hist':hist},'cats':{'mode':'default','custom':[]},'cush':{'monthly':0,'months':6,'items':[]},'goals':[],'inv':[],'invGoals':[]}

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        c=await b.new_context(viewport={'width':390,'height':1200}, has_touch=True, is_mobile=True, service_workers='block')
        pg=await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        ev=pg.evaluate; w=lambda ms=150: pg.wait_for_timeout(ms)
        col=lambda sel: ev("s=>{const e=document.querySelector(s); return e?getComputedStyle(e).color:null}", sel)
        async def seed(d):
            await pg.goto(U); await ev("d=>localStorage.setItem('mylife.fin.v1',JSON.stringify(d))", d); await pg.reload(); await w(300)
        async def go(h): await ev("h=>{location.hash=h}", h); await w(300)

        # ============ dane ujemne ============
        await seed(data(True)); await go('#/fin')
        chk('Finanse: kwota „Majątek netto” (−3 750,00 zł) na czerwono', await col('a.dcard.gold .fbig')==RED, await pg.inner_text('a.dcard.gold .fbig'))
        chk('Finanse: cała linia „… od poprzedniej aktualizacji” na czerwono (zmiana ujemna)', await col('a.dcard.gold > div.u-fs13')==RED, await pg.inner_text('a.dcard.gold > div.u-fs13'))
        chk('„Funkcje” → Majątek: kwota na czerwono', await col('a.frowfn[href="#/fin/worth"] .s span')==RED)
        chk('„Funkcje” → Wynik finansowy: kwota na czerwono, „w tym miesiącu” bez koloru', await col('a.frowfn[href="#/fin/result"] .s span')==RED and await col('a.frowfn[href="#/fin/result"] .s')!=RED and 'w tym miesiącu' in await pg.inner_text('a.frowfn[href="#/fin/result"] .s'), await pg.inner_text('a.frowfn[href="#/fin/result"] .s'))
        chk('karta miesiąca: Wynik nadal czerwony', await ev("()=>{const e=[...document.querySelectorAll('.f3 > div')].find(x=>x.textContent.includes('Wynik')); return getComputedStyle(e.querySelector('b')).color}")==RED)
        chk('wiersze „Wydatki” w „Funkcjach” bez koloru ostrzegawczego', await col('a.frowfn[href="#/fin/exp"] .s')!=RED)

        await go('#/fin/worth')
        chk('Majątek: karta (kwota netto) na czerwono', await col('.dcard.gold .fbig')==RED, await pg.inner_text('.dcard.gold .fbig'))
        await pg.click('[data-a=fwsec][data-v=a]'); await w(); await pg.click('[data-a=fwsec][data-v=h]'); await w()
        rows=await ev("()=>[...document.querySelectorAll('.wrow .fitem')].map(e=>[e.querySelector('.u-f-1').textContent, getComputedStyle(e.querySelector('b')).color])")
        d=dict(rows)
        chk('Aktywa: stara pozycja z wartością −50,00 zł na czerwono, „Konto” bez koloru', d.get('Stary debet')==RED and d.get('Konto')!=RED, rows)
        hist=await ev("()=>[...document.querySelectorAll('.frow.u-minh56')].map(e=>[e.querySelector('.ft span').textContent, e.querySelector('b').textContent, getComputedStyle(e.querySelector('b')).color])")
        chk('Historia zmian: ujemny netto na czerwono, dodatni (800,00 zł) bez koloru', len(hist)==3 and all((h[2]==RED)==(h[1].startswith('−')) for h in hist) and sum(h[2]==RED for h in hist)==2, hist)
        chk('dymek wykresu bez zmian (nie czerwony)', await col('.wtip.pt .v')!=RED)
        # okno „Zaktualizuj”
        await pg.click('.wrow .fitem'); await w(200)
        await pg.fill('input[data-in="fin-wedit"]','100'); await w(200)
        pv=await ev("()=>{const e=document.querySelector('[data-pv]'); const s=e.querySelector('span'); return [e.textContent, s&&s.textContent, s&&getComputedStyle(s).color, getComputedStyle(e).color]}")
        chk('podgląd po wpisaniu kwoty: tylko „−… zł” netto na czerwono, nawias bez koloru', pv[1] and pv[1].startswith('−') and pv[2]==RED and pv[3]!=RED and pv[0].endswith(')'), pv)
        await pg.fill('input[data-in="fin-wedit"]','9000'); await w(200)
        pv=await ev("()=>{const e=document.querySelector('[data-pv]'); return [e.textContent, e.querySelectorAll('span').length]}")
        chk('podgląd dodatniego netto: bez czerwonego fragmentu', pv[1]==0 and 'Majątek netto po zmianie:' in pv[0], pv)

        # ============ dane dodatnie: bez zmian ============
        await seed(data(False)); await go('#/fin')
        chk('dodatnie: kwota „Majątek netto” nie jest czerwona, bez stylu w linii', await col('a.dcard.gold .fbig')!=RED and await ev("()=>!document.querySelector('a.dcard.gold .fbig').hasAttribute('style')"))
        chk('dodatnie: linia zmiany (zmiana dodatnia) i wiersze „Funkcji” bez czerwonego', await col('a.dcard.gold > div.u-fs13')!=RED and await ev("()=>!document.querySelector('a.frowfn[href=\"#/fin/worth\"] .s span') && !document.querySelector('a.frowfn[href=\"#/fin/result\"] .s span')"))
        await go('#/fin/worth')
        chk('Majątek dodatni: karta bez koloru ostrzegawczego', await col('.dcard.gold .fbig')!=RED)
        # zero: bez koloru
        z=data(False); z['worth']['items']=[{'id':'w1','type':'a','name':'Konto','val':0}]; z['worth']['hist']=[{'d':dk(1),'net':0,'note':'Dodano aktywo: Konto'}]
        await seed(z); await go('#/fin')
        chk('zero: bez czerwonego', await col('a.dcard.gold .fbig')!=RED)
        chk('brak błędów JS', not errs, errs)
        await b.close()
    srv.terminate()
    print('WYNIK', ok)
    if ok[1]: sys.exit(1)
asyncio.run(main())
