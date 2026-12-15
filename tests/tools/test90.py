# v77 (Planer 1, claude/spec/planer.md): z Kalendarza Google nie trafiają do planera wydarzenia bez godziny (całodniowe).
#   Już pobrane znikają przy synchronizacji (w każdym trybie), wydarzenia w Google zostają (żadnego DELETE); zadanie utworzone
#   w MyLife i zmienione w Google na całodniowe zostaje bez godziny i bez powiązania. Atrapa API Google; dane zmyślone,
#   daty liczone od dnia uruchomienia, bez reguł zależnych od dnia tygodnia.
from paths import ROOT, wait_port
import asyncio, subprocess, time, sys, json
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8993','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8993)
U='http://localhost:8993/'
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if (x!='' and not c) else '')

EV={}; NEV=[0]; LOG=[]; FAIL={'get':False}
H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}
def stamp(sec=0): return time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime(time.time()+sec))
async def api(route):
    r=route.request; m=r.method; path=r.url.split('/events')[1].split('?')[0].strip('/')
    if m!='OPTIONS': LOG.append((m,path))
    if FAIL['get'] and m=='GET' and path:
        await route.fulfill(status=500, content_type='application/json', headers=H, body='{"error":{"message":"x"}}'); return
    if m=='GET' and not path: body={'items':list(EV.values())}
    elif m=='GET':
        if path not in EV: await route.fulfill(status=404, content_type='application/json', headers=H, body='{"error":{"message":"Not Found"}}'); return
        body=EV[path]
    elif m=='POST':
        NEV[0]+=1; e=json.loads(r.post_data); e.update(id='new%d'%NEV[0], updated=stamp()); EV[e['id']]=e; body=e
    elif m=='PATCH': e=EV[path]; e.update(json.loads(r.post_data)); e['updated']=stamp(); body=e
    else: EV.pop(path,None); body={}
    await route.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps(body))
