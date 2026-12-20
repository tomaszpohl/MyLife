# v87 (claude/spec/planer.md). Planer 3 – uchwyt i pole wyboru podzadań w kolorze modułu (Dzień, formularz, Tydzień, Miesiąc;
#   zwrot, plan treningu, Nawyki, Cele); Planer 4 – kafelek „Godzina” (z godziną) jak „Powtarzanie”. Dane zmyślone;
#   test nie zależy od dnia tygodnia ani od daty (dzień = dzisiejszy, dane budowane względem niego).
from paths import ROOT, wait_port
import asyncio, subprocess, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9102','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9102)
U='http://localhost:9102/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if (x!='' and not c) else '')

COL="""(sel)=>[...document.querySelectorAll(sel)].map(e=>{const s=getComputedStyle(e); return {c:s.color,b:s.borderTopColor,bg:s.backgroundColor};})"""

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        ctx=await b.new_context(viewport={'width':390,'height':844}, service_workers='block', locale='pl-PL')
        pg=await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script("window.__pick=0; HTMLInputElement.prototype.showPicker=function(){ window.__pick++; };")
        ev=pg.evaluate; w=lambda ms=200: pg.wait_for_timeout(ms)
        await pg.goto(U); await ev("localStorage.clear()"); await pg.reload(); await w(300)
        ids=await ev("""()=>{ const k=Core.todayKey(), subs=()=>[{id:'s1',title:'jeden'},{id:'s2',title:'dwa'}];
          Settle.addDebt('recv','Ola',10,'obiad',k,k);
          const pl=Train.planUpsert({name:'Plan siłowy', ex:[], tags:[]}); Train.schedule(pl.id,k);
          Core.all().forEach(t=>{ t.subs=subs(); Core.upsert(t); });
          const own=Core.blankTask(k); own.title='Własne'; own.subs=subs(); own.time='14:30'; Core.upsert(own);
          Core.all().forEach(t=>Core.toggleSub(t.id,k,'s1'));
          ['Woda','Czytanie'].forEach(n=>Habits.upsert({name:n,color:'#5BD0E8',days:[],sync:true}));
          Habits.setDone(Habits.syncFor(k)[0],k,true);
          const g=Goals.upsert({name:'Zdrowie',status:'active'}).goal; g.ms=[{id:1,name:'Etap',steps:[{id:1,name:'A',done:false},{id:2,name:'B',done:true}],due:null,done:false}]; Goals.upsert(Object.assign({},g,{id:g.id}));
          return Object.fromEntries(Core.all().map(t=>[t.debt?'zwrot':t.tplan?'plan':'wlasne', t.id])); }""")
        await pg.goto(U+'#/plan'); await w(400)
        for i in ids.values(): await pg.click(f'.row-wrap[data-id="{i}"] .subtog'); await w(80)
        for i in ('hab','goal'): await pg.click(f'.row-wrap[data-id={i}] .subtog'); await w(80)
        row=lambda i: f'.row-wrap[data-id="{i}"]'
        mc={}
        # ---------- Planer 3: Dzień ----------
        for n,i in (('zwrot',ids['zwrot']),('plan',ids['plan']),('Nawyki','hab'),('Cele','goal')):
            m=(await ev(COL, row(i)+' .row .check .box'))[0]['b']; mc[n]=m
            boxes=await ev(COL, row(i)+' .subchk .box')
            chk(f'Dzień, {n}: puste pole podzadania w kolorze modułu', boxes[-1]['b']==m, (m,boxes))
            done=[x for x in boxes if x['bg']==m]
            chk(f'Dzień, {n}: zaznaczone podzadanie wypełnione kolorem modułu', len(done)>=1 and done[0]['b']==m, (m,boxes))
        for n in ('zwrot','plan'):
            g=await ev(COL, row(ids[n])+' .subpanel .subgrip')
            chk(f'Dzień, {n}: uchwyt podzadania w kolorze modułu', len(g)==2 and all(x['c']==mc[n] for x in g), (mc[n],g))
        chk('Nawyki i Cele: nadal bez uchwytu podzadań', await pg.locator('.hab-wrap .subgrip').count()==0)
        og=await ev(COL, row(ids['wlasne'])+' .subpanel .subgrip'); ob=await ev(COL, row(ids['wlasne'])+' .subchk .box')
        chk('zadanie własne: uchwyt neutralny, pole w kolorze Planu lub neutralne (v91)', all(x['c'] not in mc.values() for x in og) and all(x['b'] in (mc['zwrot'],'rgb(100, 118, 140)') for x in ob), (og,ob))
        # ---------- formularz ----------
        FM={'zwrot':'rgb(82, 219, 149)','plan':'rgb(177, 152, 255)'}   # v91: formularz w kolorze swojego modułu (Dzień w jednym kolorze Planu)
        for n in ('zwrot','plan'):
            await ev("(i)=>{ location.hash='#/task/'+i; }", ids[n]); await w(400)
            g=await ev(COL,'.subcard .subgrip'); bx=await ev(COL,'.subcard .subchk .box')
            chk(f'formularz, {n}: uchwyt w kolorze modułu', len(g)==2 and all(x['c']==FM[n] for x in g), (FM[n],g))
            chk(f'formularz, {n}: pole w kolorze modułu', all(x['b']==FM[n] for x in bx), (FM[n],bx))
        await ev("(i)=>{ location.hash='#/task/'+i; }", ids['wlasne']); await w(400)
        g=await ev(COL,'.subcard .subgrip')
        chk('formularz, zadanie własne: uchwyt bez koloru modułu', all(x['c'] not in mc.values() for x in g), g)
        # ---------- Tydzień, Miesiąc ----------
        for nm,h in (('Tydzień','#/plan/week'),('Miesiąc','#/plan/month')):
            await pg.goto(U+'#/'); await pg.goto(U+h); await w(500)
            if nm=='Tydzień' and 'Rozwiń wszystko' in await pg.inner_text('[data-a=wall]'): await pg.click('[data-a=wall]'); await w(200)
            for n in ('zwrot','plan','wlasne'):
                s=f'.subtog[data-s*="{ids[n]}"]'
                if await pg.locator(s).count(): await pg.locator(s).first.click(); await w(100)
            for n in ('zwrot','plan'):
                bx=await ev(COL, f'.subwrap:has(.subtog[data-s*="{ids[n]}"]) .subro .b')
                chk(f'{nm}, podgląd {n}: pola w kolorze modułu', len(bx)==2 and all(x['b']==mc[n] for x in bx) and any(x['bg']==mc[n] for x in bx), (mc[n],bx))
            bx=await ev(COL, f'.subwrap:has(.subtog[data-s*="{ids["wlasne"]}"]) .subro .b')
            chk(f'{nm}, podgląd zadania własnego: kolor Planu lub neutralny (v91)', len(bx)==2 and all(x['b'] in (mc['zwrot'],'rgb(100, 118, 140)') for x in bx), bx)

        # ---------- Planer 4: kafelek godziny ----------
        await ev("(i)=>{ location.hash='#/task/'+i; }", ids['wlasne']); await w(400); await ev("window.__pick=0")
        chk('z godziną: kafelek z wartością i ikoną zegara', (await pg.inner_text('[data-a=ftimepick]')).strip()=='14:30' and await pg.locator('[data-a=ftimepick] svg').count()==1)
        chk('z godziną: bez przycisku „Dodaj godzinę” i bez widocznego pola', await pg.locator('[data-a=ftimeadd]').count()==0 and await pg.locator('input.tminput').count()==0)
        chk('z godziną: nagłówek „Godzina” i „Usuń godzinę”', 'Godzina' in await pg.inner_text('.tmhead') and await pg.locator('[data-a=ftimeclr]').count()==1)
        m=await ev("""()=>{ const t=document.querySelector('.tmtile'), r=[...document.querySelectorAll('.panel')].find(x=>x.querySelector('.eyebrow')&&x.querySelector('.eyebrow').textContent=='Powtarzanie').querySelector('.select'), a=getComputedStyle(t), c=getComputedStyle(r), bt=t.getBoundingClientRect(), br=r.getBoundingClientRect();
          return {h:[bt.height,br.height], w:[bt.width,br.width], rad:[a.borderRadius,c.borderRadius], bd:[a.borderTopColor,c.borderTopColor], bg:[a.backgroundColor,c.backgroundColor], f:[a.fontSize,c.fontSize]}; }""")
        chk('kafelek: wysokość, szerokość, ramka, tło i czcionka jak „Powtarzanie”', all(v[0]==v[1] for v in m.values()), m)
        await pg.click('[data-a=ftimepick]'); await w()
        chk('dotknięcie kafelka otwiera zegar na bieżącej godzinie', await ev("window.__pick")==1 and await pg.input_value('#godzina')=='14:30')
        await pg.fill('#godzina','16:45'); await w()
        chk('wybór nowej godziny: kafelek ją pokazuje', (await pg.inner_text('[data-a=ftimepick]')).strip()=='16:45')
        await pg.fill('#godzina',''); await w()
        chk('wyczyszczenie w zegarze: zostaje poprzednia godzina', (await pg.inner_text('[data-a=ftimepick]')).strip()=='16:45')
        await pg.click('[data-a=ftimeclr]'); await w()
        chk('„Usuń godzinę”: wraca przycisk „Dodaj godzinę”, bez kafelka', await pg.locator('[data-a=ftimeadd]').count()==1 and await pg.locator('[data-a=ftimepick]').count()==0)
        chk('bez błędów JS', errs==[], errs)
        await b.close()
asyncio.run(main()); srv.kill()
print(f'{ok[0]} OK, {ok[1]} FAIL')
