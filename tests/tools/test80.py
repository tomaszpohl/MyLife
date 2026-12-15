# v74 (Finanse Z3, Z4, Z6; claude/spec/finanse.md, punkt 9). Dane zmyślone, daty stałe lub liczone od bieżącego roku
#   (test nie zależy od dnia tygodnia ani od dzisiejszej daty).
#   Z3 – podglądy okien składnika Poduszki odświeżają się po poprawieniu wartości
#   Z4 – przychód z datą przed 01.01.2000 nie zapisuje się (nowy i edytowany ze zmienioną datą); stary wpis z niezmienioną datą tak
#   Z6 – komunikat o udziale zgodny z regułą „większy od 0, najwyżej 100”, osobny od „Uzupełnij nazwę i kwotę.”
from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8980','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8980)
U='http://localhost:8980/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')
PCT='Udział w %: wpisz liczbę większą od 0 i najwyżej 100.'

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.wait_for_timeout(200)
        ev=pg.evaluate; w=lambda ms=120: pg.wait_for_timeout(ms)
        async def click(sel, ms=110): await pg.click(sel); await w(ms)
        async def go(h): await pg.goto(U+h); await w(200)
        async def fill(sel, v): await pg.fill(sel, v); await w(80)
        pv=lambda: ev("document.querySelector('.modal [data-cpv]').textContent.trim()")
        dim=lambda sel: ev("(s)=>document.querySelector(s).classList.contains('dim')", sel)
        await ev("localStorage.clear()"); await pg.reload(); await w(250)

        # ===== Z3 / Z6: okno „Nowy składnik”
        await go('#/fin/cush'); await click('[data-a=fcnew]')
        await fill('[data-in=fin-cname]','Lokata'); await fill('[data-in=fin-camt]','100'); await fill('[data-in=fin-cpct]','50')
        chk('Z3: podgląd liczy się po poprawnych danych', (await pv()).startswith('Udziały po dodaniu: 50%'), await pv())
        await fill('[data-in=fin-cpct]','1.5.5')
        chk('Z3: zły zapis udziału – podgląd nie liczy', await pv()=='', await pv())
        chk('Z3: zły zapis – przycisk przyciemniony', await dim('[data-a=fcaddsave]'))
        await fill('[data-in=fin-cpct]','40')
        chk('Z3: po poprawce podgląd wraca do liczenia (40%)', (await pv()).startswith('Udziały po dodaniu: 40%'), await pv())
        chk('Z3: po poprawce przycisk aktywny', not await dim('[data-a=fcaddsave]'))
        await fill('[data-in=fin-cpct]','150')
        chk('Z6: udział 150 – komunikat zgodny z regułą', await pv()==PCT, await pv())
        await fill('[data-in=fin-cpct]','0')
        chk('Z6: udział 0 – ten sam komunikat', await pv()==PCT, await pv())
        await fill('[data-in=fin-cpct]','100')
        chk('Z6: udział 100 jest poprawny', (await pv()).startswith('Udziały po dodaniu: 100%'), await pv())
        await fill('[data-in=fin-cname]','')
        chk('Z6: brak nazwy – „Uzupełnij nazwę i kwotę.”', await pv()=='Uzupełnij nazwę i kwotę.', await pv())
        chk('Z6: w oknie nie ma już starego „(1–100%)”', '1–100%' not in await ev("document.querySelector('.modal').textContent"))
        await fill('[data-in=fin-cname]','Lokata'); await click('[data-a=fcaddsave]')
        chk('Z3: składnik dodany', await ev("Fin.cushComps().length")==1)

        # ===== Z3: okno edycji składnika
        cid=await ev("Fin.cushComps()[0].k.id")
        await click(f'[data-a=fcedit][data-id="{cid}"]')
        await fill('[data-in=fin-camt]','1.5.5')
        chk('Z3: edycja – zły zapis kwoty, podgląd „Wpisz poprawną kwotę i udział.”', await pv()=='Wpisz poprawną kwotę i udział.', await pv())
        await fill('[data-in=fin-camt]','200')
        chk('Z3: edycja – po poprawce kwoty podgląd liczy', 'Udziały razem: 100%' in await pv(), await pv())
        chk('Z3: edycja – przycisk aktywny po zmianie', not await dim('[data-a=fceditsave]'))
        await fill('[data-in=fin-cpct]','60')
        chk('Z3: edycja – podgląd po zmianie udziału (60%)', 'Udziały razem: 60%' in await pv(), await pv())
        await fill('[data-in=fin-cpct]','1.5.5'); await fill('[data-in=fin-cpct]','30')
        chk('Z3: edycja – po złym zapisie udziału i poprawce (30%)', 'Udziały razem: 30%' in await pv(), await pv())
        await click('[data-a=fcclose]')

        # ===== Z4: przychód przed 01.01.2000
        yr=await ev("new Date().getFullYear()")
        await go('#/fin/result'); await click('[data-a=frperiod][data-v=year]')
        for _ in range(yr-1999): await click('[data-a=frnav][data-d="-1"]', 40)
        chk('Z4: oglądany rok to 1999', '1999' in await ev("document.querySelector('main').textContent"))
        await click('[data-a=fraddopen]'); await click('[data-a=fraddcat][data-v=sal]'); await fill('[data-in=fin-iamt]','100')
        await click('[data-a=fraddsave]')
        txt=lambda: ev("document.querySelector('.modal') ? document.querySelector('.modal').textContent : ''")
        chk('Z4: zapis z datą 31.12.1999 odrzucony, komunikat o dacie', 'Podaj poprawną datę (od 01.01.2000 do dziś).' in await txt(), (await txt())[-120:])
        chk('Z4: przychód nie powstał', await ev("Fin.incomes().length")==0)
        await click('[data-a=fraddclose]')
        # stary wpis (sprzed granicy) z niezmienioną datą: edycja kwoty zapisuje się
        await ev("Fin.addIncome({date:'1999-05-05',cat:'sal',desc:'stary',amt:100})")
        await click('[data-a=frperiod][data-v=month]'); await click('[data-a=frperiod][data-v=year]')   # rok 1999 zostaje oglądany; odświeża widok
        await click('[data-a=fredit]'); await fill('[data-in=fin-iamt]','150'); await click('[data-a=fraddsave]')
        chk('Z4: edycja starego wpisu z niezmienioną datą zapisuje się', await ev("Fin.incomes().map(x=>x.amt+'@'+x.date)")==['150@1999-05-05'], await ev("Fin.incomes().map(x=>x.amt+'@'+x.date)"))
        # bieżący okres: zapis z dzisiejszą datą działa
        await click('[data-a=frperiod][data-v=month]'); await click('[data-a=fraddopen]'); await click('[data-a=fraddcat][data-v=sal]'); await fill('[data-in=fin-iamt]','10'); await click('[data-a=fraddsave]')
        chk('Z4: zapis w bieżącym okresie działa', await ev("Fin.incomes().length")==2, await ev("Fin.incomes().length"))

        chk('brak błędów JS', errs==[], errs)
        await b.close()
asyncio.run(main())
srv.terminate()
print(f'\n{ok[0]} OK, {ok[1]} FAIL')
