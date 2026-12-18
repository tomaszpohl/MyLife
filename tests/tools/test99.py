# v86 (Platforma 10): po przeładowaniu każdy ekran zależny od adresu wygląda tak samo jak po wejściu z aplikacji
#   (onRoute modułów było wołane tylko przy hashchange). Sprawdza ~58 adresów oraz przypadki szczegółowe:
#   Rozliczenia #/settle/debts/owe (Zobowiązania), Trening #/train/recur/<id> (okno edycji aktywności), Finanse #/fin/exp/cat.
#   Dane zmyślone; test nie zależy od dnia tygodnia ani od daty.
from paths import ROOT, wait_port
import asyncio, subprocess, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9099','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9099)
U='http://localhost:9099/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

SEED = """()=>{ const T=Core.todayKey(), A=(n)=>Core.addDays(T,n);
 const b=Core.blankTask(T); b.title='Zadanie testowe'; b.time='10:00'; const t=Core.upsert(b);
 Fin.addItem('a','Konto',1000); Fin.addExpenses([{date:T,desc:'Zakupy',amt:40,cat:'food'}]); Fin.invSave({amt:100,goal:'ETF',d:A(-400)});
 Settle.addDebt('owe','Marek',120,'bilety',A(-2)); Settle.addDebt('recv','Ola',50,'obiad',A(-1));
 const g=Settle.addGroup('Wyjazd',['Ja','Ania','Bartek']); Settle.addPay(g.id,'Ja',90,'płatność',T,[]); Settle.setMe(g.id,'Ja');
 const rc=TrainRec.upsert({id:0,name:'Spacer',dur:'30',start:A(-10),rep:{type:'daily'},habit:true});
 const S=(kg,r)=>({name:'Wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:kg,reps:r}]});
 const w=Train.upsert({id:0,d:A(-1),name:'Klatka',tags:['siłowy'],ex:[S(40,10)]});
 const p=Train.planUpsert({id:0,name:'Plan A',tags:['siłowy'],ex:[S(50,8)]});
 const h=Habits.upsert({name:'Woda',color:'#5BD0E8',days:[],sync:false});
 const go=Goals.upsert({name:'Cel testowy',status:'active'}).goal.id;
 return { task:t.id, rc:(rc&&rc.id)||TrainRec.list()[0].id, w:(w&&w.id)||Train.list()[0].id, p:(p&&p.id)||Train.plans()[0].id, g:g.id, h:(h&&h.id)||Habits.all()[0].id, go:go };
}"""

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        c=await b.new_context(viewport={'width':390,'height':844}, has_touch=True, is_mobile=True, service_workers='block')
        pg=await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        ev=pg.evaluate; w=lambda ms=150: pg.wait_for_timeout(ms)
        await pg.add_init_script("(()=>{let s=1;Math.random=()=>(s=(s*16807)%2147483647)/2147483647;})()")
        await pg.goto(U); await ev("localStorage.clear()"); await pg.reload(); await w(250)
        ids=await ev(SEED); await pg.reload(); await w(300)
        i=ids
        addrs=['#/','#/plan/day','#/plan/week','#/plan/month','#/today','#/summary','#/search','#/settings','#/shortcuts','#/notif',
          '#/diet','#/diet/menus','#/diet/plan','#/diet/shop','#/diet/journal','#/diet/weight','#/diet/body','#/diet/products',
          '#/fin','#/fin/worth','#/fin/exp','#/fin/exp/cat','#/fin/plan','#/fin/result','#/fin/cush','#/fin/goals','#/fin/inv',
          '#/train','#/train/recur',f'#/train/recur/{i["rc"]}','#/train/history','#/train/cal','#/train/progress','#/train/catalog',
          '#/train/plan',f'#/train/plan/{i["p"]}','#/train/plan/new',f'#/train/edit/{i["w"]}','#/train/edit/new',f'#/train/day/{i["w"]}',
          '#/settle','#/settle/debts','#/settle/debts/owe','#/settle/groups',f'#/settle/group/{i["g"]}',f'#/settle/calc/{i["g"]}',
          '#/habits','#/habits/progress',f'#/habits/edit/{i["h"]}','#/habits/edit/new',
          '#/goals','#/goals/progress',f'#/goals/g/{i["go"]}',f'#/goals/edit/{i["go"]}','#/goals/edit/new',f'#/task/{i["task"]}']
        snap=lambda: ev("()=>document.getElementById('app').innerText.replace(/\\s+/g,' ').trim()")
        async def enter(h):
            await pg.goto(U+'#/'); await w(100); await ev("h=>{location.hash=h}", h); await w(250); return await snap()
        async def fresh(h):
            await pg.goto(U+h); await pg.reload(); await w(300); return await snap()
        for h in addrs:
            a=await enter(h); r=await fresh(h)
            chk('przeładowanie = wejście z aplikacji: '+h, a==r and len(r)>0, '' if a==r else ('app: '+a[:80]+' | reload: '+r[:80]))
        # przypadki szczegółowe
        await pg.goto(U+'#/settle/debts/owe'); await pg.reload(); await w(300)
        chk('Rozliczenia 1: przeładowanie na #/settle/debts/owe otwiera Zobowiązania (Marek, bez Oli)', 'Marek' in await snap() and 'Ola' not in await snap())
        await pg.goto(U+'#/settle/debts'); await pg.reload(); await w(300)
        chk('przeładowanie na #/settle/debts: Należności (Ola, bez Marka)', 'Ola' in await snap() and 'Marek' not in await snap())
        await pg.goto(U+f'#/train/recur/{i["rc"]}'); await ev("sessionStorage.clear()"); await pg.reload(); await w(300)   # jak ponowne uruchomienie: stos nawigacji ma jeden wpis
        chk('Trening 1: przeładowanie na #/train/recur/<id> otwiera okno edycji aktywności (pole nazwy z „Spacer”)', await pg.locator('input[value="Spacer"]').count()>0, await pg.locator('[data-a=tcclose]').count())
        await pg.locator('[data-a=tcclose]').first.tap(); await w(250)
        chk('zamknięcie okna po przeładowaniu: wraca na ekran Treningu', (await ev("location.hash"))=='#/train' and await pg.locator('input[value="Spacer"]').count()==0, await ev("location.hash"))
        await pg.goto(U+'#/fin/exp/cat'); await pg.reload(); await w(300)
        chk('Finanse 1 (po usunięciu poprawki z FinUI.init): #/fin/exp/cat → „Kategorie”', await pg.locator('[data-a=feperiod]').count()>0 and await pg.locator('[data-a=feday]').count()==0)
        await pg.goto(U+'#/fin/exp'); await pg.reload(); await w(300)
        chk('#/fin/exp → „Lista”', await pg.locator('[data-a=feday]').count()>0 and await pg.locator('[data-a=feperiod]').count()==0)
        # po starcie wejście z aplikacji nadal działa (brak podwójnego wywołania po hashchange)
        await ev("location.hash='#/settle/debts/owe'"); await w(250); s1=await snap()
        await ev("location.hash='#/settle/debts'"); await w(250); s2=await snap()
        chk('zmiana adresu po starcie: Zobowiązania → Należności', 'Marek' in s1 and 'Ola' in s2)
        chk('bez błędów JS', errs==[], errs[:2])
        await b.close()
    srv.terminate()
    print('WYNIK', ok)
asyncio.run(main())
