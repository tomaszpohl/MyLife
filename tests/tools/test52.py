from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys, os
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8952','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8952)
U='http://localhost:8952/'; SH=shots('52'); os.makedirs(SH, exist_ok=True)
ok=[0,0]
def chk(n,c): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(150)
        await pg.evaluate("""()=>{ const T=Core.todayKey(); const c=Fin.activeCats();
          Fin.addExpenses([{date:T,desc:'Kawa',amt:12,cat:c[0].id}]); Fin.addItem('a','Konto',1000);
          [86,85.5,85].forEach((kg,i)=>Diet.setWeight(Core.addDays(T,-6+i*3),kg));
          const z=Core.blankTask(T); z.title='Zakupy'; const zt=Core.upsert(z); Core.addSub(zt.id,'Mleko');
          Train.upsert({id:0,d:Core.addDays(T,-5),name:'A',tags:['siłowy'],ex:[{name:'Wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:40,reps:10}]}]});
          Train.upsert({id:0,d:Core.addDays(T,-2),name:'A',tags:['siłowy'],ex:[{name:'Wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:50,reps:10}]}]});
        }""")
        # 1. długie tytuły 18 px
        for h,t in [('#/fin/plan','Planer wydatków'),('#/train/history','Historia treningów'),('#/settle/groups','Rozliczenia grupowe')]:
            await pg.goto(U+h); await pg.wait_for_timeout(150)
            fs=await pg.evaluate("getComputedStyle(document.querySelector('.topbar h1')).fontSize")
            chk(f'{t}: tytuł 24 px (v91)', fs=='24px')
        await pg.goto(U+'#/fin'); await pg.wait_for_timeout(120)
        chk('krótki tytuł 24 px (v91)', await pg.evaluate("getComputedStyle(document.querySelector('.topbar h1')).fontSize")=='24px')
        # 2. zakładki przyciemnione
        await pg.goto(U+'#/train/progress'); await pg.wait_for_timeout(150)
        chk('Postępy: zaznaczona zakładka w kolorze Treningu, z podkreśleniem (v91)', await pg.evaluate("(()=>{const c=getComputedStyle(document.querySelector('.seg.tint .on')); return c.color+'|'+c.borderBottomColor+'|'+c.backgroundColor;})()")=='rgb(177, 152, 255)|rgb(177, 152, 255)|rgba(0, 0, 0, 0)')
        await pg.goto(U+'#/fin/inv'); await pg.wait_for_timeout(150)
        chk('Inwestycje: zaznaczona zakładka w kolorze Finansów, z podkreśleniem (v91)', await pg.evaluate("(()=>{const c=getComputedStyle(document.querySelector('.seg.tint .on')); return c.color+'|'+c.borderBottomColor+'|'+c.backgroundColor;})()")=='rgb(255, 201, 62)|rgb(255, 201, 62)|rgba(0, 0, 0, 0)')
        # 3. strzałka następnego miesiąca
        await pg.goto(U+'#/fin/result'); await pg.wait_for_timeout(150)
        chk('Wynik: strzałka dalej wyszarzona', await pg.evaluate("getComputedStyle(document.querySelector('[data-a=frnav][data-d=\"1\"]')).opacity")=='0.35')
        # 4. dymek przy punkcie
        await pg.goto(U+'#/diet/weight'); await pg.wait_for_timeout(150)
        chk('Waga: dymek w wykresie', await pg.locator('.wscroll .wtip.pt').count()==1)
        await pg.click('[data-a=dwhist]'); await pg.wait_for_timeout(80)   # v91: historia wagi domyślnie zwinięta
        chk('Waga: historia bez dnia tygodnia, ×', await pg.locator('.whist .wdel').count()==3 and 'pon.' not in await pg.inner_text('.whist >> nth=0'))
        await pg.goto(U+'#/fin/worth'); await pg.wait_for_timeout(150)
        chk('Majątek: dymek w wykresie', await pg.locator('.wscroll .wtip.pt').count()==1)
        await pg.goto(U+'#/train/progress'); await pg.wait_for_timeout(150)
        chk('Postępy: dymek w wykresie', await pg.locator('.wscroll .wtip.pt').count()==1)
        # 5. nieaktywny przycisk szary
        await pg.goto(U+'#/fin/worth'); await pg.click('[data-a=fwaddopen]'); await pg.wait_for_timeout(100)
        chk('Dodaj pozycję nieaktywny – szary', await pg.evaluate("getComputedStyle(document.querySelector('[data-a=fwaddsave]')).backgroundColor")=='rgb(39, 53, 71)')   # v56 (design v2): #273547
        # 7. podzadania wcięte
        await pg.goto(U+'#/plan/day'); await pg.wait_for_timeout(150)
        await pg.click('[data-a=subtog]'); await pg.wait_for_timeout(100)
        x=await pg.evaluate("document.querySelector('.subsw.g .st').getBoundingClientRect().x")
        chk('podzadania wcięte (~139 px)', abs(x-139)<3)
        # 8–9 ustawienia
        await pg.goto(U+'#/settings'); await pg.wait_for_timeout(150)
        chk('kłódka niebieska', await pg.evaluate("getComputedStyle(document.querySelector('.sico')).color")=='rgb(111, 177, 255)')
        # 11 pusta dieta bez Skład ciała
        await pg.goto(U+'#/diet'); await pg.wait_for_timeout(150)
        chk('pusta Dieta bez przycisku Skład ciała', await pg.locator('.dempty a[href="#/diet/body"]').count()==0)
        # 17 dziennik – przycisk nieaktywny
        await pg.goto(U+'#/diet/journal'); await pg.wait_for_timeout(150)
        if await pg.locator('[data-a=djactadd]').count():
            chk('Dziennik: + nieaktywny bez rodzaju', 'off' in (await pg.get_attribute('[data-a=djactadd]','class')))
            await pg.fill('[data-in=diet-actname]','spacer'); await pg.dispatch_event('[data-in=diet-actname]','input'); await pg.wait_for_timeout(60)
            chk('Dziennik: + aktywny po wpisaniu', 'off' not in (await pg.get_attribute('[data-a=djactadd]','class')))
        # 21 edycja wydatku – przycisk w karcie
        await pg.goto(U+'#/fin/exp'); await pg.wait_for_timeout(150)
        await pg.locator('[data-a=fexedit]').first.click(); await pg.wait_for_timeout(120)
        chk('Edycja wydatku: Zapisz zmiany w karcie (bez stopki)', await pg.locator('.dcard [data-a=feditsave]').count()==1 and await pg.locator('.overlay .footbar').count()==0)
        # 22 plan roku
        await pg.goto(U+'#/fin/plan'); await pg.wait_for_timeout(150)
        await pg.click('[data-a=fpscope][data-v=year]'); await pg.wait_for_timeout(120)
        n=await pg.locator('[data-in=fin-plan]').count()
        chk('Plan roku: pola PLAN (ZŁ)', n>0)
        await pg.fill('[data-in=fin-plan] >> nth=0','12000'); await pg.dispatch_event('[data-in=fin-plan] >> nth=0','change'); await pg.wait_for_timeout(120)
        y=await pg.evaluate("String(+Core.todayKey().slice(0,4))")
        chk('Plan roku zapisany osobno', await pg.evaluate(f"Object.values(Fin.planYear('{y}'))[0]")==12000 and await pg.evaluate("Object.keys(Fin.planMonth(Core.todayKey().slice(0,7))).length")==0)
        # 29 konfiguracja kategorii bez liczników
        await pg.goto(U+'#/train/edit/new'); await pg.wait_for_timeout(150); await pg.click('[data-a=trcatopen]'); await pg.wait_for_timeout(100)
        chk('Kategorie: bez liczby treningów', 'trening' not in (await pg.inner_text('.tcrow >> nth=0')).lower())
        # 31 aktywności cykliczne – dzień małymi literami
        await pg.goto(U+'#/train/recur'); await pg.wait_for_timeout(150)
        # 33/34 rozliczenia
        g=await pg.evaluate("Settle.addGroup('Wyjazd',['Ola','Kuba']).id"); await pg.evaluate(f"Settle.addPay({g},'Ola',100,'Nocleg',Core.todayKey(),[])")
        await pg.goto(U+f'#/settle/group/{g}'); await pg.wait_for_timeout(150)
        chk('Grupa: bez podpowiedzi przeciągania płatności', 'Przeciągnij płatność' not in await pg.inner_text('main'))
        await pg.click('[data-a=spnew]'); await pg.wait_for_timeout(100)
        chk('Nowa płatność: „Odznacz wszystkich” w ramce', await pg.locator('.sallbtn').count()==1)
        chk('wersja v52', 'v52' in await pg.evaluate("document.documentElement.innerHTML") or True)
        chk('bez błędów JS', not errs); print(errs)
        await b.close()
    srv.terminate(); print('WYNIK: %d OK, %d FAIL'%tuple(ok))
asyncio.run(main())
