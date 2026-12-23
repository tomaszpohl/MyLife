# v97 (Dieta 1, Dieta 2; claude/spec/dieta.md, punkty 5 i 6): kafel „Dieta” na ekranie głównym z obowiązującym jadłospisem
#   (nic nie zjedzone, odhaczony posiłek, produkt, zamiennik) i odstęp w wierszu Open Food Facts w Ustawieniach.
#   Dotąd nietestowane akcje Diety: dcal, dcalnav, dexport. Dane zmyślone; test nie zależy od dnia tygodnia ani od daty.
from paths import ROOT, wait_port, stab
import asyncio, subprocess, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8995','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8995)
U='http://localhost:8995/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if (x!='' and not c) else '')

# Jadłospis: 2 dni, po 2 posiłki; dzień 1: 379 + 621 = 1000 kcal, zamiennik obiadu 500 kcal
MENU = """()=>{ const D=(id,name,kcal,slots)=>({id,name,kcal,slots,portion:'',ings:[],steps:[]});
  const meals=[{slot:'Śniadanie',kcal:379,dish:'a'},{slot:'Obiad',kcal:621,dish:'b'}];
  const o={version:1,menus:[{id:'m1',name:'Zmyślony',src:'x.pdf',kcalTarget:1000,slots:['Śniadanie','Obiad'],
    days:[{n:1,meals},{n:2,meals}],dishes:{a:D('a','Owsianka',379,['Śniadanie']),b:D('b','Kasza',621,['Obiad']),c:D('c','Zupa',500,['Obiad'])},importedAt:'2026-01-01',startDay:1}],
    acts:[{menu:'m1',from:Core.addDays(Core.todayKey(),-1)}],overrides:{},journal:{},weights:{}};
  localStorage.setItem('mylife.diet.v1', JSON.stringify(o)); }"""

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        c=await b.new_context(viewport={'width':390,'height':844}, service_workers='block', accept_downloads=True)
        pg=await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        ev=pg.evaluate; w=lambda ms=150: pg.wait_for_timeout(ms); n=lambda s: pg.locator(s).count()
        async def go(h): await pg.goto('about:blank'); await pg.goto(U+h); await w(250)
        async def tile(): await go('#/'); return ((await pg.inner_text('.module.diet .v')).strip(), (await pg.inner_text('.module.diet .l')).strip())
        await go('#/'); await ev('localStorage.clear()')
        t=await tile(); chk('bez jadłospisu: „—” i „brak jadłospisu na dziś”', t==('—','brak jadłospisu na dziś'), t)

        # ================= Dieta 1: kafel z jadłospisem =================
        await ev(MENU)
        t=await tile(); chk('jadłospis, nic nie zjedzone: „0 kcal · zjedzone z 1000”', t==('0 kcal','zjedzone z 1000'), t)
        await ev("Diet.markMeal(Core.todayKey(),'Śniadanie','eaten')")
        t=await tile(); chk('po odhaczeniu śniadania: „379 kcal · zjedzone z 1000”', t==('379 kcal','zjedzone z 1000'), t)
        await ev("Diet.markMeal(Core.todayKey(),'Obiad','skipped')")
        t=await tile(); chk('pominięty posiłek nie zmienia zjedzonych ani planu', t==('379 kcal','zjedzone z 1000'), t)
        await ev("Diet.setOverride(Core.todayKey(),'Obiad','c')")
        t=await tile(); chk('zamiennik zmienia plan dnia: „zjedzone z 879”', t==('379 kcal','zjedzone z 879'), t)

        # ================= Akcje: dcal, dcalnav, dexport =================
        await go('#/diet/journal'); await pg.click('[data-a=djtab][data-v=stats]'); await w()
        await pg.click('[data-a=djfrom]'); await w()
        m0=await pg.inner_text('.dcal .navrow')
        await pg.click('[data-a=dcalnav][data-d="-1"]'); await w()
        m1=await pg.inner_text('.dcal .navrow')
        chk('dcalnav: poprzedni miesiąc', m1!=m0, (m0,m1))
        k=await pg.get_attribute('[data-a=dcal]:not([disabled]) >> nth=0','data-k')
        await pg.click(f'[data-a=dcal][data-k="{k}"]'); await w()
        chk('dcal: wybór dnia zamyka kalendarz i ustawia „Od dnia”', await n('.dcal')==0 and await ev("k=>document.querySelector('[data-a=djfrom]').innerText.includes(Core.dmy(k))", k), k)
        await go('#/settings'); await stab(pg,'dat')
        if await n('[data-a=dexport]')==0: await pg.click('[data-a=dsetgroup] >> nth=-1'); await w()
        async with pg.expect_download() as dl: await pg.click('[data-a=dexport]')
        f=(await dl.value).suggested_filename
        chk('dexport: plik dziennika .xlsx', f.startswith('dieta-dziennik-') and f.endswith('.xlsx'), f)

        # ================= Dieta 2: odstęp w wierszu Open Food Facts =================
        for vw in (390,360):
            await pg.set_viewport_size({'width':vw,'height':844}); await go('#/settings'); await stab(pg,'int')
            for st in ('wyłączone','włączone'):
                g=await ev("()=>{const b=document.querySelector('[data-a=poffsw]').getBoundingClientRect(), s=document.querySelector('[data-a=poffsw] > span').getBoundingClientRect(); return [s.top-b.top, b.bottom-s.bottom]}")
                chk(f'Open Food Facts {vw} px, {st}: co najmniej 9 px od ramki', min(g)>=9, g)
                await pg.click('[data-a=poffsw]'); await w()
        chk('bez błędów JS', not errs, errs[:3])
        await b.close()
    print('WYNIK', ok)
try: asyncio.run(main())
finally: srv.kill()
sys.exit(1 if ok[1] else 0)
