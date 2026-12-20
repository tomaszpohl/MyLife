from paths import ROOT, shots, wait_port, stab
import asyncio, subprocess, time, sys, json, datetime, os
from urllib.parse import urlparse, parse_qs
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8937','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8937)
U='http://localhost:8937/'; SH=shots('37'); os.makedirs(SH, exist_ok=True)
W='https://mylife-polar.tomekpohl.workers.dev'
TR=[]; CORS={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'Authorization, Content-Type, Accept','Access-Control-Allow-Methods':'GET, POST, OPTIONS'}
SPORTS=[{'identifier':{'id':'1'},'name':'RUNNING'},{'identifier':{'id':'2'},'name':'WALKING'},{'identifier':{'id':'9'},'name':'STRENGTH_TRAINING'}]
def tr(pid, d, sport, mins):
    TR.append({'identifier':{'id':pid},'startTime':d+'T18:00:00','durationMillis':int(mins*60000),'distanceMeters':None,'calories':300,'hrAvg':120,'hrMax':150,'trainingLoad':40,'sport':{'identifier':{'id':sport}},'name':''})
async def worker(route):
    req=route.request; u=urlparse(req.url); q=parse_qs(u.query)
    if req.method=='OPTIONS': await route.fulfill(status=204, headers=CORS); return
    if u.path=='/auth/start': await route.fulfill(status=302, headers={'Location': q['return'][0]+'#polar_nonce=%s&polar_access=A0&polar_refresh=R0&polar_expires=3599'%q['nonce'][0]}); return
    if u.path=='/data/sports/list': await route.fulfill(status=200, headers=CORS, content_type='application/json', body=json.dumps(SPORTS)); return
    if u.path=='/data/training-sessions/list':
        f=q['from'][0][:10]; t=q['to'][0][:10]
        await route.fulfill(status=200, headers=CORS, content_type='application/json', body=json.dumps([x for x in TR if f<=x['startTime'][:10]<t])); return
    await route.fulfill(status=404, headers=CORS, body='')
