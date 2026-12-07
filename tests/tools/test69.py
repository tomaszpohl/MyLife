# v69: test N15 – Trening: Katalog ćwiczeń, plany treningowe i łączenie z Polar (zakres: claude/spec/trening.md, punkt 9, N15). Dane zmyślone.
#   Katalog: zmiana nazwy w treningach i planach, usunięcie z „Cofnij”, „Przywróć domyślne partie”
#   Plany: kopiowanie treningu do planu z ostrzeżeniem o duplikacie, „Zaplanuj trening” (jedno zadanie na plan na dzień), usunięcie planu z zadaniami (bez „Cofnij”)
#   Polar: łączenie automatyczne (tylko gdy jednoznaczne), ręczne, odłączanie, „Pomiń”
# Test nie zależy od dnia tygodnia ani od dzisiejszej daty: wszystkie daty są stałe (przeszłe), dni nie są wybierane względem „dziś”.
from paths import ROOT, shots
import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8969','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
U='http://localhost:8969/'
SH=shots('69')
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')
D1='2026-03-10'; D2='2026-03-11'; D3='2026-03-12'
def tr(d,name,exs):
    return "{id:0,d:'%s',name:'%s',tags:[],ex:[%s]}" % (d,name,','.join(exs))
def st(name,kg=50): return "{name:'%s',kind:'str',bw:false,sets:[{n:3,kg:%s,reps:8}]}" % (name,kg)

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.wait_for_timeout(200)
        ev=pg.evaluate; w=lambda ms=100: pg.wait_for_timeout(ms)
        async def fresh():
            await ev("localStorage.clear()"); await pg.goto(U); await pg.reload(); await w(220)
        async def click(sel, ms=110): await pg.click(sel); await w(ms)
        async def go(h): await pg.goto(U+h); await w(180)
        key=lambda name: ev("(n)=>TrainMus.norm(n)", name)
        names=lambda: ev("[...Train.list().filter(w=>w.src!=='polar').flatMap(w=>w.ex.map(x=>x.name)), ...Train.plans().flatMap(p=>p.ex.map(x=>x.name))]")

        # ============ Katalog ćwiczeń ============
        await fresh()
        await ev("Train.upsert(%s); Train.upsert(%s); Train.planUpsert({id:0,name:'Plan nóg',tags:[],ex:[%s]})" % (
            tr(D1,'Nogi 1',[st('Przysiad testowy'), st('Wiosłowanie testowe')]), tr(D2,'Nogi 2',[st('przysiad testowy',60)]), st('Przysiad testowy')))
        await go('#/train/catalog')
        k=await key('Przysiad testowy')
        chk('Katalog: wpis z treningów i planu na liście', await pg.locator(f'[data-a=trxcopen][data-k="{k}"]').count()==1)
        await click(f'[data-a=trxcopen][data-k="{k}"]')
        await pg.fill('#xc-name','Przysiad nowy'); await w(60); await click('[data-a=trxcsave]',160)
        n=await names()
        chk('Katalog: zmiana nazwy zmienia ją we wszystkich treningach i planach', n.count('Przysiad nowy')==3 and 'Przysiad testowy' not in n and 'przysiad testowy' not in n, n)
        chk('Katalog: komunikat „Zapisano: Przysiad nowy.”', 'Zapisano: Przysiad nowy.' in await pg.inner_text('.xcmsg'))
        k2=await key('Przysiad nowy')
        chk('Katalog: stary wpis zniknął, nowy jest', await pg.locator(f'[data-a=trxcopen][data-k="{k}"]').count()==0 and await pg.locator(f'[data-a=trxcopen][data-k="{k2}"]').count()==1)
        # usunięcie z „Cofnij”
        await click(f'[data-a=trxcopen][data-k="{k2}"]'); await click('[data-a=trxcdelask]'); await click('[data-a=trxcdelyes]',160)
        chk('Katalog: usunięty wpis znika z listy, jest przycisk „Cofnij”', await pg.locator(f'[data-a=trxcopen][data-k="{k2}"]').count()==0 and await pg.locator('[data-a=trxcundo]').count()==1)
        chk('Katalog: usunięcie nie kasuje ćwiczeń z treningów', (await names()).count('Przysiad nowy')==3)
        await click('[data-a=trxcundo]',160)
        chk('Katalog: „Cofnij” przywraca wpis', await pg.locator(f'[data-a=trxcopen][data-k="{k2}"]').count()==1 and await pg.locator('[data-a=trxcundo]').count()==0)
        # „Przywróć domyślne partie” – ćwiczenie z katalogu wbudowanego
        await ev("Train.upsert(%s)" % tr(D3,'Klatka',[st('Wyciskanie sztangi leżąc')]))
        await go('#/train'); await go('#/train/catalog'); kd=await key('Wyciskanie sztangi leżąc')
        dom=await ev("(n)=>TrainMus.part(n).m", 'Wyciskanie sztangi leżąc')
        await click(f'[data-a=trxcopen][data-k="{kd}"]'); await click('[data-a=trxcmain][data-m=back]'); await click('[data-a=trxcsave]',160)
        zm=await ev("(n)=>TrainMus.part(n).m", 'Wyciskanie sztangi leżąc')
        chk('Katalog: własna partia główna nadpisuje domyślną', zm=='back' and dom!='back', (dom,zm))
        await click(f'[data-a=trxcopen][data-k="{kd}"]')
        chk('Katalog: w oknie jest „Przywróć domyślne partie”', await pg.locator('[data-a=trxcrest]').count()==1)
        await click('[data-a=trxcrest]',160)
        chk('Katalog: „Przywróć domyślne partie” przywraca partię z katalogu wbudowanego, nazwa zostaje', await ev("(n)=>TrainMus.part(n).m", 'Wyciskanie sztangi leżąc')==dom and 'Wyciskanie sztangi leżąc' in await names())
        await pg.screenshot(path=SH+'katalog.png')

        # ============ Plany ============
        await fresh()
        await ev("Train.upsert(%s)" % tr(D1,'Trening A',[st('Martwy ciąg testowy'), st('Podciąganie testowe')]))
        wid=await ev("Train.list()[0].id")
        await go(f'#/train/day/{wid}'); await click('[data-a=trplancopy]',160)
        chk('Plany: kopiowanie bez duplikatu otwiera formularz nowego planu z ćwiczeniami treningu', '#/train/plan/new' in pg.url and await pg.input_value('#ex-0-name')=='Martwy ciąg testowy' and await pg.input_value('#ex-1-name')=='Podciąganie testowe', pg.url)
        await pg.fill('#p-name','Plan A'); await click('#trpsave',200)
        chk('Plany: zapis planu z kopii treningu', await ev("Train.plans().map(p=>p.name)")==['Plan A'])
        await go(f'#/train/day/{wid}'); await click('[data-a=trplancopy]',160)
        chk('Plany: drugie kopiowanie tych samych ćwiczeń – ostrzeżenie o duplikacie z nazwą planu', await pg.locator('[data-a=trdupyes]').count()==1 and 'Plan A' in await pg.inner_text('body'))
        await click('[data-a=trdupno]')
        chk('Plany: „Nie” zostaje na treningu, planów nadal jeden', await pg.locator('[data-a=trdupyes]').count()==0 and '#/train/day/' in pg.url and await ev("Train.plans().length")==1)
        await click('[data-a=trplancopy]',160); await click('[data-a=trdupyes]',160)
        chk('Plany: „Tak” mimo duplikatu otwiera formularz nowego planu', '#/train/plan/new' in pg.url, pg.url)
        # Zaplanuj trening
        pid=await ev("Train.plans()[0].id")
        r1=await ev("(p)=>{const r=Train.schedule(p,'2030-01-15'); return [r.dup, Train.planTasks(p).length]}", pid)
        r2=await ev("(p)=>{const r=Train.schedule(p,'2030-01-15'); return [r.dup, Train.planTasks(p).length]}", pid)
        r3=await ev("(p)=>{const r=Train.schedule(p,'2030-01-16'); return [r.dup, Train.planTasks(p).length]}", pid)
        chk('Zaplanuj: pierwszy wpis na dzień dodaje zadanie, powtórka tego dnia to duplikat bez nowego zadania, inny dzień dodaje', r1==[False,1] and r2==[True,1] and r3==[False,2], (r1,r2,r3))
        await ev("(p)=>Train.planUpsert(Object.assign({}, Train.plan(p), {name:'Plan A2'}))", pid)
        tt=await ev("(p)=>Train.planTasks(p).map(t=>t.title)", pid)
        chk('Zaplanuj: zmiana nazwy planu zmienia tytuły zaplanowanych zadań', tt==['Plan A2','Plan A2'], tt)
        # usunięcie planu z potwierdzeniem, bez „Cofnij”
        await go(f'#/train/plan/{pid}'); await click('[data-a=trdelask]')
        chk('Plany: usunięcie wymaga potwierdzenia, plan jeszcze jest', await pg.locator('[data-a=trpdelyes]').count()==1 and await ev("Train.plans().length")==1)
        await click('[data-a=trpdelyes]',200)
        chk('Plany: po potwierdzeniu plan i jego zaplanowane zadania zniknęły', await ev("Train.plans().length")==0 and await ev("Core.all().filter(t=>t.tplan===%d).length" % pid)==0)
        chk('Plany: po usunięciu brak „Cofnij” (TN2)', 'Cofnij' not in await pg.inner_text('body'))

        # ============ Łączenie z Polar ============
        await fresh()
        # D1: jeden ręczny trening i jedna sesja → łączy się automatycznie; D2: dwa ręczne i jedna sesja → nie; D3: sesja bez treningu
        await ev("Train.upsert(%s); Train.upsert(%s); Train.upsert(%s)" % (tr(D1,'Ręczny 1',[st('A')]), tr(D2,'Ręczny 2',[st('B')]), tr(D2,'Ręczny 3',[st('C')])))
        for pidv,d,nm in (('p1',D1,'Sesja 1'),('p2',D2,'Sesja 2'),('p3',D3,'Sesja 3')):
            await ev("Train.polQAdd({pid:'%s',d:'%s',start:'18:00',name:'%s',min:50,kcal:400,hrAvg:130,hrMax:160,load:90})" % (pidv,d,nm))
        chk('Polar: trzy sesje w kolejce', await ev("Train.polQ().length")==3)
        n=await ev("Train.polAuto()")
        linked=await ev("Train.list().filter(w=>w.pol&&w.pol.pid).map(w=>[w.name,w.pol.pid,w.pol.auto])")
        chk('Polar: auto-łączenie tylko tam, gdzie jednoznaczne (D1)', n==1 and linked==[['Ręczny 1','p1',True]], (n,linked))
        chk('Polar: dwa ręczne treningi tego dnia – sesja zostaje w kolejce, sesja bez treningu też', sorted(q['pid'] for q in await ev("Train.polQ()"))==['p2','p3'])
        # ręczne łączenie przez interfejs
        await go('#/train/history'); await click('[data-a=trqtog]')
        chk('Polar: karta „Z Polar do przypisania: 2” w Historii', 'Z Polar do przypisania: 2' in await pg.inner_text('.tqcard'))
        id2=await ev("Train.list().find(w=>w.name==='Ręczny 2').id")
        await click(f'[data-a=trqpick][data-p=p2][data-id="{id2}"]',160)
        l=await ev("Train.list().find(w=>w.name==='Ręczny 2').pol")
        chk('Polar: ręczne połączenie dopisuje dane sesji do wybranego treningu (nie auto)', l and l['pid']=='p2' and l['kcal']==400 and not l['auto'], l)
        chk('Polar: połączona sesja znika z kolejki', sorted(q['pid'] for q in await ev("Train.polQ()"))==['p3'])
        # „Pomiń”
        await click('[data-a=trqskip][data-p=p3]',160)
        chk('Polar: „Pomiń” usuwa sesję z kolejki, treningi bez zmian', await ev("Train.polQ().length")==0 and await ev("Train.list().length")==3)
        chk('Polar: pominięta sesja nie wraca po ponownym dodaniu (ten sam identyfikator)', await ev("Train.polQAdd({pid:'p3',d:'%s',name:'Sesja 3',min:50})" % D3)==False and await ev("Train.polQ().length")==0)
        # odłączanie przez interfejs
        await go(f'#/train/day/{id2}'); await click('[data-a=trqunlink]',160)
        chk('Polar: odłączenie zdejmuje dane z treningu i oddaje sesję do kolejki', await ev("Train.list().find(w=>w.name==='Ręczny 2').pol")==None and await ev("Train.polQ().map(q=>q.pid)")==['p2'], await ev("Train.polQ().map(q=>q.pid)"))
        chk('Polar: odłączony trening jest znów wolny do połączenia', await ev("Train.polFree().some(w=>w.name==='Ręczny 2')"))
        await pg.screenshot(path=SH+'polar.png')

        chk('brak błędów JS', not errs, errs)
        await b.close()
    print('\nWYNIK', ok)

asyncio.run(main()); srv.terminate()
