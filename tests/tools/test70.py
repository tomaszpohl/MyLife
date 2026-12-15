# v69: test N13 – ścisły zapis liczb w formularzach Treningu (zakres: claude/spec/trening.md, punkt 3 i 9). Dane zmyślone.
#   ciężar (do 2 miejsc po przecinku), czas cardio (tylko liczba całkowita), dystans (do 2 miejsc, zapis zaokrąglony do 0,1 km):
#   komunikat pod polem z nazwą pola, bursztynowa ramka, zapis zablokowany; błędy zakresu zostają w dotychczasowym komunikacie zbiorczym;
#   zapisany wcześniej czas z ułamkiem (np. z Polar), niezmieniony w polu, nie blokuje zapisu.
# Test nie zależy od dnia tygodnia ani od dzisiejszej daty (treningi zapisują się z domyślną datą „dziś”, bez porównań dat).
from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9007','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9007)
U='http://localhost:9007/'
SH=shots('70')
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')
MSG_KG='Ciężar: cyfry, ewentualnie przecinek i do 2 miejsc po przecinku (np. 42,5).'
MSG_MIN='Czas: liczba całkowita minut (np. 45).'
MSG_KM='Dystans: cyfry, ewentualnie przecinek i do 2 miejsc po przecinku (np. 5,25). Zapisze się zaokrąglony do 0,1 km.'

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.wait_for_timeout(200)
        ev=pg.evaluate; w=lambda ms=100: pg.wait_for_timeout(ms)
        async def fresh():
            await ev("localStorage.clear()"); await pg.goto(U); await pg.reload(); await w(220)
        async def click(sel, ms=110): await pg.click(sel); await w(ms)
        async def go(h): await pg.goto(U+h); await w(160)
        # komunikat o złym zapisie: widoczny tekst (albo None) i klasa ramki
        fm=lambda key: ev("(k)=>{ const e=document.querySelector('[data-fmt=\"'+k+'\"]'); return e && !e.hidden ? e.textContent : null; }", key)
        fc=lambda sel: ev("(s)=>document.querySelector(s).classList.contains('fmtbad')", sel)
        KG='[data-in=train-kg][data-i="0"][data-j="0"]'
        async def new_str():
            await go('#/train/edit/new'); await pg.fill('#ex-0-name','Przysiad testowy'); await w(60)
            await pg.fill('[data-in=train-n][data-i="0"][data-j="0"]','3'); await pg.fill('[data-in=train-reps][data-i="0"][data-j="0"]','8'); await w(60)
        async def new_car():
            await go('#/train/edit/new'); await pg.fill('#ex-0-name','Bieżnia testowa'); await w(60)
            await click('[data-a=trkind][data-i="0"][data-v=car]')

        # ============ ciężar ============
        await fresh(); await new_str()
        for v in ('1.000,50','1,5,5','12,345','1,','42..5'):
            await pg.fill(KG, v); await w(40)
            chk(f'ciężar „{v}”: komunikat z nazwą pola i ramka', await fm('kg-0-0')==MSG_KG and await fc(KG), (await fm('kg-0-0'), await fc(KG)))
        for v in ('42,5','42.5','1,25','0','45','999'):
            await pg.fill(KG, v); await w(40)
            chk(f'ciężar „{v}”: poprawny zapis bez komunikatu i bez ramki', await fm('kg-0-0') is None and not await fc(KG), await fm('kg-0-0'))
        await pg.fill(KG,'1,5,5'); await w(40)
        chk('ciężar: zły zapis wyłącza przycisk „Zapisz trening”', await pg.locator('#trsave.off').count()==1)
        await click('#trsave')
        chk('ciężar: dotknięcie „Zapisz” nie zapisuje treningu, formularz zostaje', await ev("Train.list().length")==0 and await pg.locator('#ex-0-name').count()==1)
        chk('ciężar: po dotknięciu „Zapisz” ten sam komunikat pod polem (jeden, bez dubla zbiorczego)', await fm('kg-0-0')==MSG_KG and not await pg.locator('[data-err="s0-0"]:not([hidden])').count())
        await pg.screenshot(path=SH+'kg_zly.png')
        await pg.fill(KG,'42,5'); await w(50)
        chk('ciężar: poprawka zdejmuje komunikat i odblokowuje zapis', await fm('kg-0-0') is None and await pg.locator('#trsave.off').count()==0)
        await click('#trsave',200)
        t=await ev("Train.list().map(w=>w.ex[0].sets[0].kg)")
        chk('ciężar: poprawny zapis „42,5” zapisuje 42,5', t==[42.5], t)

        # ============ ciężar: błąd zakresu zostaje w komunikacie zbiorczym ============
        await new_str()
        await pg.fill(KG,'1000'); await w(40)
        chk('ciężar 1000: bez komunikatu o zapisie (to błąd zakresu)', await fm('kg-0-0') is None and not await fc(KG))
        await click('#trsave')
        z=await ev("(()=>{const e=document.querySelector('[data-err=\"s0-0\"]'); return e && !e.hidden ? e.textContent : null})()")
        chk('ciężar 1000: po „Zapisz” dotychczasowy komunikat zbiorczy z zakresem', z=='Serie 1–99, powtórzenia 1–999, ciężar 0–999 kg.' and await ev("Train.list().length")==1, z)

        # ============ pola całkowite bez zmian: czyszczone do cyfr ============
        await pg.fill('[data-in=train-n][data-i="0"][data-j="0"]','a1')
        vn=await pg.input_value('[data-in=train-n][data-i="0"][data-j="0"]'); chk('serie: litery i przecinek są usuwane przy wpisie (jak dotąd)', vn=='1', vn)

        # ============ cardio: czas i dystans ============
        await fresh(); await new_car()
        MIN='#ex-0-min'; KM='#ex-0-km'
        for v in ('45,5','45.5','1,5,5'):
            await pg.fill(MIN, v); await w(40)
            chk(f'czas „{v}”: komunikat z nazwą pola i ramka', await fm('min-0')==MSG_MIN and await fc(MIN), (await fm('min-0'), await fc(MIN)))
        await pg.fill(MIN,'45'); await w(40)
        chk('czas „45”: poprawny, bez komunikatu i ramki', await fm('min-0') is None and not await fc(MIN))
        for v in ('1.000,50','1,5,5','5,255','7,'):
            await pg.fill(KM, v); await w(40)
            chk(f'dystans „{v}”: komunikat z nazwą pola i ramka', await fm('km-0')==MSG_KM and await fc(KM), (await fm('km-0'), await fc(KM)))
        await pg.fill(MIN,'45,5'); await w(40)
        await click('#trsave')
        chk('cardio: zły zapis nie zapisuje treningu', await ev("Train.list().length")==0)
        chk('cardio: po „Zapisz” oba komunikaty pod polami', await fm('min-0')==MSG_MIN and await fm('km-0')==MSG_KM)
        await pg.screenshot(path=SH+'cardio_zly.png')
        await pg.fill(MIN,'45'); await pg.fill(KM,'5,25'); await w(60)
        chk('cardio: poprawki zdejmują komunikaty', await fm('min-0') is None and await fm('km-0') is None)
        await click('#trsave',200)
        t=await ev("Train.list().map(w=>[w.ex[0].min, w.ex[0].km])")
        chk('cardio: zapisano 45 min i 5,25 km zaokrąglone do 5,3 km', t==[[45,5.3]], t)

        # ============ cardio: błędy zakresu zostają w dotychczasowych komunikatach ============
        await new_car()
        await pg.fill(MIN,'700'); await pg.fill(KM,'0,05'); await w(40)
        chk('czas 700 i dystans 0,05: bez komunikatów o zapisie (to błędy zakresu)', await fm('min-0') is None and await fm('km-0') is None)
        await click('#trsave')
        zt=await ev("(()=>[...document.querySelectorAll('.terr:not([hidden])')].map(e=>e.textContent))()")
        chk('zakresy: dotychczasowe komunikaty czasu i dystansu', 'Podaj czas od 1 do 600 minut albo włącz interwał.' in zt and 'Dystans: 0,1–999,9 km albo zostaw puste.' in zt, zt)

        # ============ stare dane: czas z ułamkiem (np. z Polar) nie blokuje zapisu ============
        await fresh()
        await ev("Train.upsert({id:0,d:'2026-01-05',name:'Z zegarka',tags:[],ex:[{name:'Bieg',kind:'car',min:45.3,iv:false,ivs:[],watts:null,km:7.4}]})")
        wid=await ev("Train.list()[0].id")
        await go(f'#/train/edit/{wid}')
        chk('stary czas 45,3: pole pokazuje wartość, bez komunikatu', await pg.input_value('#ex-0-min')=='45,3' and await fm('min-0') is None and not await fc('#ex-0-min'))
        await pg.fill('#ex-0-name','Bieg poranny'); await w(60)
        await click('#trsave',200)
        t=await ev("Train.list().map(w=>[w.ex[0].name,w.ex[0].min,w.ex[0].km])")
        chk('stary czas 45,3 niezmieniony: zapis przechodzi, wartość bez zmian', t==[['Bieg poranny',45.3,7.4]], t)
        await go(f'#/train/edit/{wid}'); await pg.fill('#ex-0-min','46,5'); await w(40)
        chk('stary czas zmieniony na 46,5: obowiązuje reguła całkowita', await fm('min-0')==MSG_MIN and await fc('#ex-0-min'))
        await pg.fill('#ex-0-min','46'); await w(40)
        chk('stary czas zmieniony na 46: komunikat znika', await fm('min-0') is None)

        # ============ formularz planu: ta sama reguła ============
        await fresh(); await go('#/train/plan/new')
        await pg.fill('#p-name','Plan testowy'); await pg.fill('#ex-0-name','Martwy ciąg'); await pg.fill('[data-in=train-n][data-i="0"][data-j="0"]','3'); await pg.fill('[data-in=train-reps][data-i="0"][data-j="0"]','5')
        await pg.fill(KG,'1.000,50'); await w(50)
        chk('plan: komunikat i ramka przy złym ciężarze', await fm('kg-0-0')==MSG_KG and await fc(KG))
        await click('#trpsave')
        chk('plan: zły zapis nie zapisuje planu', await ev("Train.plans().length")==0)
        await pg.fill(KG,'100'); await w(50); await click('#trpsave',200)
        chk('plan: po poprawce plan zapisany z ciężarem 100', await ev("Train.plans().map(p=>p.ex[0].sets[0].kg)")==[100])

        chk('brak błędów JS', not errs, errs)
        await b.close()
    print('\nWYNIK', ok)

asyncio.run(main()); srv.terminate()
