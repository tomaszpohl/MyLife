# v70: test N18 + N19 – Dieta: granice aktywności w Dzienniku i ostrzeżenie przy imporcie tego samego jadłospisu (zakres: claude/spec/dieta.md, punkt 9). Dane zmyślone.
#   N18: czas 1–600 min (liczba całkowita) albo puste, dystans 0,1–999,9 km albo puste; 0 to błąd; wpis do 2 miejsc, zapis zaokrąglony do 0,1 km;
#        stary wpis z niezmienionym polem jest przyjmowany.
#   N19: okno „Taki jadłospis już jest” po odczycie PDF, przed „Pierwszym dniem diety”; duplikat po treści dni; usunięte jadłospisy się nie liczą.
# Test nie zależy od dnia tygodnia ani od daty: wpisy trafiają na „dziś” czytane z aplikacji, a sprawdzenia nie porównują dat.
from paths import PDF, ROOT, shots, wait_port, stab
import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8986','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8986)
U='http://localhost:8986/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(200)
        ev=pg.evaluate; w=lambda ms=90: pg.wait_for_timeout(ms)
        txt=lambda sel: pg.inner_text(sel)
        vis=lambda sel: pg.is_visible(sel)
        cls=lambda sel: ev("(s)=>document.querySelector(s).className", sel)
        blur=lambda: ev("document.activeElement && document.activeElement.blur()")
        acts=lambda: ev("Diet.jday(Core.todayKey()).acts.map(a=>[a.name,a.min,a.km])")

        # ================= N18: aktywność =================
        await pg.goto(U+'#/diet/journal'); await w(250)
        NM='[data-in=diet-actname]'; MN='[data-in=diet-actmin]'; KM='[data-in=diet-actkm]'
        await pg.fill(NM,'Bieg'); await w(40)
        await pg.fill(MN,'4,5'); await pg.fill(KM,'5,255'); await w(80)
        m=await txt('#actmsg')
        chk('Czas „4,5”: komunikat formatu', 'Czas: liczba całkowita minut (np. 45).' in m and 'fmtbad' in await cls(MN), m)
        chk('Dystans „5,255”: komunikat formatu (do 2 miejsc, zaokrąglenie do 0,1)', 'Dystans: cyfry, ewentualnie przecinek i do 2 miejsc po przecinku (np. 5,25). Zapisze się zaokrąglony do 0,1 km.' in m and 'fmtbad' in await cls(KM))
        await blur(); await w(100); await pg.click('[data-a=djactadd]', force=True); await w(100)
        chk('Zły zapis: wpis nie powstaje', await acts()==[], await acts())
        await pg.fill(MN,'0'); await pg.fill(KM,'0'); await w(80); m=await txt('#actmsg')
        chk('0 w czasie i dystansie to błąd (komunikaty zakresu)', 'Czas: 1–600 min (puste = brak).' in m and 'Dystans: 0,1–999,9 km (puste = brak).' in m, m)
        await pg.fill(MN,'601'); await pg.fill(KM,'1000'); await w(80)
        chk('601 min i 1000 km – poza zakresem', 'Czas: 1–600 min' in await txt('#actmsg') and 'Dystans: 0,1–999,9 km' in await txt('#actmsg'))
        await pg.fill(KM,'0,04'); await w(80)
        chk('0,04 km – poniżej 0,1 (sprawdzane na wpisanej wartości)', 'Dystans: 0,1–999,9 km' in await txt('#actmsg'))
        await pg.fill(KM,'999,95'); await w(80)
        chk('999,95 km – powyżej 999,9', 'Dystans: 0,1–999,9 km' in await txt('#actmsg'))
        chk('przycisk dodawania wygląda na nieaktywny przy błędzie', 'off' in await ev("document.querySelector('[data-a=djactadd]').className"))
        await pg.fill(MN,'600'); await pg.fill(KM,'999,9'); await w(80)
        chk('600 min i 999,9 km – granice przyjęte, bez komunikatu', not await vis('#actmsg') and 'fmtbad' not in await cls(MN) and 'fmtbad' not in await cls(KM))
        await pg.fill(MN,'45'); await pg.fill(KM,'5,25'); await w(80); await blur(); await w(100)
        await pg.click('[data-a=djactadd]'); await w(150)
        chk('Poprawny wpis: czas 45, dystans zaokrąglony do 0,1 km (5,25 → 5,3)', await acts()==[['Bieg',45,5.3]], await acts())
        # same pole puste = brak (tylko rodzaj)
        await pg.fill(NM,'Spacer'); await w(60); await pg.click('[data-a=djactadd]'); await w(150)
        chk('Puste pola czasu i dystansu: wpis z samym rodzajem', ['Spacer',0,0] in await acts(), await acts())
        # stary wpis (np. 700 min i 5,25 km): niezmienione pola są przyjmowane, zmiana podlega regułom
        await ev("Diet.addActivity(Core.todayKey(),'Stary',700,5.25)"); await pg.goto(U+'#/'); await w(150); await pg.goto(U+'#/diet/journal'); await w(250)
        ids=await ev("Diet.jday(Core.todayKey()).acts.filter(a=>a.name==='Stary').map(a=>a.id)")
        await pg.click(f'[data-a=djacted][data-id="{ids[0]}"]'); await w(100)
        chk('Stary wpis w edycji: pola wczytane, bez komunikatu', await pg.input_value(MN)=='700' and await pg.input_value(KM)=='5,25' and not await vis('#actmsg'))
        await pg.fill(NM,'Stary 2'); await w(60); await blur(); await w(100); await pg.click('[data-a=djactadd]'); await w(150)
        chk('Stary wpis: zmiana nazwy zapisuje się, czas i dystans bez zmian', ['Stary 2',700,5.25] in await acts(), await acts())
        await pg.click(f'[data-a=djacted][data-id="{ids[0]}"]'); await pg.fill(MN,'701'); await w(80)
        chk('Stary wpis: zmieniony czas podlega granicom', 'Czas: 1–600 min' in await txt('#actmsg'))
        await pg.fill(MN,'700'); await w(80)
        chk('Stary wpis: powrót do pierwotnej wartości jest przyjmowany', not await vis('#actmsg'))

        # ================= N19: duplikat jadłospisu =================
        async def imp():
            await pg.goto(U+'#/settings'); await w(150); await stab(pg,'dat')
            if await pg.locator('[data-a=dpickpdf]').count()==0: await pg.click('[data-a=dsetgroup]')
            async with pg.expect_file_chooser() as fc: await pg.click('[data-a=dpickpdf]')
            await (await fc.value).set_files(PDF); await pg.click('[data-a=dimport]'); await pg.wait_for_selector('.modal-wrap', timeout=60000); await w(100)
        lab=lambda: pg.get_attribute('.modal-wrap','aria-label')
        nm=lambda: ev("Diet.menus().length")
        async def finish():
            await pg.click('[data-a=dfirstok]'); await w(150)
            if await pg.locator('[data-a=dsimok]').count(): await pg.click('[data-a=dsimok]'); await w(150)
        await imp()
        chk('Pierwszy import: bez ostrzeżenia – od razu „Pierwszy dzień diety”', await lab()=='Pierwszy dzień diety')
        await finish()
        chk('Pierwszy import: jadłospis dodany', await nm()==1)
        name=await ev("Diet.menus()[0].name")
        await imp()
        chk('Ten sam plik drugi raz: okno „Taki jadłospis już jest”', await lab()=='Taki jadłospis już jest')
        t=await txt('.modal-wrap .modal')
        chk('Okno: nazwa istniejącego jadłospisu i jego status', name in t and '(nieaktywny)' in t and 'Dodać drugi taki sam?' in t, t)
        await pg.click('[data-a=ddupcancel]'); await w(120)
        chk('Anuluj: import kończy się bez zmian, okna nie ma', await nm()==1 and await pg.locator('.modal-wrap').count()==0)
        await imp(); await pg.click('[data-a=ddupok]'); await w(100)
        chk('„Dodaj mimo to”: dalej okno „Pierwszy dzień diety”', await lab()=='Pierwszy dzień diety')
        await finish()
        chk('„Dodaj mimo to”: powstają dwa jadłospisy', await nm()==2)
        # jadłospis aktywny (aktualny) też jest rozpoznawany
        await ev("Diet.activate(Diet.menus()[0].id, Core.addDays(Core.todayKey(),-1))")
        await imp(); t=await txt('.modal-wrap .modal')
        chk('Okno rozpoznaje też jadłospis aktualny', await lab()=='Taki jadłospis już jest' and 'aktualny' in t, t)
        await pg.click('[data-a=ddupcancel]'); await w(100)
        # usunięte jadłospisy się nie liczą (czysty start: jeden nieaktywny jadłospis, potem usunięty)
        await ev("localStorage.clear()"); await pg.goto(U); await pg.reload(); await w(250)
        await imp(); await finish()
        await ev("Diet.menus().forEach(m=>Diet.deleteMenu(m.id))")
        chk('Jadłospis usunięty z listy', await nm()==0)
        await imp()
        chk('Usunięty jadłospis się nie liczy: brak ostrzeżenia', await lab()=='Pierwszy dzień diety')
        chk('bez błędów JS', not errs, errs)
        await b.close()
asyncio.run(main()); srv.terminate()
print('\nWYNIK:', ok[0], 'OK,', ok[1], 'FAIL')
sys.exit(1 if ok[1] else 0)
