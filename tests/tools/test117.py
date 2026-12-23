# v97 (Platforma 3, 4, 5; claude/spec/platforma.md, punkty 1 i 4): obszar dotyku 44×44 px w Tygodniu, Miesiącu, „Pomiń tę sesję” i celach w oknie ROI;
#   nazwa „Plan dnia” i skróty zapisane przed zmianą nazwy; opis aplikacji; dotąd nietestowana akcja sgdask (z sgdno i sgdyes).
#   Dane zmyślone; test nie zależy od dnia tygodnia ani od daty (dzień danych = dzień uruchomienia).
from paths import ROOT, wait_port, stab
import asyncio, json, os, re, subprocess, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8997','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8997)
U='http://localhost:8997/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if (x!='' and not c) else '')

SEED="""()=>{ const T=Core.todayKey(); [['Z godziną','09:00'],['Zakupy',''],['Raport','']].forEach(([t,h])=>{const b=Core.blankTask(T);b.title=t;b.time=h;Core.upsert(b);});
  const u=Core.blankTask(T);u.title='Pakowanie';u.subs=[{id:Core.newSubId(),title:'Buty'},{id:Core.newSubId(),title:'Kurtka'}];Core.upsert(u);
  const v=Core.blankTask(T);v.title='Po pakowaniu';Core.upsert(v);
  TrainRec.upsert({id:0,name:'Spacer',dur:'30',start:T,rep:{type:'daily'}});
  ['A','Emerytura','Mieszkanie','Zapas','Samochód'].forEach(g=>Fin.invSave({amt:100,goal:g,d:T})); Fin.addItem('a','Fundusz ETF',4000);
  Train.upsert({id:0,d:T,name:'Klatka',tags:[],ex:[{name:'Wyciskanie',kind:'str',bw:false,sets:[{n:3,kg:40,reps:10}]}]});
  ['p1','p2'].forEach((p,i)=>Train.polQAdd({pid:p,d:T,start:'1'+i+':00',name:'Siłowy',min:55,kcal:400,hrAvg:120,hrMax:160,load:50})); }"""
