# v86 (Platforma 10): testy akcji data-a Treningu i Polar, których dotąd nie sprawdzał żaden test (wg raportu run.py):
#   formularz: trnew, trsugg, trbw, trsetadd, trsetdel, triv, trivadd, trivdel, trexdel, trsave, trpsave, trpluse, trdelno;
#   Postępy i Kalendarz: trdd, trpick, trday, trtday, trcpick; partie: trmpclose, trmpidx; Katalog: trxcdelno;
#   Aktywności cykliczne: tcdone, tcrep, tctype, tcn, tcunit, tcwd, tcend, tchab, tcpol, tcclose, tcdelask, tcdelno, tcdelyes; Polar: pfaskno.
#   Dane zmyślone; test nie zależy od dnia tygodnia ani od daty.
from paths import ROOT, wait_port, stab
import asyncio, subprocess, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9101','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9101)
U='http://localhost:9101/'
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
        async def go(h): await pg.goto(U+'#/'); await w(100); await ev("h=>{location.hash=h}", h); await w(250)
        attr=lambda sel,a: pg.locator(sel).first.get_attribute(a)
        await pg.goto(U); await ev("localStorage.clear()"); await pg.reload(); await w(250)
        T=await ev("Core.todayKey()")
        await ev("""()=>{ const T=Core.todayKey(), A=(n)=>Core.addDays(T,n);
          const S=(kg,r)=>({name:'Wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:kg,reps:r}]});
          TrainMus.set('Wyciskanie','chest',['triceps']);
          Train.upsert({id:0,d:A(-1),name:'Klatka 1',tags:['siłowy'],ex:[S(40,10)]});
          Train.upsert({id:0,d:A(-5),name:'Klatka 2',tags:['siłowy'],ex:[S(45,8)]});
          Train.upsert({id:0,d:A(-9),name:'Klatka 3',tags:['siłowy'],ex:[S(50,6)]});
          TrainRec.upsert({id:0,name:'Spacer',dur:'30',start:A(-10),rep:{type:'daily'},habit:false}); }""")
        await pg.reload(); await w(300)
        # ================= Trening: formularz =================
        await go('#/train'); await tap('[data-a=trnew]')
        chk('trnew: „Dodaj trening” otwiera formularz #/train/edit/new', await ev("location.hash")=='#/train/edit/new' and await n('#ex-0-name')==1)
        await pg.locator('#ex-0-name').first.tap(); await pg.fill('#ex-0-name','Wyc'); await w(250)
        chk('podpowiedzi nazw po wpisaniu „Wyc”', await n('[data-a=trsugg]')>=1, await n('[data-a=trsugg]'))
        await tap('[data-a=trsugg]')
        chk('trsugg: wybór podpowiedzi ustawia nazwę ćwiczenia', await pg.input_value('#ex-0-name')=='Wyciskanie', await pg.input_value('#ex-0-name'))
        await pg.fill('[data-in=train-n][data-i="0"][data-j="0"]','3'); await pg.fill('[data-in=train-reps][data-i="0"][data-j="0"]','8'); await w(80)
        chk('formularz: jedna seria', await n('[data-a=trsetdel][data-i="0"]')+await n('[data-in=train-reps][data-i="0"]')>=1 and await n('[data-in=train-reps][data-i="0"]')==1)
        await tap('[data-a=trsetadd][data-i="0"]')
        chk('trsetadd: dodaje drugą serię', await n('[data-in=train-reps][data-i="0"]')==2, await n('[data-in=train-reps][data-i="0"]'))
        await tap('[data-a=trsetdel][data-i="0"][data-j="1"]')
        chk('trsetdel: usuwa drugą serię', await n('[data-in=train-reps][data-i="0"]')==1)
        await tap('[data-a=trexadd]')
        await pg.fill('#ex-1-name','Bieżnia testowa'); await w(60); await tap('[data-a=trkind][data-i="1"][data-v=car]')
        await tap('[data-a=triv][data-i="1"]')
        k0=await n('[data-a=trivdel][data-i="1"]')
        await tap('[data-a=trivadd][data-i="1"]')
        k1=await n('[data-a=trivdel][data-i="1"]')
        chk('triv + trivadd: interwały włączone, dodany kolejny wiersz', k0>=1 and k1==k0+1, (k0,k1))
        await tap('[data-a=trivdel][data-i="1"][data-j="1"]')
        chk('trivdel: usuwa wiersz interwału', await n('[data-a=trivdel][data-i="1"]')==k0)
        await tap('[data-a=trexdel][data-i="1"]')
        chk('trexdel: usuwa ćwiczenie z formularza', await n('#ex-1-name')==0)
        await tap('[data-a=trbw][data-i="0"]')
        await tap('[data-a=trsave]'); await w(200)
        wk=await ev("Train.list().filter(x=>x.d===Core.todayKey()).map(x=>({bw:x.ex[0].bw,ex:x.ex.length,sets:x.ex[0].sets.length}))")
        chk('trsave + trbw: zapisany trening z jednym ćwiczeniem, ciężarem własnym i jedną serią', wk==[{'bw':True,'ex':1,'sets':1}], wk)
        # trdelno: anulowanie usuwania
        wid=await ev("Train.list().find(x=>x.name==='Klatka 1').id")
        await go('#/train/edit/'+str(wid)); await tap('[data-a=trdelask]')
        chk('okno potwierdzenia usunięcia treningu', await n('[data-a=trdelyes]')>0)
        await tap('[data-a=trdelno]'); chk('trdelno: anuluje usuwanie, trening zostaje', await n('[data-a=trdelyes]')==0 and await ev("Train.list().some(x=>x.name==='Klatka 1')"))
        # plan: trpsave, trpluse
        await go('#/train/plan/new'); await pg.fill('#p-name','Plan testowy'); await pg.fill('#ex-0-name','Przysiad'); await pg.fill('[data-in=train-n][data-i="0"][data-j="0"]','3'); await pg.fill('[data-in=train-kg][data-i="0"][data-j="0"]','60'); await pg.fill('[data-in=train-reps][data-i="0"][data-j="0"]','5'); await w(100)
        await tap('[data-a=trpluse]')
        chk('trpluse: „Użyj jako trening” otwiera formularz treningu z ćwiczeniem z planu', await ev("location.hash")=='#/train/edit/new' and await pg.input_value('#ex-0-name')=='Przysiad', await ev("location.hash"))
        await go('#/train/plan/new'); await pg.fill('#p-name','Plan testowy'); await pg.fill('#ex-0-name','Przysiad'); await pg.fill('[data-in=train-n][data-i="0"][data-j="0"]','3'); await pg.fill('[data-in=train-kg][data-i="0"][data-j="0"]','60'); await pg.fill('[data-in=train-reps][data-i="0"][data-j="0"]','5'); await w(100)
        await tap('[data-a=trpsave]'); await w(150)
        chk('trpsave: zapisuje plan', await ev("Train.plans().some(x=>x.name==='Plan testowy')"))
        # ================= Postępy =================
        await go('#/train/progress')
        await tap('[data-a=trdd]'); chk('trdd: otwiera listę ćwiczeń', await n('[data-a=trpick]')>=1, await n('[data-a=trpick]'))
        await tap('[data-a=trpick]'); chk('trpick: wybór ćwiczenia zamyka listę', await n('[data-a=trpick]')==0)
        dots=await n('[data-a=trday]')
        if dots>=2:
            await tap('[data-a=trday] >> nth=0')
            chk('trday: punkt wykresu zaznaczony', 'on' in (await attr('[data-a=trday] >> nth=0','class') or ''), await attr('[data-a=trday] >> nth=0','class'))
        else: chk('trday: wykres ma co najmniej 2 punkty', False, dots)
        await tap('[data-a=trpview][data-v=tag]')
        if await n('[data-a=trtday]')>=1:
            await tap('[data-a=trtday] >> nth=0')
            chk('trtday: punkt wykresu tagu zaznaczony', 'on' in (await attr('[data-a=trtday] >> nth=0','class') or ''), await attr('[data-a=trtday] >> nth=0','class'))
        else: chk('trtday: wykres tagu ma punkty', False)
        await tap('[data-a=trpview][data-v=mus]')
        if await n('[data-a=trmpid]'):
            await tap('[data-a=trmpid]'); chk('trmpid: szczegóły partii otwarte', await n('[data-a=trmpidx]')>0)
            await tap('[data-a=trmpidx]'); chk('trmpidx: zamyka szczegóły partii', await n('[data-a=trmpidx]')==0)
        else: chk('trmpidx: widok partii ma wiersze', False)
        # partie: trmpclose
        await go('#/train/edit/new'); await pg.fill('#ex-0-name','Nowe ćwiczenie x'); await w(80)
        await tap('[data-a=trmpopen][data-i="0"]'); chk('okno partii otwarte', await n('[data-a=trmpclose]')>0)
        await tap('[data-a=trmpclose]'); chk('trmpclose: zamyka okno partii bez zapisu', await n('[data-a=trmpclose]')==0)
        # Kalendarz
        await go('#/train/cal')
        await tap('[data-a=trcpick].has')
        chk('trcpick: dotknięcie dnia z treningiem zaznacza go', await attr('[data-a=trcpick].has','aria-pressed')=='true')
        # Katalog: trxcdelno
        await go('#/train/catalog'); await tap('[data-a=trxcopen]'); await tap('[data-a=trxcdelask]')
        chk('okno usuwania ćwiczenia z katalogu', await n('[data-a=trxcdelyes]')>0)
        await tap('.xcdel [data-a=trxcdelno]'); chk('trxcdelno: anuluje usuwanie', await n('[data-a=trxcdelyes]')==0)
        # ================= Aktywności cykliczne =================
        await go('#/train/recur'); await tap('[data-a=tcnew]')
        await tap('[data-a=tchab]'); chk('tchab: przełącza „Dodaj do nawyku”', await attr('[data-a=tchab]','aria-checked')=='true')
        await tap('[data-a=tcrep]'); chk('tcrep: otwiera listę powtarzania', await n('[data-a=tctype]')==4)
        await tap('[data-a=tctype][data-v=custom]'); chk('tctype: „Własne…” pokazuje ustawienia własne', await n('[data-a=tcunit]')==3)
        v0=await pg.locator('.tccustom .stepper .val').first.inner_text()
        await tap('[data-a=tcn][data-d="1"]'); v1=await pg.locator('.tccustom .stepper .val').first.inner_text()
        chk('tcn: zwiększa „Powtarzaj co”', int(v1)==int(v0)+1, (v0,v1))
        await tap('[data-a=tcunit][data-v=week]'); chk('tcunit: tydzień pokazuje dni tygodnia', await n('[data-a=tcwd]')==7)
        await tap('[data-a=tcwd][data-v="1"]'); chk('tcwd: zaznacza dzień tygodnia', await attr('[data-a=tcwd][data-v="1"]','aria-pressed')=='true')
        await tap('[data-a=tcend][data-v=count]'); chk('tcend: wybiera koniec „Po ilości powtórzeń”', await attr('[data-a=tcend][data-v=count]','aria-checked')=='true')
        # Polar: sport do aktywności (tcpol)
        if await n('[data-a=tcsync]'):
            await tap('[data-a=tcsync]')
            opts=await n('[data-a=tcpol].tcpopt')
            if opts:
                await tap('[data-a=tcpol].tcpopt:not([data-c=STRENGTH_TRAINING])')
                chk('tcpol: wybór sportu dodaje chip', await n('.tcpchip')==1, await n('.tcpchip'))
                await tap('.tcpchip [data-a=tcpol]'); chk('tcpol: × na chipie usuwa sport', await n('.tcpchip')==0)
            else: chk('tcpol: lista sportów Polar jest widoczna', False)
        await tap('[data-a=tcclose]'); chk('tcclose: zamyka okno bez zapisu', await n('[data-a=tcclose]')==0 and await ev("TrainRec.list().length")==1)
        # tcdone: odhaczenie na ekranie aktywności
        await go('#/train/recur')
        if await n('[data-a=tcdone]'):
            a0=await attr('[data-a=tcdone]','aria-pressed'); await tap('[data-a=tcdone]'); a1=await attr('[data-a=tcdone]','aria-pressed')
            chk('tcdone: odhacza aktywność na dziś', a0!=a1, (a0,a1))
        else: chk('tcdone: przycisk jest na ekranie aktywności', False)
        # usuwanie: tcdelask, tcdelno, tcdelyes
        await tap('[data-a=tcedit]'); await tap('[data-a=tcdelask]'); chk('tcdelask: pokazuje potwierdzenie', await n('[data-a=tcdelyes]')>0)
        await tap('[data-a=tcdelno]'); chk('tcdelno: anuluje, aktywność zostaje', await n('[data-a=tcdelyes]')==0 and await ev("TrainRec.list().length")==1)
        await tap('[data-a=tcdelask]'); await tap('[data-a=tcdelyes]'); chk('tcdelyes: usuwa aktywność', await ev("TrainRec.list().length")==0)
        # ================= Polar: pfaskno =================
        await ev("(t)=>localStorage.setItem('mylife.polar.v1', JSON.stringify({on:true,url:'https://x.workers.dev',since:t,auto:true,at:Date.now()}))", T)
        await pg.reload(); await w(300); await go('#/settings'); await stab(pg,'int')
        if await n('[data-a=pfask]')==0 and await n('[data-a=pftog]'): await tap('[data-a=pftog]')
        if await n('[data-a=pfask]'):
            await tap('[data-a=pfask]'); chk('okno „Rozłączyć Polar Flow?”', await n('[data-a=pfdisc]')>0)
            await tap('[data-a=pfaskno]'); chk('pfaskno: anuluje, Polar zostaje połączony', await n('[data-a=pfdisc]')==0 and await ev("Polar.state().on"))
        else: chk('pfaskno: karta Polar jest połączona i ma przycisk rozłączenia', False)
        chk('bez błędów JS', errs==[], errs[:2])
        await b.close()
    srv.terminate()
    print('WYNIK', ok)
asyncio.run(main())
