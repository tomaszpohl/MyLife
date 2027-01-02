# v99: Finanse 3 (edycja i usuwanie wpisu z Inwestycje · Statystyki), Finanse 4 (procenty z dwoma miejscami, Poduszka bez zmian),
#   Cele 2 (miernik do dwóch miejsc, próg w obu kierunkach, duże kwoty), Trening 5 (ciężar w eksporcie), Dieta 5 (masa sztuki i ilość).
#   Układ sprawdzany także na 360 px. Dane zmyślone, „dziś” ustalone na 15.12.2026 (test nie zależy od dnia).
from paths import ROOT, shots, wait_port, stab
import asyncio, datetime, subprocess, sys, openpyxl
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9119','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9119)
import atexit; atexit.register(srv.kill)   # przerwany test nie zostawia serwera na porcie
U='http://localhost:9119/'; SH=shots('119'); NOW=datetime.datetime(2026,12,15,12,0)
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x).replace('\n',' | ')[:300]) if x!='' else '')

FIN={'version':1,'exp':[{'id':'e1','date':'2026-12-02','desc':'Zakupy','amt':834.27,'cat':'food'}],'inc':[{'id':'i1','date':'2026-12-01','cat':'sal','desc':'Zlecenie','amt':2000}],
  'worth':{'items':[{'id':'w1','type':'a','name':'Konto maklerskie','val':12856.4},{'id':'w2','type':'a','name':'Obligacje skarbowe','val':1262.15},{'id':'w3','type':'a','name':'Rachunek','val':1000},{'id':'w4','type':'a','name':'IKE','val':3000}],'hist':[]},
  'cats':{'mode':'default','custom':[]},'cush':{'monthly':1000,'months':3,'items':[{'id':'k1','aid':'w3','pct':33.3}]},'emer':{'items':[{'id':'m1','aid':'w4'}]},
  'goals':[{'id':'g1','name':'Wakacje','target':7000,'saved':3200},{'id':'g2','name':'Rower','target':4000,'saved':4000}],
  'inv':[{'id':'v1','amt':5000,'goal':'ETF','d':'2026-10-05'},{'id':'v2','amt':1250.5,'goal':'Obligacje','d':'2026-10-20'},{'id':'v3','amt':4000,'goal':'ETF','d':'2026-11-12'},
         {'id':'v4','amt':800,'goal':'Złoto','d':'2026-11-12'},{'id':'v5','amt':3000,'goal':'ETF','d':'2026-12-10'}],'invGoals':[],
  'plan':{'m':{'2026-12':{'food':1000}},'y':{},'order':[]},'invRet':{'links':[{'id':'r1','aid':'w1','goals':['etf']},{'id':'r2','aid':'w2','goals':['obligacje']}]}}
