# v71: N22 (eksport Rozliczeń, Nawyków, Celów) i N23 (arkusze Inwestycje i Planer wydatków w eksporcie Finansów). Dane zmyślone.
# Test nie zależy od dnia tygodnia ani od daty: wszystkie daty liczone od „dziś” czytanego z aplikacji.
from paths import ROOT, shots, wait_port, stab
import asyncio, subprocess, time, sys, openpyxl
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8989','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8989)
U='http://localhost:8989/'; SH=shots('75')
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

SEED="""()=>{const T=Core.todayKey(), d=(n)=>Core.addDays(T,n), set=(k,v)=>localStorage.setItem(k,JSON.stringify(v));
 set('mylife.settle.v1',{version:1,debts:{next:3,list:[{id:1,kind:'owe',who:'Bartek',amt:50.5,what:'Obiad',d:d(-3)},{id:2,kind:'recv',who:'Ala',amt:80,what:'Bilety',d:d(-5),due:d(4)}]},
   groups:{next:2,list:[{id:1,name:'Wyjazd',people:['Ja','Ola','Jan'],pnext:3,me:'Ja',done:[],pays:[{id:1,who:'Ja',amt:90,what:'Paliwo',d:d(-2),for:[]},{id:2,who:'Ola',amt:20,what:'Lody',d:d(-1),for:['Ola','Jan']}]}]}});
 set('mylife.habits.v1',{version:1,next:3,list:[{id:1,name:'Woda',color:'#C8E26B',days:[],from:d(-9),sync:false},{id:2,name:'Czytanie',color:'#5BD0E8',days:[],from:d(-2),sync:false}],
   log:{[d(-9)]:[1],[d(-8)]:[1],[d(-6)]:[1],[d(-1)]:[1,2],[T]:[1]}});
 set('mylife.goals.v1',{version:1,next:20,goals:[{id:1,name:'Bieg',why:'Forma',area:'Sport',status:'active',from:d(-30),due:d(60),order:1,hab:1,ms:[
   {id:2,name:'Plan',done:true,doneAt:d(-10),steps:[{id:3,name:'Buty',done:true}]},
   {id:4,name:'Odłożyć',done:false,steps:[],meter:{type:'number',from:0,to:1000,cur:999.996,unit:'zł'}}]},
   {id:5,name:'Stary',status:'done',doneAt:d(-40),from:d(-90),order:2,ms:[]}]});
 const y=T.slice(0,4), m=T.slice(0,7);
 set('mylife.fin.v1',{version:1,exp:[{id:'e1',date:T,desc:'Chleb',amt:30,cat:'food'}],inc:[],worth:{items:[{id:'w1',type:'a',name:'Konto IKE',val:1500}],hist:[]},cats:{mode:'default',custom:[]},
   cush:{monthly:0,months:6,items:[]},goals:[],inv:[{id:'v1',amt:1000,goal:'ETF',d:d(-70)},{id:'v2',amt:200,goal:'ETF',d:T}],invGoals:[],
   plan:{m:{[m]:{food:100}},y:{[y]:{food:1200}},order:[]},invRet:{links:[{id:'r1',aid:'w1',goals:['etf']}]}});}"""

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={'width':390,'height':844}, service_workers='block', accept_downloads=True); pg=await ctx.new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        w=lambda ms=100: pg.wait_for_timeout(ms); ev=pg.evaluate
        await pg.goto(U); await ev("localStorage.clear()"); await ev(SEED); await pg.reload(); await w(300)
        T=await ev("Core.todayKey()")
        dd=lambda k: k[8:10]+'.'+k[5:7]+'.'+k[0:4]
        d=lambda n: ev("(n)=>Core.addDays(Core.todayKey(),n)", n)
        await pg.goto(U+'#/settings'); await w(250); await stab(pg,'dat')
        heads=await ev("[...document.querySelectorAll('[data-a=xltog]')].map(e=>e.dataset.k)")
        chk('kolejność kart eksportu', heads==['xf','xt','xs','xh','xg'], heads)

        async def export(k, expname):
            await pg.click('[data-a=xltog][data-k=%s]'%k); await w(150)
            await pg.screenshot(path=SH+k+'.png', full_page=True)
            async with pg.expect_download() as dl: await pg.click('[data-a=xlexport][data-k=%s]'%k)
            f=await dl.value; path=SH+f.suggested_filename; await f.save_as(path)
            chk(k+': nazwa pliku', f.suggested_filename==expname, f.suggested_filename)
            await pg.click('[data-a=xltog][data-k=%s]'%k); await w(80)
            wb=openpyxl.load_workbook(path)
            return wb.sheetnames, {n:[['' if c.value is None else c.value for c in r] for r in wb[n].iter_rows()] for n in wb.sheetnames}

        # Rozliczenia
        names,s=await export('xs','rozliczenia-%s.xlsx'%T)
        chk('Rozliczenia: arkusze', names==['Należności i zobowiązania','Grupy – płatności','Grupy – bilans','Grupy – wyliczenie'], names)
        r=s[names[0]]; chk('długi: należność przed zobowiązaniem, kwoty liczbami', r[1][:4]==['Należność','Ala','Bilety',80] and r[2][:4]==['Zobowiązanie','Bartek','Obiad',50.5] and r[1][5]!='', r)
        r=s['Grupy – płatności']; chk('płatności: od najstarszej, podział', r[1][5]=='Wszyscy' and r[2][5]=='Ola, Jan', r)
        r=s['Grupy – bilans']; chk('bilans: saldo Ja +60', r[1][1:]==['Ja',90,30,0,60], r[1])
        r=s['Grupy – wyliczenie']; chk('wyliczenie: do rozliczenia, suma 60', all(x[4]=='do rozliczenia' for x in r[1:]) and sum(x[3] for x in r[1:])==60, r)

        # Nawyki
        names,s=await export('xh','nawyki-%s_%s.xlsx'%(await d(-9),T))
        chk('Nawyki: arkusze', names==['Nawyki','Historia'], names)
        r=s['Nawyki']; chk('Woda: seria 2, najdłuższa 2, 10 / 5 / 5, 50%', r[1][4:]==[2,2,10,5,5,50], r[1])
        chk('Czytanie: dziś nieodhaczone nie jest porzucone', r[2][6:]==[3,1,1,33], r[2])
        h=s['Historia']
        chk('Historia: wiersz na dzień, kolumny nawyków', h[0]==['Data','Dzień tygodnia','Woda','Czytanie'] and len(h)==11 and h[1][0]==dd(await d(-9)), h[0])
        chk('Historia: 1 / 0 / puste', h[1][2:]==[1,''] and h[3][2]==0 and h[10][2:]==[1,''], [h[1],h[3],h[10]])

        # Cele
        names,s=await export('xg','cele-%s.xlsx'%T)
        chk('Cele: arkusze', names==['Cele','Kamienie','Kroki'], names)
        r=s['Cele']; chk('cele: status, kamienie, nawyk', r[1][2]=='Aktywny' and r[1][8:]==[1,2,'Forma','Woda'] and r[2][2]=='Zrealizowany' and r[2][5]!='', r)
        r=s['Kamienie']; chk('miernik: wartość dokładna, 99%, niezaliczony', r[2][4]=='' and r[2][5]==99 and r[2][6]=='Liczbowy' and r[2][10]==999.996, r[2])
        chk('kroki', s['Kroki'][1]==['Bieg','Plan','Buty','tak'], s['Kroki'])

        # Finanse
        first=await d(-70); y=T[:4]
        first=min(first, y+'-01-01')   # plan roczny też jest „wpisem”
        names,s=await export('xf','finanse-%s_%s.xlsx'%(first,T))
        chk('Finanse: 5 arkuszy', names==['Wydatki','Przychody','Majątek','Inwestycje','Planer wydatków'], names)
        r=s['Inwestycje']; chk('wpłaty od najstarszej', r[1][1:3]==['ETF',1000] and r[2][1:3]==['ETF',200], r[:3])
        chk('ROI pod wpłatami', r[-1]==['Konto IKE','ETF',1200,1500,300,25], r[-1])
        r=s['Planer wydatków']; i=r.index(['Plany roczne','','','',''])
        chk('planer: miesiąc', [T[5:7]+'.'+y,'Jedzenie',100,30,70] in r[:i], r[:i])
        chk('planer: rok osobno', [y,'Jedzenie',1200,30,1170] in r[i:], r[i:])

        # Wyszukiwarka prowadzi do nowych kart
        await pg.goto(U+'#/search'); await w(200); await pg.fill('#srchq','eksport xlsx'); await w(150)
        chk('wyszukiwarka: 6 eksportów', (await pg.inner_text('#srcap')).startswith('Znaleziono: 6 '), await pg.inner_text('#srcap'))
        chk('bez błędów JS', not errs, errs)
        await b.close()
    srv.terminate(); print('WYNIK: %d OK, %d FAIL'%tuple(ok))
asyncio.run(main())
