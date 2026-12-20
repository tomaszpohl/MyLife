from paths import ROOT, shots, wait_port, stab
import asyncio, subprocess, time, sys, json, datetime, os
from urllib.parse import urlparse, parse_qs
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8939','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8939)
U='http://localhost:8939/'; SH=shots('39'); os.makedirs(SH, exist_ok=True)
W='https://mylife-polar.tomekpohl.workers.dev'
TR=[]; CALLS=[]; CORS={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'Authorization, Content-Type, Accept','Access-Control-Allow-Methods':'GET, POST, OPTIONS'}
SPORTS=[{'identifier':{'id':'1'},'name':'RUNNING'},{'identifier':{'id':'9'},'name':'STRENGTH_TRAINING'}]
def tr(pid, d, sport, mins, hh='18:00', kcal=400):
    TR.append({'identifier':{'id':pid},'startTime':d+'T'+hh+':00','durationMillis':int(mins*60000),'distanceMeters':None,'calories':kcal,'hrAvg':120,'hrMax':150,'trainingLoad':70,'sport':{'identifier':{'id':sport}},'name':''})
async def worker(route):
    req=route.request; u=urlparse(req.url); q=parse_qs(u.query)
    if req.method=='OPTIONS': await route.fulfill(status=204, headers=CORS); return
    if u.path=='/data/sports/list': await route.fulfill(status=200, headers=CORS, content_type='application/json', body=json.dumps(SPORTS)); return
    if u.path=='/data/training-sessions/list':
        f=q['from'][0][:10]; t=q['to'][0][:10]; CALLS.append(f)
        await route.fulfill(status=200, headers=CORS, content_type='application/json', body=json.dumps([x for x in TR if f<=x['startTime'][:10]<t])); return
    await route.fulfill(status=404, headers=CORS, body='')
