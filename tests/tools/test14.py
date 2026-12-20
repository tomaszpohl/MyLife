from paths import PDF, ROOT, shots, wait_port, stab
import asyncio, subprocess, time, sys, os
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8782','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8782)
U='http://localhost:8782/'
SH=shots('14'); os.makedirs(SH, exist_ok=True)
MOZ = "Mozzarella light Sottile Gusto BIEDRONKA"
async def importPdf(pg):
    await pg.goto(U+'#/settings'); await pg.wait_for_timeout(200); await stab(pg,'dat')
    if await pg.locator('[data-a=dpickpdf]').count()==0: await pg.click('[data-a=dsetgroup]')
    async with pg.expect_file_chooser() as fc: await pg.click('[data-a=dpickpdf]')
    await (await fc.value).set_files(PDF); await pg.click('[data-a=dimport]'); await pg.wait_for_selector('.modal-wrap', timeout=60000)
    if await pg.locator('[data-a=ddupok]').count(): await pg.click('[data-a=ddupok]'); await pg.wait_for_timeout(100)   # v70 (N19): ten sam plik po raz drugi – okno „Taki jadłospis już jest”
    await pg.click('[data-a=dfirstok]'); await pg.wait_for_timeout(150)
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width':390,'height':844}, device_scale_factor=2); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await importPdf(pg)
        chk('okno „Podobne składniki”: 6 grup, nic nie zaznaczone', await pg.get_attribute('.modal-wrap','aria-label')=='Podobne składniki' and await pg.locator('.simgroup').count()==6 and await pg.locator('.simrow.on').count()==0)
        chk('podsumowanie: nic nie zostanie połączone', 'Nic nie zostanie połączone' in await pg.inner_text('#simsum'))
        # Wstecz -> pierwszy dzień
        await pg.click('[data-a=dsimback]'); chk('Wstecz → Pierwszy dzień diety', await pg.get_attribute('.modal-wrap','aria-label')=='Pierwszy dzień diety')
        await pg.click('[data-a=dfirstok]'); await pg.wait_for_timeout(100)
        # mozzarella: zaznacz obie, własna nazwa
        g = pg.locator('.simgroup', has=pg.locator('.simrow', has_text=MOZ))
        for r in await g.locator('.simrow').all(): await r.click()
        g = pg.locator('.simgroup', has=pg.locator('.simrow', has_text=MOZ))
        chk('wspólna nazwa: obie nazwy i Własna…', await g.locator('.simchips button').all_inner_texts()==[MOZ, 'mozzarella, z pełnego mleka', 'Własna…'])
        await g.locator('[data-a=dsimown]').click(); await pg.wait_for_timeout(50)
        await pg.click('[data-a=dsimok]'); chk('pusta własna nazwa – błąd', 'Wpisz własną' in await pg.inner_text('#simsum'))
        await pg.fill('[data-in=diet-simown]', 'mozzarella')
        chk('podsumowanie na żywo: 1 grupa', 'Połączone zostaną 1 grupa' in await pg.inner_text('#simsum'))
        # papryka: zaznacz dwie słodkie, wybierz nazwę z chipów
        g2 = pg.locator('.simgroup', has=pg.locator('.simrow', has_text='papryka żółta, słodka'))
        await g2.locator('.simrow', has_text='papryka czerwona, słodka').click()
        g2 = pg.locator('.simgroup', has=pg.locator('.simrow', has_text='papryka żółta, słodka'))
        await g2.locator('.simrow', has_text='papryka żółta, słodka').click()
        g2 = pg.locator('.simgroup', has=pg.locator('.simrow', has_text='papryka żółta, słodka'))
        chk('papryka: domyślna nazwa = pierwsza zaznaczona', (await g2.locator('.simchips button.on').inner_text())=='papryka żółta, słodka')
        await g2.locator('.simchips button', has_text='papryka czerwona, słodka').click()
        await pg.screenshot(path=SH+'1_dialog.png')
        await pg.click('[data-a=dsimok]'); await pg.wait_for_timeout(200)
        
        r = await pg.evaluate("""(()=>{const m=Diet.menus()[0]; const all=Object.values(m.dishes).flatMap(d=>d.ing); return {
          moz: all.filter(g=>/mozzarella/i.test(g.name)).map(g=>g.name+' <'+(g.orig||'')+'>'),
          pap: [...new Set(all.filter(g=>/papryka/i.test(g.name)).map(g=>g.name))],
          bean: all.filter(g=>/fasola czerwona/.test(g.name)).map(g=>g.name),
          day11: m.days[10].meals.map(x=>m.dishes[x.dish].ing.map(g=>g.name)).flat().slice(0,4),
          aliases: JSON.parse(localStorage.getItem('mylife.diet.v1')).aliases }})()""")
        chk('mozzarella połączona w przepisach (oryginał w orig)', len(r['moz'])==2 and all(x.startswith('mozzarella <') for x in r['moz']))
        chk('papryki słodkie połączone', 'papryka żółta, słodka' not in r['pap'] and 'papryka czerwona, słodka' in r['pap'])
        chk('nazwa wielowierszowa w całości (fasola, dzień 11)', r['bean']==['fasola czerwona (nerkowata), dojrzałe nasiona, w puszce, po odsączeniu, płukana wodą z kranu'] and r['day11'][1].endswith('płukana wodą z kranu'))
        chk('połączenia zapamiętane (aliasy)', r['aliases'].get(MOZ)=='mozzarella' and r['aliases'].get('papryka żółta, słodka')=='papryka czerwona, słodka')
        txt = await pg.inner_text('main')
        chk('komunikat: Połączono podobne składniki: 2 grupy', 'Połączono podobne składniki: 2 grupy' in txt)
        # lista zakupów łączy mozzarellę
        await pg.evaluate("Diet.activate(Diet.menus()[0].id, Core.todayKey())")
        await pg.evaluate("(()=>{const sel={}; Diet.shopDays().forEach(k=>{const p=Diet.planFor(k); if(p) p.meals.forEach(m=>sel[k+'|'+m.slot]=true)}); Diet.shopSet({sel, stage:'list', bought:{}});})()")
        chk('lista zakupów: jedna pozycja mozzarella 426 g', await pg.evaluate("Diet.shopItems().filter(x=>/mozzarella/i.test(x.name)).map(x=>x.name+' '+x.grams)")==['mozzarella 426'])
        # drugi import: zapamiętane połączenia zaznaczone
        await importPdf(pg)
        g = pg.locator('.simgroup', has=pg.locator('.simrow', has_text=MOZ))
        chk('drugi import: 4 nazwy zaznaczone, własna nazwa zapamiętana', await pg.locator('.simrow.on').count()==4 and await g.locator('[data-in=diet-simown]').input_value()=='mozzarella')
        g2 = pg.locator('.simgroup', has=pg.locator('.simrow', has_text='papryka żółta, słodka'))
        chk('drugi import: wybrana nazwa papryki zapamiętana', (await g2.locator('.simchips button.on').inner_text())=='papryka czerwona, słodka')
        # odznacz mozzarellę light -> zapomniane
        await g.locator('.simrow', has_text=MOZ).click()
        await pg.click('[data-a=dsimok]'); await pg.wait_for_timeout(200)
        chk('odznaczenie usuwa zapamiętane połączenie', MOZ not in await pg.evaluate("JSON.parse(localStorage.getItem('mylife.diet.v1')).aliases"))
        chk('drugi jadłospis: mozzarelle niepołączone', sorted(await pg.evaluate("[...new Set(Object.values(Diet.menus()[1].dishes).flatMap(d=>d.ing).filter(g=>/mozzarella/i.test(g.name)).map(g=>g.name))]"))==sorted([MOZ,'mozzarella, z pełnego mleka']))
        # przepis dnia 11 w aplikacji
        await pg.goto(U+'#/diet/menu/'+await pg.evaluate("Diet.menus()[0].id")); await pg.wait_for_timeout(200)
        await pg.click('[data-a=dmday][data-n="11"]'); await pg.wait_for_timeout(100)   # od v24 dni zwinięte
        await pg.click('.dmrow[data-day="11"] >> nth=0'); await pg.wait_for_timeout(150)
        await pg.screenshot(path=SH+'2_day11.png')
        chk('przepis dnia 11: pełna nazwa fasoli', 'po odsączeniu, płukana wodą z kranu' in await pg.inner_text('.overlay'))
        chk('bez błędów JS', not errs, errs); await b.close()
    srv.terminate()
asyncio.run(main())
print('WYNIK', ok)