# dla każdego elementu: czy 9 punktów obszaru max(rozmiar,44) trafia w niego (więc sąsiedzi się nie nakładają)
HITS="""(sel)=>[...document.querySelectorAll(sel)].map(el=>{ el.scrollIntoView({block:'center'}); const b=el.getBoundingClientRect(), cx=b.left+b.width/2, cy=b.top+b.height/2, hw=Math.max(b.width,44)/2-1, hh=Math.max(b.height,44)/2-1;
  const own=(x,y)=>{ const t=document.elementFromPoint(x,y); return !!t && (t===el||el.contains(t)); };
  return { t:el.textContent.slice(0,20), w:b.width, h:b.height, hit:[[0,0],[-hw,-hh],[hw,-hh],[-hw,hh],[hw,hh],[0,-hh],[0,hh],[-hw,0],[hw,0]].every(p=>own(cx+p[0],cy+p[1])) }; })"""

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for W,H in ((390,844),(360,640)):
            c=await b.new_context(viewport={'width':W,'height':H}, has_touch=True, is_mobile=True, service_workers='block')
            pg=await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
            ev=pg.evaluate; w=lambda ms=200: pg.wait_for_timeout(ms); n=lambda s: pg.locator(s).count(); T=lambda s: f'[{W}×{H}] {s}'
            async def go(h): await pg.goto('about:blank'); await pg.goto(U+h); await w(250)
            async def hits(sel, name, least):
                r=await ev(HITS, sel); chk(T(f'{name}: {least}+ elementów, każdy ma własny obszar 44×44 px'), len(r)>=least and all(x['hit'] for x in r), r)
                return r
            await go('#/'); await ev('localStorage.clear()'); await pg.reload(); await w(); await ev(SEED)

            # ================= Platforma 3 =================
            for nm,h,sel in (('Tydzień','#/plan/week','.witem'),('Miesiąc','#/plan/month','.mitem')):
                await go(h)
                if nm=='Tydzień' and 'Rozwiń' in await pg.inner_text('[data-a=wall]'): await pg.tap('[data-a=wall]'); await w()
                r=await hits(sel, nm, 6); chk(T(f'{nm}: wiersz ma co najmniej 44 px'), all(x['h']>=44 for x in r), r)
                await hits('.subline .subtog', nm+', licznik podzadań', 1)
                await pg.locator('.subline .subtog').first.tap(); await w()
                await hits(sel, nm+' z rozwiniętymi podzadaniami', 6)
                await pg.locator(sel, has_text='Zakupy').first.tap(); await w()
                chk(T(f'{nm}: dotknięcie pozycji otwiera to zadanie'), await pg.input_value('#tytul')=='Zakupy')
            await go('#/train/history'); await pg.tap('[data-a=trqtog]'); await w()
            r=await hits('[data-a=trqskip]', '„Pomiń tę sesję”', 2); chk(T('„Pomiń tę sesję”: widoczna wysokość bez zmian (36 px)'), all(round(x['h'])==36 for x in r), r)
            await go('#/fin/inv'); await pg.tap('[data-a=fvtab][data-v=roi]'); await w(); await pg.tap('[data-a=fvrdnew]'); await w()
            r=await hits('.frdgoal', 'cele w oknie ROI', 5); chk(T('cele w oknie ROI: widoczna wysokość bez zmian (36 px)'), all(round(x['h'])==36 for x in r), r)
            chk(T('bez błędów JS'), not errs, errs[:3]); 
            if W==360: await c.close(); continue

            # ================= Platforma 4: „Plan dnia” i skróty =================
            await go('#/plan/day'); chk('tytuł ekranu „Plan dnia”', await pg.inner_text('h1')=='Plan dnia')
            OLD=['plan:Planer dnia – dzień','plan:Planer dnia – tydzień','plan:Planer dnia – miesiąc','fin:Wydatki']
            await ev("(ids)=>localStorage.setItem('mylife.shortcuts.v1', JSON.stringify({ids,bar:true,labels:true}))", OLD); await go('#/')
            lb=[x.strip() for x in await pg.locator('.scbar .scl').all_inner_texts()]
            chk('skróty sprzed zmiany nazwy: wszystkie są, z nową nazwą', lb==['Plan dnia – dzień','Plan dnia – tydzień','Plan dnia – miesiąc','Wydatki'], lb)
            await pg.locator('.scbar .scb').nth(1).tap(); await w(); chk('skrót „tydzień” otwiera widok Tydzień', await ev('location.hash')=='#/plan/week')
            chk('zapisane klucze skrótów bez zmian (kopia działa w obie strony)', await ev("Shortcuts.exportData().ids")==OLD)
            await ev("(ids)=>Shortcuts.importData({ids,bar:true,labels:true})", OLD); chk('wczytanie skrótów ze starszej kopii', await ev("Shortcuts.ids()")==OLD)
            await go('#/search')
            for q in ('planer','plan dnia tydzień'):
                await pg.fill('#srchq', q); await w(); t=await pg.inner_text('#srlist'); chk(f'wyszukiwarka: „{q}” znajduje „Plan dnia – tydzień”', 'Plan dnia – tydzień' in t and 'Planer dnia' not in t, t[:200])
            chk('gwiazdka pokazuje zapisany skrót', await pg.locator('[data-a=scstar][aria-pressed=true]').count()>=1)
            await go('#/settings'); await stab(pg,'gen'); chk('karta „Powiadomienia” wymienia Cele', 'Nawyki i Cele' in await pg.inner_text('a.ntset[href="#/notif"]'))

            # ================= Platforma 5: sgdask =================
            gid=await ev("()=>{ const g=Settle.addGroup('Wyjazd zmyślony',['Ja','Ania']); Settle.addPay(g.id,'Ania',50,'bilety',Core.todayKey(),[]); return g.id; }")
            await go(f'#/settle/group/{gid}'); await pg.tap('[data-a=sgdask]'); await w()
            chk('sgdask: pytanie przed usunięciem', 'Usunąć rozliczenie wraz z wszystkimi płatnościami?' in await pg.inner_text('main'))
            await pg.tap('[data-a=sgdno]'); await w(); chk('sgdno: rozliczenie zostaje', await ev("g=>!!Settle.group(g)", gid) and await n('[data-a=sgdask]')==1)
            await pg.tap('[data-a=sgdask]'); await w(); await pg.tap('[data-a=sgdyes]'); await w()
            chk('sgdyes: rozliczenie usunięte, lista grup', await ev("g=>!Settle.group(g)", gid) and await ev('location.hash')=='#/settle/groups')
            await c.close()
        await b.close()
    # ================= Platforma 4: opis aplikacji i teksty w plikach =================
    rd=lambda f: open(os.path.join(ROOT,f),encoding='utf-8').read()
    D='Planer, dieta, finanse, trening, rozliczenia, nawyki i cele w jednej aplikacji. Działa offline, dane na tym telefonie.'
    chk('opis w manifest.webmanifest i index.html', json.loads(rd('manifest.webmanifest'))['description']==D and f'<meta name="description" content="{D}">' in rd('index.html'))
    left=[f+': '+m for f in os.listdir(ROOT) if f.endswith('.js') for l in rd(f).split('\n') if not re.match(r'\s*(//|/\*|\*|   )', l) or '`' in l or "'" in l for m in re.findall(r"(?<!')[Pp]laner(?:a|ze)? dnia", re.sub(r'//.*','',l)) if f!='train-rec.js']
    chk('w tekstach aplikacji nie ma „Planer dnia”', not left, left)
    print('WYNIK', ok)
try: asyncio.run(main())
finally: srv.kill()
sys.exit(1 if ok[1] else 0)