ok=[0,0]
def chk(n,c): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n)
S=lambda n,kg:{'name':'Wyciskanie','kind':'str','bw':False,'sets':[{'n':3,'kg':kg,'reps':10}]}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={'width':390,'height':844})
        await ctx.route(W+'/**', worker)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()")
        T=await pg.evaluate("Core.todayKey()"); add=lambda n:(datetime.date.fromisoformat(T)+datetime.timedelta(days=n)).isoformat()
        # Stan po v38: siłowy s1 usunięty w v37 (pid w seen), s2 zmieniony (zostaje jako trening z Polar); synchronizacja już była (lastD dziś).
        db={'version':1,'next':10,'list':[
          {'id':2,'d':add(-60),'name':'Siła po zmianie','src':'polar','pid':'s2','pol':{'kcal':1},'tags':['siłowy'],'ex':[{'name':'Trening siłowy','kind':'car','min':40,'iv':False,'ivs':[],'watts':None,'km':None}]},
          {'id':3,'d':add(-49),'name':'Klatka A','tags':['siłowy'],'ex':[S(0,50)]},
          {'id':4,'d':add(-40),'name':'Klatka B','tags':['siłowy'],'ex':[S(0,55)]},
          {'id':5,'d':add(-3),'name':'Plecy','tags':['siłowy'],'ex':[S(0,60)]},
          {'id':6,'d':add(-2),'name':'Nogi','tags':['siłowy'],'ex':[S(0,70)]},
          {'id':7,'d':add(-2),'name':'Brzuch','tags':[],'ex':[S(0,0)]}],
          'rec':{'next':1,'list':[]},'tags':['siłowy'],'pol':{'seen':{'s1':1,'s2':1},'c37':1}}
        await pg.evaluate("d=>localStorage.setItem('mylife.train.v1', JSON.stringify(d))", db)
        tr('s1', add(-50), '9', 55, '17:30', 410)   # usunięty w v37 – ma wrócić do kolejki (pełny okres)
        tr('s2', add(-60), '9', 40)                 # trening z v36 zmieniony – nie trafia do kolejki
        tr('s3', add(-3), '9', 58, '18:05', 412)    # jeden ręczny trening tego dnia – auto
        tr('s4', add(-2), '9', 47, '09:20', 351)    # dwa ręczne – ręcznie
        tr('r1', add(-1), '1', 30)                  # bieg – zwykły trening z Polar
        await pg.evaluate("(a)=>localStorage.setItem('mylife.polar.v1', JSON.stringify({on:true,url:a[0],since:Core.addDays(a[1],-70),last:'x',lastD:a[1],at:Date.now()}))", [W,T])
        await pg.evaluate("localStorage.setItem('mylife.polar.tok', JSON.stringify({a:'A0',r:'R0',exp:Date.now()+3e6}))")
        await pg.goto(U+'#/settings'); await pg.reload(); await pg.wait_for_timeout(300); await stab(pg,'int')
        await pg.click('[data-a=pftog]'); await pg.wait_for_timeout(30)
        t=await pg.inner_text('main')
        chk('przełącznik „Łącz z ręcznymi treningami” włączony', await pg.locator('[data-a=pfauto][aria-checked=true]').count()==1 and 'gdy jest jeden' in t)
        chk('opis: sesje siłowe nie tworzą osobnych treningów', 'Sesje siłowe z zegarka nie tworzą osobnych treningów' in t)
        await pg.screenshot(path=SH+'settings.png')
        await pg.click('[data-a=pfsync]'); await pg.wait_for_timeout(900)
        msg=await pg.inner_text('.pfmsg'); print('   ', msg)
        chk('pełny okres od daty początku (pierwsza porcja = since)', CALLS and CALLS[0]==add(-70))
        chk('komunikat: pobrano 3, dopasowano 1, do przypisania 2', 'Sesje siłowe: pobrano 3 nowe.' in msg and 'Dopasowano do ręcznych treningów: 1.' in msg and 'Do przypisania: 2' in msg)
        chk('Plecy połączone automatycznie z s3', await pg.evaluate("(()=>{const w=Train.get(5);return !!w.pol && w.pol.pid==='s3' && w.pol.auto===true && w.pol.start==='18:05' && w.pol.kcal===412 && !w.src})()"))
        chk('brak nowych treningów siłowych w historii; bieg dodany', await pg.evaluate("Train.list().filter(w=>w.src==='polar').map(w=>w.pid).sort().join()")=='r1,s2')
        chk('kolejka: s4, s1', await pg.evaluate("Train.polQ().map(q=>q.pid).join()")=='s4,s1')
        CALLS.clear(); await pg.click('[data-a=pfsync]'); await pg.wait_for_timeout(700)
        chk('kolejna synchronizacja: znów okres -30 dni, bez duplikatów', CALLS and CALLS[0]==add(-30) and await pg.evaluate("Train.polQ().length")==2)
        # wyłączenie automatu
        await pg.click('[data-a=pfauto]'); await pg.wait_for_timeout(30)
        chk('wyłączony – zapis i opis', await pg.evaluate("Polar.state().auto")==False and 'Wyłączone: sesje czekają' in await pg.inner_text('main'))
        await pg.click('[data-a=pfauto]')
        # ---- Historia: karta kolejki
        await pg.goto(U+'#/train/history'); await pg.wait_for_timeout(100)
        chk('karta „Z Polar do przypisania: 2”', 'Z Polar do przypisania: 2' in await pg.inner_text('.tqcard'))
        chk('plakietka Polar z ogniwami przy Plecy', await pg.locator('.tcard:has-text("Plecy") .tlinkb').count()==1)
        await pg.click('[data-a=trqtog]'); await pg.wait_for_timeout(30)
        t=await pg.inner_text('.tqcard')
        chk('do 3 kandydatów, „ten sam dzień” x2 dla s4', await pg.locator('.tqitem >> nth=0').locator('.tqcand').count()==3 and await pg.locator('.tqitem >> nth=0').locator('.tqsame').count()==2)
        await pg.screenshot(path=SH+'hist-queue.png', full_page=True)
        await pg.click('[data-a=trqauto]'); await pg.wait_for_timeout(30)
        chk('auto bez jednoznacznego dopasowania', 'Nie znaleziono jednoznacznego dopasowania' in await pg.inner_text('.tqcard'))
        await pg.click('.tqitem >> nth=0 >> .tqcand:has-text("Nogi")'); await pg.wait_for_timeout(30)
        chk('ręczne połączenie s4 → Nogi', await pg.evaluate("Train.get(6).pol.pid==='s4' && Train.get(6).pol.auto===false") and 'Połączono z treningiem „Nogi”' in await pg.inner_text('.tqcard'))
        await pg.click('[data-a=trqskip]'); await pg.wait_for_timeout(30)
        chk('Pomiń – kolejka pusta, karta znika', await pg.evaluate("Train.polQ().length")==0 and await pg.locator('.tqcard').count()==0)
        await pg.goto(U+'#/settings'); await pg.wait_for_timeout(100); await stab(pg,'int')
        if await pg.locator('[data-a=pfsync]').count()==0: await pg.click('[data-a=pftog]')
        await pg.click('[data-a=pfsync]'); await pg.wait_for_timeout(700)
        chk('pominięta sesja nie wraca', await pg.evaluate("Train.polQ().length")==0)
        # ---- Trening z dnia
        await pg.goto(U+'#/train/day/6'); await pg.wait_for_timeout(80)
        t=await pg.inner_text('main')
        chk('karta dołączonych danych (ręcznie, start, czas z zegarka)', 'Dane z Polar Flow dołączone do treningu' in t and 'Połączono ręcznie.' in t and '09:20' in t and 'Czas z zegarka' in t)
        await pg.screenshot(path=SH+'day-linked.png', full_page=True)
        await pg.click('[data-a=trqunlink]'); await pg.wait_for_timeout(30)
        chk('Odłącz – sesja wraca do kolejki', await pg.evaluate("!Train.get(6).pol && Train.polQ().map(q=>q.pid).join()==='s4'"))
        t=await pg.inner_text('main')
        chk('karta „Polar Flow” z przyciskiem', 'Połącz z treningiem z Polar' in t)
        await pg.click('[data-a=trqpk]'); await pg.wait_for_timeout(30)
        chk('lista sesji z „ten sam dzień”', await pg.locator('.tqses.same').count()==1)
        await pg.screenshot(path=SH+'day-pick.png', full_page=True)
        await pg.click('.tqses'); await pg.wait_for_timeout(30)
        chk('połączono z dnia', await pg.evaluate("Train.get(6).pol.pid==='s4'"))
        # ---- Edycja: karta informacyjna, zapis zachowuje pol
        await pg.goto(U+'#/train/edit/6'); await pg.wait_for_timeout(80)
        chk('karta „Dane z Polar Flow dołączone” w edycji', 'Odłączysz je w „Trening z dnia”' in await pg.inner_text('main'))
        await pg.fill('#t-name','Nogi 2'); await pg.click('#trsave'); await pg.wait_for_timeout(80)
        chk('zapis zachowuje pol', await pg.evaluate("Train.get(6).name==='Nogi 2' && Train.get(6).pol.pid==='s4'"))
        # usunięcie połączonego treningu oddaje sesję + Cofnij
        await pg.evaluate("Train.remove(6)")
        chk('usunięcie oddaje sesję do kolejki', await pg.evaluate("Train.polQ().map(q=>q.pid).join()")=='s4')
        await pg.evaluate("Train.restore(JSON.parse(JSON.stringify(%s)))" % 'null')  # no-op
        # ---- Postępy wg kategorii – miary
        await pg.goto(U+'#/train/progress'); await pg.wait_for_timeout(80)
        await pg.click('[data-a=trpview][data-v=tag]'); await pg.wait_for_timeout(30)
        chk('przełącznik miary', await pg.locator('[data-a=trtm]').count()==3)
        await pg.click('[data-a=trtm][data-v=kcal]'); await pg.wait_for_timeout(30)
        t=await pg.inner_text('main')
        chk('Kalorie: 1 z 3 (%s)' % t[t.find('Liczone tylko'):][:60], 'Liczone tylko treningi z danymi z Polar: 1 z 3' in t and '412 kcal' in t and 'OSTATNI' in t.upper())   # od v51 etykieta „OSTATNI”
        await pg.screenshot(path=SH+'prog-kcal.png', full_page=True)
        await pg.click('[data-a=trtm][data-v=hr]'); await pg.wait_for_timeout(30)
        chk('Śr. tętno', '120 bpm' in await pg.inner_text('main'))
        await pg.goto(U+'#/train'); await pg.wait_for_timeout(30)
        chk('bez błędów JS', not errs); print(errs)
        await b.close()
    srv.terminate(); print('WYNIK: %d OK, %d FAIL'%tuple(ok))
asyncio.run(main())
