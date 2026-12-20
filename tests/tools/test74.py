# v71: N20 (tekst „Przechowywanie danych”) i N21 (zmiana pierwszego dnia jadłospisu). Dane zmyślone.
#   N21: minione dni się nie przesuwają (aktualny: od wybranej daty; pozostałe: od następnej aktywacji), ręczne zmiany posiłków zostają.
# Test nie zależy od dnia tygodnia ani od daty: wszystkie daty liczone od „dziś” czytanego z aplikacji.
from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8988','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8988)
U='http://localhost:8988/'; SH=shots('74')
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

SEED="""()=>{const T=Core.todayKey(), d=(n)=>Core.addDays(T,n);
 const menu=(id,name)=>({id,name,src:name+'.pdf',kcalTarget:2000,slots:['Obiad'],startDay:1,
   days:[1,2,3,4,5].map(n=>({n,meals:[{slot:'Obiad',kcal:500,dish:'d'+n}]})),
   dishes:Object.fromEntries([1,2,3,4,5].map(n=>['d'+n,{id:'d'+n,name:'Danie '+n,kcal:500,slots:['Obiad'],ing:[{name:'składnik '+n,grams:100}],steps:[]}]))});
 localStorage.setItem('mylife.diet.v1',JSON.stringify({version:1,menus:[menu('m1','Pierwszy'),menu('m2','Drugi'),menu('m3','Trzeci')],
   acts:[{menu:'m2',from:d(-20)},{menu:'m1',from:d(-7)}],overrides:{[d(4)]:{Obiad:{menu:'m1',dish:'d1'}}},journal:{[T]:{meals:{Obiad:'eaten'},devs:[],acts:[],prods:[]}},
   weights:{},shopping:{sel:{},bought:{},stage:'select'},aliases:{},body:[],products:{next:1,list:[]}}));}"""
