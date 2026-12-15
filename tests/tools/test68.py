# v68: testy zachowania do zmian N8–N11 w Finansach (zakres: claude/spec/finanse.md, punkt 9, N12). Dane zmyślone.
#   N8  – zły zapis kwoty w każdym polu: komunikat z nazwą pola pod polem, ramka, brak zapisu (w tym „1.000,50”)
#   N9  – „Usuń pozycję” w Majątku: potwierdzenie ze skutkami (Poduszka, ROI, cel, wydatki), „Anuluj” nic nie usuwa
#   N10 – notka w Planerze po zmianie trybu kategorii
#   N11 – granice dat: od 01.01.2000 do dziś
from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8968','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8968)
U='http://localhost:8968/'
SH=shots('68')
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')
HINT='wpisz np. 1234, 1234,5 albo 1234,56.'

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.wait_for_timeout(200)
        ev=pg.evaluate; w=lambda ms=120: pg.wait_for_timeout(ms)
        async def fresh():
            await ev("localStorage.clear()"); await pg.goto(U); await pg.reload(); await w(220)
        async def click(sel, ms=110): await pg.click(sel); await w(ms)
        async def go(h): await pg.goto(U+h); await w(160)
        async def sec(v):   # sekcje Majątku są domyślnie zwinięte
            if await pg.locator(f'[data-a=fwsec][data-v={v}]').get_attribute('aria-expanded')!='true': await click(f'[data-a=fwsec][data-v={v}]')
        msg=lambda key: ev("(k)=>{ const e=document.querySelector('.fmtmsg[data-fmtfor=\"'+k+'\"]'); return e ? e.textContent : null; }", key)
        cls=lambda key: ev("(k)=>document.querySelector('[data-in=\"'+k+'\"]').classList.contains('fmtbad')", key)
        async def bad(name, key, label, vals=('1.000,50','1,5,5','12,345'), hint=HINT, good='1000,50'):
            """Zły zapis: komunikat z nazwą pola, ramka; poprawny zapis je zdejmuje."""
            sel=f'[data-in={key}]'; okk=True; why=[]
            for v in vals:
                await pg.fill(sel, v); await w(40)
                m=await msg(key); c=await cls(key)
                if m!=f'{label}: {hint}' or not c: okk=False; why.append((v,m,c))
            for g in (good, good.split(',')[0]):
                await pg.fill(sel,g); await w(40)
                if await msg(key) is not None or await cls(key): okk=False; why.append((g,'komunikat nie zniknął'))
            chk(f'N8 {name}: komunikat „{label}: …” i ramka przy złym zapisie, znika przy poprawnym', okk, why)
            await pg.fill(sel,vals[0]); await w(40)   # zostawiamy zły zapis do sprawdzenia blokady zapisu

        # ============ N8: wydatek ============
        await fresh()
        await ev("Fin.addItem('a','Konto',1000)")
        await go('#/fin/exp'); await click('[data-a=faddopen]')
        await click('[data-a=fcatdd]'); await click('[data-a=faddcat]')
        await bad('wydatek','fin-amt','Kwota wydatku')
        n0=await ev("Fin.expenses().length")
        await click('[data-a=faddnow]')
        chk('N8 wydatek: zły zapis nie zapisuje wydatku, okno zostaje', await ev("Fin.expenses().length")==n0 and await pg.locator('#famt').count()==1)
        chk('N8 wydatek: po dotknięciu „Dodaj wydatek” ten sam komunikat w oknie', HINT in await pg.inner_text('.overlay'))
        await pg.fill('#famt','1000,50'); await w(50); await click('[data-a=faddnow]')
        e=await ev("Fin.expenses().map(x=>x.amt)")
        chk('N8 wydatek: poprawny zapis „1000,50” zapisuje 1000,50', e==[1000.5], e)

        # ============ N8: przychód ============
        await go('#/fin/result'); await click('[data-a=fraddopen]'); await click('[data-a=fraddcat][data-v=sal]')
        await bad('przychód','fin-iamt','Kwota przychodu')
        await click('[data-a=fraddsave]')
        chk('N8 przychód: zły zapis nie zapisuje przychodu', await ev("Fin.incomes().length")==0)
        await pg.fill('[data-in=fin-iamt]','3000'); await w(50); await click('[data-a=fraddsave]')
        chk('N8 przychód: poprawny zapis działa', await ev("Fin.incomes().map(x=>x.amt)")==[3000])

        # ============ N8: Planer ============
        await go('#/fin/plan')
        cat=await ev("Fin.activeCats()[0]"); ym=await ev("Core.todayKey().slice(0,7)")
        inp=f'[data-in=fin-plan][data-cat="{cat["id"]}"]'
        await pg.fill(inp,'1.000'); await w(40)
        chk('N8 Planer: ramka na żywo przy złym zapisie', await pg.locator(inp).evaluate("e=>e.classList.contains('fmtbad')"))
        await pg.locator(inp).dispatch_event('change'); await w(150)
        t=await pg.inner_text('[role=status]')
        chk('N8 Planer: komunikat z nazwą kategorii, plan nie zapisany', t==f'Plan kategorii „{cat["name"]}”: {HINT}' and await ev("Object.keys(Fin.planMonth(Core.todayKey().slice(0,7))).length")==0, t)
        await pg.fill(inp,'450,5'); await pg.locator(inp).dispatch_event('change'); await w(150)
        chk('N8 Planer: poprawny zapis „450,5” zapisuje plan', await ev("([m,c])=>Fin.planMonth(m)[c]",[ym,cat['id']])==450.5)

        # ============ N8: Poduszka ============
        await go('#/fin/cush'); await click('[data-a=fcgoal]')
        await bad('Poduszka – kwota miesięczna','fin-cm','Kwota miesięczna')
        await click('.modal .primary')
        chk('N8 Poduszka: zły zapis nie ustawia celu', await ev("Fin.cush().monthly")==0 or await ev("Fin.cush().monthly")==undefined)
        await pg.fill('[data-in=fin-cm]','7000,5'); await w(40); await click('[data-a=fcgoalsave]')
        chk('N8 Poduszka: poprawny zapis „7000,5” ustawia cel', await ev("Fin.cush().monthly")==7000.5)
        await click('[data-a=fcnew]')
        await pg.fill('[data-in=fin-cname]','Lokata')
        await bad('Poduszka – kwota składnika','fin-camt','Kwota składnika')
        await bad('Poduszka – udział','fin-cpct','Udział (%)',vals=('1.000','1,5,5','5.,5'),hint='wpisz np. 50 albo 33,5.', good='50,5')
        n0=await ev("Fin.cushComps().length"); await click('[data-a=fcaddsave]')
        chk('N8 Poduszka: zły zapis nie dodaje składnika', await ev("Fin.cushComps().length")==n0)
        await pg.fill('[data-in=fin-camt]','1000,5'); await pg.fill('[data-in=fin-cpct]','100'); await w(50); await click('[data-a=fcaddsave]')
        chk('N8 Poduszka: poprawny składnik dodany (kwota 1000,5)', await ev("Fin.cushComps().map(x=>x.a.val)")==[1000.5])

        # ============ N8: cel finansowy ============
        await go('#/fin/goals'); await click('[data-a=fgnew]'); await pg.fill('[data-in=fin-gname]','Wakacje')
        await bad('cel – kwota docelowa','fin-gtarget','Kwota docelowa')
        await pg.fill('[data-in=fin-gtarget]','5000')
        await bad('cel – odłożono','fin-gsaved','Odłożono')
        n0=await ev("Fin.goals().length"); await click('[data-a=fgsave]')
        chk('N8 cel: zły zapis „odłożono” nie dodaje celu', await ev("Fin.goals().length")==n0)
        await pg.fill('[data-in=fin-gsaved]','100,25'); await w(50)
        await pg.fill('[data-in=fin-gtarget]','5.000'); await w(50); await click('[data-a=fgsave]')
        chk('N8 cel: zły zapis „kwota docelowa” nie dodaje celu', await ev("Fin.goals().length")==n0)
        await pg.fill('[data-in=fin-gtarget]','5000'); await w(50); await click('[data-a=fgsave]')
        g=await ev("Fin.goals().map(x=>[x.target,x.saved])")
        chk('N8 cel: poprawny zapis', g==[[5000,100.25]], g)

        # ============ N8: inwestycja ============
        await go('#/fin/inv'); await click('[data-a=fvnew]')
        await bad('inwestycja','fin-vamt','Kwota inwestycji')
        await click('[data-a=fvdd]'); await click('.fddopt'); await w(60)
        n0=await ev("Fin.invs().length"); await click('[data-a=fvsave]')
        chk('N8 inwestycja: zły zapis nie dodaje wpłaty', await ev("Fin.invs().length")==n0)
        await pg.fill('[data-in=fin-vamt]','250'); await w(50); await click('[data-a=fvsave]')
        chk('N8 inwestycja: poprawny zapis', await ev("Fin.invs().map(x=>x.amt)")==[250], await ev("Fin.invs().map(x=>x.amt)"))

        # ============ N8: Majątek (nowa pozycja, aktualizacja) i ROI ============
        await go('#/fin/worth'); await click('[data-a=fwaddopen]'); await pg.fill('[data-in=fin-wname]','Sejf')
        await bad('Majątek – nowa pozycja','fin-wval','Wartość pozycji')
        chk('N8 Majątek: zły zapis blokuje „Dodaj pozycję”', await pg.locator('[data-a=fwaddsave]').is_disabled())
        await click('[data-a=fwaddclose]')
        aid=await ev("Fin.items().find(i=>i.name==='Konto').id")
        await sec('a'); await click(f'[data-a=fwedit][data-id="{aid}"]')
        await bad('Majątek – aktualizacja','fin-wedit','Nowa wartość')
        chk('N8 Majątek: zły zapis blokuje „Zapisz aktualizację”, podgląd nie powtarza komunikatu', await pg.locator('[data-a=fweditsave]').is_disabled() and (await ev("document.querySelector('[data-pv]').textContent"))=='')
        await click('[data-a=fweditclose]')
        await ev("(a)=>Fin.retSave({aid:a,goals:['etf']})",aid)
        await go('#/fin/inv'); await click('[data-a=fvtab][data-v=roi]'); await click('[data-a=fvrdedit]')
        await bad('ROI','fin-rdval','Wartość aktywa')
        chk('N8 ROI: zły zapis blokuje „Zapisz”, wartość aktywa bez zmian', await ev("Fin.items().find(i=>i.name==='Konto').val")==1000)
        await click('[data-a=fvrdsave]')
        chk('N8 ROI: dotknięcie „Zapisz” przy złym zapisie nic nie zmienia', await ev("Fin.items().find(i=>i.name==='Konto').val")==1000)
        await pg.fill('[data-in=fin-rdval]','1200,5'); await w(50); await click('[data-a=fvrdsave]')
        chk('N8 ROI: poprawny zapis zmienia wartość aktywa w Majątku', await ev("Fin.items().find(i=>i.name==='Konto').val")==1200.5)

        # ============ N9: usuwanie pozycji Majątku ============
        await fresh()
        r=await ev("""()=>{ const T=Core.todayKey(), c=Fin.activeCats()[0];
          const full=Fin.addItem('a','Konto pełne',5200), plain=Fin.addItem('a','Gotówka',340), debt=Fin.addItem('l','Pożyczka',900);
          Fin.cushLink(full.id,100); Fin.retSave({aid:full.id,goals:['etf']});
          Fin.goalSave({name:'Wakacje',target:8000,saved:5200,aid:full.id});
          Fin.addExpenses([{date:T,desc:'A',amt:10,cat:c.id,from:full.id},{date:T,desc:'B',amt:20,cat:c.id,from:full.id},{date:T,desc:'C',amt:5,cat:c.id,from:full.id}]);
          return {full:full.id, plain:plain.id, debt:debt.id}; }""")
        await go('#/fin/worth'); await sec('a'); await sec('l'); await click(f'[data-a=fwedit][data-id="{r["full"]}"]'); await click('[data-a=fwremove]')
        txt=await pg.inner_text('.modal')
        chk('N9 okno: tytuł z nazwą pozycji i wartością', 'Usunąć pozycję „Konto pełne”?' in txt and 'Wartość: 5 165,00 zł' in txt, txt[:120])
        chk('N9 okno: skutek – składnik Poduszki, udziały nieprzeliczane', 'zniknie ze składników poduszki bezpieczeństwa' in txt and 'nie zostaną przeliczone' in txt)
        chk('N9 okno: skutek – powiązanie ROI', 'Pozycja zniknie z powiązań ROI.' in txt)
        chk('N9 okno: skutek – cel finansowy zostaje z ostatnią kwotą', 'Cel finansowy „Wakacje” zostanie z ostatnią kwotą, bez powiązania z tym aktywem.' in txt)
        chk('N9 okno: skutek – 3 wydatki z dopiskiem, bez zwrotu', '3 wydatki zapłacone z tego aktywa zostaną z dopiskiem „aktywo usunięte”, bez zwrotu kwoty.' in txt, txt)
        chk('N9 samo „Usuń pozycję” nic nie usuwa (pyta)', await ev("Fin.items().length")==3)
        await click('[data-a=fweditclose]')
        chk('N9 „Anuluj” zamyka okno i niczego nie usuwa', await ev("Fin.items().length")==3 and await pg.locator('.modal').count()==0)
        await click(f'[data-a=fwedit][data-id="{r["full"]}"]'); await click('[data-a=fwremove]'); await click('[data-a=fwremoveitem]')
        st=await ev("""(id)=>({items:Fin.items().map(i=>i.name), cush:Fin.cushComps().length, roi:Fin.retLinks().length, goal:Fin.goals().map(g=>[g.name,g.saved,g.aid||null]),
          exp:Fin.expenses().map(e=>e.amt).sort((x,y)=>x-y), gone:Fin.expenses().every(e=>{const s=Fin.payState(e); return s && s.gone}), last:Fin.hist().slice(-1)[0].note, net:Fin.net()})""", r['full'])
        chk('N9 po potwierdzeniu: pozycja usunięta, zostają pozostałe', st['items']==['Gotówka','Pożyczka'], st['items'])
        chk('N9 skutki: znika z Poduszki i z powiązań ROI', st['cush']==0 and st['roi']==0, st)
        chk('N9 skutki: cel zostaje z ostatnią kwotą, bez powiązania', st['goal']==[['Wakacje',5165,None]], st['goal'])
        chk('N9 skutki: wydatki zostają w pełnej kwocie z oznaczeniem „aktywo usunięte”, bez zwrotu', st['exp']==[5,10,20] and st['gone'], st)
        chk('N9 historia majątku: wpis „Usunięto pozycję: …”', st['last']=='Usunięto pozycję: Konto pełne', st['last'])
        await click(f'[data-a=fwedit][data-id="{r["plain"]}"]'); await click('[data-a=fwremove]')
        txt=await pg.inner_text('.modal')
        chk('N9 pozycja bez powiązań: okno bez listy skutków', 'Usunąć pozycję „Gotówka”?' in txt and 'nie jest składnikiem poduszki' in txt and 'Skutki usunięcia' not in txt, txt)
        await click('[data-a=fwremoveitem]')
        chk('N9 pozycja bez powiązań: usunięta po potwierdzeniu', await ev("Fin.items().map(i=>i.name)")==['Pożyczka'])
        await click(f'[data-a=fwedit][data-id="{r["debt"]}"]'); await click('[data-a=fwremove]')
        txt=await pg.inner_text('.modal')
        chk('N9 zobowiązanie: też pyta, bez zdań o poduszce i ROI', 'Usunąć pozycję „Pożyczka”?' in txt and 'poduszk' not in txt and 'ROI' not in txt, txt)
        await click('[data-a=fweditclose]')

        # ============ N10: notka w Planerze ============
        await fresh()
        await ev("""()=>{ const T=Core.todayKey(), d=Fin.activeCats()[0];
          Fin.addExpenses([{date:T,desc:'Z domyślnej',amt:50,cat:d.id}]);
          Fin.addCustomCat('Moje', null); Fin.setCatMode('custom'); }""")
        note=lambda: ev("(()=>{ const e=document.querySelector('.fpnote'); return e ? e.textContent : null; })()")
        await go('#/fin/plan')
        n=await note()
        chk('N10 tryb „Własne”, wydatek z kategorii domyślnej: notka o trybie „Domyślne”', n=='Wydatki z trybu „Domyślne” są w „Pozostałe”. Ich plany wrócą, gdy przełączysz kategorie z powrotem na „Domyślne”.', n)
        chk('N10 notka stoi pod wierszem „Pozostałe”', await ev("(()=>{ const l=document.querySelector('.fplist'), n=document.querySelector('.fpnote'); return !!l && !!n && l.nextElementSibling===n && l.lastElementChild.dataset.locked==='1'; })()"))
        await click('[data-a=fpscope][data-v=year]')
        chk('N10 widok Rok: notka też jest (są wydatki w roku)', await note() is not None)
        await click('[data-a=fpscope][data-v=month]'); await click('[data-a=fpprev]')
        chk('N10 miesiąc bez wydatków: brak notki', await note() is None)
        await click('[data-a=fpnext]')
        await ev("Fin.setCatMode('default')"); await ev('App.render()'); await w()
        chk('N10 tryb „Domyślne”, wszystkie wydatki z kategorii domyślnych: brak notki', await note() is None)
        await ev("""()=>{ const T=Core.todayKey(), c=Fin.customCats()[0]; Fin.addExpenses([{date:T,desc:'Z własnej',amt:7,cat:c.id}]); }""")
        await ev('App.render()'); await w(); n=await note()
        chk('N10 tryb „Domyślne”, wydatek z własnej kategorii: notka o trybie „Własne”', n=='Wydatki z trybu „Własne” są w „Pozostałe”. Ich plany wrócą, gdy przełączysz kategorie z powrotem na „Własne”.', n)
        await ev("Fin.setCatMode('custom')")
        await ev("Fin.removeCustomCat(Fin.customCats()[0].id)")
        await ev("(()=>{ Fin.expenses().filter(e=>e.desc==='Z domyślnej').forEach(e=>Fin.removeExpense(e.id)); })()")
        await ev('App.render()'); await w()
        chk('N10 same wydatki „Bez kategorii” (usunięta własna): brak notki', await note() is None and await pg.locator('.fprow[data-locked="1"]').count()==1)

        # ============ N11: granice dat ============
        await fresh()
        await ev("Fin.addItem('a','Konto',100)")
        await go('#/fin/exp'); await click('[data-a=faddopen]'); await click('[data-a=fcalopen][data-c=add]')
        await ev("()=>{ for (let i=0;i<400;i++){ const b=document.querySelector('[data-a=fcalnav][data-d=\"-1\"]'); if(!b||b.disabled) break; b.click(); } }")
        await w(120)
        title=await ev("document.querySelector('.dcal .navrow div').textContent")
        chk('N11 wydatek: kalendarz zatrzymuje się na styczniu 2000', 'Styczeń 2000' in title or 'styczeń 2000' in title.lower(), title)
        chk('N11 wydatek: przycisk „Poprzedni miesiąc” nieaktywny', await pg.locator('[data-a=fcalnav][data-d="-1"]').is_disabled())
        chk('N11 wydatek: 01.01.2000 do wyboru', await pg.locator('[data-a=fcal][data-k="2000-01-01"]').count()==1)
        await click('[data-a=fcal][data-k="2000-01-01"]')
        chk('N11 wydatek: wybrana data 01.01.2000', '01.01.2000' in await pg.inner_text('[data-a=fcalopen][data-c=add]'))
        await ev("localStorage.clear()")
        await fresh(); await ev("Fin.addExpenses([{date:'1999-05-04',desc:'Stary',amt:9,cat:Fin.activeCats()[0].id}])")
        await go('#/fin/exp'); await ev("()=>{ for (let i=0;i<400;i++){ const b=document.querySelector('[data-a=felm][data-d=\"-1\"],[data-a=fenav][data-d=\"-1\"]'); if(!b) break; b.click(); } }")
        chk('N11 istniejący wpis sprzed 2000 pozostaje w danych bez zmian', await ev("Fin.expenses().map(e=>e.date)")==['1999-05-04'])
        # przychód i inwestycje: granice przekazywane do wyboru daty
        await go('#/fin/result'); await click('[data-a=fraddopen]')
        await ev("()=>{ window._dp=[]; App.datePick=(o)=>{ window._dp.push([o.min,o.max]); }; }")
        await click('[data-a=frdate]'); T=await ev("Core.todayKey()")
        chk('N11 przychód: wybór daty od 2000-01-01 do dziś', await ev("window._dp.slice(-1)[0]")==['2000-01-01',T], await ev("window._dp"))
        await click('[data-a=fraddclose]'); await go('#/fin/inv')
        await ev("()=>{ window._dp=[]; App.datePick=(o)=>{ window._dp.push([o.min,o.max]); }; }")
        await click('[data-a=fvnew]'); await click('[data-a=fvdate]')
        chk('N11 wpłata inwestycyjna: wybór daty od 2000-01-01 do dziś', await ev("window._dp.slice(-1)[0]")==['2000-01-01',T], await ev("window._dp"))
        await click('[data-a=fvclose]'); await click('[data-a=fvmode][data-v=f]')
        await ev("()=>{ window._dp=[]; }")
        if await pg.locator('[data-a=fvfrom]').count(): await click('[data-a=fvfrom]'); chk('N11 statystyki inwestycji („Od daty”): od 2000-01-01', await ev("window._dp.slice(-1)[0]")==['2000-01-01',T], await ev("window._dp"))
        else: chk('N11 statystyki inwestycji: przycisk „Od daty” dostępny', False)
        await click('[data-a=fvtab][data-v=hist]'); await click('[data-a=fvhmode][data-v=f]')
        await ev("()=>{ window._dp=[]; }")
        if await pg.locator('[data-a=fvhfrom]').count(): await click('[data-a=fvhfrom]'); chk('N11 historia wpłat („Od daty”): od 2000-01-01', await ev("window._dp.slice(-1)[0]")==['2000-01-01',T], await ev("window._dp"))
        else: chk('N11 historia wpłat: przycisk „Od daty” dostępny', False)

        chk('brak błędów JS', not errs, errs)
        await b.close()
    print('\nWYNIK', ok)

asyncio.run(main()); srv.terminate()
