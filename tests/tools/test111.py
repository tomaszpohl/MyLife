# v95 (Platforma 20): jeden styl kart z linią po lewej i napisy, które nie są ucinane.
#   Tytuły w kolorze modułu, duże liczby białe (czerwone tylko ujemne i Zobowiązania), tytuł 13 px.
#   390 px: nic nie jest zmniejszane. 320 px z powiększoną czcionką (symulacja arkuszem stylów): liczby i tytuły mieszczą się w kartach.
#   320 px, Dieta: nazwa posiłku nad nazwą dania. Dane zmyślone; daty względem „dziś”. Nowych akcji data-a brak.
from paths import ROOT, wait_port
import asyncio, subprocess, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9111','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9111)
U='http://localhost:9111/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')
WHITE='rgb(232, 238, 245)'; RED='rgb(255, 156, 138)'; FIN='rgb(255, 201, 62)'; SET='rgb(82, 219, 149)'; TRAIN='rgb(177, 152, 255)'

SEED="""()=>{ const T=Core.todayKey(), A=(n)=>Core.addDays(T,n), c=Fin.activeCats()[0].id;
 Fin.addExpenses([{date:T,desc:'Zakupy',amt:1280,cat:c}]); Fin.addIncome({date:T,desc:'Zlecenie',amt:12345.6,cat:Fin.ICATS[0].id});
 Fin.addItem('a','Konto',127391);
 Settle.addDebt('recv','Ola',12306,'obiad',T); Settle.addDebt('owe','Marek',45509,'bilety',T);
 for(let i=0;i<12;i++) Train.upsert({id:0,d:A(-i),name:'Trening '+i,tags:[],ex:[]});
 Habits.upsert({name:'Woda',color:'#5BD0E8',days:[]}); Goals.upsert({name:'Zdrowie',status:'active'}); }"""