DAYS="(a)=>{const T=Core.todayKey(); const o=[]; for(let i=a[0];i<=a[1];i++){const p=Diet.planFor(Core.addDays(T,i)); o.push(p?[p.menu.id,p.dayN]:null);} return o;}"

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={'width':390,'height':844}, service_workers='block'); pg=await ctx.new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        w=lambda ms=100: pg.wait_for_timeout(ms); ev=pg.evaluate
        await pg.goto(U); await ev("localStorage.clear()"); await ev(SEED); await pg.reload(); await w(300)

        # ===== N20 =====
        await pg.goto(U+'#/settings'); await w(200); await pg.click('details.mkmore > summary'); t=await pg.inner_text('main')
        chk('N20: bez dodatków – dane nie są wysyłane; od v88 bez zdania o czcionkach Google', 'nie wysyła Twoich danych na żadne serwery.' in t and 'Google Fonts' not in t and 'czcionki' not in t)
        chk('N20: bez powiadomień i wyszukiwania online nie ma ich dopisków', 'adres subskrypcji' not in t and 'szukanego produktu' not in t)
        await ev("localStorage.setItem('mylife.diet.off.v1', JSON.stringify({on:true})); window.Notif.status=()=>({kind:'on'}); App.render ? App.render() : window.dispatchEvent(new HashChangeEvent('hashchange'))"); await w(200)
        await pg.click('details.mkmore > summary'); t=await pg.inner_text('main')
        chk('N20: dopisek o powiadomieniach', 'godziny przypomnień i adres subskrypcji' in t)
        chk('N20: dopisek o Open Food Facts', 'kod lub nazwa szukanego produktu' in t)

        # ===== N21: aktualny =====
        past=await ev(DAYS,[-20,-1])
        await pg.goto(U+'#/diet/menus'); await w(250)
        before=await ev(DAYS,[0,0]); chk('przed zmianą: dziś Dzień 3', before==[['m1',3]], before)
        await pg.click('[data-a=dfdopen][data-id=m1]'); await w(150)
        t=await pg.inner_text('.modal')
        chk('okno: dzisiejszy dzień w opisie, kalendarz', 'Dziś w planie jest Dzień 3.' in t and await pg.locator('.modal .dcal').count()==1)
        chk('bez zmiany dnia – brak ostrzeżenia', 'Dziś są już oznaczone posiłki' not in t)
        await pg.click('[data-a=dfdday][data-n="5"]'); await w(120); t=await pg.inner_text('.modal')
        chk('ostrzeżenie o oznaczonych posiłkach', 'Dziś są już oznaczone posiłki' in t)
        await pg.screenshot(path=SH+'okno.png')
        await pg.click('[data-a=dfdclose]'); await w(100)
        chk('Anuluj: nic się nie zmienia', await ev(DAYS,[0,0])==[['m1',3]])
        await pg.click('[data-a=dfdopen][data-id=m1]'); await w(120); await pg.click('[data-a=dfdday][data-n="5"]'); await w(80); await pg.click('[data-a=dfdok]'); await w(150)
        a=await ev(DAYS,[0,2]); chk('od dziś: Dzień 5, potem 1, 2', a==[['m1',5],['m1',1],['m1',2]], a)
        chk('minione dni bez zmian', await ev(DAYS,[-20,-1])==past)
        chk('ręczna zmiana posiłku zostaje', await ev("Diet.planFor(Core.addDays(Core.todayKey(),4)).meals[0].dishId")=='d1')
        chk('status aktualnego: data aktywacji bez zmian', await ev("Diet.status(Diet.getMenu('m1')).sub.indexOf(Core.dmy(Core.addDays(Core.todayKey(),-7)))>=0"))

        # zmiana od przyszłej daty + zastąpienie zaplanowanej
        await ev("Diet.setFirstDay('m1',2,Core.addDays(Core.todayKey(),3))")
        a=await ev(DAYS,[0,4]); chk('od +3: do tego czasu stara kolejność, potem Dzień 2', a==[['m1',5],['m1',1],['m1',2],['m1',2],['m1',3]], a)
        await pg.click('[data-a=dfdopen][data-id=m1]'); await w(150)
        chk('okno mówi o zaplanowanej zmianie', 'Zaplanowana zmiana' in await pg.inner_text('.modal'))
        await pg.click('[data-a=dfdday][data-n="4"]'); await w(80); await pg.click('[data-a=dfdok]'); await w(150)
        a=await ev(DAYS,[0,4]); chk('nowa zmiana od dziś zastępuje zaplanowaną', a==[['m1',4],['m1',5],['m1',1],['m1',2],['m1',3]], a)
        chk('minione dni nadal bez zmian', await ev(DAYS,[-20,-1])==past)

        # ===== N21: nieaktualny, nieaktywny, zaplanowany =====
        await ev("Diet.setFirstDay('m2',4,null)")
        chk('nieaktualny: przeszłość zamrożona', await ev(DAYS,[-20,-1])==past)
        await pg.click('[data-a=dfdopen][data-id=m3]'); await w(150); t=await pg.inner_text('.modal')
        chk('nieaktywny: bez kalendarza', await pg.locator('.modal .dcal').count()==0 and 'pierwszym dniu po aktywacji' in t)
        await pg.click('[data-a=dfdday][data-n="3"]'); await w(80); await pg.click('[data-a=dfdok]'); await w(150)
        await ev("Diet.activate('m3',Core.addDays(Core.todayKey(),2))")
        a=await ev(DAYS,[2,3]); chk('po aktywacji pierwszy jest Dzień 3', a==[['m3',3],['m3',4]], a)
        await pg.reload(); await w(300); await pg.goto(U+'#/diet/menus'); await w(200)
        await pg.click('[data-a=dfdopen][data-id=m3]'); await w(150)
        chk('zaplanowany: data aktywacji w opisie', 'dniu aktywacji (' in await pg.inner_text('.modal'))
        await pg.click('[data-a=dfdday][data-n="2"]'); await w(80); await pg.click('[data-a=dfdok]'); await w(150)
        chk('zaplanowany: od aktywacji Dzień 2', await ev(DAYS,[2,2])==[['m3',2]])
        await ev("Diet.activate('m2',Core.addDays(Core.todayKey(),10))")
        a=await ev(DAYS,[10,10]); chk('ponowna aktywacja nieaktualnego: Dzień 4', a==[['m2',4]], a)
        chk('po przeładowaniu przeszłość bez zmian', await ev(DAYS,[-20,-1])==past)
        chk('bez błędów JS', not errs, errs)
        await b.close()
    srv.terminate(); print('WYNIK: %d OK, %d FAIL'%tuple(ok))
asyncio.run(main())
