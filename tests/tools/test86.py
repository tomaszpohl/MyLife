# v75 (Finanse · Planer wydatków, Z1; claude/spec/finanse.md, punkt 9). Komunikat o złej kwocie to dymek poza układem:
#   nic się nie przesuwa (pole, przełącznik, strzałki, lista), dotknięcie zaraz po błędzie działa, dymek znika (pisanie, dotyk, 5 s).
#   Krótka lista, filtr i długa przewijana lista. Dane zmyślone; test nie zależy od dnia tygodnia ani od daty.
from paths import ROOT, wait_port
import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9015','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9015)
U='http://localhost:9015/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for mode in ('mysz','dotyk'):
            touch = mode=='dotyk'
            c=await b.new_context(viewport={'width':390,'height':844}, has_touch=touch, is_mobile=touch, service_workers='block')
            pg=await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
            ev=pg.evaluate; w=lambda ms=150: pg.wait_for_timeout(ms)
            T=lambda n: f'[{mode}] {n}'
            async def act(sel):
                l=pg.locator(sel).first; await (l.tap() if touch else l.click()); await w()
            await pg.goto(U); await ev("localStorage.clear()"); await pg.reload(); await w(250)
            await pg.goto(U+'#/fin/plan'); await w(300)
            ids=await ev("[...document.querySelectorAll('[data-in=fin-plan]')].map(i=>i.dataset.cat)")
            P=lambda i: f'[data-in=fin-plan][data-cat="{ids[i]}"]'
            top=lambda sel: ev("(s)=>document.querySelector(s).getBoundingClientRect().top", sel)
            pos=lambda: ev("""()=>['[data-a=fpscope][data-v=year]','[data-a=fpprev]','.fpsearch','.fplist'].map(s=>document.querySelector(s).getBoundingClientRect().top)""")
            bubble=lambda: pg.locator('.fpmsg').count()

            async def blad(i, label):
                await act(P(i)); await pg.fill(P(i),'12,345'); await w(60)
                before=await pos(); y=await top(P(i))
                await act('[data-a=fpscope][data-v=year]')    # dotknięcie zaraz po błędzie: blur zatwierdza pole, potem klik
                return before, y
            # 1. krótka lista: błąd, potem dotknięcie przełącznika „Rok”
            before=await pos(); await act(P(0)); await pg.fill(P(0),'12,345'); await w(60)
            await pg.locator(P(1)).focus(); await w(150)   # zatwierdzenie pola wywołuje komunikat
            chk(T('dymek pojawia się po złej kwocie'), await bubble()==1 and 'Plan kategorii „' in await pg.inner_text('.fpmsg'))
            chk(T('dymek nie zajmuje miejsca: przełącznik, strzałki, szukanie i lista stoją'), all(abs(a-b2)<=1 for a,b2 in zip(before, await pos())), (before, await pos()))
            chk(T('dymek jest nad układem i nie łapie dotyku'), await ev("getComputedStyle(document.querySelector('.fpmsg')).position")=='absolute' and await ev("getComputedStyle(document.querySelector('.fpmsg')).pointerEvents")=='none')
            await act('[data-a=fpscope][data-v=year]')
            chk(T('dotknięcie „Rok” zaraz po błędzie działa za pierwszym razem'), await ev("document.querySelector('[data-a=fpscope][data-v=year]').classList.contains('on')||document.querySelector('[data-a=fpscope][data-v=year]').getAttribute('aria-pressed')==='true'"))
            chk(T('dymek znika po dotknięciu'), await bubble()==0)
            await act('[data-a=fpscope][data-v=month]')

            # 2. dymek znika przy pisaniu
            await act(P(0)); await pg.fill(P(0),'12,345'); await pg.locator(P(1)).focus(); await w(150)
            chk(T('dymek jest ponownie'), await bubble()==1)
            await pg.keyboard.type('5'); await w(80)
            chk(T('dymek znika przy pisaniu'), await bubble()==0)

            # 3. po 5 s
            await act(P(0)); await pg.fill(P(0),'12,345'); await pg.locator(P(1)).focus(); await w(150)
            await w(5300)
            chk(T('dymek znika po 5 s'), await bubble()==0)

            # 4. filtr
            await ev("document.querySelector('[data-in=fin-planq]').focus()")
            await pg.fill('[data-in=fin-planq]', 'a'); await w(150)
            vis=await ev("[...document.querySelectorAll('.fprow:not([hidden]) [data-in=fin-plan]')].map(i=>i.dataset.cat)")
            if vis:
                sel=f'[data-in=fin-plan][data-cat="{vis[0]}"]'
                await act(sel); await pg.fill(sel,'12,345'); await w(60)
                bf=await pos(); await ev("document.querySelector('.fpsearch input').focus()"); await w(150)
                chk(T('filtr: dymek jest, nic się nie przesuwa'), await bubble()==1 and all(abs(a-b2)<=1 for a,b2 in zip(bf, await pos())), (bf, await pos()))
            await pg.fill('[data-in=fin-planq]', ''); await w(100)

            # 5. przewinięta lista: dymek przy wierszu, w widocznym obszarze
            await ev("document.querySelector('.dscroll').scrollTop=100000"); await w(150)
            n=len(ids); last=P(n-2) if n>2 else P(n-1)
            await act(last); await pg.fill(last,'12,345'); await w(60)
            y=await top(last); await ev("document.querySelector('.fpsearch input').scrollIntoView({block:'nearest'})")
            await ev("document.querySelector('.dscroll').scrollTop=100000"); await w(100)
            y=await top(last); await pg.locator(last).blur(); await w(150)
            chk(T('przewinięta lista: pole nie zmienia miejsca po błędzie'), abs(await top(last)-y)<=1, (y, await top(last)))
            r=await ev("""()=>{const m=document.querySelector('.fpmsg'); if(!m) return null; const a=m.getBoundingClientRect(), h=document.querySelector('.dscroll').getBoundingClientRect(); return [a.top>=h.top-1, a.bottom<=h.bottom+1];}""")
            chk(T('przewinięta lista: dymek mieści się w widocznej części (pod albo nad wierszem)'), r==[True,True], r)

            # 6. kopiowanie planu: dymek pod przełącznikiem, układ bez zmian
            await ev("(c)=>{const d=new Date(); d.setDate(1); d.setMonth(d.getMonth()-1); const k=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0'); Fin.planSet(k,c,40);}", ids[0])
            await pg.reload(); await w(350)
            bf=await pos(); await act('[data-a=fpcopy]'); await w(150)
            if await pg.locator('[data-a=fpcopyok]').count(): await act('[data-a=fpcopyok]')
            chk(T('kopiowanie: dymek „Skopiowano plan”'), await bubble()==1 and 'Skopiowano plan' in await pg.inner_text('.fpmsg'))
            chk(T('kopiowanie: dymek nie przesuwa układu'), abs((await pos())[3]-bf[3])<=1, (bf, await pos()))
            chk(T('brak błędów JS'), not errs, errs)
            await c.close()
        await b.close()
try: asyncio.run(main())
except Exception:
    import traceback; traceback.print_exc(); chk('test przerwany wyjątkiem', False)
finally: srv.terminate()
print('WYNIK', ok); sys.exit(1 if ok[1] else 0)
