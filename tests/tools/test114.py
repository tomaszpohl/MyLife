# v96 (Trening 1, 2): „Źródło części danych: Polar Flow” tylko tam, gdzie liczby lub odhaczenia pochodzą z Polar (i nigdzie bez danych z Polar),
#   eksporty .xlsx, „Rozłącz” (tokeny + instrukcja), „Usuń dane z Polar” (liczniki, Anuluj, Usuń, także po rozłączeniu i przy połączeniu),
#   ręczne treningi i odhaczenia zostają. Dane zmyślone; test nie zależy od dnia tygodnia ani od daty.
from paths import ROOT, OUT, wait_port, stab
import asyncio, json, os, subprocess, sys
from playwright.async_api import async_playwright
from openpyxl import load_workbook
srv = subprocess.Popen([sys.executable,'-m','http.server','9114','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9114)
U='http://localhost:9114/'
NOTE='Źródło części danych: Polar Flow'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

SEED="""(withPolar)=>{ const T=Core.todayKey(), A=(n)=>Core.addDays(T,n);
  const rep={type:'daily',n:1,unit:'day',days:[],end:'never',until:'',count:0};
  const a=TrainRec.upsert({id:0,name:'Spacer testowy',dur:'30',start:A(-3),rep,polar:['WALKING']}); TrainRec.setHabit(a.id,true);
  const R=Train.recDb(); R.list[0].done={[T]:T}; Train.save();
  const car=(km,min)=>({name:'Chodzenie',kind:'car',min:min,km:km});
  const man=Train.upsert({id:0,d:A(-2),name:'Ręczny testowy',tags:[],ex:[car(2,20)]});
  Train.upsert({id:0,d:A(-1),name:'Ręczny z dopiskiem',tags:[],ex:[car(3,30)]});
  if(withPolar){
    Train.upsert({id:0,d:T,name:'Marsz z zegarka',src:'polar',pid:'p1',sport:'WALKING',tags:[],ex:[car(4.2,45)],pol:{pid:'p1',kcal:250,hrAvg:110,hrMax:140}});
    Train.polQAdd({pid:'p2',d:A(-1),start:A(-1)+'T10:00:00',name:'Sesja',min:30,kcal:200,hrAvg:100,hrMax:130,load:10});
    Train.polLink(Train.list().find(w=>w.name==='Ręczny z dopiskiem').id,'p2');
    Train.polQAdd({pid:'p3',d:A(-6),start:A(-6)+'T10:00:00',name:'Czeka',min:25,kcal:150,hrAvg:100,hrMax:120,load:5});
    localStorage.setItem('mylife.polar.v1', JSON.stringify({on:true,url:'https://x.workers.dev',since:A(-10),auto:true,at:Date.now(),last:'x',lastD:T}));
    localStorage.setItem('mylife.polar.tok', JSON.stringify({a:'A0',r:'R0',exp:Date.now()+3600000}));
  }
  const g=Goals.upsert({name:'Cel testowy'}); const gid=Goals.all()[0].id;
  Goals.msSave(gid,{name:'Dystans testowy',meter:{type:'link',from:0,to:100,unit:'km',link:{src:'polarDist'}}});
  return Goals.all()[0].ms.length; }"""

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        c=await b.new_context(viewport={'width':390,'height':844}, has_touch=True, is_mobile=True, service_workers='block', accept_downloads=True)
        await c.route('https://**', lambda r: r.abort())
        pg=await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        ev=pg.evaluate; w=lambda ms=150: pg.wait_for_timeout(ms)
        async def tap(sel): await pg.locator(sel).first.tap(); await w()
        n=lambda sel: pg.locator(sel).count()
        txt=lambda sel='main': pg.locator(sel).first.inner_text()
        async def go(h): await pg.goto(U+'#/'); await w(100); await ev("h=>{location.hash=h}", h); await w(300)
        async def seed(pol):
            await pg.goto(U); await ev("localStorage.clear()"); await pg.reload(); await w(300)
            r=await ev(SEED, pol); await pg.reload(); await w(300); return r

        async def places():
            out={}
            async def rec(k): out[k]=(NOTE in await txt('body'))
            await go('#/'); out['ekran główny (w tym Polar Flow)']='w tym Polar Flow' in await txt('body')
            await go('#/plan/day'); await ev("()=>{App.S.sel=Core.todayKey(); App.render()}"); await w(); await rec('plan dnia')
            await go('#/train'); await rec('Trening')
            await go('#/train/recur'); await tap('[data-a=tctab][data-v=stats]'); await rec('statystyki aktywności')
            await go('#/summary'); await rec('Podsumowanie miesiąca')
            await go('#/today'); await rec('Dziś')
            await go('#/habits'); await rec('Nawyki')
            await go('#/habits/progress'); await rec('Nawyki – Postępy')
            await go('#/diet/journal'); await tap('[data-a=djtab][data-v=day]'); await rec('Dziennik diety')
            await go('#/goals/g/%s' % await ev("Goals.all()[0].id")); await rec('cel z dystansem')
            return out

        async def export(k):
            await go('#/settings'); await stab(pg,'dat')
            if await n(f'[data-a=xlexport][data-k={k}]')==0: await tap(f'[data-a=xltog][data-k={k}]')
            async with pg.expect_download() as dl: await tap(f'[data-a=xlexport][data-k={k}]')
            path=os.path.join(OUT,'v96_%s.xlsx'%k); await (await dl.value).save_as(path)
            wb=load_workbook(path); return {s: [['' if v is None else v for v in row] for row in wb[s].iter_rows(values_only=True)] for s in wb.sheetnames}

        # ============ bez danych z Polar: żadnej linii ============
        chk('dane testowe: kamień z dystansem dodany', await seed(False)==1)
        out=await places()
        chk('bez danych z Polar linii nie ma nigdzie', not any(out.values()), [k for k,v in out.items() if v])
        x=await export('xt')
        chk('eksport Treningu bez Polar: kolumna „Źródło” pusta', x['Treningi'][0][7]=='Źródło' and all(r[7]=='' for r in x['Treningi'][1:]), x['Treningi'])
        x=await export('xh')
        chk('eksport Nawyków bez Polar: brak linii o źródle', not any(NOTE in r for s in x.values() for r in s))

        # ============ z danymi z Polar ============
        await seed(True)
        out=await places()
        for k,v in out.items(): chk('z danymi z Polar: linia w miejscu „%s”'%k, v)
        x=await export('xt'); head=x['Treningi'][0]; src={r[1]: r[7] for r in x['Treningi'][1:]}
        chk('eksport Treningu: nagłówki „Tętno śr. Polar”, „Tętno maks. Polar”, „Źródło”', head[5:8]==['Tętno śr. Polar','Tętno maks. Polar','Źródło'], head)
        chk('eksport Treningu: źródło w wierszach', src=={'Marsz z zegarka':'Polar Flow','Ręczny z dopiskiem':'Dane z Polar Flow dołączone','Ręczny testowy':''}, src)
        x=await export('xh')
        chk('eksport Nawyków: linia o źródle pod obiema tabelami', all(s[-1][0]==NOTE for s in x.values()), {k:v[-1] for k,v in x.items()})
        acts=await ev("JSON.stringify(Diet.journalRows(Core.addDays(Core.todayKey(),-3), Core.todayKey()))")
        chk('eksport diety: aktywność z Polar oznaczona „(Polar)”', '(Polar)' in acts, acts[:300])

        # ============ Rozłącz: tokeny i instrukcja, dane zostają ============
        async def card():
            await go('#/settings'); await stab(pg,'int')
            if await n('[data-a=pfask]')+await n('[data-a=pfpurge]')+await n('[data-a=pfconnect]')==0: await tap('[data-a=pftog]')
        await card(); await tap('[data-a=pfask]'); await tap('[data-a=pfdisc]')
        t=await txt('body')
        chk('Rozłącz: komunikat z instrukcją odebrania dostępu', 'Tokeny usunięte z telefonu' in t and 'account.polar.com' in t and 'Partnerzy' in t)
        chk('Rozłącz: brak tokenów, treningi i dane z Polar zostają', await ev("localStorage.getItem('mylife.polar.tok')") is None and await ev("JSON.stringify(Train.polCounts())")==json.dumps({'tr':1,'att':1,'q':1,'ids':3},separators=(',',':')), await ev("JSON.stringify(Train.polCounts())"))
        await card()
        chk('po rozłączeniu jest przycisk „Usuń dane z Polar”', await n('[data-a=pfpurge]')==1)
        await tap('[data-a=pfpurge]'); t=await txt('.pfask')
        chk('potwierdzenie z licznikami, bez zdania o rozłączeniu', 'Treningi z Polar: 1.' in t and 'Dane dołączone do ręcznych treningów: 1.' in t and 'Sesje do przypisania: 1.' in t and 'zostanie rozłączony' not in t and 'kopii' in t, t)
        await tap('[data-a=pfpurgeno]')
        chk('pfpurgeno: nic nie usunięte', await ev("Train.polCounts().tr")==1 and await n('[data-a=pfpurgeyes]')==0)
        await tap('[data-a=pfpurge]'); await tap('[data-a=pfpurgeyes]')
        chk('pfpurgeyes: dane z Polar usunięte', await ev("JSON.stringify(Train.polCounts())")=='{"tr":0,"att":0,"q":0,"ids":0}', await ev("JSON.stringify(Train.polCounts())"))
        chk('ręczne treningi i odhaczenie zostają', sorted(await ev("Train.list().map(w=>w.name)"))==['Ręczny testowy','Ręczny z dopiskiem'] and await ev("Object.keys(TrainRec.list()[0].done).length")==1)
        t=await txt('body')
        chk('komunikat po usunięciu (bez rozłączania, bo już rozłączony)', 'Usunięto dane z Polar.' in t and 'Flow rozłączony' not in t)
        chk('nie ma czego usuwać: przycisk znika', await n('[data-a=pfpurge]')==0)
        out=await places()
        chk('po usunięciu linii o źródle nie ma nigdzie', not any(out.values()), [k for k,v in out.items() if v])

        # ============ „Usuń dane z Polar” przy połączeniu: także rozłącza ============
        await seed(True); await card(); await tap('[data-a=pfpurge]')
        chk('połączony: potwierdzenie mówi o rozłączeniu', 'Polar Flow zostanie rozłączony.' in await txt('.pfask'))
        await tap('[data-a=pfpurgeyes]'); t=await txt('body')
        chk('usunięte i rozłączone, tokeny usunięte', not await ev("Polar.state().on") and await ev("localStorage.getItem('mylife.polar.tok')") is None and await ev("Train.polCounts().tr")==0)
        chk('komunikat z instrukcją', 'Polar Flow rozłączony' in t and 'account.polar.com' in t)
        chk('bez błędów JS', not errs, errs)
        await b.close()
try:
    asyncio.run(main())
finally:
    srv.kill()
print('WYNIK', ok)
sys.exit(1 if ok[1] else 0)
