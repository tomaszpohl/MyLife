from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys, os
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8984','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8984)
U='http://localhost:8984/'; SH=shots('59'); os.makedirs(SH, exist_ok=True)
ok=[0,0]
def chk(n,c): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n)
OVF="""()=>{ const W=document.documentElement.clientWidth; const bad=[...document.querySelectorAll('main *')].filter(e=>{const r=e.getBoundingClientRect(); return r.width>0 && (r.right>W+1||r.left<-1) && !e.closest('.wscroll,.tmbars,.navbar,nav,.nbar,.tcalgrid')}); return bad.slice(0,3).map(e=>e.className||e.tagName); }"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for (w,h) in [(412,915),(360,780),(320,640),(317,617)]:
            ctx=await b.new_context(viewport={'width':w,'height':h}); pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(120)
            await pg.evaluate("""()=>{ const T=Core.todayKey();
              Train.upsert({id:0,d:T,name:'Dziś',tags:[],ex:[{name:'Wyciskanie sztangi leżąc',kind:'str',bw:false,sets:[{n:3,kg:60,reps:10}]},{name:'Martwy ciąg sumo',kind:'str',bw:false,sets:[{n:3,kg:100,reps:5}]},{name:'Prostowanie ramienia z hantlą w opadzie',kind:'str',bw:false,sets:[{n:3,kg:10,reps:12}]},{name:'Nieznane ćwiczenie o bardzo długiej nazwie',kind:'str',bw:false,sets:[{n:1,kg:5,reps:5}]}]});
              Train.planUpsert({name:'Plan A',tags:[],ex:[{name:'Przysiad ze sztangą',kind:'str',bw:false,sets:[{n:3,kg:80,reps:8}]},{name:'Burpees',kind:'str',bw:true,sets:[{n:3,kg:0,reps:10}]}]}); }""")
            wid=await pg.evaluate("Train.list()[0].id"); plid=await pg.evaluate("Train.plans()[0].id")
            async def scr(name):
                bad=await pg.evaluate(OVF); chk(f'{w}: {name} bez wychodzenia poza ekran', not bad)
                if bad: print('   ', bad)
                await pg.screenshot(path=SH+f'L60-{w}-{name}.png')
            for name,url in [('hist','#/train/history'),('day',f'#/train/day/{wid}'),('plan','#/train/plan'),('edit',f'#/train/edit/{wid}'),('planedit',f'#/train/plan/{plid}')]:
                await pg.goto(U+url); await pg.wait_for_timeout(150); await scr(name)
            await pg.goto(U+f'#/train/edit/{wid}'); await pg.wait_for_timeout(120)
            await pg.click('[data-mus="0"] [data-a=trmpopen]'); await pg.wait_for_timeout(100)
            await scr('dialog')
            nm=await pg.evaluate("[...document.querySelectorAll('.tmprow .nm')].map(e=>e.getBoundingClientRect().height)")
            chk(f'{w}: nazwy partii w oknie w 1 linii', max(nm)<=24); 
            tg=await pg.evaluate("[...document.querySelectorAll('.tmprow button')].every(e=>e.getBoundingClientRect().height>=44)")
            chk(f'{w}: przyciski okna ≥44 px', tg)
            await pg.goto(U+'#/train/edit/new'); await pg.wait_for_timeout(100)
            await pg.locator('#ex-0-name').press_sequentially('Martwy ciąg sumo'); await pg.wait_for_timeout(80); await scr('editheat')
            lw=await pg.evaluate("[...document.querySelectorAll('.mheatleg .bar > span:not(.g)')].every(e=>e.scrollWidth<=e.clientWidth+1)")
            chk(f'{w}: legenda mniej/więcej w całości', lw)
            await pg.goto(U+'#/train/catalog'); await pg.wait_for_timeout(120); await scr('catalog')
            await pg.click('.xcw .xcopen'); await pg.wait_for_timeout(80); await scr('catedit')
            nm=await pg.evaluate("[...document.querySelectorAll('.xcover .tmprow .nm')].map(e=>e.getBoundingClientRect().height)")
            chk(f'{w}: katalog – nazwy partii w 1 linii', max(nm)<=24)
            await pg.click('[data-a=trxcdelask]'); await pg.wait_for_timeout(60); await scr('catdel')
            await pg.evaluate("Fin.addItem('a','Konto oszczędnościowe w banku',12500)")
            await pg.goto(U+'#/fin/exp'); await pg.wait_for_timeout(100); await pg.click('[data-a=faddopen]'); await pg.wait_for_timeout(80)
            await pg.click('#pf-fadd'); await pg.wait_for_timeout(60); await pg.locator('.pfpanel').scroll_into_view_if_needed(); await scr('payfrom')
            await pg.goto(U+'#/train/progress'); await pg.wait_for_timeout(120)
            await pg.click('[data-a=trpview][data-v=mus]'); await pg.wait_for_timeout(100)
            tb=await pg.evaluate("[...document.querySelectorAll('[data-a=trpview]')].map(e=>e.scrollWidth<=e.clientWidth+1)")
            chk(f'{w}: zakładki Postępów mieszczą się', all(tb))
            await scr('progmus')
            await pg.click('.tmrow[data-m=chest]'); await pg.wait_for_timeout(100)
            await pg.locator('.tmdet').scroll_into_view_if_needed(); await scr('progdet')
            chk(f'{w}: brak błędów JS', not errs)
            await ctx.close()
        await b.close()
asyncio.run(main()); srv.terminate()
print(f'\n{ok[0]} OK, {ok[1]} FAIL')
