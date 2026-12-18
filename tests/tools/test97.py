# v85 (Platforma 7): pola dotykowe co najmniej 44×44 px bez zmiany wyglądu.
#   Elementy: `.fpclear` (Finanse · Plan, czyszczenie frazy), `.frcatlink` (Finanse · Wynik), `.tplmsg button` (Trening · Plan,
#   komunikat po „Zaplanuj trening”), `.slink` (Rozliczenia · Wyliczenie: „Cofnij”, „Zobacz w …”).
#   Obszar trafienia sprawdza elementFromPoint w punktach 44×44 wokół widocznego elementu oraz dotknięcie poza jego widoczną ramką;
#   sąsiedzi (pole tekstowe obok `.fpclear`) nie mogą być przesłonięci. Widoki 390×844 i 360×640. Dane zmyślone, bez zależności od dnia tygodnia.
from paths import ROOT, wait_port
import asyncio, subprocess, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9097','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9097)
U='http://localhost:9097/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

# wynik: widoczna ramka elementu i trafienia w 9 punktach obszaru max(szerokość,44)×max(wysokość,44) (1 px od brzegu)
HITS="""(sel)=>{ const el=document.querySelector(sel); if(!el) return null; el.scrollIntoView({block:'center'});
  const b=el.getBoundingClientRect(), cx=b.left+b.width/2, cy=b.top+b.height/2, hw=Math.max(b.width,44)/2-1, hh=Math.max(b.height,44)/2-1;
  const own=(x,y)=>{ const t=document.elementFromPoint(x,y); return !!t && (t===el||el.contains(t)); };
  const pts=[[0,0],[-hw,-hh],[hw,-hh],[-hw,hh],[hw,hh],[0,-hh],[0,hh],[-hw,0],[hw,0]];
  return { box:[b.left,b.top,b.width,b.height], cx, cy, hit:pts.map(p=>own(cx+p[0],cy+p[1])), above:own(cx,cy-Math.max(b.height,44)/2-2), below:own(cx,cy+Math.max(b.height,44)/2+2) }; }"""
