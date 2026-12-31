# v66: N3 (podzadania z innych terminów po wyłączeniu powtarzania i zmianie daty) i N4 (data powstania a termin zwrotu). Dane zmyślone.
from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys
from datetime import datetime
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8966','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8966)
U='http://localhost:8966/'
SH=shots('66')
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

# Cykl codzienny od dziś (T) z podzadaniami każdego rodzaju. Odhaczone: „wspólne” dziś, „tylko wczoraj” wczoraj.
MAKE = """(title)=>{ const T=Core.todayKey(), D=n=>Core.addDays(T,n);
  const d=Core.blankTask(D(-3)); d.title=title; d.repeat.type='daily'; const id=Core.upsert(d).id;
  const add=(n,s,k)=>Core.addSub(id,n,s,k).id;
  const common=add('wspólne'); const gone=add('usunięte z całego cyklu');
  add('tylko dziś','day',T); const y=add('tylko wczoraj','day',D(-1)); add('tylko za 3 dni','day',D(3));
  const fr=add('od za 2 dni'); Core.get(id).subs.find(x=>x.id===fr).from=D(2);
  const h=add('ukryte dziś');
  Core.toggleSub(id,D(-1),y);
  Core.removeSub(id,gone,T);                       // „Z całego cyklu” od dziś
  const t=Core.get(id); t.date=T; Core.upsert(t);   // początek cyklu = dziś
  Core.hideSub(id,T,h);                            // „Tylko z tego dnia”
  Core.toggleSub(id,T,common);
  return id; }"""