ok=[0,0]
def chk(n,c): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={'width':390,'height':844})
        await ctx.route(W+'/**', worker)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()")
        T=await pg.evaluate("Core.todayKey()"); add=lambda n:(datetime.date.fromisoformat(T)+datetime.timedelta(days=n)).isoformat()
        # ---- 1. Jednorazowe usunięcie treningów siłowych z Polar (v36)
        db={'version':1,'next':5,'list':[
          {'id':1,'d':add(-3),'name':'Trening siłowy','src':'polar','pid':'s1','pol':{'kcal':1},'tags':[],'ex':[{'name':'Trening siłowy','kind':'car','min':50,'iv':False,'ivs':[],'watts':None,'km':None}]},
          {'id':2,'d':add(-2),'name':'Siła po zmianie','src':'polar','pid':'s2','pol':{'kcal':1},'tags':['moje'],'ex':[{'name':'Trening siłowy','kind':'car','min':40,'iv':False,'ivs':[],'watts':None,'km':None}]},
          {'id':3,'d':add(-2),'name':'Bieganie','src':'polar','pid':'r1','pol':{'kcal':1},'tags':[],'ex':[{'name':'Bieganie','kind':'car','min':30,'iv':False,'ivs':[],'watts':None,'km':5}]},
          {'id':4,'d':add(-1),'name':'Trening siłowy','tags':[],'ex':[{'name':'Trening siłowy','kind':'car','min':50,'iv':False,'ivs':[],'watts':None}]}],
          'rec':{'next':1,'list':[]},'tags':['moje'],'pol':{'seen':{'s1':1,'s2':1,'r1':1}}}
        await pg.evaluate("d=>localStorage.setItem('mylife.train.v1', JSON.stringify(d))", db)
        await pg.reload(); await pg.wait_for_timeout(200)
        ids=await pg.evaluate("Train.list().map(w=>w.id).sort()")
        chk('usunięty tylko niezmieniony siłowy z Polar (zostają 2,3,4): %s'%ids, ids==[2,3,4])
        chk('seen zachowane', await pg.evaluate("Train.polSeen('s1')"))
        await pg.reload(); await pg.wait_for_timeout(100)
        chk('jednorazowo (flaga c37)', await pg.evaluate("JSON.parse(localStorage.getItem('mylife.train.v1')).pol.c37===1"))
        # ---- 2. Polar: trening siłowy pomijany
        tr('p1', add(-1), '9', 45); tr('p2', add(-1), '1', 30)
        await pg.evaluate("(T)=>localStorage.setItem('mylife.polar.v1', JSON.stringify({on:true,url:'%s',since:Core.addDays(T,-5),last:'',at:0}))"%W, T)
        await pg.evaluate("localStorage.setItem('mylife.polar.tok', JSON.stringify({a:'A0',r:'R0',exp:Date.now()+3e6}))")
        await pg.goto(U+'#/settings'); await pg.reload(); await pg.wait_for_timeout(300); await stab(pg,'int')
        await pg.click('[data-a=pftog]')
        chk('informacja o sesjach siłowych w Ustawieniach (od v39)', 'Sesje siłowe z zegarka nie tworzą osobnych treningów' in await pg.inner_text('main'))
        await pg.click('[data-a=pfsync]'); await pg.wait_for_timeout(800)
        msg=await pg.inner_text('.pfmsg'); print('   ', msg)
        chk('komunikat: sesja siłowa pobrana, nowy trening (od v39)', 'Sesje siłowe: pobrano 1' in msg and 'Nowe treningi: 1' in msg)
        chk('p1 nie zapisany, p2 ze sportem', await pg.evaluate("!Train.list().some(w=>w.pid==='p1') && Train.list().find(w=>w.pid==='p2').sport==='RUNNING'"))
        # TrainRecur: siłowy wyszarzony
        await pg.goto(U+'#/train/recur'); await pg.wait_for_timeout(100); await pg.click('[data-a=tcnew]')
        await pg.click('[data-a=tcsync]'); await pg.wait_for_timeout(50)   # od v38 lista sportów po włączeniu „Synchronizuj z Polar”
        await pg.fill('#tc-polq','siłowy'); await pg.wait_for_timeout(30)
        chk('Trening siłowy nieaktywny na liście', await pg.locator('.tcpopt.off').count()==1 and 'nie jest synchronizowany' in await pg.inner_text('.tcpopt.off'))
        await pg.screenshot(path=SH+'recur.png')
        await pg.click('[data-a=tccancel]') if await pg.locator('[data-a=tccancel]').count() else None
        # ---- 3. Historia: znacznik frazą, chipy, suwak Polar
        await pg.evaluate("""(T)=>{ Train.upsert({id:0,d:Core.addDays(T,-6),name:'Klatka A',tags:['siłowy','personalny'],ex:[{name:'Wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:50,reps:10}]}]});
          Train.upsert({id:0,d:Core.addDays(T,-4),name:'Klatka B',tags:['siłowy'],ex:[{name:'Wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:60,reps:10}]}]});
          Train.upsert({id:0,d:Core.addDays(T,-2),name:'Klatka C',tags:['siłowy'],ex:[{name:'Wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:55,reps:10}]}]});
          Train.upsert({id:0,d:Core.addDays(T,-1),name:'Rower',tags:['kondycja'],ex:[{name:'Rower',kind:'car',min:40,iv:false,ivs:[],watts:null}]}); }""", T)
        await pg.goto(U+'#/train/history'); await pg.wait_for_timeout(100)
        n0=await pg.locator('.tcard').count()
        await pg.fill('#th-tq','SIŁ'.lower().replace('ł','l')); await pg.wait_for_timeout(30)
        chk('fraza „sil” → 3 treningi, fokus zostaje', await pg.locator('.tcard').count()==3 and await pg.evaluate("document.activeElement.id")=='th-tq')
        await pg.fill('#th-tq',''); await pg.wait_for_timeout(30)
        chk('pusta fraza – wszystkie treningi', await pg.locator('.tcard').count()==n0)
        # (chipy znaczników z v37 zastąpione w v38 „Konfiguracją kategorii” – test38)
        await pg.click('[data-a=trhidep]'); await pg.wait_for_timeout(30)
        chk('suwak ukrywa Polar (połączone ręczne z plakietką zostają)', await pg.locator('.tcard .tpolb:not(.tlinkb)').count()==0 and await pg.locator('[data-a=trhidep][aria-checked=true]').count()==1)
        await pg.screenshot(path=SH+'history.png')
        # (4. Postępy wg znacznika z v37 zastąpione „Wg kategorii” w v38 – test38)
        # ---- 5. Wydatki: edycja pozycji listy „Do zapisania”
        await pg.goto(U+'#/fin/exp'); await pg.wait_for_timeout(100)
        await pg.click('[data-a=faddopen]'); await pg.wait_for_timeout(50)
        cats=await pg.evaluate("Fin.activeCats().map(c=>c.id)")
        async def addd(desc, amt, ci):
            await pg.fill('#fdesc', desc); await pg.fill('#famt', amt)
            await pg.click('[data-a=fcatdd]'); await pg.click('[data-a=faddcat][data-v="%s"]'%cats[ci]); await pg.click('[data-a=fadddraft]'); await pg.wait_for_timeout(30)
        await addd('Chleb','5,50',0); await addd('Bilet','4',2)
        await pg.click('[data-a=fdeedit][data-i="0"]'); await pg.wait_for_timeout(30)
        chk('tytuł Edytuj pozycję listy, wczytane', await pg.locator('h1:has-text("Edytuj pozycję listy")').count()==1 and await pg.input_value('#fdesc')=='Chleb' and await pg.input_value('#famt')=='5,50')
        chk('wyróżniona pozycja', await pg.locator('.fdrow.on').count()==1)
        await pg.fill('#famt','6,20'); await pg.fill('#fdesc','Chleb razowy'); await pg.click('[data-a=fdesave]'); await pg.wait_for_timeout(30)
        d=await pg.evaluate("Fin.expenses().length")
        t=await pg.inner_text('.overlay')
        chk('zapis podmienia pozycję bez zapisu wydatku', d==0 and 'Chleb razowy' in t and '6,20' in t and 'Razem: 10,20 zł' in t and await pg.locator('h1:has-text("Nowe wydatki")').count()==1)
        await pg.click('[data-a=fdeedit][data-i="1"]'); await pg.click('[data-a=fdecancel]'); await pg.wait_for_timeout(30)
        chk('Anuluj edycję – formularz pusty', await pg.input_value('#fdesc')=='' and await pg.locator('.fdrow.on').count()==0)
        await pg.click('[data-a=fdeedit][data-i="1"]'); await pg.click('[data-a=fdraftdel][data-i="1"]'); await pg.wait_for_timeout(30)
        chk('usunięcie edytowanej kończy edycję', await pg.locator('h1:has-text("Nowe wydatki")').count()==1 and await pg.locator('.fdrow').count()==1)
        await pg.screenshot(path=SH+'exp-draft.png', full_page=True)
        await pg.click('[data-a=faddsave]'); await pg.wait_for_timeout(50)
        chk('Zapisz wszystkie zapisuje edytowaną', await pg.evaluate("Fin.expenses().map(e=>e.desc+':'+e.amt).join()")=='Chleb razowy:6.2')
        # ---- 6. Inwestycje: widoki, ROI, historia
        await pg.evaluate("""(T)=>{ Fin.invSave({amt:1000,goal:'ETF',d:Core.addDays(T,-40)}); Fin.invSave({amt:500,goal:'ETF',d:Core.addDays(T,-1)}); Fin.invSave({amt:2000,goal:'Obligacje',d:Core.addDays(T,-2)});
          Fin.addItem('a','Konto maklerskie',1800); Fin.addItem('a','Obligacje skarbowe',2100); }""", T)
        await pg.goto(U+'#/fin/inv'); await pg.wait_for_timeout(100)
        chk('3 widoki, domyślnie Statystyki', await pg.locator('[data-a=fvtab]').count()==3 and await pg.locator('[data-a=fvtab][data-v=stat][aria-checked=true]').count()==1 and await pg.locator('[data-a=fvnew]').count()==1 and 'Wpisy w okresie' not in await pg.inner_text('main'))
        await pg.click('[data-a=fvtab][data-v=hist]'); await pg.wait_for_timeout(30)
        t=await pg.inner_text('main')
        m_last=add(-1)[:7]
        chk('Historia: miesiąc ostatniego wpisu', 'wpłacono w miesiącu' in t.lower() and 'wpisy w okresie' in t.lower())   # etykiety wielkimi literami (CSS)
        await pg.click('[data-a=fvhmode][data-v=y]'); await pg.wait_for_timeout(30)
        chk('Historia rok: suma', 'Wpłacono w roku' in await pg.inner_text('main'))
        await pg.click('.fvrow >> nth=0'); await pg.wait_for_timeout(30)
        chk('edycja wpisu z Historii', await pg.locator('[aria-label="Edytuj inwestycję"]').count()==1)
        await pg.click('[data-a=fvclose]')
        await pg.click('[data-a=fvtab][data-v=roi]'); await pg.wait_for_timeout(30)
        chk('ROI pusty – opis', 'Powiąż aktywo z Majątku z celami inwestycji' in await pg.inner_text('main'))
        await pg.click('[data-a=fvrdnew]'); await pg.wait_for_timeout(30)
        await pg.click('.frdopt:has-text("Konto maklerskie")'); await pg.click('[data-a=fvrdgoal][data-k="etf"]'); await pg.wait_for_timeout(30)
        chk('podpowiedź: wpłacono 1500 → zysk 300', 'Wpłacono 1 500,00 zł · wartość 1 800,00 zł → zysk 300,00 zł.' in await pg.inner_text('[data-rdhint]'))
        await pg.click('[data-a=fvrdsave]'); await pg.wait_for_timeout(30)
        await pg.click('[data-a=fvrdnew]'); await pg.wait_for_timeout(30)
        chk('cel ETF i aktywo zajęte w nowym powiązaniu', await pg.locator('[data-a=fvrdgoal][data-k="etf"]').count()==0 and await pg.locator('.frdopt').count()==1)
        await pg.click('.frdopt'); await pg.click('[data-a=fvrdgoal][data-k="obligacje"]'); await pg.click('[data-a=fvrdsave]'); await pg.wait_for_timeout(30)
        t=await pg.inner_text('main')
        chk('ROI łącznie: +400 (3500 → 3900)', 'Zysk z inwestycji' in t and '+400,00 zł' in t and '3 500,00 zł' in t and '3 900,00 zł' in t)
        await pg.click('.froi:has-text("Obligacje skarbowe")'); await pg.wait_for_timeout(30)
        await pg.fill('[data-in=fin-rdval]','1900'); await pg.wait_for_timeout(20)
        chk('podpowiedź na żywo – strata', 'strata 100,00 zł' in await pg.inner_text('[data-rdhint]'))
        await pg.click('[data-a=fvrdsave]'); await pg.wait_for_timeout(30)
        h=await pg.evaluate("Fin.hist().slice(-1)[0].note")
        chk('wartość zapisana w Majątku z historią (%s)'%h, await pg.evaluate("Fin.items().find(i=>i.name==='Obligacje skarbowe').val")==1900 and 'Aktualizacja: Obligacje skarbowe' in h)
        await pg.screenshot(path=SH+'roi.png', full_page=True)
        await pg.click('.froi:has-text("Obligacje skarbowe")'); await pg.click('[data-a=fvrddel]'); await pg.wait_for_timeout(30)
        chk('usuń powiązanie – aktywo zostaje', await pg.locator('.froi').count()==1 and await pg.evaluate("Fin.items().some(i=>i.name==='Obligacje skarbowe')"))
        await pg.evaluate("Fin.removeItem(Fin.items().find(i=>i.name==='Konto maklerskie').id)")
        chk('usunięcie aktywa usuwa powiązanie', await pg.evaluate("Fin.retLinks().length")==0)
        chk('kopia finansów zawiera invRet', 'invRet' in await pg.evaluate("Fin.exportData()"))
        await pg.goto(U+'#/fin'); await pg.wait_for_timeout(30); await pg.goto(U+'#/fin/inv'); await pg.wait_for_timeout(50)
        chk('widok nie jest pamiętany', await pg.locator('[data-a=fvtab][data-v=stat][aria-checked=true]').count()==1)
        # ---- 7. Lista zakupów: Cofnij (0)
        src=open(os.path.join(ROOT,'diet-ui.js')).read()
        chk('Cofnij zawsze z liczbą', 'Cofnij (${hn})' in src)
        chk('bez błędów JS', not errs); print(errs)
        await b.close()
    srv.terminate(); print('WYNIK: %d OK, %d FAIL'%tuple(ok))
asyncio.run(main())
