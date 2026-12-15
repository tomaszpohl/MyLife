# v74 (Rozliczenia Z7, Z8, Z9; claude/spec/rozliczenia.md, punkt 9). Dane zmyślone; test nie zależy od dnia tygodnia ani od daty.
#   Z7 – osoby objętej płatnością „na wszystkich” (for: []) nie da się usunąć
#   Z8 – po usunięciu wszystkich płatności wyliczenie nadal pokazuje „przeniesiono ✓”, „Cofnij” i bilans
#   Z9 – zadanie o zwrocie z dopisaną godziną nie trafia do Kalendarza Google; wydarzenie utworzone wcześniej znika przy synchronizacji
from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys, json
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','9010','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 9010)
U='http://localhost:9010/'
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
    elif m=='PATCH': e=EV[path]; e.update(json.loads(r.post_data)); e['updated']=stamp(); body=e
    else: EV.pop(path,None); body={}
    await route.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}, body=json.dumps(body))

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.wait_for_timeout(200)
        ev=pg.evaluate; w=lambda ms=90: pg.wait_for_timeout(ms)
        async def fresh():
            await ev("localStorage.clear()"); await pg.goto(U); await pg.reload(); await w(200)
        async def go(url): await pg.goto(U+'#/'); await w(40); await pg.goto(U+url); await w(120)
        async def click(sel, ms=90): await pg.click(sel); await w(ms)
        main=lambda: pg.inner_text('main')

        # ===== Z7
        await fresh()
        gid=await ev("""(()=>{const g=Settle.addGroup('Wyjazd',['Ja','Ola','Ewa']);
          Settle.addPay(g.id,'Ja',90,'paliwo','2026-01-10',[]);return g.id;})()""")
        await ev(f"Settle.removePerson({gid},'Ola')")
        chk('Z7: osoba objęta płatnością „na wszystkich” nie została usunięta', await ev(f"Settle.group({gid}).people")==['Ja','Ola','Ewa'], await ev(f"Settle.group({gid}).people"))
        chk('Z7: personUsed mówi, że osoba jest używana', await ev(f"Settle.personUsed(Settle.group({gid}),'Ola')")==True)
        gid2=await ev("""(()=>{const g=Settle.addGroup('Obiad',['Ja','Ola','Ewa']);
          Settle.addPay(g.id,'Ja',60,'obiad','2026-01-10',['Ja','Ewa']);return g.id;})()""")
        await ev(f"Settle.removePerson({gid2},'Ola')")
        chk('Z7: osoba spoza podziału i płatności nadal da się usunąć', await ev(f"Settle.group({gid2}).people")==['Ja','Ewa'], await ev(f"Settle.group({gid2}).people"))

        # ===== Z8
        await fresh()
        gid=await ev("""(()=>{const g=Settle.addGroup('Wyjazd w góry',['Ja','Ewa','Adam']);
          Settle.addPay(g.id,'Ewa',600,'nocleg','2026-01-10',[]);Settle.setMe(g.id,'Ja');return g.id;})()""")
        await go(f'#/settle/calc/{gid}')
        await click('[data-a=scmove][data-v=owe]'); await click('[data-a=scimno]')
        chk('Z8: przed usunięciem płatności jest „przeniesiono ✓”', 'przeniesiono ✓' in await main())
        await ev(f"Settle.group({gid}).pays.map(x=>x.id).forEach(i=>Settle.removePay({gid},i))")
        chk('Z8: wszystkie płatności usunięte', await ev(f"Settle.group({gid}).pays.length")==0)
        await go(f'#/settle/calc/{gid}'); t=await main()
        chk('Z8: oznaczenie „przeniesiono ✓” nadal widoczne', 'przeniesiono ✓' in t, t[:200])
        chk('Z8: przycisk „Cofnij” widoczny', await pg.locator('[data-a=sgundo]').count()==1)
        chk('Z8: bilans uczestników widoczny', 'Bilans uczestników' in t)
        chk('Z8: brak komunikatu „Dodaj płatności…”', 'Dodaj płatności, aby zobaczyć wyliczenie.' not in t)
        await click('[data-a=sgundo]'); await click('[data-a=sgundoyes]')
        chk('Z8: „Cofnij” działa (wpis i oznaczenie znikają)', await ev(f"Settle.group({gid}).done.length")==0 and await ev("Settle.debts('owe').length")==0)
        t=await main()
        chk('Z8: bez płatności i bez oznaczeń znów „Dodaj płatności…”', 'Dodaj płatności, aby zobaczyć wyliczenie.' in t, t[:160])

        # ===== Z9: Kalendarz Google (atrapa API)
        ctx=await b.new_context(viewport={'width':390,'height':844}, service_workers='block'); g=await ctx.new_page(); g.on('pageerror', lambda e: errs.append(str(e)))
        await g.route('https://www.googleapis.com/**', api); EV.clear()
        await g.goto(U); await g.wait_for_timeout(200)
        await g.evaluate("""()=>{ localStorage.setItem('mylife.cal.v1', JSON.stringify({on:true,cid:'x.apps.googleusercontent.com',since:Core.todayKey(),mode:'both',known:{},err:[],ign:{}}));
          localStorage.setItem('mylife.cal.tok', JSON.stringify({t:'atrapa',exp:Date.now()+3600000})); }""")
        await g.reload(); await g.wait_for_timeout(300)
        tid=await g.evaluate("""()=>{const k=Core.todayKey();const e=Settle.addDebt('owe','Ktoś Zmyślony',5,'kawa',k,k);const t=Core.get(e.tid);t.time='12:00';Core.upsert(t);return t.id;}""")
        await g.evaluate("GCal.sync(false)")
        chk('Z9: zadanie o zwrocie z godziną nie tworzy wydarzenia', len(EV)==0 and await g.evaluate(f"!Core.get('{tid}').g"), [len(EV)])
        # zwykłe zadanie z godziną nadal jest wysyłane
        tid2=await g.evaluate("""()=>{const d=Core.blankTask(Core.todayKey());d.title='Zwykłe';d.time='13:00';return Core.upsert(d).id;}""")
        await g.evaluate("GCal.sync(false)")
        chk('Z9: zwykłe zadanie z godziną nadal trafia do Google', len(EV)==1, [len(EV)])
        # wydarzenie utworzone wcześniej (zadanie bez znacznika zwrotu → wysłane), potem znacznik wraca → wydarzenie znika
        await g.evaluate(f"""()=>{{const t=Core.get('{tid}'); window.__dd=t.debt; delete t.debt; Core.upsert(t);}}""")
        await g.evaluate("GCal.sync(false)")
        chk('Z9: (przygotowanie) wydarzenie dla zadania bez znacznika zwrotu powstało', len(EV)==2 and await g.evaluate(f"!!(Core.get('{tid}').g||{{}}).id"), [len(EV)])
        await g.evaluate(f"""()=>{{const t=Core.get('{tid}'); t.debt=window.__dd; Core.upsert(t);}}""")
        await g.evaluate("GCal.sync(false)")
        chk('Z9: wcześniej utworzone wydarzenie zadania o zwrocie znika z Google', len(EV)==1 and await g.evaluate(f"!Core.get('{tid}').g"), [len(EV)])
        await ctx.close()

        chk('brak błędów JS', not errs, errs)
        await b.close()

try: asyncio.run(main())
except Exception:
    import traceback; traceback.print_exc(); chk('test przerwany wyjątkiem', False)
finally:
    srv.terminate()
print('WYNIK', ok)
sys.exit(1 if ok[1] else 0)
