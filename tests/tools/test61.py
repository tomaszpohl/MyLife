# v61: poprawki Nawyków NW1–NW6 (backlog 05.12.2026, makiety HabitProgress, NwDayLock, NwStates, GoalDetail). Dane zmyślone.
from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys, json
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9001','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9001)
U='http://localhost:9001/'
SH=shots('61')
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

# Nawyk A: codzienny, 40 terminów, porzucone wczoraj i przedwczoraj, dziś niezaznaczony.
# Nawyk B: raz w tygodniu (dzień tygodnia dzisiejszy), 41 terminów, porzucony tydzień temu, dziś niezaznaczony.
SEED = """()=>{ const T=Core.todayKey(), A=(n)=>Core.addDays(T,n), log={};
  const put=(k,id)=>{ (log[k]=log[k]||[]).push(id); };
  for(let i=39;i>=3;i--) put(A(-i),1);
  for(let w=40;w>=2;w--) put(A(-7*w),2);
  const d=Habits.dow(T);
  localStorage.setItem('mylife.habits.v1', JSON.stringify({version:1,next:3,list:[
    {id:1,name:'Woda',color:'#5BD0E8',days:[],from:A(-39),sync:true},
    {id:2,name:'Basen',color:'#7BE0A0',days:[d],from:A(-280),sync:false}],log}));
  Habits.reload(); }"""

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(250)
        T=await pg.evaluate("Core.todayKey()")
        await pg.evaluate(SEED)

        # ---- NW1 + NW3: statystyki nawyku (ostatnie 7 / 30 wystąpień, dzisiejszy niezaznaczony w zaplanowanych) ----
        s=await pg.evaluate("['w','m'].map(p=>{const x=Habits.stat(Habits.get(1),p);return [x.planned,x.done,x.missed,x.dots.length,x.daily]})")
        chk('NW1/NW3 codzienny 7: 7 zaplanowanych (z dziś), 4 zrobione, 2 porzucone', s[0]==[7,4,2,7,True], s[0])
        chk('NW1/NW3 codzienny 30: 30 / 27 / 2', s[1]==[30,27,2,30,True], s[1])
        s=await pg.evaluate("['w','m'].map(p=>{const x=Habits.stat(Habits.get(2),p);return [x.planned,x.done,x.missed,x.dots.length,x.daily]})")
        chk('NW3 raz w tygodniu 7: ostatnie 7 terminów (6 tygodni wstecz) – 7 / 5 / 1', s[0]==[7,5,1,7,False], s[0])
        chk('NW3 raz w tygodniu 30: 30 / 28 / 1', s[1]==[30,28,1,30,False], s[1])
        chk('NW1 dziś niezaznaczony nie przerywa serii (Basen: seria 0 przez porzucony tydzień temu; Woda 0 przez wczoraj)', await pg.evaluate("[Habits.streak(Habits.get(1)),Habits.streak(Habits.get(2))]")==[0,0])
        chk('NW3 „codzienny” = 7 dni tygodnia (4A)', await pg.evaluate("Habits.isDaily({days:[1,2,3,4,5,6,7]}) && !Habits.isDaily({days:[1,2,3,4,5,6]})"))
        chk('NW3 aktywność: codziennie / co 1 dzień = dni, co tydzień / co 2 dni = terminy', await pg.evaluate("""[{type:'daily'},{type:'custom',n:1,unit:'day'},{type:'weekly'},{type:'custom',n:2,unit:'day'},{type:'custom',n:1,unit:'week',days:[0,1,2,3,4,5,6]}].map(r=>Habits.isDaily({act:1,a:{rep:r}}))""")==[True,True,False,False,True])

        # ---- Postępy (widok) ----
        await pg.goto(U+'#/habits/progress'); await pg.wait_for_timeout(200)
        await pg.click('[data-a=hpper][data-v=w]'); await pg.wait_for_timeout(100)
        t=await pg.inner_text('.hpall')
        chk('1B karta ogólna 7: dni kalendarzowe – 4 z 8, porzucone 2, 50%', '50%' in t and 'Zrealizowane 4 z 8 zaplanowanych dni' in t and 'porzucone: 2' in t, t.replace('\n',' | '))
        labs=await pg.locator('.hdots .l').all_inner_texts()
        chk('NW3 podpisy: „Ostatnie 7 dni” i „Ostatnie 7 terminów”', labs==['Ostatnie 7 dni','Ostatnie 7 terminów'], labs)
        cards=await pg.locator('.hpcard').all_inner_texts()
        chk('NW1 karta Woda: 57%, 4 z 7, porzucone 2', '57%' in cards[0] and 'Zrealizowane 4 z 7 · porzucone: 2' in cards[0], cards[0].replace('\n',' | '))
        chk('NW3 karta Basen: 71%, 5 z 7', '71%' in cards[1] and 'Zrealizowane 5 z 7 · porzucone: 1' in cards[1], cards[1].replace('\n',' | '))
        chk('kwadraty: 7 w każdej karcie, ostatni = dziś (obrys)', await pg.evaluate("[...document.querySelectorAll('.hdots .d')].map(d=>d.children.length)")==[7,7] and 'dziś' in (await pg.get_attribute('.hdots .d span:last-child','title')))
        await pg.click('[data-a=hpper][data-v=m]'); await pg.wait_for_timeout(100)
        labs=await pg.locator('.hdots .l').all_inner_texts()
        chk('NW3 podpisy 30: „Ostatnie 30 dni” / „Ostatnie 30 terminów”', labs==['Ostatnie 30 dni','Ostatnie 30 terminów'], labs)
        await pg.screenshot(path=SH+'progress30.png')

        # ---- NW2 ----
        chk('NW2 opis nawyku w sobotę: „Sb”', await pg.evaluate("Habits.daysLabel({days:[1,6]})")=='Pn, Sb')
        await pg.goto(U+'#/train/cal'); await pg.wait_for_timeout(200)
        wd=await pg.locator('.tcalwd span').all_inner_texts()
        chk('NW2 kalendarz Treningu: Pn…Sb, Nd', wd==['Pn','Wt','Śr','Cz','Pt','Sb','Nd'], wd)

        # ---- NW6: Cele ----
        chk('NW6 goalPct: 30 wystąpień bez dzisiejszego niezaznaczonego – Woda 27/29 = 93%, Basen 28/29 = 97%', await pg.evaluate("[Habits.goalPct(Habits.get(1)),Habits.goalPct(Habits.get(2))]")==[93,97])
        await pg.evaluate("Habits.setDone(Habits.get(1), Core.todayKey(), true)")
        chk('NW6 po odhaczeniu dziś: 28/30 = 93%', await pg.evaluate("Habits.goalPct(Habits.get(1))")==93)
        await pg.evaluate("Habits.setDone(Habits.get(1), Core.todayKey(), false)")
        chk('NW6 podpisy elementów: „% (30 dni)” i „% (30 terminów)”', await pg.evaluate("Goals.elements('habit').filter(e=>e.param==='p').map(e=>e.label)")==['Woda · % (30 dni)','Basen · % (30 terminów)'])
        chk('NW6 miernik z modułu = goalPct', await pg.evaluate("Goals.readLink({src:'habit',ref:'2',param:'p'})")==97)
        gid=await pg.evaluate("Goals.upsert({name:'Pływać lepiej',status:'active',hab:'2'}).goal.id")
        await pg.goto(U+'#/goals/g/'+str(gid)); await pg.wait_for_timeout(200)
        t=await pg.inner_text('.ghab')
        chk('NW6 nawyk wspierający: „realizacja 97% (30 terminów)”', 'realizacja 97% (30 terminów)' in t, t.replace('\n',' | '))

        # ---- NW1: Podsumowanie miesiąca – dziś niezaznaczony w zaplanowanych, nie w porzuconych ----
        m=await pg.evaluate("(()=>{const x=Habits.month(Core.todayKey().slice(0,7)), r=Habits.range(Core.todayKey(),Core.todayKey()); return [x.planned-x.done-x.missed, r]})()")
        chk('NW1 miesiąc: zaplanowane − zrobione − porzucone = dzisiejsze niezaznaczone (1 albo 2)', m[0]>=1 and m[1]=={'planned':2 if await pg.evaluate("Habits.sched(Habits.get(2),Core.todayKey())") else 1,'done':0,'missed':0}, m)

        # ---- NW4: karta ogólna bez rozliczonych dni = 0% ----
        await pg.evaluate("""()=>{ const T=Core.todayKey(), d=Habits.dow(Core.addDays(T,1)); localStorage.setItem('mylife.habits.v1', JSON.stringify({version:1,next:2,list:[{id:1,name:'Jutro',color:'#5BD0E8',days:[d],from:T,sync:false}],log:{}})); Habits.reload(); }""")
        await pg.goto(U+'#/habits/progress'); await pg.wait_for_timeout(200)
        t=await pg.inner_text('.hpall')
        chk('NW4 karta ogólna: 0% zamiast „—”', '0%' in t and '—' not in t and 'Brak zaplanowanych dni' in t, t.replace('\n',' | '))

        # ---- NW5: przyszły dzień w Planie dnia – nic nie da się odhaczyć ani odznaczyć ----
        await pg.evaluate(SEED)
        F=await pg.evaluate("Core.addDays(Core.todayKey(),1)")
        await pg.evaluate("""(F)=>{ const T=Core.todayKey();
          const a0=Core.blankTask(F); a0.title='Zakupy'; const a=Core.upsert(a0); Core.addSub(a.id,'Chleb'); Core.addSub(a.id,'Mleko');
          const b0=Core.blankTask(F); b0.title='Dentysta'; const b=Core.upsert(b0); Core.toggleDone(b.id, F);
          const c=Core.blankTask(T); c.title='Dzisiejsze'; Core.upsert(c);
          TrainRec.upsert({id:0,name:'Rozciąganie',dur:'15',start:T,rep:{type:'daily'}});
          const g=Goals.upsert({name:'Cel z kamieniem',status:'active'}).goal; const ex=Goals.exportData(); const gg=ex.goals.find(x=>x.id===g.id);
          gg.sync=true; gg.ms=[{id:900,name:'Kamień jutro',due:F,done:false,doneAt:null,steps:[],meter:null}]; Goals.importData(ex); }""", F)
        await pg.goto(U+'#/plan/day'); await pg.wait_for_timeout(150)
        await pg.evaluate("(k)=>{ App.S.sel=k; App.render(); }", F); await pg.wait_for_timeout(120)
        for _ in range(6):
            if not await pg.locator('.list .subtog[aria-expanded=false]').count(): break
            await pg.locator('.list .subtog[aria-expanded=false]').first.click(); await pg.wait_for_timeout(60)
        info=await pg.evaluate("""()=>[...document.querySelectorAll('.list .check, .list .subchk')].map(b=>[b.dataset.a, b.classList.contains('lock'), b.getAttribute('aria-disabled'), b.getAttribute('aria-pressed')])""")
        kinds=sorted(set(x[0] for x in info))
        chk('NW5 przyszły dzień: wszystkie pola mają blokadę (lock, aria-disabled)', len(info)>0 and all(x[1] and x[2]=='true' for x in info), info)
        chk('NW5 rodzaje pól: zadanie, podzadanie, aktywność, Nawyki, Cele', all(k in kinds for k in ['done','subdone','actdone','habdone','habsub','goaldone','goalsub']), kinds)
        st0=await pg.evaluate("(F)=>({h:Habits.isDone(Habits.get(1),F), a:!!TrainRec.list().find(x=>x.name==='Rozciąganie').done[F], d:!!Core.all().find(t=>t.title==='Dentysta').done[F], s:Core.subCount(Core.all().find(t=>t.title==='Zakupy'),F).done, g:Goals.dayItems(F).filter(x=>x.done).length})", F)
        for sel in ['[data-a=done]','[data-a=subdone]','[data-a=actdone]','[data-a=habdone]','[data-a=habsub]','[data-a=goaldone]','[data-a=goalsub]']:
            n=await pg.locator('.list '+sel).count()
            for i in range(n): await pg.locator('.list '+sel).nth(i).click(force=True); await pg.wait_for_timeout(40)
        st1=await pg.evaluate("(F)=>({h:Habits.isDone(Habits.get(1),F), a:!!TrainRec.list().find(x=>x.name==='Rozciąganie').done[F], d:!!Core.all().find(t=>t.title==='Dentysta').done[F], s:Core.subCount(Core.all().find(t=>t.title==='Zakupy'),F).done, g:Goals.dayItems(F).filter(x=>x.done).length})", F)
        chk('NW5 kliknięcia nic nie zmieniają (nic nie odhaczone, odhaczone „Dentysta” zostaje – Z)', st0==st1 and st1['d'] and not st1['h'] and not st1['a'] and st1['s']==0 and st1['g']==0, [st0,st1])
        lab=await pg.get_attribute('.list .check[data-a=done][aria-pressed=true]','aria-label')
        chk('NW5 opis dla czytnika: „zmiana możliwa od …”', 'zmiana możliwa od' in lab, lab)
        css=await pg.evaluate("""()=>{ const a=getComputedStyle(document.querySelector('.list .check[aria-pressed=false] .box')), b=getComputedStyle(document.querySelector('.list .check[aria-pressed=true] .box')); return [a.borderTopStyle, a.opacity, b.backgroundColor]; }""")
        chk('NW5 wygląd: niezaznaczone przerywane i wygaszone, odhaczone szare', css==['dashed','0.55','rgb(53, 70, 91)'], css)
        await pg.screenshot(path=SH+'future_day.png')
        # dziś – bez blokady, odhaczenie działa
        await pg.evaluate("(k)=>{ App.S.sel=k; App.render(); }", T); await pg.wait_for_timeout(100)
        chk('NW5 dziś: brak blokady', await pg.locator('.list .lock').count()==0)
        await pg.click('.list [data-a=habdone]'); await pg.wait_for_timeout(60)
        chk('NW5 dziś: „Nawyki” odhaczają się', await pg.evaluate("Habits.isDone(Habits.get(1),Core.todayKey())"))
        await pg.click('.list [data-a=actdone]'); await pg.wait_for_timeout(60)
        chk('NW5 dziś: aktywność odhacza się', await pg.evaluate("!!TrainRec.list().find(x=>x.name==='Rozciąganie').done[Core.todayKey()]"))
        # wczoraj – bez blokady
        await pg.evaluate("(k)=>{ App.S.sel=k; App.render(); }", await pg.evaluate("Core.addDays(Core.todayKey(),-1)")); await pg.wait_for_timeout(100)
        chk('NW5 miniony dzień: brak blokady', await pg.locator('.list .lock').count()==0)

        chk('bez błędów JS', not errs, errs)
        await b.close()
    srv.terminate()

asyncio.run(main())
print('WYNIK', ok)
