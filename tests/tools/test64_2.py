# v64, druga część: podzadania w cyklu (okno dodawania), „Cały cykl” od bieżącego terminu, wykonanie po odhaczeniu wszystkich. Dane zmyślone.
from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys, json
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9005','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9005)
U='http://localhost:9005/'
SH=shots('64_2')
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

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

# Zadanie z terminem dziś+off; podzadania subs, odhaczone pierwsze `n` (w terminie k); rec = codzienne od tego dnia.
MAKE="""([title,off,subs,n,rec])=>{ const k=Core.addDays(Core.todayKey(),off); const d=Core.blankTask(k); d.title=title; if(rec) d.repeat.type='daily';
  const t=Core.upsert(d); subs.forEach(x=>Core.addSub(t.id,x)); Core.get(t.id).subs.slice(0,n).forEach(s=>Core.toggleSub(t.id,k,s.id)); return t.id; }"""
# Stan zadania w terminie k: istnieje, data, wykonane, widoczne podzadania [nazwa, odhaczone]
ST="([i,k])=>{ const t=Core.get(i); if(!t) return null; return {date:t.date, done:!!(t.done||{})[k], subs:Core.subsFor(t,k).map(s=>[s.title,s.done])}; }"

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={'width':390,'height':844}, service_workers='block'); pg=await ctx.new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('https://www.googleapis.com/**', api)
        await pg.goto(U)
        wait=lambda ms=150: pg.wait_for_timeout(ms)
        async def reset():
            await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await wait(250)
        await reset()
        day=lambda off: pg.evaluate("(o)=>Core.addDays(Core.todayKey(),o)", off)
        Y,T,M,N,F,G=[await day(o) for o in (-1,0,1,2,3,5)]
        mk=lambda title,off=0,subs=[],n=0,rec=False: pg.evaluate(MAKE,[title,off,subs,n,rec])
        st=lambda i,k: pg.evaluate(ST,[i,k])
        get=lambda i,f: pg.evaluate("([i,f])=>{ const t=Core.get(i); return t?t[f]:null; }",[i,f])
        titles=lambda k: pg.evaluate("(k)=>Core.forDay(k).map(x=>x.task.title)",k)
        async def view(k, v='day'):
            await pg.goto(U+'#/plan/'+v); await wait()
            await pg.evaluate("(k)=>{ App.S.sel=k; App.S.monthCursor=k.slice(0,7); App.render(); }", k); await wait()
        async def click(sel): await pg.click(sel); await wait()
        async def swipe(i,dx):
            box=await pg.locator(f'.row-wrap[data-id="{i}"] .body').bounding_box()
            x,y=box['x']+box['width']/2, box['y']+box['height']/2
            await pg.mouse.move(x,y); await pg.mouse.down(); await pg.mouse.move(x+dx,y,steps=10); await pg.mouse.up(); await wait(350)
        async def move_to(i, k=None):   # arkusz „Przełóż”: k=None → „Jutro”
            await swipe(i,-160)
            if k:
                await click('[data-a=smode][data-v=other]')
                if not await pg.locator(f'[data-a=spick][data-k="{k}"]').count(): await click('[data-a=smonth][data-d="1"]')
                await click(f'[data-a=spick][data-k="{k}"]')
            await click('[data-a=sok]')
        async def open_task(i,k):
            await view(k); await click(f'[data-a=edit][data-id="{i}"][data-k="{k}"]')
        async def expand(i): await click(f'.row-wrap[data-id="{i}"] [data-a=subtog]')
        sid=lambda i,title: pg.evaluate("([i,n])=>Core.get(i).subs.find(s=>s.title===n).id",[i,title])
        async def del_sub(i,title,scope=None):   # usunięcie w widoku Dzień (gestem i oknem jak w aplikacji)
            s=await sid(i,title)
            box=await pg.locator(f'.row-wrap[data-id="{i}"] [data-subsw="{s}"] .st').first.bounding_box()
            x,y=box['x']+5, box['y']+box['height']/2
            await pg.mouse.move(x,y); await pg.mouse.down(); await pg.mouse.move(x+150,y,steps=10); await pg.mouse.up(); await wait(350)
            if scope: await click(f'[data-a=subdlgmode][data-v={scope}]'); await click('[data-a=subdlgok]')
        async def form_del_sub(title,scope=None):
            await click(f'[data-a=fsubdel][aria-label="Usuń podzadanie: {title}"]')
            if scope: await click(f'[data-a=subdlgmode][data-v={scope}]'); await click('[data-a=subdlgok]')
        async def others():   # zmiany zrobione po operacji, które „Cofnij” ma zostawić
            n=await mk('Nowe po operacji'); o=await pg.evaluate("Core.all().find(t=>t.title==='Inne').id")
            await pg.evaluate("([i,k])=>{ Core.toggleDone(i,k); App.render(); }",[o,T]); await wait()
            return n,o
        async def kept(name,n,o):
            chk(name+': nowe zadanie i odhaczenie innego zostają', bool(await st(n,T)) and (await st(o,T))['done'])

        dmy=lambda k: '.'.join(reversed(k.split('-')))
        names=lambda i,k: pg.evaluate("([i,k])=>Core.subsFor(Core.get(i),k).map(s=>s.title).join('')",[i,k])
        done=lambda i: pg.evaluate("(i)=>Object.keys(Core.get(i).done||{}).sort()",i)
        tick=lambda i,ks: pg.evaluate("([i,ks])=>ks.forEach(k=>Core.toggleDone(i,k))",[i,ks])
        occurs=lambda i,k: pg.evaluate("([i,k])=>{ const t=Core.get(i); return !!t && Core.occursOn(t,k); }",[i,k])
        D4,D3,D2=[await day(o) for o in (-4,-3,-2)]
        PAST=[D4,D3,D2,Y]
        sheet=pg.locator('.sheet[aria-label="Dodaj podzadanie"]')
        async def form_add(title,scope=None):
            await pg.fill('#subnew',title); await click('[data-a=fsubadd]')
            if scope:
                await click(f'[data-a=saddmode][data-v={scope}]'); await click('[data-a=saddok]')
        async def daily(subs=['A'], start=-4, ticked=True):   # codzienne od dziś-4, terminy do dziś wykonane
            await reset(); r=await mk('Cykl',start,subs,0,True)
            if ticked: await tick(r,PAST+[T])
            return r

        # ================= okno „Dodaj podzadanie” =================
        r=await daily(); await open_task(r,T); await form_add('P')
        txt=await sheet.inner_text() if await sheet.count() else ''
        chk('okno przy zapisanym cyklicznym, nic jeszcze nie dodane', await sheet.count()==1 and await names(r,T)=='A', txt)
        chk('domyślnie „Tylko do tego terminu”', await pg.locator('[data-a=saddmode][data-v=day][aria-checked=true]').count()==1)
        chk('teksty okna', all(x in txt for x in ('P · Cykl · ','Tylko do tego terminu', dmy(T)+' – w innych terminach go nie będzie','Do tego i przyszłych terminów','od '+dmy(T)+' – wcześniejsze bez zmian','Anuluj','Dodaj podzadanie')), txt)
        await pg.screenshot(path=SH+'sheet_add.png')
        await click('.sheet .btn-cancel')
        chk('„Anuluj”: nic nie dodane, wpisany tekst zostaje', await sheet.count()==0 and await names(r,T)=='A' and await pg.input_value('#subnew')=='P' and T in await done(r))
        await click('[data-a=fsubadd]'); await pg.keyboard.press('Escape'); await wait()
        chk('Escape zamyka okno', await sheet.count()==0 and await names(r,T)=='A')
        await click('[data-a=fsubadd]'); await click('[data-a=saddok]')
        chk('tylko ten termin: widoczne dziś, nie wczoraj i nie jutro', [await names(r,k) for k in (Y,T,M)]==['A','AP','A'], [await names(r,k) for k in (Y,T,M)])
        chk('tylko ten termin: do niewykonanych wraca tylko on', await done(r)==PAST, await done(r))
        chk('pole wpisywania wyczyszczone, formularz pokazuje dodane', await pg.input_value('#subnew')=='' and await pg.locator('.subcard .st').all_inner_texts()==['A','P'])
        await form_del_sub('P')
        chk('podzadanie z jednego terminu usuwa się bez pytania o zakres', await pg.locator('.sheet').count()==0 and await names(r,T)=='A' and len(await get(r,'subs'))==1)
        chk('po jego usunięciu (A odhaczone) termin znów wykonany', T in await done(r), await done(r))
        r=await daily(); await open_task(r,T); await form_add('P','day'); await view(T); await expand(r); await del_sub(r,'P')
        chk('to samo w widoku Dzień, z „Cofnij”', await pg.locator('.sheet').count()==0 and await names(r,T)=='A' and await pg.locator('[data-a=undo]').count()==1)
        await click('[data-a=undo]')
        chk('„Cofnij” przywraca je tylko w tym terminie', await names(r,T)=='AP' and await names(r,M)=='A' and T not in await done(r))

        r=await daily(); await open_task(r,T); await form_add('P','from')
        chk('ten i przyszłe: od dziś, wcześniejsze bez', [await names(r,k) for k in (Y,T,M,G)]==['A','AP','AP','AP'])
        chk('ten i przyszłe: 4 minione zostają wykonane, dziś wraca', await done(r)==PAST, await done(r))
        r=await daily(ticked=False); await tick(r,[F,G]); await open_task(r,F); await form_add('P')
        chk('otwarty przyszły termin: opis z jego datą', 'od '+dmy(F)+' – wcześniejsze' in await sheet.inner_text())
        await click('[data-a=saddmode][data-v=from]'); await click('[data-a=saddok]')
        chk('od przyszłego terminu: wcześniejsze bez podzadania', [await names(r,k) for k in (T,N,F,G)]==['A','A','AP','AP'] and await done(r)==[], [await done(r)])
        r=await daily(); await open_task(r,Y); await form_add('P')
        txt=await sheet.inner_text()
        chk('otwarty miniony termin: „ten i przyszłe” liczy od dziś', dmy(Y)+' – w innych' in txt and 'od '+dmy(T)+' – wcześniejsze' in txt, txt)
        await click('[data-a=saddmode][data-v=from]'); await click('[data-a=saddok]')
        chk('miniony termin zostaje bez zmian, zmiana od dziś', [await names(r,k) for k in (Y,T,M)]==['A','AP','AP'] and await done(r)==PAST, await done(r))
        r=await daily(); await open_task(r,Y); await form_add('P','day')
        chk('miniony termin, „tylko do tego”: tylko on', [await names(r,k) for k in (D2,Y,T)]==['A','AP','A'] and await done(r)==[D4,D3,D2,T], await done(r))

        await reset(); a=await mk('Jednorazowe',0,['x'],1); await open_task(a,T); await form_add('y')
        chk('jednorazowe: bez okna', await pg.locator('.sheet').count()==0 and await names(a,T)=='xy' and await done(a)==[])
        await pg.goto(U+'#/task/new'); await wait(); await form_add('n')
        chk('nowe zadanie: bez okna', await pg.locator('.sheet').count()==0 and await pg.locator('.subcard .st').all_inner_texts()==['n'])

        # ================= przełożenie i zmiana dat =================
        r=await daily(['A','B'],0,False); await open_task(r,T); await form_add('P','day'); await open_task(r,M); await form_add('J','day')
        await pg.evaluate("([i,a,b])=>Core.moveOccurrence(i,a,b)",[r,T,F]); cp=await pg.evaluate("Core.all().find(t=>t.movedFrom).id")
        chk('przełożony termin zabiera to, co było w nim widoczne', await names(cp,F)=='ABP' and all(set(s)=={'id','title'} for s in await get(cp,'subs')), await get(cp,'subs'))
        r=await daily(['A'],0,False); await open_task(r,M); await form_add('J','day')
        await pg.evaluate("([i,k])=>{ const t=Core.get(i); t.date=k; t.repeat={type:'weekly',interval:1,unit:'week',weekdays:[],endMode:'never',endDate:null,count:10}; Core.upsert(t); }",[r,T])
        chk('po zmianie powtarzania: znika z widoku, zostaje w danych', not await occurs(r,M) and [s['title'] for s in await get(r,'subs')]==['A','J'] and await names(r,T)=='A')

        await reset(); a=await mk('Komplet',0,['x','y'],2); await view(T); await move_to(a,F)
        chk('jednorazowe z kompletem po „Przełóż” na przyszły dzień: wykonane', await st(a,F)=={'date':F,'done':True,'subs':[['x',True],['y',True]]}, await st(a,F))
        await click('[data-a=undo]'); chk('„Cofnij”: z powrotem dziś, wykonane', await st(a,T)=={'date':T,'done':True,'subs':[['x',True],['y',True]]})
        r=await daily(['x','y'],0,False); await tick(r,[T]); await view(T); await move_to(r,F); cp=await pg.evaluate("Core.all().find(t=>t.movedFrom).id")
        chk('termin cyklu z kompletem po przełożeniu: kopia wykonana', await st(cp,F)=={'date':F,'done':True,'subs':[['x',True],['y',True]]}, await st(cp,F))
        # dawniej cykliczne, potem jednorazowe: po zmianie daty zostają widoczne podzadania
        r=await daily(['A'],0,False); await open_task(r,T); await form_add('P','day'); await open_task(r,M); await form_add('J','day')
        await pg.evaluate("(i)=>{ const t=Core.get(i); t.repeat.type='none'; Core.upsert(t); }",r)
        await view(T); await move_to(r,F)
        chk('po zmianie na jednorazowe i przełożeniu: widoczne idą z zadaniem', await names(r,F)=='AP', await get(r,'subs'))
        await click('[data-a=undo]')
        chk('„Cofnij” przywraca też listę podzadań', await names(r,T)=='AP' and len(await get(r,'subs'))==3, await get(r,'subs'))

        # ================= „Z całego cyklu” =================
        for where in ('day','form'):
            r=await daily(['A','B'],-4,False)
            if where=='day': await view(T); await expand(r); await del_sub(r,'B'); sel=True
            else: await open_task(r,T); await form_del_sub('B')
            txt=await pg.locator('.sheet').inner_text()
            chk(f'({where}) opis: od dziś do końca cyklu', 'od '+dmy(T)+' do końca cyklu – wcześniejsze bez zmian' in txt, txt)
            await click('[data-a=subdlgmode][data-v=all]'); await click('[data-a=subdlgok]')
            chk(f'({where}) minione zachowują, od dziś nie ma', [await names(r,k) for k in (D4,Y,T,G)]==['AB','AB','A','A'])
        async def rem(r,title,k):
            await open_task(r,k); await form_del_sub(title,'all')
        r=await daily(['A','B'],-4,False); await rem(r,'B',F)
        chk('od przyszłego terminu: wcześniejsze zachowują', [await names(r,k) for k in (T,N,F,G)]==['AB','AB','A','A'])
        r=await daily(['A','B'],-4,False); await rem(r,'B',Y)
        chk('z minionego terminu: tylko od dziś', [await names(r,k) for k in (D2,Y,T)]==['AB','AB','A'])
        # wszystkie pozostałe odhaczone → wykonane w każdym objętym terminie
        r=await daily(['A','B'],-4,False); a_=await sid(r,'A'); b_=await sid(r,'B')
        await pg.evaluate("([i,a,ks])=>ks.forEach(k=>Core.toggleSub(i,k,a))",[r,a_,[Y,T,M]]); await pg.evaluate("([i,b,k])=>Core.toggleSub(i,k,b)",[r,b_,N])
        await view(T); await expand(r); await del_sub(r,'B','all')
        chk('objęte terminy z kompletem pozostałych → wykonane, miniony bez zmian', await done(r)==[T,M], await done(r))
        await click('[data-a=undo]')
        chk('„Cofnij” przywraca podzadanie, odhaczenia i stany', await done(r)==[] and await names(r,G)=='AB' and (await st(r,N))['subs']==[['A',False],['B',True]], [await done(r), await st(r,N)])
        # jedyne podzadanie „Z całego cyklu” → wykonany tylko otwarty termin
        r=await daily(['A'],-4,False); await view(T); await expand(r); await del_sub(r,'A','all')
        chk('jedyne podzadanie „z całego cyklu”: tylko otwarty termin', await done(r)==[T] and await names(r,M)=='' and await names(r,Y)=='A', await done(r))
        await click('[data-a=undo]'); chk('„Cofnij”', await done(r)==[] and await names(r,M)=='A')
        r=await daily(['A'],-4,False); await rem(r,'A',F); chk('to samo z przyszłego terminu', await done(r)==[F], await done(r))
        r=await daily(['A'],-4,False); await rem(r,'A',Y); chk('z minionego otwartego: nic nie oznaczane', await done(r)==[] and await names(r,Y)=='A' and await names(r,T)=='', await done(r))
        r=await daily(['A'],0,False); await rem(r,'A',T)
        chk('cykl bez wcześniejszych terminów: podzadanie znika z danych', await get(r,'subs')==[] and await done(r)==[T])
        # „Tylko z tego dnia”: jedyne podzadanie
        r=await daily(['A'],0,False); await view(T); await expand(r); await del_sub(r,'A','day')
        chk('jedyne podzadanie „tylko z dnia”: termin wykonany', await done(r)==[T] and await names(r,M)=='A', await done(r))
        await reset(); a=await mk('Jednorazowe',0,['x'],0); await view(T); await expand(a); await del_sub(a,'x')
        chk('jedyne podzadanie jednorazowego w widoku Dzień: wykonane', await done(a)==[T])
        g=await mk('Dwa',0,['x','y','z'],0); await view(T); await expand(g); await del_sub(g,'z')
        chk('zostaje nieodhaczone: zadanie nadal do realizacji', await done(g)==[])

        # ================= „Usuń zadanie → Cały cykl” =================
        async def del_cycle(r,k):
            await view(k); await swipe(r,160); await click('[data-a=dmode][data-v=all]')
            txt=await pg.locator('.sheet').inner_text(); await click('[data-a=dok]'); return txt
        r=await daily([],-4); txt=await del_cycle(r,T)
        chk('opis w oknie usuwania zadania', 'od '+dmy(T)+' do końca cyklu – wcześniejsze bez zmian' in txt, txt)
        chk('minione terminy zostają, od dziś nie ma', [await occurs(r,k) for k in (D4,Y,T,M)]==[True,True,False,False] and Y in await done(r))
        await click('[data-a=undo]')
        chk('„Cofnij” przywraca cykl bez daty końca', await occurs(r,T) and await occurs(r,G) and (await get(r,'repeat'))['endMode']=='never')
        r=await daily([],-4,False); await del_cycle(r,F)
        chk('od przyszłego terminu', [await occurs(r,k) for k in (T,N,F,G)]==[True,True,False,False])
        r=await daily([],-4,False); txt=await del_cycle(r,Y)
        chk('z minionego terminu: od dziś, otwarty zostaje', 'od '+dmy(T) in txt and [await occurs(r,k) for k in (D2,Y,T,M)]==[True,True,False,False], txt)
        r=await daily([],0,False); await del_cycle(r,T)
        chk('bez wcześniejszych terminów: zadanie znika', await get(r,'id') is None)
        await click('[data-a=undo]'); chk('„Cofnij” przywraca je', await get(r,'id')==r)
        r=await daily([],-4,False); await open_task(r,T); await click('[data-a=delete]'); await click('[data-a=dmode][data-v=all]'); await click('[data-a=dok]')
        chk('to samo z „Edytuj zadanie”', await occurs(r,Y) and not await occurs(r,T))

        # Kalendarz Google (atrapa): seria dostaje datę końca, nie znika
        await reset(); EV.clear()
        await pg.evaluate("""()=>{ localStorage.setItem('mylife.cal.v1', JSON.stringify({on:true,cid:'x.apps.googleusercontent.com',since:Core.addDays(Core.todayKey(),-4),mode:'both',known:{},err:[],ign:{}}));
          localStorage.setItem('mylife.cal.tok', JSON.stringify({t:'atrapa',exp:Date.now()+3600000})); }""")
        await pg.reload(); await wait(300)
        r=await mk('Seria',-4,[],0,True); await pg.evaluate("(i)=>{ const t=Core.get(i); t.time='10:00'; Core.upsert(t); }",r)
        await pg.evaluate("GCal.sync(false)"); eid=(await get(r,'g'))['id']
        await del_cycle(r,T); res=await pg.evaluate("GCal.sync(false)")
        rec=EV.get(eid,{}).get('recurrence',[''])[0]
        chk('Kalendarz Google: wydarzenie zostaje, seria kończy się przed dziś', res=={'ok':True,'errors':0} and 'UNTIL='+Y.replace('-','') in rec and await get(r,'id')==r, [res,rec])

        chk('bez błędów JS', not errs, errs)
        await b.close()
    srv.terminate()

asyncio.run(main())
print('WYNIK', ok)
