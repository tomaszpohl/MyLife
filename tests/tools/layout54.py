# Audyt układu: górny pasek i dolny pasek widoczne, przewija się tylko środek; brak poziomego przewijania.
import asyncio, subprocess, time, sys, os, json
from playwright.async_api import async_playwright
PORT=int(os.environ.get('PORT','8961')); ROOT=os.environ.get('ROOT','/home/claude/mylive')
srv = subprocess.Popen([sys.executable,'-m','http.server',str(PORT),'-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
U=f'http://localhost:{PORT}/'
PDF='/home/claude/pdfs/named/Tomasz_Pohl_jadłospis_2_modyfikacja_06.07.2026.pdf'
SH=os.environ.get('SH','/home/claude/tools/shots54/'); os.makedirs(SH, exist_ok=True)
SIZES=[('pixel9pro',412,915),('p9chrome',412,803),('p9zoom130',317,617),('s360',360,780),('s320',320,640),('s390',390,844)]
if os.environ.get('SIZES'): SIZES=[s for s in SIZES if s[0] in os.environ['SIZES'].split(',')]
SEED="""()=>{ const T=Core.todayKey(), A=(n)=>Core.addDays(T,n);
 for (let i=0;i<14;i++){ const b=Core.blankTask(T); b.title='Zadanie numer '+(i+1)+(i%3?'':' z dłuższym tytułem do zawinięcia'); if(i<3) b.time='1'+i+':00'; Core.upsert(b); }
 TrainRec.upsert({id:0,name:'Spacer',dur:'30',start:A(-40),rep:{type:'daily'},habit:true});
 const S=(kg,r)=>({name:'Wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:kg,reps:r}]});
 for (let i=0;i<12;i++) Train.upsert({id:0,d:A(-3*i),name:'Klatka '+i,tags:['siłowy'],ex:[S(40+i,10),{name:'Rower',kind:'car',min:20,iv:false,ivs:[],watts:150+i,km:5}]});
 const c=Fin.activeCats()[0].id; const ex=[]; for(let i=0;i<30;i++) ex.push({date:A(-i),desc:'Wydatek '+i,amt:10+i,cat:Fin.activeCats()[i%5].id}); Fin.addExpenses(ex);
 Fin.addIncome({date:A(-5),desc:'Pensja',amt:8000,cat:Fin.ICATS[0].id});
 Fin.addItem && Fin.addItem('a','Konto',10000); Fin.addItem && Fin.addItem('l','Kredyt',3000);
 for(let i=0;i<6;i++) Settle.addDebt(i%2?'owe':'recv','Osoba '+i,100+i,'za coś',A(-i));
 const g=Settle.addGroup('Wyjazd',['Ja','Ania','Bartek']); for(let i=0;i<8;i++) Settle.addPay(g.id,['Ja','Ania','Bartek'][i%3],50+i,'płatność '+i,T,[]); Settle.setMe(g.id,'Ja');
 ['Woda 2 l','Czytanie 20 min','Spacer 30 min','Medytacja','Bez słodyczy','Joga','Rozciąganie','Dziennik'].forEach((n,i)=>Habits.upsert({name:n,color:'#5BD0E8',days:[],sync:i<3}));
 for(let i=0;i<10;i++) Diet.setWeight && Diet.setWeight(A(-i), 84-i*0.1);
 return { g:g.id, t:Core.all()[0].id, w:Train.list()[0].id };
}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        ctx=await b.new_context(viewport={'width':412,'height':915}); pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(200)
        # jadłospis z PDF
        await pg.goto(U+'#/settings'); await pg.wait_for_timeout(100)
        if await pg.locator('[data-a=dpickpdf]').count()==0: await pg.click('[data-a=dsetgroup]')
        async with pg.expect_file_chooser() as fc: await pg.click('[data-a=dpickpdf]')
        await (await fc.value).set_files(PDF); await pg.click('[data-a=dimport]'); await pg.wait_for_selector('.modal-wrap', timeout=60000)
        await pg.click('[data-a=dfirstok]'); await pg.wait_for_timeout(150)
        if await pg.locator('[data-a=dsimok]').count(): await pg.click('[data-a=dsimok]'); await pg.wait_for_timeout(150)
        await pg.evaluate("Diet.activate(Diet.menus()[0].id, Core.addDays(Core.todayKey(),-3))")
        ids=await pg.evaluate(SEED)
        st=await pg.evaluate("JSON.stringify(Object.fromEntries(Object.keys(localStorage).map(k=>[k,localStorage[k]])))")
        mid=await pg.evaluate("Diet.menus()[0].id")
        R=['#/','#/today','#/summary','#/plan/day','#/plan/week','#/plan/month','#/task/new',f"#/task/{ids['t']}",'#/settings','#/syncerr','#/notif','#/search',
           '#/diet','#/diet/menus',f'#/diet/menu/{mid}','#/diet/plan','#/diet/shop','#/diet/journal','#/diet/weight','#/diet/body',
           '#/fin','#/fin/worth','#/fin/exp','#/fin/exp/cat','#/fin/plan','#/fin/cush','#/fin/goals','#/fin/inv','#/fin/result',
           '#/train','#/train/plan','#/train/plan/new','#/train/cal','#/train/history','#/train/progress','#/train/recur','#/train/edit/new',f"#/train/day/{ids['w']}",
           '#/settle','#/settle/debts','#/settle/debts/owe','#/settle/groups',f"#/settle/group/{ids['g']}",f"#/settle/calc/{ids['g']}",
           '#/habits','#/habits/progress','#/habits/edit/new']
        out=[]
        for name,w,h in SIZES:
            c2=await b.new_context(viewport={'width':w,'height':h}, **({'is_mobile':True,'has_touch':True,'device_scale_factor':3} if os.environ.get('MOBILE') else {})); q=await c2.new_page(); q.on('pageerror', lambda e: errs.append(str(e)))
            await q.goto(U); await q.evaluate("(s)=>{ localStorage.clear(); const o=JSON.parse(s); Object.keys(o).forEach(k=>localStorage.setItem(k,o[k])); }", st); await q.reload(); await q.wait_for_timeout(200)
            for r in R:
                await q.goto(U+r); await q.wait_for_timeout(180)
                m=await q.evaluate("""()=>{
                  const W=innerWidth, H=innerHeight, se=document.scrollingElement;
                  const res={ docScroll: se.scrollHeight>H+1, hscroll: se.scrollWidth>W+1 };
                  const top=document.querySelector('.topbar, .hometop'); const nav=document.querySelector('.navbar');
                  const foot=document.querySelector('.footbar, .hfoot, .tfoot, .quickadd');
                  const vis=(e)=>{ if(!e) return null; const r=e.getBoundingClientRect(); return r.top>=-1 && r.bottom<=H+1; };
                  res.top=vis(top); res.nav=nav?vis(nav):'-'; res.foot=foot?vis(foot):'-';
                  // przewijany środek
                  const scs=[...document.querySelectorAll('#app *')].filter(e=>{ const s=getComputedStyle(e); return /(auto|scroll)/.test(s.overflowY) && e.scrollHeight>e.clientHeight+2 && e.clientHeight>100; });
                  res.scroller=scs.map(e=>e.className.split(' ')[0]||e.tagName).slice(0,2).join(',');
                  // obcięte: element poza ekranem w pionie, bez przewijanego przodka
                  const clipped=[];
                  document.querySelectorAll('#app button, #app a, #app input, #app .card, #app h1').forEach(e=>{ const r=e.getBoundingClientRect(); if(!r.height) return;
                    let a=e.parentElement, inScroll=false; while(a && a.id!=='app'){ const s=getComputedStyle(a); if(/(auto|scroll)/.test(s.overflowY)||/(auto|scroll)/.test(s.overflowX)){inScroll=true;break;} a=a.parentElement; }
                    if(!inScroll && (r.bottom>H+1 || r.right>W+1)) clipped.push((e.textContent||e.getAttribute('aria-label')||e.tagName).trim().slice(0,25)); });
                  res.clipped=clipped.slice(0,3);
                  const wide=[]; document.querySelectorAll('#app *').forEach(e=>{ const r=e.getBoundingClientRect(); if(r.width && r.right>W+1){ let a=e.parentElement,ok=false; while(a&&a.id!=='app'){ if(/(auto|scroll|hidden|clip)/.test(getComputedStyle(a).overflowX)){ok=true;break;} a=a.parentElement;} if(!ok) wide.push(e.className||e.tagName);} });
                  res.wide=wide.slice(0,3);
                  return res; }""")
                m['r']=r; m['size']=name; out.append(m)
                if name=='pixel9pro' or r in ('#/plan/day','#/train/progress'): await q.screenshot(path=SH+f"{name}_{r.strip('#/').replace('/','_') or 'home'}.png")
            await c2.close()
        bad=[m for m in out if m['docScroll'] or m['hscroll'] or m['top'] is False or m['nav'] is False or m['foot'] is False or m['clipped'] or m['wide']]
        for m in bad: print('PROBLEM', m['size'], m['r'], {k:m[k] for k in ('docScroll','hscroll','top','nav','foot','clipped','wide','scroller')})
        print('ekranów:', len(R), 'rozmiarów:', len(SIZES), 'problemów:', len(bad), 'błędy JS:', errs[:3])
        json.dump(out, open(SH+'layout.json','w'), ensure_ascii=False, indent=1)
        await b.close()
asyncio.run(main()); srv.kill()
