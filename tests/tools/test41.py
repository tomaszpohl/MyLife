from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys, datetime, os
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8941','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8941)
U='http://localhost:8941/'; SH=shots('41'); os.makedirs(SH, exist_ok=True)
ok=[0,0]
def chk(n,c): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n)
async def swipe(pg, loc, dx):
    bb = await loc.bounding_box(); x, y = bb['x'] + 20, bb['y'] + bb['height'] / 2
    await pg.mouse.move(x, y); await pg.mouse.down()
    for i in range(1, 9): await pg.mouse.move(x + dx * i / 8, y); await pg.wait_for_timeout(15)
    return x, y
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={'width':390,'height':844})
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(150)
        T=await pg.evaluate("Core.todayKey()"); add=lambda n:(datetime.date.fromisoformat(T)+datetime.timedelta(days=n)).isoformat()
        # ================= 1. Aktywność fizyczna – kalendarz =================
        await pg.evaluate("""(T)=>{ const S={name:'Wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:50,reps:10}]};
          Train.upsert({id:0,d:T,name:'Dziś siła',tags:['siłowy'],ex:[S]});
          Train.upsert({id:0,d:T,name:'Dziś bieg',src:'polar',pid:'p1',pol:{kcal:1},tags:[],ex:[{name:'Bieganie',kind:'car',min:30,iv:false,ivs:[],watts:null,km:5}]});
          const d2=Core.addDays(T.slice(0,8)+'01',-1);   // ostatni dzień poprzedniego miesiąca
          Train.upsert({id:0,d:d2,name:'Poprzedni miesiąc',tags:[],ex:[S]}); }""", T)
        await pg.goto(U+'#/train'); await pg.wait_for_timeout(80)
        fns=await pg.locator('.tfn .t').all_inner_texts()
        chk('kafel „Aktywność fizyczna” przed Historią (%s)'%fns, fns[1:3]==['Aktywność fizyczna','Historia treningów'])   # od v48 pierwszy kafel „Plan treningu"
        nav=await pg.locator('nav a, nav [aria-current]').all_inner_texts()
        chk('pasek: Trening · Plan · Kalendarz · Historia · Postępy · Aktywności (%s)'%nav, [x.strip() for x in nav][:6]==['Trening','Plan','Kalendarz','Historia','Postępy','Aktywności'])   # od v48 „Plan"
        await pg.click('.tfn:has-text("Aktywność fizyczna")'); await pg.wait_for_timeout(80)
        chk('trasa #/train/cal', (await pg.evaluate("location.hash"))=='#/train/cal')
        MN=['Styczeń','Luty','Marzec','Kwiecień','Maj','Czerwiec','Lipiec','Sierpień','Wrzesień','Październik','Listopad','Grudzień']
        y,m=int(T[:4]),int(T[5:7])
        chk('miesiąc bieżący', (await pg.inner_text('.tcalm'))=='%s %d'%(MN[m-1],y))
        cell=pg.locator('.tcalc[data-k="%s"]'%T)
        chk('dziś: obwódka, 2 kropki (fiolet + róż)', 'today' in await cell.get_attribute('class') and await cell.locator('.dots span').count()==2 and await cell.locator('.dots span.p').count()==1)
        t=await pg.inner_text('.tcallist')
        chk('lista miesiąca – 2 treningi (%r)'%t, 'WPISY W MIESIĄCU' in t.upper() and '2 treningi' in t and await pg.locator('.tcard').count()==2 and await pg.locator('.tcard .tlines').count()==0)
        await pg.screenshot(path=SH+'cal.png', full_page=True)
        await cell.click(); await pg.wait_for_timeout(40)
        t=await pg.inner_text('.tcallist')
        chk('wybrany dzień + „Cały miesiąc”', 'WYBRANY DZIEŃ' in t.upper() and await pg.locator('[data-a=trcall]').count()==1 and await pg.locator('.tcalc.on').count()==1)
        # pusty dzień
        empty=[k for k in await pg.locator('.tcalc:not(.has)').evaluate_all("e=>e.map(x=>x.dataset.k)") if k]
        await pg.click('.tcalc[data-k="%s"]'%empty[0]); await pg.wait_for_timeout(40)
        chk('pusty dzień – komunikat', 'Brak treningów w dniu' in await pg.inner_text('main'))
        await pg.click('.tcalc[data-k="%s"]'%empty[0]); await pg.wait_for_timeout(40)
        chk('ponowne dotknięcie zwalnia dzień', await pg.locator('.tcalc.on').count()==0 and await pg.locator('.tcard').count()==2)
        await cell.click(); await pg.click('.tcard >> nth=0'); await pg.wait_for_timeout(60)
        chk('karta → Trening z dnia', (await pg.evaluate("location.hash")).startswith('#/train/day/'))
        await pg.go_back(); await pg.wait_for_timeout(60)
        chk('powrót: ten sam wybrany dzień', await pg.locator('.tcalc.on[data-k="%s"]'%T).count()==1)
        await pg.click('[data-a=trcnav][data-d="-1"]'); await pg.wait_for_timeout(40)
        chk('poprzedni miesiąc: 1 trening, wybór wyczyszczony', '1 trening' in await pg.inner_text('.tcallist') and await pg.locator('.tcalc.on').count()==0)
        await pg.click('[data-a=trcnav][data-d="-1"]'); await pg.wait_for_timeout(40)
        chk('pusty miesiąc – komunikat', 'Brak treningów w tym miesiącu.' in await pg.inner_text('main'))
        await pg.goto(U+'#/train'); await pg.goto(U+'#/train/cal'); await pg.wait_for_timeout(60)
        chk('po wyjściu z modułu – znów bieżący miesiąc', (await pg.inner_text('.tcalm'))=='%s %d'%(MN[m-1],y))
        # ================= 2. Podzadania (v199) =================
        ids=await pg.evaluate("""(T)=>{ const r=Core.blankTask(Core.addDays(T,-2)); r.title='Codzienne'; r.repeat={type:'daily',interval:1,unit:'day',weekdays:[],endMode:'never',endDate:null,count:10}; const t1=Core.upsert(r); ['A','B','C'].forEach(x=>Core.addSub(t1.id,x));
          const o=Core.blankTask(T); o.title='Jednorazowe'; const t2=Core.upsert(o); ['X','Y'].forEach(x=>Core.addSub(t2.id,x)); return [t1.id,t2.id]; }""", T)
        titles=lambda tid: pg.evaluate("(id)=>Core.get(id).subs.filter(s=>!s.to).map(s=>s.title).join('')", tid)   # v64: bez usuniętych „Z całego cyklu” (zostają w minionych terminach)
        # Edytuj zadanie: uchwyt i strzałki
        await pg.goto(U+'#/plan/day'); await pg.wait_for_timeout(60)
        await pg.goto(U+'#/task/'+str(ids[0])); await pg.wait_for_timeout(100)
        chk('Edytuj: uchwyty przy podzadaniach', await pg.locator('.subcard [data-sgrip]').count()==3)
        await pg.focus('.subcard [data-sgrip] >> nth=0'); await pg.keyboard.press('ArrowDown'); await pg.wait_for_timeout(50)
        chk('strzałka ↓ zapisuje kolejność od razu (BAC)', await titles(ids[0])=='BAC')
        g=pg.locator('.subcard [data-sgrip] >> nth=2'); await g.evaluate("e=>e.scrollIntoView({block:'center'})"); await pg.wait_for_timeout(80); bb=await g.bounding_box(); x,yy=bb['x']+bb['width']/2, bb['y']+bb['height']/2
        await pg.mouse.move(x,yy); await pg.mouse.down()
        for i in range(1,9): await pg.mouse.move(x, yy-88*i/8); await pg.wait_for_timeout(15)
        await pg.mouse.up(); await pg.wait_for_timeout(80)
        chk('przeciągnięcie w górę o 2 (CBA)', await titles(ids[0])=='CBA')
        await pg.screenshot(path=SH+'edit-subs.png', full_page=True)
        # usuwanie w Edytuj – zadanie cykliczne → okno
        await pg.click('.subcard [data-a=fsubdel] >> nth=0'); await pg.wait_for_timeout(50)
        chk('okno „Usuń podzadanie” z domyślnym „Tylko z tego dnia”', await pg.locator('.sheet[aria-label="Usuń podzadanie"]').count()==1 and await pg.locator('[data-a=subdlgmode][data-v=day][aria-checked=true]').count()==1 and 'Usuń z tego dnia' in await pg.inner_text('[data-a=subdlgok]'))
        await pg.screenshot(path=SH+'sheet.png')
        await pg.click('[data-a=subdlgok]'); await pg.wait_for_timeout(50)
        k=await pg.evaluate("(id)=>Object.keys(Core.get(id).subHide||{})[0]", ids[0])
        chk('tylko z dnia: ukryte (%s), lista zadania bez zmian, formularz bez ukrytego'%k, await titles(ids[0])=='CBA' and await pg.locator('.subcard [data-sgrip]').count()==2)
        await pg.click('.subcard [data-a=fsubdel] >> nth=0'); await pg.click('[data-a=subdlgmode][data-v=all]'); await pg.wait_for_timeout(30)
        chk('przycisk „Usuń z całego cyklu”', 'Usuń z całego cyklu' in await pg.inner_text('[data-a=subdlgok]'))
        await pg.click('[data-a=subdlgok]'); await pg.wait_for_timeout(50)
        chk('z całego cyklu: usunięte z listy (CA)', await titles(ids[0])=='CA')
        chk('v64: miniony termin zachowuje usunięte', await pg.evaluate("(a)=>Core.subsFor(Core.get(a[0]),a[1]).map(s=>s.title).join('')", [ids[0],add(-1)])=='CBA')
        await pg.click('.subcard [data-a=fsubdel] >> nth=0'); await pg.click('[data-a=subdlgclose] >> nth=-1'); await pg.wait_for_timeout(30)
        chk('Anuluj nic nie usuwa', await titles(ids[0])=='CA' and await pg.locator('.sheet[aria-label="Usuń podzadanie"]').count()==0)
        # jednorazowe – bez okna
        await pg.goto(U+'#/task/'+str(ids[1])); await pg.wait_for_timeout(80)
        await pg.click('.subcard [data-a=fsubdel] >> nth=0'); await pg.wait_for_timeout(40)
        chk('jednorazowe: usunięcie bez okna', await pg.locator('.sheet').count()==0 and await titles(ids[1])=='Y')
        # Dzień: przeciągnięcie podzadania cyklicznego → okno, cykl + Cofnij
        await pg.evaluate("(id)=>{Core.addSub(id,'D'); Core.addSub(id,'E');}", ids[0])
        # C ukryte wcześniej „tylko z dnia” (dziś) – zdjęcie ukrycia, żeby Dzień pokazał pełną listę
        await pg.evaluate("(id)=>{ const d=JSON.parse(localStorage['mylive.v1']); d.tasks.find(t=>t.id===id).subHide={}; localStorage['mylive.v1']=JSON.stringify(d); }", ids[0])
        await pg.goto(U+'#/plan/day'); await pg.reload(); await pg.wait_for_timeout(150)
        for t in await pg.locator('[data-a=subtog]').all(): await t.click(); await pg.wait_for_timeout(30)
        st=pg.locator('.subsw[data-id="%s"] .st'%ids[0])
        chk('Dzień: kolejność jak w formularzu (C, A, D, E)', await st.all_inner_texts()==['C','A','D','E'])
        await swipe(pg, st.nth(2), 130)
        chk('etykieta przeciągania „Puść, aby usunąć”', 'Puść, aby usunąć' in await pg.locator('.subsw.swiping .subswbg span').inner_text())
        await pg.mouse.up(); await pg.wait_for_timeout(80)
        chk('Dzień: przeciągnięcie → okno', await pg.locator('.sheet[aria-label="Usuń podzadanie"]').count()==1 and await titles(ids[0])=='CADE')
        await pg.click('[data-a=subdlgmode][data-v=all]'); await pg.click('[data-a=subdlgok]'); await pg.wait_for_timeout(60)
        chk('z cyklu: D usunięte, „Cofnij” w nagłówku', await titles(ids[0])=='CAE' and await pg.locator('[data-a=undo]').count()==1)
        await pg.click('[data-a=undo]'); await pg.wait_for_timeout(60)
        chk('Cofnij przywraca na dawne miejsce (CADE)', await titles(ids[0])=='CADE')
        # karta edycji (ołówek → kosz) → okno; tylko z dnia; inny dzień pokazuje
        for t in await pg.locator('[data-a=subtog][aria-expanded=false]').all(): await t.click(); await pg.wait_for_timeout(30)
        await pg.click('.subsw[data-id="%s"] [data-a=subed] >> nth=3'%ids[0]); await pg.click('[data-a=subdel]'); await pg.wait_for_timeout(40)
        await pg.click('[data-a=subdlgok]'); await pg.wait_for_timeout(60)
        hid=await pg.evaluate("(a)=>Core.subsFor(Core.get(a[0]),a[1]).map(s=>s.title).join('')+'|'+Core.subsFor(Core.get(a[0]),a[2]).map(s=>s.title).join('')", [ids[0],T,add(1)])
        chk('tylko z dnia: dziś bez E, jutro z E (%s)'%hid, hid=='CAD|CADE')
        await pg.click('[data-a=undo]'); await pg.wait_for_timeout(60)
        chk('Cofnij ukrycia', await pg.evaluate("(a)=>Core.subsFor(Core.get(a[0]),a[1]).length", [ids[0],T])==4)
        # Escape zamyka okno
        await swipe(pg, pg.locator('.subsw[data-id="%s"] .st'%ids[0]).nth(0), 130); await pg.mouse.up(); await pg.wait_for_timeout(60)
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(40)
        chk('Escape zamyka okno', await pg.locator('.sheet').count()==0 and await titles(ids[0])=='CADE')
        # Nowe zadanie – kolejność w szkicu
        await pg.goto(U+'#/task/new'); await pg.wait_for_timeout(80)
        for x in ['P','Q','R']: await pg.fill('#subnew', x); await pg.press('#subnew','Enter'); await pg.wait_for_timeout(20)
        await pg.focus('.subcard [data-sgrip] >> nth=2'); await pg.keyboard.press('ArrowUp'); await pg.wait_for_timeout(40)
        chk('Nowe zadanie: kolejność w szkicu (P R Q)', await pg.locator('.subcard .st').all_inner_texts()==['P','R','Q'])
        # ================= 3. Statystyki aktywności (v202) =================
        await pg.evaluate("""(T)=>{ const A=(n)=>Core.addDays(T,n); const done={};
          // terminy codzienne od -40: -40..-11 zrealizowane, -10 porzucony (od v53 bez „z opóźnieniem”), -9..-1 zrealizowane, dziś niewykonane
          for(let i=-40;i<=-1;i++){ if (i!==-10) done[A(i)] = A(i); }
          TrainRec.upsert({id:0,name:'Statystyka',dur:'',start:A(-40),rep:{type:'daily',n:1,unit:'day',days:[],end:'never',until:'',count:0},polar:[],sync:false});
          const a=TrainRec.list().find(x=>x.name==='Statystyka'); a.done=done; Train.save(); }""", T)
        s7=await pg.evaluate("(()=>{const a=TrainRec.list().find(x=>x.name==='Statystyka'); return [7,30,0].map(p=>{const s=TrainRec.stat(a,p===7?'w':p===30?'m':'a'); return [s.dots.length,s.streak,s.best,s.dotsLabel||'']})})()")
        chk('7 dni: 7 terminów, seria teraz 9, najdłuższa w okresie 6', s7[0][0]==7 and s7[0][1]==9 and s7[0][2]==6 and s7[0][3]=='Ostatnie 7 terminów')
        chk('30 dni: 30 terminów, najdłuższa w okresie 19 (porzucony przerywa)', s7[1][0]==30 and s7[1][1]==9 and s7[1][2]==19 and s7[1][3]=='Ostatnie 30 terminów')
        chk('cały okres: bez terminów, najdłuższa 30', s7[2][0]==0 and s7[2][2]==30)
        await pg.goto(U+'#/train/recur'); await pg.wait_for_timeout(60)
        await pg.click('[data-a=tctab][data-v=stats]') if await pg.locator('[data-a=tctab][data-v=stats]').count() else await pg.click('text=Statystyki')
        await pg.wait_for_timeout(40)
        chk('UI: „Ostatnie 7 terminów”', 'Ostatnie 7 terminów' in await pg.inner_text('main') and await pg.locator('.tcdots span').count()==7)
        await pg.click('[data-a=tcper][data-v=a]'); await pg.wait_for_timeout(40)
        chk('UI: cały okres bez sekcji terminów', 'Ostatnie' not in await pg.inner_text('main') and await pg.locator('.tcdots').count()==0)
        await pg.click('[data-a=tcper][data-v=m]'); await pg.wait_for_timeout(40)
        await pg.screenshot(path=SH+'stats.png', full_page=True)
        chk('UI: 30 terminów', await pg.locator('.tcdots span').count()==30)
        chk('bez błędów JS', not errs); print(errs)
        await b.close()
    srv.terminate(); print('WYNIK: %d OK, %d FAIL'%tuple(ok))
asyncio.run(main())
