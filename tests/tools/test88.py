# v76 (Nawyki D2, Dieta i Planer D4; claude/spec/nawyki.md, dieta.md, planer.md). „Cofnij” po usunięciu nawyku własnego
#   odmawia, gdy istnieje już nawyk o tej samej nazwie (bez względu na wielkość liter). Limity: odstępstwo (tekst) i rodzaj
#   aktywności 60 znaków, tytuł zadania 30 znaków (od v78); wpis zapisany wcześniej z dłuższym tekstem zapisuje się bez zmiany pola,
#   po zmianie pola obowiązuje limit (komunikat, zapis zablokowany). Bez migracji. Dane zmyślone; test nie zależy od dnia
#   tygodnia ani od daty (dzień danych = dzień uruchomienia, bez reguł zależnych od dnia).
from paths import ROOT, wait_port
import asyncio, subprocess, time, sys, json
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8991','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8991)
U='http://localhost:8991/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if (x!='' and not c) else '')

L80 = 'Bardzo długi opis wpisu zapisanego w starszej wersji aplikacji bez limitu znaków X'   # 82 znaki
L150 = ('Tytuł zadania zapisany wcześniej, dłuższy niż sto dwadzieścia znaków, żeby sprawdzić zapis bez zmiany tytułu ' * 2)[:150]

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        c=await b.new_context(viewport={'width':390,'height':844}, service_workers='block')
        pg=await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        ev=pg.evaluate; w=lambda ms=200: pg.wait_for_timeout(ms)
        await pg.goto(U); await ev("localStorage.clear()"); await pg.reload(); await w(300)

        # ---------- D2: „Cofnij” nawyku ----------
        hid = await ev("()=>{ Habits.upsert({name:'Woda', days:[], color:'#C8E26B', sync:false}); return Habits.own().find(h=>h.name==='Woda').id; }")
        async def delete_woda():
            hid = await ev("()=>Habits.own().find(h=>h.name==='Woda').id")
            await pg.goto(U+'#/habits'); await w(300); await ev("(h)=>{ location.hash='#/habits/edit/'+h; }", hid); await w(300)
            await pg.click('[data-a=hfdelask]'); await w(150); await pg.click('[data-a=hfdelyes]'); await w(300)
        await delete_woda()
        chk('usunięcie nawyku: komunikat z „Cofnij”', await pg.locator('[data-a=hbundo]').count()==1)
        await pg.click('[data-a=hbundo]'); await w(250)
        chk('„Cofnij” bez konfliktu przywraca nawyk', 'Przywrócono nawyk: Woda.' in await pg.inner_text('#app') and await ev("Habits.own().filter(h=>h.name==='Woda').length")==1)
        await delete_woda()
        # w tym czasie powstaje nawyk o tej samej nazwie (inna wielkość liter)
        await ev("()=>{ Habits.upsert({name:'WODA', days:[], color:'#5CC8FF', sync:false}); }")
        await pg.click('[data-a=hbundo]'); await w(250)
        txt = await pg.inner_text('#app')
        chk('konflikt nazwy: komunikat odmowy', 'Nie przywrócono nawyku: Woda. Istnieje już nawyk o tej nazwie.' in txt, txt[:400])
        chk('konflikt nazwy: nawyk zostaje usunięty (jeden nawyk o tej nazwie)', await ev("Habits.own().filter(h=>h.name.toLowerCase()==='woda').length")==1 and await ev("Habits.own().some(h=>h.name==='WODA')"))
        chk('konflikt nazwy: „Cofnij” znika po odmowie', await pg.locator('[data-a=hbundo]').count()==0)

        # ---------- D4: Dieta ----------
        await ev("""(L)=>{ const T=Core.todayKey();
          localStorage.setItem('mylife.diet.v1', JSON.stringify({version:1,menus:[],acts:[],overrides:{},weights:{},shopping:{},aliases:{},products:{next:1,list:[]},
            journal:{[T]:{meals:{},devs:[{id:'d1',text:L}],acts:[{id:'a1',name:L,min:30,km:0}],prods:[]}}})); }""", L80)
        await pg.goto(U+'#/diet/journal'); await pg.reload(); await w(400)
        chk('pola Diety mają limit 60', await ev("document.querySelector('[data-in=diet-dev]').maxLength")==60 and await ev("document.querySelector('[data-in=diet-actname]').maxLength")==60)
        await pg.click('[data-in=diet-dev]'); await pg.keyboard.type('x'*70); await w(100)
        chk('odstępstwo: pisanie przycięte do 60 znaków', len(await pg.input_value('[data-in=diet-dev]'))==60)
        await pg.click('[data-a=djdevadd]'); await w(250)
        devs = await ev("Diet.jday(Core.todayKey()).devs.map(d=>d.text)")
        chk('odstępstwo: nowy wpis 60 znaków zapisany', 'x'*60 in devs, devs)
        # wpis zapisany wcześniej, bez zmiany pola → przyjęty
        await pg.click('[data-a=djdeved][data-id=d1]'); await w(200)
        await pg.click('[data-a=djdevadd]'); await w(250)
        d1 = await ev("Diet.jday(Core.todayKey()).devs.find(d=>d.id==='d1').text")
        chk('odstępstwo zapisane wcześniej: edycja bez zmiany pola przyjęta', d1==L80.strip(), d1)
        chk('odstępstwo zapisane wcześniej: bez komunikatu', await ev("document.getElementById('devmsg').hidden"))
        # zmiana pola, nadal za długie → komunikat, zapis zablokowany
        await pg.click('[data-a=djdeved][data-id=d1]'); await w(200)
        await pg.click('[data-in=diet-dev]'); await pg.keyboard.press('End'); await pg.keyboard.press('Backspace'); await w(100)
        chk('odstępstwo zmienione i za długie: komunikat pod polem', not await ev("document.getElementById('devmsg').hidden") and 'Odstępstwo: najwyżej 60 znaków.' in await pg.inner_text('#devmsg'))
        await pg.click('[data-a=djdevadd]'); await w(250)
        chk('odstępstwo zmienione i za długie: zapis zablokowany', await ev("Diet.jday(Core.todayKey()).devs.find(d=>d.id==='d1').text")==L80)
        await pg.click('[data-a=djdevedno]'); await w(200)
        # rodzaj aktywności
        await pg.click('[data-in=diet-actname]'); await pg.keyboard.type('y'*70); await w(100)
        chk('rodzaj aktywności: pisanie przycięte do 60 znaków', len(await pg.input_value('[data-in=diet-actname]'))==60)
        await pg.click('[data-a=djactadd]'); await w(250)
        chk('rodzaj aktywności: nowy wpis 60 znaków zapisany', await ev("Diet.jday(Core.todayKey()).acts.some(a=>a.name==='y'.repeat(60))"))
        await pg.click('[data-a=djacted][data-id=a1]'); await w(200)
        chk('aktywność zapisana wcześniej: „+” aktywny bez zmiany pola', await ev("document.querySelector('[data-a=djactadd]').getAttribute('aria-disabled')")=='false')
        await pg.click('[data-a=djactadd]'); await w(250)
        a1 = await ev("Diet.jday(Core.todayKey()).acts.find(a=>a.id==='a1')")
        chk('aktywność zapisana wcześniej: edycja bez zmiany pola przyjęta', a1 and a1['name']==L80.strip() and a1['min']==30, a1)
        await pg.click('[data-a=djacted][data-id=a1]'); await w(200)
        await pg.click('[data-in=diet-actname]'); await pg.keyboard.press('End'); await pg.keyboard.press('Backspace'); await w(100)
        chk('rodzaj zmieniony i za długi: komunikat i „+” nieaktywny', 'Rodzaj: najwyżej 60 znaków.' in await pg.inner_text('#actmsg') and await ev("document.querySelector('[data-a=djactadd]').getAttribute('aria-disabled')")=='true')
        await ev("document.querySelector('[data-a=djactadd]').click()"); await w(250)   # przycisk wyłączony – próba mimo to
        chk('rodzaj zmieniony i za długi: zapis zablokowany', await ev("Diet.jday(Core.todayKey()).acts.find(a=>a.id==='a1').name")==L80)

        # ---------- D4: Planer ----------
        await pg.goto(U+'#/plan'); await w(300)
        chk('pole szybkiego dodawania ma limit 30', await ev("document.getElementById('quick').maxLength")==30)
        await pg.click('#quick'); await pg.keyboard.type('z'*130); await pg.keyboard.press('Enter'); await w(250)
        chk('szybkie dodawanie: tytuł przycięty do 30', await ev("Core.all().some(t=>t.title==='z'.repeat(30))"))
        tid = await ev("(L)=>{ const t=Core.blankTask(Core.todayKey()); t.title=L; Core.upsert(t); return Core.all().find(x=>x.title===L).id; }", L150)
        await pg.goto(U+'#/task/'+tid); await w(300)
        chk('formularz: pole tytułu ma limit 30', await ev("document.getElementById('tytul').maxLength")==30)
        # zmiana długiego tytułu bez dopisywania (skrócenie o jeden znak – pole na to pozwala), nadal ponad 120
        await pg.click('#tytul'); await pg.keyboard.press('End'); await pg.keyboard.press('Backspace')
        await w(100); await pg.click('[data-a=save]'); await w(250)
        chk('formularz: zmieniony tytuł ponad 30 → komunikat', 'Tytuł: najwyżej 30 znaków.' in await pg.inner_text('body'))
        chk('formularz: zmieniony tytuł ponad 30 → zapis zablokowany', await ev("(id)=>Core.get(id).title", tid)==L150)
        await pg.goto(U+'#/task/'+tid); await pg.reload(); await w(400)   # świeży formularz (bez szkicu z poprzedniej próby)
        await ev("(id)=>{ const d=JSON.parse(localStorage.getItem('mylive.v1')); d.tasks.find(t=>t.id===id).updated=1; localStorage.setItem('mylive.v1', JSON.stringify(d)); }", tid)   # znacznik do sprawdzenia, czy zapis nastąpił
        await pg.reload(); await w(400)
        await pg.click('[data-a=save]'); await w(300)
        chk('formularz: zadanie zapisane wcześniej, tytuł bez zmian → zapis przyjęty', await ev("(id)=>Core.get(id).title", tid)==L150 and 'Tytuł: najwyżej' not in await pg.inner_text('body') and await ev("(id)=>Core.get(id).updated", tid)>1)
        chk('brak błędów JS', not errs, errs)
        await c.close(); await b.close()
try: asyncio.run(main())
except Exception:
    import traceback; traceback.print_exc(); chk('test przerwany wyjątkiem', False)
finally: srv.terminate()
print('WYNIK', ok); sys.exit(1 if ok[1] else 0)
