# v55 (R15): baza produktów, wpisy z produktu w Dzienniku, Bilans „Poza jadłospisem”, eksport i kopia,
# Open Food Facts przez atrapę pośrednika, skaner kodu (atrapa aparatu z kodem EAN-13, ZXing), wyszukiwarka funkcji.
from paths import EAN_Y4M, ROOT, wait_port, stab
import asyncio, subprocess, time, sys, os, json, io, zipfile
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8957','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8957)
U='http://localhost:8957/'
Y4M=EAN_Y4M   # kod 5901234123457
WK='https://mylife-polar.tomekpohl.workers.dev'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

OFF={'5901234123457':{'ean':'5901234123457','name':'Czekolada mleczna – Wedel','kcal100':535,'unit':'g','pieceG':100},
     '5900000000059':{'ean':'5900000000059','name':'Wafelek kakaowy','kcal100':None,'unit':'g','pieceG':38}}
calls=[]
async def worker(route):
    u=route.request.url; calls.append(u)
    if '/off/product/' in u:
        code=u.rsplit('/',1)[1].split('?')[0]
        if code in OFF: await route.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin':'*'}, body=json.dumps({'product':OFF[code]}))
        else: await route.fulfill(status=404, content_type='application/json', headers={'Access-Control-Allow-Origin':'*'}, body=json.dumps({'error':'not_found'}))
    elif '/off/search' in u:
        if 'limit' in u: await route.fulfill(status=429, content_type='application/json', headers={'Access-Control-Allow-Origin':'*'}, body='{"error":"rate"}'); return
        prods=[OFF['5901234123457'],OFF['5900000000059']] if 'czek' in u or 'wafel' in u else []
        await route.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin':'*'}, body=json.dumps({'products':prods}))
    else: await route.fulfill(status=404, body='')

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--use-file-for-fake-video-capture='+Y4M])
        ctx=await b.new_context(viewport={'width':412,'height':915}, permissions=['camera'], accept_downloads=True)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await ctx.route(WK+'/**', worker)
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(200)
        T=await pg.evaluate("Core.todayKey()")
        # ---------- 1. Baza produktów ----------
        await pg.evaluate("Diet._pf=Diet.planFor; Diet.planFor=()=>({kcal:0,meals:[]})")
        await pg.goto(U+'#/diet'); await pg.wait_for_timeout(120)
        chk('kafel „Produkty” w Diecie', await pg.locator('a.dfn[href="#/diet/products"]').count()==1)
        await pg.click('a.dfn[href="#/diet/products"]'); await pg.wait_for_timeout(120); await pg.evaluate("Diet.planFor=Diet._pf")
        chk('pusta baza – komunikat', 'Baza jest pusta' in await pg.inner_text('#pempty'))
        chk('OFF wyłączone domyślnie – informacja i link do Ustawień', 'Szukanie online jest wyłączone' in await pg.inner_text('main'))
        await pg.click('[data-a=padd]'); await pg.wait_for_timeout(80)
        chk('nowy produkt: fokus w nazwie', await pg.evaluate("document.activeElement.id")=='pf-name')
        chk('zapis nieaktywny bez danych', await pg.get_attribute('#pf-save','aria-disabled')=='true')
        await pg.click('#pf-save', force=True); await pg.wait_for_timeout(60)
        chk('błędy po próbie zapisu', await pg.locator('.perr').count()>=2)
        await pg.fill('#pf-name','Baton zbożowy'); await pg.fill('#pf-kcal','395'); await pg.fill('#pf-ean','590123')
        await pg.click('#pf-save', force=True); await pg.wait_for_timeout(60)
        chk('zły EAN – błąd', 'Kod EAN ma 8 albo 13 cyfr' in await pg.inner_text('.prodform'))
        await pg.fill('#pf-ean','5900000000028'); await pg.fill('#pf-piece','24')
        chk('podgląd kcal sztuki na żywo', '1 sztuka = 24 g → 95 kcal' in await pg.inner_text('#pf-calc'))
        await pg.click('#pf-save', force=True); await pg.wait_for_timeout(80)
        chk('dodano – komunikat i wiersz', 'Dodano produkt „Baton zbożowy”' in await pg.inner_text('.okbox') and await pg.locator('.prow').count()==1)
        rt=await pg.inner_text('.prow'); chk('wiersz: kcal, sztuka, źródło, EAN', all(t in rt for t in ['395 kcal / 100 g','1 szt. = 24 g','własny','EAN 5900000000028']), rt)
        # sok w ml, bez EAN; duplikat EAN
        await pg.click('[data-a=padd]'); await pg.fill('#pf-name','Sok pomarańczowy'); await pg.click('[data-a=pfunit][data-v=ml]'); await pg.fill('#pf-kcal','45'); await pg.fill('#pf-piece','250')
        chk('jednostka ml w etykiecie', 'KCAL NA 100 ML' in (await pg.inner_text('#pf-kcal-l')).upper())
        await pg.click('#pf-save', force=True); await pg.wait_for_timeout(60)
        await pg.click('[data-a=padd]'); await pg.fill('#pf-name','Inny'); await pg.fill('#pf-kcal','100'); await pg.fill('#pf-ean','5900000000028'); await pg.click('#pf-save', force=True); await pg.wait_for_timeout(60)
        chk('duplikat EAN odrzucony', 'Ten kod ma już produkt „Baton zbożowy”' in await pg.inner_text('.prodform'))
        await pg.click('[data-a=pfclose]'); await pg.wait_for_timeout(60)
        chk('2 produkty w bazie', await pg.evaluate("Diet.prodList().length")==2)
        # szukanie bez przerysowania
        await pg.fill('[data-in="diet-prod-q"]','POMAR'); await pg.wait_for_timeout(60)
        chk('szukanie: 1 z 2 (bez wielkości liter i polskich znaków), fokus zostaje', await pg.inner_text('#pcount')=='1 z 2' and await pg.evaluate("document.activeElement.dataset.in")=='diet-prod-q')
        await pg.fill('[data-in="diet-prod-q"]','5900000000028'); await pg.wait_for_timeout(60)
        chk('szukanie po EAN', await pg.inner_text('#pcount')=='1 z 2')
        await pg.fill('[data-in="diet-prod-q"]','xyz'); await pg.wait_for_timeout(60)
        chk('brak wyników – komunikat', 'Brak produktów pasujących' in await pg.inner_text('#pempty') and await pg.is_visible('#pempty'))
        await pg.fill('[data-in="diet-prod-q"]',''); await pg.wait_for_timeout(60)
        # edycja i usuwanie z Cofnij
        await pg.click('.prow:has-text("Sok") [data-a=pedit]'); await pg.fill('#pf-kcal','47'); await pg.click('#pf-save', force=True); await pg.wait_for_timeout(60)
        chk('edycja zapisana', await pg.evaluate("Diet.prodList().find(p=>p.name==='Sok pomarańczowy').kcal100")==47)
        await pg.click('.prow:has-text("Sok") [data-a=pdel]'); await pg.wait_for_timeout(60)
        chk('usunięto z „Cofnij”', await pg.locator('.prow').count()==1 and await pg.locator('[data-a=pundo]').count()==1)
        await pg.click('[data-a=pundo]'); await pg.wait_for_timeout(60)
        chk('Cofnij przywraca na miejsce', await pg.evaluate("Diet.prodList().map(p=>p.name).join()")=='Sok pomarańczowy,Baton zbożowy')
        chk('prodKcal: sztuki, gramy, ml', await pg.evaluate("(()=>{const b=Diet.prodList()[1],s=Diet.prodList()[0];return [Diet.prodKcal(b,2,'szt'),Diet.prodKcal(b,50,'g'),Diet.prodKcal(s,300,'ml')].join()})()")=='190,198,141')

        # ---------- 2. Dziennik i Bilans ----------
        await pg.evaluate("()=>{ const d=JSON.parse(localStorage['mylife.diet.v1']); d.journal['2026-01-05']={meals:{},devs:[{id:'v1',text:'pizza'}],acts:[]}; localStorage['mylife.diet.v1']=JSON.stringify(d); Diet.load(); }")
        await pg.goto(U+'#/diet/journal'); await pg.wait_for_timeout(150)
        b0=await pg.evaluate("(k)=>Diet.balance(k)", T)
        chk('bilans bez wpisów: out 0, has false', b0['out']==0 and not b0['has'])
        await pg.click('[data-a=jpopen]'); await pg.wait_for_timeout(80)
        chk('okno „Dodaj z produktu”: lista 2 produktów, OFF wyłączone', await pg.locator('.pshitem').count()==2 and 'jest wyłączone w Ustawieniach' in await pg.inner_text('.psheet'))
        await pg.fill('[data-in="diet-prod-shq"]','baton'); await pg.wait_for_timeout(50)
        chk('filtr w oknie', await pg.locator('.pshitem:visible').count()==1)
        await pg.click('.pshitem:visible'); await pg.wait_for_timeout(60)
        chk('ilość: domyślnie 1 sztuka = 95 kcal', await pg.inner_text('#jp-kcal')=='95 kcal')
        await pg.fill('#jp-amt','2'); await pg.wait_for_timeout(30)
        chk('ilość na żywo: 2 szt. = 190 kcal', await pg.inner_text('#jp-kcal')=='190 kcal' and '2 szt. × 24 g = 48 g' in await pg.inner_text('#jp-note'))
        await pg.click('[data-a=jpsave]', force=True); await pg.wait_for_timeout(80)
        chk('wpis w Odstępstwach z kcal', 'Baton zbożowy · 2 szt.' in await pg.inner_text('.jprod') and '190 kcal' in await pg.inner_text('.jprod'))
        # gramy
        await pg.click('[data-a=jpopen]'); await pg.click('.pshitem:has-text("Sok")'); await pg.click('[data-a=jpunit][data-v=ml]'); await pg.fill('#jp-amt','200'); await pg.click('[data-a=jpsave]', force=True); await pg.wait_for_timeout(80)
        b1=await pg.evaluate("(k)=>Diet.balance(k)", T)
        chk('bilans: out = 190 + 94, eat bez zmian (0), net = out', b1['out']==284 and b1['eat']==0 and b1['net']==284 and b1['nOut']==2 and b1['has'], b1)
        chk('karta Bilansu: Zjedzone 284 i linia „Poza jadłospisem”', '+284 kcal' in await pg.inner_text('.jbalout') and '284' in await pg.inner_text('.jbalv'))
        # produkt bez masy sztuki → jednorazowe pytanie
        await pg.evaluate("Diet.prodUpsert({name:'Chipsy',kcal100:536,unit:'g'})")
        await pg.click('[data-a=jpopen]'); await pg.click('.pshitem:has-text("Chipsy")'); await pg.wait_for_timeout(50)
        chk('bez masy sztuki – domyślnie gramy', await pg.get_attribute('[data-a=jpunit][data-v=g]','aria-checked')=='true')
        await pg.click('[data-a=jpunit][data-v=szt]'); await pg.wait_for_timeout(40)
        chk('sztuki bez masy – pytanie i zapis nieaktywny', await pg.locator('#jp-piece').count()==1 and await pg.get_attribute('#jp-save','aria-disabled')=='true')
        await pg.fill('#jp-piece','30'); await pg.wait_for_timeout(30)
        chk('po podaniu masy: 1 szt. = 161 kcal', await pg.inner_text('#jp-kcal')=='161 kcal')
        await pg.click('[data-a=jpsave]', force=True); await pg.wait_for_timeout(60)
        chk('masa sztuki zapisana w produkcie', await pg.evaluate("Diet.prodList().find(p=>p.name==='Chipsy').pieceG")==30)
        # edycja ilości i usuwanie z Cofnij
        await pg.click('.jprod:has-text("Chipsy") [data-a=jpedit]'); await pg.wait_for_timeout(50)
        chk('edycja: „Zmień ilość”', 'Zmień ilość' in await pg.inner_text('.psheet'))
        await pg.fill('#jp-amt','2'); await pg.click('[data-a=jpsave]', force=True); await pg.wait_for_timeout(60)
        chk('ilość zmieniona (322 kcal)', '322 kcal' in await pg.inner_text('.jprod:has-text("Chipsy")'))
        await pg.click('.jprod:has-text("Chipsy") [data-a=jpdel]'); await pg.wait_for_timeout(50)
        chk('usunięty wpis z Cofnij', await pg.locator('.jprod:has-text("Chipsy")').count()==0 and await pg.locator('[data-a=jpundo]').count()==1)
        await pg.click('[data-a=jpundo]'); await pg.wait_for_timeout(50)
        chk('Cofnij przywraca wpis', await pg.locator('.jprod:has-text("Chipsy")').count()==1)
        chk('historia: zmiana produktu nie zmienia wpisu', await pg.evaluate("(k)=>{ const p=Diet.prodList().find(p=>p.name==='Baton zbożowy'); Diet.prodUpsert(Object.assign({},p,{kcal100:500})); return Diet.jday(k).prods[0].kcal; }", T)==190)
        chk('stary dzień bez prods działa', await pg.evaluate("Diet.jday('2026-01-05').devs.length===1 && Diet.jday('2026-01-05').prods.length===0 && !('prods' in JSON.parse(localStorage['mylife.diet.v1']).journal['2026-01-05'])"))
        chk('karta „Dziś”: kcal z produktami', await pg.evaluate("(k)=>Diet.balance(k).eat+Diet.balance(k).out", T)==606)
        # ---------- eksport i kopia ----------
        rows=await pg.evaluate("(k)=>Diet.journalRows(k,k)", T)
        h=rows[0]
        chk('eksport: kolumna „Poza jadłospisem (kcal)”, bez makroskładników', 'Poza jadłospisem (kcal)' in h and not any(('białk' in x.lower() or 'tłuszcz' in x.lower()) for x in h), h)
        chk('eksport: wartość 606 i opis w Odstępstwach', rows[1][h.index('Poza jadłospisem (kcal)')]==606 and 'Baton zbożowy · 2 szt. 190 kcal' in rows[1][h.index('Odstępstwa')])
        blob=await pg.evaluate("(k)=>Diet.exportXlsx(k,k).then(b=>b.arrayBuffer()).then(a=>Array.from(new Uint8Array(a)))", T)
        z=zipfile.ZipFile(io.BytesIO(bytes(blob))); wb=z.read('xl/workbook.xml').decode()
        chk('arkusz „Produkty” w pliku', 'name="Produkty"' in wb and 'Chipsy' in z.read('xl/worksheets/sheet3.xml').decode())
        exp=await pg.evaluate("Diet.exportData()")
        chk('kopia: produkty w module Dieta', len(exp['products']['list'])==3)
        await pg.evaluate("(d)=>{ const x=JSON.parse(JSON.stringify(d)); delete x.products; Diet.importData(x); }", exp)
        chk('kopia bez produktów (starsza) – pusta baza', await pg.evaluate("Diet.prodList().length")==0)
        await pg.evaluate("(d)=>Diet.importData(d)", exp)
        chk('wczytanie kopii z produktami', await pg.evaluate("Diet.prodList().length")==3)

        # ---------- 3. Ustawienia i Open Food Facts ----------
        await pg.goto(U+'#/settings'); await pg.wait_for_timeout(120); await stab(pg,'int')
        sw=pg.locator('.poffsw'); await pg.click('.sttg[data-t=int] details.mkmore > summary')   # v91: długi opis zwinięty
        chk('Ustawienia: przełącznik OFF wyłączony, ODbL', await sw.get_attribute('aria-checked')=='false' and 'ODbL' in await pg.inner_text('section:has(.poffsw)'))
        await sw.click(); await pg.wait_for_timeout(60)
        chk('włączenie zapisane', await pg.evaluate("JSON.parse(localStorage['mylife.diet.off.v1']).on")==True)
        await pg.goto(U+'#/diet/products'); await pg.wait_for_timeout(100)
        chk('OFF: podpowiedź 3 znaki', 'co najmniej 3 znaki' in await pg.inner_text('#poffres'))
        n0=len(calls)
        await pg.type('[data-in="diet-prod-q"]','czek', delay=40); await pg.wait_for_timeout(300)
        chk('samo pisanie nie wysyła zapytania (v96)', len([c for c in calls[n0:] if '/off/search' in c])==0)
        await pg.wait_for_timeout(1200)
        chk('także po przerwie w pisaniu – jest podpowiedź „Dotknij „Szukaj””', len([c for c in calls[n0:] if '/off/search' in c])==0 and 'Dotknij „Szukaj”' in await pg.inner_text('#poffres'))
        await pg.click('[data-a=poffgo]'); await pg.wait_for_timeout(300)
        srch=[c for c in calls[n0:] if '/off/search' in c]
        chk('jedno zapytanie po „Szukaj”, z numerem wersji', len(srch)==1 and 'q=czek' in srch[0] and '&v=' in srch[0], srch)
        chk('wyniki OFF: Zapisz / Dodaj i uzupełnij', 'Czekolada mleczna – Wedel' in await pg.inner_text('#poffres') and await pg.locator('[data-a=poffsave]').count()==2)
        await pg.click('[data-a=poffsave][data-i="0"]'); await pg.wait_for_timeout(80)
        chk('zapis z OFF: źródło Open Food Facts', await pg.evaluate("(()=>{const p=Diet.prodByEan('5901234123457');return p&&p.src==='off'&&p.kcal100===535&&p.pieceG===100})()"))
        chk('„Już zapisany” przy ponownym wyniku', 'Już zapisany' in await pg.inner_text('#poffres'))
        await pg.click('[data-a=poffsave][data-i="1"]'); await pg.wait_for_timeout(80)
        chk('OFF bez kcal → formularz do uzupełnienia', await pg.locator('.prodform').count()==1 and await pg.input_value('#pf-name')=='Wafelek kakaowy' and await pg.input_value('#pf-kcal')=='')
        await pg.fill('#pf-kcal','520'); await pg.click('#pf-save', force=True); await pg.wait_for_timeout(80)
        chk('zapisany z OFF po uzupełnieniu', await pg.evaluate("Diet.prodByEan('5900000000059').src")=='off')
        await pg.fill('[data-in="diet-prod-q"]',''); await pg.wait_for_timeout(50)
        await pg.click('.prow:has-text("Wafelek") [data-a=pedit]'); await pg.fill('#pf-kcal','510')
        chk('edycja produktu z OFF – informacja o zmianie ręcznej', await pg.locator('.pedited').count()==1)
        await pg.click('#pf-save', force=True); await pg.wait_for_timeout(60)
        chk('znacznik „zmienione”', 'Open Food Facts · zmienione' in await pg.inner_text('.prow:has-text("Wafelek")'))
        # limit 429
        await pg.fill('[data-in="diet-prod-q"]','limit'); await pg.click('[data-a=poffgo]'); await pg.wait_for_selector('#poffres .pwarn', timeout=14000)
        chk('limit 429 – komunikat', 'ogranicza liczbę wyszukiwań' in await pg.inner_text('#poffres'))
        # ręczny kod w skanerze: nieznany lokalnie → OFF → brak
        await pg.fill('[data-in="diet-prod-q"]',''); await pg.click('[data-a=pscan]'); await pg.wait_for_timeout(200)
        if await pg.evaluate("DietScan.isOpen()"): await pg.click('.dscan [data-c=manual]'); await pg.wait_for_timeout(100)
        await pg.fill('[data-in="diet-prod-sc"]','4006381333931'); await pg.click('[data-a=psclook]'); await pg.wait_for_timeout(300)
        chk('kod spoza OFF – „Nie znaleziono” i „Dodaj ręcznie”', 'NIE ZNALEZIONO' in (await pg.inner_text('.pscres')).upper())
        await pg.click('[data-a=pscmanual]'); await pg.wait_for_timeout(60)
        chk('„Dodaj ręcznie” z kodem', await pg.input_value('#pf-ean')=='4006381333931')
        await pg.click('[data-a=pfclose]')
        # offline (wyłączone OFF) → brak w lokalnej bazie
        await pg.evaluate("ProdUI.offSet(false)"); await pg.click('[data-a=pscan]'); await pg.wait_for_timeout(200)
        if await pg.evaluate("DietScan.isOpen()"): await pg.click('.dscan [data-c=manual]'); await pg.wait_for_timeout(100)
        await pg.fill('[data-in="diet-prod-sc"]','4006381333931'); await pg.press('[data-in="diet-prod-sc"]','Enter'); await pg.wait_for_timeout(200)
        chk('OFF wyłączone: „Brak w lokalnej bazie”', 'BRAK W LOKALNEJ BAZIE' in (await pg.inner_text('.pscres')).upper())
        await pg.fill('[data-in="diet-prod-sc"]','5900000000028'); await pg.click('[data-a=psclook]'); await pg.wait_for_timeout(200)
        chk('kod z lokalnej bazy – „Produkt jest na liście”', 'PRODUKT JEST NA LIŚCIE' in (await pg.inner_text('.pscres')).upper())
        await pg.fill('[data-in="diet-prod-sc"]','123'); await pg.click('[data-a=psclook]'); await pg.wait_for_timeout(200)
        chk('zły kod', 'NIEPRAWIDŁOWY KOD' in (await pg.inner_text('.pscres')).upper())
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(60)
        chk('Escape zamyka skaner', await pg.locator('.pscan').count()==0)

        # ---------- 4. Skaner aparatem (atrapa kamery z kodem 5901234123457, ZXing) ----------
        await pg.evaluate("ProdUI.offSet(true); Diet.prodRemove(Diet.prodByEan('5901234123457').id)")
        await pg.evaluate("ProdUI._offCache.p={}")
        await pg.click('[data-a=pscan]'); await pg.wait_for_timeout(300)
        chk('nakładka aparatu', await pg.locator('.dscan video').count()==1)
        for i in range(40):
            if await pg.locator('.pscres').count(): break
            await pg.wait_for_timeout(250)
        chk('odczyt kodu z aparatu (ZXing) i znaleziono w OFF', 'Czekolada mleczna' in (await pg.inner_text('.pscres') if await pg.locator('.pscres').count() else ''), await pg.evaluate("'BarcodeDetector' in window"))
        chk('kamera zatrzymana po odczycie', not await pg.evaluate("DietScan.isOpen()"))
        chk('ZXing wczytany z lib/zxing', await pg.evaluate("!!window.ZXing"))
        if await pg.locator('[data-a=pscsave]').count(): await pg.click('[data-a=pscsave]'); await pg.wait_for_timeout(80)
        chk('zapis produktu ze skanu', await pg.evaluate("!!Diet.prodByEan('5901234123457')"))
        # skan w oknie Dziennika → od razu ilość
        await pg.goto(U+'#/diet/journal'); await pg.wait_for_timeout(120)
        await pg.click('[data-a=jpopen]'); await pg.click('[data-a=jpscan]')
        for i in range(40):
            if await pg.locator('#jp-amt').count(): break
            await pg.wait_for_timeout(250)
        chk('skan w Dzienniku → ilość produktu', 'Czekolada mleczna' in await pg.inner_text('.psheet'))
        await pg.click('[data-a=jpunit][data-v=g]'); await pg.fill('#jp-amt','20'); await pg.click('[data-a=jpsave]', force=True); await pg.wait_for_timeout(60)
        chk('wpis ze skanu: 107 kcal', '107 kcal' in await pg.inner_text('.jprod:has-text("Czekolada")'))
        # brak zgody na aparat
        ctx2=await b.new_context(viewport={'width':412,'height':915}); pg2=await ctx2.new_page()
        await pg2.goto(U+'#/diet/products'); await pg2.wait_for_timeout(150)
        await pg2.evaluate("()=>{ navigator.mediaDevices.getUserMedia=()=>Promise.reject(Object.assign(new Error('x'),{name:'NotAllowedError'})); }")
        await pg2.click('[data-a=pscan]'); await pg2.wait_for_timeout(300)
        chk('brak zgody – komunikat i wpis ręczny', 'Brak zgody na aparat' in await pg2.inner_text('.pscan') and await pg2.locator('[data-in="diet-prod-sc"]').count()==1)
        await ctx2.close()
        chk('cyfra kontrolna EAN', await pg.evaluate("[DietScan.checksumOk('5901234123457'),DietScan.checksumOk('5901234123458'),DietScan.checksumOk('96385074'),DietScan.checksumOk('036000291452')].join()")=='true,false,true,true')

        # ---------- 5. Wyszukiwarka funkcji ----------
        await pg.goto(U+'#/search'); await pg.wait_for_timeout(100)
        await pg.fill('#srchq','skanuj kod'); await pg.wait_for_timeout(80)
        chk('wyszukiwarka: „Skanuj kod”', 'Skanuj kod' in await pg.inner_text('#srlist'))
        await pg.fill('#srchq','produkt'); await pg.wait_for_timeout(80)
        chk('wyszukiwarka: „Produkty”, „Dodaj z produktu”', 'Produkty' in await pg.inner_text('#srlist') and 'Dodaj z produktu' in await pg.inner_text('#srlist'))
        await pg.click('#srlist button:has-text("Dodaj z produktu")'); await pg.wait_for_timeout(200)
        chk('„Dodaj z produktu” otwiera Dziennik z oknem', pg.url.endswith('#/diet/journal') and await pg.locator('.psheet').count()==1)
        chk('bez błędów JS', not errs, errs)
        await b.close()
asyncio.run(main()); srv.kill()
print('WYNIK', ok)
