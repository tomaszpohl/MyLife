# v98 (Trening 4): zapisany stary adres pośrednika zamienia się sam na nowy; inne adresy, połączenie, tokeny i dane bez zmian.
# Pośrednik to atrapa, dane zmyślone, stała data.
from paths import ROOT, wait_port, stab
import asyncio, json, subprocess, sys
from datetime import datetime
from urllib.parse import urlparse
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9118','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9118)
U='http://localhost:9118/'
OLD='https://mylife-polar.tomekpohl.workers.dev'; NEW='https://mylife-api.tomekpohl.workers.dev'
KEY='mylife.polar.v1'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')
CORS={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'Authorization, Content-Type, Accept','Access-Control-Allow-Methods':'GET, POST, OPTIONS'}
HITS=[]
async def worker(route):
    q=route.request; u=urlparse(q.url)
    if q.method=='OPTIONS': await route.fulfill(status=204, headers=CORS); return
    HITS.append((u.hostname, u.path))
    body={'products':[{'ean':'5900000000059','name':'Wafelek testowy','kcal100':520,'unit':'g','pieceG':38}]} if u.path=='/off/search' else [] if u.path.startswith('/data/') else {'ok':True}
    await route.fulfill(status=200, headers=CORS, content_type='application/json', body=json.dumps(body))

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={'width':390,'height':844}, service_workers='block')
        await ctx.route('**/*.workers.dev/**', worker); await ctx.route('https://posrednik.example.com/**', worker)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.clock.set_fixed_time(datetime(2026,12,15,12,0))
        await pg.goto(U); ev=pg.evaluate
        BASE={'on':True,'url':OLD,'since':'2026-11-01','last':'15.12.2026, 11:50','lastD':'2026-12-15','at':await ev("Date.now()"),'auto':False,'f39':1}
        TOK={'a':'A0','r':'R0','exp':await ev("Date.now()+3000000")}
        TRAIN={'version':1,'next':2,'list':[{'id':1,'d':'2026-12-10','name':'Bieganie','src':'polar','pid':'r1','pol':{'kcal':300},'tags':[],'ex':[{'name':'Bieganie','kind':'car','min':30,'iv':False,'ivs':[],'watts':None,'km':5}]}],'rec':{'next':1,'list':[]},'tags':[],'pol':{'seen':{'r1':1}}}
        DUMP="()=>Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage[k]]))"
        async def seed(st):   # aplikacja uruchomiona z podanym zapisem; None = brak zapisu
            await ev("localStorage.clear()"); await pg.reload()
            await ev("d=>{localStorage.setItem('mylife.train.v1',JSON.stringify(d.t)); localStorage.setItem('mylife.polar.tok',JSON.stringify(d.k)); localStorage.setItem('mylife.diet.off.v1','{\"on\":true}'); localStorage.setItem('mylife.notif.push',JSON.stringify({on:false,id:'telefon-testowy'}));}", {'t':TRAIN,'k':TOK})
            await pg.reload(); await pg.wait_for_timeout(150)   # moduły porządkują swoje dane przed porównaniem
            await ev("([k,s])=>{ if(s) localStorage.setItem(k,JSON.stringify(s)); else localStorage.removeItem(k); }", [KEY,st])
            a=await ev(DUMP); await pg.reload(); await pg.wait_for_timeout(200)
            return a, await ev(DUMP)
        rec=lambda d: json.loads(d[KEY]) if KEY in d else None
        rest=lambda d: {k:v for k,v in d.items() if k!=KEY}

        # ---- stary adres, połączony Polar ----
        a,z=await seed(BASE)
        chk('stary adres zamieniony na nowy w pamięci telefonu', rec(z)['url']==NEW, rec(z)['url'])
        chk('pozostałe ustawienia Polar bez zmian', {**rec(z),'url':OLD}==BASE, rec(z))
        chk('tokeny, treningi i reszta pamięci bez zmian', rest(a)==rest(z), [k for k in rest(z) if a.get(k)!=z[k]])
        chk('Polar nadal połączony', await ev("Polar.state().on") is True)
        await pg.reload(); await pg.wait_for_timeout(200)
        chk('kolejne uruchomienie nic już nie zmienia', await ev(DUMP)==z)
        await pg.goto(U+'#/settings'); await pg.wait_for_timeout(150); await stab(pg,'int'); await pg.click('[data-a=pftog]')
        t=await pg.inner_text('main')
        chk('Ustawienia pokazują nowy adres', NEW in t and OLD not in t)
        HITS.clear()
        await pg.click('[data-a=pfsync]'); await pg.wait_for_timeout(500)
        chk('Polar: synchronizacja bez ponownego logowania', any(p=='/data/training-sessions/list' for _,p in HITS) and not any(p.startswith('/auth/') for _,p in HITS), HITS)
        await ev("()=>{ Notif.disable(); }")   # bez czekania: service worker jest w teście zablokowany
        await pg.goto(U+'#/diet/products'); await pg.wait_for_timeout(150)
        await pg.fill('[data-in="diet-prod-q"]','wafelek'); await pg.click('#poffgo-btn'); await pg.wait_for_timeout(400)
        got={x.split('/')[1] for _,x in HITS}
        chk('Polar, powiadomienia i Open Food Facts idą tylko na nowy adres', {'data','push','off'}<=got and {h for h,_ in HITS}=={urlparse(NEW).hostname}, HITS)

        # ---- stary adres, Polar rozłączony (z adresu korzystają też powiadomienia i Open Food Facts) ----
        a,z=await seed({**BASE,'on':False})
        chk('Polar rozłączony: adres zamieniony, dalej rozłączony', rec(z)=={**BASE,'on':False,'url':NEW}, rec(z))

        # ---- inne adresy zostają ----
        for n,u in (('adres wpisany ręcznie','https://posrednik.example.com'),('podobny: dopisany znak w nazwie','https://mylife-polar2.tomekpohl.workers.dev'),
                    ('podobny: inne konto','https://mylife-polar.innekonto.workers.dev'),('stary adres ze ścieżką',OLD+'/test'),('stary adres po http',OLD.replace('https','http')),('nowy adres',NEW)):
            a,z=await seed({**BASE,'url':u})
            chk(n+': bez zmian', a==z and rec(z)['url']==u, rec(z)['url'])

        # ---- brak zapisu ----
        a,z=await seed(None)
        chk('brak zapisu: domyślny jest nowy adres, zapis nie powstaje', KEY not in z and await ev("Polar.state().url")==NEW and await ev("Polar.DEF_URL")==NEW)

        # ---- logowanie rozpoczęte przed aktualizacją (stary adres w zapisie logowania) ----
        await seed({**BASE,'on':False})
        await ev("u=>localStorage.setItem('mylife.polar.pend',JSON.stringify({nonce:'n1',back:'#/settings',at:Date.now(),kind:'connect',url:u,since:'2026-11-01'}))", OLD)
        await pg.goto('about:blank'); await pg.goto(U+'#polar_nonce=n1&polar_access=A1&polar_refresh=R1&polar_expires=3599'); await pg.wait_for_timeout(400)
        st=rec(await ev(DUMP))
        chk('dokończone logowanie sprzed aktualizacji: połączono, adres nowy', st['on'] and st['url']==NEW, st)
        chk('brak błędów JS', not errs, errs)
        await b.close()
    print('\nWYNIK', ok)

asyncio.run(main()); srv.terminate()
