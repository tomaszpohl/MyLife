# v65: RZ1–RZ6 i N1 w module Rozliczenia. Dane zmyślone.
from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys, json
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9006','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9006)
U='http://localhost:9006/'
SH=shots('65')
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')
BAD='Nieprawidłowa kwota. Wpisz np. 1234, 1234,5 albo 1234,56'

EV={}; NEV=[0]
def stamp(sec=0): return time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime(time.time()+sec))
async def api(route):
    r=route.request; m=r.method; path=r.url.split('/events')[1].split('?')[0].strip('/')
    if m=='GET' and not path: body={'items':list(EV.values())}
    elif m=='GET': body=EV.get(path,{'status':'cancelled'})
    elif m=='POST':
        NEV[0]+=1; e=json.loads(r.post_data); e.update(id='ev%d'%NEV[0], updated=stamp()); EV[e['id']]=e; body=e
    elif m=='PATCH': e=EV[path]; e.update(json.loads(r.post_data)); e['updated']=stamp(); body=e
    else: EV.pop(path,None); body={}
    await route.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}, body=json.dumps(body))

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.wait_for_timeout(200)
        ev=pg.evaluate
        w=lambda ms=90: pg.wait_for_timeout(ms)
        async def fresh(url='#/'):
            await ev("localStorage.clear()"); await pg.goto(U); await pg.reload(); await w(200)
            await pg.goto(U+url); await w(120)
        async def go(url): await pg.goto(U+'#/'); await w(40); await pg.goto(U+url); await w(120)
        async def click(sel, ms=90): await pg.click(sel); await w(ms)
        main=lambda: pg.inner_text('main')
        dlg=lambda label: pg.locator(f'[role=dialog][aria-label="{label}"]')
        T=await ev("Core.todayKey()")
        day=lambda n: ev(f"Core.addDays(Core.todayKey(),{n})")
        debts=lambda k='owe': ev(f"Settle.debts('{k}')")
        liab=lambda: ev("Fin.items().filter(i=>i.type==='l').map(i=>[i.name,i.val])")
        tasks=lambda: ev("Core.all().filter(t=>t.debt).map(t=>({id:t.id,title:t.title,date:t.date,done:t.done||{},subs:t.subs||[],debt:t.debt}))")
        async def no_overflow(name):
            wdt=await ev("Math.max(...[...document.querySelectorAll('.modal, .modal *')].map(e=>e.getBoundingClientRect().right))")
            chk(name+': nic nie wystaje w poziomie (390 px)', wdt<=390, wdt)

        # ================= RZ1 – zapis kwoty =================
        await fresh('#/settle/debts/owe')
        got=await ev("['1234','1234,5','1234,56','1234.56','1 234,50',' 7 '].map(Settle.parseAmt)")
        chk('RZ1 przyjmowane zapisy', got==[1234,1234.5,1234.56,1234.56,1234.5,7], got)
        bad=await ev("['1.000','1,234','1.234,56','1,234.56','12,345','5,',',5','1,,5','abc','12zł','-5','1e3',''].map(Settle.parseAmt)")
        chk('RZ1 pozostałe odrzucane', all(x is None for x in bad), bad)
        await click('[data-a=sdnew]'); await pg.fill('[data-in=settle-who]','Ola')
        for v in ['1.000','5,',',5','1,234','12a']:
            await pg.fill('[data-in=settle-amt]',v); await w(40)
            chk(f'RZ1 nowy wpis „{v}”: komunikat, przycisk nieaktywny, pole bez poprawek', BAD in await pg.inner_text('[data-shint]') and 'off' in await pg.get_attribute('[data-a=sdsave]','class') and await pg.input_value('[data-in=settle-amt]')==v)
        await no_overflow('RZ1 okno nowego wpisu'); await pg.screenshot(path=SH+'rz1.png')
        await click('[data-a=sdsave]'); chk('RZ1 nic nie zapisano', len(await debts())==0)
        await pg.fill('[data-in=settle-amt]','0'); await w(40)
        chk('RZ1 zero: „większą od zera”', 'Podaj kwotę większą od zera.' in await pg.inner_text('[data-shint]'))
        await pg.fill('[data-in=settle-amt]','1 234,5'); await w(40); await click('[data-a=sdsave]')
        chk('RZ1 „1 234,5” zapisane jako 1234,50', (await debts())[0]['amt']==1234.5)
        gid=await ev("Settle.addGroup('Spływ',['Ja','Ola']).id")
        await go(f'#/settle/group/{gid}'); await click('[data-a=spnew]'); await pg.fill('[data-in=settle-pamt]','1.000'); await w(40)
        chk('RZ1 płatność grupowa odrzuca „1.000”', BAD in await pg.inner_text('[data-shint]'))
        await click('[data-a=spsave]'); chk('RZ1 płatność nie powstała', await ev(f"Settle.group({gid}).pays.length")==0)

        # ================= RZ6 – edycja wpisu =================
        await fresh('#/settle/debts/owe')
        d1,d2,d5=await day(1),await day(2),await day(5)
        eid=await ev(f"Settle.addDebt('owe','Ola',100,'bilety',Core.todayKey(),'{d2}').id")
        e2=await ev("Settle.addDebt('owe','Ola',20,'kawa',Core.todayKey(),'').id")
        await go('#/settle/debts/owe')
        chk('RZ6 ołówek przy każdym wpisie', await pg.locator('[data-a=sdedit]').count()==2)
        await click(f'[data-a=sdedit][data-id="{eid}"]')
        chk('RZ6 okno „Edytuj zobowiązanie” z danymi wpisu', await dlg('Edytuj zobowiązanie').count()==1 and await pg.input_value('[data-in=settle-amt]')=='100,00' and await pg.input_value('[data-in=settle-who]')=='Ola' and 'Zmiany trafią też do Finanse · Majątek' in await pg.inner_text('[data-shint]'), [await pg.inner_text('[data-shint]'), await pg.locator('[data-in=settle-amt]').count()])
        await no_overflow('RZ6 okno edycji'); await pg.screenshot(path=SH+'rz6.png')
        await pg.fill('[data-in=settle-amt]','150'); await pg.fill('[data-in=settle-what]','bilety i obiad'); await w(40); await click('[data-a=sdsave]')
        e=[x for x in await debts() if x['id']==eid][0]; t=await tasks()
        chk('RZ6 kwota i opis zmienione, bez nowego wpisu', e['amt']==150 and e['what']=='bilety i obiad' and len(await debts())==2)
        chk('RZ6 Majątek = suma wpisów', await liab()==[['Zobowiązanie: Ola',170]], await liab())
        chk('RZ6 tytuł automatyczny zadania zaktualizowany', len(t)==1 and '150,00' in t[0]['title'] and 'bilety i obiad' in t[0]['title'], t)
        await ev("(()=>{const t=Core.all().find(t=>t.debt);t.title='Mój tytuł';t.note='notatka';Core.upsert(t);})()")
        await ev(f"Settle.updateDebt({eid},{{amt:160,due:'{d5}'}})")
        t=await tasks()
        chk('RZ6 ręczny tytuł zostaje, termin przenosi to samo zadanie', len(t)==1 and t[0]['title']=='Mój tytuł' and t[0]['date']==d5 and await ev("Core.all().find(t=>t.debt).note")=='notatka', t)
        await ev(f"Settle.updateDebt({eid},{{due:''}})")
        chk('RZ6 usunięcie terminu usuwa zadanie', await tasks()==[] and not [x for x in await debts() if x['id']==eid][0].get('due'))
        await ev(f"Settle.updateDebt({eid},{{due:'{d1}'}})")
        chk('RZ6 dodanie terminu tworzy zadanie', [x['date'] for x in await tasks()]==[d1])
        await ev("void Core.remove(Core.all().find(t=>t.debt).id)")
        await ev(f"Settle.updateDebt({eid},{{amt:161}})")
        chk('RZ6 zadanie usunięte w planie nie wraca bez zmiany terminu', await tasks()==[])
        await ev(f"Settle.updateDebt({eid},{{due:'{d2}'}})")
        chk('RZ6 zmiana terminu je przywraca', [x['date'] for x in await tasks()]==[d2])
        await ev(f"Settle.updateDebt({eid},{{who:'Iza'}})")
        chk('RZ6 zmiana osoby przenosi tylko ten wpis; dwie pozycje w Majątku', sorted(await liab())==[['Zobowiązanie: Iza',161],['Zobowiązanie: Ola',20]], await liab())
        await ev(f"Settle.updateDebt({eid},{{who:'ola'}})")
        chk('RZ6 powrót do istniejącej osoby: jej pisownia i jedna pozycja', await liab()==[['Zobowiązanie: Ola',181]], await liab())
        await ev(f"Settle.updateDebt({eid},{{who:'OLA'}})")
        chk('RZ6 sama wielkość liter: pisownia we wszystkich wpisach', [x['who'] for x in await debts()]==['OLA','OLA'] and (await liab())[0][0]=='Zobowiązanie: OLA')
        past,past2=await day(-3),await day(-10)
        pid=await ev(f"Settle.addDebt('recv','Jan',30,'gra','{past2}','{past}').id")
        await go('#/settle/debts'); await click(f'[data-a=sdedit][data-id="{pid}"]')
        chk('RZ6 stary, miniony termin może zostać', 'off' not in await pg.get_attribute('[data-a=sdsave]','class') and await dlg('Edytuj należność').count()==1)
        await pg.fill('[data-in=settle-amt]','35'); await click('[data-a=sdsave]')
        chk('RZ6 należność bez wpisu w Majątku i bez zmiany rodzaju', (await debts('recv'))[0]['amt']==35 and len(await liab())==1)

        # ================= RZ2 – Majątek =================
        await fresh('#/')
        due=await day(3)
        a=await ev(f"Settle.addDebt('owe','Ewa',200,'pożyczka',Core.todayKey(),'{due}').id")
        iid=await ev("Fin.items().find(i=>i.type==='l').id")
        async def open_item():
            await go('#/fin/worth')
            if not await pg.locator(f'[data-id="{iid}"]').first.is_visible():
                await pg.get_by_role('button', name='Zobowiązania').first.click(); await w()
            await pg.locator(f'[data-a=fwedit][data-id="{iid}"]').click(); await w()
            if not await pg.locator('.modal').count(): await pg.locator('[data-a=fwedit]').first.click(); await w()
        await open_item()
        chk('RZ2 jeden wpis: opis powiązania', 'jeden wpis: „pożyczka”' in await pg.inner_text('.modal') and 'zadanie w planie dnia' in await pg.inner_text('.modal'))
        await no_overflow('RZ2 jeden wpis'); await pg.screenshot(path=SH+'rz2-jeden.png')
        await pg.fill('[data-in=fin-wedit]','0'); await w(40)
        chk('RZ2 zero niedozwolone', await pg.locator('[data-a=fweditsave]').is_disabled() and 'Usuń pozycję' in await pg.inner_text('[data-pv]'))
        await pg.fill('[data-in=fin-wedit]','250,50'); await w(40); await click('[data-a=fweditsave]')
        chk('RZ2 zmiana w Majątku zmienia wpis, pozycję i zadanie', (await debts())[0]['amt']==250.5 and (await liab())[0][1]==250.5 and '250,50' in (await tasks())[0]['title'])
        await ev("Settle.addDebt('owe','Ewa',49.5,'taxi',Core.todayKey(),'')")
        await open_item()
        t=await pg.inner_text('.modal')
        chk('RZ2 kilka wpisów: brak pola kwoty, odesłanie do Rozliczeń', await pg.locator('[data-in=fin-wedit]').count()==0 and '2 wpisy' in t and 'Przejdź do Rozliczeń' in t and 'Usuń pozycję' in t, t)
        await no_overflow('RZ2 kilka wpisów'); await pg.screenshot(path=SH+'rz2-kilka.png')
        await click('[data-a=fwgosettle]', 150)
        chk('RZ2 „Przejdź do Rozliczeń” otwiera Zobowiązania', await ev("location.hash")=='#/settle/debts/owe')
        await open_item(); await click('[data-a=fwremove]')
        t=await dlg('Usunąć zobowiązania?').inner_text()
        chk('RZ2 potwierdzenie usunięcia: wpisy, suma, zadania', 'wobec: Ewa' in t and 'pożyczka' in t and 'taxi' in t and '300,00' in t and 'ich zadania (1)' in t and 'Wydatek nie powstanie' in t, t)
        await no_overflow('RZ2 potwierdzenie'); await pg.screenshot(path=SH+'rz2-usun.png')
        await click('.modal [data-a=fweditclose]')
        chk('RZ2 „Anuluj” nic nie usuwa', len(await debts())==2 and len(await liab())==1)
        await ev("Settle.setSyncExp(true)")
        await open_item(); await click('[data-a=fwremove]'); await click('[data-a=fwremoveyes]')
        chk('RZ2 usunięcie: wpisy, zadania i pozycja znikają, bez wydatku', await debts()==[] and await tasks()==[] and await liab()==[] and await ev("Fin.expenses().length")==0)
        # zwykła pozycja bez zmian
        await ev("Fin.addItem('l','Kredyt',1000)"); iid=await ev("Fin.items().find(i=>i.name==='Kredyt').id")
        await open_item(); await pg.fill('[data-in=fin-wedit]','900'); await click('[data-a=fweditsave]'); await open_item(); await click('[data-a=fwremove]'); await click('[data-a=fwremoveitem]')  # v68 N9: potwierdzenie przy usuwaniu pozycji
        chk('RZ2 zwykła pozycja działa jak dotąd', await liab()==[])
        # kopia samych Finansów – pierwszeństwo mają Rozliczenia
        await ev("(()=>{Settle.addDebt('owe','Olek',70,'prezent',Core.todayKey(),'');const i=Fin.items().find(i=>i.type==='l');Fin.updateItem(i.id,5);Fin.liabSync('dbt_nikt','Nikt',9);Settle.reconcileLiabs();})()")
        chk('RZ2 po wczytaniu Finansów pozycje liczone z wpisów, osierocone znikają', await liab()==[['Zobowiązanie: Olek',70]], await liab())

        # ================= RZ3 – cofanie =================
        await fresh('#/')
        gid=await ev("""(()=>{const g=Settle.addGroup('Wyjazd w góry',['Ja','Ewa','Adam']);
          Settle.addPay(g.id,'Ewa',600,'nocleg',Core.todayKey(),[]);Settle.setMe(g.id,'Ja');return g.id;})()""")
        await go(f'#/settle/calc/{gid}')
        await click('[data-a=scmove][data-v=owe]'); await click('[data-a=scimno]')
        chk('RZ3 „przeniesiono ✓” z przyciskiem „Cofnij”', 'przeniesiono ✓' in await main() and await pg.locator('[data-a=sgundo]').count()==1 and len(await debts())==1)
        await click('[data-a=sgundo]')
        t=await dlg('Cofnąć przeniesienie?').inner_text()
        chk('RZ3 okno mówi, co zniknie', 'Ewa · Rozliczenie grupowe: Wyjazd w góry' in t and '200,00' in t and '„Zobowiązanie: Ewa” zniknie' in t, t)
        await no_overflow('RZ3 okno'); await pg.screenshot(path=SH+'rz3.png')
        await click('[data-a=sgundono]'); chk('RZ3 „Anuluj” nic nie zmienia', len(await debts())==1)
        await click('[data-a=sgundo]'); await click('[data-a=sgundoyes]')
        chk('RZ3 cofnięcie: wpis, Majątek i oznaczenie znikają, przelew wraca', await debts()==[] and await liab()==[] and 'przeniesiono ✓' not in await main() and await pg.locator('[data-a=scmove][data-v=owe]').count()==1)
        # wpis już uregulowany
        await click('[data-a=scmove][data-v=owe]'); await click('[data-a=scimno]'); await ev("Settle.settleDebts(Settle.debts('owe').map(e=>e.id))")
        await go(f'#/settle/calc/{gid}'); await click('[data-a=sgundo]')
        chk('RZ3 brak wpisu: okno to mówi', 'już nie ma' in await pg.inner_text('.modal'))
        await click('[data-a=sgundoyes]'); chk('RZ3 znika samo oznaczenie', await ev(f"Settle.group({gid}).done.length")==0)
        # należność
        await ev(f"Settle.setMe({gid},'Ewa')"); await go(f'#/settle/calc/{gid}'); await click('[data-a=scmove][data-v=recv]')
        chk('RZ3 należności przeniesione', len(await debts('recv'))==2 and await pg.locator('[data-a=sgundo]').count()==2)
        await ev(f"Settle.setMe({gid},'Adam')"); await go(f'#/settle/calc/{gid}')
        chk('RZ3 druga strona nie ma „Cofnij”', 'przeniesiono ✓' in await main() and await pg.locator('[data-a=sgundo]').count()==0)
        await ev(f"Settle.setMe({gid},'Ewa')"); await go(f'#/settle/calc/{gid}'); await pg.locator('[data-a=sgundo]').first.click(); await w()
        chk('RZ3 okno należności bez wiersza Majątek', 'Majątek' not in await pg.inner_text('.modal'))
        await click('[data-a=sgundoyes]'); chk('RZ3 usunięta jedna należność', len(await debts('recv'))==1)
        # stare rozliczenie (bez danych o tym, co powstało) – po obu stronach
        await ev("""(()=>{const s=JSON.parse(localStorage.getItem('mylife.settle.v1'));const g=s.groups.list[0];
          g.done=[{from:'Ja',to:'Ewa',c:20000,kind:'move',d:Core.todayKey()}];localStorage.setItem('mylife.settle.v1',JSON.stringify(s));})()""")
        await pg.reload(); await w(200)
        n=0
        for who in ['Ja','Ewa']:
            await ev(f"Settle.setMe({gid},'{who}')"); await go(f'#/settle/calc/{gid}'); n+=await pg.locator('[data-a=sgundo]').count()
        chk('RZ3 stare oznaczenie: „Cofnij” po obu stronach', n==2, n)
        before=len(await debts('recv'))
        await click('[data-a=sgundo]')
        t=await dlg('Usunąć oznaczenie?').inner_text()
        chk('RZ3 stare: tylko oznaczenie, ręczne usunięcie', 'przed tą zmianą' in t and 'ręcznie' in t, t)
        await click('[data-a=sgundoyes]')
        chk('RZ3 stare: wpisy nietknięte', len(await debts('recv'))==before and await ev(f"Settle.group({gid}).done.length")==0)
        # rozliczenie natychmiastowe, kilku odbiorców
        await fresh('#/')
        gid=await ev("""(()=>{Fin.addItem('a','Konto',1000);const g=Settle.addGroup('Kajaki',['Ja','Ola','Piotr']);
          Settle.addPay(g.id,'Ola',150,'sprzęt',Core.todayKey(),['Ja']);Settle.addPay(g.id,'Piotr',90,'bus',Core.todayKey(),['Ja']);Settle.setMe(g.id,'Ja');return g.id;})()""")
        await go(f'#/settle/calc/{gid}'); await click('[data-a=scmove][data-v=owe]'); await click('[data-a=scimyes]')
        await click('[data-a=scxtog]'); await click('#sxclist [data-id=food]')
        await click('#pf-sixp'); kid=await ev("Fin.items().find(i=>i.name==='Konto').id"); await click(f'[data-pfopt=sixp][data-v="{kid}"]')
        await click('[data-a=scxok]')
        konto=lambda: ev("Fin.items().find(i=>i.name==='Konto').val")
        chk('RZ3 rozliczono natychmiast: wydatek 240, Konto 760', await ev("Fin.expenses().length")==1 and await konto()==760 and 'rozliczono ✓' in await main())
        await pg.locator('[data-a=sgundo]').first.click(); await w()
        t=await dlg('Cofnąć rozliczenie?').inner_text()
        chk('RZ3 okno: wydatek, zwrot na konto, obaj odbiorcy', '240,00' in t and '„Konto” odzyska 240,00' in t and 'Ola' in t and 'Piotr' in t and 'wszystkie jego oznaczenia' in t, t)
        await no_overflow('RZ3 okno wydatku'); await pg.screenshot(path=SH+'rz3-wydatek.png')
        await click('[data-a=sgundoyes]')
        chk('RZ3 cofnięcie usuwa wydatek, oznaczenia i oddaje pieniądze', await ev("Fin.expenses().length")==0 and await konto()==1000 and 'rozliczono ✓' not in await main() and await ev(f"Settle.group({gid}).done.length")==0)

        # ================= RZ4 – zadanie o zwrocie i podzadania =================
        async def setup(subs=1, done=0, d=None):
            await fresh('#/')
            d=d or T
            await ev(f"Settle.addDebt('owe','Kuba',40,'pizza',Core.todayKey(),'{d}')")
            tid=(await tasks())[0]['id']
            await ev(f"(()=>{{const t=Core.get('{tid}');t.subs=Array.from({{length:{subs}}},(_,i)=>({{id:'s'+i,title:'krok '+i}}));Core.upsert(t);for(let i=0;i<{done};i++)Core.toggleSub('{tid}','{d}','s'+i);}})()")
            await go('#/plan/day')
            return tid
        ask=lambda: dlg('Uregulować wpis?').count()
        state=lambda: ev("JSON.stringify([Core.all(), Settle.debts('owe')])")
        async def open_subs(tid):
            if not await pg.locator(f'[data-a=subdone][data-id="{tid}"]').count():
                await pg.locator(f'.row-wrap[data-id="{tid}"] [aria-expanded]').first.click(); await w()
        # odhaczenie ostatniego
        tid=await setup(2,1); before=await state()
        await open_subs(tid); await pg.locator(f'[data-a=subdone][data-id="{tid}"][data-sid=s1]').click(); await w()
        chk('RZ4 odhaczenie ostatniego podzadania pyta', await ask()==1)
        await click('[data-a=sdueno]')
        chk('RZ4 „Anuluj”: nic się nie zmieniło', await ask()==0 and await state()==before)
        await open_subs(tid); await pg.locator(f'[data-a=subdone][data-id="{tid}"][data-sid=s1]').click(); await w(); await click('[data-a=sduyes]')
        chk('RZ4 potwierdzenie: wpis i zadanie znikają', await debts()==[] and await tasks()==[])
        # nieostatnie – bez pytania
        tid=await setup(2,0); await open_subs(tid); await pg.locator(f'[data-a=subdone][data-id="{tid}"][data-sid=s0]').click(); await w()
        chk('RZ4 nieostatnie podzadanie – bez pytania', await ask()==0 and not (await tasks())[0]['done'])
        # usunięcie ostatniego nieodhaczonego (formularz)
        tid=await setup(2,1); before=await state()
        await go(f'#/task/{tid}'); await pg.locator('[data-a=fsubdone][data-sid=s1]').click(); await w()
        chk('RZ4 formularz: odhaczenie pyta', await ask()==1); await no_overflow('RZ4 okno w formularzu'); await pg.screenshot(path=SH+'rz4-form.png')
        await pg.keyboard.press('Escape'); await w()
        chk('RZ4 Escape = Anuluj', await ask()==0 and await state()==before)
        await pg.locator('[data-a=fsubdel][data-sid=s1]').click(); await w()
        chk('RZ4 formularz: usunięcie ostatniego nieodhaczonego pyta', await ask()==1)
        await click('[data-a=sdueno]'); chk('RZ4 usunięcie cofnięte', await state()==before)
        # usunięcie w planie dnia (tryb edycji / przeciągnięcie) – ta sama ścieżka co przycisk kosza
        tid=await setup(2,1); before=await state(); await open_subs(tid)
        async def swipe_sub(sid):
            box=await pg.locator(f'.row-wrap[data-id="{tid}"] [data-subsw="{sid}"] .st').first.bounding_box()
            x,y=box['x']+5, box['y']+box['height']/2
            await pg.mouse.move(x,y); await pg.mouse.down(); await pg.mouse.move(x+150,y,steps=10); await pg.mouse.up(); await w(350)
        await swipe_sub('s1')
        chk('RZ4 plan dnia: usunięcie ostatniego nieodhaczonego pyta', await ask()==1)
        await click('[data-a=sdueno]'); chk('RZ4 plan dnia: „Anuluj” zostawia podzadanie', await state()==before)
        # zmiana daty: ostatnie nieodhaczone podzadanie ukryte na nowym dniu → po przełożeniu zadanie byłoby wykonane
        # oba podzadania odhaczone, zadanie niewykonane – zmiana daty uczyniłaby je wykonanym
        d3=await day(3)
        async def pending(d):
            tid=await setup(2,0,d)
            await ev(f"(()=>{{const t=Core.get('{tid}');t.subDone={{'{d}':{{s0:true,s1:true}}}};t.done={{}};Core.upsert(t);}})()")
            await go('#/plan/day'); return tid
        async def swipe(tid):
            box=await pg.locator(f'.row-wrap[data-id="{tid}"] .body').bounding_box()
            x,y=box['x']+box['width']/2, box['y']+box['height']/2
            await pg.mouse.move(x,y); await pg.mouse.down(); await pg.mouse.move(x-160,y,steps=10); await pg.mouse.up(); await w(350)
        tid=await pending(T); before=await state()
        await swipe(tid); await click('[data-a=sok]')
        chk('RZ4 „Przełóż”, po którym zadanie byłoby wykonane, pyta', await ask()==1)
        await click('[data-a=sdueno]'); chk('RZ4 „Przełóż” + „Anuluj”: data i podzadania bez zmian', await state()==before)
        await swipe(tid); await click('[data-a=sok]'); await click('[data-a=sduyes]')
        chk('RZ4 „Przełóż” + potwierdzenie: wpis uregulowany', await debts()==[] and await tasks()==[])
        async def pick_date(k):
            await click('[data-a=fdate]')
            if not await pg.locator(f'[data-a=dppick][data-k="{k}"]').count(): await click('[data-a=dpnav][data-d="1"]')
            await click(f'[data-a=dppick][data-k="{k}"]')
        tid=await pending(T); before=await state()
        await go(f'#/task/{tid}'); await pick_date(d3); await click('[data-a=save]')
        chk('RZ4 „Edytuj zadanie” ze zmianą daty pyta', await ask()==1)
        await click('[data-a=sdueno]')
        chk('RZ4 formularz po „Anuluj”: nic nie zapisane, formularz otwarty', await state()==before and (await ev("location.hash")).startswith('#/task/'))
        await click('[data-a=save]'); await click('[data-a=sduyes]', 250)
        chk('RZ4 formularz po potwierdzeniu: wpis uregulowany, formularz zamknięty', await debts()==[] and not (await ev("location.hash")).startswith('#/task/'))
        await setup(2,0)
        await ev(f"(()=>{{const t=Core.all().find(t=>t.debt);t.subDone={{'{T}':{{s0:true,s1:true}}}};t.done={{}};Core.upsert(t);}})()")
        tid=(await tasks())[0]['id']
        res=await ev(f"(()=>{{const was=JSON.stringify(Core.all());const r=Core.trial(()=>Core.moveUndoable('{tid}','{T}','{d3}'));return [was===JSON.stringify(Core.all()), !!(r[0].done||{{}})['{d3}']];}})()")
        chk('RZ4 próba operacji nie zmienia danych i pokazuje skutek', res==[True,True], res)
        # zwykłe przełożenie bez pytania
        tid=await setup(2,1); await swipe(tid); await click('[data-a=sok]')
        chk('RZ4 zwykłe przełożenie bez pytania', await ask()==0 and (await tasks())[0]['date']==await day(1))

        # ================= RZ5 – najmniej przelewów =================
        await fresh('#/')
        tr=await ev("""(()=>{const g=Settle.addGroup('Test',['A','B','C','D','E']);const T=Core.todayKey();
          // salda: A +6, B +4, C −4, D −3, E −3 → 3 przelewy zamiast 4
          Settle.addPay(g.id,'A',6,'x',T,['D','E']);Settle.addPay(g.id,'B',4,'y',T,['C']);
          const c=Settle.calc(g);return {tr:c.tr,rows:c.rows.map(r=>[r.name,r.bal])};})()""")
        bal={n:v for n,v in tr['rows']}
        for t_ in tr['tr']: bal[t_['from']]+=t_['c']; bal[t_['to']]-=t_['c']
        chk('RZ5 trzy przelewy, salda wychodzą na zero', len(tr['tr'])==3 and all(v==0 for v in bal.values()), tr)
        r=await ev("""(()=>{let seed=7;const rnd=(n)=>(seed=(seed*1103515245+12345)%2147483648,Math.floor(seed/65536)%n);
          const T=Core.todayKey();let bad=0,ms=0;
          const brute=(v)=>{v=v.filter(x=>x);if(!v.length)return 0;const a=v[0];let best=99;
            for(let i=1;i<v.length;i++)if(v[i]*a<0){const w=v.slice(1);w[i-1]+=a;best=Math.min(best,1+brute(w));}return best;};
          for(let k=0;k<60;k++){const n=4+rnd(4),names=Array.from({length:n},(_,i)=>'P'+i);const g=Settle.addGroup('r'+k,names);
            for(let i=0;i<n;i++)Settle.addPay(g.id,names[rnd(n)],1+rnd(6),'z',T,[names[i]]);
            const c=Settle.calc(g),bal={};c.rows.forEach(r=>bal[r.name]=r.bal);if(c.tr.length!==brute(c.rows.map(r=>r.bal)))bad++;
            c.tr.forEach(t=>{bal[t.from]+=t.c;bal[t.to]-=t.c;});if(Object.values(bal).some(x=>x))bad++;Settle.removeGroup(g.id);}
          const names=Array.from({length:20},(_,i)=>'Q'+i);const g=Settle.addGroup('duża',names);
          for(let i=0;i<19;i++)Settle.addPay(g.id,names[i],100+i*7,'z',T,[names[i+1]]);
          const t0=performance.now();Settle.calc(g);ms=performance.now()-t0;return {bad,ms};})()""")
        chk('RZ5 60 losowych grup zgodnych z pełnym przeszukaniem', r['bad']==0, r)
        chk('RZ5 20 osób liczy się szybko (< 2 s na komputerze)', r['ms']<2000, round(r['ms']))

        # ================= N1 – kategoria w oknach wydatku =================
        await fresh('#/')
        await ev("()=>{Settle.setSyncExp(true);Settle.addDebt('owe','Ania',50,'kino',Core.todayKey(),'');}")
        await go('#/settle/debts/owe'); await click('[data-a=sdask]'); await click('[data-a=sdyes]')
        xp=dlg('Dodaj wydatek')
        chk('N1 etykieta i odnośnik „Kategorie: Domyślne · zmień”', 'Kategorie: Domyślne · zmień' in await xp.inner_text() and await pg.locator('.sxcat .select.fdd').count()==1)
        await click('[data-a=scxtog]')
        chk('N1 lista jak w Finansach', await pg.locator('.sxcat .fddbox .fsearch input').count()==1 and await pg.locator('#sxclist .fddopt').count()==7)
        await no_overflow('N1 okno z listą'); await pg.screenshot(path=SH+'n1.png')
        await click('#sxclist [data-id=food]')
        await click('[data-a=fcatsopen]')
        chk('N1 „zmień” otwiera okno kategorii nad oknem wydatku', await dlg('Kategorie wydatków').count()==1 and await xp.count()==1)
        await pg.screenshot(path=SH+'n1-kategorie.png')
        await click('[data-a=fcatmode][data-v=custom]')
        await pg.fill('[data-in=fin-cat]','Rozrywka'); await pg.keyboard.press('Enter'); await w()
        await click('.footbar [data-a=fcatsclose]')
        t=await xp.inner_text()
        chk('N1 po „Gotowe” to samo okno; dawna kategoria znika z pola', 'Kategorie: Własne · zmień' in t and 'Wybierz kategorię' in t and '50,00' in t, t)
        chk('N1 bez kategorii nie da się zapisać', await pg.locator('[data-a=sxpok]').is_disabled())
        await click('[data-a=fcatsopen]'); await pg.keyboard.press('Escape'); await w()
        chk('N1 Escape zamyka tylko okno kategorii', await dlg('Kategorie wydatków').count()==0 and await xp.count()==1)
        await click('[data-a=scxtog]'); await click('#sxclist .fddopt'); await click('[data-a=sxpok]')
        chk('N1 wydatek zapisany z własną kategorią', await ev("Fin.expenses().length")==1 and await debts()==[])
        # plan dnia
        await ev("()=>{Settle.addDebt('owe','Bartek',40,'obiad',Core.todayKey(),Core.todayKey());}")
        await go('#/plan/day'); tid=(await tasks())[0]['id']
        await pg.locator(f'.row-wrap[data-id="{tid}"] [data-a=done]').click(); await w()
        await pg.fill('[data-in=settle-dueamt]','1.000'); await w(40)
        chk('RZ1 „Uregulować wpis?” odrzuca „1.000”', BAD in await pg.inner_text('[data-duehint]') and await pg.locator('#sdueok').is_disabled())
        await no_overflow('RZ1 w „Uregulować wpis?”'); await pg.screenshot(path=SH+'rz1-due.png')
        await pg.fill('[data-in=settle-dueamt]','33,5'); await w(40)
        await click('[data-a=fcatsopen]')
        chk('N1 okno kategorii także w planie dnia', await dlg('Kategorie wydatków').count()==1)
        await pg.keyboard.press('Escape'); await w()
        chk('N1 Escape: wraca do „Uregulować wpis?” z danymi', await ask()==1 and await pg.input_value('[data-in=settle-dueamt]')=='33,5')

        # ================= RZ4 – data zmieniona w Kalendarzu Google: bez pytania, zadanie zostaje do zrobienia =================
        ctx=await b.new_context(viewport={'width':390,'height':844}, service_workers='block'); g=await ctx.new_page(); g.on('pageerror', lambda e: errs.append(str(e)))
        await g.route('https://www.googleapis.com/**', api); EV.clear()
        await g.goto(U); await g.wait_for_timeout(200)
        N=await g.evaluate("Core.addDays(Core.todayKey(),3)")
        await g.evaluate("""()=>{ localStorage.setItem('mylife.cal.v1', JSON.stringify({on:true,cid:'x.apps.googleusercontent.com',since:Core.todayKey(),mode:'both',known:{},err:[],ign:{}}));
          localStorage.setItem('mylife.cal.tok', JSON.stringify({t:'atrapa',exp:Date.now()+3600000})); }""")
        await g.reload(); await g.wait_for_timeout(300)
        tid=await g.evaluate("""()=>{const k=Core.todayKey();const e=Settle.addDebt('owe','Ktoś Zmyślony',5,'kawa',k,k);const t=Core.get(e.tid);t.time='12:00';
          t.subs=[{id:'s0',title:'a'}];t.subDone={[k]:{s0:true}};t.done={};Core.upsert(t);return t.id;}""")
        # v74 (Z9): zadanie o zwrocie nie jest wysyłane do Google – powiązanie z wydarzeniem (jak w danych z v73) tworzymy, zdejmując na chwilę znacznik zwrotu
        await g.evaluate(f"()=>{{const t=Core.get('{tid}'); window.__dd=t.debt; delete t.debt; Core.upsert(t);}}")
        await g.evaluate("GCal.sync(false)")
        await g.evaluate(f"()=>{{const t=Core.get('{tid}'); t.debt=window.__dd; Core.upsert(t);}}")
        gev=EV[(await g.evaluate(f"Core.get('{tid}').g"))['id']]
        gev['start']={'dateTime':N+'T10:00:00'}; gev['end']={'dateTime':N+'T11:00:00'}; gev['updated']=stamp(120)
        await g.evaluate("GCal.sync(false)")
        got=await g.evaluate(f"(()=>{{const t=Core.get('{tid}');return [t.date, !!(t.done||{{}})['{N}'], Settle.debts('owe')[0].due, document.querySelectorAll('.modal').length]}})()")
        chk('RZ4 Google: nowa data i „Zwrot do”, zadanie niewykonane, bez pytania', got==[N,False,N,0], got)
        await ctx.close()

        chk('brak błędów JS', not errs, errs)
        await b.close()

try: asyncio.run(main())
except Exception:
    import traceback; traceback.print_exc(); chk('test przerwany wyjątkiem', False)
finally:
    srv.terminate()
print('WYNIK', ok)
sys.exit(1 if ok[1] else 0)
