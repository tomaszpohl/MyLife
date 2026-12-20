# v88 (Platforma 12): wczytanie kopii sprawdza minimalną strukturę Nawyków, Cele i Paska skrótów jak pozostałe moduły.
#   Błędna struktura (pusty obiekt, tablica, brak tablicy głównej) → „Nic nie wczytano…”, żaden moduł się nie zmienia.
#   Poprawny pusty moduł zapisany przez aplikację i starsza kopia bez `qty` nadal się wczytują. Dane zmyślone, bez zależności od daty.
from paths import ROOT, wait_port, stab
import asyncio, subprocess, sys, json
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9104','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9104)
U='http://localhost:9104/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if (x!='' and not c) else '')
KEYS = ['mylive.v1','mylife.habits.v1','mylife.goals.v1','mylife.shortcuts.v1']

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        c=await b.new_context(viewport={'width':390,'height':844}, service_workers='block')
        pg=await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        ev=pg.evaluate; w=lambda ms=200: pg.wait_for_timeout(ms)
        await pg.goto(U); await ev("localStorage.clear()"); await pg.reload(); await w(300)
        await ev("""()=>{ Habits.upsert({name:'Nawyk przed', days:[], color:'#C8E26B', sync:false}); }""")
        await ev("""()=>{ localStorage.setItem('mylife.goals.v1', JSON.stringify({version:1,next:2,goals:[{id:1,name:'Cel przed',color:'#38D6C0',status:'active',ms:[]}]})); Goals.reload(); Shortcuts.add(SearchUI.keyOf(SearchUI.FUNCS[0])); }""")
        snap=lambda: ev("(ks)=>ks.map(k=>localStorage.getItem(k))", KEYS)
        before=await snap()
        chk('stan wyjściowy: nawyk, cel i skrót zapisane', 'Nawyk przed' in (before[1] or '') and 'Cel przed' in (before[2] or '') and '"ids":["' in (before[3] or ''), [x and x[:40] for x in before])
        async def load(mods):
            await pg.goto(U+'#/settings'); await w(300); await stab(pg,'dat')
            payload=json.dumps({'app':'MyLife','version':2,'exported':'x','modules':mods})
            await pg.set_input_files('#importFile', files=[{'name':'kopia.json','mimeType':'application/json','buffer':payload.encode('utf-8')}])
            await w(500)
            return await pg.inner_text('#app')
        bad = [
          ('habits', {}, 'Nawyki – plik nie zawiera danych nawyków.'),
          ('habits', [], 'Nawyki – plik nie zawiera danych nawyków.'),
          ('habits', {'version':1,'next':1,'list':'zle'}, 'Nawyki – plik nie zawiera danych nawyków.'),
          ('habits', {'version':1,'next':1,'list':[],'log':[]}, 'Nawyki – plik nie zawiera danych nawyków.'),
          ('habits', {'version':1,'next':1,'list':[],'qty':'x'}, 'Nawyki – plik nie zawiera danych nawyków.'),
          ('goals', {}, 'Cele – plik nie zawiera danych celów.'),
          ('goals', {'version':1,'next':1,'goals':{}}, 'Cele – plik nie zawiera danych celów.'),
          ('shortcuts', {}, 'Pasek skrótów – plik nie zawiera danych paska skrótów.'),
          ('shortcuts', {'ids':'x','bar':True}, 'Pasek skrótów – plik nie zawiera danych paska skrótów.'),
        ]
        for mod, val, msg in bad:
            # poprawne Zadania przed błędnym modułem: też nie mogą się zmienić
            txt = await load({'tasks':{'version':3,'tasks':[],'order':{}}, mod: val})
            chk(f'{mod} {json.dumps(val)[:40]}: odrzucone z przyczyną', 'Nic nie wczytano, dane w aplikacji bez zmian. Przyczyna: '+msg in txt, txt[-250:])
            chk(f'{mod} {json.dumps(val)[:40]}: żaden moduł się nie zmienił', await snap()==before)
        # poprawne puste moduły (kształt z eksportu aplikacji)
        empties = await ev("()=>({habits: {version:1,next:1,list:[],log:{},qty:{}}, goals: {version:1,next:1,goals:[]}, shortcuts: {ids:[],bar:null,labels:true}})")
        txt = await load(empties)
        after = await snap()
        chk('puste poprawne moduły: wczytane', 'Wczytano kopię' in txt and 'Nic nie wczytano' not in txt, txt[-250:])
        chk('puste poprawne moduły: zastąpiły dane', 'Nawyk przed' not in (after[1] or '') and 'Cel przed' not in (after[2] or '') and '"ids":[]' in (after[3] or ''), [x and x[:60] for x in after])
        # starsza kopia: nawyki bez `qty` i `log`, skróty bez `bar` i `labels`, cele bez `next`
        old = {'habits':{'list':[{'id':3,'name':'Stary nawyk','color':'#C8E26B','days':[1,2],'from':'2030-01-01'}]}, 'goals':{'goals':[{'id':1,'name':'Stary cel','ms':[]}]}, 'shortcuts':{'ids':[]}}
        txt = await load(old)
        after = await snap()
        chk('starsza kopia bez pól opcjonalnych: wczytana', 'Wczytano kopię' in txt and 'Stary nawyk' in (after[1] or '') and 'Stary cel' in (after[2] or ''), txt[-250:])
        # eksport i ponowny import własnych danych aplikacji
        exp = await ev("()=>({habits: Habits.exportData(), goals: Goals.exportData(), shortcuts: Shortcuts.exportData()})")
        txt = await load(exp)
        chk('własny eksport aplikacji wczytuje się', 'Wczytano kopię' in txt and 'Nic nie wczytano' not in txt, txt[-250:])
        chk('brak błędów JS', not errs, errs)
        await c.close(); await b.close()
try: asyncio.run(main())
except Exception:
    import traceback; traceback.print_exc(); chk('test przerwany wyjątkiem', False)
finally: srv.terminate()
print('WYNIK', ok); sys.exit(1 if ok[1] else 0)
