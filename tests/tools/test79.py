# v73 (N27 i pola z tą samą przyczyną): dotknięcie zaraz po wpisaniu, bez wcześniejszego zejścia z pola, ma zadziałać za pierwszym razem.
#   Waga (zapis, ±, ✕ w historii), Planer wydatków (następne pole), Planer dnia (liczba powtórzeń → „Gotowe”).
#   Sprawdzane myszą i emulowanym dotykiem. Celowo NIE ma tu blur() przed kliknięciem. Dane zmyślone, daty historii stałe
#   (przeszłe), więc test nie zależy od dnia tygodnia ani od daty.
from paths import ROOT, wait_port
import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9009','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9009)
U='http://localhost:9009/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

async def run(b, mode):
    touch = mode=='dotyk'
    c=await b.new_context(viewport={'width':390,'height':844}, has_touch=touch, is_mobile=touch, service_workers='block')
    pg=await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    ev=pg.evaluate; w=lambda ms=150: pg.wait_for_timeout(ms)
    T=lambda n: f'[{mode}] {n}'
    async def act(sel, **kw):
        l = pg.locator(sel).first
        await (l.tap(**kw) if touch else l.click(**kw)); await w()
    async def typ(sel, v):
        await act(sel); await pg.fill(sel, v); await w(60)
    await pg.goto(U); await ev("localStorage.clear()"); await pg.reload(); await w(250)

    # ================= Waga (N27) =================
    F='[data-in=diet-kg]'
    kg=lambda: ev("Diet.weights().map(x=>x.kg)")
    today=lambda: ev("(Diet.weights().find(x=>x.k===Core.todayKey())||{}).kg")
    await ev("Diet.setWeight('2026-01-10', 71.0); Diet.setWeight('2026-01-11', 70.0)")
    await pg.goto(U+'#/diet/weight'); await w(250)
    await typ(F,'72,4')
    chk(T('Waga: porównanie odświeża się przy pisaniu'), '+2,4 kg' in await pg.inner_text('.wdelta'), await pg.inner_text('.wdelta'))
    await act('#wsave')
    chk(T('N27: zapis po pierwszym dotknięciu, zaraz po wpisaniu'), await today()==72.4, await kg())
    chk(T('Waga: potwierdzenie zapisu'), await pg.locator('.okbox').count()==1)
    await act(F); await pg.fill(F,'73'); await w(60)
    chk(T('Waga: „Zapisano wpis na dziś” znika przy pisaniu'), not await pg.locator('.okbox').is_visible())
    await act('#wsave')
    chk(T('Waga: aktualizacja po pierwszym dotknięciu'), await today()==73, await kg())
    await typ(F,'80'); await act('[data-a=dwstep][data-d="1"]')
    chk(T('Waga: „+” po pierwszym dotknięciu (80,1)'), await pg.input_value(F)=='80,1', await pg.input_value(F))
    await typ(F,'80'); await act('[data-a=dwstep][data-d="-1"]')
    chk(T('Waga: „−” po pierwszym dotknięciu (79,9)'), await pg.input_value(F)=='79,9', await pg.input_value(F))
    if not await pg.locator('[data-a=dwdel]').count(): await act('[data-a=dwhist]')   # v91: historia wagi zwinięta
    await typ(F,'75'); await act('[data-a=dwdel][data-k="2026-01-10"]')
    chk(T('Waga: ✕ w historii po pierwszym dotknięciu'), await kg()==[70,73], await kg())
    chk(T('Waga: wpisana wartość zostaje po przerysowaniu'), await pg.input_value(F)=='75', await pg.input_value(F))
    for bad,msg in [('72,45','Waga: wpisz np. 72 albo 72,4.'),('450','Waga: 20–400 kg.')]:
        await typ(F,bad); await act('#wsave', force=True)
        chk(T(f'Waga „{bad}”: komunikat, ramka, brak zapisu'), await today()==73 and await pg.inner_text('#wmsg')==msg and 'fmtbad' in await pg.get_attribute(F,'class'))
    await typ(F,''); await act('#wsave', force=True)
    chk(T('Waga: puste pole + „Zapisz” niczego nie zapisuje'), await kg()==[70,73], await kg())
    await ev("document.activeElement.blur()"); await w()
    chk(T('Waga: puste pole po zejściu dostaje ostatnią wagę'), await pg.input_value(F)=='73,0', await pg.input_value(F))
    chk(T('Waga: po uzupełnieniu przycisk aktywny'), not await pg.is_disabled('#wsave'))

    # ================= Finanse · Planer wydatków =================
    await pg.goto(U+'#/fin/plan'); await w(250)
    ids=await ev("[...document.querySelectorAll('[data-in=fin-plan]')].map(i=>i.dataset.cat)")
    P=lambda i: f'[data-in=fin-plan][data-cat="{ids[i]}"]'
    plan=lambda i: ev("(c)=>Fin.planMonth(Core.todayKey().slice(0,7))[c]||0", ids[i])
    focus=lambda: ev("document.activeElement.dataset.cat||document.activeElement.tagName")
    top=lambda i: ev("(s)=>Math.round(document.querySelector(s).getBoundingClientRect().top)", P(i))
    await typ(P(0),'100'); await act(P(1))
    chk(T('Planer: pierwsze dotknięcie następnego pola daje mu fokus'), await focus()==ids[1], await focus())
    chk(T('Planer: kwota zapisana i sformatowana'), await plan(0)==100 and await pg.input_value(P(0))=='100,00', await pg.input_value(P(0)))
    txt=await pg.inner_text('main')
    chk(T('Planer: karta sumy i wiersz przeliczone'), 'Zostało 100,00' in txt.replace('\xa0',' ') and 'z 100,00' in txt.replace('\xa0',' '))
    await pg.fill(P(1),'12,345'); await w(60)
    await ev("(s)=>document.querySelector(s).scrollIntoView({block:'center'})", P(2)); await w(60); y=await top(2); await act(P(2))
    chk(T('Planer: zły zapis – dotknięcie następnego pola działa'), await focus()==ids[2], await focus())
    chk(T('Planer: zły zapis – komunikat z nazwą kategorii, plan bez zmian'), 'Plan kategorii „' in await pg.inner_text('main') and await plan(1)==0 and await pg.input_value(P(1))=='')
    chk(T('Planer: komunikat nie przesuwa pól na ekranie'), abs(await top(2)-y)<=1, (y, await top(2)))
    await pg.fill(P(2),'50'); await w(60)
    chk(T('Planer: komunikat znika przy pisaniu'), 'Plan kategorii „' not in await pg.inner_text('main'))
    await act(P(3))
    chk(T('Planer: następne pole po poprawnej kwocie'), await focus()==ids[3] and await plan(2)==50, await focus())
    await pg.fill(P(3),'20'); await w(60); await act('[data-a=fpscope][data-v=year]')
    chk(T('Planer: przełącznik „Rok” po pierwszym dotknięciu'), await plan(3)==20 and await ev("document.querySelector('[data-a=fpscope][data-v=year]').getAttribute('aria-pressed')==='true' || document.querySelector('[data-a=fpscope][data-v=year]').classList.contains('on')"))

    # ================= Planer dnia · liczba powtórzeń =================
    C='[data-in=count]'
    async def open_custom():
        await pg.goto(U+'#/'); await w(100); await pg.goto(U+'#/task/new'); await w(250)
        await pg.fill('[data-in=title]','Zadanie testowe')
        await act('[data-a=replist]'); await act('[data-a=custom]'); await w()
    await open_custom()
    await typ(C,'7'); await act('[data-a=rdone]')
    chk(T('Powtórzenia: „Gotowe” po pierwszym dotknięciu'), pg.url.endswith('#/task/new'), pg.url)
    await act('[data-a=save]')
    r=await ev("Core.all().map(t=>[t.repeat.endMode,t.repeat.count])")
    chk(T('Powtórzenia: zapisane 7 i „Po ilości powtórzeń”'), r==[['count',7]], r)
    await ev("localStorage.clear()"); await pg.reload(); await w(250)
    await open_custom()
    await act('[data-a=end][data-v=date]')
    await typ(C,'4'); await act('[data-a=unit][data-u=day]')
    chk(T('Powtórzenia: inny przycisk po pierwszym dotknięciu'), await pg.get_attribute('[data-a=unit][data-u=day]','aria-pressed')=='true')
    chk(T('Powtórzenia: wpisanie liczby wybiera „Po ilości”, znika data końca'), await pg.get_attribute('[data-a=end][data-v=count]','aria-checked')=='true' and await pg.get_attribute('[data-a=end][data-v=date]','aria-checked')=='false' and await pg.locator('[data-a=renddate]').count()==0)
    await typ(C,''); await act('[data-a=rdone]'); await act('[data-a=save]')
    r=await ev("Core.all().map(t=>[t.repeat.endMode,t.repeat.count])")
    chk(T('Powtórzenia: puste pole = 1 (jak dotąd)'), r==[['count',1]], r)
    chk(T('bez błędów JS'), not errs, errs)
    await c.close()

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for mode in ('mysz','dotyk'):
            try: await run(b, mode)
            except Exception as e: chk(f'[{mode}] scenariusz przerwany', False, str(e).split('\n')[0])
        await b.close()
    print(f'\nOK: {ok[0]}  FAIL: {ok[1]}')

try: asyncio.run(main())
finally: srv.kill()
sys.exit(1 if ok[1] else 0)
