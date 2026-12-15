# v56: ekrany modułu Cele w małych rozmiarach
from paths import ROOT, wait_port
import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8963','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8963)
U='http://localhost:8963/'; bad=[]
CHK="""()=>{ const W=innerWidth,H=innerHeight, r=[]; if(document.documentElement.scrollHeight>H+1||document.documentElement.scrollWidth>W+1) r.push('doc scroll');
  document.querySelectorAll('.footbar button, .topbar, .navbar').forEach(e=>{const b=e.getBoundingClientRect(); if(b.width&&(b.bottom>H+1||b.right>W+1||b.left<-1)) r.push('out:'+e.className);});
  document.querySelectorAll('.dscroll *').forEach(e=>{const b=e.getBoundingClientRect(); if(b.width&&b.right>W+1) r.push('wide:'+e.className+':'+(e.textContent||'').slice(0,20));}); return [...new Set(r)].slice(0,5); }"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for (w,h) in [(412,915),(360,780),(320,640),(317,617)]:
            pg=await b.new_page(viewport={'width':w,'height':h}, is_mobile=True, has_touch=True)
            await pg.goto(U); await pg.evaluate("localStorage.clear(); localStorage.setItem('mylife.diet.off.v1','{\"on\":true}')"); await pg.reload(); await pg.wait_for_timeout(150)
            await pg.evaluate("""()=>{ const g=Goals.upsert({name:'Poduszka bezpieczeństwa na sześć miesięcy wydatków domowych',why:'Spokój',area:'Finanse',due:Core.addDays(Core.todayKey(),200)}).goal;
               Goals.msSave(g.id,{name:'Kamień z bardzo długą nazwą do sprawdzenia zawijania',due:Core.todayKey(),meter:null,steps:[{name:'Krok pierwszy'},{name:'Krok drugi'}]});
               Goals.msSave(g.id,{name:'Liczbowy',meter:{type:'number',from:0,to:10,cur:3,unit:'szt.'},steps:[]}); window._gid=g.id; }""")
            for name,steps in [('list',["location.hash='#/goals'"]),('detail',["location.hash='#/goals/g/'+window._gid"]),('sheet',["App.actions.gmsnew()"]),('sheetlink',["App.actions.gmtype({dataset:{v:'link'}})"]),
                               ('form',["location.hash='#/goals/edit/new'"]),('progress',["location.hash='#/goals/progress'"]),('day',["location.hash='#/plan/day'"]),('today',["location.hash='#/today'"]),('home',["location.hash='#/'"]),('notif',["location.hash='#/notif'"])]:
                for s in steps: await pg.evaluate("()=>{"+s+"}")
                await pg.wait_for_timeout(200)
                r=await pg.evaluate(CHK)
                if r: bad.append((w,h,name,r))
            await pg.close()
        await b.close()
asyncio.run(main()); srv.kill(); print('PROBLEMY', bad)
