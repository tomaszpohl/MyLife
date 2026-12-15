# v57: nowe i zmienione ekrany w małych rozmiarach (ekran główny przewija się pionowo – sprawdzana szerokość)
from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8965','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8965)
U='http://localhost:8965/'; bad=[]
CHK="""()=>{ const W=innerWidth,H=innerHeight, r=[]; if(document.documentElement.scrollHeight>H+1||document.documentElement.scrollWidth>W+1) r.push('doc scroll');
  document.querySelectorAll('.footbar button, .topbar, .navbar, .nbsheet').forEach(e=>{const b=e.getBoundingClientRect(); if(b.width&&(b.bottom>H+1||b.right>W+1||b.left<-1)) r.push('out:'+e.className);});
  document.querySelectorAll('.dscroll *, .home *, .overlay *, .modal *').forEach(e=>{ if(e.closest('.scbar')) return; const b=e.getBoundingClientRect(); if(b.width&&b.right>W+1) r.push('wide:'+e.className+':'+(e.textContent||'').slice(0,20));}); return [...new Set(r)].slice(0,5); }"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for (w,h) in [(412,915),(360,780),(320,640),(317,617)]:
            pg=await b.new_page(viewport={'width':w,'height':h}, is_mobile=True, has_touch=True)
            await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(150)
            await pg.evaluate("""()=>{ const T=Core.todayKey(); Fin.addItem('a','Konto osobiste z bardzo długą nazwą',8400.5); Fin.addItem('a','Oszczędności',32000);
               Fin.addExpenses([{date:T,desc:'Zakupy',amt:97.4,cat:'food'}]); Fin.planSet(T.slice(0,7),'food',1200);
               SearchUI.FUNCS.slice(0,10).forEach(f=>Shortcuts.add(SearchUI.keyOf(f))); Settle.addDebt('recv','Ania',420,'kino',T,''); }""")
            for name,steps in [('home',["location.hash='#/'"]),('search',["location.hash='#/search'"]),('srshort',["App.actions.srtab({dataset:{v:'short'}})"]),('shortcuts',["location.hash='#/shortcuts'"]),
                               ('catalog',["App.actions.scaddopen({getAttribute:()=>null})"]),('fin',["location.hash='#/fin'"]),('more',["App.actions.nbmore({dataset:{m:'fin'}})"]),
                               ('plan',["location.hash='#/fin/plan'"]),('add',["location.hash='#/fin/exp'","App.actions.faddopen({dataset:{from:'exp'}})"]),
                               ('addover',["document.getElementById('famt').value='99999';document.getElementById('famt').dispatchEvent(new Event('input',{bubbles:true}));document.getElementById('pf-fadd').click();document.querySelectorAll('[data-pfopt=fadd]')[1].click()"]),
                               ('diet',["location.hash='#/diet/weight'","App.actions.nbmore({dataset:{m:'diet'}})"]),('settings',["location.hash='#/settings'"]),('goalnew',["location.hash='#/goals/edit/new'"]),('habitnew',["location.hash='#/habits/edit/new'"])]:
                for s in steps: await pg.evaluate("()=>{"+s+"}"); await pg.wait_for_timeout(120)
                await pg.wait_for_timeout(150)
                r=await pg.evaluate(CHK)
                if r: bad.append((w,h,name,r))
                if w==317: await pg.screenshot(path=shots('57')+'s317_'+name+'.png')
            await pg.close()
        await b.close()
asyncio.run(main()); srv.kill(); print('PROBLEMY', bad)
