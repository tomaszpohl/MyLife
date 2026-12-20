from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys, os
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8954','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8954)
U='http://localhost:8954/'; SH=shots('54t'); os.makedirs(SH, exist_ok=True)
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        ctx=await b.new_context(viewport={'width':412,'height':915}, is_mobile=True, has_touch=True, device_scale_factor=3)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(200)
        await pg.evaluate("""()=>{ const T=Core.todayKey();
          for(let i=0;i<20;i++){ const b=Core.blankTask(T); b.title='Zadanie '+(i+1); Core.upsert(b); }
          TrainRec.upsert({id:0,name:'Spacer',dur:'30',start:Core.addDays(T,-10),rep:{type:'daily'}});
          const pl=Train.planUpsert({id:0,name:'Klatka A',tags:[],ex:[{name:'Wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:40,reps:10}]}]}); Train.schedule(pl.id||pl, T);
          Settle.addDebt('owe','Ania',50,'obiad',T,T);
          Habits.upsert({name:'Woda',color:'#5BD0E8',days:[],sync:true});
          for(let i=0;i<12;i++){ const S=(kg)=>({name:'Wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:kg,reps:10}]}); Train.upsert({id:0,d:Core.addDays(T,-2*i),name:'K'+i,tags:[],ex:[S(40+i)]}); }
        }""")
        # 1. układ: strona się nie przewija, paski widoczne
        await pg.goto(U+'#/plan/day'); await pg.wait_for_timeout(200)
        lay=await pg.evaluate("""()=>{ const a=document.getElementById('app'), s=getComputedStyle(a), q=document.querySelector('.footbar, .quickadd, .addrow') || document.querySelector('input[placeholder*="Szybko"]'); const r=q.getBoundingClientRect();
          return { pos:s.position, doc: document.scrollingElement.scrollHeight<=innerHeight, body:getComputedStyle(document.body).overflow, qb:r.bottom, H:innerHeight, list: document.querySelector('.list').scrollHeight>document.querySelector('.list').clientHeight }; }""")
        chk('#app przypięty do okna (position: fixed)', lay['pos']=='fixed')
        chk('strona się nie przewija (body overflow hidden, brak nadmiaru)', lay['doc'] and lay['body']=='hidden')
        chk('Plan dnia: 20+ zadań przewija się w liście', lay['list'])
        chk('„Szybko dodaj zadanie” widoczne na dole ekranu', lay['qb']<=lay['H'], lay)
        # przewinięcie listy nie rusza paska dodawania ani nagłówka
        await pg.mouse.move(200,500); await pg.mouse.wheel(0,3000); await pg.wait_for_timeout(200)
        pos=await pg.evaluate("""()=>{ const q=document.querySelector('input[placeholder*="Szybko"]').getBoundingClientRect(); const t=document.querySelector('.topbar').getBoundingClientRect(); return [q.bottom<=innerHeight, t.top>=0, document.querySelector('.list').scrollTop>0, window.scrollY]; }""")
        chk('po przewinięciu: nagłówek i pole dodawania na miejscu, lista przewinięta, okno nie', pos[0] and pos[1] and pos[2] and pos[3]==0, pos)
        await pg.screenshot(path=SH+'day_scrolled.png')
        # próba przewinięcia całego dokumentu
        await pg.evaluate("window.scrollTo(0,500); document.documentElement.scrollTop=500; document.body.scrollTop=500")
        chk('dokument nie daje się przewinąć', await pg.evaluate("window.scrollY===0 && document.body.scrollTop===0"))
        # 2. kolory modułów
        cols=await pg.evaluate("""()=>[...document.querySelectorAll('.row-wrap.mod')].map(w=>[w.className.match(/mod-(\\w+)/)[1], getComputedStyle(w.querySelector('.row')).borderLeftWidth, getComputedStyle(w.querySelector('.row')).borderLeftColor, (w.querySelector('.srcpill')||{}).textContent])""")
        d={c[0]:c for c in cols}
        chk('plan treningu: pasek 4 px w kolorze Planu (v91), „Trening · plan treningu”', 'train' in d and any(c[3]=='Trening · plan treningu' and c[1]=='4px' and c[2]=='rgb(111, 177, 255)' for c in cols), cols)
        chk('aktywność: „Trening · aktywność” (bez dopisku „· aktywność”)', any(c[3]=='Trening · aktywność' for c in cols) and '· aktywność' not in await pg.inner_text('.act-wrap[data-act] .rep'))
        chk('Rozliczenia: zieleń', any(c[0]=='settle' and c[2]=='rgb(111, 177, 255)' and c[3]=='Rozliczenia' for c in cols))
        chk('Nawyki: limonka, „Nawyki · podzadania”', any(c[0]=='habit' and c[2]=='rgb(111, 177, 255)' and c[3]=='Nawyki · podzadania' for c in cols))
        chk('zwykłe zadanie bez paska modułu', await pg.evaluate("getComputedStyle(document.querySelector('.row-wrap:not(.mod) .row')).borderLeftWidth")=='1px')
        await pg.click('.act-wrap[data-act] [data-a=actdone]'); await pg.wait_for_timeout(100)
        chk('odhaczona aktywność: pole wyboru w kolorze modułu', await pg.evaluate("getComputedStyle(document.querySelector('.act-wrap[data-act] .check .box')).backgroundColor")=='rgb(111, 177, 255)')
        await pg.evaluate("window.Notif && 0"); await pg.goto(U+'#/plan/week'); await pg.wait_for_timeout(150)
        await pg.evaluate("()=>{ const b=document.querySelector('[data-a=wexpand], [data-a=wall]'); if(b) b.click(); }"); await pg.wait_for_timeout(150)
        wt=await pg.inner_text('main')
        chk('Tydzień: etykiety „Trening · plan treningu” i „Trening · aktywność”', 'Trening · plan treningu' in wt and 'Trening · aktywność' in wt and '· aktywność\n' not in wt.replace('Trening · aktywność',''))
        await pg.goto(U+'#/plan/month'); await pg.wait_for_timeout(150)
        mt=await pg.inner_text('main')
        chk('Miesiąc: te same etykiety', 'Trening · plan treningu' in mt and 'Trening · aktywność' in mt)
        # 3. Postępy treningu: dolny pasek widoczny
        await pg.goto(U+'#/train/progress'); await pg.wait_for_timeout(200)
        nb=await pg.evaluate("()=>{ const r=document.querySelector('.navbar').getBoundingClientRect(); return r.bottom<=innerHeight && r.top>innerHeight-120; }")
        chk('Postępy treningu: dolny pasek na dole ekranu', nb)
        await pg.evaluate("()=>{ const t=document.querySelector('[data-a=trtbl], [data-a=trtab], .ttblhead'); if(t) t.click(); }"); await pg.wait_for_timeout(150)
        await pg.mouse.move(200,500); await pg.mouse.wheel(0,3000); await pg.wait_for_timeout(200)
        chk('Postępy po przewinięciu: pasek dalej widoczny, okno nieprzewinięte', await pg.evaluate("()=>{ const r=document.querySelector('.navbar').getBoundingClientRect(); return r.bottom<=innerHeight && window.scrollY===0; }"))
        await pg.screenshot(path=SH+'progress.png')
        # 4. Postępy nawyków
        await pg.evaluate("""()=>{ const T=Core.todayKey(); const h=Habits.own()[0]; ['-1','-2','-4'].forEach(n=>Habits.setDone(h, Core.addDays(T,+n), true)); }""")
        await pg.evaluate("()=>{ const d=JSON.parse(localStorage['mylife.habits.v1']); d.list[0].from=Core.addDays(Core.todayKey(),-9); localStorage['mylife.habits.v1']=JSON.stringify(d); Habits.reload(); }")
        await pg.goto(U+'#/habits/progress'); await pg.wait_for_timeout(150)
        chk('okresy: 7 dni / 30 dni / Cały okres, domyślnie 30 dni', [await pg.locator('.hper button').nth(i).inner_text() for i in range(3)]==['7 dni','30 dni','Cały okres'] and await pg.get_attribute('.hper button.on','data-v')=='m')
        t=await pg.inner_text('.hpall')
        chk('karta: REALIZACJA · OSTATNIE 30 DNI, 30%, z 10 dni porzucone 6 (v61 NW1: dzisiejszy niezaznaczony liczy się do zaplanowanych)', 'OSTATNIE 30 DNI' in t.upper() and '30%' in t and 'Zrealizowane 3 z 10' in t and 'porzucone: 6' in t, t.replace('\n',' | '))
        c=await pg.inner_text('.hpcard >> nth=0')
        chk('karta nawyku: seria teraz 2? najdłuższa, porzucone, kafelki', 'seria teraz' in c and 'najdłuższa seria' in c and 'porzucone' in c, c.replace('\n',' | '))
        k=[await pg.locator('.hpcard >> nth=0 >> .hk3 b').nth(i).inner_text() for i in range(3)]
        chk('seria teraz 2 (wczoraj i przedwczoraj), najdłuższa 2, porzucone 6', k==['2','2','6'], k)
        chk('30 dni: 10 kwadratów (od początku nawyku), dziś obrysem', await pg.locator('.hpcard >> nth=0 >> .hdots .d > span').count()==10 and 'dziś' in (await pg.get_attribute('.hpcard >> nth=0 >> .hdots .d > span >> nth=-1','title')))
        await pg.click('[data-a=hpper][data-v=w]'); await pg.wait_for_timeout(80)
        t=await pg.inner_text('.hpall')
        chk('7 dni: Zrealizowane 3 z 7, porzucone 3 (v61 NW1: dziś liczy się do zaplanowanych, nie do porzuconych)', 'Zrealizowane 3 z 7' in t and 'porzucone: 3' in t, t.replace('\n',' | '))
        chk('7 dni: 7 kwadratów', await pg.locator('.hpcard >> nth=0 >> .hdots .d > span').count()==7)
        await pg.click('[data-a=hpper][data-v=a]'); await pg.wait_for_timeout(80)
        chk('Cały okres: bez kwadratów', await pg.locator('.hdots').count()==0 and 'CAŁY OKRES' in (await pg.inner_text('.hpall')).upper())
        chk('bez wykresu 8 tygodni i kafelka „Zrobione”, bez ołówka', await pg.locator('.hweeks').count()==0 and 'ZROBIONE' not in (await pg.inner_text('main')).upper() and await pg.locator('.hpcard .hpen').count()==0)
        await pg.screenshot(path=SH+'habits_progress.png')
        # 5. Miesiąc na niskim ekranie
        c2=await b.new_context(viewport={'width':317,'height':617}, is_mobile=True, has_touch=True, device_scale_factor=3); q=await c2.new_page()
        await q.goto(U); await q.evaluate("()=>{ for(let i=0;i<6;i++){ const b=Core.blankTask(Core.todayKey()); b.title='Z '+i; Core.upsert(b);} }")
        await q.goto(U+'#/plan/month'); await q.wait_for_timeout(200)
        chk('Miesiąc 317×617: „Dodaj zadanie” w całości na ekranie, kalendarz przewijany', await q.evaluate("()=>{ const f=document.querySelector('.footbar').getBoundingClientRect(); const m=document.querySelector('.mscroll'); return f.bottom<=innerHeight+0.5 && m.scrollHeight>m.clientHeight; }"))
        await q.screenshot(path=SH+'month_small.png'); await c2.close()
        chk('bez błędów JS', not errs, errs)
        await b.close()
asyncio.run(main()); srv.kill()
print('WYNIK', ok)
