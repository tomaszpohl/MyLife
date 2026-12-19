# v87 (claude/prompt-wdrozenie.md, „Pokrycie testami”). Akcje data-a Planera, których wcześniej nie sprawdzał żaden test:
#   pick (dzień na pasku), mshift (miesiąc), actopen (aktywność), subed / subedno / subedok (edycja podzadania w widoku Dzień),
#   dclose (zamknięcie okna usuwania cyklu), saddclose (zamknięcie okna dodawania podzadania), int / wd (Własne powtarzanie).
#   Dane zmyślone; test nie zależy od dnia tygodnia ani od daty (dzień = dzisiejszy, reszta względem niego).
from paths import ROOT, wait_port
import asyncio, subprocess, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9103','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9103)
U='http://localhost:9103/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if (x!='' and not c) else '')

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        ctx=await b.new_context(viewport={'width':390,'height':844}, service_workers='block', locale='pl-PL')
        pg=await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        ev=pg.evaluate; w=lambda ms=200: pg.wait_for_timeout(ms)
        async def fresh():
            await pg.goto(U); await ev("localStorage.clear()"); await pg.reload(); await w(300)
        async def day(): await pg.goto(U+'#/plan/day'); await w(300); await ev("()=>{ App.S.sel=Core.todayKey(); App.render(); }"); await w(200)

        # ---------- pick, actopen, subed* ----------
        await fresh()
        ids=await ev("""()=>{ const T=Core.todayKey();
          TrainRec.upsert({id:0,name:'Spacer',dur:'30',start:T,rep:{type:'daily'}});
          const t=Core.blankTask(T); t.title='Zadanie'; t.subs=[{id:'s1',title:'jeden'},{id:'s2',title:'dwa'}]; return {t:Core.upsert(t).id}; }""")
        await day()
        k=await ev("()=>{ const e=[...document.querySelectorAll('[data-a=pick]')].find(x=>x.dataset.k!==App.S.sel); return e?e.dataset.k:''; }")
        await pg.click(f'[data-a=pick][data-k="{k}"]'); await w()
        chk('pick: dzień z paska zostaje wybrany', k!='' and await ev("App.S.sel")==k, k)
        await day()
        await pg.click('[data-a=actopen]'); await w(300)
        chk('actopen: dotknięcie aktywności otwiera jej edycję w Treningu', '#/train/recur/' in pg.url, pg.url)
        await day(); await pg.click(f'.row-wrap[data-id="{ids["t"]}"] [data-a=subtog]'); await w()
        await pg.click('[data-a=subed][data-sid=s1]'); await w()
        await pg.fill('#subedit','zmieniony'); await pg.click('[data-a=subedno]'); await w()
        chk('subedno: anulowanie nie zmienia nazwy i zamyka edycję', await ev("(i)=>Core.get(i).subs[0].title", ids['t'])=='jeden' and await pg.locator('#subedit').count()==0)
        await pg.click('[data-a=subed][data-sid=s1]'); await w()
        await pg.fill('#subedit','zmieniony')
        await pg.click('[data-a=subedok]'); await w()
        chk('subedok: „Zapisz” zmienia nazwę i zamyka edycję', await ev("(i)=>Core.get(i).subs[0].title", ids['t'])=='zmieniony' and await pg.locator('#subedit').count()==0)
        await pg.click('[data-a=subed][data-sid=s1]'); await w()
        await pg.fill('#subedit','   ')
        await pg.dispatch_event('[data-a=subedok]','click'); await w()   # przycisk jest wyłączony (aria-disabled), więc zdarzenie wprost
        chk('subedok: pusta nazwa nie zapisuje się', await ev("(i)=>Core.get(i).subs[0].title", ids['t'])=='zmieniony' and await pg.locator('#subedit').count()==1)

        # ---------- mshift ----------
        await pg.goto(U+'#/plan/month'); await w(300)
        c0=await ev("App.S.monthCursor"); await pg.click('[data-a=mshift][data-d="1"]'); await w()
        c1=await ev("App.S.monthCursor"); await pg.click('[data-a=mshift][data-d="-1"]'); await w()
        chk('mshift: strzałki zmieniają miesiąc w obie strony', c1>c0 and await ev("App.S.monthCursor")==c0, (c0,c1))

        # ---------- dclose, saddclose ----------
        await fresh()
        rid=await ev("()=>{ const T=Core.todayKey(), t=Core.blankTask(T); t.title='Cykl'; t.repeat.type='daily'; t.subs=[{id:'s1',title:'jeden'}]; return Core.upsert(t).id; }")
        await pg.goto(U+'#/task/'+rid); await w(400)
        await pg.click('[data-a=delete]'); await w()
        chk('usuwanie cyklu: okno wyboru zakresu otwarte', await pg.locator('.sheet-scrim[data-a=dclose]').count()==1 and await pg.locator('[data-a=dmode]').count()==2)
        await pg.click('.sheet-scrim[data-a=dclose]', position={'x':5,'y':5}); await w()
        chk('dclose: tło zamyka okno, zadanie zostaje', await pg.locator('[data-a=dmode]').count()==0 and await ev("(i)=>!!Core.get(i)", rid))
        await pg.fill('#subnew','nowe'); await pg.click('[data-a=fsubadd]'); await w()
        chk('dodawanie podzadania w cyklu: okno otwarte', await pg.locator('.sheet-scrim[data-a=saddclose]').count()==1)
        await pg.click('.sheet-scrim[data-a=saddclose]', position={'x':5,'y':5}); await w()
        chk('saddclose: tło zamyka okno, podzadania nie dodano, wpisany tekst zostaje', await pg.locator('[data-a=saddmode]').count()==0 and await ev("(i)=>Core.get(i).subs.length", rid)==1 and await pg.input_value('#subnew')=='nowe')

        # ---------- int, wd ----------
        await fresh(); await pg.goto(U+'#/plan/day'); await w(300); await pg.click('[data-a=new]'); await w(300)
        await pg.click('[data-a=replist]'); await pg.click('[data-a=custom]'); await w(300)
        v=lambda: pg.inner_text('.stepper .val')
        v0=int(await v()); await pg.click('[data-a=int][data-d="1"]'); await w(); v1=int(await v())
        await pg.click('[data-a=int][data-d="-1"]'); await pg.click('[data-a=int][data-d="-1"]'); await w(); v2=int(await v())
        chk('int: „+” zwiększa, „−” zmniejsza, nie poniżej 1', v1==v0+1 and v2==1, (v0,v1,v2))
        await pg.click('[data-a=unit][data-u=week]'); await w()
        before=await pg.get_attribute('[data-a=wd][data-i="3"]','aria-pressed')
        await pg.click('[data-a=wd][data-i="3"]'); await w()
        after=await pg.get_attribute('[data-a=wd][data-i="3"]','aria-pressed')
        await pg.click('[data-a=wd][data-i="3"]'); await w()
        chk('wd: dotknięcie dnia tygodnia włącza go, drugie wyłącza', before!=after and await pg.get_attribute('[data-a=wd][data-i="3"]','aria-pressed')==before, (before,after))
        chk('bez błędów JS', errs==[], errs)
        await b.close()
asyncio.run(main()); srv.kill()
print(f'{ok[0]} OK, {ok[1]} FAIL')
