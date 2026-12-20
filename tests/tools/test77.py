from paths import ROOT, shots, wait_port
import asyncio, subprocess, time, sys, json
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8977','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8977)
U='http://localhost:8977/'; SH=shots('77')
ok=[0,0]
def chk(n,c): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(channel='chromium')
        ctx=await b.new_context(viewport={'width':390,'height':844})
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(300)
        ev=pg.evaluate
        async def go(h):
            await pg.goto(U+'#/'); await pg.goto(U+h); await pg.wait_for_timeout(150)
        async def click(s):
            await pg.click(s); await pg.wait_for_timeout(80)
        # v72 (N25): przypomnienie o pojedynczym nawyku
        await go('#/habits/edit/new')
        chk('domyślnie wyłączone', await pg.get_attribute('[data-a=hfrem]','aria-checked')=='false' and await pg.locator('.hform .ntclock').count()==0)
        await pg.fill('#h-name','Leki'); await click('[data-a=hfrem]')
        t = await pg.inner_text('.hform .ntclock')
        chk('po włączeniu 08:00', '08' in t and '00' in t)
        chk('ostrzeżenie: powiadomienia niewłączone', 'Powiadomienia nie są włączone na tym telefonie' in await pg.inner_text('.hform'))
        await click('[data-a=hfstep][data-k=remH][data-d="1"]'); await click('[data-a=hfstep][data-k=remM][data-d="-5"]')
        await click('[data-a=hfsave]')
        chk('zapis rem 09:55', await ev("Habits.own()[0].rem")=='09:55')
        await ev("Habits.upsert({name:'Czytanie',color:'#5BD0E8',days:[],sync:false})")
        chk('bez przypomnienia – brak pola', await ev("!('rem' in Habits.own()[1])"))
        P = "Notif.plan().filter(x=>x.id.slice(-10)===Core.addDays(Core.todayKey(),1))"
        pl = await ev(P)
        r = [x for x in pl if x['id'].startswith('r|')]; h = [x for x in pl if x['id'].startswith('h|')]
        chk('osobne powiadomienie z nazwą', len(r)==1 and r[0]['title']=='Leki' and r[0]['body']=='Przypomnienie o nawyku' and r[0]['url']=='#/habits')
        chk('o 09:55', await ev("(t)=>{const d=new Date(t);return d.getHours()===9&&d.getMinutes()===55}", r[0]['t']))
        chk('nawyk z godziną poza zbiorczym', len(h)==1 and h[0]['title']=='Nawyki na dziś: 1' and h[0]['body']=='Czytanie')
        await ev("Notif.set({hab:false})")
        pl = await ev(P)
        chk('wyłączona lista nie wyłącza przypomnienia', [x['id'][0] for x in pl if x['id'][0] in 'hr']==['r'])
        await ev("Habits.setDone(Habits.own()[0], Core.addDays(Core.todayKey(),1), true)")
        chk('odhaczony – bez przypomnienia', not [x for x in await ev(P) if x['id'].startswith('r|')])
        await ev("Habits.setDone(Habits.own()[0], Core.addDays(Core.todayKey(),1), false)")
        await ev("(()=>{const h=Habits.own()[0], d=Habits.dow(Core.addDays(Core.todayKey(),1)); Habits.upsert({id:h.id,name:h.name,color:h.color,days:[d%7+1],sync:false});})()")
        chk('tylko w zaplanowane dni', not [x for x in await ev(P) if x['id'].startswith('r|')])
        chk('edycja bez pola rem zachowuje godzinę', await ev("Habits.own()[0].rem")=='09:55')
        chk('kopia zawiera rem', await ev("Habits.exportData().list[0].rem")=='09:55')
        await ev("Habits.importData(Habits.exportData())")
        chk('po wczytaniu kopii rem zostaje', await ev("Habits.own()[0].rem")=='09:55')
        # limit 200
        await ev("Habits.wipe(); for(let i=0;i<40;i++) Habits.upsert({name:'R'+i,color:'#C8E26B',days:[],sync:false,rem:'23:55'})")
        chk('limit planu 200', await ev("Notif.plan().length")==200)
        # wyłączenie w formularzu
        await ev("Habits.wipe(); Habits.upsert({name:'Leki',color:'#C8E26B',days:[],sync:false,rem:'07:30'})")
        await go('#/habits/edit/1')
        chk('edycja pokazuje godzinę', '07' in await pg.inner_text('.hform .ntclock'))
        await pg.screenshot(path=SH+'form.png')
        await click('[data-a=hfrem]'); await click('[data-a=hfsave]')
        chk('wyłączenie usuwa pole', await ev("!('rem' in Habits.own()[0])"))
        await go('#/notif')
        await ev("Notif.set({hab:true})"); await go('#/notif')
        await click('[data-a=nttab][data-v=hab]')   # v91: opis w zakładce Nawyki
        chk('Powiadomienia: nowy opis listy', 'bez tych z własnym przypomnieniem' in await pg.inner_text('.ntlist'))
        chk('bez błędów JS', not errs)
        if errs: print(errs)
        await b.close()
try:
    asyncio.run(main())
finally:
    srv.terminate()
print('WYNIK', ok)
