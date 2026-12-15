# v67: Cele (CE1–CE9a) i N5 (odhaczenie zachowanego podzadania a pole całego zadania). Dane zmyślone.
from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8967','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8967)
U='http://localhost:8967/'
SH=shots('67')
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

# Zadanie, które było cyklem codziennym, a dziś jest jednorazowe. „tylko wczoraj” (zachowane) jest odhaczone wczoraj.
MAKE = """()=>{ const T=Core.todayKey(), Y=Core.addDays(T,-1);
  const d=Core.blankTask(Core.addDays(T,-3)); d.title='Porządki'; d.repeat.type='daily'; const id=Core.upsert(d).id;
  const common=Core.addSub(id,'wspólne').id; const y=Core.addSub(id,'tylko wczoraj','day',Y).id;
  Core.toggleSub(id,Y,y);
  const t=Core.get(id); t.date=T; t.repeat.type='none'; Core.upsert(t);
  Core.moveOccurrence(id,T,Core.addDays(T,1)); Core.moveOccurrence(id,Core.addDays(T,1),Y);   // jednorazowe trafia na dzień z odhaczeniem
  return id; }"""
TICKS = "(i)=>{ const t=Core.get(i), n=Object.fromEntries(t.subs.map(x=>[x.id,x.title])); return Object.fromEntries(Object.entries(t.subDone||{}).map(([k,v])=>[k,Object.keys(v).map(s=>n[s]||'?').sort()])); }"

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.wait_for_timeout(200)
        ev=pg.evaluate; w=lambda ms=120: pg.wait_for_timeout(ms)
        async def fresh():
            await ev("localStorage.clear()"); await pg.goto(U); await pg.reload(); await w(220)
        day=lambda n: ev(f"Core.addDays(Core.todayKey(),{n})")

        # ================= N5 =================
        await fresh()
        Y=await day(-1)
        a=await ev(MAKE)
        ticks=lambda: ev(TICKS,a)
        vis=await ev("([i,k])=>Core.subsFor(Core.get(i),k).map(x=>x.title)",[a,Y])
        chk('N5 dane: wczoraj widoczne tylko „wspólne”, odhaczone zachowane', vis==['wspólne'] and await ticks()=={Y:['tylko wczoraj']}, [vis, await ticks()])
        await pg.goto(U+'#/plan/day'); await w(); await ev("(k)=>{ App.S.sel=k; App.render(); }", Y); await w()
        box=f'[data-a=done][data-id="{a}"][data-k="{Y}"]'
        await pg.click(box); await w()
        t=await ticks()
        chk('N5 zaznaczenie zadania: odhaczenie zachowanego zostaje', t=={Y:['tylko wczoraj','wspólne']} and await ev("([i,k])=>!!Core.get(i).done[k]",[a,Y]), t)
        await pg.click(box); await w()
        t=await ticks()
        chk('N5 odznaczenie zadania: odhaczenie zachowanego zostaje', t=={Y:['tylko wczoraj']} and not await ev("([i,k])=>!!Core.get(i).done[k]",[a,Y]), t)
        # po przywróceniu powtarzania odhaczenie jest przy swoim dniu
        await ev("(i)=>{ const t=Core.get(i); t.repeat.type='daily'; Core.upsert(t); }", a)
        st=await ev("([i,k])=>Core.subsFor(Core.get(i),k).map(x=>[x.title,x.done])",[a,Y])
        chk('N5 po przywróceniu powtarzania: „tylko wczoraj” nadal odhaczone', ['tylko wczoraj',True] in st, st)
        # zadanie zwykłe: pole wyboru działa jak dotąd
        r=await ev("""()=>{ const T=Core.todayKey(); const d=Core.blankTask(T); d.title='Zwykłe'; const id=Core.upsert(d).id; Core.addSub(id,'a'); Core.addSub(id,'b');
          Core.toggleDone(id,T); const on=Object.keys(Core.get(id).subDone[T]).length; Core.toggleDone(id,T); return [on, T in Core.get(id).subDone]; }""")
        chk('N5 zwykłe zadanie bez zmian: zaznacza wszystkie, odznacza wszystkie', r==[2,False], r)

        # ================= Cele =================
        T=await day(0); Y=await day(-1)
        goal=lambda i=0: ev(f"Goals.all()[{i}]")
        mss=lambda: ev("Goals.all()[0].ms.map(m=>[m.name,m.done,m.doneAt])")
        async def click(sel, ms=100): await pg.click(sel); await w(ms)
        async def new_goal(name='Forma'):
            g=await ev("(n)=>Goals.upsert({name:n,status:'active'}).goal.id", name)
            await pg.goto(U+'#/goals/g/%d'%g); await w(150); return g
        async def open_detail(g):
            await pg.goto(U+'#/goals'); await w(80); await pg.goto(U+'#/goals/g/%d'%g); await w(150)
        add=lambda g,e: ev("([g,e])=>Goals.msSave(g,Object.assign({due:null,meter:null,steps:[]},e)).ms.id",[g,e])
        weight=lambda kg: ev(f"Diet.setWeight(Core.todayKey(),{kg})")
        meter_w={'type':'link','from':92,'to':90,'unit':'kg','link':{'src':'weight'}}
        dlg=lambda: pg.inner_text('.gdlg')
        ndlg=lambda: pg.locator('.gdlg').count()
        ask=lambda: pg.locator('.gask').count()

        # ---------- CE1 – zapis liczb ----------
        await fresh()
        cases=['1000','2,5','2.5','89,75','1 000,5','0','1.000','2.500,5','12abc','-5','1,234','1e3',',5','5,','']
        r=await ev("(l)=>l.map(x=>Goals.parseNum(x))", cases)
        chk('CE1 parseNum: przyjęte i odrzucone', r==[1000,2.5,2.5,89.75,1000.5,0]+[None]*9, r)
        g=await new_goal()
        await click('[data-a=gmsnew]'); await pg.fill('#gm-name','Oszczędności'); await click('[data-a=gmtype][data-v=number]')
        for fld,label in [('#gm-from','Od'),('#gm-to','Do'),('#gm-cur','Obecnie')]:
            for bad in ['1.000','2.500,5','12abc','-5']:
                await pg.fill('#gm-from','0'); await pg.fill('#gm-to','2000'); await pg.fill('#gm-cur','10'); await pg.fill(fld,bad); await click('[data-a=gmssave]',40)
                txt=await pg.inner_text('.gsheet')
                chk(f'CE1 {label} „{bad}” odrzucone z komunikatem', f'Pole „{label}”: nieprawidłowa liczba' in txt and len((await goal())['ms'])==0)
        await pg.fill('#gm-from','0'); await pg.fill('#gm-to','1 000,5'); await pg.fill('#gm-cur',''); await click('[data-a=gmssave]')
        m=(await goal())['ms'][0]['meter']
        chk('CE1 „1 000,5” przyjęte, puste „Obecnie” = „Od”', [m['from'],m['to'],m['cur']]==[0,1000.5,0], m)
        # zapisane wcześniej: 3 miejsca po przecinku zostają, ujemna wymaga poprawienia
        await ev("(g)=>{ const x=Goals.exportData(); x.goals[0].ms=[{id:50,name:'Stary',due:null,done:false,doneAt:null,steps:[],meter:{type:'number',from:1.234,to:10,cur:2,unit:''}},{id:51,name:'Minus',due:null,done:false,doneAt:null,steps:[],meter:{type:'number',from:-5,to:5,cur:0,unit:''}}]; Goals.importData(x); }", g)
        await open_detail(g)
        chk('CE1 stare mierniki (ujemny) działają', '50%' in await pg.inner_text('.gms >> nth=1') or await ev("Goals.msP(Goals.all()[0].ms[1])")==0.5)
        await click('[data-a=gmsedit][data-id="50"]'); await pg.fill('#gm-cur','3'); await click('[data-a=gmssave]')
        m=(await goal())['ms'][0]['meter']
        chk('CE1 nietknięta stara liczba 1,234 zostaje', [m['from'],m['cur']]==[1.234,3], m)
        await click('[data-a=gmsedit][data-id="51"]'); await pg.fill('#gm-cur','1'); await click('[data-a=gmssave]')
        chk('CE1 ujemna zapisana: edycja wymaga poprawienia', 'Pole „Od”: nieprawidłowa liczba' in await pg.inner_text('.gsheet') and (await goal())['ms'][1]['meter']['cur']==0)
        await pg.fill('#gm-from','0'); await click('[data-a=gmssave]')
        chk('CE1 po poprawieniu zapis działa', (await goal())['ms'][1]['meter']['from']==0 and (await goal())['ms'][1]['meter']['cur']==1)
        await ev("Fin.goalSave({name:'Rower',target:5000,saved:1234.567})")
        await click('[data-a=gmsnew]'); await click('[data-a=gmtype][data-v=link]'); await pg.select_option('#gm-src','finGoal'); await w(60)
        await pg.select_option('#gm-ref',index=1); await w(60)
        chk('CE1 wartość z modułu w „Od” z 2 miejscami', await pg.input_value('#gm-from') in ('1234,57',), await pg.input_value('#gm-from'))

        # ---------- CE2 – odświeżanie, CE3 – raz zaliczony zostaje ----------
        await fresh()
        await weight(91); g=await new_goal()
        await add(g,{'name':'90 kg','meter':meter_w})
        await pg.goto(U+'#/'); await w(100)
        await weight(89.6); await w(80)
        m=(await goal())['ms'][0]
        chk('CE2 po zapisie wagi kamień zaliczony bez otwierania Celów', m['done'] and m['doneAt']==T and m['meter']['cur']==89.6, m)
        await weight(90.4); await w(80)
        m=(await goal())['ms'][0]
        chk('CE3 wartość się cofnęła – kamień zostaje zaliczony', m['done'] and m['doneAt']==T and m['meter']['cur']==90.4, m)
        await open_detail(g)
        chk('CE3 po otwarciu celu nadal zaliczony, 100%', (await goal())['ms'][0]['done'] and await pg.inner_text('.gpct.big')=='100%')
        # przy starcie aplikacji
        await ev("(Y)=>{ const x=JSON.parse(localStorage.getItem('mylife.goals.v1')); Object.assign(x.goals[0].ms[0],{done:false,doneAt:null}); x.goals[0].ms[0].meter.cur=99; localStorage.setItem('mylife.goals.v1',JSON.stringify(x)); }", Y)
        await weight(89)
        await ev("(()=>{ const x=JSON.parse(localStorage.getItem('mylife.goals.v1')); Object.assign(x.goals[0].ms[0],{done:false,doneAt:null}); x.goals[0].ms[0].meter.cur=99; localStorage.setItem('mylife.goals.v1',JSON.stringify(x)); Goals.reload(); })()")
        await pg.goto(U); await pg.reload(); await w(300)
        s=await ev("JSON.parse(localStorage.getItem('mylife.goals.v1')).goals[0].ms[0]")
        chk('CE2 przy starcie aplikacji (ekran główny)', s['done'] and s['meter']['cur']==89, s)
        # Finanse, Trening, Nawyki
        await fresh()
        g=await new_goal()
        await ev("Fin.goalSave({name:'Namiot',target:900,saved:100})")
        await ev("Habits.upsert({name:'Szklanka wody',color:'#C8E26B',days:[],sync:false})")
        fid=await ev("String(Fin.goals()[0].id)"); hid=await ev("String(Habits.own()[0].id)")
        await add(g,{'name':'fin','meter':{'type':'link','from':0,'to':500,'link':{'src':'finGoal','ref':fid}}})
        await add(g,{'name':'tren','meter':{'type':'link','from':0,'to':1,'link':{'src':'trainCount'}}})
        await add(g,{'name':'nawyk','meter':{'type':'link','from':0,'to':1,'link':{'src':'habit','ref':hid,'param':'s'}}})
        await pg.goto(U+'#/'); await w(100)
        chk('CE2 dane wyjściowe: nic nie zaliczone', [x[1] for x in await mss()]==[False]*3, await mss())
        await ev("Fin.goalSave(Object.assign({},Fin.goals()[0],{saved:600}))"); await w(60)
        chk('CE2 po zmianie w Finansach', (await mss())[0][1], await mss())
        await ev("Train.upsert({d:Core.todayKey(),tags:[],ex:[]})"); await w(60)
        chk('CE2 po zmianie w Treningu', (await mss())[1][1], await mss())
        await ev("Habits.setDone(Habits.own()[0],Core.todayKey(),true)"); await w(60)
        chk('CE2 po zmianie w Nawykach', (await mss())[2][1], await mss())
        # usunięcie źródła w tle nie odpina; otwarcie Celów odpina jak dotąd
        await ev("([g,f])=>{ Goals.msSave(g,{name:'fin2',meter:{type:'link',from:0,to:9000,link:{src:'finGoal',ref:f}},steps:[]}); }",[g,fid])
        await pg.goto(U+'#/'); await w(100)
        await ev("(f)=>{ window._fx=Fin.exportData(); Fin.goalRemove(f); }", fid); await w(60)
        det=lambda: ev("!!Goals.all()[0].ms[3].meter.detached")
        chk('CE2 usunięcie źródła: odświeżenie w tle nie odpina', not await det())
        await ev("Fin.importData(window._fx)"); await w(60)
        chk('CE2 źródło wraca – miernik nadal podpięty', not await det() and await ev("Goals.all()[0].ms[3].meter.cur")==600)
        await ev("(f)=>Fin.goalRemove(f)", fid); await w(60); await open_detail(g)
        chk('Odpięcie po otwarciu celu jak dotąd', await det() and await ev("Goals.all()[0].ms[3].meter.cur")==600, [await ev("Goals.all()[0].ms[3].meter"), await ev("Fin.goals()"), pg.url])

        # ---------- CE3a – cofnięcie ręczne ----------
        await fresh()
        await weight(89.6); g=await new_goal()
        mid=await add(g,{'name':'90 kg','meter':meter_w})
        await ev("(Y)=>{ const x=Goals.exportData(); x.goals[0].ms[0].doneAt=Y; Goals.importData(x); }", Y)
        await open_detail(g)
        await click(f'[data-a=gmstog][data-id="{mid}"]')
        txt=await dlg()
        chk('CE3a pytanie – próg nadal spełniony', 'Cofnąć zaliczenie?' in txt and 'Kamień „90 kg”: z 92 do 90 kg, teraz 89,6 kg.' in txt and 'zaliczy się ponownie od razu' in txt, txt)
        await pg.screenshot(path=SH+'ce3a-met.png')
        await click('[data-a=goalcfmno]')
        chk('CE3a „Anuluj” nic nie zmienia', await ndlg()==0 and (await goal())['ms'][0]['doneAt']==Y)
        await click(f'[data-a=gmstog][data-id="{mid}"]'); await pg.keyboard.press('Escape'); await w(80)
        chk('CE3a Escape zamyka', await ndlg()==0)
        await click(f'[data-a=gmstog][data-id="{mid}"]'); await click('[data-a=goalcfmok]')
        m=(await goal())['ms'][0]
        chk('CE3a przy spełnionym progu zalicza się od razu z dzisiejszą datą', m['done'] and m['doneAt']==T, m)
        await weight(90.4); await w(80); await open_detail(g); await click(f'[data-a=gmstog][data-id="{mid}"]')
        txt=await dlg()
        chk('CE3a pytanie – próg niespełniony, bez ostrzeżenia', 'teraz 90,4 kg. Wartość nie spełnia już progu – kamień wróci do niezaliczonych.' in txt and await pg.locator('.gnote2').count()==0, txt)
        await pg.screenshot(path=SH+'ce3a-unmet.png')
        await click('[data-a=goalcfmok]')
        m=(await goal())['ms'][0]
        chk('CE3a cofnięte', not m['done'] and m['doneAt'] is None, m)
        await pg.click(f'[data-a=gmstog][data-id="{mid}"]', force=True); await w(80)
        chk('Niezaliczony z miernikiem nadal nie odhacza się ręcznie', await ndlg()==0 and 'liczy się sam z miernika' in await pg.inner_text('.gmsg'))
        # edycja zaliczonego: wartość poniżej progu nie cofa (decyzja 1A)
        nm=await add(g,{'name':'liczbowy','meter':{'type':'number','from':0,'to':10,'cur':10}})
        await ev("([g,i])=>Goals.msSave(g,{id:i,name:'liczbowy',meter:{type:'number',from:0,to:10,cur:2},steps:[]})",[g,nm])
        chk('CE3 edycja wartości zaliczonego nie cofa', (await goal())['ms'][1]['done'])

        # ---------- CE4 ----------
        await fresh()
        g=await new_goal()
        a1=await add(g,{'name':'bez terminu'}); a2=await add(g,{'name':'z terminem','due':T}); await add(g,{'name':'termin dawny','due':await day(-60)})
        await ev("([g,i])=>Goals.msToggle(g,i,true)",[g,a1])
        r=await ev("Goals.periodStats(Core.addDays(Core.todayKey(),-29),Core.todayKey())")
        chk('CE4 liczone tylko kamienie z terminem w okresie', r=={'done':1,'plan':1}, r)
        await ev("([g,i])=>Goals.msRemove(g,i)",[g,a2]); await pg.goto(U+'#/goals/progress'); await w(120)
        chk('CE4 opis także gdy są tylko zaliczone', 'Kamienie z terminem w okresie: 0 · zaliczone w okresie: 1' in await pg.inner_text('.gsum'), await pg.inner_text('.gsum'))

        # ---------- CE5, CE5a ----------
        await fresh()
        g=await new_goal()
        p1=await add(g,{'name':'jedyny','due':T})
        await pg.goto(U+'#/plan/day'); await w(150); await click('.mod-goal .subtog'); await click('.mod-goal .subchk >> nth=0')
        await pg.goto(U); await pg.reload(); await w(200); await open_detail(g)
        chk('CE5 zaliczony w planie dnia – pytanie przy otwarciu celu', await ask()==1)
        await open_detail(g)
        chk('CE5 pytanie zostaje do odpowiedzi', await ask()==1)
        await click('.gask [data-a=gnotyet]'); await pg.reload(); await w(200)
        chk('CE5a po „Jeszcze nie” nie wraca', await ask()==0)
        await click(f'[data-a=gmstog][data-id="{p1}"]'); 
        chk('CE5a cofnięcie – bez pytania', await ask()==0)
        await click(f'[data-a=gmstog][data-id="{p1}"]')
        chk('CE5a ponowne zaliczenie przywraca pytanie (3A)', await ask()==1)
        await click('.gask [data-a=gnotyet]')
        p2=await add(g,{'name':'nowy'}); await open_detail(g)
        chk('CE5a nowy niezaliczony – bez pytania', await ask()==0)
        await click(f'[data-a=gmstog][data-id="{p2}"]')
        chk('CE5a zaliczenie nowego kamienia przywraca pytanie', await ask()==1)
        await click('.gask [data-a=gfinish]')
        chk('Wszystkie zaliczone: „Zrealizuj cel” bez okna', await ndlg()==0 and (await goal())['status']=='done')
        await click('[data-a=gresume]'); 
        chk('4A: po „Przywróć do aktywnych” bez pytania', await ask()==0 and (await goal())['status']=='active')
        await open_detail(g)
        chk('4A: także przy kolejnym otwarciu, do następnego zaliczenia', await ask()==0)
        # dane sprzed v67
        await ev("(()=>{ const x=Goals.exportData(); delete x.goals[0].noAsk; Goals.importData(x); })()"); await open_detail(g)
        chk('4A: starsze dane ze wszystkimi zaliczonymi – pytanie przy otwarciu', await ask()==1)
        await click('.gask [data-a=gnotyet]')
        await ev("(()=>{ const x=JSON.parse(JSON.stringify(Goals.exportData())); Goals.wipe(); Goals.importData(x); })()")
        chk('Kopia zachowuje „Jeszcze nie”', (await goal()).get('noAsk')==True)

        # ---------- CE6, CE6a ----------
        await fresh()
        g=await new_goal('Ogródek')
        c1=await add(g,{'name':'a'}); await add(g,{'name':'b'}); await add(g,{'name':'c'})
        await ev("([g,i])=>Goals.msToggle(g,i,true)",[g,c1]); await open_detail(g)
        await click('[data-a=gfinish]')
        txt=await dlg()
        chk('CE6 potwierdzenie z liczbą', 'Zrealizować cel?' in txt and 'Niezaliczone kamienie: 2 z 3. Cel trafi do archiwum, a kamienie zostaną niezaliczone.' in txt, txt)
        await pg.screenshot(path=SH+'ce6.png')
        await click('[data-a=goalcfmno]')
        chk('CE6 „Anuluj” – cel nadal aktywny', (await goal())['status']=='active')
        await click('a.gbtn.edit'); await click('[data-a=gfstatus][data-v=done]'); await pg.fill('#g-name','Ogródek 2'); await click('[data-a=gfsave]')
        chk('CE6a formularz pyta przed zapisem', await ndlg()==1 and (await goal())['status']=='active' and (await goal())['name']=='Ogródek')
        await pg.screenshot(path=SH+'ce6a.png')
        await click('[data-a=goalcfmno]')
        chk('CE6a „Anuluj” zostawia formularz', await pg.input_value('#g-name')=='Ogródek 2' and (await goal())['status']=='active')
        await click('[data-a=gfsave]'); await click('[data-a=goalcfmok]',200)
        x=await goal()
        chk('CE6a po potwierdzeniu zapis, kamienie niezaliczone', x['status']=='done' and x['name']=='Ogródek 2' and [m['done'] for m in x['ms']]==[True,False,False], x)
        await pg.goto(U+'#/goals/edit/%d'%g); await w(150); await click('[data-a=gfsave]',200)
        chk('CE6a ponowny zapis zrealizowanego bez pytania', await ndlg()==0 and '#/goals/edit' not in pg.url, pg.url)
        await ev("(g)=>Goals.setStatus(g,'active')",g); await open_detail(g); await click('[data-a=gfinish]'); await click('[data-a=goalcfmok]')
        chk('CE6 po potwierdzeniu w archiwum', (await goal())['status']=='done')

        # ---------- CE7, CE8 ----------
        await fresh()
        g=await new_goal()
        await click('[data-a=gmsnew]'); await pg.fill('#gm-name','Zapisać się na bieg')
        await pg.fill('#gm-step','Wybrać bieg'); await pg.press('#gm-step','Enter'); await w(60)
        await pg.fill('#gm-step','  Opłacić start  '); await click('[data-a=gmssave]')
        st=[s['name'] for s in (await goal())['ms'][0]['steps']]
        chk('CE8 wpisany krok bez „Dodaj” zapisany', st==['Wybrać bieg','Opłacić start'], st)
        mid=(await goal())['ms'][0]['id']
        await ev("([g,m])=>Goals.stepToggle(g,m,Goals.get(g).ms[0].steps[0].id,true)",[g,mid]); await open_detail(g)
        await click(f'[data-a=gmsedit][data-id="{mid}"]'); await pg.fill('#gm-step','Trzeci'); await click('[data-a=gmtype][data-v=number]')
        await pg.fill('#gm-from','0'); await click('[data-a=gmssave]')
        chk('CE7 najpierw błędy pól', await ndlg()==0 and 'Wpisz liczby' in await pg.inner_text('.gsheet'))
        await pg.fill('#gm-to','5'); await click('[data-a=gmssave]')
        txt=await dlg()
        chk('CE7 ostrzeżenie z liczbą kroków (także niezapisany)', 'Usunąć kroki?' in txt and 'znikną jego kroki: 3 (odhaczone: 1).' in txt, txt)
        chk('CE7 okno nad oknem kamienia (klikalne)', await ev("(()=>{ const b=document.querySelector('[data-a=goalcfmok]'), r=b.getBoundingClientRect(); return b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)); })()"))
        await pg.screenshot(path=SH+'ce7.png')
        await click('[data-a=goalcfmno]')
        chk('CE7 „Anuluj” – nic nie zapisane, okno kamienia zostaje', len((await goal())['ms'][0]['steps'])==2 and await pg.locator('.gsheet').count()==1)
        await click('[data-a=gmssave]'); await click('[data-a=goalcfmok]')
        m=(await goal())['ms'][0]
        chk('CE7 po potwierdzeniu miernik bez kroków', m['steps']==[] and m['meter']['to']==5 and await pg.locator('.gsheet').count()==0, m)
        await click('[data-a=gmsnew]'); await pg.fill('#gm-name','Nowy'); await pg.fill('#gm-step','coś'); await click('[data-a=gmtype][data-v=number]'); await pg.fill('#gm-from','0'); await pg.fill('#gm-to','1'); await click('[data-a=gmssave]')
        chk('CE7 (6A) także dla niezapisanego kroku w nowym kamieniu', await ndlg()==1 and 'kroki: 1 (odhaczone: 0)' in await dlg())

        # ---------- CE9, CE9a ----------
        await fresh()
        g=await new_goal()
        await add(g,{'name':'Pierwszy','due':await day(9)})
        chk('CE9 jeden kamień – bez uchwytu', (await open_detail(g)) is None and await pg.locator('.gmsgrip').count()==0)
        await add(g,{'name':'Drugi','due':await day(3),'steps':[{'name':'k1'},{'name':'k2'}]})
        await add(g,{'name':'Trzeci','due':await day(6),'meter':{'type':'number','from':0,'to':10,'cur':3}})
        await open_detail(g)
        order=lambda: ev("Goals.all()[0].ms.map(m=>m.name)")
        nxt=lambda: ev("Goals.nextMs(Goals.all()[0]).name")
        chk('CE9 uchwyty od 2 kamieni', await pg.locator('.gmsgrip').count()==3)
        chk('CE9a następny = pierwszy niezaliczony na liście (nie najwcześniejszy)', await nxt()=='Pierwszy', await nxt())
        async def drag(i, to):
            a=await pg.locator('.gmsgrip').nth(i).bounding_box(); t=await pg.locator('.gms').nth(to).bounding_box()
            x=a['x']+a['width']/2; y=a['y']+a['height']/2
            await pg.mouse.move(x,y); await pg.mouse.down()
            await pg.mouse.move(x, t['y']+(10 if to<i else t['height']-4), steps=12)
            await w(200); await pg.screenshot(path=SH+f'ce9-drag{i}{to}.png'); await pg.mouse.up(); await w(120)
        await drag(2,0)
        chk('CE9 przeciągnięcie na początek', await order()==['Trzeci','Pierwszy','Drugi'], await order())
        await drag(0,2)
        chk('CE9 przeciągnięcie na koniec', await order()==['Pierwszy','Drugi','Trzeci'], await order())
        await pg.locator('.gmsgrip').nth(1).focus(); await pg.keyboard.press('ArrowUp'); await w(80)
        chk('CE9 strzałka w górę, fokus zostaje na uchwycie', await order()==['Drugi','Pierwszy','Trzeci'] and 'Drugi' in await ev("document.activeElement.getAttribute('aria-label')"), await order())
        await pg.keyboard.press('ArrowUp'); await w(60); await pg.keyboard.press('ArrowDown'); await w(60); await pg.keyboard.press('ArrowDown'); await w(60); await pg.keyboard.press('ArrowDown'); await w(60)
        chk('CE9 strzałki nie wychodzą poza listę', await order()==['Pierwszy','Trzeci','Drugi'], await order())
        await pg.keyboard.press('ArrowUp'); await w(60); await pg.keyboard.press('ArrowUp'); await w(60)
        await pg.reload(); await w(200)
        chk('CE9 kolejność zapamiętana', await order()==['Drugi','Pierwszy','Trzeci'] and await pg.locator('.gmsn').all_inner_texts()==['Drugi','Pierwszy','Trzeci'])
        chk('CE9a następny po zmianie kolejności', await nxt()=='Drugi')
        await pg.screenshot(path=SH+'ce9.png')
        r=await ev("Goals.dayItems(Core.todayKey()).map(x=>x.title)")
        chk('CE9 wiersz „Cele” w planie w kolejności kamieni', r[0].startswith('k1 · Drugi') and r[2].startswith('Pierwszy'), r)
        sm=await ev("Goals.month(Core.addDays(Core.todayKey(),3).slice(0,7)).next.name")
        chk('Podsumowanie: „Najbliższy” nadal wg terminu', sm=='Drugi', sm)

        # ---------- wąski ekran i przeciąganie dotykiem ----------
        for width in (320,390):
            c=await b.new_context(viewport={'width':width,'height':700}, has_touch=True, is_mobile=True); m=await c.new_page(); m.on('pageerror', lambda e: errs.append(str(e)))
            await m.goto(U); await m.wait_for_timeout(250)
            g=await m.evaluate("()=>{ const g=Goals.upsert({name:'Wąski',status:'active'}).goal.id; ['Kamień z bardzo długą nazwą do zawijania w wierszu','Drugi'].forEach(n=>Goals.msSave(g,{name:n,meter:null,steps:[{name:'k'}]})); return g; }")
            await m.goto(U+'#/goals/g/%d'%g); await m.wait_for_timeout(200)
            fits=lambda sel: m.evaluate("(s)=>{ const els=[...document.querySelectorAll(s)]; return els.length>0 && els.every(e=>{ const r=e.getBoundingClientRect(); return r.left>=0 && r.right<=innerWidth+0.5 && e.scrollWidth<=e.clientWidth+1; }); }", sel)
            chk(f'{width} px: wiersze z uchwytem mieszczą się', await fits('.gmsrow'))
            for dsel,label in [('[data-a=gfinish]','Zrealizować cel'),]:
                await m.click(dsel); await m.wait_for_timeout(100)
                chk(f'{width} px: okno „{label}” i przyciski mieszczą się', await fits('.gdlg') and await fits('.gdlg button'))
                await m.click('[data-a=goalcfmno]'); await m.wait_for_timeout(80)
            await m.click('[data-a=gmsedit] >> nth=0'); await m.click('[data-a=gmtype][data-v=number]'); await m.fill('#gm-from','0'); await m.fill('#gm-to','1'); await m.click('[data-a=gmssave]'); await m.wait_for_timeout(100)
            chk(f'{width} px: okno „Usunąć kroki?” mieści się', await fits('.gdlg') and await fits('.gdlg button'))
            await m.click('[data-a=goalcfmno]'); await m.click('[data-a=gshclose] >> nth=1'); await m.wait_for_timeout(100)
            cdp=await c.new_cdp_session(m)
            a=await m.locator('.gmsgrip').nth(0).bounding_box(); t=await m.locator('.gms').nth(1).bounding_box()
            x=a['x']+a['width']/2; y=a['y']+a['height']/2; end=t['y']+t['height']-2
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
            for i in range(1,11):
                await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x,'y':y+(end-y)*i/10}]}); await m.wait_for_timeout(20)
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); await m.wait_for_timeout(200)
            r=await m.evaluate("Goals.all()[0].ms.map(x=>x.name)")
            chk(f'{width} px: przeciągnięcie dotykiem (emulacja) zmienia kolejność', r[0]=='Drugi', r)
            await c.close()

        chk('brak błędów JS', not errs, errs)
        await b.close()
    print('\nWYNIK', ok)

asyncio.run(main()); srv.terminate()
