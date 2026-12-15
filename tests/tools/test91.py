# v77 (Trening 2, claude/spec/trening.md): partie tylko ze słownika własnego. Dane i kopie sprzed v77 (bez znacznika musOwn):
#   partie ćwiczeń użytych w treningach i planach przepisują się raz z dawnej tabeli do słownika; istniejących wpisów (także
#   usuniętych z Katalogu) przepisanie nie rusza. Nowe ćwiczenie zostaje bez partii. Podpowiedzi nazw tylko z zapisanych treningów.
#   Dane zmyślone; test nie zależy od dnia tygodnia ani od daty.
from paths import ROOT, wait_port
import asyncio, subprocess, time, sys, json
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8994','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8994)
U='http://localhost:8994/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if (x!='' and not c) else '')

def ex(n): return {'name':n,'kind':'str','bw':False,'sets':[{'n':3,'kg':20,'reps':10}]}
# dane w postaci sprzed v77: bez pola musOwn
OLD={'version':1,'next':3,'list':[{'id':1,'d':'2026-03-10','name':'A','tags':[],'ex':[ex('Wyciskanie sztangi leżąc'),ex('Martwy ciąg'),ex('Przysiad ze sztangą'),ex('Moje własne')]},
    {'id':2,'d':'2026-03-11','name':'B','tags':[],'ex':[ex('wyciskanie sztangi lezac'),ex('Uginanie młotkowe')]}],
    'rec':{'next':1,'list':[]},'tags':[],'tagCol':{},'pol':{'seen':{},'q':[],'sq':{},'c37':1},'plans':{'next':2,'list':[{'id':1,'name':'P','tags':[],'ex':[ex('Plank')]}]}}
DICT={'martwy ciag':{'m':'hams','a':[],'n':'Martwy ciąg'},'przysiad ze sztanga':{'x':True,'m':None,'a':[],'n':'Przysiad ze sztangą'}}
PARTS="()=>Object.fromEntries(['Wyciskanie sztangi leżąc','Martwy ciąg','Przysiad ze sztangą','Uginanie młotkowe','Plank','Moje własne','Pompki'].map(n=>[n,TrainMus.part(n).m]))"
WANT={'Wyciskanie sztangi leżąc':'chest','Martwy ciąg':'hams','Przysiad ze sztangą':None,'Uginanie młotkowe':'biceps','Plank':'abs','Moje własne':None,'Pompki':None}

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        ctx=await b.new_context(viewport={'width':390,'height':844}, service_workers='block'); pg=await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        ev=pg.evaluate; w=lambda ms=200: pg.wait_for_timeout(ms)
        async def load(store):
            await pg.goto(U); await ev("localStorage.clear()")
            await ev("(s)=>Object.keys(s).forEach(k=>localStorage.setItem(k, JSON.stringify(s[k])))", store); await pg.reload(); await w(300)
        db=lambda: ev("JSON.parse(localStorage.getItem('mylife.train.v1'))")

        await load({'mylife.train.v1':OLD,'mylife.train.muscles.v1':DICT})
        got=await ev(PARTS)
        chk('dane sprzed v77: partie przepisane, własne i usunięte bez zmian', got==WANT, got)
        chk('znacznik przepisania zapisany, historia bez zmian', (await db()).get('musOwn')==1 and (await db())['list']==OLD['list'])
        d=await ev("TrainMus.dict()")
        chk('w słowniku tylko ćwiczenia użyte (bez całej tabeli)', sorted(d)==sorted(['wyciskanie sztangi lezac','martwy ciag','przysiad ze sztanga','uginanie mlotkowe','plank']), sorted(d))
        h=await ev("TrainMus.heatOf(Train.get(1).ex).v")
        chk('mapa ciepła: klatka 3 serie, uda tył 3 (korekta własna)', h['chest']==3 and h['hams']==3 and h['quads']==0, h)

        # przepisanie tylko raz: nowy trening z nazwą z dawnej tabeli zostaje bez partii
        await ev("Train.upsert({id:0,d:'2026-03-12',name:'C',tags:[],ex:[{name:'Pompki',kind:'str',bw:true,sets:[{n:1,kg:0,reps:1}]}]})"); await pg.reload(); await w(300)
        chk('po v77 nowe ćwiczenie zostaje „Bez partii”', await ev("TrainMus.part('Pompki').m") is None)
        # świeża instalacja: znacznik od pierwszego zapisu
        await load({})
        await ev("Train.upsert({id:0,d:'2026-03-12',name:'C',tags:[],ex:[{name:'Pompki',kind:'str',bw:true,sets:[{n:1,kg:0,reps:1}]}]})"); await pg.reload(); await w(300)
        chk('świeża instalacja: bez przepisywania po ponownym uruchomieniu', await ev("TrainMus.part('Pompki').m") is None and (await db()).get('musOwn')==1)

        # stara kopia (ze słownikiem i bez)
        kopia=dict(OLD); kopia['muscles']=DICT
        await load({}); await ev("(k)=>Train.importData(k)", kopia)
        got=await ev(PARTS)
        chk('stara kopia: partie przepisane przy wczytaniu', got==WANT and (await db()).get('musOwn')==1 and 'muscles' not in await db(), got)
        await load({}); await ev("(k)=>Train.importData(k)", OLD)
        got=await ev(PARTS)
        chk('stara kopia bez słownika: partie z dawnej tabeli', got['Martwy ciąg'] is not None and got['Przysiad ze sztangą']=='quads' and got['Moje własne'] is None, got)

        # nowa kopia: bez ponownego przepisywania
        await load({'mylife.train.v1':OLD,'mylife.train.muscles.v1':DICT})
        await ev("TrainMus.save('plank','Plank',null,[])"); e=await ev("Train.exportData()")
        await load({}); await ev("(k)=>Train.importData(k)", e)
        chk('kopia z v77: wyczyszczone partie zostają wyczyszczone', e.get('musOwn')==1 and await ev("TrainMus.part('Plank').m") is None)

        # podpowiedzi nazw: tylko z zapisanych treningów
        await load({'mylife.train.v1':OLD,'mylife.train.muscles.v1':DICT})
        await ev("TrainMus.save(null,'Tylko w katalogu','abs',[])")
        await pg.goto(U+'#/train/edit/new'); await w(300)
        async def sugg(t):
            await pg.locator('#ex-0-name').fill(''); await pg.locator('#ex-0-name').press_sequentially(t); await w(150)
            return await ev("[...document.querySelectorAll('.tsugg button')].map(b=>b.innerText)")
        s=await sugg('wyc'); chk('podpowiedź z historii', len(s)==1 and s[0].lower().startswith('wyciskanie'), s)
        for t,opis in (('tylko w','z Katalogu'),('plank','z planu'),('wiosł','z dawnej tabeli')):
            s=await sugg(t); chk(f'bez podpowiedzi {opis}', s==[], s)

        chk('brak błędów JS', not errs, errs[:3])
        await b.close()
asyncio.run(main()); srv.terminate()
print(f'\n{ok[0]} OK, {ok[1]} FAIL')
sys.exit(1 if ok[1] else 0)
