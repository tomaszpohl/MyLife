# v64: PL1, PL2, PL3, PL5, PL6, PL7, PL8, PL9, N2 (planer dnia). Dane zmyślone; Kalendarz Google zastępuje atrapa.
from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys, json
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9004','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9004)
U='http://localhost:9004/'
SH=shots('64')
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

        # ================= PL1: „Cofnij” cofa tylko usunięcie albo przełożenie =================
        await reset()
        a,bb,c=await mk('Alfa'),await mk('Beta',0,['x','y'],1),await mk('Gamma'); await mk('Inne')
        await pg.evaluate("([k,ids])=>Core.setDayOrder(k,ids)",[T,[c,bb,a]])
        await view(T); await swipe(bb,160)
        chk('PL1 usunięcie jednorazowego', await st(bb,T) is None)
        n,o=await others(); await click('[data-a=undo]')
        chk('PL1 usunięcie: zadanie wraca z odhaczeniem', await st(bb,T)=={'date':T,'done':False,'subs':[['x',True],['y',False]]}, await st(bb,T))
        chk('PL1 usunięcie: wraca na swoje miejsce', (await titles(T))[:3]==['Gamma','Beta','Alfa'], await titles(T))
        await kept('PL1 usunięcie',n,o)

        await reset(); a=await mk('Alfa',0,['x','y'],1); await mk('Inne'); await view(T); await move_to(a)
        chk('PL1 przełożenie na jutro', (await get(a,'date'))==M)
        n,o=await others(); await click('[data-a=undo]')
        chk('PL1 przełożenie: data i odhaczenia wracają', await st(a,T)=={'date':T,'done':False,'subs':[['x',True],['y',False]]} and (await get(a,'subDone')).keys()=={T}, [await st(a,T), await get(a,'subDone')])
        await kept('PL1 przełożenie',n,o)

        await reset(); a=await mk('Komplet',0,['x'],1); await view(T); await move_to(a); await click('[data-a=undo]')
        chk('PL1 przełożenie wykonanego: wraca jako wykonane', await st(a,T)=={'date':T,'done':True,'subs':[['x',True]]}, await st(a,T))

        await reset(); r=await mk('Cykl',0,['x','y'],1,True); await mk('Inne'); await view(T); await move_to(r,F)
        cnt=await pg.evaluate("Core.all().length")
        n,o=await others(); await click('[data-a=undo]')
        chk('PL1 przełożenie cyklicznego: kopia znika, termin wraca z odhaczeniem', await pg.evaluate("Core.all().filter(t=>t.movedFrom).length")==0 and 'Cykl' in await titles(T) and (await titles(F)).count('Cykl')==1 and (await st(r,T))['subs'][0][1], [cnt, await titles(T)])
        await kept('PL1 przełożenie cyklicznego',n,o)

        await reset(); r=await mk('Cykl',0,[],0,True); await mk('Inne'); await view(T); await swipe(r,160); await click('[data-a=dok]')
        chk('PL1 usunięcie terminu', 'Cykl' not in await titles(T))
        n,o=await others(); await click('[data-a=undo]')
        chk('PL1 usunięcie terminu: termin wraca', 'Cykl' in await titles(T))
        await kept('PL1 usunięcie terminu',n,o)

        await reset(); r=await mk('Cykl',0,[],0,True); await mk('Inne'); await view(T); await swipe(r,160); await click('[data-a=dmode][data-v=all]'); await click('[data-a=dok]')
        n,o=await others(); await click('[data-a=undo]')
        chk('PL1 usunięcie cyklu: cykl wraca', 'Cykl' in await titles(T) and 'Cykl' in await titles(M))
        await kept('PL1 usunięcie cyklu',n,o)

        await reset(); a=await mk('Z formularza'); await mk('Inne'); await open_task(a,T); await click('[data-a=delete]')
        n,o=await others(); await click('[data-a=undo]')
        chk('PL1 „Usuń zadanie” w formularzu: wraca', bool(await st(a,T)))
        await kept('PL1 formularz',n,o)

        await reset(); a=await mk('Lista',0,['x','y','z'],1); await mk('Inne'); await view(T); await expand(a); await del_sub(a,'y')
        n,o=await others(); await pg.evaluate("([i,k])=>{ Core.toggleSub(i,k,Core.get(i).subs[1].id); App.render(); }",[a,T]); await wait(); await click('[data-a=undo]')
        chk('PL1 podzadanie: wraca na miejsce, późniejsze odhaczenie zostaje', await st(a,T)=={'date':T,'done':False,'subs':[['x',True],['y',False],['z',True]]}, await st(a,T))
        await kept('PL1 podzadanie',n,o)

        for scope in ('day','all'):
            await reset(); r=await mk('Cykl',0,['x','y','z'],1,True); await mk('Inne'); await view(T); await expand(r); await del_sub(r,'x',scope)
            n,o=await others(); await click('[data-a=undo]')
            chk(f'PL1 podzadanie cykliczne ({scope}): wraca z odhaczeniem', await st(r,T)=={'date':T,'done':False,'subs':[['x',True],['y',False],['z',False]]}, await st(r,T))
            await kept(f'PL1 podzadanie ({scope})',n,o)

        # ================= PL2: usunięte „Tylko z tego dnia” nie wraca po przełożeniu =================
        await reset(); r=await mk('Cykl',0,['x','y','z'],1,True); await view(T); await expand(r); await del_sub(r,'y','day'); await move_to(r,F)
        cp=await pg.evaluate("Core.all().find(t=>t.movedFrom).id")
        chk('PL2 kopia bez usuniętego podzadania', await st(cp,F)=={'date':F,'done':False,'subs':[['x',True],['z',False]]}, await st(cp,F))
        await open_task(cp,F)
        chk('PL2 także w „Edytuj zadanie”', await pg.locator('.subcard .st').all_inner_texts()==['x','z'], await pg.locator('.subcard .st').all_inner_texts())
        chk('PL2 w pozostałych terminach cyklu podzadanie zostaje', [s[0] for s in (await st(r,M))['subs']]==['x','y','z'])
        h=await mk('Dawny cykl',0,['x','y'],0); await pg.evaluate("([i,k])=>Core.hideSub(i,k,Core.get(i).subs[0].id)",[h,T])
        await pg.evaluate("([i,a,b])=>Core.moveOccurrence(i,a,b)",[h,T,M])
        chk('PL2 jednorazowe (dawniej cykliczne): ukrycie idzie z datą', [s[0] for s in (await st(h,M))['subs']]==['y'], await st(h,M))

        # ================= PL3: ostatnie nieodhaczone podzadanie usunięte → wykonane =================
        await reset(); a=await mk('Jednorazowe',0,['x','y'],1); await view(T); await expand(a); await del_sub(a,'y')
        chk('PL3 widok Dzień, jednorazowe: wykonane', (await st(a,T))['done'], await st(a,T))
        await click('[data-a=undo]')
        chk('PL3 „Cofnij” przywraca niewykonane', await st(a,T)=={'date':T,'done':False,'subs':[['x',True],['y',False]]}, await st(a,T))
        await open_task(a,T); await form_del_sub('y')
        chk('PL3 formularz, jednorazowe: wykonane', (await st(a,T))['done'])
        await form_del_sub('x')
        chk('PL3 usunięcie ostatniego w wykonanym: zostaje wykonane', await st(a,T)=={'date':T,'done':True,'subs':[]}, await st(a,T))
        e=await mk('Jedno',0,['x'],0); await open_task(e,T); await form_del_sub('x')
        chk('PL3 usunięcie jedynego podzadania oznacza zadanie jako wykonane', await st(e,T)=={'date':T,'done':True,'subs':[]}, await st(e,T))
        g=await mk('Odhaczone usuwane',0,['x','y','z'],1); await open_task(g,T); await form_del_sub('x')
        chk('PL3 usunięcie odhaczonego przy dwóch nieodhaczonych nic nie zmienia', not (await st(g,T))['done'])
        f=await mk('Przyszłe',2,['x','y'],0); await pg.evaluate("([i,k])=>Core.toggleSub(i,k,Core.get(i).subs[0].id)",[f,N]); await open_task(f,N); await form_del_sub('y')
        chk('PL3 także w przyszłym terminie', (await st(f,N))['done'])
        # 2a: „Z całego cyklu” – wykonany tylko termin, z którego usunięto
        for where in ('day','form'):
            await reset(); r=await mk('Cykl',-1,['A','B','C'],2,True)
            await pg.evaluate("([i,k])=>Core.get(i).subs.slice(0,2).forEach(s=>Core.toggleSub(i,k,s.id))",[r,T])
            if where=='day': await view(T); await expand(r); await del_sub(r,'C','all')
            else: await open_task(r,T); await form_del_sub('C','all')
            chk(f'PL3 z całego cyklu ({where}): ten termin wykonany, miniony bez zmian', (await st(r,T))['done'] and not (await st(r,Y))['done'], [await st(r,Y), await st(r,T)])
        await reset(); r=await mk('Cykl',0,['A','B'],1,True); await view(T); await expand(r); await del_sub(r,'B','day')
        chk('PL3 tylko z tego dnia: wykonane', (await st(r,T))['done'])

        # ================= PL5: pole wyboru zadania a podzadania =================
        await reset(); a=await mk('Zakupy',0,['x','y','z'],1); await view(T)
        await click(f'[data-a=done][data-id="{a}"]')
        chk('PL5 odhaczenie zadania odhacza wszystkie', await st(a,T)=={'date':T,'done':True,'subs':[['x',True],['y',True],['z',True]]}, await st(a,T))
        await click(f'[data-a=done][data-id="{a}"]')
        chk('PL5 odznaczenie odznacza wszystkie', await st(a,T)=={'date':T,'done':False,'subs':[['x',False],['y',False],['z',False]]}, await st(a,T))
        await pg.goto(U+'#/today'); await wait(300)
        await click(f'[data-a=tdtask][data-id="{a}"]')
        chk('PL5 tak samo w „Dziś”', [s[1] for s in (await st(a,T))['subs']]==[True]*3 and (await st(a,T))['done'], await st(a,T))
        await open_task(a,T); await pg.fill('#subnew','w'); await click('[data-a=fsubadd]')
        x=await st(a,T)
        chk('PL5 dodanie podzadania przywraca do niewykonanych, odhaczenia zostają', not x['done'] and x['subs']==[['x',True],['y',True],['z',True],['w',False]], x)
        await reset(); r=await mk('Cykl',-2,['x'],0,True)
        await pg.evaluate("([i,ks])=>ks.forEach(k=>Core.toggleDone(i,k))",[r,[await day(-2),Y,T]])
        await open_task(r,T); await pg.fill('#subnew','nowe'); await click('[data-a=fsubadd]'); await click('[data-a=saddmode][data-v=from]'); await click('[data-a=saddok]')
        chk('PL5 cykliczne: do niewykonanych wraca tylko termin, który dostał podzadanie', await get(r,'done')=={await day(-2):True, Y:True}, await get(r,'done'))
        await view(T); await click(f'[data-a=done][data-id="{r}"]'); await pg.evaluate("([i,k])=>{Core.hideSub(i,k,Core.get(i).subs[1].id); Core.toggleDone(i,k); Core.toggleDone(i,k);}",[r,T])
        chk('PL5 podzadanie ukryte w dniu nie jest odhaczane', list((await get(r,'subDone'))[T].keys())==[(await get(r,'subs'))[0]['id']], await get(r,'subDone'))

        # ================= PL6 i PL7: liczniki tylko dla zadań, wspólna kolejność =================
        await reset()
        a,c=await mk('Alfa'),await mk('Gamma'); await pg.evaluate("([i,k])=>Core.toggleDone(i,k)",[c,T]); d=await mk('Delta')
        act=await pg.evaluate("TrainRec.upsert({id:0,name:'Spacer zmyślony',dur:'',start:Core.todayKey(),rep:{type:'daily',n:1,unit:'day',days:[],end:'never',until:'',count:0}}).id")
        await view(T)
        sub=await pg.locator('.head-pad > .sub').inner_text()
        chk('PL6 nagłówek Dnia liczy tylko zadania', sub=='3 zadania · 1 wykonane', sub)
        await pg.evaluate("([k,ids])=>Core.setDayOrder(k,ids)",[T,[d,'a:%d'%act,a,c]])
        await view(T)
        order=['Delta','Spacer zmyślony','Alfa','Gamma']
        dv=await pg.locator('.list .row .title').all_inner_texts()
        chk('PL7 widok Dzień (wzorzec)', dv==order, dv)
        await view(T,'week')
        wk=pg.locator('.wday').nth(await pg.evaluate("Core.diffDays(Core.mondayOf(Core.todayKey()),Core.todayKey())"))
        col=await wk.locator('.wline .nm').all_inner_texts(); more=await wk.locator('.more').inner_text()
        chk('PL7 Tydzień zwinięty: ta sama kolejność', col==order[:2] and more=='+2 więcej', [col,more])
        total=await pg.locator('.navrow .sub').inner_text()
        want=await pg.evaluate("(()=>{let n=0; const m=Core.mondayOf(Core.todayKey()); for(let i=0;i<7;i++) n+=Core.forDay(Core.addDays(m,i)).length; return '7 dni · '+Core.tasksWord(n);})()")
        chk('PL6 licznik tygodnia liczy tylko zadania', total==want=='7 dni · 3 zadania', [total,want])
        await wk.locator('[data-a=wtoggle]').click(); await wait()
        ex=await wk.locator('.items .ti').all_inner_texts()
        chk('PL7 Tydzień rozwinięty: ta sama kolejność', ex==order, ex)
        chk('PL6 (3a) rozwinięta karta: 3 zadania', (await wk.locator('.lines').inner_text()).strip()=='3 zadania', await wk.locator('.lines').inner_text())
        await pg.screenshot(path=SH+'week.png')
        await view(T,'month')
        ml=await pg.locator('.month-panel .mitem .ti').all_inner_texts()
        chk('PL7 Miesiąc: ta sama kolejność', ml==order, ml)
        cnt=await pg.locator('.month-panel .hdr .c').inner_text(); aria=await pg.locator(f'.mcell[data-k="{T}"]').get_attribute('aria-label')
        chk('PL6 Miesiąc: „1 z 3 wykonane”', cnt=='1 z 3 wykonane', cnt)
        chk('PL6 (3a) opis dnia dla czytnika: 3 zadania', ', 3 zadania,' in aria, aria)
        await view(M); sub=await pg.locator('.head-pad > .sub').inner_text()
        chk('PL6 dzień z samą aktywnością: 0 zadań, aktywność na liście', sub.startswith('0 zadań') and await pg.locator('.list .row .title').all_inner_texts()==['Spacer zmyślony'], sub)
        await view(M,'month')
        chk('PL6 Miesiąc, sama aktywność: licznik 0 zadań, pozycja zostaje', await pg.locator('.month-panel .hdr .c').inner_text()=='0 zadań' and await pg.locator('.month-panel .mitem .ti').all_inner_texts()==['Spacer zmyślony'])
        await pg.evaluate("([ids,k])=>ids.forEach(i=>Core.moveOccurrence(i,Core.todayKey(),k))",[[a,d],N])
        await pg.evaluate("Notif.set({dayList:true, dayH:23, dayM:55, task:false, hab:false, goal:false})")
        plan=await pg.evaluate("Notif.plan().filter(x=>x.id.startsWith('d|')).map(x=>({id:x.id,title:x.title,body:x.body}))")
        byk={x['id'][2:]:x for x in plan}
        chk('PL6 przypomnienie: liczba i lista tylko z zadań', byk.get(N,{}).get('title')=='Plan dnia: 2 zadania' and 'Spacer' not in byk[N]['body'], byk.get(N))
        chk('PL6 dzień bez zadań (z aktywnością): brak przypomnienia', M not in byk and F not in byk, list(byk))

        # ================= PL8: „Zwrot do” podąża za datą zadania =================
        async def debt(off=0):
            await reset()
            return await pg.evaluate("(o)=>{ const k=Core.addDays(Core.todayKey(),o); const e=Settle.addDebt('recv','Osoba Zmyślona',10,'bilet',Core.todayKey(),k); return [e.id,e.tid]; }",off)
        due=lambda i: pg.evaluate("(i)=>Settle.debtById(i).due",i)
        eid,tid=await debt(); await view(T); await move_to(tid)
        chk('PL8 „Przełóż” zmienia „Zwrot do”', await due(eid)==M, await due(eid))
        await click('[data-a=undo]')
        chk('PL8 „Cofnij” przywraca poprzedni termin zwrotu', await due(eid)==T and await get(tid,'date')==T, await due(eid))
        await open_task(tid,T); await pg.fill('#tytul','Zmieniony tytuł'); await click('[data-a=save]')
        chk('PL8 zapis bez zmiany daty nie rusza terminu', await due(eid)==T)
        async def set_date(i,frm,to):
            await open_task(i,frm); await click('[data-a=fdate]')
            if not await pg.locator(f'[data-a=dppick][data-k="{to}"]').count(): await click('[data-a=dpnav][data-d="1"]')
            await click(f'[data-a=dppick][data-k="{to}"]'); await click('[data-a=save]')
        await set_date(tid,T,F)
        chk('PL8 „Edytuj zadanie” zmienia „Zwrot do”', await due(eid)==F, await due(eid))
        eid2,tid2=await debt()
        await pg.evaluate("(i)=>{ const t=Core.get(i); t.repeat.type='daily'; Core.upsert(t); }",tid2); await view(T); await move_to(tid2,F)
        chk('PL8 cykliczne, przełożony termin: „Zwrot do” = nowa data', await due(eid2)==F, await due(eid2))
        await click('[data-a=undo]'); chk('PL8 cykliczne: „Cofnij”', await due(eid2)==T)
        await set_date(tid2,T,N)
        chk('PL8 cykliczne, nowy początek cyklu', await due(eid2)==N, await due(eid2))

        # ================= PL9: arkusz „Przełóż zadanie” =================
        await reset(); y,t,f=await mk('Wczoraj',-1),await mk('Dziś'),await mk('Później',3)
        opts=lambda: pg.locator('.sheet [data-a=smode]').evaluate_all("l=>l.map(b=>b.dataset.v)")
        okl=lambda: pg.locator('.sheet [data-a=sok]').inner_text()
        await view(F); await swipe(f,-160)
        chk('PL9 przyszły termin: tylko „Inna data”', await opts()==['other'] and await okl()=='Wybierz datę' and await pg.locator('.sheet .cal').count()==1, [await opts(), await okl()])
        await pg.screenshot(path=SH+'sheet_future.png')
        if not await pg.locator(f'[data-a=spick][data-k="{G}"]').count(): await click('[data-a=smonth][data-d="1"]')
        await click(f'[data-a=spick][data-k="{G}"]')
        await click('[data-a=sok]'); chk('PL9 przyszły termin: przełożenie na wybraną datę', await get(f,'date')==G)
        await view(T); await swipe(t,-160)
        chk('PL9 dzisiejszy: „Jutro” i „Inna data”', await opts()==['tomorrow','other'] and await okl()=='Przełóż na jutro', [await opts(), await okl()])
        await click('.sheet [data-a=sclose]'); await view(Y); await swipe(y,-160)
        chk('PL9 miniony bez zmian', await opts()==['tomorrow','other'] and await okl()=='Przełóż na jutro', [await opts(), await okl() if await pg.locator('.sheet').count() else 'brak arkusza', await titles(Y)])

        # ================= N2: zmiana daty w Kalendarzu Google przenosi odhaczenia =================
        await reset(); EV.clear()
        await pg.evaluate("""()=>{ localStorage.setItem('mylife.cal.v1', JSON.stringify({on:true,cid:'x.apps.googleusercontent.com',since:Core.todayKey(),mode:'both',known:{},err:[],ign:{}}));
          localStorage.setItem('mylife.cal.tok', JSON.stringify({t:'atrapa',exp:Date.now()+3600000})); }""")
        await pg.reload(); await wait(300)
        one=await mk('Jedno z trzech',0,['x','y','z'],1)
        allx=await mk('Komplet',0,['x','y'],2)
        e=await pg.evaluate("(k)=>{ const e=Settle.addDebt('owe','Ktoś Zmyślony',5,'kawa',k,k); const t=Core.get(e.tid); t.time='12:00'; Core.upsert(t); return [e.id,e.tid]; }",T)
        for i in (one,allx): await pg.evaluate("(i)=>{ const t=Core.get(i); t.time='10:00'; Core.upsert(t); }",i)
        # v74 (Z9): zadanie o zwrocie nie jest wysyłane do Google – powiązanie z wydarzeniem (jak w danych z v73) tworzymy, zdejmując na chwilę znacznik zwrotu
        await pg.evaluate("(i)=>{ const t=Core.get(i); window.__dd=t.debt; delete t.debt; Core.upsert(t); }",e[1])
        await pg.evaluate("GCal.sync(false)")
        await pg.evaluate("(i)=>{ const t=Core.get(i); t.debt=window.__dd; Core.upsert(t); }",e[1])
        for i in (one,allx,e[1]):
            ev=EV[(await get(i,'g'))['id']]
            ev['start']={'dateTime':N+'T10:00:00'}; ev['end']={'dateTime':N+'T11:00:00'}; ev['updated']=stamp(120)
        res=await pg.evaluate("GCal.sync(false)")
        chk('N2 synchronizacja z atrapą bez błędów', res=={'ok':True,'errors':0}, res)
        chk('N2 odhaczenia podzadań przeszły na nowy dzień', await st(one,N)=={'date':N,'done':False,'subs':[['x',True],['y',False],['z',False]]} and list(await get(one,'subDone'))==[N], [await st(one,N), await get(one,'subDone')])
        chk('N2 komplet: jak „Przełóż” (odhaczenia idą, zadanie wykonane)', await st(allx,N)=={'date':N,'done':True,'subs':[['x',True],['y',True]]} and await get(allx,'done')=={N:True}, [await st(allx,N), await get(allx,'done')])
        chk('PL8 (4a) data z Kalendarza Google zmienia „Zwrot do”', await due(e[0])==N, await due(e[0]))

        chk('bez błędów JS', not errs, errs)
        await b.close()
    srv.terminate()

asyncio.run(main())
print('WYNIK', ok)
