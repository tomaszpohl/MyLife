import asyncio, subprocess, time, sys, os, json
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw
OUT='/home/claude/audit/full/'; os.makedirs(OUT, exist_ok=True)
srvA = subprocess.Popen([sys.executable,'-m','http.server','8991','-d','/home/claude/mylive'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
srvM = subprocess.Popen([sys.executable,'-m','http.server','8992','-d','/home/claude/mockrt3'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
A='http://localhost:8991/'; M='http://localhost:8992/'
PDF='/home/claude/pdfs/named/Tomasz_Pohl_jadłospis_2_modyfikacja_06.07.2026.pdf'
SEED = r"""()=>{ const T=Core.todayKey(), D=(n)=>Core.addDays(T,n);
  const mk=(title,o)=>{const t=Core.blankTask(T); t.title=title; Object.assign(t,o||{}); return Core.upsert(t);};
  mk('Spotkanie zespołu',{time:'11:00',repeat:{type:'weekly',days:[1]}});
  const z=mk('Zakupy spożywcze'); Core.addSub(z.id,'Mleko i jajka'); Core.addSub(z.id,'Chleb i pieczywo'); Core.addSub(z.id,'Warzywa i owoce');
  const w=mk('Wizyta u dentysty',{time:'16:00'}); Core.addSub(w.id,'Zabrać kartę'); Core.addSub(w.id,'Potwierdzić termin');
  mk('Opłacić internet',{repeat:{type:'monthly'}}); mk('Czytanie 30 minut',{repeat:{type:'daily'}});
  for (let i=1;i<5;i++){ const t=Core.blankTask(D(i)); t.title='Zadanie '+i; Core.upsert(t); const u=Core.blankTask(D(-i)); u.title='Wcześniej '+i; Core.upsert(u); }
  TrainRec.upsert({id:0,name:'Spacer',dur:'30',start:D(-10),rep:{type:'daily'}});
  TrainRec.upsert({id:0,name:'Rozciąganie',dur:'15',start:D(-10),rep:{type:'daily'}});
  const S=(n,kg,r)=>({n:n,kg:kg,reps:r});
  Train.upsert({id:0,d:D(-9),name:'Trening A – klatka i triceps',tags:['siłowy'],ex:[{name:'Wyciskanie sztangi leżąc',kind:'str',bw:false,sets:[S(3,45,10)]},{name:'Pompki',kind:'str',bw:true,sets:[S(3,0,12)]}]});
  Train.upsert({id:0,d:D(-2),name:'Trening A – klatka i triceps',tags:['siłowy'],pol:{kcal:438,hrAvg:121,hrMax:156,load:70,min:61,pid:'px',d:D(-2),start:'18:00',name:'Trening siłowy',auto:true},ex:[{name:'Wyciskanie sztangi leżąc',kind:'str',bw:false,sets:[S(3,50,10),S(2,60,6)]},{name:'Pompki',kind:'str',bw:true,sets:[S(3,0,15)]}]});
  Train.upsert({id:0,d:D(-5),name:'Rower',tags:['kondycja'],ex:[{name:'Rower stacjonarny',kind:'car',min:40,iv:false,ivs:[],watts:150,km:15}]});
  Train.upsert({id:0,d:D(-1),name:'Bieganie',src:'polar',pid:'p1',sport:'RUNNING',pol:{kcal:420,hrAvg:140,hrMax:165,load:60,min:47},tags:[],ex:[{name:'Bieganie',kind:'car',min:47,iv:false,ivs:[],watts:null,km:8.2}]});
  Train.planUpsert({name:'Trening A – klatka i triceps',tags:['siłowy'],ex:[{name:'Wyciskanie sztangi leżąc',kind:'str',bw:false,sets:[S(3,50,10)]},{name:'Pompki',kind:'str',bw:true,sets:[S(3,0,15)]}]});
  const c=Fin.activeCats();
  Fin.addExpenses([{date:T,desc:'Zakupy spożywcze',amt:84.9,cat:c[0].id},{date:T,desc:'Śniadanie na mieście',amt:12.5,cat:c[0].id},{date:D(-1),desc:'Paliwo',amt:250,cat:c[1].id},{date:D(-2),desc:'Kino',amt:60,cat:c[2].id},{date:D(-4),desc:'Apteka',amt:43,cat:c[3].id}]);
  Fin.addIncome({date:D(-5),desc:'Wypłata',amt:7800,cat:Fin.ICATS[0].id}); Fin.addIncome({date:D(-3),desc:'Odsetki z lokaty',amt:130,cat:Fin.ICATS[0].id});
  Fin.addItem('a','Konto osobiste',8400); Fin.addItem('a','Fundusze inwestycyjne',41500); Fin.addItem('a','Samochód',38000); Fin.addItem('l','Kredyt samochodowy',14200); Fin.addItem('l','Karta kredytowa',1150);
  Fin.setCushGoal(5000,6); Fin.cushAddNew('Konto oszczędnościowe',32000,100);
  Fin.goalSave({name:'Wakacje',target:8000,saved:2500}); Fin.goalSave({name:'Nowy laptop',target:6000,saved:1200});
  Fin.invSave({amt:500,goal:'Emerytura',d:D(-20)}); Fin.invSave({amt:800,goal:'Emerytura',d:D(-50)});
  Settle.addDebt('recv','Anna',120,'Bilety do kina',D(-9)); Settle.addDebt('recv','Marek',300,'Pożyczka',D(-20)); Settle.addDebt('owe','Tomek',80,'Obiad',D(-3));
  const g=Settle.addGroup('Wyjazd w góry',['Ola','Kuba','Ewa']); Settle.addPay(g.id,'Ola',600,'Nocleg',D(-14),[]); Settle.addPay(g.id,'Kuba',240,'Paliwo',D(-14),[]); Settle.addPay(g.id,'Ewa',90,'Zakupy spożywcze',D(-13),['Ola','Ewa']); Settle.addPay(g.id,'Kuba',150,'Kolacja',D(-13),[]); Settle.setMe(g.id,'Ola');
  Settle.addGroup('Urodziny Marty',['Ola','Piotr']);
  [86.2,85.7,85.3,84.9,84.6].forEach((kg,i)=>Diet.setWeight(D(-14+i*3),kg));
  return {g:g.id, w:Train.list().find(x=>x.pol&&!x.src).id, p:Train.plans()[0].id, t:z.id};
}"""
# (nazwa, plik makiety, akcje makiety, trasa aplikacji, akcje aplikacji)
S = [
 ('Main','Main',[],'#/',[]),
 ('Today','Today',[],'#/today',[]),
 ('Summary','Summary',[],'#/summary',[]),
 ('Search','Search',[],'#/search',[]),
 ('Day','Day',[],'#/plan/day',[]),
 ('Day-podzadania','Day',['aria:Rozwiń podzadania: Zakupy'],'#/plan/day',['css:.row-wrap:has(.title:text("Zakupy")) [data-a=subtog]']),
 ('Week','Week',[],'#/plan/week',[]),
 ('Week-rozwiniete','Week',['aria:Rozwiń wszystko'],'#/plan/week',['css:[data-a=wall]']),
 ('Month','Month',[],'#/plan/month',[]),
 ('AddTask','AddTask',[],'#/task/new',[]),
 ('Recurrence','Recurrence',[],'#/task/new',['css:[data-a=replist]','css:[data-a=custom]']),
 ('EditTask','EditTask',[],'#/task/{t}',[]),
 ('Settings','Settings',[],'#/settings',[]),
 ('Settings-dieta','Settings',['aria:Dieta: import'],'#/settings',['css:[data-a=dsetgroup]']),
 ('Settings-finanse','Settings',['aria:Finanse: eksport'],'#/settings',['css:[data-a=xltog][data-k=xf]']),
 ('Settings-trening','Settings',['aria:Trening: eksport'],'#/settings',['css:[data-a=xltog][data-k=xt]']),
 ('Settings-kalendarz','Settings',['aria:Kalendarz Google'],'#/settings',['text:Kalendarz Google']),
 ('Settings-polar','Settings',['aria:Polar Flow'],'#/settings',['text:Polar Flow']),
 ('SyncErrors','SyncErrors',[],'#/syncerr',[]),
 ('DietHome','DietHome',[],'#/diet',[]),
 ('DietEmpty','DietEmpty',[],None,[]),
 ('DietMenuList','DietMenuList',[],'#/diet/menus',[]),
 ('DietMenu','DietMenu',[],'#/diet/menu/{m}',[]),
 ('DietMenu-dzien','DietMenu',['text:Dzień 1'],'#/diet/menu/{m}',['css:.mdtog >> nth=0']),
 ('DietPlan-dzien','DietPlan',[],'#/diet/plan',[]),
 ('DietPlan-tydzien','DietPlan',['text:Tydzień'],'#/diet/plan',['css:[data-a=dplanview][data-v=week]']),
 ('DietPlan-miesiac','DietPlan',['text:Miesiąc'],'#/diet/plan',['css:[data-a=dplanview][data-v=month]']),
 ('DietPlan-przepis','DietPlan',['aria:Pokaż przepis: I'],'#/diet/plan',['css:[data-a=dprec] >> nth=0']),
 ('DietPlan-zmien','DietPlan',['aria:Zmień posiłek: I'],'#/diet/plan',['css:[data-a=dchange] >> nth=0']),
 ('DietShopping-wybor','DietShopping',[],'#/diet/shop',[]),
 ('DietShopping-lista','DietShopping',['aria:PN 19.10.2026: zaznacz','aria:WT 20.10.2026: zaznacz','text:Generuj listę'],'#/diet/shop',['css:[data-a=dshopday] >> nth=0','css:[data-a=dshopday] >> nth=1','css:[data-a=dshopgen]']),
 ('DietJournal-dzien','DietJournal',[],'#/diet/journal',[]),
 ('DietJournal-statystyki','DietJournal',['text:Statystyki'],'#/diet/journal',['css:[data-a=djtab][data-v=stats]']),
 ('DietJournal-przepis','DietJournal',['aria:Pokaż przepis: I'],'#/diet/journal',['css:[data-a=djrec] >> nth=0']),
 ('DietJournal-aktywnosc','DietJournal',['text:Dodaj aktywność'],'#/diet/journal',['css:[data-a=dacttoggle]']),
 ('DietWeight','DietWeight',[],'#/diet/weight',[]),
 ('DietBody','DietBody',[],'#/diet/body',[]),
 ('DietBody-reczne','DietBody',['text:Dodaj wyniki ręcznie'],'#/diet/body',['css:[data-a=bdmanual]']),
 ('FinHome','FinHome',[],'#/fin',[]),
 ('FinHome-dodaj','FinHome',['text:Dodaj wydatek'],'#/fin',['css:[data-a=faddopen] >> nth=0']),
 ('FinWorth','FinWorth',[],'#/fin/worth',[]),
 ('FinWorth-dodaj','FinWorth',['aria:Dodaj aktywo'],'#/fin/worth',['css:[data-a=fwaddopen]']),
 ('FinExpenses-lista','FinExpenses',[],'#/fin/exp',[]),
 ('FinExpenses-kategorie','FinExpenses',['text:Kategorie'],'#/fin/exp/cat',[]),
 ('FinExpenses-edycja','FinExpenses',['aria:Edytuj wydatek'],'#/fin/exp',['css:[data-a=fexedit] >> nth=0']),
 ('FinPlan-miesiac','FinPlan',[],'#/fin/plan',[]),
 ('FinPlan-rok','FinPlan',['text:Rok'],'#/fin/plan',['css:[data-a=fpscope][data-v=year]']),
 ('FinCushion','FinCushion',[],'#/fin/cush',[]),
 ('FinCushion-cel','FinCushion',['aria:Zmień cel poduszki'],'#/fin/cush',['css:[data-a=fcgoal]']),
 ('FinGoals','FinGoals',[],'#/fin/goals',[]),
 ('FinGoals-dodaj','FinGoals',['text:Dodaj cel'],'#/fin/goals',['css:[data-a=fgnew]']),
 ('FinInvest-statystyki','FinInvest',[],'#/fin/inv',[]),
 ('FinInvest-roi','FinInvest',['text:ROI'],'#/fin/inv',['css:[data-a=fvtab][data-v=roi]']),
 ('FinInvest-historia','FinInvest',['text:Historia wpłat'],'#/fin/inv',['css:[data-a=fvtab][data-v=hist]']),
 ('FinInvest-dodaj','FinInvest',['text:Dodaj inwestycję'],'#/fin/inv',['css:[data-a=fvnew]']),
 ('FinResult-miesiac','FinResult',[],'#/fin/result',[]),
 ('FinResult-rok','FinResult',['text:Rok'],'#/fin/result',['css:[data-a=frperiod][data-v=year]']),
 ('FinResult-zakres','FinResult',['text:Zakres'],'#/fin/result',['css:[data-a=frperiod][data-v=range]']),
 ('FinResult-przychod','FinResult',['text:Dodaj przychód'],'#/fin/result',['css:[data-a=fraddopen]']),
 ('TrainHome','TrainHome',[],'#/train',[]),
 ('TrainPlan','TrainPlan',[],'#/train/plan',[]),
 ('TrainPlan-zaplanuj','TrainPlan',['text:Zaplanuj trening'],'#/train/plan',['css:[data-a=trsched]']),
 ('TrainPlanEdit','TrainPlanEdit',[],'#/train/plan/{p}',[]),
 ('TrainActivity','TrainActivity',[],'#/train/cal',[]),
 ('TrainHistory','TrainHistory',[],'#/train/history',[]),
 ('TrainDay','TrainDay',[],'#/train/day/{w}',[]),
 ('TrainEdit','TrainEdit',[],'#/train/edit/new',[]),
 ('TrainEdit-kategorie','TrainEdit',['aria:Wybierz kategorie'],'#/train/edit/new',['css:[data-a=trcatopen]']),
 ('TrainProgress-cwiczenie','TrainProgress',[],'#/train/progress',[]),
 ('TrainProgress-kategorie','TrainProgress',['text:Wg kategorii'],'#/train/progress',['css:[data-a=trpview][data-v=tag]']),
 ('TrainRecur-lista','TrainRecur',[],'#/train/recur',[]),
 ('TrainRecur-statystyki','TrainRecur',['text:Statystyki'],'#/train/recur',['css:[data-a=tctab][data-v=stats]']),
 ('TrainRecur-dodaj','TrainRecur',['text:Dodaj aktywność'],'#/train/recur',['css:[data-a=tcnew]']),
 ('SettleHome','SettleHome',[],'#/settle',[]),
 ('SettleDebts-naleznosci','SettleDebts',[],'#/settle/debts',[]),
 ('SettleDebts-zobowiazania','SettleDebts',['text:Zobowiązania'],'#/settle/debts',['css:[data-a=sdtab][data-v=owe]']),
 ('SettleDebts-dodaj','SettleDebts',['text:Dodaj należność'],'#/settle/debts',['css:[data-a=sdnew]']),
 ('SettleGroups','SettleGroups',[],'#/settle/groups',[]),
 ('SettleGroups-nowe','SettleGroups',['text:Nowe rozliczenie'],'#/settle/groups',['css:[data-a=sgnew]']),
 ('SettleGroup','SettleGroup',[],'#/settle/group/{g}',[]),
 ('SettleGroup-platnosc','SettleGroup',['text:Dodaj płatność'],'#/settle/group/{g}',['css:[data-a=spnew]']),
 ('SettleCalc','SettleCalc',[],'#/settle/calc/{g}',[]),
]
async def act(pg, a, log):
    kind, v = a.split(':',1)
    try:
        if kind=='css': await pg.locator(v).first.click(timeout=3000)
        elif kind=='text': await pg.get_by_text(v, exact=False).first.click(timeout=3000)
        elif kind=='aria': await pg.locator(f'[aria-label^="{v}"]').first.click(timeout=3000)
        await pg.wait_for_timeout(350)
    except Exception as e: log.append(f'{a}: {str(e)[:80]}')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pa=await b.new_page(viewport={'width':390,'height':844}); pm=await b.new_page(viewport={'width':390,'height':844})
        await pa.goto(A); await pa.evaluate("localStorage.clear()"); await pa.reload(); await pa.wait_for_timeout(200)
        await pa.goto(A+'#/settings'); await pa.wait_for_timeout(150)
        if await pa.locator('[data-a=dpickpdf]').count()==0: await pa.click('[data-a=dsetgroup]')
        async with pa.expect_file_chooser() as fc: await pa.click('[data-a=dpickpdf]')
        await (await fc.value).set_files(PDF); await pa.click('[data-a=dimport]'); await pa.wait_for_selector('.modal-wrap', timeout=60000)
        await pa.click('[data-a=dfirstok]'); await pa.wait_for_timeout(150)
        if await pa.locator('[data-a=dsimok]').count(): await pa.click('[data-a=dsimok]'); await pa.wait_for_timeout(150)
        await pa.evaluate("Diet.activate(Diet.menus()[0].id, Core.addDays(Core.todayKey(),-3))")
        ids=await pa.evaluate(SEED); ids['m']=await pa.evaluate("Diet.menus()[0].id")
        await pa.evaluate("""()=>{const T=Core.todayKey(); const s=Diet.planFor(T).meals.map(m=>m.slot); Diet.markMeal(T,s[0],'eaten'); Diet.markMeal(T,s[1],'eaten');}""")
        snap=await pa.evaluate("JSON.stringify(Object.assign({},localStorage))")
        logs={}
        for name,mk,ma,rt,aa in S:
            log=[]
            await pm.goto(M+mk+'.dc.html'); await pm.wait_for_timeout(1100)
            for a in ma: await act(pm,a,log)
            await pm.screenshot(path=OUT+name+'_m.png')
            if rt:
                await pa.evaluate("(s)=>{localStorage.clear(); const o=JSON.parse(s); for (const k in o) localStorage.setItem(k,o[k]);}", snap)
                await pa.goto(A+'#/'); await pa.reload(); await pa.wait_for_timeout(250)
                await pa.goto(A+rt.format(**ids)); await pa.wait_for_timeout(400)
                for a in aa: await act(pa,a,log)
                await pa.screenshot(path=OUT+name+'_a.png')
            else:
                await pa.evaluate("localStorage.clear()"); await pa.goto(A+'#/'); await pa.reload(); await pa.wait_for_timeout(250); await pa.goto(A+'#/diet'); await pa.wait_for_timeout(400)
                await pa.screenshot(path=OUT+name+'_a.png')
                await pa.evaluate("(s)=>{localStorage.clear(); const o=JSON.parse(s); for (const k in o) localStorage.setItem(k,o[k]);}", snap)
            if log: logs[name]=log
        await b.close()
    srvA.terminate(); srvM.terminate()
    print(json.dumps(logs, ensure_ascii=False, indent=1))
    names=[x[0] for x in S]
    for i in range(0,len(names),3):
        grp=names[i:i+3]; W=390*2*len(grp)+20*(len(grp)-1); im=Image.new('RGB',(W,880),'white'); d=ImageDraw.Draw(im); x=0
        for n in grp:
            d.text((x+4,2),n+' – MAKIETA',fill='black'); d.text((x+394,2),n+' – APLIKACJA',fill='black')
            im.paste(Image.open(OUT+n+'_m.png'),(x,20)); im.paste(Image.open(OUT+n+'_a.png'),(x+390,20)); x+=780+20
        im.save(OUT+'cmp_%02d.png'%(i//3))
    print('pary:', len(names), 'zestawień:', (len(names)+2)//3)
asyncio.run(main())
