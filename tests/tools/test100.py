# v86 (Platforma 10): testy akcji data-a Rozliczeń, których dotąd nie sprawdzał żaden test (wg raportu run.py):
#   sdpick; sgnew, sgclose, sgperson, sgpdel, sgsave, sgdelno, sgdelyes; spedit, spwho, spfor, spforall, spclose, spno, spyes,
#   sppdel, spperson; scme, scxno. Dane zmyślone; test nie zależy od dnia tygodnia ani od daty.
from paths import ROOT, wait_port
import asyncio, subprocess, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9100','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9100)
U='http://localhost:9100/'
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
        async def fill(sel, v): await pg.locator(sel).first.fill(v); await w(100)
        async def go(h): await pg.goto(U+'#/'); await w(100); await ev("h=>{location.hash=h}", h); await w(250)
        await pg.goto(U); await ev("localStorage.clear()"); await pg.reload(); await w(250)
        T=await ev("Core.todayKey()")
        await ev("()=>{ Settle.addDebt('recv','Ola',50,'obiad',Core.todayKey()); Settle.addDebt('recv','Olek',20,'kawa',Core.todayKey()); }")
        await pg.reload(); await w(300)
        # ---- sdpick: podpowiedź osoby w oknie nowego wpisu
        await go('#/settle/debts'); await tap('[data-a=sdnew]')
        await fill('[data-in=settle-who]','Ol')
        chk('sdpick: po wpisaniu „Ol” są podpowiedzi osób', await n('[data-a=sdpick]')>=2, await n('[data-a=sdpick]'))
        await tap('[data-a=sdpick][data-v=Olek]')
        chk('sdpick: wybór podpowiedzi ustawia pole „Kto” na Olek', await pg.locator('[data-in=settle-who]').first.input_value()=='Olek')
        await tap('[data-a=sdclose]')
        # ---- nowe rozliczenie: sgnew, sgperson, sgpdel, sgsave, sgclose
        await go('#/settle/groups')
        await tap('[data-a=sgnew]'); chk('sgnew: otwiera okno „Nowe rozliczenie”', await n('[data-a=sgsave]')>0)
        await tap('[data-a=sgclose]'); chk('sgclose: zamyka okno bez zapisu', await n('[data-a=sgsave]')==0 and await ev("Settle.groups().length")==0)
        await tap('[data-a=sgnew]')
        await fill('[data-in=settle-gname]','Wyjazd'); 
        for nm in ['Ja','Ania','Bartek']:
            await fill('[data-in=settle-gperson]', nm); await tap('[data-a=sgperson]')
        chk('sgperson: trzy osoby dodane', await n('[data-a=sgpdel]')==3, await n('[data-a=sgpdel]'))
        await tap('[data-a=sgpdel][data-i="2"]')
        chk('sgpdel: usuwa uczestnika z listy w oknie', await n('[data-a=sgpdel]')==2)
        await fill('[data-in=settle-gperson]', 'Bartek'); await tap('[data-a=sgperson]')
        await tap('[data-a=sgsave]')
        g=await ev("Settle.groups().map(x=>({id:x.id,name:x.name,people:x.people}))")
        chk('sgsave: zapisuje rozliczenie z trzema osobami', len(g)==1 and g[0]['name']=='Wyjazd' and g[0]['people']==['Ja','Ania','Bartek'], g)
        gid=g[0]['id']
        # ---- sgdelno / sgdelyes (okno z listy; otwierane przeciągnięciem, tu wprost przez swipeDelete)
        await ev("id=>SettleUI.swipeDelete(id,'settle')", gid); await w(150)
        chk('okno „Usunąć rozliczenie?” otwarte', await n('[data-a=sgdelyes]')>0)
        await tap('[data-a=sgdelno]'); chk('sgdelno: zamyka okno, rozliczenie zostaje', await n('[data-a=sgdelyes]')==0 and await ev("Settle.groups().length")==1)
        # ---- płatności: spnew, spwho, spfor, spforall, spclose, spedit, spno, spyes
        await go('#/settle/group/'+str(gid))
        await tap('[data-a=spnew]')
        await tap('[data-a=spwho][data-i="1"]')
        chk('spwho: wybiera płacącego (Ania)', await pg.locator('[data-a=spwho][data-i="1"]').first.get_attribute('aria-checked')=='true')
        await tap('[data-a=spfor][data-i="0"]')
        chk('spfor: odznacza osobę (Ja)', await pg.locator('[data-a=spfor][data-i="0"]').first.get_attribute('aria-checked')=='false')
        await tap('[data-a=spforall]')
        chk('spforall: po odznaczeniu części zaznacza wszystkich', await pg.locator('[data-a=spfor][aria-checked=true]').count()==3)
        await tap('[data-a=spforall]')
        chk('spforall: przy wszystkich zaznaczonych odznacza wszystkich', await pg.locator('[data-a=spfor][aria-checked=true]').count()==0)
        await tap('[data-a=spclose]'); chk('spclose: zamyka okno płatności bez zapisu', await n('[data-a=spsave]')==0 and await ev("Settle.group(%d).pays.length"%gid)==0)
        await ev("([i,t])=>{ Settle.addPay(i,'Ja',90,'Kolacja',t,[]); Settle.addPay(i,'Ania',30,'Bilety',t,['Ja','Ania']); Settle.setMe(i,'Ja'); }",[gid,T]); await pg.reload(); await w(300)
        await tap('[data-a=spedit]')
        chk('spedit: otwiera okno „Edytuj płatność” z danymi płatności', await n('[data-a=spsave]')>0 and 'Edytuj płatność' in await pg.inner_text('main'))
        await tap('[data-a=spclose]')
        pid=await ev("i=>Settle.group(i).pays[0].id", gid)
        await ev("([i,p])=>SettleUI.swipeDelete(p,'settlepay')",[gid,pid]); await w(150)
        chk('okno „Usunąć płatność?” otwarte', await n('[data-a=spyes]')>0)
        await tap('[data-a=spno]'); chk('spno: zamyka okno, płatność zostaje', await n('[data-a=spyes]')==0 and await ev("i=>Settle.group(i).pays.length",gid)==2)
        await ev("([i,p])=>SettleUI.swipeDelete(p,'settlepay')",[gid,pid]); await w(150)
        await tap('[data-a=spyes]'); chk('spyes: usuwa płatność', await ev("i=>Settle.group(i).pays.length",gid)==1)
        await ev("([i,t])=>Settle.addPay(i,'Ja',90,'Kolacja',t,['Ja','Ania'])",[gid,T]); await pg.reload(); await w(300)
        # ---- uczestnicy: spperson, sppdel
        await go('#/settle/group/'+str(gid))
        await fill('[data-in=settle-person]','Czesio'); await tap('[data-a=spperson]')
        chk('spperson: dodaje uczestnika do rozliczenia', 'Czesio' in await ev("i=>Settle.group(i).people",gid))
        await tap('[data-a=sppdel][aria-label="Usuń uczestnika Czesio"]')
        chk('sppdel: usuwa uczestnika bez płatności', 'Czesio' not in await ev("i=>Settle.group(i).people",gid))
        # ---- scxno: okno „Dodaj wydatek” z wyliczenia (przenoszenie do zobowiązań)
        await go('#/settle/calc/'+str(gid))
        await tap('[data-a=scme][data-i="1"]')
        me=await ev("i=>Settle.group(i).me",gid)
        chk('scme: „Kim jestem w tym rozliczeniu” ustawione na Ania', str(me).lower()=='ania', me)
        if await n('[data-a=scmove][data-v=owe]'):
            await tap('[data-a=scmove][data-v=owe]')
            if await n('[data-a=scimyes]'):
                await tap('[data-a=scimyes]')
            chk('scxno: okno „Dodaj wydatek” otwarte', await n('[data-a=scxno]')>0)
            await tap('[data-a=scxno]'); chk('scxno: zamyka okno bez dodania wydatku', await n('[data-a=scxok]')==0 and await ev("Fin.expenses().length")==0)
        else:
            chk('scxno: brak przycisku „Przenieś do zobowiązań” (dane testu)', False)
        # ---- sgdelyes
        await go('#/settle/groups'); await ev("id=>SettleUI.swipeDelete(id,'settle')", gid); await w(150)
        await tap('[data-a=sgdelyes]'); chk('sgdelyes: usuwa rozliczenie', await ev("Settle.groups().length")==0)
        chk('bez błędów JS', errs==[], errs[:2])
        await b.close()
    srv.terminate()
    print('WYNIK', ok)
asyncio.run(main())
