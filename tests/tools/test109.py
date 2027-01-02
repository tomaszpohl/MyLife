# v93 (Finanse 1 – Emerytura): ekran „Emerytura” (#/fin/ret), składniki z Majątku w całości (bez udziału %), plakietka „Emerytura”,
#   pozycja w „Funkcjach” i w arkuszu „Więcej”, wpis w wyszukiwarce, reguła „jedno aktywo = jedno przeznaczenie” (Poduszka, cel finansowy, Emerytura – w obie strony),
#   skutki w oknach „Zaktualizuj” / „Usuń pozycję” i w „Płatność z”, zgodność ze starymi danymi i kopiami (bez migracji, klucz bez zmian),
#   miernik Cele „Finanse · Emerytura” (suma; bez składników brak wartości).
#   Akcje data-a bez wcześniejszych testów: fenew, felink, feedit, fepick, feclose, feaddsave, fesave, feremove.
#   Dane zmyślone; test nie zależy od dnia tygodnia ani od daty.
from paths import ROOT, wait_port
import asyncio, json, subprocess, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9109','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9109)
U='http://localhost:9109/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        c=await b.new_context(viewport={'width':390,'height':844}, has_touch=True, is_mobile=True, service_workers='block')
        pg=await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        ev=pg.evaluate; w=lambda ms=150: pg.wait_for_timeout(ms)
        async def tap(sel): await pg.locator(sel).first.tap(); await w()
        n=lambda sel: pg.locator(sel).count()
        txt=lambda sel='main': pg.inner_text(sel)
        async def go(h):
            await pg.goto(U+'#/'); await w(100); await ev("h=>{location.hash=h}", h); await w(250)
        async def fill(sel, v): await pg.fill(sel, v); await w(120)
        ID=lambda nm: ev("nm=>Fin.items().find(i=>i.name===nm).id", nm)

        # ============ stare dane i kopie: bez pola emer, bez migracji ============
        await pg.goto(U); await ev("localStorage.clear()")
        old={'version':1,'exp':[],'inc':[],'worth':{'items':[{'id':'w1','type':'a','name':'Konto stare','val':500},{'id':'w2','type':'a','name':'Lokata stara','val':700}],'hist':[]},
             'cats':{'mode':'default','custom':[]},'cush':{'monthly':100,'months':6,'items':[{'id':'k1','aid':'w2','pct':100}]},'goals':[],'inv':[],'invGoals':[]}
        await ev("d=>localStorage.setItem('mylife.fin.v1',JSON.stringify(d))", old); await pg.reload(); await w(300)
        chk('stare dane bez pola emer: wczytują się, emerytura pusta', await ev("Fin.emerComps().length")==0 and await ev("Fin.emerSum()")==0)
        chk('klucz localStorage bez zmian (mylife.fin.v1), stare pozycje i Poduszka nietknięte', await ev("Fin.items().length")==2 and await ev("Fin.cushComps().length")==1 and await ev("!!localStorage.getItem('mylife.fin.v1')"))
        r=await ev("d=>{try{Fin.checkData(d); Fin.importData(d); return Fin.exportData().emer}catch(e){return 'ERR '+e.message}}", old)
        chk('stara kopia bez emer: sprawdzenie i wczytanie bez błędu, emerytura pusta', r=={'items':[]}, r)
        await go('#/fin/ret')
        chk('pusty ekran Emerytura: tytuł, suma 0, „0,00% aktywów”, tekst pustej listy, dwa przyciski', 'Emerytura' in await txt('h1') and '0,00 zł' in await txt() and '0,00% aktywów' in await txt() and 'Brak składników. Dodaj pierwszy poniżej.' in await txt() and await n('[data-a=fenew]')==1 and await n('[data-a=felink]')==1)
        await go('#/fin')
        chk('„Funkcje”: pozycja Emerytura z „Brak składników” (po Inwestycjach), link #/fin/ret', await n('a.frowfn[href="#/fin/ret"]')==1 and 'Brak składników' in await txt('a.frowfn[href="#/fin/ret"]'))
        order=await ev("[...document.querySelectorAll('a.frowfn .t')].map(x=>x.textContent)")
        chk('kolejność w „Funkcjach”: Emerytura zaraz po Inwestycjach', order.index('Emerytura')==order.index('Inwestycje')+1, order)

        # ============ dane testowe ============
        await ev("""()=>{ Fin.importData({version:1,exp:[],inc:[],worth:{items:[],hist:[]},cats:{mode:'default',custom:[]},cush:{monthly:100,months:6,items:[]},goals:[],inv:[],invGoals:[]});
          Fin.addItem('a','Konto poduszki',20000); Fin.addItem('a','Cel aktywo',9300); Fin.addItem('a','Samochód',18000); Fin.addItem('a','Wolne',1000); Fin.addItem('l','Kredyt',300);
          Fin.cushLink(Fin.items().find(i=>i.name==='Konto poduszki').id,100);
          Fin.goalSave({name:'Mieszkanie',target:30000,saved:9300,aid:Fin.items().find(i=>i.name==='Cel aktywo').id}); }""")
        await go('#/fin/ret')

        # ============ fenew: nowy składnik (tworzy aktywo w Majątku) ============
        await tap('[data-a=fenew]')
        chk('okno „Nowy składnik”: nazwa i kwota, bez pola udziału; przycisk przyciemniony', await n('.modal [data-in=fin-ename]')==1 and await n('.modal [data-in=fin-eamt]')==1 and await n('.modal [data-in=fin-cpct]')==0 and await n('.modal .primary.dim')==1)
        await fill('[data-in=fin-ename]','IKE – obligacje'); await fill('[data-in=fin-eamt]','1,5,5')
        chk('zły zapis kwoty: komunikat „Kwota składnika”, ramka, zapis zablokowany', 'Kwota składnika: wpisz np. 1234' in await txt('.modal') and await n('.modal .fmtbad')==1 and await n('.modal .primary.dim')==1)
        await tap('[data-a=feaddsave]')
        chk('feaddsave przy złym zapisie nic nie dodaje', await ev("Fin.emerComps().length")==0 and await n('.modal')==1)
        await fill('[data-in=fin-eamt]','38500')
        chk('poprawna kwota: podgląd sumy po dodaniu i aktywny przycisk', 'Suma emerytury po dodaniu: 38 500,00 zł' in await txt('.modal') and await n('.modal .primary.dim')==0, await txt('.modal'))
        await tap('[data-a=feaddsave]')
        chk('feaddsave: okno zamknięte, składnik na liście, aktywo dodane w Majątku, wpis w historii', await n('.modal')==0 and await ev("Fin.emerComps().length")==1 and await ev("Fin.items().some(i=>i.name==='IKE – obligacje'&&i.val===38500)") and await ev("Fin.hist().some(h=>h.note.indexOf('Dodano aktywo: IKE – obligacje')>=0)"))
        t=await txt()
        chk('ekran: suma 38 500,00 zł, „1 składnik”, udział w aktywach z majątkiem brutto', '38 500,00 zł' in t and '1 składnik' in t and '% aktywów (majątku brutto: 86 800,00 zł)' in t, t[:200])
        chk('udział = suma ÷ aktywa (44,35%)', '44,35% aktywów' in t)
        await tap('[data-a=fenew]'); await tap('[data-a=feclose]')
        chk('feclose zamyka okno bez zmian', await n('.modal')==0 and await ev("Fin.emerComps().length")==1)

        # ============ felink: tylko wolne aktywa; fepick ============
        await tap('[data-a=felink]')
        names=await ev("[...document.querySelectorAll('.modal [data-a=fepick] span:first-child')].map(x=>x.textContent)")
        chk('„Składnik z Aktywów”: tylko aktywa spoza Poduszki, celów i emerytury', sorted(names)==['Samochód','Wolne'], names)
        chk('okno „z Aktywów” bez pola udziału; przycisk przyciemniony do wyboru', await n('.modal [data-in=fin-cpct]')==0 and await n('.modal .primary.dim')==1)
        await tap('[data-a=fepick][data-v="%s"]' % await ID('Samochód'))
        chk('fepick: zaznaczone aktywo, podgląd sumy, przycisk aktywny', await n('.modal .fchip.on')==1 and 'Suma emerytury po dodaniu: 56 500,00 zł' in await txt('.modal') and await n('.modal .primary.dim')==0, await txt('.modal'))
        await tap('[data-a=feaddsave]')
        chk('feaddsave z Aktywów: Samochód jest składnikiem, suma 56 500,00 zł', await ev("Fin.inEmer(Fin.items().find(i=>i.name==='Samochód').id)") and '56 500,00 zł' in await txt())

        # ============ reguła: jedno aktywo = jedno przeznaczenie ============
        r=await ev("""()=>{ const id=(n)=>Fin.items().find(i=>i.name===n).id, E=id('IKE – obligacje'), K=id('Konto poduszki'), G=id('Cel aktywo'), W=id('Wolne');
          const o={};
          o.linkCush=Fin.emerLink(K); o.linkGoal=Fin.emerLink(G); o.linkAgain=Fin.emerLink(E); o.linkFree=Fin.emerLink(W);
          Fin.emerRemove(Fin.emerComps().find(x=>x.a.id===W).k.id);
          Fin.cushLink(E,50); o.cushHasEmer=Fin.inCush(E);
          o.goalFree=Fin.goalFreeAssets(null).some(i=>i.id===E);
          const g=Fin.goalSave({name:'Próba',target:100,saved:5,aid:E}); o.goalAid=g.aid||null; Fin.goalRemove(g.id);
          o.emerFree=Fin.emerFreeAssets().map(i=>i.name).sort();
          return o; }""")
        chk('Emerytura nie przyjmie aktywa z Poduszki, celu ani już dodanego; wolne przyjmie', r['linkCush'] is False and r['linkGoal'] is False and r['linkAgain'] is False and r['linkFree'] is True, r)
        chk('Poduszka nie przyjmie aktywa emerytury; cel nie dostaje go jako wolnego ani nie wiąże się z nim', r['cushHasEmer'] is False and r['goalFree'] is False and r['goalAid'] is None, r)
        chk('wolne dla Emerytury: tylko aktywa spoza Poduszki, celów i emerytury', r['emerFree']==['Wolne'], r['emerFree'])
        await go('#/fin/cush'); await tap('[data-a=fclink]')
        chk('okno Poduszki „Składnik z Aktywów” nie pokazuje aktywów emerytury', 'IKE' not in await txt('.modal') and 'Samochód' not in await txt('.modal') and 'Wolne' in await txt('.modal'), await txt('.modal'))
        await tap('[data-a=fcclose]')
        await go('#/fin/worth')

        # ============ plakietka w Majątku, okno „Zaktualizuj” ============
        if await pg.locator('[data-a=fwsec][data-v=a]').get_attribute('aria-expanded')!='true': await tap('[data-a=fwsec][data-v=a]')
        badge=await ev("[...document.querySelectorAll('.wrow')].filter(r=>r.textContent.includes('IKE – obligacje')).map(r=>[...r.querySelectorAll('.fbadge')].map(b=>b.textContent+':'+b.className))")
        chk('plakietka „Emerytura” (fbadge ret) przy aktywie emerytury', badge and any('Emerytura:fbadge ret' in x for x in badge[0]), badge)
        chk('plakietki Poduszka i Cel bez zmian', await ev("[...document.querySelectorAll('.wrow')].some(r=>r.textContent.includes('Konto poduszki')&&r.querySelector('.fbadge:not(.goal):not(.ret)'))") and await ev("[...document.querySelectorAll('.wrow')].some(r=>r.textContent.includes('Cel aktywo')&&r.querySelector('.fbadge.goal'))"))
        await tap('[data-a=fwedit][data-id="%s"]' % await ID('IKE – obligacje'))
        chk('okno „Zaktualizuj”: ostrzeżenie o emeryturze przy zmianie kwoty', 'składnikiem emerytury – zmiana kwoty zaktualizuje też emeryturę' in await txt('.modal'))
        await tap('[data-a=fweditclose]')
        # „Usuń pozycję”: skutek dotyczący emerytury
        await tap('[data-a=fwedit][data-id="%s"]' % await ID('IKE – obligacje')); await tap('[data-a=fwremove]')
        t=await txt('.modal')
        chk('okno „Usunąć pozycję?”: skutek „zniknie ze składników emerytury”', 'Skutki usunięcia' in t and 'Pozycja zniknie ze składników emerytury. Suma emerytury się zmniejszy.' in t, t)
        await tap('[data-a=fweditclose]')
        await tap('[data-a=fwedit][data-id="%s"]' % await ID('Wolne')); await tap('[data-a=fwremove]')
        chk('pozycja bez powiązań: krótsze okno bez listy skutków (tekst bez zmian)', 'Pozycja nie jest składnikiem poduszki, nie ma powiązań ROI ani celu' in await txt('.modal') and 'Skutki usunięcia' not in await txt('.modal'))
        await tap('[data-a=fweditclose]')

        # ============ feedit / fesave / feremove ============
        await go('#/fin/ret')
        await tap('[data-a=feedit]')
        chk('feedit: okno składnika z kwotą, zapis nieaktywny bez zmiany, „Usuń z emerytury”', await n('.modal [data-in=fin-eamt]')==1 and await n('.modal .primary.dim')==1 and await n('[data-a=feremove]')==1)
        await fill('[data-in=fin-eamt]','40000,50')
        chk('podgląd: suma emerytury po zmianie', 'Suma emerytury po zmianie: 58 000,50 zł' in await txt('.modal'), await txt('.modal'))
        await tap('[data-a=fesave]')
        chk('fesave: kwota zapisana w Majątku (jedno źródło prawdy), wpis „Aktualizacja”, suma na ekranie', await ev("Fin.items().find(i=>i.name==='IKE – obligacje').val")==40000.5 and await ev("Fin.hist().some(h=>h.note.indexOf('Aktualizacja: IKE – obligacje')>=0)") and '58 000,50 zł' in await txt())
        await tap('[data-a=feedit]'); await fill('[data-in=fin-eamt]','12,345')
        chk('zły zapis w oknie edycji: komunikat i zablokowany zapis', 'Kwota składnika' in await txt('.modal') and await n('.modal .primary.dim')==1)
        await tap('[data-a=fesave]')
        chk('fesave przy złym zapisie nic nie zmienia', await ev("Fin.items().find(i=>i.name==='IKE – obligacje').val")==40000.5)
        await tap('[data-a=feclose]')
        before=await ev("Fin.items().length")
        await tap('[data-a=feedit]'); await tap('[data-a=feremove]')
        chk('feremove: bez pytania, składnik znika, aktywo zostaje w Majątku', await n('.modal')==0 and await ev("Fin.emerComps().length")==1 and await ev("Fin.items().length")==before and await ev("Fin.items().some(i=>i.name==='IKE – obligacje')"))
        chk('po usunięciu składnika aktywo znów jest wolne (bez plakietki)', await ev("Fin.emerFreeAssets().some(i=>i.name==='IKE – obligacje')"))

        # ============ Funkcje, Więcej, wyszukiwarka ============
        await go('#/fin')
        chk('„Funkcje”: Emerytura pokazuje sumę (Samochód 18 000,00 zł)', '18 000,00 zł' in await txt('a.frowfn[href="#/fin/ret"]'), await txt('a.frowfn[href="#/fin/ret"]'))
        await tap('[data-a=nbmore]')
        items=await ev("[...document.querySelectorAll('.nbsheet .nbsi span')].map(x=>x.textContent)")
        chk('arkusz „Więcej”: Poduszka, Cele finansowe, Inwestycje, Emerytura (na końcu)', items==['Poduszka','Cele finansowe','Inwestycje','Emerytura'], items)
        await tap('.nbsheet a[href="#/fin/ret"]')
        chk('z arkusza otwiera się Emerytura, „Więcej” zaznaczone', (await ev("location.hash"))=='#/fin/ret' and await n('.navbar .nbmore.on')==1)
        await go('#/search'); await pg.locator('#srchq').press_sequentially('emerytur'); await w(250)
        chk('wyszukiwarka: wpis „Emerytura” z opisem', 'Emerytura' in await txt() and 'Składniki z aktywów i suma emerytury' in await txt())
        await pg.locator('[data-a=srgo]', has_text='Składniki z aktywów i suma emerytury').first.tap(); await w(250)
        chk('wpis wyszukiwarki otwiera ekran Emerytura', (await ev("location.hash"))=='#/fin/ret' and await n('[data-a=fenew]')==1)

        # ============ „Płatność z”: dopisek o emeryturze ============
        # dopisek jest budowany w pay-from.js (okno wydatku); sprawdzenie na kodzie, bo okno wymaga pełnego przebiegu wydatku
        src=open(ROOT+'/pay-from.js',encoding='utf-8').read()
        chk('„Płatność z”: dopisek „Aktywo należy do Emerytury – zmiana dotknie też Emerytury.”', 'Aktywo należy do Emerytury – zmiana dotknie też Emerytury.' in src)

        # ============ usunięcie aktywa przez Majątek / Fin.removeItem czyści emeryturę ============
        r=await ev("""()=>{ const s=Fin.items().find(i=>i.name==='Samochód').id; Fin.removeItem(s); return [Fin.inEmer(s), Fin.emerComps().length, Fin.exportData().emer.items.length]; }""")
        chk('usunięcie aktywa usuwa je ze składników emerytury (bez śladów w danych)', r==[False,0,0], r)

        # ============ kopia: emer w eksporcie, wczytanie zachowuje ============
        r=await ev("""()=>{ const W=Fin.items().find(i=>i.name==='Wolne').id; Fin.emerLink(W); const d=Fin.exportData(); Fin.importData(JSON.parse(JSON.stringify(d))); return [Fin.exportData().emer.items.length, Fin.emerSum()]; }""")
        chk('kopia: emer eksportuje się i wczytuje, suma bez zmian', r==[1,1000], r)
        await pg.reload(); await w(300)
        chk('po przeładowaniu składnik emerytury zostaje (zapis w mylife.fin.v1)', await ev("Fin.emerComps().length")==1 and await ev("JSON.parse(localStorage.getItem('mylife.fin.v1')).emer.items.length")==1)

        # ============ Cele: miernik „Finanse · Emerytura” ============
        chk('Cele: źródło „Finanse · Emerytura” na liście, jednostka zł, bez wyboru elementu', await ev("Goals.SRC.finRetire")=='Finanse · Emerytura' and await ev("Goals.srcUnit('finRetire')")=='zł' and await ev("Goals.needsRef('finRetire')") is False)
        g=await ev("()=>Goals.upsert({name:'Emerytalny',status:'paused'}).goal.id")
        r=await ev("([g])=>{ const x=Goals.msSave(g,{name:'Zbierz',due:null,steps:[],meter:{type:'link',from:0,to:5000,unit:'zł',link:{src:'finRetire'}}}); return [x.ms.meter.cur, x.ms.done]; }",[g])
        chk('miernik z modułu: wartość = suma emerytury (1 000 zł), kamień niezaliczony', r==[1000,False], r)
        await ev("()=>{ const W=Fin.items().find(i=>i.name==='Wolne'); Fin.updateItem(W.id, 5000); }"); await w(100)
        await ev("()=>Goals.refresh()")
        r=await ev("([g])=>{ const m=Goals.get(g).ms[0]; return [m.meter.cur, m.done]; }",[g])
        chk('po zmianie kwoty w Majątku miernik odświeża się dokładnie i zalicza kamień po osiągnięciu progu', r==[5000,True], r)
        r=await ev("([g])=>Goals.msSave(g,{name:'Równe',due:null,steps:[],meter:{type:'link',from:3000,to:3000,unit:'zł',link:{src:'finRetire'}}})",[g])
        chk('równe „od” i „do” (3 000) przy sumie 5 000 zł: kierunek malejący (dir -1), jeszcze niezaliczony', 'err' not in r and r['ms']['meter']['dir']==-1 and r['ms']['done'] is False, r)
        await ev("()=>{ const k=Fin.emerComps()[0].k.id; Fin.emerRemove(k); }")
        r=await ev("([g])=>[Goals.readLink({src:'finRetire'}), Goals.msSave(g,{name:'Brak',due:null,steps:[],meter:{type:'link',from:100,to:100,unit:'zł',link:{src:'finRetire'}}})]",[g])
        chk('bez składników: brak wartości z modułu; przy równych „od” i „do” komunikat o braku wartości', r[0] is None and 'Brak wartości z modułu' in r[1].get('err',''), r)
        r=await ev("([g])=>{ const x=Goals.msSave(g,{name:'Różne',due:null,steps:[],meter:{type:'link',from:0,to:100,unit:'zł',link:{src:'finRetire'}}}); return [x.err||null, x.ms&&x.ms.meter.cur]; }",[g])
        chk('bez składników przy różnych „od” i „do”: zapis dozwolony, „obecnie” = „od”', r==[None,0], r)
        chk('brak błędów JS', not errs, errs)
        await b.close()
    srv.terminate()
    print('WYNIK', ok)
    if ok[1]: sys.exit(1)
asyncio.run(main())