# symulacja dużej czcionki systemowej: większe rozmiary w arkuszu (dopasowanie w aplikacji musi je zmniejszyć)
BIG="""html:root:root:root:root .topbar h1{font-size:40px!important}
html:root:root:root:root .modules .module .name{font-size:22px!important}
html:root:root:root:root .modules .module .mval .v{font-size:34px!important}
html:root:root:root:root a.dcard.gold .fbig{font-size:52px!important}
html:root:root:root:root .dcard .f3 b{font-size:24px!important}
html:root:root:root:root .tstats > .dcard .v, html:root:root:root:root .htiles .v{font-size:36px!important}
html:root:root:root:root .sumtile .v{font-size:44px!important}"""
# napisy wychodzące poza kartę (prawa krawędź) albo poza swój kontener
CUT="""()=>{ const out=[]; document.querySelectorAll('.modules .module .name,.modules .module .mval .v,a.dcard.gold .fbig,.dcard .f3 b,.tstats > .dcard .v,.htiles .v,.sumtile .v').forEach(e=>{
  const card=e.closest('.module,.dcard,.sumtile,.htiles > div'), r=document.createRange(); r.selectNodeContents(e);
  if(r.getBoundingClientRect().right > card.getBoundingClientRect().right+0.5) out.push(e.textContent); });
 const h=document.querySelector('.topbar h1'); if(h && h.scrollWidth>h.clientWidth+1) out.push('h1 '+h.textContent);
 return out; }"""

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        async def open_(w):
            c=await b.new_context(viewport={'width':w,'height':844}, service_workers='block')
            pg=await c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(U); await pg.evaluate(SEED); await pg.reload(); await pg.wait_for_timeout(300)
            async def go(h): await pg.evaluate("h=>{location.hash=h}", h); await pg.wait_for_timeout(300)
            col=lambda sel: pg.evaluate("s=>{const e=document.querySelector(s); return e?getComputedStyle(e).color:null}", sel)
            return c, pg, go, col

        c,pg,go,col=await open_(390)
        chk('ekran główny: nazwa modułu w kolorze modułu', await col('.module.fin .name')==FIN and await col('.module.train .name')==TRAIN)
        chk('ekran główny: liczba modułu biała', await col('.module.fin .mval .v')==WHITE and await col('.module.train .mval .v')==WHITE)
        chk('ekran główny: „jesteś winien” tylko bez należności – przy należnościach biała', await col('.module.settle .mval .v')==WHITE)
        chk('390: nic nie zmniejszone na ekranie głównym', await pg.locator('[data-fit]').count()==0, await pg.evaluate("()=>[...document.querySelectorAll('[data-fit]')].map(e=>e.textContent)"))
        await go('#/fin')
        chk('Finanse: tytuły trzech kart w kolorze modułu', await col('a.dcard[href="#/fin/result"] .eyebrow')==FIN and await col('.ftoday .eyebrow')==FIN and await col('a.dcard.gold .eyebrow')==FIN)
        chk('Finanse: Wynik dodatni biały', await col('.f3 > div:nth-child(3) b')==WHITE, await col('.f3 > div:nth-child(3) b'))
        chk('Finanse: Przychody i Wydatki w swoich kolorach', await col('.f3 > div:nth-child(1) b')!=WHITE and await col('.f3 > div:nth-child(2) b')!=WHITE)
        await go('#/settle')
        chk('Rozliczenia: Należności – tytuł zielony, liczba biała', await col('.tstats > a:nth-child(1) .eyebrow')==SET and await col('.tstats > a:nth-child(1) .v')==WHITE)
        chk('Rozliczenia: Zobowiązania – tytuł i liczba czerwone', await col('.tstats > a:nth-child(2) .eyebrow')==RED and await col('.tstats > a:nth-child(2) .v')==RED, [await col('.tstats > a:nth-child(2) .eyebrow'), await col('.tstats > a:nth-child(2) .v')])
        await go('#/train')
        chk('Trening: „Ostatni trening” – tytuł w kolorze modułu, data biała', await col('.tstats > a:nth-child(2) .eyebrow')==TRAIN and await col('.tstats > a:nth-child(2) .v')==WHITE)
        chk('Trening: blok Bento bez zmian (ciemny tekst)', await col('.tstats > a:nth-child(1) .v')!=WHITE)
        await go('#/summary')
        chk('Podsumowanie: Wynik dodatni biały, tytuł w kolorze modułu', await col('.sumtile .v')==WHITE and await col('.sumtile .l')==FIN, [await col('.sumtile .v'), await col('.sumtile .l')])
        await pg.evaluate("()=>{ Fin.addExpenses([{date:Core.todayKey(),desc:'Duży',amt:99999,cat:Fin.activeCats()[0].id}]); }")
        await go('#/'); await go('#/summary')
        chk('Podsumowanie: Wynik ujemny czerwony', await col('.sumtile .v')==RED)
        await go('#/notif')
        bg=await pg.evaluate("()=>getComputedStyle(document.querySelector('.ntcard[data-k=day]')).backgroundColor")
        chk('Powiadomienia: karta na ciemnym tle', bg=='rgb(20, 28, 39)', bg)
        await c.close()

        c,pg,go,col=await open_(320)
        await pg.add_style_tag(content=BIG); await pg.evaluate("()=>window.dispatchEvent(new Event('resize'))"); await pg.wait_for_timeout(300)
        for h,n in (('#/','ekran główny'),('#/summary','Podsumowanie miesiąca'),('#/fin','Finanse'),('#/settle','Rozliczenia'),('#/train','Trening'),('#/habits','Nawyki'),('#/train/recur','Aktywności cykliczne'),('#/notif','Powiadomienia')):
            await go(h)
            cut=await pg.evaluate(CUT)
            chk(f'320 + duża czcionka, {n}: nic nie ucięte', cut==[], cut)
        await c.close()

        # Dieta: karta „Dziś” na 320 px – układ sprawdzany na wstawionym wierszu (bez importu jadłospisu)
        for w,above in ((320,True),(390,False)):
            c,pg,go,col=await open_(w); await go('#/diet')
            r=await pg.evaluate("""()=>{ const s=document.querySelector('#app main'); const d=document.createElement('div'); d.className='dcard accent';
              d.innerHTML='<button class="dmeal"><div class="slot">Podwieczorek</div><div class="nm">Kanapki z mozzarellą</div><div class="kc">274 kcal</div></button>'; s.prepend(d);
              const a=d.querySelector('.slot').getBoundingClientRect(), b=d.querySelector('.nm').getBoundingClientRect(); return [a.bottom<=b.top+0.5, a.right<=b.left+0.5]; }""")
            chk(f'Dieta {w} px: nazwa posiłku {"nad" if above else "obok"} nazwy dania', r[0] if above else (r[1] and not r[0]), r)
            await c.close()
        chk('brak błędów JS', not errs, errs[:3])
        await b.close()

asyncio.run(main())
srv.kill()
print(f'--- {ok[0]} OK, {ok[1]} FAIL'); sys.exit(1 if ok[1] else 0)
