# v77: poprawki wyglądu i formularzy (claude/spec/trening.md, finanse.md, nawyki.md, cele.md, rozliczenia.md, planer.md).
#   Trening 1 – skala mapy ciepła bez obcinania; Finanse 1 – „Wybierz kategorię” bez wcięcia; Nawyki 1 i Cele 1 – miejsce przycisku
#   dodawania; Rozliczenia 1–2 – podpowiedzi osób i kolejność wpisów; Planer 2–3 – „Dodaj godzinę” i kolory uchwytów.
#   Dane zmyślone; test nie zależy od dnia tygodnia ani od daty.
from paths import ROOT, PDF, shots, wait_port, stab
import asyncio, subprocess, time, sys, json
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8992','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8992)
U='http://localhost:8992/'; SH=shots('89')
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if (x!='' and not c) else '')

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        ctx=await b.new_context(viewport={'width':390,'height':844}, service_workers='block', locale='pl-PL')
        pg=await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script("window.__pick=0; HTMLInputElement.prototype.showPicker=function(){ window.__pick++; };")
        ev=pg.evaluate; w=lambda ms=150: pg.wait_for_timeout(ms)
        async def go(h): await pg.goto(U+h); await w(220)
        async def fresh():
            await pg.goto(U); await ev("localStorage.clear()"); await pg.reload(); await w(300)

        # ---------- Nawyki 1 ----------
        await fresh(); await go('#/habits')
        chk('Nawyki: pusty stan wskazuje przycisk', 'Dodaj pierwszy przyciskiem „Dodaj nawyk”.' in await pg.inner_text('main'))
        order="(()=>{const a=document.querySelector('.htiles'), b=document.querySelector('a.hadd'), c=[...document.querySelectorAll('.eyebrow')].find(e=>e.textContent.indexOf('Nawyki na')===0); return !!(a&&b&&c) && !!(a.compareDocumentPosition(b)&4) && !!(b.compareDocumentPosition(c)&4)})()"
        chk('Nawyki: „Dodaj nawyk” między kafelkami a listą (pusto)', await ev(order))
        await ev("Habits.upsert({name:'Woda', days:[], color:'#C8E26B', sync:true})"); await go('#/'); await go('#/habits')
        chk('Nawyki: „Dodaj nawyk” między kafelkami a listą', await ev(order) and await pg.locator('a.hadd').count()==1)

        # ---------- Cele 1 ----------
        await fresh(); await go('#/goals')
        chk('Cele: pusty stan wskazuje przycisk', 'Dodaj pierwszy przyciskiem „Dodaj cel”.' in await pg.inner_text('main'))
        above="(()=>{const a=document.querySelector('.gseg'), b=document.querySelector('.gadd'), c=document.querySelector('.gempty, .gcard'); return !!(a&&b&&c) && !!(a.compareDocumentPosition(b)&4) && !!(b.compareDocumentPosition(c)&4)})()"
        chk('Cele: przycisk pod zakładkami, nad listą', await ev(above))
        for v in ('paused','done'):
            await pg.click(f'.gseg [data-v={v}]') if await pg.locator(f'.gseg [data-v={v}]').count() else await pg.locator('.gseg button').nth(1 if v=='paused' else 2).click()
            await w(150)
            chk(f'Cele: przycisk także na zakładce {v}', await pg.locator('a.gadd').count()==1 and await ev(above))
        await ev("()=>{ for(let i=1;i<=5;i++) Goals.upsert({name:'Cel '+i, ms:[], status:'active', color:'#38D6C0'}); }")
        await go('#/'); await go('#/goals')
        await pg.locator('.gseg button').nth(0).click(); await w()
        chk('Cele: przy limicie „Dodaj cel (limit 5 aktywnych)” nad kartami', await pg.locator('button.gadd.full').count()==1 and await ev(above), await pg.inner_text('main'))

        # ---------- Rozliczenia 1: podpowiedzi ----------
        await fresh()
        await ev("""()=>{ const d=Core.addDays(Core.todayKey(),-5);
          Settle.addDebt('recv','Ola Nowak',10,'a',d); Settle.addDebt('owe','Łukasz',20,'b',d);
          ['Ala','Alina','Alek','Aldona','Alfred','Albert'].forEach(n=>Settle.addDebt('owe',n,1,'x',d));
          Settle.addGroup('Wyjazd',['Olgierd','Zenon']); }""")
        await go('#/settle/debts'); await pg.click('[data-a=sdnew]'); await w()
        names=lambda: ev("[...document.querySelectorAll('.smodal .fchip')].map(b=>b.textContent)")
        chk('przy pustym polu brak podpowiedzi', await names()==[])
        async def typ(t):
            await pg.fill('[data-in=settle-who]', t); await w(80)
        await typ('ol'); chk('„ol”: osoba z wpisów, bez uczestników grup', await names()==['Ola Nowak'], await names())
        await typ('NOWAK'); chk('fragment w środku, bez wielkości liter', await names()==['Ola Nowak'])
        await typ('luk'); chk('bez polskich znaków, z drugiej zakładki', await names()==['Łukasz'], await names())
        await typ('al'); chk('najwyżej 5 podpowiedzi', len(await names())==5, await names())
        chk('pole zachowuje fokus', await ev("document.activeElement.dataset.in")=='settle-who')
        await typ('luk'); await pg.click('.smodal .fchip'); await w()
        chk('dotknięcie podpowiedzi wypełnia pole', await pg.input_value('[data-in=settle-who]')=='Łukasz')
        await pg.click('.smodal [data-a=sdclose]'); await w()

        # ---------- Rozliczenia 2: kolejność ----------
        await fresh()
        await ev("""()=>{ const T=Core.todayKey(), d=(n)=>Core.addDays(T,-n);
          Settle.addDebt('recv','Ola',30,'trzeci',d(3)); Settle.addDebt('recv','Ola',20,'drugi',d(2)); Settle.addDebt('recv','Ola',10,'pierwszy',d(1));
          Settle.addDebt('recv','Jan',500,'jeden',d(1)); Settle.addDebt('owe','Ola',5,'o-stary',d(9)); Settle.addDebt('owe','Ola',5,'o-nowy',d(1)); }""")
        await go('#/settle/debts')
        rows=lambda who='Ola': ev("(who)=>{const c=[...document.querySelectorAll('.sperson')].find(c=>c.querySelector('.sname').textContent===who); return [...c.querySelectorAll('.sitem .sirow > div')].map(d=>d.firstElementChild.textContent)}", who)
        chk('bez przestawiania: wg daty od najnowszego', await rows()==['pierwszy','drugi','trzeci'], await rows())
        chk('bez przestawiania: brak pola pos', await ev("Settle.debts('recv').every(e=>e.pos===undefined)"))
        chk('uchwyt tylko od 2 wpisów osoby', await pg.locator('[data-dgrip]').count()==3)
        chk('osoby od największej sumy', await ev("[...document.querySelectorAll('.sperson .sname')].map(e=>e.textContent)")==['Jan','Ola'])
        await pg.locator('[data-dgrip]').nth(0).press('ArrowDown'); await w()
        chk('strzałka w dół przestawia', await rows()==['drugi','pierwszy','trzeci'], await rows())
        chk('fokus zostaje na uchwycie', await ev("document.activeElement.hasAttribute('data-dgrip')"))
        await pg.screenshot(path=SH+'rozliczenia.png', full_page=True)
        # przeciąganie: trzeci na górę
        g=pg.locator('[data-dgrip]').nth(2); bb=await g.bounding_box(); top=await pg.locator('[data-dgrip]').nth(0).bounding_box()
        x=bb['x']+bb['width']/2; y=bb['y']+bb['height']/2
        await pg.mouse.move(x,y); await pg.mouse.down()
        for i in range(1,13): await pg.mouse.move(x, y+(top['y']-25-bb['y'])*i/12); await w(15)
        await pg.mouse.up(); await w(250)
        chk('przeciągnięcie przenosi na górę', await rows()==['trzeci','drugi','pierwszy'], await rows())
        chk('kolejność przeżywa ponowne wczytanie', (await pg.reload() or True) and (await w(300) or True) and await rows()==['trzeci','drugi','pierwszy'])
        chk('przeciągnięcie nic nie usunęło ani nie otworzyło', await ev("Settle.debts('recv').length")==4 and await pg.locator('.smodal').count()==0)
        # nowy wpis na górę listy osoby
        await pg.click('[data-a=sdnew]'); await w(); await pg.fill('[data-in=settle-who]','ola'); await pg.fill('[data-in=settle-amt]','1'); await pg.fill('[data-in=settle-what]','dodany'); await pg.click('[data-a=sdsave]'); await w(250)
        chk('nowy wpis trafia na górę', await rows()==['dodany','trzeci','drugi','pierwszy'], await rows())
        # przepisany z innej osoby
        await ev("()=>{ const e=Settle.debts('recv').find(x=>x.what==='jeden'); Settle.updateDebt(e.id,{who:'Ola'}); }"); await go('#/'); await go('#/settle/debts')
        chk('wpis przepisany na osobę trafia na górę', (await rows())[0]=='jeden', await rows())
        chk('druga zakładka bez zmian (wg daty, bez pos)', await ev("Settle.sortOwn(Settle.debts('owe')).map(e=>e.what)")==['o-nowy','o-stary'] and await ev("Settle.debts('owe').every(e=>e.pos===undefined)"))
        # przeniesiony z grupy
        await ev("()=>{ Settle.addGroup('Góry',['Ja','Ola']); const g=Settle.groups()[0]; Settle.addPay(g.id,'Ja',100,'nocleg',Core.todayKey(),[]); Settle.setMe(g.id,'Ja'); Settle.moveTransfers(g.id,'recv'); }")
        await go('#/'); await go('#/settle/debts')
        chk('wpis z grupy trafia na górę', (await rows())[0]=='Rozliczenie grupowe: Góry', await rows())
        kop=await ev("Settle.exportData()"); przed=await rows()
        await ev("(k)=>{ Settle.importData(k); }", kop); await go('#/'); await go('#/settle/debts')
        chk('kolejność jedzie w kopii', await rows()==przed)
        # starsza data powstania u osoby bez przestawiania – nowy wpis i tak na górę
        await ev("""()=>{ const T=Core.todayKey(), d=(n)=>Core.addDays(T,-n);
          Settle.addDebt('recv','Ewa',1,'e-dzis',d(0)); Settle.addDebt('recv','Ewa',1,'e-wczoraj',d(1)); Settle.addDebt('recv','Ewa',1,'e-dawny',d(9)); }""")
        chk('wpis ze starszą datą trafia na górę', await ev("Settle.sortOwn(Settle.debts('recv').filter(e=>e.who==='Ewa')).map(e=>e.what)")==['e-dawny','e-wczoraj','e-dzis'])

        # ---------- Planer 2 ----------
        await fresh(); await go('#/plan/day'); await pg.click('[data-a=new]'); await w(200)
        chk('nowe zadanie: przycisk „Dodaj godzinę”, bez pola', await pg.locator('[data-a=ftimeadd]').count()==1 and await pg.locator('#godzina').count()==0)
        await pg.screenshot(path=SH+'godzina-przed.png')
        await pg.fill('#tytul','Dentysta'); await pg.click('[data-a=ftimeadd]'); await w()
        chk('po dotknięciu: pole i od razu zegar telefonu', await pg.locator('#godzina').count()==1 and await ev("window.__pick")==1 and await pg.input_value('#tytul')=='Dentysta')
        await pg.fill('#godzina','17:30'); await w()   # v78: pole widać dopiero po wyborze godziny
        chk('nagłówek „Godzina” bez „opcjonalnie”', 'opcjonalnie' not in (await pg.inner_text('.tmhead')).lower())
        await pg.screenshot(path=SH+'godzina-po.png')
        await pg.fill('#godzina','17:30'); await pg.click('[data-a=ftimeclr]'); await w()
        chk('„Usuń godzinę” przywraca przycisk', await pg.locator('[data-a=ftimeadd]').count()==1 and await pg.locator('#godzina').count()==0)
        await pg.click('[data-a=ftimeadd]'); await w(); chk('po usunięciu pole puste', await pg.input_value('#godzina')=='')
        await pg.fill('#godzina','09:15'); await pg.click('[data-a=save]'); await w(300)
        chk('zapis z godziną', await ev("Core.all().map(t=>t.title+'|'+t.time)")==['Dentysta|09:15'])
        tid=await ev("Core.all()[0].id"); await go('#/task/'+tid)
        chk('edycja zadania z godziną od razu pokazuje kafelek', await pg.locator('[data-a=ftimepick]').count()==1 and await pg.locator('[data-a=ftimeadd]').count()==0 and await pg.locator('[data-a=ftimeclr]').count()==1)
        await pg.click('[data-a=ftimeclr]'); await pg.click('[data-a=save]'); await w(300)
        chk('usunięcie godziny zapisuje się', await ev("Core.all()[0].time")=='')
        gid=await ev("()=>{ const t=Core.blankTask(Core.todayKey()); t.title='Z Google'; t.time='10:00'; t.g={id:'e1',src:'g',up:'x',dur:60}; return Core.upsert(t).id; }")
        await go('#/task/'+gid)
        chk('zadanie z Google: kafelek bez „Usuń godzinę”', await pg.locator('[data-a=ftimepick]').count()==1 and await pg.locator('[data-a=ftimeclr]').count()==0)
        await ev("App.S.draft.time=''"); await pg.click('[data-a=save]'); await w(300)
        chk('zadanie z Google: pustej godziny nie da się zapisać', await ev("(i)=>Core.get(i).time", gid)=='10:00' and 'musi mieć godzinę' in await pg.inner_text('body') and '#/task/' in pg.url)

        # ---------- Planer 3 ----------
        await fresh()
        await ev("""()=>{ const T=Core.todayKey();
          const own=Core.blankTask(T); own.title='Własne'; Core.upsert(own);
          Train.planUpsert({name:'Push',tags:[],ex:[{name:'Deska',kind:'str',bw:true,sets:[{n:1,kg:0,reps:1}]}]}); Train.schedule(Train.plans()[0].id, T);
          Settle.addDebt('recv','Ola',10,'x',T,T);
          TrainRec.upsert({name:'Spacer',start:T,dur:30,rep:{type:'daily',n:1,unit:'day',days:[],end:'never'},done:{},habit:false,polar:[]});
          Habits.upsert({name:'Woda',days:[],color:'#C8E26B',sync:true});
          const g=Goals.upsert({name:'Cel',status:'active',color:'#38D6C0'}).goal; Goals.msSave(g.id,{name:'Krok',due:T,steps:[]}); }""")
        await go('#/plan/day'); await w(200)
        g=await ev("""[...document.querySelectorAll('.list .row-wrap')].map(w=>{const gr=w.querySelector('.grip'), mc=getComputedStyle(w).getPropertyValue('--mc').trim(), p=document.createElement('i'); p.style.color=mc||'var(--dim)'; document.body.appendChild(p); const want=getComputedStyle(p).color; p.remove(); return [w.classList.contains('mod'), getComputedStyle(gr).color, want]})""")
        chk('6 wierszy: własne i pięć z modułów', len(g)==6 and sum(1 for r in g if r[0])==5, g)
        chk('uchwyty w kolorze modułu (własne szare)', all(r[1]==r[2] for r in g), g)
        await pg.screenshot(path=SH+'plan.png', full_page=True)

        # ---------- Trening 1 ----------
        await fresh()
        await ev("()=>{ TrainMus.set('Deska','abs',[]); Train.upsert({id:0,d:Core.todayKey(),name:'A',tags:[],ex:[{name:'Deska',kind:'str',bw:true,sets:[{n:3,kg:0,reps:10}]}]}); }")
        await go('#/train/day/'+str(await ev("Train.list()[0].id")))
        m=await ev("(()=>{const e=document.querySelector('.mheatleg .bar'), s=getComputedStyle(e), r=e.getBoundingClientRect(); return {sh:e.scrollHeight, ch:e.clientHeight, ov:s.overflow, inside:[...e.querySelectorAll('span')].every(x=>{const q=x.getBoundingClientRect(); return q.top>=r.top-0.5 && q.bottom<=r.bottom+0.5})}})()")
        chk('skala mapy ciepła: napisy w całości', m['ov']=='visible' and m['inside'] and m['sh']<=m['ch'], m)

        # ---------- Finanse 1 ----------
        async def noindent(sel, n):
            r=await ev("(s)=>{const b=document.querySelector(s), t=[...b.querySelectorAll('span')].find(x=>x.textContent==='Wybierz kategorię'), cs=getComputedStyle(b); return t ? t.getBoundingClientRect().left - b.getBoundingClientRect().left - parseFloat(cs.paddingLeft) - parseFloat(cs.borderLeftWidth) : null}", sel)
            chk(n+': „Wybierz kategorię” wyrównane do lewej', r is not None and abs(r)<1.5, r)
        await fresh(); await go('#/fin/exp'); await pg.click('[data-a=faddopen]'); await w()
        await noindent('[data-a=fcatdd]','Finanse')
        await fresh()
        await ev("()=>{ Settle.addDebt('owe','Ola',10,'x',Core.todayKey()); Settle.setSyncExp(true); }")
        await go('#/settle/debts/owe'); await pg.click('[data-a=sdask]'); await w(); await pg.click('[data-a=sdyes]'); await w(200)
        await noindent('[data-a=scxtog]','Rozliczenia')
        await fresh(); await go('#/settings'); await stab(pg,'dat')
        if await pg.locator('[data-a=dpickpdf]').count()==0: await pg.click('[data-a=dsetgroup]')
        async with pg.expect_file_chooser() as fc: await pg.click('[data-a=dpickpdf]')
        await (await fc.value).set_files(PDF); await pg.click('[data-a=dimport]'); await pg.wait_for_selector('.modal-wrap', timeout=60000)
        await pg.click('[data-a=dfirstok]'); await w()
        if await pg.locator('[data-a=dsimok]').count(): await pg.click('[data-a=dsimok]'); await w()
        await ev("Diet.activate(Diet.menus()[0].id, Core.addDays(Core.todayKey(),-3)); Fin.setCatMode('custom')")
        await go('#/diet/shop'); await pg.locator('[data-a=dshopday]').first.click(); await w(); await pg.click('[data-a=dshopgen]'); await w(); await pg.click('[data-a=dshxp]'); await w()
        await noindent('[data-a=dshxpdd]','Dieta · Lista zakupów')

        chk('brak błędów JS', not errs, errs[:3])
        await b.close()
asyncio.run(main()); srv.terminate()
print(f'\n{ok[0]} OK, {ok[1]} FAIL')
sys.exit(1 if ok[1] else 0)
