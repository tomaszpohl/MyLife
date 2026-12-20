from paths import ROOT, shots, wait_port, stab
import asyncio, subprocess, time, sys, json, datetime
from urllib.parse import urlparse, parse_qs, unquote
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8936','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8936)
U='http://localhost:8936/'; SH=shots('36')
import os; os.makedirs(SH, exist_ok=True)
W='https://mylife-polar.tomekpohl.workers.dev'
TR=[]; CALLS=[]; ST={'refresh':0,'expire':False,'fail_refresh':False}
CORS={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'Authorization, Content-Type, Accept','Access-Control-Allow-Methods':'GET, POST, OPTIONS'}
SPORTS=[{'identifier':{'id':'1'},'name':'RUNNING','type':'SINGLE'},{'identifier':{'id':'2'},'name':'WALKING'},{'identifier':{'id':'3'},'name':'YOGA'},{'identifier':{'id':'4'},'name':'NORDIC_WALKING'}]
def tr(pid, d, sport, mins, dist=None, name=''):
    TR.append({'identifier':{'id':pid},'startTime':d+'T18:02:34','durationMillis':int(mins*60000),'distanceMeters':dist,'calories':498,'hrAvg':148,'hrMax':171,'trainingLoad':96.4,'sport':{'identifier':{'id':sport}},'name':name})
async def worker(route):
    req=route.request; u=urlparse(req.url); path=u.path; q=parse_qs(u.query); CALLS.append((req.method,path,u.query))
    if req.method=='OPTIONS': await route.fulfill(status=204, headers=CORS); return
    if path=='/auth/start':
        ST['expire']=False; ST['fail_refresh']=False   # nowe logowanie = świeży token (wcześniej zależało od czasu w teście)
        ret=q['return'][0]; await route.fulfill(status=302, headers={'Location': ret+'#polar_nonce=%s&polar_access=A0&polar_refresh=R0&polar_expires=3599&polar_scope=x'%q['nonce'][0]}); return
    if path=='/auth/refresh':
        if ST['fail_refresh']: await route.fulfill(status=400, headers=CORS, content_type='application/json', body='{"error":"invalid_grant"}'); return
        ST['refresh']+=1; ST['expire']=False
        await route.fulfill(status=200, headers=CORS, content_type='application/json', body=json.dumps({'access_token':'A%d'%ST['refresh'],'refresh_token':'R%d'%ST['refresh'],'expires_in':3599})); return
    auth=req.headers.get('authorization','')
    if ST['expire'] or not auth.startswith('Bearer A'): await route.fulfill(status=401, headers=CORS, body='{}'); return
    if path=='/data/sports/list': await route.fulfill(status=200, headers=CORS, content_type='application/json', body=json.dumps(SPORTS)); return
    if path=='/data/training-sessions/list':
        f=q['from'][0]; t=q['to'][0]
        assert f.endswith('T00:00:00') and t.endswith('T00:00:00'), (f,t)
        items=[x for x in TR if f[:10] <= x['startTime'][:10] < t[:10]]
        await route.fulfill(status=200, headers=CORS, content_type='application/json', body=json.dumps(items)); return
    await route.fulfill(status=404, headers=CORS, body='')
