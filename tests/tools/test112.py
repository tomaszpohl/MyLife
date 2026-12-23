# v96 (Dieta 1, 2): przycisk „Szukaj” w obu miejscach (lista produktów i arkusz w Dzienniku), pisanie nic nie wysyła, Enter wysyła i chowa klawiaturę,
#   dopisek „Dotknij „Szukaj”…”, znikanie starych wyników, przycisk przy frazie krótszej niż 3 znaki, odstęp 12 s między zapytaniami,
#   porzucone zapytanie czekające na swoją kolej nie jest wysyłane, numer wersji w zapytaniu (stary worker go pomija). Dane zmyślone.
from paths import ROOT, wait_port, stab
import asyncio, json, subprocess, sys, time
from urllib.parse import urlparse, parse_qs
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9112','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9112)
U='http://localhost:9112/'
WK='https://mylife-polar.tomekpohl.workers.dev'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')
log=[]   # (czas, fraza, v)

async def worker(route):
    u=urlparse(route.request.url); q=parse_qs(u.query)
    term=(q.get('q') or [''])[0]; log.append((time.monotonic(), term, (q.get('v') or [''])[0], u.path))
    await route.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin':'*'},
        body=json.dumps({'products':[{'ean':'5900000000059','name':'Wynik '+term,'kcal100':100,'unit':'g','pieceG':None}]}))

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        c=await b.new_context(viewport={'width':390,'height':844}, has_touch=True, is_mobile=True, service_workers='block')
        await c.route(WK+'/**', worker)
        pg=await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        ev=pg.evaluate; w=lambda ms=150: pg.wait_for_timeout(ms)
        async def tap(sel): await pg.locator(sel).first.tap(); await w()
        n=lambda sel: pg.locator(sel).count()
        txt=lambda sel='main': pg.locator(sel).first.inner_text()
        focus=lambda: ev("document.activeElement && document.activeElement.getAttribute('data-in')")
        async def wait_for(cnt, sec=20):
            end=time.monotonic()+sec
            while len(log)<cnt and time.monotonic()<end: await w(100)
        await pg.goto(U); await ev("localStorage.clear()"); await pg.reload(); await w(300)
        app=await ev("fetch('app.js').then(r=>r.text()).then(t=>t.match(/APP_VERSION = 'v(\\d+)/)[1])")

        await ev("location.hash='#/diet/products'"); await w(300)
        chk('szukanie online wyłączone: brak przycisku „Szukaj”', await n('[data-a=poffgo]')==0)
        await ev("ProdUI.offSet(true)"); await ev("location.hash='#/'"); await w(100); await ev("location.hash='#/diet/products'"); await w(300)
        chk('włączone: przycisk obok pola, przyciemniony dla pustej frazy', await n('#poffgo-btn.off')==1 and (await txt('#poffgo-btn'))=='Szukaj')
        box=await pg.locator('[data-in=diet-prod-q]').bounding_box(); bb=await pg.locator('#poffgo-btn').bounding_box()
        chk('przycisk w jednym wierszu z polem, po prawej, w granicach ekranu', abs((box['y']+box['height']/2)-(bb['y']+bb['height']/2))<3 and bb['x']>=box['x']+box['width'] and bb['x']+bb['width']<=390, (box,bb))
        chk('przycisk ma wysokość dotykową (≥ 44 px)', bb['height']>=44, bb['height'])
        await tap('[data-in=diet-prod-q]'); await pg.keyboard.type('ka'); await w(200)
        await tap('#poffgo-btn')
        chk('fraza krótsza niż 3 znaki: nic nie jest wysyłane', len(log)==0)
        await tap('[data-in=diet-prod-q]'); await pg.fill('[data-in=diet-prod-q]','kakao'); await w(1500)
        chk('samo pisanie nic nie wysyła; jest dopisek o „Szukaj”', len(log)==0 and 'Dotknij „Szukaj”, żeby wyszukać „kakao”' in await txt() and await n('#poffgo-btn.off')==0)
        await tap('[data-in=diet-prod-q]'); await pg.keyboard.press('Enter'); await w(400)
        chk('Enter: jedno zapytanie z numerem wersji, klawiatura schowana (pole bez fokusu)', len(log)==1 and log[0][1]=='kakao' and log[0][2]==app and await focus() is None, (log, app, await focus()))
        chk('wynik pokazany', 'Wynik kakao' in await txt())
        await tap('#poffgo-btn')
        chk('ponowne „Szukaj” dla tej samej frazy z wynikami: bez nowego zapytania', len(log)==1)

        await pg.fill('[data-in=diet-prod-q]','kefir'); await w(200)
        chk('zmiana frazy: stare wyniki znikają, wraca dopisek', 'Wynik kakao' not in await txt() and 'żeby wyszukać „kefir”' in await txt())
        await tap('#poffgo-btn'); await w(1500)
        chk('drugie zapytanie czeka na odstęp (po 1,5 s jeszcze nie wysłane)', len(log)==1, len(log))
        # porzucone, zanim przyszła jego kolej
        await pg.fill('[data-in=diet-prod-q]','maslanka'); await w(150); await tap('#poffgo-btn'); await wait_for(2); await w(500)
        chk('porzucona fraza „kefir” nie została wysłana; wysłana tylko ostatnia', [x[1] for x in log]==['kakao','maslanka'], [x[1] for x in log])
        gap=log[1][0]-log[0][0] if len(log)>1 else 0
        chk('odstęp między zapytaniami co najmniej 12 s', gap>=11.8, round(gap,2))
        chk('wynik ostatniej frazy', 'Wynik maslanka' in await txt())

        # arkusz w Dzienniku
        await ev("location.hash='#/diet/journal'"); await w(300)
        await tap('[data-a=djtab][data-v=day]'); await tap('[data-a=jpopen]')
        box=await pg.locator('[data-in=diet-prod-shq]').bounding_box(); bb=await pg.locator('#jpoffgo-btn').bounding_box(); sc=await pg.locator('[data-a=jpscan]').bounding_box()
        chk('arkusz: pole, „Szukaj” i skaner w jednym wierszu, bez nakładania, w granicach ekranu', box['x']+box['width']<=bb['x']+0.5 and bb['x']+bb['width']<=sc['x']+0.5 and sc['x']+sc['width']<=390 and box['width']>=120, (box,bb,sc))
        k=len(log)
        await tap('[data-in=diet-prod-shq]'); await pg.keyboard.type('serek'); await w(1500)
        chk('arkusz: pisanie nic nie wysyła', len(log)==k and 'żeby wyszukać „serek”' in await txt('.psheet'))
        await tap('[data-in=diet-prod-shq]'); await pg.keyboard.press('Enter'); await wait_for(k+1); await w(500)
        chk('arkusz: Enter wysyła zapytanie i chowa klawiaturę', len(log)==k+1 and log[-1][1]=='serek' and log[-1][2]==app and await focus() is None, [x[1] for x in log])
        chk('arkusz: wynik pokazany', 'Wynik serek' in await txt('.psheet'))
        chk('bez błędów JS', not errs, errs)
        await b.close()
try:
    asyncio.run(main())
finally:
    srv.kill()
print('WYNIK', ok)
sys.exit(1 if ok[1] else 0)
