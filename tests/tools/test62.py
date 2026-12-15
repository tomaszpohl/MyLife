# v62: NW7 – w „Edytuj zadanie” przy terminie w przyszłości nie da się odhaczyć ani odznaczyć podzadań (makieta zaakceptowana 05.12.2026, decyzja 2A). Dane zmyślone.
from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9002','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9002)
U='http://localhost:9002/'
SH=shots('62')
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

# Zadanie z terminem T+off, trzy podzadania, pierwsze już odhaczone; rec = codzienne od tego dnia.
MAKE = """([title,off,rec])=>{ const k=Core.addDays(Core.todayKey(),off); const d=Core.blankTask(k); d.title=title; if(rec) d.repeat.type='daily';
  const t=Core.upsert(d); ['Chleb','Mleko','Masło'].forEach(x=>Core.addSub(t.id,x)); Core.toggleSub(t.id,k,Core.get(t.id).subs[0].id); return t.id; }"""
# Stan zapisanych podzadań w dniu k: [odhaczone, wszystkie, całe zadanie wykonane]
STATE = "([id,k])=>{ const t=Core.get(id), c=Core.subCount(t,k); return [c.done, c.total, Core.subsFor(t,k).every(x=>x.done)||!!(t.done&&t.done[k]===true)]; }"
# Pola w oknie: [lock, aria-disabled, aria-pressed]
BOXES = "()=>[...document.querySelectorAll('.subcard .subchk')].map(b=>[b.classList.contains('lock'), b.getAttribute('aria-disabled'), b.getAttribute('aria-pressed')])"

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(250)
        T=await pg.evaluate("Core.todayKey()")
        F=await pg.evaluate("Core.addDays(Core.todayKey(),3)")
        Y=await pg.evaluate("Core.addDays(Core.todayKey(),-1)")
        wait=lambda: pg.wait_for_timeout(120)
        async def state(i,k): return await pg.evaluate(STATE,[i,k])
        async def boxes(): return await pg.evaluate(BOXES)
        async def click_all():
            for i in range(await pg.locator('.subcard .subchk').count()):
                await pg.locator('.subcard .subchk').nth(i).click(force=True); await pg.wait_for_timeout(40)
        async def view(v,k):
            await pg.goto(U+'#/plan/'+v); await wait()
            await pg.evaluate("(k)=>{ App.S.sel=k; App.S.monthCursor=k.slice(0,7); App.render(); }", k); await wait()
        async def open_from(v,i,k):
            await view(v,k)
            if v=='week' and await pg.locator(f'.wday .tog[data-k="{k}"][aria-expanded=false]').count():
                await pg.click(f'.wday .tog[data-k="{k}"]'); await wait()
            await pg.click(f'[data-a=edit][data-id="{i}"][data-k="{k}"]'); await wait()
        async def locked(name,i,k):
            x=await boxes()
            chk(name+': 3 pola zablokowane', len(x)==3 and all(c[0] and c[1]=='true' for c in x), x)
            a=await state(i,k); await click_all(); c=await state(i,k)
            chk(name+': kliknięcia nic nie zmieniają', a==c and c[:2]==[1,3] and not c[2], [a,c])
        async def unlocked(name,i,k):
            x=await boxes()
            chk(name+': bez blokady', len(x)==3 and all(not c[0] and c[1] is None for c in x), x)
            a=await state(i,k); await pg.locator('.subcard .subchk[aria-pressed=false]').first.click(); await wait(); c=await state(i,k)
            chk(name+': odhaczanie działa', c[0]==a[0]+1, [a,c])

        # ---- przyszły termin: wejście z Planu dnia, Tygodnia i Miesiąca ----
        fid=await pg.evaluate(MAKE,['Przyszłe zakupy',3,False])
        for v,n in (('day','Plan dnia'),('week','Tydzień'),('month','Miesiąc')):
            await open_from(v,fid,F)
            await locked(n,fid,F)
        lab=await pg.get_attribute('.subcard .subchk >> nth=1','aria-label')
        chk('opis dla czytnika: „zmiana możliwa od …”', 'zmiana możliwa od' in lab, lab)
        css=await pg.evaluate("""()=>{ const a=getComputedStyle(document.querySelector('.subcard .subchk[aria-pressed=false] .box')), b=getComputedStyle(document.querySelector('.subcard .subchk[aria-pressed=true] .box')); return [a.borderTopStyle, a.opacity, b.backgroundColor]; }""")
        chk('wygląd jak w NW5: przerywane i wygaszone, odhaczone szare', css==['dashed','0.55','rgb(53, 70, 91)'], css)
        await pg.locator('.subcard').scroll_into_view_if_needed(); await pg.screenshot(path=SH+'edit_future.png')

        # ---- dodawanie, kolejność i usuwanie bez zmian ----
        await pg.fill('#subnew','Jajka'); await pg.click('#subaddbtn'); await wait()
        x=await boxes()
        chk('przyszły termin: dodawanie działa, nowe pole też zablokowane', (await state(fid,F))[:2]==[1,4] and len(x)==4 and x[3][0], x)
        await pg.locator('.subcard .subgrip').nth(3).focus(); await pg.keyboard.press('ArrowUp'); await wait()
        order=await pg.evaluate("(i)=>Core.get(i).subs.map(s=>s.title)", fid)
        chk('przyszły termin: kolejność działa', order==['Chleb','Mleko','Jajka','Masło'], order)
        await pg.locator('.subcard [data-a=fsubdel]').nth(2).click(); await wait()
        chk('przyszły termin: usuwanie działa', (await state(fid,F))[:2]==[1,3])

        # ---- dziś i miniony dzień ----
        tid=await pg.evaluate(MAKE,['Dzisiejsze',0,False])
        await open_from('day',tid,T); await unlocked('dziś',tid,T)
        yid=await pg.evaluate(MAKE,['Wczorajsze',-1,False])
        await open_from('day',yid,Y); await unlocked('miniony dzień',yid,Y)

        # ---- zadanie cykliczne: decyduje dzień, z którego otwarto edycję ----
        rid=await pg.evaluate(MAKE,['Codzienne',0,True])
        await pg.evaluate("([i,k])=>Core.toggleSub(i,k,Core.get(i).subs[0].id)", [rid,F])
        for v,n in (('day','cykliczne z Planu dnia'),('week','cykliczne z Tygodnia'),('month','cykliczne z Miesiąca')):
            await open_from(v,rid,F); await locked(n+' (przyszły dzień)',rid,F)
        await open_from('day',rid,T); await unlocked('cykliczne (dziś)',rid,T)
        later=await pg.evaluate(MAKE,['Cykl od przyszłości',3,True])
        await pg.goto(U+'#/plan/day'); await wait()
        await pg.evaluate("(i)=>{ App.S.draft=null; App.S.editK=null; location.hash='#/task/'+i; }", later); await wait()
        await locked('cykl zaczynający się w przyszłości (bez wskazanego dnia)',later,F)

        # ---- 2A: data zmieniona w oknie, jeszcze niezapisana – decyduje zapisany termin ----
        mid=await pg.evaluate(MAKE,['Przeniesione na dziś',3,False])
        await open_from('day',mid,F)
        await pg.evaluate("(k)=>{ App.S.draft.date=k; App.render(); }", T); await wait()
        await locked('2A przyszłe → dziś przed zapisem',mid,F)
        await pg.click('[data-a=save]'); await wait()
        await open_from('day',mid,T)
        x=await boxes(); chk('2A po „Zapisz zmiany” pola odblokowane', len(x)==3 and not any(c[0] for c in x), x)
        nid=await pg.evaluate(MAKE,['Przenoszone w przyszłość',0,False])
        await open_from('day',nid,T)
        await pg.evaluate("(k)=>{ App.S.draft.date=k; App.render(); }", F); await wait()
        x=await boxes(); chk('2A dziś → przyszłe przed zapisem: bez blokady', len(x)==3 and not any(c[0] for c in x), x)
        a=await state(nid,T); await pg.locator('.subcard .subchk').nth(1).click(); await wait(); c=await state(nid,T)
        chk('2A dziś → przyszłe przed zapisem: odhaczenie zapisuje się pod zapisanym terminem', a[0]==1 and c[0]==2, [a,c])
        await pg.click('[data-a=save]'); await wait()
        await open_from('day',nid,F)
        x=await boxes(); chk('2A po zapisie na przyszły dzień pola zablokowane', len(x)==3 and all(c[0] for c in x), x)

        chk('bez błędów JS', not errs, errs)
        await b.close()
    srv.terminate()

asyncio.run(main())
print('WYNIK', ok)