cnt=lambda m: sum(1 for x in LOG if x[0]==m)

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        ctx=await b.new_context(viewport={'width':390,'height':844}, service_workers='block', timezone_id='Europe/Warsaw'); g=await ctx.new_page(); g.on('pageerror', lambda e: errs.append(str(e)))
        await g.route('https://www.googleapis.com/**', api)
        await g.goto(U); await g.wait_for_timeout(200)
        ev=g.evaluate
        k=await ev("Core.addDays(Core.todayKey(),2)"); k2=await ev("(k)=>Core.addDays(k,1)", k)
        def allday(i, title, up=None, mine=None):
            e={'id':i,'status':'confirmed','summary':title,'start':{'date':k},'end':{'date':k2},'updated':up or stamp(-100)}
            if mine: e['extendedProperties']={'private':{'mylife':mine}}
            EV[i]=e; return e
        def timed(i, title, up=None, mine=None):
            e={'id':i,'status':'confirmed','summary':title,'start':{'dateTime':k+'T10:00:00'},'end':{'dateTime':k+'T11:00:00'},'updated':up or stamp(-100)}
            if mine: e['extendedProperties']={'private':{'mylife':mine}}
            EV[i]=e; return e
        async def setup(mode='both'):
            EV.clear(); LOG.clear(); FAIL['get']=False
            await ev("""(mode)=>{ localStorage.clear(); localStorage.setItem('mylife.cal.v1', JSON.stringify({on:true,cid:'x.apps.googleusercontent.com',since:Core.todayKey(),mode,known:{},err:[],ign:{}}));
              localStorage.setItem('mylife.cal.tok', JSON.stringify({t:'atrapa',exp:Date.now()+3600000})); }""", mode)
            await g.reload(); await g.wait_for_timeout(300)
        sync=lambda: ev("GCal.sync(false)")
        tasks=lambda: ev("Core.all().map(t=>({id:t.id,title:t.title,time:t.time||'',date:t.date,g:t.g?{id:t.g.id,src:t.g.src}:null,subs:t.subs.length}))")
        # zadanie jak pobrane przez wersję sprzed v77 (całodniowe), z podzadaniem i odhaczeniem
        async def old(eid, title, up, dur=0, src='g'):
            return await ev("""([eid,title,up,k,dur,src])=>{ const t=Core.blankTask(k); t.title=title; t.g={id:eid,src,up,dur,span:1,rec:false}; const s=Core.upsert(t);
              Core.addSub(s.id,'pod',k); s.g.sig=GCal.sig(s); Core.save(); GCal.state().known[s.id]={e:eid,title,date:k,time:''};
              localStorage.setItem('mylife.cal.v1', JSON.stringify(GCal.state())); return s.id; }""", [eid,title,up,k,dur,src])

        # 1. nowe wydarzenia: całodniowe pomijane, z godziną pobierane
        await setup(); allday('a1','Urodziny'); timed('t1','Wizyta')
        await sync()
        t=await tasks()
        chk('całodniowe nie jest pobierane, z godziną – tak', [(x['title'],x['time']) for x in t]==[('Wizyta','10:00')], t)
        chk('żadnych zapisów do Google', cnt('DELETE')==0 and cnt('POST')==0 and cnt('PATCH')==0, LOG)

        # 2. już pobrane całodniowe (tryby: oba, pobieranie, wysyłanie) znikają, wydarzenie zostaje
        for mode in ('both','get','send'):
            await setup(mode); e=allday('a1','Urodziny'); await old('a1','Urodziny',e['updated'])
            await sync()
            chk(f'[{mode}] pobrane całodniowe znika (z podzadaniami)', await tasks()==[], await tasks())
            chk(f'[{mode}] wydarzenie w Google zostaje, bez DELETE', 'a1' in EV and cnt('DELETE')==0, LOG)
            chk(f'[{mode}] wpis zniknął z listy znanych', await ev("Object.keys(GCal.state().known).length")==0)
            await sync(); await sync()
            chk(f'[{mode}] kolejne synchronizacje: nie wraca, bez DELETE', await tasks()==[] and 'a1' in EV and cnt('DELETE')==0, LOG)

        # 3. pobrane z godziną, w Google zmienione na całodniowe
        await setup(); timed('t1','Spotkanie'); await sync()
        chk('(przygotowanie) zadanie pobrane', len(await tasks())==1)
        allday('t1','Spotkanie', stamp(5)); await sync(); await sync()
        chk('pobrane zmienione na całodniowe znika, wydarzenie zostaje', await tasks()==[] and 't1' in EV and cnt('DELETE')==0, [await tasks(), LOG])

        # 4. własne (z MyLife) zmienione w Google na całodniowe: zostaje bez godziny i bez powiązania
        await setup()
        tid=await ev("(k)=>{ const t=Core.blankTask(k); t.title='Moje'; t.time='11:00'; return Core.upsert(t).id; }", k)
        await sync(); eid=await ev("(i)=>Core.get(i).g.id", tid)
        allday(eid,'Moje po zmianie', stamp(5), tid); LOG.clear(); await sync()
        t=await tasks()
        chk('własne zostaje, bez godziny i powiązania, z tytułem z Google', t==[{'id':tid,'title':'Moje po zmianie','time':'','date':k,'g':None,'subs':0}], t)
        await sync(); await sync()
        chk('kolejne synchronizacje: bez zmian i bez zapisów', await tasks()==t and eid in EV and cnt('DELETE')==0 and cnt('POST')==0 and cnt('PATCH')==0, LOG)
        await ev("(i)=>{ const t=Core.get(i); t.time='12:00'; Core.upsert(t); }", tid); await sync()
        chk('po dodaniu godziny powstaje nowe wydarzenie, stare zostaje', cnt('POST')==1 and eid in EV and len(EV)==2 and await ev("(i)=>Core.get(i).time", tid)=='12:00', LOG)

        # 5. własne oznaczone przez starszą wersję jako „z Google” (całodniowe): zostaje
        for mode in ('both','send'):
            await setup(mode)
            tid=await ev("(k)=>{ const t=Core.blankTask(k); t.title='Dawne własne'; return Core.upsert(t).id; }", k)
            e=allday('old1','Dawne własne', None, tid)
            await ev("([i,up,k])=>{ const t=Core.get(i); t.g={id:'old1',src:'g',up,dur:60,span:1,rec:false}; t.g.sig=GCal.sig(t); Core.save(); GCal.state().known[i]={e:'old1',title:t.title,date:k,time:''}; }", [tid,e['updated'],k])
            await sync(); await sync()
            t=await tasks()
            chk(f'[{mode}] dawne własne całodniowe zostaje bez powiązania', len(t)==1 and t[0]['id']==tid and t[0]['g'] is None, t)
            chk(f'[{mode}] … wydarzenie zostaje, bez DELETE', 'old1' in EV and cnt('DELETE')==0, LOG)

        # 6. błąd Google przy sprawdzaniu: zadanie zostaje, błąd na liście
        await setup('send'); e=allday('a1','Urodziny'); await old('a1','Urodziny',e['updated']); FAIL['get']=True
        await sync()
        chk('błąd 500: zadanie zostaje i jest błąd', len(await tasks())==1 and await ev("GCal.state().err.length")==1 and cnt('DELETE')==0, await tasks())

        # 7. wydarzenie całodniowe zmienione w Google na godzinne: zadanie zostaje i dostaje godzinę
        await setup(); e=allday('a1','Urodziny'); oid=await old('a1','Urodziny',e['updated'])
        timed('a1','Urodziny', stamp(5)); await sync()
        t=await tasks()
        chk('zmienione na godzinne: to samo zadanie z godziną i podzadaniem', len(t)==1 and t[0]['id']==oid and t[0]['time']=='10:00' and t[0]['subs']==1, t)

        # 8. cykl z MyLife zmieniony w Google na całodniowy
        await setup()
        rid=await ev("(k)=>{ const t=Core.blankTask(k); t.title='Cykl'; t.time='08:00'; t.repeat.type='daily'; return Core.upsert(t).id; }", k)
        await sync(); eid=await ev("(i)=>Core.get(i).g.id", rid)
        allday(eid,'Cykl', stamp(5), rid); LOG.clear(); await sync(); await sync()
        chk('cykl własny: zostaje bez godziny i powiązania, bez DELETE', await ev("(i)=>{const t=Core.get(i); return !!t && !t.time && !t.g && t.repeat.type==='daily'}", rid) and cnt('DELETE')==0 and cnt('POST')==0 and eid in EV, LOG)

        chk('brak błędów JS', not errs, errs[:3])
        await b.close()
asyncio.run(main()); srv.terminate()
print(f'\n{ok[0]} OK, {ok[1]} FAIL')
sys.exit(1 if ok[1] else 0)
