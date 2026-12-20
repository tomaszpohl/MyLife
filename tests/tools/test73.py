# v70: test P6 – Cele: N6 (próg na dokładnej wartości, zaokrąglenie w stronę „jeszcze nie”, procent 100% tylko po spełnieniu) i N7 (autoprzewijanie przy przeciąganiu kamienia).
# Zakres: claude/spec/cele.md, punkt 1 i 4. Dane zmyślone. Test nie zależy od dnia tygodnia ani od daty: kamienie bez terminów, żadnych porównań z „dziś”.
# Przeciąganie jest emulowane myszą (nie palcem na telefonie).
from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8987','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8987)
U='http://localhost:8987/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(200)
        ev=pg.evaluate; w=lambda ms=120: pg.wait_for_timeout(ms)
        async def new_goal(name='Cel testowy'):
            g=await ev("(n)=>Goals.upsert({name:n,status:'paused'}).goal.id   // wstrzymane: limit 5 aktywnych celów nie przeszkadza", name); return g
        add=lambda g,e: ev("([g,e])=>Goals.msSave(g,Object.assign({due:null,meter:null,steps:[]},e)).ms.id",[g,e])
        async def show(g):
            await pg.goto(U+'#/goals'); await w(80); await pg.goto(U+'#/goals/g/%d'%g); await w(200)
        ms=lambda g,i=0: ev("([g,i])=>Goals.all().find(x=>x.id===g).ms[i]",[g,i])
        num=lambda fr,to,cur,unit='': {'type':'number','from':fr,'to':to,'cur':cur,'unit':unit}

        # ============ N6: próg rosnący ============
        g=await new_goal('Oszczędności'); await add(g,{'name':'1000 zł','meter':num(0,1000,999.96,'zł')}); await show(g)
        m=await ms(g)
        chk('N6 999,96 przy progu 1000: niezaliczony', not m['done'], m)
        t=await pg.inner_text('.gms')
        chk('N6 wartość zaokrąglona w stronę „jeszcze nie”: „teraz 999,9 zł”', 'teraz 999,9 zł' in t, t)
        chk('N6 procent celu 99% i postęp kamienia poniżej 1, nigdy 100% przed spełnieniem', await ev("([g])=>Goals.msP(Goals.all().find(x=>x.id===g).ms[0])<1",[g]) and await pg.inner_text('.gpct.big')=='99%', await pg.inner_text('.gpct.big'))
        # dokładnie próg
        await add(g,{'id':m['id'],'name':'1000 zł','meter':num(0,1000,1000,'zł')}); await show(g)
        m=await ms(g)
        chk('N6 dokładnie 1000: kamień zaliczony', m['done'] and m['meter']['cur']==1000, m)
        chk('N6 po spełnieniu progu 100%', await pg.inner_text('.gpct.big')=='100%')
        # tuż przed progiem
        g2=await new_goal('Tuż przed'); await add(g2,{'name':'p','meter':num(0,1000,999.99,'zł')}); await show(g2)
        chk('N6 999,99: niezaliczony i „teraz 999,9” (w dół), 99%', not (await ms(g2))['done'] and 'teraz 999,9 zł' in await pg.inner_text('.gms') and await pg.inner_text('.gpct.big')=='99%', await pg.inner_text('.gms'))

        # ============ N6: próg malejący ============
        g3=await new_goal('Waga'); await add(g3,{'name':'90 kg','meter':num(100,90,90.04,'kg')}); await show(g3)
        t=await pg.inner_text('.gms'); m=await ms(g3)
        chk('N6 malejący 90,04 przy progu 90: niezaliczony, „teraz 90,1 kg” (w górę), 99%', not m['done'] and 'teraz 90,1 kg' in t and await pg.inner_text('.gpct.big')=='99%', [t, m])
        await add(g3,{'id':m['id'],'name':'90 kg','meter':num(100,90,90,'kg')}); await show(g3)
        chk('N6 malejący dokładnie 90: zaliczony, 100%', (await ms(g3))['done'] and await pg.inner_text('.gpct.big')=='100%')

        # ============ N6: błędy zapisu liczb zmiennoprzecinkowych ============
        g4=await new_goal('Float'); await add(g4,{'name':'0,3','meter':num(0,0.3,0.1+0.2)}); await show(g4)
        chk('N6 0,1 + 0,2 wobec progu 0,3: zaliczony (błąd zapisu nie wpływa)', (await ms(g4))['done'], await ms(g4))
        g5=await new_goal('Zwykłe zaokrąglenie'); await add(g5,{'name':'k','meter':num(0,10,9.86,'')}); await show(g5)
        t=await pg.inner_text('.gms')
        chk('N6 wartość niespełniona zawsze w stronę „jeszcze nie” (9,86 → 9,8, nie 9,9), nie tylko przy progu', 'teraz 9,8' in t, t)

        # ============ N7: autoprzewijanie przy przeciąganiu ============
        g6=await new_goal('Długa lista')
        for i in range(14): await add(g6,{'name':'Kamień %02d'%(i+1)})
        await show(g6)
        order=lambda: ev("([g])=>Goals.all().find(x=>x.id===g).ms.map(m=>m.name)",[g6])
        sc="document.querySelector('.glist')"
        info=await ev("()=>{const s=%s; return {h:s.scrollHeight, c:s.clientHeight, t:s.scrollTop}}" % sc)
        chk('N7 lista dłuższa niż ekran (da się przewijać)', info['h']>info['c']+200, info)
        max0=info['h']-info['c']   # zakres przewijania z chwili chwycenia (tak liczy go kod)
        box=await ev("()=>{const r=%s.getBoundingClientRect(); return {top:r.top,bottom:r.bottom}}" % sc)
        a=await pg.locator('.gmsgrip').nth(0).bounding_box(); x=a['x']+a['width']/2; y=a['y']+a['height']/2
        await pg.mouse.move(x,y); await pg.mouse.down(); await pg.mouse.move(x,y+30,steps=4)
        await pg.mouse.move(x,box['bottom']-8,steps=10); await w(1200)
        s1=await ev("()=>%s.scrollTop" % sc)
        chk('N7 przy dolnej krawędzi lista przewija się sama', s1>100, s1)
        await w(2500); s2=await ev("()=>({t:%s.scrollTop, max:%s.scrollHeight-%s.clientHeight})" % (sc,sc,sc))
        chk('N7 przewijanie zatrzymuje się na końcu listy (zakres z chwili chwycenia)', abs(s2['t']-max0)<=2, [s2, max0])
        await pg.mouse.up(); await w(200)
        o=await order()
        chk('N7 kamień przeciągnięty na koniec listy', o[-1]=='Kamień 01' and len(o)==14, o)
        # z powrotem do góry
        a=await pg.locator('.gmsgrip').nth(13).bounding_box(); x=a['x']+a['width']/2; y=a['y']+a['height']/2
        await pg.mouse.move(x,y); await pg.mouse.down(); await pg.mouse.move(x,y-30,steps=4)
        await pg.mouse.move(x,box['top']+8,steps=10); await w(1200)
        s3=await ev("()=>%s.scrollTop" % sc)
        chk('N7 przy górnej krawędzi lista przewija się w górę', s3<s2['t']-100, [s2['t'], s3])
        await w(3500); s4=await ev("()=>%s.scrollTop" % sc)
        chk('N7 przewijanie zatrzymuje się na początku listy', s4==0, s4)
        await pg.mouse.up(); await w(200)
        o=await order()
        chk('N7 kamień wrócił na początek listy', o[0]=='Kamień 01' and len(o)==14, o)
        # ============ v92 (Cele 1): te same liczby w „Od” i „Do”, kierunek z „obecnie” przy zapisie ============
        sv=lambda g,e: ev("([g,e])=>Goals.msSave(g,Object.assign({due:null,steps:[]},e))",[g,e])
        eq=lambda cur,unit='kg',**k: dict({'type':'number','from':100,'to':100,'cur':cur,'unit':unit},**k)
        ge=await new_goal('Równe od i do')
        r=await sv(ge,{'name':'poniżej','meter':eq(80)}); m=r['ms']
        chk('C1 od = do, obecnie poniżej: zapis dozwolony, kierunek rosnący (1), niezaliczony, 0%', 'err' not in r and m['meter']['dir']==1 and not m['done'] and await ev("([g])=>Goals.pct(Goals.msP(Goals.get(g).ms[0]))",[ge])==0, r)
        r=await sv(ge,{'id':m['id'],'name':'poniżej','meter':eq(100)}); m=r['ms']
        chk('C1 zmiana „obecnie” na równe progowi: zaliczony od razu', m['done'] and m['meter']['dir']==1, m)
        r=await sv(ge,{'name':'powyżej','meter':eq(120)}); m2=r['ms']
        chk('C1 obecnie powyżej progu: kierunek malejący (-1), niezaliczony', m2['meter']['dir']==-1 and not m2['done'], m2)
        r=await sv(ge,{'name':'równe','meter':eq(100)}); m3=r['ms']
        chk('C1 obecnie równe progowi przy zapisie: zaliczony od razu, 100%', m3['done'] and await ev("([g])=>Goals.pct(Goals.msP(Goals.get(g).ms[2]))",[ge])==100, m3)
        # próg w ustalonym kierunku
        chk('C1 rosnący: 99,99 → 0, 100,01 → 1 (próg na dokładnej wartości)', await ev("()=>[Goals.meterP({from:100,to:100,dir:1,cur:99.99}),Goals.meterP({from:100,to:100,dir:1,cur:100.01}),Goals.meterP({from:100,to:100,dir:1,cur:100})]")==[0,1,1])
        chk('C1 malejący: 100,01 → 0, 99,99 → 1, 0,1+0,2 wobec 0,3 w obu kierunkach → 1', await ev("()=>[Goals.meterP({from:100,to:100,dir:-1,cur:100.01}),Goals.meterP({from:100,to:100,dir:-1,cur:99.99}),Goals.meterP({from:0.3,to:0.3,dir:1,cur:0.1+0.2}),Goals.meterP({from:0.3,to:0.3,dir:-1,cur:0.1+0.2})]")==[0,1,1,1])
        # zaokrąglenie „w stronę jeszcze nie” przy równych od i do
        gz=await new_goal('Zaokrąglenie od = do'); await sv(gz,{'name':'r','meter':eq(80)})
        await ev("([g])=>{const m=Goals.get(g).ms[0]; m.meter.cur=99.96; Goals.importData(Goals.exportData())}",[gz]); await show(gz)
        t=await pg.inner_text('.gms')
        chk('C1 rosnący od = do: 99,96 przy progu 100 → „teraz 99,9”, niezaliczony', 'teraz 99,9 kg' in t and not (await ms(gz))['done'], t)
        gy=await new_goal('Malejący od = do'); await sv(gy,{'name':'r','meter':eq(120)}); await ev("([g])=>{Goals.get(g).ms[0].meter.cur=100.04; Goals.importData(Goals.exportData())}",[gy]); await show(gy)
        t=await pg.inner_text('.gms')
        chk('C1 malejący od = do: 100,04 przy progu 100 → „teraz 100,1”, niezaliczony', 'teraz 100,1 kg' in t and not (await ms(gy))['done'], t)
        # edycja: sama nazwa/termin nie zmienia kierunku; zmiana „obecnie” ustala od nowa
        gk=await new_goal('Edycja kierunku'); r=await sv(gk,{'name':'k','meter':eq(80)}); mk=r['ms']
        r=await sv(gk,{'id':mk['id'],'name':'k','meter':eq(100)})
        chk('C1 przygotowanie: rosnący, zaliczony przy 100', r['ms']['done'] and r['ms']['meter']['dir']==1, r['ms'])
        await ev("([g])=>{Goals.get(g).ms[0].meter.cur=120; Goals.importData(Goals.exportData())}",[gk])   # wartość odeszła za próg, kamień zostaje zaliczony
        r=await sv(gk,{'id':mk['id'],'name':'tylko nazwa','meter':eq(120)})
        chk('C1 zapis bez zmiany od/do/obecnie (np. sama nazwa) zostawia kierunek rosnący', r['ms']['meter']['dir']==1 and r['ms']['done'], r['ms'])
        r=await sv(gk,{'id':mk['id'],'name':'tylko nazwa','meter':eq(130)})
        chk('C1 zmiana „obecnie” w edycji ustala kierunek od nowa: malejący', r['ms']['meter']['dir']==-1 and r['ms']['done'], r['ms'])
        r=await sv(gk,{'id':mk['id'],'name':'inne od','meter':{'type':'number','from':50,'to':100,'cur':120,'unit':'kg'}})
        chk('C1 od ≠ do: pole kierunku nie jest zapisywane', 'dir' not in r['ms']['meter'], r['ms']['meter'])
        # cofnięcie zaliczenia
        gu=await new_goal('Cofnięcie'); r=await sv(gu,{'name':'u','meter':eq(100)}); mu=r['ms']
        await ev("([g,mid])=>Goals.msUndo(g,mid)",[gu,mu['id']]); mu=await ms(gu)
        chk('C1 „Cofnij zaliczenie” przy nadal spełnionym progu: zalicza się ponownie', mu['done'], mu)
        await ev("([g])=>{const m=Goals.get(g).ms[0]; m.meter.dir=1; m.meter.cur=90; Goals.importData(Goals.exportData()); Goals.msUndo(g,m.id)}",[gu]); mu=await ms(gu)
        chk('C1 cofnięcie zaliczenia przy wartości poza progiem: niezaliczony', not mu['done'], mu)
        # stare dane bez pola dir: kierunek z „do − od”
        chk('C1 kamień bez dir liczy jak dotąd (rosnący i malejący z do − od)', await ev("()=>[Goals.meterP({from:0,to:10,cur:5}),Goals.meterP({from:10,to:0,cur:5}),Goals.dirOf({from:0,to:10}),Goals.dirOf({from:10,to:0})]")==[0.5,0.5,1,-1])
        # błędy zapisu
        e1=await sv(gk,{'name':'x','meter':{'type':'number','from':'','to':5,'cur':1}}); e2=await sv(gk,{'name':'x','meter':{'type':'number','from':100,'to':100,'cur':''}})
        e3=await sv(gk,{'name':'x','meter':{'type':'link','from':0,'to':0,'unit':'kg','link':{'src':'weight'}}})
        chk('C1 komunikaty: brak liczb; puste „obecnie” przy od = do; brak wartości z modułu przy od = do',
            e1.get('err')=='Wpisz liczby „od” i „do”.' and e2.get('err','').startswith('Wpisz „obecnie”') and e3.get('err','').startswith('Brak wartości z modułu'), [e1,e2,e3])
        # kopia: pole dir przechodzi przez eksport i wczytanie
        await ev("([g])=>Goals.importData(JSON.parse(JSON.stringify(Goals.exportData())))",[gy])
        chk('C1 kopia danych zachowuje pole dir', (await ms(gy))['meter']['dir']==-1)
        # okno kamienia: od = do z obecnie (interfejs)
        gi=await new_goal('Okno'); await pg.goto(U+'#/goals'); await w(80); await pg.goto(U+'#/goals/g/%d'%gi); await w(200)
        await pg.click('[data-a=gmsnew]'); await pg.fill('#gm-name','Z okna'); await pg.click('[data-a=gmtype][data-v=number]')
        await pg.fill('#gm-from','100'); await pg.fill('#gm-to','100'); await pg.fill('#gm-cur','120'); await pg.click('[data-a=gmssave]'); await w(100)
        mi=await ms(gi)
        chk('C1 okno kamienia: 100 / 100, obecnie 120 → zapis, malejący, opis „z 100 do 100”', mi['meter']['dir']==-1 and not mi['done'] and 'z 100 do 100 · teraz 120' in await pg.inner_text('.gms'), [mi, await pg.inner_text('.gms')])

        chk('bez błędów JS', not errs, errs)
        await b.close()
asyncio.run(main()); srv.terminate()
print('\nWYNIK:', ok[0], 'OK,', ok[1], 'FAIL')
sys.exit(1 if ok[1] else 0)