SIZE="""(sel)=>[...document.querySelectorAll(sel)].map(e=>{ const b=e.getBoundingClientRect(); return [Math.round(b.width*10)/10, Math.round(b.height*10)/10]; })"""

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for (W,H) in [(390,844),(360,640)]:
            c=await b.new_context(viewport={'width':W,'height':H}, has_touch=True, is_mobile=True, service_workers='block')
            pg=await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
            ev=pg.evaluate; w=lambda ms=150: pg.wait_for_timeout(ms)
            T=lambda n: f'[{W}×{H}] {n}'
            tap=lambda x,y: pg.touchscreen.tap(x,y)
            await pg.goto(U); await ev("localStorage.clear()"); await pg.reload(); await w(250)
            await ev("""()=>{ const T=Core.todayKey();
              Fin.addExpenses([{date:T,desc:'Zakupy',amt:97.4,cat:'food'}]); Fin.addIncome({date:T,desc:'Pensja',amt:5000,cat:Fin.ICATS[0].id});
              Train.planUpsert({name:'Push',tags:[],ex:[{name:'Rower',kind:'car',min:10,iv:false,ivs:[],watts:null,km:null}]});
              const g=Settle.addGroup('Wyjazd',['Ja','Ania','Bartek']); Settle.addPay(g.id,'Ania',300,'nocleg',T,[]); Settle.addPay(g.id,'Bartek',150,'paliwo',T,[]); Settle.setMe(g.id,'Ja'); window.__gid=g.id;
              const h=Settle.addGroup('Weekend',['Ja','Ola']); Settle.addPay(h.id,'Ola',200,'kolacja',T,[]); Settle.setMe(h.id,'Ja'); window.__gid2=h.id; }""")

            # ---------- .fpclear: Finanse · Plan ----------
            await pg.goto(U+'#/fin/plan'); await w(250)
            await pg.fill('[data-in=fin-planq]','a'); await w(150)
            r=await ev(HITS, '.fpclear')
            chk(T('fpclear: widoczny, ramka 36×36 bez zmiany'), r and round(r['box'][2])==36 and round(r['box'][3])==36, r and r['box'])
            chk(T('fpclear: 9 punktów obszaru 44×44 trafia w przycisk'), r and all(r['hit']), r and r['hit'])
            chk(T('fpclear: poza obszarem (2 px nad i pod) nie jest przyciskiem'), r and not r['above'] and not r['below'])
            inp=await ev("()=>{const i=document.querySelector('[data-in=fin-planq]').getBoundingClientRect(); const b=document.querySelector('.fpclear').getBoundingClientRect(); const t=document.elementFromPoint(i.right-1,i.top+i.height/2), m=document.elementFromPoint(i.left+i.width/2,i.top+i.height/2), g=document.elementFromPoint(b.left-5,b.top+b.height/2); return [t&&t.dataset.in, m&&m.dataset.in, !!g&&!g.closest('.fpclear')];}")
            chk(T('fpclear: pole tekstowe obok nie jest przesłonięte (prawy brzeg i środek pola); 5 px na lewo od przycisku to nie przycisk'), inp[0]=='fin-planq' and inp[1]=='fin-planq' and inp[2], inp)
            await tap(r['cx']+20, r['cy']); await w(150)
            chk(T('fpclear: dotknięcie 20 px od środka (poza widoczną ramką) czyści frazę'), await ev("document.querySelector('[data-in=fin-planq]').value")=='')

            # ---------- .frcatlink: Finanse · Wynik ----------
            await pg.goto(U+'#/fin/result'); await w(250)
            r=await ev(HITS, '.frcatlink')
            chk(T('frcatlink: 9 punktów obszaru trafia w link'), r and all(r['hit']), r and r['hit'])
            chk(T('frcatlink: wysokość widoczna jak dotąd (36 px); poza obszarem nie jest linkiem'), r and round(r['box'][3])==36 and not r['above'] and not r['below'], r and r['box'])
            await tap(r['cx'], r['box'][1]+r['box'][3]+3); await w(200)
            chk(T('frcatlink: dotknięcie 3 px pod linkiem otwiera Wydatki · Kategorie'), await ev("location.hash")=='#/fin/exp/cat')

            # ---------- .tplmsg button: Trening · Plan ----------
            await pg.goto(U+'#/train/plan'); await w(250)
            await pg.locator('[data-a=trsched]').first.tap(); await w(120); await pg.locator('[data-a=dptoday]').first.tap(); await w(200)
            r=await ev(HITS, '.tplmsg button')
            chk(T('tplmsg: komunikat z przyciskiem jest widoczny'), r is not None)
            chk(T('tplmsg button: 9 punktów obszaru trafia w przycisk'), r and all(r['hit']), r and r['hit'])
            chk(T('tplmsg button: widoczna wysokość jak dotąd (32 px); poza obszarem nie jest przyciskiem'), r and round(r['box'][3])==32 and not r['above'] and not r['below'], r and r['box'])
            await tap(r['cx'], r['box'][1]-4); await w(200)
            chk(T('tplmsg button: dotknięcie 4 px nad przyciskiem otwiera plan dnia'), await ev("location.hash")=='#/plan/day')

            # ---------- .slink: Rozliczenia · Wyliczenie ----------
            gid=await ev("window.__gid"); await pg.goto(U+f'#/settle/calc/{gid}'); await w(250)
            await pg.locator('[data-a=scmove][data-v=owe]').tap(); await w(120); await pg.locator('[data-a=scimno]').tap(); await w(200)
            sz=await ev(SIZE, '.slink')
            chk(T('slink: „Cofnij” i „Zobacz w Zobowiązaniach” – oba co najmniej 44×44'), len(sz)==2 and all(x[0]>=43.99 and x[1]>=43.99 for x in sz), sz)
            gid2=await ev("window.__gid2"); await pg.goto(U+f'#/settle/calc/{gid2}'); await w(250)
            await pg.locator('[data-a=scmove][data-v=owe]').tap(); await w(120); await pg.locator('[data-a=scimyes]').tap(); await w(150)
            await pg.locator('[data-a=scxtog]').tap(); await w(100); await pg.locator('#sxclist .fddopt').first.tap(); await w(100); await pg.locator('[data-a=scxok]').tap(); await w(200)
            sz=await ev(SIZE, '.slink')
            chk(T('slink: „Zobacz w Wydatkach” (przycisk) i pozostałe co najmniej 44×44'), len(sz)>=1 and all(x[0]>=43.99 and x[1]>=43.99 for x in sz) and await pg.locator('[data-a=scexp]').count()==1, sz)
            r=await ev(HITS, '[data-a=scexp]')
            chk(T('slink: 9 punktów obszaru trafia w przycisk'), r and all(r['hit']), r and r['hit'])
            chk(T('bez błędów strony'), not errs, errs)
            await c.close()
        await b.close()
asyncio.run(main()); srv.kill()
print('RAZEM OK', ok[0], 'FAIL', ok[1])
if ok[1]: sys.exit(1)
