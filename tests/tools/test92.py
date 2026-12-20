# v78 (claude/spec/planer.md, finanse.md). Planer 1 – anulowanie i wyczyszczenie zegara; Planer 2 – kolory pól podzadań
#   w zadaniach z innych modułów; Planer 3 – limit 30 znaków i jedna linijka w widoku Dzień; Finanse 1 – kolejność
#   pozycji Majątku; Finanse 2 – zmiana nazwy. Zegar Androida jest atrapą: anulowanie = brak zdarzeń, wyczyszczenie =
#   pusta wartość z „input” i „change”. Dane zmyślone; test nie zależy od dnia tygodnia ani od daty.
from paths import ROOT, wait_port
import asyncio, subprocess, time, sys, json
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9016','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9016)
U='http://localhost:9016/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if (x!='' and not c) else '')

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        ctx=await b.new_context(viewport={'width':390,'height':844}, service_workers='block', locale='pl-PL')
        pg=await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script("window.__pick=0; HTMLInputElement.prototype.showPicker=function(){ window.__pick++; if(window.__nopicker) throw new Error('brak'); };")
        ev=pg.evaluate; w=lambda ms=150: pg.wait_for_timeout(ms)
        async def go(h): await pg.goto(U+h); await w(250)
        async def fresh():
            await pg.goto(U); await ev("localStorage.clear()"); await pg.reload(); await w(300)
        btn=lambda: pg.locator('[data-a=ftimeadd]').count()
        field=lambda: pg.locator('input.tminput').count()
        tile=lambda: pg.locator('[data-a=ftimepick]').count()   # v87: z godziną jest kafelek, nie pole
        saved=lambda i: ev("(i)=>Core.get(i).time", i)
        async def save(): await pg.click('[data-a=save]'); await w(300)

        # ---------- Planer 1: zadanie bez godziny ----------
        await fresh(); await go('#/plan'); await pg.click('[data-a=new]'); await w(250)
        await pg.fill('#tytul','Dentysta')
        await pg.click('[data-a=ftimeadd]'); await w()
        chk('dotknięcie otwiera zegar', await ev("window.__pick")==1)
        chk('anulowanie zegara: zostaje przycisk, bez pola', await btn()==1 and await field()==0)
        await pg.click('[data-a=ftimeadd]'); await w()
        chk('po anulowaniu zegar otwiera się ponownie', await ev("window.__pick")==2 and await btn()==1)
        await pg.fill('#godzina',''); await w()
        chk('wyczyszczenie bez godziny: zostaje przycisk, bez pola', await btn()==1 and await field()==0)
        await pg.fill('#godzina','17:30'); await w()
        chk('wybór godziny: kafelek z godziną, bez przycisku', await btn()==0 and await tile()==1 and await pg.input_value('#godzina')=='17:30')
        await pg.fill('#godzina',''); await w()
        chk('wyczyszczenie wybranej godziny: zostaje poprzednia', await tile()==1 and await pg.input_value('#godzina')=='17:30')
        await save()
        chk('zapis: godzina 17:30', await ev("Core.all()[0].time")=='17:30')
        tid=await ev("Core.all()[0].id")

        # ---------- Planer 1: zadanie z godziną i zadanie z Google ----------
        await go('#/task/'+tid)
        chk('edycja: kafelek z godziną od razu; anulowanie (brak zdarzeń) niczego nie zmienia', await tile()==1 and (await pg.inner_text('[data-a=ftimepick]')).strip()=='17:30')
        await pg.click('[data-a=ftimepick]'); await w(); chk('kafelek otwiera zegar', await ev("window.__pick")>=1 and await pg.input_value('#godzina')=='17:30')
        await pg.fill('#godzina',''); await w()
        chk('edycja: wyczyszczenie zostawia poprzednią godzinę', await pg.input_value('#godzina')=='17:30')
        await save(); chk('edycja: zapisana poprzednia godzina', await saved(tid)=='17:30')
        gid=await ev("()=>{ const t=Core.blankTask(Core.todayKey()); t.title='Z Google'; t.time='10:00'; t.g={id:'ev1', cal:'primary', src:'google'}; return Core.upsert(t).id; }")
        await ev("()=>{ window.GCal.fromCal = (t)=>!!(t && t.g); }")
        await ev("(i)=>{ location.hash='#/task/'+i; }", gid); await w(300)
        chk('Google: kafelek bez „Usuń godzinę”', await tile()==1 and await pg.locator('[data-a=ftimeclr]').count()==0)
        await pg.click('[data-a=ftimepick]'); await w(); await pg.fill('#godzina',''); await w()
        chk('Google: wyczyszczenie zostawia godzinę', await pg.input_value('#godzina')=='10:00')
        await save(); chk('Google: zapis z godziną 10:00', await saved(gid)=='10:00' and 'musi mieć godzinę' not in await pg.inner_text('body'))

        # bez showPicker pole pokazuje się od razu (jak dotąd)
        await go('#/plan'); await pg.click('[data-a=new]'); await w(250); await ev("window.__nopicker=1")
        await pg.click('[data-a=ftimeadd]'); await w()
        chk('bez zegara z kodu: pole widoczne od razu', await field()==1 and await btn()==0)

        # ---------- Planer 2 ----------
        await fresh()
        await ev("""()=>{ const k=Core.todayKey(), subs=()=>[{id:'s1',title:'jeden'},{id:'s2',title:'dwa'}];
          Settle.addDebt('recv','Ola',10,'obiad',k,k);
          const pl=Train.planUpsert({name:'Plan siłowy', ex:[], tags:[]}); Train.schedule(pl.id,k);
          Core.all().forEach(t=>{ t.subs=subs(); Core.upsert(t); });
          const own=Core.blankTask(k); own.title='Własne'; own.subs=subs(); Core.upsert(own);
          Core.all().forEach(t=>Core.toggleSub(t.id,k,'s1')); }""")
        ids=await ev("Core.all().map(t=>[t.title, t.id])")
        col="""(sel)=>[...document.querySelectorAll(sel)].map(e=>{const s=getComputedStyle(e); return [s.borderTopColor, s.backgroundColor];})"""
        await go('#/plan')
        for t,i in ids:
            await pg.click(f'.row-wrap[data-id="{i}"] .subtog'); await w()
        res={}
        for t,i in ids:
            main_c=(await ev(col, f'.row-wrap[data-id="{i}"] .row .check .box'))[0]
            sub_c=await ev(col, f'.row-wrap[data-id="{i}"] .subpanel .subchk .box')
            res[t]=(main_c, sub_c)
        own=res.pop('Własne')
        for t,(m,s) in res.items():
            chk(f'Dzień, {t[:14]}: niezaznaczone podzadanie w kolorze modułu', s[1][0]==m[0], (m,s))
            chk(f'Dzień, {t[:14]}: zaznaczone podzadanie wypełnione kolorem modułu', s[0][1]==m[0] and s[0][0]==m[0], (m,s))
        chk('zadanie własne: zaznaczone w kolorze Planu, niezaznaczone neutralne (v91: w Planie jeden kolor)', all(own[1][0][1]==m[0] and own[1][1][0]!=m[0] for m,_ in res.values()), own)
        for t,i in ids:
            if t=='Własne': continue
            await go('#/task/'+i) if not t.startswith('Plan') else await ev("(i)=>{ location.hash='#/task/'+i; }", i)
            await w(300)
            s=await ev(col, '.subcard .subchk .box')
            FM={'Odebrać':'rgb(82, 219, 149)','Plan':'rgb(177, 152, 255)'}[t.split()[0]]   # v91: formularz w kolorze swojego modułu, Dzień w kolorze Planu
            chk(f'formularz, {t[:14]}: kolor modułu', len(s)==2 and s[1][0]==FM and s[0][1]==FM, (res[t], s))

        # ---------- Planer 3 ----------
        await fresh(); await go('#/plan')
        chk('szybkie dodawanie: limit 30', await ev("document.getElementById('quick').maxLength")==30)
        await pg.click('#quick'); await pg.keyboard.type('a'*40); await pg.keyboard.press('Enter'); await w(250)
        chk('szybkie dodawanie: zapisane 30 znaków', await ev("Core.all().map(t=>t.title.length)")==[30])
        long='Tytuł z Kalendarza Google dłuższy niż trzydzieści znaków'
        lid=await ev("(L)=>{ const t=Core.blankTask(Core.todayKey()); t.title=L; t.time='10:00'; t.repeat.type='daily'; t.subs=[{id:'x',title:'pod'}]; return Core.upsert(t).id; }", long)
        chk('dłuższy tytuł zapisany z zewnątrz nie jest przycinany', await ev("(i)=>Core.get(i).title", lid)==long)
        await go('#/'); await go('#/plan')
        m=await ev("(i)=>{ const e=document.querySelector(`.row-wrap[data-id=\"${i}\"] .title`), s=getComputedStyle(e); return {h:e.getBoundingClientRect().height, cut:e.scrollWidth>e.clientWidth, o:s.textOverflow, ws:s.whiteSpace, lh:parseFloat(s.fontSize)}; }", lid)
        chk('widok Dzień: długi tytuł w jednej linijce z „…”', m['ws']=='nowrap' and m['o']=='ellipsis' and m['cut'] and m['h']<m['lh']*1.8, m)
        await ev("(i)=>{ location.hash='#/task/'+i; }", lid); await w(300)
        chk('formularz: limit 30', await ev("document.getElementById('tytul').maxLength")==30)
        await save()
        chk('dłuższy tytuł bez zmian → zapis przyjęty', await ev("(i)=>Core.get(i).title", lid)==long)
        due=await ev("()=>{ const k=Core.todayKey(); Settle.addDebt('recv','Ola Nowak',120,'obiad po pracy',k,k); return Core.all().find(t=>t.debt).title; }")
        chk('tytuł zwrotu z Rozliczeń nie jest skracany do 30', len(due)>30 and '(obiad po pracy)' in due, due)

        # ---------- Finanse 1 ----------
        await fresh()
        await ev("""()=>{ Fin.addItem('a','Konto',100); Fin.addItem('a','Lokata',200); Fin.addItem('l','Kredyt',50); Fin.addItem('a','Akcje',300); Fin.liabSync('dbt_ola','Ola',10); }""")
        names=lambda t: ev("(t)=>Fin.items().filter(i=>i.type===t).map(i=>i.name)", t)
        async def open_worth():
            await go('#/'); await go('#/fin/worth')
            for v in ('a','l'):
                if await pg.get_attribute(f'[data-a=fwsec][data-v={v}]','aria-expanded')!='true': await pg.click(f'[data-a=fwsec][data-v={v}]'); await w()
        async def drag(a_name, b_name):
            g=pg.locator(f'.wrow [aria-label="Zmień kolejność: {a_name}"]'); t=pg.locator(f'.wrow [aria-label="Zmień kolejność: {b_name}"]')
            await g.scroll_into_view_if_needed(); x=await g.bounding_box(); y=await t.bounding_box()
            await pg.mouse.move(x['x']+x['width']/2, x['y']+x['height']/2); await pg.mouse.down()
            await pg.mouse.move(y['x']+y['width']/2, y['y']+y['height']/2, steps=8); await pg.mouse.up(); await w(250)
        await open_worth()
        h0=await ev("Fin.hist().length")
        await drag('Akcje','Konto')
        chk('przeciągnięcie: Akcje na początek Aktywów', await names('a')==['Akcje','Konto','Lokata'], await names('a'))
        chk('Zobowiązania bez zmian', await names('l')==['Kredyt','Zobowiązanie: Ola'])
        chk('przeciągnięcie nie otwiera okna i nie dopisuje historii', await pg.locator('.modal').count()==0 and await ev("Fin.hist().length")==h0)
        await pg.focus('.wrow [aria-label="Zmień kolejność: Zobowiązanie: Ola"]'); await pg.keyboard.press('ArrowUp'); await w()
        chk('strzałka: „Zobowiązanie: Ola” przesuwa się jak inne', await names('l')==['Zobowiązanie: Ola','Kredyt'])
        await pg.keyboard.press('ArrowUp'); await w()
        chk('pierwsza pozycja nie wychodzi poza swoją sekcję', await names('l')==['Zobowiązanie: Ola','Kredyt'] and await names('a')==['Akcje','Konto','Lokata'])
        await ev("()=>{ Fin.liabSync('dbt_ola','Ola',20); Fin.addItem('a','Złoto',1); }")
        chk('zmiana kwoty z Rozliczeń zostawia miejsce', (await names('l'))[0]=='Zobowiązanie: Ola')
        chk('nowa pozycja na końcu sekcji', (await names('a'))[-1]=='Złoto')
        await ev("()=>{ Fin.liabSync('dbt_ola','Ola',0); Fin.liabSync('dbt_ola','Ola',5); }")
        chk('po spłacie i nowym długu pozycja na końcu', await names('l')==['Kredyt','Zobowiązanie: Ola'])
        await pg.reload(); await w(300)
        chk('kolejność zostaje po ponownym uruchomieniu', await names('a')==['Akcje','Konto','Lokata','Złoto'])
        data=await ev("Fin.exportData()")
        chk('bez nowych pól w pozycjach', all(sorted(i)==['id','name','type','val'] for i in data['worth']['items']))
        await ev("(d)=>{ Fin.importData(d); }", data)
        chk('kopia zachowuje kolejność', await names('a')==['Akcje','Konto','Lokata','Złoto'])

        # ---------- Finanse 2 ----------
        await fresh()
        await ev("""()=>{ Fin.addItem('a','Konto',100); Fin.addItem('a','Lokata',200); Fin.liabSync('dbt_ola','Ola',10);
          const d=Fin.exportData(); d.worth.hist.forEach(h=>h.d=Core.addDays(Core.todayKey(),-3));
          d.worth.hist.push({d:Core.addDays(Core.todayKey(),-2), net:190, note:'Starszy wpis'}); Fin.importData(d); }""")
        chart=lambda: ev("Fin.histDays().map(h=>[h.d,h.net])")
        c0=await chart()
        await open_worth()
        async def edit(name): await pg.click(f'.fitem[aria-label^="Zaktualizuj: {name},"]'); await w(250)
        nm='[data-in=fin-wrename]'; val='[data-in=fin-wedit]'; sv='[data-a=fweditsave]'
        await edit('Konto')
        chk('okno: pole nazwy z obecną nazwą, limit 40, zapis nieaktywny', await pg.input_value(nm)=='Konto' and await ev("document.querySelector('[data-in=fin-wrename]').maxLength")==40 and await pg.is_disabled(sv))
        await pg.fill(nm,'   '); await w()
        chk('pusta nazwa: zapis nieaktywny', await pg.is_disabled(sv))
        await pg.fill(nm,'Lokata'); await w()
        chk('powtórzona nazwa dozwolona', not await pg.is_disabled(sv))
        await pg.fill(nm,'Konto główne'); await pg.click(sv); await w(300)
        h=await ev("Fin.hist().slice(-1)[0]")
        chk('sama zmiana nazwy: wpis w historii', h['note']=='Zmiana nazwy: Konto → Konto główne' and h['kind']=='ren', h)
        chk('wykres i porównanie pomijają zmianę nazwy', await chart()==c0, (c0, await chart()))
        await pg.click('[data-a=fwsec][data-v=h]'); await w()
        t=await pg.inner_text('main')
        chk('„Wszystkie” pokazuje zmianę nazwy i stary wpis ze starą nazwą', 'Zmiana nazwy: Konto → Konto główne' in t and 'Dodano aktywo: Konto' in t, t[-600:])
        await pg.click('.fhfc:has-text("Konto główne")'); await w()
        t=await pg.inner_text('main')
        chk('filtr pod nową nazwą znajduje stare wpisy i zmianę nazwy', 'Dodano: 0,00 zł → 100,00 zł' in t and 'Zmiana nazwy: Konto → Konto główne' in t)
        await edit('Konto główne'); await pg.fill(nm,'ROR'); await pg.fill(val,'150'); await pg.click(sv); await w(300)
        notes=await ev("Fin.hist().slice(-2).map(h=>h.note)")
        chk('nazwa i wartość naraz: dwa wpisy', notes[0]=='Zmiana nazwy: Konto główne → ROR' and notes[1].startswith('Aktualizacja: ROR ('), notes)
        await edit('Zobowiązanie: Ola')
        chk('Zobowiązanie: pole nazwy zablokowane z dopiskiem', await pg.is_disabled(nm) and 'Imię zmienisz we wpisie' in await pg.inner_text('.modal'))
        await pg.fill(val,'30'); await pg.click(sv); await w(300)
        chk('Zobowiązanie: zmiana kwoty działa jak dotąd, nazwa bez zmian', await ev("Fin.items().find(i=>i.id==='dbt_ola').val")==30 and await ev("Fin.items().find(i=>i.id==='dbt_ola').name")=='Zobowiązanie: Ola')
        data=await ev("Fin.exportData()"); await ev("(d)=>{ Fin.importData(d); }", data)
        chk('kopia zachowuje nową nazwę', await ev("Fin.items()[0].name")=='ROR')
        chk('brak błędów JS', not errs, errs)
        await ctx.close(); await b.close()
try: asyncio.run(main())
except Exception:
    import traceback; traceback.print_exc(); chk('test przerwany wyjątkiem', False)
finally: srv.terminate()
print('WYNIK', ok); sys.exit(1 if ok[1] else 0)
