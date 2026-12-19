# v88 (Platforma 13): czcionki z aplikacji, tryb offline od pierwszego uruchomienia.
#   Pierwsze uruchomienie z service workerem: 12 plików czcionek trafia do pamięci wersji, żadne żądanie nie idzie do Google,
#   po przejściu offline i przeładowaniu czcionki IBM Plex Sans i Space Grotesk są załadowane z pamięci (także polskie znaki),
#   a stara pamięć „mylive-fonts” jest usunięta przy aktywacji. Bez zależności od daty.
from paths import ROOT, wait_port
import asyncio, subprocess, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9106','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9106)
U='http://localhost:9106/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if (x!='' and not c) else '')

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        c=await b.new_context(viewport={'width':390,'height':844})
        pg=await c.new_page(); errs=[]; reqs=[]
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('request', lambda r: reqs.append(r.url))
        ev=pg.evaluate; w=lambda ms=300: pg.wait_for_timeout(ms)
        await pg.goto(U+'#/settings'); await w(500)
        await ev("()=>caches.open('mylive-fonts').then(c=>c.put('/stary-font', new Response('x')))")   # pamięć z poprzednich wersji
        await ev("()=>navigator.serviceWorker.getRegistrations().then(rs=>Promise.all(rs.map(r=>r.unregister())))")
        await pg.reload(); await w(300)
        await ev("()=>navigator.serviceWorker.ready.then(()=>1)")
        await pg.wait_for_function("()=>navigator.serviceWorker.controller || true", timeout=10000)
        await pg.reload(); await w(1500)
        names = await ev("async ()=>{ const k=await caches.keys(); const out={}; for (const n of k) out[n]=(await (await caches.open(n)).keys()).map(r=>new URL(r.url).pathname); return out; }")
        cur=[k for k in names if k.startswith('mylife-v')]
        chk('jest pamięć bieżącej wersji', len(cur)==1, list(names))
        woff=[x for x in names.get(cur[0],[]) if x.endswith('.woff2')] if cur else []
        chk('12 plików czcionek w pamięci wersji (offline od pierwszego uruchomienia)', len(woff)==12, woff)
        chk('stara pamięć „mylive-fonts” usunięta', 'mylive-fonts' not in names, list(names))
        chk('żadne żądanie nie idzie do Google', not [r for r in reqs if 'googleapis' in r or 'gstatic' in r], [r for r in reqs if 'google' in r or 'gstatic' in r])
        await c.set_offline(True)
        await pg.reload(); await w(1500)
        st = await ev("""async ()=>{ await document.fonts.ready;
          const t='Zażółć gęślą jaźń ĄĆĘŁŃÓŚŹŻ – „test” …', out={ app: !!document.querySelector('#app main') };
          for (const [k, d] of [['p400','400 16px "IBM Plex Sans"'],['p500','500 16px "IBM Plex Sans"'],['p600','600 16px "IBM Plex Sans"'],['g500','500 16px "Space Grotesk"'],['g600','600 16px "Space Grotesk"'],['g700','700 16px "Space Grotesk"']]) {
            const r = await document.fonts.load(d, t); out[k] = r.length >= 2 && r.every(f => f.status === 'loaded') && document.fonts.check(d, t); }
          return out; }""")
        chk('offline: aplikacja się uruchamia po przeładowaniu', st['app'], st)
        chk('offline: czcionki załadowane z pamięci (kroje i grubości, w tym polskie znaki)', all(st[k] for k in ('p400','p500','p600','g500','g600','g700')), st)
        fam = await ev("()=>getComputedStyle(document.querySelector('h1')).fontFamily")
        chk('nagłówek używa Space Grotesk', 'Space Grotesk' in fam, fam)
        chk('brak błędów JS', not errs, errs)
        await c.close(); await b.close()
try: asyncio.run(main())
except Exception:
    import traceback; traceback.print_exc(); chk('test przerwany wyjątkiem', False)
finally: srv.terminate()
print('WYNIK', ok); sys.exit(1 if ok[1] else 0)
