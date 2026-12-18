# v85 (Finanse 1): po przeładowaniu na `#/fin/exp/cat` otwiera się zakładka „Kategorie” (a na `#/fin/exp` – „Lista”),
#   oraz testy akcji data-a Finansów, których dotąd nie sprawdzał żaden test (wg raportu run.py):
#   Wydatki (fhometoday, fecat), kategorie własne (fcatadd, fcatcolor, fcatdel), Poduszka (fclink, fcpick, fcremove),
#   Cele finansowe (fgdelask, fgdelno, fgdelyes), Planer (fpcopyno, fpqclear), Wynik (frinc, frdel),
#   Inwestycje (fvnav, fvhnav, fvedit, fvpick, fvgadd, fvgdel, fvdelask, fvdelno, fvdelyes, fvrdasset, fvrdclose), Majątek (fwaddtype, fwhf, fwtip).
#   Dane zmyślone; test nie zależy od dnia tygodnia ani od daty (daty liczone od dzisiejszej, bez założeń o dniu tygodnia).
from paths import ROOT, wait_port
import asyncio, subprocess, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9098','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9098)
U='http://localhost:9098/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        c=await b.new_context(viewport={'width':390,'height':844}, has_touch=True, is_mobile=True, service_workers='block')
        pg=await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        ev=pg.evaluate; w=lambda ms=150: pg.wait_for_timeout(ms)
        async def tap(sel): await pg.locator(sel).first.tap(); await w()
        n=lambda sel: pg.locator(sel).count()
        async def go(h, fresh=False):
            """wejście na adres: z aplikacji (zmiana hasza) albo jak po przeładowaniu"""
            if fresh: await pg.goto(U+h); await pg.reload(); await w(300)
            else: await pg.goto(U+'#/'); await w(100); await ev("h=>{location.hash=h}", h); await w(250)
        await pg.goto(U); await ev("localStorage.clear()"); await pg.reload(); await w(250)
        T=await ev("Core.todayKey()")
        # miesiąc poprzedni i ten sam dzień liczone bez zależności od dnia tygodnia
        ym=T[:7]; y,m=int(ym[:4]),int(ym[5:]); pm = f'{y-1}-12' if m==1 else f'{y}-{m-1:02d}'
        await ev("""()=>{ const T=Core.todayKey(); Fin.addItem('a','Konto',1000); Fin.addItem('a','Lokata',2000); Fin.addItem('l','Kredyt',300);
          Fin.addExpenses([{date:T,desc:'Zakupy dnia',amt:40,cat:'food'},{date:T,desc:'Autobus',amt:5,cat:'trans'}]);
          Fin.addIncome({date:T,desc:'Pensja',amt:5000,cat:Fin.ICATS[0].id});
          Fin.invSave({amt:100,goal:'ETF',d:T}); }""")
        # wpisy historii Majątku z różnych dni (wykres ma jeden punkt na dzień): pierwsze dwa cofnięte o 20 i 10 dni
        await ev("""()=>{ const k='mylife.fin.v1', d=JSON.parse(localStorage.getItem(k)); const sh=(n)=>{ const x=new Date(Core.todayKey()+'T12:00:00'); x.setDate(x.getDate()-n); return x.getFullYear()+'-'+String(x.getMonth()+1).padStart(2,'0')+'-'+String(x.getDate()).padStart(2,'0'); };
          d.worth.hist[0].d=sh(20); d.worth.hist[1].d=sh(10); localStorage.setItem(k,JSON.stringify(d)); }""")
        await pg.reload(); await w(300)
        ID=lambda nm: ev("nm=>Fin.items().find(i=>i.name===nm).id", nm)

        # ================= Finanse 1: przeładowanie =================
        await go('#/fin/exp/cat', True)
        chk('przeładowanie na #/fin/exp/cat: zakładka „Kategorie” (pasek okresu i przycisk trybu, bez dni listy)', await n('[data-a=feperiod]')>0 and await n('[data-a=fcatsopen]')>0 and await n('[data-a=feday]')==0)
        await go('#/fin/exp', True)
        chk('przeładowanie na #/fin/exp: zakładka „Lista” (dni listy, bez paska okresu)', await n('[data-a=feday]')>0 and await n('[data-a=feperiod]')==0)
        await go('#/fin/exp/cat')
        chk('wejście z aplikacji na #/fin/exp/cat: „Kategorie” (jak dotąd)', await n('[data-a=feperiod]')>0 and await n('[data-a=feday]')==0)
        await go('#/fin/plan', True)
        chk('przeładowanie na #/fin/plan nadal otwiera Planer', await n('[data-in=fin-plan]')>0)

        # ================= Wydatki: fhometoday, fecat =================
        await go('#/fin'); await tap('[data-a=fhometoday]')
        chk('fhometoday: Wydatki, zakładka „Lista”, dzisiejszy dzień rozwinięty', await ev("location.hash")=='#/fin/exp' and 'Zakupy dnia' in await pg.inner_text('main') and await n('[data-a=feperiod]')==0)
        await go('#/fin/exp/cat')
        e0=await pg.locator('[data-a=fecat]').first.get_attribute('aria-expanded'); await tap('[data-a=fecat]')
        e1=await pg.locator('[data-a=fecat]').first.get_attribute('aria-expanded'); await tap('[data-a=fecat]')
        e2=await pg.locator('[data-a=fecat]').first.get_attribute('aria-expanded')
        chk('fecat: rozwija i zwija składniki kategorii', e0=='false' and e1=='true' and e2=='false', (e0,e1,e2))

        # ================= Kategorie własne: fcatadd, fcatcolor, fcatdel =================
        await tap('[data-a=fcatsopen]'); await tap('[data-a=fcatmode][data-v=custom]')
        free=await ev("Fin.freeColors()"); col=await pg.locator('[data-a=fcatcolor]').nth(1).get_attribute('data-v')
        await tap('[data-a=fcatcolor] >> nth=1')
        await pg.fill('[data-in=fin-cat]','Kot'); await w(60); await tap('[data-a=fcatadd]')
        cc=await ev("Fin.customCats()")
        chk('fcatcolor + fcatadd: własna kategoria „Kot” w wybranym kolorze', len(cc)==1 and cc[0]['name']=='Kot' and cc[0]['color']==col, cc)
        await tap(f'[data-a=fcatdel][data-v="{cc[0]["id"]}"]')
        chk('fcatdel: kategoria usunięta od razu', await ev("Fin.customCats().length")==0)
        await tap('[data-a=fcatmode][data-v=default]'); await tap('[data-a=fcatsclose]')

        # ================= Poduszka: fclink, fcpick, fcremove =================
        await ev("Fin.setCushGoal(1000,6)"); await go('#/fin/cush')
        await tap('[data-a=fclink]')
        chk('fclink: okno „z Aktywów” z listą wolnych aktywów', await n('[data-a=fcpick]')==2, await n('[data-a=fcpick]'))
        aid=await ID('Konto'); await tap(f'[data-a=fcpick][data-v="{aid}"]')
        chk('fcpick: wybrane aktywo zaznaczone', await pg.locator(f'[data-a=fcpick][data-v="{aid}"]').get_attribute('aria-checked')=='true')
        await tap('[data-a=fcaddsave]')
        kid=await ev("Fin.cushComps()[0].k.id")
        chk('składnik dodany do Poduszki', await ev("Fin.cushComps().length")==1 and await ev("Fin.inCush(Fin.items().find(i=>i.name==='Konto').id)")==True)
        await tap(f'[data-a=fcedit][data-id="{kid}"]'); await tap('[data-a=fcremove]')
        chk('fcremove: składnik znika z Poduszki, aktywo zostaje w Majątku', await ev("Fin.cushComps().length")==0 and await ev("Fin.items().some(i=>i.name==='Konto')")==True)

        # ================= Cele finansowe: fgdelask, fgdelno, fgdelyes =================
        await ev("Fin.goalSave({name:'Auto',target:1000,saved:100})"); await go('#/fin/goals')
        await tap('[data-a=fgedit]'); await tap('[data-a=fgdelask]')
        chk('fgdelask: pytanie o usunięcie z nazwą celu', 'Usunąć cel „Auto”' in await pg.inner_text('main') and await n('[data-a=fgdelyes]')==1)
        await tap('[data-a=fgdelno]')
        chk('fgdelno: „Zostaw” zamyka pytanie, cel zostaje', await n('[data-a=fgdelyes]')==0 and await ev("Fin.goals().length")==1)
        await tap('[data-a=fgdelask]'); await tap('[data-a=fgdelyes]')
        chk('fgdelyes: cel usunięty, okno zamknięte', await ev("Fin.goals().length")==0 and await n('[data-a=fgsave]')==0)

        # ================= Planer: fpcopyno, fpqclear =================
        await ev("([pm,ym])=>{ Fin.planSet(pm,'food',200); Fin.planSet(ym,'food',100); }", [pm,ym]); await go('#/fin/plan')
        await tap('[data-a=fpcopy]')
        chk('fpcopy: pytanie o zastąpienie planu', await n('[data-a=fpcopyok]')==1)
        await tap('[data-a=fpcopyno]')
        chk('fpcopyno: „Anuluj” zamyka pytanie, plan bez zmian', await n('[data-a=fpcopyok]')==0 and await ev("(ym)=>Fin.planMonth(ym).food",ym)==100)
        await pg.fill('[data-in=fin-planq]','dom'); await w(150)
        chk('wpisana fraza zawęża listę kategorii', await n('.fprow:visible')<await n('.fprow'))
        await tap('[data-a=fpqclear]')
        chk('fpqclear: fraza wyczyszczona, pole ma fokus, cała lista wraca', await pg.input_value('[data-in=fin-planq]')=='' and await ev("document.activeElement.dataset.in")=='fin-planq' and await n('.fprow:visible')==await n('.fprow') and await n('[data-a=fpqclear]:visible')==0)

        # ================= Wynik: frinc, frdel =================
        await go('#/fin/result')
        chk('Przychody domyślnie rozwinięte', await pg.locator('[data-a=frinc]').get_attribute('aria-expanded')=='true' and 'Pensja' in await pg.inner_text('main'))
        await tap('[data-a=frinc]')
        chk('frinc: zwija listę przychodów', await pg.locator('[data-a=frinc]').get_attribute('aria-expanded')=='false' and await n('[data-a=frdel]')==0)
        await tap('[data-a=frinc]'); iid=await ev("Fin.incomes()[0].id"); await tap(f'[data-a=frdel][data-id="{iid}"]')
        chk('frdel: przychód usunięty z komunikatem i „Cofnij”', await ev("Fin.incomes().length")==0 and 'Usunięto: Pensja' in await pg.inner_text('main') and await n('[data-a=frundo]')==1)

        # ================= Inwestycje: fvnav, fvhnav, fvedit, fvpick, fvgadd, fvgdel, fvdel*, fvrdasset, fvrdclose =================
        await go('#/fin/inv')
        yr=int(T[:4]); lab=lambda: pg.locator('[data-a=fvnav]').first.locator('xpath=..').inner_text()
        chk('Statystyki: bieżący rok, „następny” wyłączony', str(yr) in await lab() and await pg.locator('[data-a=fvnav][data-d="1"]').is_disabled())
        await tap('[data-a=fvnav][data-d="-1"]')
        chk('fvnav: poprzedni rok (bez wpłat), potem z powrotem', str(yr-1) in await lab())
        await tap('[data-a=fvnav][data-d="1"]')
        chk('fvnav: następny rok wraca do bieżącego', str(yr) in await lab())
        await tap('[data-a=fvtab][data-v=hist]')
        hl=lambda: pg.locator('[data-a=fvhnav]').first.locator('xpath=..').inner_text()
        h0=await hl(); await tap('[data-a=fvhnav][data-d="-1"]'); h1=await hl()
        chk('fvhnav: poprzedni okres zmienia etykietę, następny wraca', h1!=h0, (h0,h1))
        await tap('[data-a=fvhnav][data-d="1"]'); chk('fvhnav: powrót do okresu ostatniej wpłaty', await hl()==h0)
        vid=await ev("Fin.invs()[0].id"); await tap(f'[data-a=fvedit][data-id="{vid}"]')
        chk('fvedit: okno edycji wpłaty z przyciskiem usuwania', await n('[data-a=fvsave]')==1 and await n('[data-a=fvdelask]')==1)
        await tap('[data-a=fvdd]'); await tap('[data-a=fvpick][data-v="Złoto"]')
        chk('fvpick: wybrany cel „Złoto” widoczny w oknie', await pg.locator('[data-a=fvdd]').first.inner_text()=='Złoto' or 'Złoto' in await pg.locator('[data-a=fvdd]').first.inner_text(), await pg.locator('[data-a=fvdd]').first.inner_text())
        await tap('[data-a=fvdd]'); await pg.fill('[data-in=fin-vcustom]','Fundusz X'); await w(80); await tap('[data-a=fvgadd]')
        chk('fvgadd: własny cel dodany do listy i wybrany', 'Fundusz X' in str(await ev("Fin.invGoalOpts()")) and 'Fundusz X' in await pg.locator('[data-a=fvdd]').first.inner_text(), await pg.locator('[data-a=fvdd]').first.inner_text())
        await tap('[data-a=fvdd]')
        await tap('[data-a=fvgdel][data-v="Fundusz X"]')
        chk('fvgdel: własny cel usunięty z listy', 'Fundusz X' not in str(await ev("Fin.invGoalOpts()")))
        await tap('[data-a=fvdelask]')
        chk('fvdelask: pytanie o usunięcie wpisu', await n('[data-a=fvdelyes]')==1)
        await tap('[data-a=fvdelno]')
        chk('fvdelno: „Zostaw” – wpis zostaje', await n('[data-a=fvdelyes]')==0 and await ev("Fin.invs().length")==1)
        await tap('[data-a=fvdelask]'); await tap('[data-a=fvdelyes]')
        chk('fvdelyes: wpłata usunięta, okno zamknięte', await ev("Fin.invs().length")==0 and await n('[data-a=fvsave]')==0)
        await ev("Fin.invSave({amt:100,goal:'ETF',d:Core.todayKey()})")
        await go('#/fin/inv'); await tap('[data-a=fvtab][data-v=roi]'); await tap('[data-a=fvrdnew]')
        bid=await ID('Lokata'); await tap(f'[data-a=fvrdasset][data-id="{bid}"]')
        chk('fvrdasset: wybrane aktywo zaznaczone', await pg.locator(f'[data-a=fvrdasset][data-id="{bid}"]').get_attribute('aria-checked')=='true')
        await tap('[data-a=fvrdclose]')
        chk('fvrdclose: okno zamknięte bez zapisu powiązania', await n('[data-a=fvrdasset]')==0 and await ev("Fin.retLinks().length")==0)

        # ================= Majątek: fwaddtype, fwhf, fwtip =================
        await go('#/fin/worth'); await tap('[data-a=fwaddopen]'); await tap('[data-a=fwaddtype][data-v=l]')
        chk('fwaddtype: wybrany rodzaj „Zobowiązanie”', await pg.locator('[data-a=fwaddtype][data-v=l]').get_attribute('aria-checked')=='true' and await pg.locator('[data-a=fwaddtype][data-v=a]').get_attribute('aria-checked')=='false')
        await pg.fill('[data-in=fin-wname]','Pożyczka'); await pg.fill('[data-in=fin-wval]','450'); await w(80); await tap('[data-a=fwaddsave]')
        chk('fwaddtype: zapisana pozycja jest zobowiązaniem', await ev("Fin.items().some(i=>i.name==='Pożyczka'&&i.type==='l'&&i.val===450)"))
        await ev("Fin.updateItem(Fin.items().find(i=>i.name==='Lokata').id, 2500)"); await go('#/fin/worth')
        bid=await ID('Lokata')
        if await pg.locator('[data-a=fwsec][data-v=h]').get_attribute('aria-expanded')!='true': await tap('[data-a=fwsec][data-v=h]')
        await tap(f'[data-a=fwhf][data-v="{bid}"]')
        chk('fwhf: filtr historii wg pozycji zaznaczony', await pg.locator(f'[data-a=fwhf][data-v="{bid}"]').get_attribute('aria-checked')=='true' and await pg.locator('[data-a=fwhf][data-v=all]').get_attribute('aria-checked')=='false')
        await tap('[data-a=fwhf][data-v=all]')
        chk('fwhf: „Wszystkie” przywraca filtr', await pg.locator('[data-a=fwhf][data-v=all]').get_attribute('aria-checked')=='true')
        nd=await n('[data-a=fwtip]')
        chk('wykres historii ma co najmniej 3 punkty (3 różne dni)', nd>=3, nd)
        await tap('[data-a=fwtip][data-i="0"]')
        chk('fwtip: dotknięcie punktu wykresu zaznacza go (a ostatni przestaje być zaznaczony)', 'on' in (await pg.locator('[data-a=fwtip][data-i="0"]').get_attribute('class')).split() and 'on' not in (await pg.locator(f'[data-a=fwtip][data-i="{nd-1}"]').get_attribute('class')).split())
        chk('bez błędów strony', not errs, errs)
        await b.close()
asyncio.run(main()); srv.kill()
print('RAZEM OK', ok[0], 'FAIL', ok[1])
if ok[1]: sys.exit(1)