ALL = ['wspólne','tylko dziś','tylko wczoraj','tylko za 3 dni','od za 2 dni']
OTHER = ['tylko wczoraj','tylko za 3 dni','od za 2 dni']
NAMES = "(i)=>(Core.get(i).subs||[]).map(x=>x.title)"
VIS = "([i,k])=>Core.subsFor(Core.get(i),k).map(x=>x.title)"
# odhaczenia: {dzień: [tytuły]}
TICKS = "(i)=>{ const t=Core.get(i), n=Object.fromEntries(t.subs.map(x=>[x.id,x.title])); return Object.fromEntries(Object.entries(t.subDone||{}).map(([k,v])=>[k,Object.keys(v).map(s=>n[s]||'?').sort()])); }"
RAW = "(i)=>JSON.stringify((({subs,subDone,subHide,done,date})=>({subs,subDone,subHide,done,date}))(Core.get(i)))"

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.clock.set_fixed_time(datetime(2026,12,15,12,0))   # stała data: wynik nie zależy od dnia uruchomienia
        await pg.goto(U); await pg.wait_for_timeout(200)
        ev=pg.evaluate
        w=lambda ms=120: pg.wait_for_timeout(ms)
        async def fresh():
            await ev("localStorage.clear()"); await pg.goto(U); await pg.reload(); await w(220)
        async def click(sel, ms=120): await pg.click(sel); await w(ms)
        day=lambda n: ev(f"Core.addDays(Core.todayKey(),{n})")
        names=lambda i: ev(NAMES,i)
        vis=lambda i,k: ev(VIS,[i,k])
        ticks=lambda i: ev(TICKS,i)
        raw=lambda i: ev(RAW,i)
        async def show_day(k):
            await pg.goto(U+'#/plan/day'); await w(); await ev("(k)=>{ App.S.sel=k; App.render(); }", k); await w()
        async def open_task(i,k):
            await show_day(k); await click(f'[data-a=edit][data-id="{i}"][data-k="{k}"]')
        async def goto_month(k):   # strzałkami do miesiąca z dniem k
            for _ in range(14):
                if await pg.locator(f'[data-a=dppick][data-k="{k}"]').count(): return
                first=await pg.locator('[data-a=dppick]').first.get_attribute('data-k')
                await click(f'[data-a=dpnav][data-d="{1 if k>first else -1}"]')
        async def pick_date(k):
            await click('[data-a=fdate]'); await goto_month(k); await click(f'[data-a=dppick][data-k="{k}"]')
        async def set_repeat(v):
            await click('[data-a=replist]'); await click(f'[data-a=reppick][data-v={v}]')
        form_subs=lambda: ev("[...document.querySelectorAll('.subcard .st')].map(e=>e.textContent)")
        async def swipe_left(i):
            box=await pg.locator(f'.row-wrap[data-id="{i}"] .row').bounding_box()
            x,y=box['x']+box['width']/2, box['y']+box['height']/2
            await pg.mouse.move(x,y); await pg.mouse.down(); await pg.mouse.move(x-150,y,steps=10); await pg.mouse.up(); await w(350)

        # ================= N3 – wyłączenie powtarzania, potem zmiana daty w formularzu =================
        await fresh()
        Y,T,M,D2,D3,D5=[await day(o) for o in (-1,0,1,2,3,5)]
        a=await ev(MAKE,'Wyjazd')
        chk('dane wyjściowe', await names(a)==['wspólne','usunięte z całego cyklu','tylko dziś','tylko wczoraj','tylko za 3 dni','od za 2 dni','ukryte dziś'], await names(a))
        await open_task(a,T); await set_repeat('none'); await click('[data-a=save]')
        chk('po wyłączeniu powtarzania: nic nie znika z danych', len(await names(a))==7 and await ev("(i)=>Core.get(i).repeat.type",a)=='none')
        await open_task(a,T); await pick_date(M); await click('[data-a=save]')
        chk('N3 zmiana daty: zostają podzadania z innych terminów; usunięte przez użytkownika jak dotąd znikają', await names(a)==ALL, await names(a))
        chk('na nowym dniu widać te same co przed zmianą', await vis(a,M)==['wspólne','tylko dziś'], await vis(a,M))
        t=await ticks(a)
        chk('odhaczenia przeszły na nowy dzień, a ukrytego zostały przy jego dniu', t=={M:['wspólne'],Y:['tylko wczoraj']}, t)
        await show_day(M); await click(f'.subtog[data-s*="|{a}|"]')
        txt=await pg.inner_text('main')
        chk('widok Dzień: licznik 1/2, bez zachowanych podzadań', '1/2' in txt and not any(n in txt for n in OTHER), txt)
        await open_task(a,M)
        chk('formularz: tylko widoczne', await form_subs()==['wspólne','tylko dziś'] and 'wykonane 1 z 2' in (await pg.inner_text('.subcard .cnt')).lower(), await form_subs())
        await pg.screenshot(path=SH+'n3-form.png')

        # ---- nowa data = dzień ukrytego podzadania: nie pokazuje się (decyzja 06.12.2026) ----
        await pick_date(D3); await click('[data-a=save]')
        chk('N3 przeniesienie na dzień podzadania: nadal ukryte', await vis(a,D3)==['wspólne','tylko dziś'] and await names(a)==ALL, [await vis(a,D3), await names(a)])
        await open_task(a,D3)
        chk('N3 formularz w tym dniu bez ukrytych', await form_subs()==['wspólne','tylko dziś'], await form_subs())
        await pick_date(D5); await click('[data-a=save]')
        chk('N3 kolejna zmiana daty: dane dalej komplet', await names(a)==ALL and await vis(a,D5)==['wspólne','tylko dziś'], await names(a))
        await ev("([i,k])=>Core.toggleDone(i,k)",[a,D5])
        chk('pole wyboru zadania odhacza tylko widoczne', (await ticks(a))=={D5:['tylko dziś','wspólne'],Y:['tylko wczoraj']}, await ticks(a))
        await ev("([i,k])=>Core.toggleDone(i,k)",[a,D5])

        # ---- kopia: eksport i wczytanie zachowują ukryte ----
        await ev("(()=>{ const x=JSON.parse(JSON.stringify(Core.exportData())); Core.wipe(); Core.importData(x); })()")
        chk('N3 kopia danych zachowuje podzadania i ich ukrycie', await names(a)==ALL and await vis(a,D3)==['wspólne','tylko dziś'], await names(a))

        # ---- przywrócenie powtarzania: wracają na swoje terminy ----
        # („tylko dziś” było widoczne w przenoszonym terminie, więc od przeniesienia jest zwykłym podzadaniem – jak przed v66)
        await open_task(a,D5); await pick_date(T); await click('[data-a=save]')
        await open_task(a,T); await set_repeat('daily'); await click('[data-a=save]')
        chk('N3 po przywróceniu: dziś', await vis(a,T)==['wspólne','tylko dziś'], await vis(a,T))
        chk('N3 po przywróceniu: za 2 dni wraca „od dnia”', await vis(a,D2)==['wspólne','tylko dziś','od za 2 dni'], await vis(a,D2))
        chk('N3 po przywróceniu: za 3 dni wraca podzadanie z jednego dnia', await vis(a,D3)==['wspólne','tylko dziś','tylko za 3 dni','od za 2 dni'], await vis(a,D3))
        chk('N3 po przywróceniu: znacznik ukrycia usunięty z danych', await ev("(i)=>Core.get(i).subs.every(x=>!('off' in x))",a))
        # po przywróceniu i ponownym wyłączeniu (początek za 3 dni) obowiązują te same reguły co przed v66
        await ev("([i,k])=>{ const t=Core.get(i); t.date=k; Core.upsert(t); t.repeat.type='none'; Core.upsert(Core.get(i)); }",[a,D3])
        chk('N3 ponowne wyłączenie w dniu podzadania: widoczne w tym dniu', await vis(a,D3)==['wspólne','tylko dziś','tylko za 3 dni','od za 2 dni'], await vis(a,D3))

        # ================= N3 – „Przełóż” i „Cofnij” =================
        await fresh()
        c=await ev(MAKE,'Porządki')
        await open_task(c,T); await set_repeat('none'); await click('[data-a=save]')
        await show_day(T); before=await raw(c)
        await swipe_left(c); await click('[data-a=sok]')
        chk('N3 „Przełóż” na jutro: dane z innych terminów zostają', await names(c)==ALL and await ev("(i)=>Core.get(i).date",c)==M and await vis(c,M)==['wspólne','tylko dziś'], [await names(c), await vis(c,M)])
        await click('[data-a=undo]')
        chk('N3 „Cofnij” przywraca dokładnie stan sprzed przełożenia', await raw(c)==before, [before, await raw(c)])
        await ev("([i,k,to])=>{ Core.moveOccurrence(i,k,to); }",[c,T,Y])
        t=await ticks(c)
        chk('N3 przeniesienie na dzień z odhaczeniem ukrytego: oba zapisy zostają', t=={Y:['tylko wczoraj','wspólne']}, t)
        await ev("([i,k,to])=>{ Core.moveOccurrence(i,k,to); }",[c,Y,M])
        t=await ticks(c)
        chk('N3 dalsze przeniesienie: odhaczenie ukrytego zostaje przy swoim dniu', t=={M:['wspólne'],Y:['tylko wczoraj']}, t)

        # ---- zmiana terminu zwrotu we wpisie (ta sama funkcja przenoszenia) ----
        await fresh()
        eid=await ev(f"Settle.addDebt('recv','Zenek',40,'bilet',Core.todayKey(),'{M}').id")
        tid=await ev("Core.all().find(t=>t.debt).id")
        await ev("([i,T,D3])=>{ const t=Core.get(i); t.repeat.type='daily'; Core.upsert(t); Core.addSub(i,'wspólne'); Core.addSub(i,'inny termin','day',D3); const u=Core.get(i); u.repeat.type='none'; Core.upsert(u); }",[tid,T,D3])
        await ev(f"Settle.updateDebt({eid},{{due:'{D5}'}})")
        chk('N3 zmiana „Zwrot do” we wpisie: podzadanie z innego terminu zostaje', await names(tid)==['wspólne','inny termin'] and await vis(tid,D5)==['wspólne'], await names(tid))

        # ================= N4 – kalendarz daty powstania =================
        await fresh()
        P10,P5,P4,P1=[await day(o) for o in (-10,-5,-4,-1)]
        old=await ev(f"Settle.addDebt('recv','Zenek',30,'gra','{P10}','{P5}').id")
        async def state(k):   # True – dzień można wybrać
            await goto_month(k); return not await pg.locator(f'[data-a=dppick][data-k="{k}"]').is_disabled()
        async def open_edit(i):
            await pg.goto(U+'#/'); await w(60); await pg.goto(U+'#/settle/debts'); await w(); await click(f'[data-a=sdedit][data-id="{i}"]')
        await open_edit(old); await click('[data-a=sddate]')
        chk('N4 dzień terminu można wybrać', await state(P5))
        chk('N4 dni po terminie zablokowane (do dziś i później)', not await state(P4) and not await state(P1) and not await state(T))
        chk('N4 „Dziś” nieaktywne po minionym terminie', await pg.locator('[data-a=dptoday]').is_disabled())
        await pg.screenshot(path=SH+'n4-picker.png')
        await goto_month(P5); await click(f'[data-a=dppick][data-k="{P5}"]'); await click('[data-a=sdsave]')
        chk('N4 data powstania = dzień terminu zapisana', await ev(f"(({{d,due}})=>[d,due])(Settle.debtById({old}))")==[P5,P5])
        # po usunięciu terminu i z terminem przyszłym: granicą jest dziś
        await open_edit(old); await click('[data-a=sddueclr]'); await click('[data-a=sddate]')
        chk('N4 bez terminu: do dziś', await state(T) and not await state(M))
        await click('[data-a=dpclose]'); await click('[data-a=sddue]'); await goto_month(D3); await click(f'[data-a=dppick][data-k="{D3}"]'); await click('[data-a=sddate]')
        chk('N4 termin przyszły: nadal najwyżej dziś', await state(T) and not await state(M))
        await click('[data-a=dpclose]'); await click('[data-a=sdclose]')
        # nowy wpis bez zmian
        await click('[data-a=sdnew]'); await click('[data-a=sddate]')
        chk('N4 nowy wpis: do dziś', await state(T) and not await state(M))
        await click('[data-a=dpclose]'); await click('[data-a=sdclose]')
        # zobowiązania – ten sam formularz
        owe=await ev(f"Settle.addDebt('owe','Zenek',15,'kawa','{P10}','{P5}').id")
        await pg.goto(U+'#/'); await w(60); await pg.goto(U+'#/settle/debts/owe'); await w(); await click(f'[data-a=sdedit][data-id="{owe}"]'); await click('[data-a=sddate]')
        chk('N4 zobowiązanie: ta sama blokada', await state(P5) and not await state(P4))
        await click('[data-a=dpclose]')
        # stary wpis z datą powstania po terminie: nic się nie poprawia samo, zapis działa
        bad=await ev(f"Settle.addDebt('recv','Zenek',20,'ksero','{P1}','{P5}').id")
        await open_edit(bad)
        chk('N4 stary wpis z datą po terminie: „Zapisz zmiany” aktywne', 'off' not in await pg.get_attribute('[data-a=sdsave]','class'))
        await pg.fill('[data-in=settle-amt]','25'); await click('[data-a=sdsave]')
        chk('N4 stary wpis zapisany bez zmiany dat', await ev(f"(({{amt,d,due}})=>[amt,d,due])(Settle.debtById({bad}))")==[25,P1,P5])

        chk('brak błędów JS', not errs, errs)
        await b.close()
    print('\nWYNIK', ok)

asyncio.run(main()); srv.terminate()