ok=[0,0]
def chk(name, cond):
    ok[0 if cond else 1]+=1; print(('OK  ' if cond else 'FAIL') , name)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=2)
        await ctx.route(W+'/**', worker)
        pg = await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(200)
        T = await pg.evaluate("Core.todayKey()"); add=lambda n: (datetime.date.fromisoformat(T)+datetime.timedelta(days=n)).isoformat()
        # Aktywności: Spacer codziennie 30 min (Chodzenie), Joga codziennie bez czasu (Joga), Rower bez Polar
        await pg.evaluate("""(T)=>{ const R=TrainRec; const rep={type:'daily',n:1,unit:'day',days:[],end:'never',until:'',count:0};
          R.upsert({id:0,name:'Spacer',dur:'30',start:Core.addDays(T,-5),rep,polar:['WALKING']});
          R.upsert({id:0,name:'Joga',dur:'',start:Core.addDays(T,-3),rep,polar:['YOGA']});
          R.upsert({id:0,name:'Rower',dur:'',start:Core.addDays(T,-3),rep}); }""", T)
        tr('p1', add(-4), '2', 45); tr('p2', add(-2), '2', 65); tr('p3', add(-1), '2', 20)
        tr('p4', add(-1), '1', 47, 8200); tr('p5', add(-1), '3', 30, None, 'Joga poranna'); tr('p0', add(-40), '1', 30)
        # ---- TrainRecur: sekcja Polar w oknie
        await pg.goto(U+'#/train/recur'); await pg.wait_for_timeout(100)
        txt = await pg.inner_text('main')
        chk('lista aktywności: · Polar: Chodzenie', 'Polar: Chodzenie' in txt)
        await pg.click('[data-a=tcnew]'); await pg.wait_for_timeout(50)
        if await pg.get_attribute('[data-a=tcsync]','aria-checked')!='true': await pg.click('[data-a=tcsync]'); await pg.wait_for_timeout(50)   # od v38 sporty po włączeniu synchronizacji
        chk('sekcja SPORTY POLAR FLOW', await pg.locator('text=Sporty Polar Flow').count()>0)
        chk('165 sportów', await pg.locator('.tcpopt').count()==165)
        await pg.fill('#tc-polq','spacer'); await pg.wait_for_timeout(30)
        chk('spacer → Chodzenie', (await pg.locator('.tcpopt').all_inner_texts())==['Chodzenie'])
        chk('fokus zostaje w polu', await pg.evaluate("document.activeElement.id")=='tc-polq')
        await pg.click('.tcpopt'); await pg.wait_for_timeout(30)
        await pg.fill('#tc-polq','nordic'); await pg.click('.tcpopt'); await pg.wait_for_timeout(30)
        chk('2 chipy', await pg.locator('.tcpchip').count()==2)
        await pg.fill('#tc-polq','xyzq'); chk('brak wyników', 'Brak sportów pasujących' in await pg.inner_text('[data-pollist]'))
        await pg.click('.tcpchip:nth-child(2) button'); chk('× usuwa chip', await pg.locator('.tcpchip').count()==1)
        await pg.fill('.tcmodal input[data-in=train-cname]','Marsz'); await pg.click('[data-a=tcsave]'); await pg.wait_for_timeout(50)
        pol = await pg.evaluate("TrainRec.list().find(a=>a.name==='Marsz').polar")
        chk('zapis polar: [WALKING]', pol==['WALKING'])
        await pg.screenshot(path=SH+'recur.png')
        # edycja zachowuje mapowanie
        await pg.evaluate("TrainRec.remove(TrainRec.list().find(a=>a.name==='Marsz').id)")
        # ---- Ustawienia: walidacja i połączenie
        await pg.goto(U+'#/settings'); await pg.wait_for_timeout(100); await stab(pg,'int')
        chk('karta Polar w Ustawieniach', await pg.locator('text=Synchronizacja z Polar Flow').count()>0)
        await pg.click('[data-a=pftog]'); await pg.wait_for_timeout(50)
        chk('domyślny adres workera', await pg.input_value('#pfurl')==W)
        await pg.fill('#pfurl','http://zly'); await pg.click('[data-a=pfconn]'); await pg.wait_for_timeout(50)
        t = await pg.inner_text('.sgbody >> nth=-1')
        chk('błędy adresu i daty', 'https://' in t and 'Wybierz datę' in t)
        await pg.screenshot(path=SH+'settings-err.png', full_page=False)
        await pg.fill('#pfurl', W)
        await pg.click('[data-a=pfsince]'); await pg.wait_for_timeout(50)
        since = add(-10)
        if since[:7] != T[:7]: await pg.click('[data-a=dpnav][data-d="-1"]')
        await pg.click('[data-a=dppick][data-k="%s"]'%since); await pg.wait_for_timeout(50)
        await pg.click('[data-a=pfconn]'); await pg.wait_for_timeout(1500)
        st = await pg.evaluate("Polar.state()")
        chk('połączono, since', st['on'] and st['since']==since and st['url']==W)
        chk('adres wrócił do ustawień', (await pg.evaluate("location.hash"))=='#/settings')
        msg = await pg.inner_text('.pfmsg')
        print('   ', msg)
        chk('komunikat po połączeniu', 'Połączono z Polar Flow. Pobrano 5 treningów' in msg)
        await pg.screenshot(path=SH+'settings-on.png')
        ws = await pg.evaluate("Train.list()")
        chk('5 treningów z Polar', len([w for w in ws if w.get('src')=='polar'])==5)
        run = [w for w in ws if w.get('pid')=='p4'][0]
        chk('Bieganie: nazwa, km, min, pol', run['name']=='Bieganie' and run['ex'][0]['km']==8.2 and run['ex'][0]['min']==47 and run['pol']=={'kcal':498,'hrAvg':148,'hrMax':171,'load':96})
        chk('nazwa z Polar zachowana', [w for w in ws if w.get('pid')=='p5'][0]['name']=='Joga poranna')
        chk('starszy niż since pominięty', not [w for w in ws if w.get('pid')=='p0'])
        sp = await pg.evaluate("TrainRec.list().find(a=>a.name==='Spacer').done")
        exp = {add(-4):add(-4), add(-2):add(-2)}   # od v53: trening odhacza tylko termin ze swojego dnia (bez zaległych)
        chk('Spacer: termin dnia treningu – 45 i 65 min tak, 20 min nie (%s)'%sp, sp==exp)
        jg = await pg.evaluate("TrainRec.list().find(a=>a.name==='Joga').done")
        chk('Joga bez czasu → termin z dnia treningu', jg=={add(-1):add(-1)})
        rw = await pg.evaluate("TrainRec.list().find(a=>a.name==='Rower').done")
        chk('Rower bez sportu – nic', rw=={})
        chk('odhaczenie w komunikacie', 'Odhaczono 3 terminy' in msg)
        # ---- Historia: plakietka, wyszukiwanie, filtr
        await pg.goto(U+'#/train/history'); await pg.wait_for_timeout(100)
        chk('ikona Polar w kartach', await pg.locator('.tcard .tpolb').count()==5)
        chk('km w szczegółach', '47 min · 8,2 km' in await pg.inner_text('main'))
        await pg.fill('#th-q','JÓGA'.lower().replace('ó','o')); await pg.wait_for_timeout(30)
        chk('szukaj „joga” bez polskich znaków', await pg.locator('.tcard').count()==1 and await pg.evaluate("document.activeElement.id")=='th-q')
        await pg.fill('#th-q','nic takiego'); chk('brak wyników', 'Brak treningów dla wybranych kryteriów.' in await pg.inner_text('main'))
        await pg.fill('#th-q','')
        # ---- Edycja treningu z Polar: km i zachowanie src/pid/pol (znaczniki z v36 zastąpione kategoriami w v38 – test38)
        rid = run['id']
        await pg.goto(U+'#/train/edit/%d'%rid); await pg.wait_for_timeout(100)
        chk('km w polu', await pg.input_value('#ex-0-km')=='8,2')
        await pg.fill('#ex-0-km','1000'); await pg.click('#trsave'); await pg.wait_for_timeout(30)
        chk('błąd dystansu', await pg.locator('[data-err=k0]:not([hidden])').count()==1)
        await pg.fill('#ex-0-km','10,4'); await pg.wait_for_timeout(30)
        chk('błąd znika na żywo', await pg.locator('[data-err=k0]:not([hidden])').count()==0)
        await pg.fill('#t-name','Bieg nad rzeką'); await pg.click('#trsave'); await pg.wait_for_timeout(100)
        w = await pg.evaluate("Train.get(%d)"%rid)
        chk('zapis: km, nazwa, src/pid/pol zachowane', w['ex'][0]['km']==10.4 and w['src']=='polar' and w['pid']=='p4' and w['pol']['kcal']==498 and w['name']=='Bieg nad rzeką')
        # ---- Trening z dnia
        await pg.goto(U+'#/train/day/%d'%rid); await pg.wait_for_timeout(80)
        t = await pg.inner_text('main')
        chk('Trening z dnia: karta Polar, dystans', 'Dane z Polar Flow (tylko do odczytu)' in t and '148 / 171 bpm' in t and 'Dystans' in t and '10,4 km' in t)
        await pg.screenshot(path=SH+'day.png', full_page=True)
        # ---- usunięcie treningu z Polar – nie wraca; zmiany nie są nadpisywane
        await pg.evaluate("Train.remove(Train.list().find(w=>w.pid==='p1').id)")
        tr('p6', add(0), '2', 31)
        await pg.goto(U+'#/settings'); await pg.wait_for_timeout(80); await stab(pg,'int')
        if await pg.locator('[data-a=pfsync]').count()==0: await pg.click('[data-a=pftog]')
        await pg.click('[data-a=pfsync]'); await pg.wait_for_timeout(800)
        msg = await pg.inner_text('.pfmsg'); print('   ', msg)
        ws = await pg.evaluate("Train.list()")
        chk('p1 nie wraca, p6 nowy', not [w for w in ws if w.get('pid')=='p1'] and [w for w in ws if w.get('pid')=='p6'])
        chk('zmiany nie nadpisane', [w for w in ws if w.get('pid')=='p4'][0]['name']=='Bieg nad rzeką')
        chk('Spacer: p6 31 min → termin dzisiejszy', (await pg.evaluate("TrainRec.list().find(a=>a.name==='Spacer').done")).get(add(0))==add(0))
        chk('komunikat sync', 'Nowe treningi: 1' in msg)
        # zakres przy kolejnej synchronizacji: od ostatniej − 30 dni
        lst = [c for c in CALLS if c[1]=='/data/training-sessions/list']
        chk('kolejna sync: od since (po 30 dniach wstecz od dziś)', parse_qs(lst[-1][2])['from'][0]==max(since, add(-30))+'T00:00:00')
        # ---- wygasły token → odświeżenie
        await pg.evaluate("(()=>{const t=JSON.parse(localStorage.getItem('mylife.polar.tok'));t.exp=Date.now()-1;localStorage.setItem('mylife.polar.tok',JSON.stringify(t));})()")
        r0=ST['refresh']; await pg.click('[data-a=pfsync]'); await pg.wait_for_timeout(600)
        chk('odświeżenie tokenu przez workera', ST['refresh']==r0+1 and 'Brak nowych treningów' in await pg.inner_text('.pfmsg'))
        ST['expire']=True; r0=ST['refresh']; await pg.click('[data-a=pfsync]'); await pg.wait_for_timeout(600)
        chk('401 → odświeżenie i ponowienie', ST['refresh']==r0+1)
        # odświeżenie odrzucone → przejście do logowania i powrót z synchronizacją
        ST['fail_refresh']=True; ST['expire']=True
        n0=len([c for c in CALLS if c[1]=='/auth/start'])
        await pg.click('[data-a=pfsync]'); await pg.wait_for_timeout(1500)
        ST['fail_refresh']=False
        chk('ponowne logowanie i sync', len([c for c in CALLS if c[1]=='/auth/start'])==n0+1 and 'Synchronizacja zakończona' in await pg.inner_text('.pfmsg'))
        # ---- auto przy otwarciu: tylko gdy minęło 15 min
        n0=len(CALLS); await pg.reload(); await pg.wait_for_timeout(3000)
        chk('brak auto-sync przed 15 min', len(CALLS)==n0)
        await pg.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('mylife.polar.v1'));s.at=0;localStorage.setItem('mylife.polar.v1',JSON.stringify(s));})()")
        tr('p7', add(0), '3', 40)
        await pg.reload(); await pg.wait_for_timeout(3500)
        chk('auto-sync po otwarciu', await pg.evaluate("!!Train.list().find(w=>w.pid==='p7')"))
        # ---- rozłączenie
        await pg.goto(U+'#/settings'); await pg.wait_for_timeout(80); await stab(pg,'int')
        if await pg.locator('[data-a=pfask]').count()==0: await pg.click('[data-a=pftog]')
        await pg.click('[data-a=pfask]'); await pg.click('[data-a=pfdisc]'); await pg.wait_for_timeout(50)
        chk('rozłączono, treningi zostają', not (await pg.evaluate("Polar.state().on")) and await pg.evaluate("Train.list().filter(w=>w.src==='polar').length")==6 and await pg.evaluate("localStorage.getItem('mylife.polar.tok')") is None)
        # ---- błąd logowania (polar_error)
        await pg.evaluate("localStorage.setItem('mylife.polar.pend', JSON.stringify({nonce:'x',back:'#/settings',kind:'connect'}))")
        await pg.goto(U+'#polar_nonce=x&polar_error=access_denied'); await pg.reload(); await pg.wait_for_timeout(200)
        chk('błąd logowania – komunikat', 'access_denied' in await pg.inner_text('.pfmsg') and (await pg.evaluate("location.hash"))=='#/settings')
        # ---- kopia modułu Trening: tags i pol.seen
        ex = await pg.evaluate("Train.exportData()")
        chk('kopia: pol.seen (usunięty trening nie wróci po wczytaniu kopii)', 'p1' in ex['pol']['seen'])
        await pg.goto(U+'#/train/recur'); await pg.click('[data-a=tcedit] >> nth=0'); await pg.wait_for_timeout(50)
        await pg.screenshot(path=SH+'recur-dlg.png', full_page=True)
        chk('bez błędów JS', not errs); print(errs)
        await b.close()
    srv.terminate(); print('WYNIK: %d OK, %d FAIL'%tuple(ok))
asyncio.run(main())
