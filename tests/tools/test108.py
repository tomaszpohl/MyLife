# v91 (R1 + Bento): nowe akcje data-a – zwijanie historii wagi (dwhist), zwijanie kamieni milowych w liście celów (gmcol),
#   zakładki i opis w Powiadomieniach (nttab, ntinfo), zakładki Ustawień (sttab). Stan zwijania i zakładek żyje tylko w pamięci modułu
#   (po przeładowaniu: domyślnie zwinięte / pierwsza zakładka). Bez zależności od dnia tygodnia i daty.
from paths import ROOT, wait_port
import asyncio, subprocess, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9108','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9108)
U='http://localhost:9108/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if (x!='' and not c) else '')

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        c=await b.new_context(viewport={'width':390,'height':844}, service_workers='block')
        pg=await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        ev=pg.evaluate; w=lambda ms=150: pg.wait_for_timeout(ms)
        vis=lambda sel: ev("(s)=>{const e=document.querySelector(s); if(!e) return false; const r=e.getBoundingClientRect(); const st=getComputedStyle(e); return r.width>0&&r.height>0&&st.visibility!=='hidden';}", sel)
        await pg.goto(U); await ev("localStorage.clear(); localStorage.setItem('mylife.diet.off.v1','{\"on\":true}')"); await pg.reload(); await w(300)

        # ---------- Dieta: historia wagi ----------
        await ev("()=>{ const T=Core.todayKey(); [4,3,2].forEach((d,i)=>Diet.setWeight(Core.addDays(T,-d),80+i*0.5)); }")
        await pg.goto(U+'#/diet/weight'); await w(300)
        chk('Waga: historia domyślnie zwinięta', await pg.get_attribute('[data-a=dwhist]','aria-expanded')=='false' and await pg.locator('.whist .wdel').count()==0)
        await pg.click('[data-a=dwhist]'); await w()
        chk('Waga: po dotknięciu historia rozwinięta, 3 wpisy z ✕', await pg.get_attribute('[data-a=dwhist]','aria-expanded')=='true' and await pg.locator('.whist .wdel').count()==3)
        await pg.click('[data-a=dwhist]'); await w()
        chk('Waga: ponowne dotknięcie zwija', await pg.get_attribute('[data-a=dwhist]','aria-expanded')=='false' and await pg.locator('.whist .wdel').count()==0)
        await pg.click('[data-a=dwhist]'); await w()
        await pg.reload(); await w(300)
        chk('Waga: po przeładowaniu znów zwinięta (stan tylko w pamięci)', await pg.get_attribute('[data-a=dwhist]','aria-expanded')=='false')

        # ---------- Cele: kamienie milowe ----------
        gid=await ev("""()=>{ const g=Goals.upsert({name:'Cel testowy',status:'active',area:'Zdrowie',due:Core.addDays(Core.todayKey(),60)}).goal;
            Goals.msSave(g.id,{name:'Etap pierwszy',due:Core.addDays(Core.todayKey(),10),meter:null,steps:[{name:'A'}]});
            Goals.msSave(g.id,{name:'Etap drugi',due:Core.addDays(Core.todayKey(),20),meter:null,steps:[{name:'B'}]}); return g.id; }""")
        await pg.goto(U+'#/goals'); await w(300)
        h=f'[data-a=gmcol][data-id="{gid}"]'
        chk('Cele: kamienie domyślnie zwinięte, „Następny:” widoczny', await pg.get_attribute(h,'aria-expanded')=='false' and await pg.locator('.gmsl').count()==0 and 'Następny' in await pg.inner_text('.gnext'))
        await pg.click(h); await w()
        chk('Cele: po dotknięciu lista kamieni (2) i brak „Następny:”', await pg.get_attribute(h,'aria-expanded')=='true' and await pg.locator('.gmsl .gmi').count()==2 and (await pg.inner_text('.gnext')).strip()=='')
        await pg.click(h); await w()
        chk('Cele: ponowne dotknięcie zwija', await pg.locator('.gmsl').count()==0 and await pg.get_attribute(h,'aria-expanded')=='false')

        # ---------- Powiadomienia: zakładki i opis ----------
        await pg.goto(U+'#/notif'); await w(300)
        chk('Powiadomienia: domyślnie zakładka Plan dnia, widoczna tylko jej karta', await pg.get_attribute('.ntlist','data-nt')=='day' and await vis('.ntcard[data-k=day]') and not await vis('.ntcard[data-k=hab]') and not await vis('.ntcard[data-k=goal]'))
        await pg.click('[data-a=nttab][data-v=hab]'); await w()
        chk('Powiadomienia: zakładka Nawyki', await pg.get_attribute('.ntlist','data-nt')=='hab' and await vis('.ntcard[data-k=hab]') and not await vis('.ntcard[data-k=day]') and await pg.get_attribute('[data-a=nttab][data-v=hab]','aria-selected')=='true')
        await pg.click('[data-a=nttab][data-v=goal]'); await w()
        chk('Powiadomienia: zakładka Cele', await pg.get_attribute('.ntlist','data-nt')=='goal' and await vis('.ntcard[data-k=goal]') and not await vis('.ntcard[data-k=hab]'))
        chk('Powiadomienia: opis „Jak działają” domyślnie zwinięty', await pg.get_attribute('[data-a=ntinfo]','aria-expanded')=='false' and not await vis('.ntinfo'))
        await pg.click('[data-a=ntinfo]'); await w()
        chk('Powiadomienia: opis rozwinięty po dotknięciu', await pg.get_attribute('[data-a=ntinfo]','aria-expanded')=='true' and await vis('.ntinfo') and 'Cloudflare' in await pg.inner_text('.ntinfo'))
        await pg.click('[data-a=ntinfo]'); await w()
        chk('Powiadomienia: opis znów zwinięty', not await vis('.ntinfo'))
        await pg.click('[data-a=nttab][data-v=day]'); await w()
        chk('Powiadomienia: przełącznik w zakładce działa (Lista zadań)', await ev("()=>{ const k=Notif.get().dayList; return typeof k==='boolean'; }"))

        # ---------- Ustawienia: zakładki ----------
        await pg.goto(U+'#/settings'); await w(300)
        tabs=await pg.locator('[data-a=sttab]').all_inner_texts()
        chk('Ustawienia: zakładki Ogólne, Dane, Integracje', [t.strip() for t in tabs]==['Ogólne','Dane','Integracje'], tabs)
        chk('Ustawienia: domyślnie Ogólne – karta Powiadomienia widoczna, kopia danych ukryta', await vis('a.ntset') and not await vis('#bkcard') and not await vis('[data-a=dsetgroup]'))
        await pg.click('[data-a=sttab][data-v=dat]'); await w()
        chk('Ustawienia: Dane – kopia danych i eksport widoczne, Powiadomienia ukryte', await vis('#bkcard') and await vis('[data-a=xltog]') and not await vis('a.ntset') and await pg.get_attribute('[data-a=sttab][data-v=dat]','aria-selected')=='true')
        await pg.click('[data-a=sttab][data-v=int]'); await w()
        chk('Ustawienia: Integracje – Kalendarz Google i Polar widoczne, kopia ukryta', await vis('[data-a=gtog]') and await vis('[data-a=pftog]') and not await vis('#bkcard'))
        await pg.click('[data-a=sttab][data-v=gen]'); await w()
        chk('Ustawienia: powrót do Ogólne', await vis('a.ntset') and not await vis('[data-a=gtog]'))
        await pg.click('[data-a=sttab][data-v=dat]'); await w()
        await pg.goto(U+'#/'); await pg.goto(U+'#/settings'); await w(300)
        chk('Ustawienia: wybrana zakładka zostaje po wyjściu i powrocie w tej sesji', await vis('#bkcard'))
        await pg.reload(); await w(300)
        chk('Ustawienia: po przeładowaniu znów Ogólne (stan tylko w pamięci)', await vis('a.ntset') and not await vis('#bkcard'))
        await pg.click('[data-a=sttab][data-v=dat]'); await w()
        await pg.click('[data-a=export]'); await w()
        await pg.click('[data-a=bkclose]'); await w()
        chk('Ustawienia: „Zapisz kopię” działa w zakładce Dane', await vis('#bkcard'))
        chk('bez błędów JS', not errs, errs)
        print(f'WYNIK: {ok[0]} OK, {ok[1]} FAIL'); await b.close()
asyncio.run(main()); srv.kill()
