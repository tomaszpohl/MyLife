# v97 (Platforma 1; claude/spec/platforma.md, punkt 5): klucz powiadomień w aplikacji – pole w „Na tym telefonie”, komunikaty przy braku,
#   złym kluczu i sekrecie nieustawionym w Cloudflare, notka na ekranie głównym, klucz poza kopią danych, stary worker.js.
#   Dotąd nietestowane akcje: ntoff, ntretry. Push, zgoda i pośrednik są atrapą; klucz losowany przy uruchomieniu.
from paths import ROOT, wait_port, stab
import asyncio, json, secrets, subprocess, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8996','-d',ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait_port(srv, 8996)
U='http://localhost:8996/'
KEY=secrets.token_urlsafe(24); BAD=secrets.token_urlsafe(24)
ok=[0,0]
def chk(n,c,x=''): ok[0 if c else 1]+=1; print(('OK  ' if c else 'FAIL'), n, ('→ '+str(x)) if (x!='' and not c) else '')

FAKE = """(()=>{ let sub=null; const mk=()=>({ endpoint:'https://fcm.googleapis.com/fcm/send/zmyslony', toJSON(){return {endpoint:this.endpoint};}, unsubscribe:async()=>{ sub=null; return true; } });
  const reg={ pushManager:{ getSubscription:async()=>sub, subscribe:async()=>(sub=mk()) } };
  Object.defineProperty(navigator,'serviceWorker',{configurable:true,value:{ ready:Promise.resolve(reg), register:async()=>reg, addEventListener(){}, controller:null }});
  window.PushManager=window.PushManager||function(){};
  const N=function(){}; Object.defineProperty(N,'permission',{get:()=>localStorage.getItem('test.perm')||'default'});
  N.requestPermission=async()=>{ localStorage.setItem('test.perm','granted'); return 'granted'; }; window.Notification=N; })()"""

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        c=await b.new_context(viewport={'width':390,'height':844}, accept_downloads=True)
        await c.add_init_script(FAKE)
        W={'mode':'new'}; calls=[]
        async def worker(r):
            q=r.request; path='/push/'+q.url.split('/push/')[1]; auth=q.headers.get('authorization','')
            cors={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'Authorization, Content-Type, Accept'}
            if q.method=='OPTIONS': await r.fulfill(status=204, headers=cors); return
            calls.append((path, auth, q.post_data or ''))
            if W['mode']=='net': await r.abort(); return
            st,o=200,{'ok':True}
            if path=='/push/key': o={'key':'A'*87}
            elif path=='/push/sub' and W['mode']=='new' and auth!='Bearer '+KEY: st,o=401,{'error':'bad_key'}
            elif path=='/push/sub' and W['mode']=='nosecret': st,o=503,{'error':'no_push_key'}
            await r.fulfill(status=st, headers=cors, content_type='application/json', body=json.dumps(o))
        await c.route('**/push/**', worker)
        pg=await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        ev=pg.evaluate; w=lambda ms=200: pg.wait_for_timeout(ms); n=lambda s: pg.locator(s).count()
        async def go(h): await pg.goto('about:blank'); await pg.goto(U+h); await w(300)
        card=lambda: pg.inner_text('.ntstate')
        subs=lambda: [x for x in calls if x[0]=='/push/sub']
        async def fill(v): await pg.fill('#ntkey', v)
        push=lambda: ev("JSON.parse(localStorage.getItem('mylife.notif.push')||'{}')")

        await go('#/'); await ev("()=>{ localStorage.clear(); const t=Core.blankTask(Core.addDays(Core.todayKey(),1)); t.title='Zadanie zmyślone'; t.time='10:00'; Core.upsert(t); }")

        # ================= Pierwsze włączenie =================
        await go('#/'); chk('powiadomienia wyłączone: bez notki o kluczu', await n('[data-ntnote]')==0)
        await go('#/notif'); chk('wyłączone, bez klucza: pole i jeden przycisk', await n('#ntkey')==1 and await n('[data-a=nton]')==0 and 'Zapisz klucz i włącz powiadomienia' in await card(), await card())
        chk('pole klucza zasłonięte', await pg.get_attribute('#ntkey','type')=='password')
        await fill('abc'); await pg.click('[data-a=ntkeyshow]'); chk('„Pokaż” odsłania wpis i go nie gubi', await pg.get_attribute('#ntkey','type')=='text' and await pg.input_value('#ntkey')=='abc')
        await pg.click('[data-a=ntkeysave]'); await w()
        chk('za krótki klucz: komunikat, nic nie zapisane ani wysłane', 'Klucz ma co najmniej 16 znaków.' in await card() and await ev("localStorage.getItem('mylife.notif.key')") is None and not calls, await card())
        await fill(' '+KEY+' '); await pg.click('[data-a=ntkeysave]'); await w(500)
        t=await card(); chk('dobry klucz: powiadomienia włączone, pole znika', 'Włączone na tym telefonie' in t and await n('#ntkey')==0 and 'Zmień klucz' in t, t)
        chk('klucz idzie w nagłówku, tylko do /push/sub', subs() and subs()[-1][1]=='Bearer '+KEY and all(KEY not in x[2] for x in calls) and all(x[1]=='' for x in calls if x[0]!='/push/sub'))
        chk('zapisany klucz nie jest nigdzie na ekranie', KEY not in await pg.content())
        await go('#/'); chk('dobry klucz: bez notki na ekranie głównym', await n('[data-ntnote]')==0)

        # ================= Kopia danych bez klucza =================
        await go('#/settings'); await stab(pg,'dat'); await pg.click('[data-a=export]')
        async with pg.expect_download() as dl: await pg.click('[data-a=bkok]')
        txt=open(await (await dl.value).path(),encoding='utf-8').read()
        chk('kopia danych nie zawiera klucza', KEY not in txt and 'notif.key' not in txt and 'Zadanie zmyślone' in txt)

        # ================= Zmiana na zły klucz, naprawa =================
        await go('#/notif'); await pg.click('[data-a=ntkeyedit]'); await w(); chk('„Zmień klucz”: puste pole i „Anuluj”', await pg.input_value('#ntkey')=='' and await n('[data-a=ntkeyno]')==1)
        await pg.click('[data-a=ntkeyno]'); await w(); chk('„Anuluj”: klucz bez zmian', await n('#ntkey')==0 and await ev("localStorage.getItem('mylife.notif.key')")==KEY)
        await pg.click('[data-a=ntkeyedit]'); await fill(BAD); await pg.click('[data-a=ntkeysave]'); await w(500)
        t=await card(); chk('zły klucz: komunikat o odrzuceniu', 'Pośrednik odrzucił klucz. Sprawdź, czy jest taki sam jak PUSH_KEY w Cloudflare.' in t, t)
        chk('zły klucz: można wyłączyć powiadomienia', await n('[data-a=ntoff]')==1)
        await go('#/'); chk('zły klucz: notka na ekranie głównym, bez „Później”', await pg.get_attribute('[data-ntnote]','data-ntnote')=='bad' and await n('[data-ntnote] [data-a=bklater]')==0)
        W['mode']='net'; await ev("()=>{ const t=Core.blankTask(Core.addDays(Core.todayKey(),2)); t.title='Drugie'; t.time='11:00'; Core.upsert(t); }"); await w(2000)
        chk('chwilowy brak sieci nie chowa notki o złym kluczu', await ev("Notif.keyIssue()")=='bad'); W['mode']='new'
        await pg.click('[data-ntnote] a'); await w(300); chk('notka prowadzi do Powiadomień', await ev('location.hash')=='#/notif')
        await fill(KEY); await pg.click('[data-a=ntkeysave]'); await w(500)
        chk('poprawiony klucz: znów włączone', 'Włączone na tym telefonie' in await card(), await card())

        # ================= Powiadomienia włączone przed v97 (bez klucza) =================
        await ev("localStorage.removeItem('mylife.notif.key')"); W['mode']='old'
        await go('#/'); chk('włączone bez klucza: notka na ekranie głównym', await pg.get_attribute('[data-ntnote]','data-ntnote')=='none')
        k=len(subs()); await ev("()=>{ const t=Core.blankTask(Core.addDays(Core.todayKey(),3)); t.title='Trzecie'; t.time='12:00'; Core.upsert(t); }"); await w(2000)
        chk('stary worker.js, brak klucza: godziny nadal są wysyłane', len(subs())==k+1 and subs()[-1][1]=='' and (await push())['err']=='', await push())
        await go('#/notif'); t=await card(); chk('brak klucza: komunikat o 7 dniach', 'brakuje klucza' in t and 'w ciągu 7 dni' in t, t)
        await fill(KEY); await pg.click('[data-a=ntkeysave]'); await w(500); chk('stary worker.js: klucz przyjęty', 'Włączone na tym telefonie' in await card(), await card())
        W['mode']='nosecret'; await pg.click('[data-a=ntkeyedit]'); await fill(KEY); await pg.click('[data-a=ntkeysave]'); await w(500)
        t=await card(); chk('brak sekretu w Cloudflare: osobny komunikat', 'W pośredniku nie ustawiono klucza (PUSH_KEY). Dodaj go w Cloudflare.' in t, t)
        await go('#/'); chk('brak sekretu: notka na ekranie głównym', await pg.get_attribute('[data-ntnote]','data-ntnote')=='srv')

        await go('#/notif'); W['mode']='new'; await pg.click('[data-a=ntkeysave]'); await w(500)
        chk('puste pole sprawdza zapisany klucz', 'Włączone na tym telefonie' in await card() and subs()[-1][1]=='Bearer '+KEY, await card())

        # ================= ntretry, ntoff =================
        # v98 (Platforma 24): najpierw mija samoczynne wysłanie (1,5 s po wejściu na ekran); inaczej mogło wyprzedzić dotknięcie „Spróbuj ponownie”
        await w(2000)
        W['mode']='net'; await pg.click('[data-a=ntkeyedit]'); await fill(KEY); await pg.click('[data-a=ntkeysave]'); await w(500)
        chk('brak połączenia: komunikat o usłudze, nie o kluczu', 'Nie udało się połączyć z usługą powiadomień' in await card() and await n('[data-a=ntretry]')==1, await card())
        W['mode']='new'; await pg.click('[data-a=ntretry]'); await w(500); chk('ntretry: ponowne wysłanie', 'Włączone na tym telefonie' in await card(), await card())
        await pg.click('[data-a=ntoff]'); await w(500)
        t=await card(); chk('ntoff: wyłączone na tym telefonie i u pośrednika', 'nie są jeszcze włączone' in t and calls[-1][0]=='/push/off' and not (await push())['on'], t)
        chk('po wyłączeniu klucz zostaje, włączenie bez wpisywania', await n('[data-a=nton]')==1 and await n('#ntkey')==0)
        await pg.click('[data-a=nton]'); await w(500); chk('nton: włączone zapisanym kluczem', 'Włączone na tym telefonie' in await card(), await card())
        for vw,vh in ((390,844),(360,640)):
            await pg.set_viewport_size({'width':vw,'height':vh}); await w(100); await pg.click('[data-a=ntkeyedit]'); await w()
            r=await ev("()=>[...document.querySelectorAll('.ntstate button, #ntkey')].map(e=>{const r=e.getBoundingClientRect();return [r.width,r.height,r.right]})")
            chk(f'{vw} px: przyciski i pole co najmniej 44 px, nic nie wystaje', all(x[0]>=44 and x[1]>=44 and x[2]<=vw for x in r) and await ev("document.documentElement.scrollWidth<=innerWidth"), r)
            await pg.click('[data-a=ntkeyno]'); await w()
        chk('bez błędów JS', not errs, errs[:3])
        await b.close()
    print('WYNIK', ok)
try: asyncio.run(main())
finally: srv.kill()
sys.exit(1 if ok[1] else 0)
