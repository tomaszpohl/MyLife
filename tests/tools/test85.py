# v75 (Planer dnia, Z26 część `g`; claude/spec/planer.md, punkt 9). Dane zmyślone; test nie zależy od dnia tygodnia ani od daty.
#   Zadanie cykliczne z godziną zostaje w MyLife, gdy aplikacja nie znała powiązania (po wczytaniu kopii: pusty albo ten sam kalendarz);
#   seria usunięta w Google po znanej synchronizacji nadal usuwa zadanie. Atrapa API Google.
from paths import ROOT, wait_port
import asyncio, subprocess, time, sys, json
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9014','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9014)
U='http://localhost:9014/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if x!='' else '')

EV={}; NEV=[0]
def stamp(sec=0): return time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime(time.time()+sec))
async def api(route):
    r=route.request; m=r.method; path=r.url.split('/events')[1].split('?')[0].strip('/')
    if m=='GET' and not path: body={'items':list(EV.values())}
    elif m=='GET': body=EV.get(path,{'status':'cancelled'})
    elif m=='POST':
        NEV[0]+=1; e=json.loads(r.post_data); e.update(id='ev%d'%NEV[0], updated=stamp()); EV[e['id']]=e; body=e
    elif m=='PATCH':
        if path not in EV: await route.fulfill(status=404, content_type='application/json', headers={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}, body='{"error":{"message":"Not Found"}}'); return
        e=EV[path]; e.update(json.loads(r.post_data)); e['updated']=stamp(); body=e
    else: EV.pop(path,None); body={}
    await route.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}, body=json.dumps(body))

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        ctx=await b.new_context(viewport={'width':390,'height':844}, service_workers='block'); g=await ctx.new_page(); g.on('pageerror', lambda e: errs.append(str(e)))
        await g.route('https://www.googleapis.com/**', api)
        await g.goto(U); await g.wait_for_timeout(200)
        async def setup():
            EV.clear()
            await g.evaluate("""()=>{ localStorage.clear(); localStorage.setItem('mylife.cal.v1', JSON.stringify({on:true,cid:'x.apps.googleusercontent.com',since:Core.todayKey(),mode:'both',known:{},err:[],ign:{}}));
              localStorage.setItem('mylife.cal.tok', JSON.stringify({t:'atrapa',exp:Date.now()+3600000})); }""")
            await g.reload(); await g.wait_for_timeout(300)
            return await g.evaluate("""()=>{const k=Core.todayKey();
              const a=Core.blankTask(k); a.title='Jednorazowe'; a.time='11:00'; const ia=Core.upsert(a).id;
              const r=Core.blankTask(k); r.title='Cykliczne'; r.time='12:00'; r.repeat.type='daily'; const ir=Core.upsert(r).id; return [ia,ir];}""")
        n_tasks=lambda: g.evaluate("Core.all().length")
        has=lambda i: g.evaluate(f"!!Core.get('{i}')")

        # 1. pusty kalendarz po wczytaniu kopii (zadania mają powiązanie, lista znanych jest pusta)
        ia,ir=await setup()
        await g.evaluate("GCal.sync(false)")
        chk('(przygotowanie) oba zadania mają wydarzenia', len(EV)==2, len(EV))
        EV.clear(); await g.evaluate("(()=>{const k=GCal.state().known; Object.keys(k).forEach(x=>delete k[x]);})()")
        await g.evaluate("GCal.sync(false)")
        chk('pusty kalendarz: zadanie jednorazowe zostaje', await has(ia))
        chk('pusty kalendarz: zadanie cykliczne zostaje', await has(ir))
        chk('pusty kalendarz: wydarzenia tworzą się od nowa (2)', len(EV)==2, len(EV))

        # 2. ten sam kalendarz po wczytaniu kopii: bez duplikatów
        ia,ir=await setup()
        await g.evaluate("GCal.sync(false)")
        await g.evaluate("(()=>{const k=GCal.state().known; Object.keys(k).forEach(x=>delete k[x]);})()")
        await g.evaluate("GCal.sync(false)")
        chk('ten sam kalendarz: 2 wydarzenia, bez duplikatów', len(EV)==2, len(EV))
        chk('ten sam kalendarz: 2 zadania', await n_tasks()==2, await n_tasks())

        # 3. seria usunięta w Google po znanej synchronizacji nadal usuwa zadanie
        ia,ir=await setup()
        await g.evaluate("GCal.sync(false)")
        eid=await g.evaluate(f"Core.get('{ir}').g.id")
        EV.pop(eid,None)
        await g.evaluate("GCal.sync(false)")
        chk('seria usunięta w Google (znana wcześniej): zadanie cykliczne znika', not await has(ir))
        chk('seria usunięta w Google: zadanie jednorazowe zostaje', await has(ia))

        chk('brak błędów JS', not errs, errs)
        await ctx.close(); await b.close()

try: asyncio.run(main())
except Exception:
    import traceback; traceback.print_exc(); chk('test przerwany wyjątkiem', False)
finally:
    srv.terminate()
print('WYNIK', ok)
sys.exit(1 if ok[1] else 0)
