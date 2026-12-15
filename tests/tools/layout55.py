# v55: nowe ekrany w małych rozmiarach – bez przewijania dokumentu i poziomego, stopki w oknie
from paths import ROOT, wait_port
import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8958','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8958)
U='http://localhost:8958/'; bad=[]
CHK="""()=>{ const W=innerWidth,H=innerHeight, r=[]; if(document.documentElement.scrollHeight>H+1||document.documentElement.scrollWidth>W+1) r.push('doc scroll');
  document.querySelectorAll('.footbar button, .topbar, .navbar').forEach(e=>{const b=e.getBoundingClientRect(); if(b.width&&(b.bottom>H+1||b.right>W+1||b.left<-1)) r.push('out:'+e.className);});
  document.querySelectorAll('.dscroll *').forEach(e=>{const b=e.getBoundingClientRect(); if(b.width&&b.right>W+1) r.push('wide:'+e.className+':'+(e.textContent||'').slice(0,20));}); return [...new Set(r)].slice(0,5); }"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for (w,h) in [(412,915),(360,780),(320,640),(317,617)]:
            pg=await b.new_page(viewport={'width':w,'height':h}, is_mobile=True, has_touch=True)
            await pg.goto(U); await pg.evaluate("localStorage.clear(); localStorage.setItem('mylife.diet.off.v1','{\"on\":true}')"); await pg.reload(); await pg.wait_for_timeout(150)
            await pg.evaluate("Diet.prodUpsert({name:'Baton zbożowy z bardzo długą nazwą producenta i smakiem',ean:'5901234123457',kcal100:395,unit:'g',pieceG:24})")
            for name,steps in [('products',["location.hash='#/diet/products'"]),('form',["App.actions.padd()"]),('scan',["App.actions.pfclose(); App.actions.pscan()"]),
                               ('journal',["DietScan.close(); location.hash='#/diet/journal'"]),('sheet',["App.actions.jpopen()"]),('qty',["App.actions.jppick({dataset:{id:Diet.prodList()[0].id}})"]),('settings',["location.hash='#/settings'"])]:
                for s in steps: await pg.evaluate("()=>{"+s+"}")
                await pg.wait_for_timeout(200)
                r=await pg.evaluate(CHK)
                if r: bad.append((w,h,name,r))
            await pg.close()
        await b.close()
asyncio.run(main()); srv.kill(); print('PROBLEMY', bad)