TRAIN={'version':1,'next':3,'list':[{'id':1,'d':'2026-12-10','name':'Siła','tags':[],'ex':[
    {'name':'Przysiad','kind':'str','bw':False,'sets':[{'n':3,'kg':42.25,'reps':8},{'n':1,'kg':50,'reps':5},{'n':1,'kg':47.5,'reps':5}]},
    {'name':'Rower','kind':'car','min':45.3,'iv':False,'ivs':[],'watts':None,'km':5.3}]}],'rec':{'next':1,'list':[]},'tags':[],'plans':{'next':1,'list':[]}}

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        async def page(W,H):
            c=await b.new_context(viewport={'width':W,'height':H}, has_touch=True, is_mobile=True, service_workers='block', accept_downloads=True)
            pg=await c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); await pg.clock.set_fixed_time(NOW)
            await pg.goto(U); await pg.evaluate("([f,t])=>{localStorage.clear(); localStorage.setItem('mylife.fin.v1',JSON.stringify(f)); localStorage.setItem('mylife.train.v1',JSON.stringify(t));}", [FIN,TRAIN])
            await pg.reload(); await pg.wait_for_timeout(300); return pg
        pg=await page(390,844); ev=pg.evaluate; w=lambda ms=120: pg.wait_for_timeout(ms); n=lambda s: pg.locator(s).count()
        async def go(h): await ev("h=>{location.hash=h}", h); await w(250)
        main_=lambda: pg.inner_text('main')
        rows=lambda: ev("()=>[...document.querySelectorAll('.fvrow')].map(e=>[e.querySelector('.ft span').textContent,e.querySelector('.ft span+span').textContent,e.querySelector('b').textContent])")
        pie=lambda: ev("()=>{const e=document.querySelector('.fpie'); return e?e.getAttribute('aria-label')+'|'+e.getAttribute('style'):null}")
        stat=lambda: n('[data-a=fvtab][data-v=stat][aria-checked=true]')

        # ============ Finanse 3: Statystyki · Rok ============
        await go('#/fin/inv'); t=await main_(); r=await rows()
        chk('F3 Rok: „Wpisy w okresie” pod wykresem, 5 wpisów od najnowszego', 'Wpisy w okresie' in t and [x[2] for x in r]==['3 000,00 zł','800,00 zł','4 000,00 zł','1 250,50 zł','5 000,00 zł'] and r[0][1]=='czw. 10.12.2026', r)
        chk('F3 karta jest pod kartą z wykresem', await ev("()=>document.querySelector('.fvrow').getBoundingClientRect().top>document.querySelector('.flegend').getBoundingClientRect().bottom"))
        chk('F3 każdy wiersz ma strzałkę', await n('.fvrow > span > svg')==5)
        p0=await pie()
        await pg.tap('[data-a=fvedit][data-id=v4]'); await w()
        chk('F3 dotknięcie otwiera „Edytuj inwestycję” z kwotą wpisu', await n('[aria-label="Edytuj inwestycję"]')==1 and await pg.input_value('[data-in=fin-vamt]')=='800')
        await pg.fill('[data-in=fin-vamt]','900,55'); await pg.tap('[data-a=fvsave]'); await w(); t=await main_()
        chk('F3 zapis: zostają Statystyki, suma, lista i wykres odświeżone', await stat()==1 and '14 151,05 zł' in t and ['Złoto','czw. 12.11.2026','900,55 zł'] in await rows() and await pie()!=p0, t[:120])
        await pg.tap('[data-a=fvedit][data-id=v4]'); await w(); await pg.tap('[data-a=fvdelask]'); await w(); await pg.tap('[data-a=fvdelno]'); await w()
        chk('F3 „Zostaw” niczego nie usuwa', await ev("Fin.invs().length")==5)
        p1=await pie(); await pg.tap('[data-a=fvdelask]'); await w(); await pg.tap('[data-a=fvdelyes]'); await w(); t=await main_()
        chk('F3 usunięcie: zostają Statystyki, 4 wpisy · 2 cele, suma i wykres bez Złota', await stat()==1 and '13 250,50 zł' in t and '4 wpisy · 2 cele' in t and len(await rows())==4 and 'Złoto' not in t and await pie()!=p1, t[:140])
        # ---- pusty okres ----
        await pg.tap('[data-a=fvnav][data-d="-1"]'); await w(); t=await main_()
        chk('F3 rok bez wpisów: karty „Wpisy w okresie” nie ma', 'Brak inwestycji w wybranym okresie.' in t and 'Wpisy w okresie' not in t and await n('.fvrow')==0)
        # ============ Finanse 3: Statystyki · Od daty (domyślnie od 1. dnia miesiąca najnowszego wpisu) ============
        await pg.tap('[data-a=fvmode][data-v=f]'); await w()
        chk('F3 Od daty (01.12.2026): tylko wpis z grudnia', await rows()==[['ETF','czw. 10.12.2026','3 000,00 zł']], await rows())
        await pg.tap('[data-a=fvedit][data-id=v5]'); await w(); await pg.fill('[data-in=fin-vamt]','3100'); await pg.tap('[data-a=fvsave]'); await w(); t=await main_()
        chk('F3 Od daty: zapis odświeża sumę i listę, okres zostaje', await stat()==1 and await n('[data-a=fvmode][data-v=f][aria-selected=true]')==1 and t.count('3 100,00 zł')==4 and '3 000,00 zł' not in t, t[:200])
        await pg.tap('[data-a=fvedit][data-id=v5]'); await w(); await pg.tap('[data-a=fvdelask]'); await w(); await pg.tap('[data-a=fvdelyes]'); await w(); t=await main_()
        chk('F3 Od daty: po usunięciu jedynego wpisu karta i wykres znikają, zostają Statystyki', await stat()==1 and await n('.fvrow')==0 and await pie() is None and 'Wpisy w okresie' not in t and 'Brak inwestycji' in t)
        await pg.tap('[data-a=fvtab][data-v=hist]'); await w(); await pg.tap('[data-a=fvhmode][data-v=y]'); await w()
        chk('F3 Historia wpłat: ten sam wiersz ze strzałką', await n('.fvrow')==3 and await n('.fvrow > span > svg')==3)

        # ============ Finanse 4 ============
        await ev("f=>Fin.importData(f)", FIN); await go('#/fin'); await go('#/fin/inv')
        leg=await ev("()=>[...document.querySelectorAll('.flegend small')].map(e=>e.textContent)")
        chk('F4 legenda 85,41% · 8,90% · 5,69% (zawsze dwa miejsca), tak samo opis wykresu', leg==['85,41%','8,90%','5,69%'] and 'Obligacje 8,90%' in await pie(), leg)
        await pg.tap('[data-a=fvtab][data-v=roi]'); await w(); t=await main_()
        chk('F4 ROI: +6,55% od wpłat, +7,14%, +0,93%', all(x in t for x in ['+6,55% od wpłat','+7,14%','+0,93%']), t)
        await ev("Fin.updateItem('w1',11000)"); await go('#/fin'); await go('#/fin/inv'); await pg.tap('[data-a=fvtab][data-v=roi]'); await w(); t=await main_()
        chk('F4 ROI: strata −8,33%', '−8,33%' in t, t); await ev("f=>Fin.importData(f)", FIN)
        await go('#/fin/plan'); t=await main_(); chk('F4 Planer: 83,43%', 'z 1 000,00 zł · 83,43%' in t)
        await go('#/fin/goals'); t=await main_(); chk('F4 cele: 65,45%, 45,71%, 100,00%', all(x in t for x in ['65,45%','45,71%','100,00%']), t)
        await pg.tap('[data-a=fgedit][data-id=g1]'); await w(); await pg.fill('[data-in=fin-gtarget]','6400'); await w()
        chk('F4 podgląd w oknie celu: 50,00%', (await pg.inner_text('[data-gpv]')).startswith('Realizacja: 50,00% · brakuje'), await pg.inner_text('[data-gpv]')); await pg.tap('[data-a=fgclose]')
        await go('#/fin/ret'); t=await main_(); chk('F4 Emerytura: 16,56% aktywów', '16,56% aktywów' in t, t)
        await go('#/fin'); fn=await ev("()=>Object.fromEntries([...document.querySelectorAll('a.frowfn')].map(e=>[e.getAttribute('href'),e.querySelector('.s').textContent]))")
        chk('F4 „Funkcje”: cele 65,45%', fn['#/fin/goals']=='65,45% · 2 cele', fn['#/fin/goals'])
        # ---- bez zmian ----
        chk('F4 Poduszka na liście „Funkcje” bez zmian: 33,3%', fn['#/fin/cush']=='33,3% celu', fn['#/fin/cush'])
        await go('#/fin/cush'); t=await main_()
        chk('F4 ekran Poduszki bez zmian: 33,3%, składnik 100,1%, „wystarczy na 1 mies.”, bez dwóch miejsc w procentach', '33,3%' in t and '100,1%' in t and 'na 1 mies.' in t and not await ev("()=>/\\d,\\d\\d%/.test(document.querySelector('main').innerText)"), t)
        await pg.tap('[data-a=fcedit]'); await w(); await pg.fill('[data-in=fin-cpct]','40'); await w()
        chk('F4 okno Poduszki bez zmian: „Udziały razem: 40%”', 'Udziały razem: 40%' in await pg.inner_text('.modal'), await pg.inner_text('.modal'))
        await go('#/fin/result'); chk('F4 Wynik bez zmian: „Odkładasz 58% przychodów.”', 'Odkładasz 58% przychodów.' in await main_())
        await go('#/fin/exp/cat'); chk('F4 Wydatki · Kategorie bez zmian: 100%', '100%' in await main_() and '100,00%' not in await main_())

        # ============ eksporty: Finanse 4, Trening 5 ============
        await go('#/settings'); await stab(pg,'dat')
        async def export(k):
            await pg.tap(f'[data-a=xltog][data-k={k}]'); await w()
            async with pg.expect_download() as dl: await pg.tap(f'[data-a=xlexport][data-k={k}]')
            f=await dl.value; path=SH+k+'.xlsx'; await f.save_as(path); await pg.tap(f'[data-a=xltog][data-k={k}]'); await w(); return openpyxl.load_workbook(path)
        r=[[c.value for c in x] for x in (await export('xf'))['Inwestycje'].iter_rows()]
        chk('F4 eksport: Zysk (%) 7,14 i 0,93 jako liczby', [x[5] for x in r[-2:]]==[7.14,0.93], r[-2:])
        ex=(await export('xt'))['Treningi']['I2'].value
        chk('T5 eksport: 42,25 kg, 50 kg, 47,5 kg; czas i dystans z jednym miejscem', ex=='Przysiad 3×8×42,25 kg, 1×5×50 kg, 1×5×47,5 kg; Rower 45,3 min 5,3 km', ex)

        # ============ Cele 2 ============
        g=await ev("()=>Goals.upsert({name:'Miernik',status:'paused'}).goal.id")
        async def meter(fr,to,cur,unit='zł',mid=None):
            await ev("([g,m])=>Goals.msSave(g,m)",[g,{**({'id':mid} if mid else {}),'name':'K','due':None,'steps':[],'meter':{'type':'number','from':fr,'to':to,'cur':cur,'unit':unit}}])
            await go('#/goals'); await go(f'#/goals/g/{g}'); m=await ev("g=>Goals.get(g).ms.slice(-1)[0]",g); return m, await pg.locator('.gms').last.inner_text()
        for fr,to,cur,done,txt in [(0,1000,999.996,False,'teraz 999,99 zł'),(0,1000,1000,True,'teraz 1000 zł'),(0,1000,89.75,False,'teraz 89,75 zł'),(0,1000,2.5,False,'teraz 2,5 zł'),(0,1000,5,False,'teraz 5 zł'),
                                   (100,90,90.004,False,'teraz 90,01 zł'),(100,90,90.04,False,'teraz 90,04 zł'),(100,90,90,True,'teraz 90 zł'),
                                   (0,500000,262144.41,False,'teraz 262144,41 zł'),(500000,1000,262144.41,False,'teraz 262144,41 zł'),(10.25,20.75,12,False,'z 10,25 do 20,75 zł · teraz 12 zł')]:
            m,t=await meter(fr,to,cur); chk(f'C2 z {fr} do {to}, obecnie {cur}: „{txt}”, {"zaliczony" if done else "niezaliczony"}', m['done']==done and txt in t and m['meter']['cur']==cur, t)
        bad=await ev("""async()=>{const src=await (await fetch('goals-ui.js')).text(), i=src.indexOf('const nf ='), j=src.indexOf('// v67 (CE1)',i), f=new Function('G',src.slice(i,j)+';return nfm;')(Goals); let n=0;
          for(let c=100;c<=99999900;c+=977){const v=c/100, s=String(v).replace('.',','); if(f(v,0,1e7)!==s||f(v,1e7,0.5)!==s)n++;} return n;}""")
        chk('C2 kwoty do 1 mln zł w obu kierunkach pokazane co do grosza', bad==0, bad)
        m,t=await meter(0,100,120.25); await pg.locator('[data-a=gmstog]').last.tap(); await w()
        chk('C2 okno „Cofnąć zaliczenie?”: teraz 120,25 zł', 'z 0 do 100 zł, teraz 120,25 zł.' in await pg.inner_text('.gdlg'), await pg.inner_text('.gdlg'))
        await go('#/goals'); await ev("Fin.updateItem('w3',999.75)"); await go(f'#/goals/g/{g}'); await pg.tap('[data-a=gmsnew]'); await w(); await pg.tap('[data-a=gmtype][data-v=link]'); await w()
        src=await ev("()=>[...document.querySelectorAll('[data-in=goal-mssrc] option')].map(o=>o.value)")
        await pg.select_option('[data-in=goal-mssrc]','finRetire'); await ev("Fin.updateItem('w4',3000.45)"); await pg.fill('#gm-from','0'); await pg.fill('#gm-to','9000'); await w()
        await pg.select_option('[data-in=goal-mssrc]','weight'); await w(); await pg.select_option('[data-in=goal-mssrc]','finRetire'); await w()
        chk('C2 pole „Obecnie” z modułu: 3000,45', await pg.inner_text('#gm-curro')=='3000,45', [await pg.inner_text('#gm-curro'), src])

        # ============ Dieta 5 ============
        await ev("()=>Diet.prodUpsert({name:'Wafel',ean:'',kcal100:395.5,unit:'g',pieceG:12.75})"); await go('#/diet/products'); t=await pg.inner_text('.prow')
        chk('D5 Produkty: „1 szt. = 12,75 g”, kcal na 100 g bez zmian (395,5)', all(x in t for x in ['1 szt. = 12,75 g','395,5 kcal / 100 g']), t)
        await pg.tap('[data-a=pedit]'); await w(); chk('D5 formularz: „1 sztuka = 12,75 g → 50 kcal”', '1 sztuka = 12,75 g → 50 kcal' in await pg.inner_text('#pf-calc'))
        await go('#/diet/journal'); await pg.tap('[data-a=jpopen]'); await w(); await pg.tap('[data-a=jppick]'); await w(); k1=await pg.inner_text('#jp-kcal')
        await pg.fill('#jp-amt','2,25'); await w(); chk('D5 ilość: „2,25 szt. × 12,75 g = 28,69 g”', '2,25 szt. × 12,75 g = 28,69 g' in await pg.inner_text('#jp-note'), await pg.inner_text('#jp-note'))
        await pg.tap('[data-a=jpunit][data-v=g]'); await w()
        chk('D5 przełączenie na gramy wstawia dokładną masę 12,75 i te same kcal co 1 sztuka', await pg.input_value('#jp-amt')=='12,75' and await pg.inner_text('#jp-kcal')==k1=='50 kcal', [await pg.input_value('#jp-amt'),k1])
        await pg.tap('[data-a=jpsave]'); await w(); j=await pg.inner_text('.jprod')
        chk('D5 wpis w Dzienniku i w eksporcie: „Wafel · 12,75 g”', 'Wafel · 12,75 g' in j and 'Wafel · 12,75 g 50 kcal' in str(await ev("Diet.journalRows('2026-12-15','2026-12-15')")), j)
        chk('D5 bez zer na końcu: 2 szt., 2,5 szt.', await ev("[2,2.5].map(q=>Diet.prodText({name:'A',qty:q,unit:'szt'}))")==['A · 2 szt.','A · 2,5 szt.'])
        chk('D5 waga, dystans i gramy (fmtNum) bez zmian: jedno miejsce', await ev("[Diet.fmtNum(12.75),Diet.fmtNum(72.4,1)]")==['12,8','72,4'])
        await pg.context.close()

        # ============ układ 390 i 360 px ============
        for W,H in [(390,844),(360,780)]:
            pg=await page(W,H); ev=pg.evaluate
            for h,act in [('#/fin/inv',None),('#/fin/inv','hist'),('#/fin/inv','roi'),('#/fin/goals',None),('#/fin/plan',None),('#/fin/ret',None),('#/fin',None)]:
                await go(h)
                if act: await pg.tap(f'[data-a=fvtab][data-v={act}]'); await w()
                o=await ev("""()=>{const out=[...document.querySelectorAll('main *')].filter(e=>{const r=e.getBoundingClientRect(); return r.width>0&&(r.right>innerWidth+0.5||r.left<-0.5)&&!e.closest('.wscroll')}).map(e=>e.className);
                  const s=document.querySelector('.dscroll'); const br=[...document.querySelectorAll('.froi .u-nowrap, .fvrow b, .flegend b, .flegend small')].filter(e=>{const g=document.createRange(); g.selectNodeContents(e); return new Set([...g.getClientRects()].map(r=>Math.round(r.top))).size>1}).length; return [out.slice(0,3), s?s.scrollWidth-s.clientWidth:0, br]}""")
                chk(f'[{W}] {h} {act or ""}: nic nie wystaje, kwoty w jednej linii', o==[[],0,0], o); await pg.screenshot(path=f'{SH}{W}{h.replace("#/","-").replace("/","-")}-{act or "0"}.png', full_page=True)
            await go('#/fin'); await go('#/fin/inv'); box=await pg.locator('.fvrow').first.bounding_box(); chk(f'[{W}] wiersz wpisu ma co najmniej 44 px wysokości', box['height']>=44, box)
            await pg.locator('.fvrow').last.scroll_into_view_if_needed(); await w(); await pg.screenshot(path=f'{SH}{W}-lista.png')
            await pg.context.close()
        chk('bez błędów JS', not errs, errs); await b.close()
    srv.terminate(); print('WYNIK: %d OK, %d FAIL'%tuple(ok)); sys.exit(1 if ok[1] else 0)
asyncio.run(main())
