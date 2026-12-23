import w from './out/worker.mjs';
const kv = new Map(); let ok=0, bad=0; const chk=(n,c)=>{ c?ok++:bad++; console.log((c?'OK  ':'FAIL')+n); };
const KEY = crypto.randomUUID();   // v97: klucz losowany przy uruchomieniu, nie ma go w kodzie
const env = { ALLOWED_ORIGIN:'https://tomaszpohl.github.io', PUSH_KEY: KEY, PUSH: { async get(k,t){ const v=kv.get(k); return v==null?null:(t==='json'?JSON.parse(v):v); }, async put(k,v){ kv.set(k,v); } } };
const sent=[]; let status=201;
globalThis.fetch = async (u, o) => { sent.push({u, o}); return new Response(null,{status}); };
const req=(p,m,b,key=KEY)=>new Request('https://w.example'+p,{method:m||'GET',headers:Object.assign({'Content-Type':'application/json'}, key && p==='/push/sub' ? {Authorization:'Bearer '+key} : {}),body:b?JSON.stringify(b):undefined});
let r = await w.fetch(req('/push/key'), env); const k=(await r.json()).key;
chk('klucz publiczny 65 B', Buffer.from(k,'base64url').length===65);
r = await w.fetch(req('/push/key'), env); chk('klucz stały', (await r.json()).key===k);
const now=Date.now(), m=Math.floor(now/60000)*60000;
r = await w.fetch(req('/push/sub','POST',{id:'abcdefgh12',sub:{endpoint:'https://fcm.googleapis.com/fcm/send/xyz',keys:{p256dh:'a',auth:'b'}},times:[m+120000+5000, m+180000, now-3600000]}), env);
const j=await r.json(); chk('zapis terminów (2, przeszły odrzucony)', j.ok && j.n===2);
chk('KV bez kluczy p256dh', !kv.get('sched').includes('p256dh'));
await w.scheduled({scheduledTime:m+60000}, env, {waitUntil:(p)=>p}); 
await new Promise(r=>setTimeout(r,50)); chk('brak pushu poza terminem', sent.length===0);
await w.scheduled({scheduledTime:m+120000}, env, {waitUntil:(p)=>p}); await new Promise(r=>setTimeout(r,50));
chk('push w minucie terminu', sent.length===1 && sent[0].u.includes('fcm'));
const a=sent[0].o.headers.Authorization; chk('nagłówek vapid', /^vapid t=[\w-]+\.[\w-]+\.[\w-]+, k=/.test(a));
const [h,p,s]=a.slice(8).split(', k=')[0].split('.'); const cl=JSON.parse(Buffer.from(p,'base64url'));
chk('JWT: aud = origin usługi, sub = adres aplikacji', cl.aud==='https://fcm.googleapis.com' && cl.sub==='https://tomaszpohl.github.io');
// weryfikacja podpisu
const pub = await crypto.subtle.importKey('raw', Buffer.from(k,'base64url'), {name:'ECDSA',namedCurve:'P-256'}, false, ['verify']);
chk('podpis ES256 poprawny', await crypto.subtle.verify({name:'ECDSA',hash:'SHA-256'}, pub, Buffer.from(s,'base64url'), new TextEncoder().encode(h+'.'+p)));
chk('push bez treści, TTL', sent[0].o.headers['Content-Length']==='0' && sent[0].o.headers.TTL==='900');
status=410; await w.scheduled({scheduledTime:m+180000}, env, {waitUntil:(p)=>p}); await new Promise(r=>setTimeout(r,50));
chk('410 usuwa urządzenie', !JSON.parse(kv.get('sched')).abcdefgh12);
r = await w.fetch(req('/push/sub','POST',{id:'x',sub:{endpoint:'https://fcm.googleapis.com/fcm/send/c'},times:[]}), env); chk('zły id odrzucony', r.status===400);
r = await w.fetch(req('/push/sub','POST',{id:'abcdefgh12',sub:{endpoint:'http://fcm.googleapis.com/fcm/send/c'},times:[]}), env); chk('endpoint bez https odrzucony', r.status===400);
r = await w.fetch(req('/push/sub','POST',{id:'abcdefgh12',sub:{endpoint:'https://fcm.googleapis.com/fcm/send/c'},times:[m+600000]}), env);
r = await w.fetch(req('/push/off','POST',{id:'abcdefgh12'}), env); chk('push/off', (await r.json()).ok && !JSON.parse(kv.get('sched')).abcdefgh12);
r = await w.fetch(req('/push/key'), {ALLOWED_ORIGIN:'https://x.y'}); chk('brak KV → no_kv', r.status===500 && (await r.json()).error==='no_kv');
r = await w.fetch(new Request('https://w.example/push/sub',{method:'OPTIONS'}), env); chk('CORS preflight', r.status===204 && r.headers.get('Access-Control-Allow-Origin')==='https://tomaszpohl.github.io');
r = await w.fetch(req('/'), {...env, POLAR_CLIENT_ID:'a', POLAR_CLIENT_SECRET:'b'}); chk('strona główna – status KV', (await r.text()).includes('Powiadomienia (KV „PUSH”): gotowe'));
for (let i=0;i<5;i++) await w.fetch(req('/push/sub','POST',{id:'devdevdev'+i,sub:{endpoint:'https://fcm.googleapis.com/fcm/send/'+i},times:[]}), env);
r = await w.fetch(req('/push/sub','POST',{id:'devdevdev9',sub:{endpoint:'https://fcm.googleapis.com/fcm/send/9'},times:[]}), env); chk('limit 5 urządzeń', r.status===429);
// ---------- v97 (Platforma 1): klucz PUSH_KEY, lista usług push, zakres Polar ----------
kv.delete('sched'); const FCM='https://fcm.googleapis.com/fcm/send/', body=(e,id='keytest01')=>({id,sub:{endpoint:e},times:[m+600000]}), err=async (x)=>(await x.json()).error;
r = await w.fetch(req('/push/sub','POST',body(FCM+'a'),null), env); chk('bez klucza: 401 bad_key', r.status===401 && await err(r)==='bad_key');
chk('odmowa ma nagłówek CORS (aplikacja odczyta przyczynę)', r.headers.get('Access-Control-Allow-Origin')===env.ALLOWED_ORIGIN);
r = await w.fetch(req('/push/sub','POST',body(FCM+'a'),KEY+'x'), env); chk('zły klucz: 401 bad_key', r.status===401);
r = await w.fetch(req('/push/sub','POST',body(FCM+'a'),KEY.slice(0,-1)), env); chk('klucz bez ostatniego znaku: 401', r.status===401);
chk('odmowa niczego nie zapisuje', !kv.get('sched'));
r = await w.fetch(req('/push/sub','POST',body(FCM+'a')), {...env, PUSH_KEY:undefined}); chk('brak sekretu: 503 no_push_key', r.status===503 && await err(r)==='no_push_key');
r = await w.fetch(req('/push/sub','POST',body(FCM+'a'),'krotki'), {...env, PUSH_KEY:'krotki'}); chk('sekret krótszy niż 16 znaków: 503', r.status===503);
for (const e of ['https://a.b/c','https://fcm.googleapis.com.zly.example/x','https://zlyfcm.googleapis.com/x','https://fcm.googleapis.com:8443/x','https://u:p@fcm.googleapis.com/x','https://push.services.mozilla.com.x.pl/a']) { r = await w.fetch(req('/push/sub','POST',body(e)), env); chk('odrzucony adres '+e, r.status===400 && await err(r)==='bad_sub'); }
for (const e of [FCM+'a','https://updates.push.services.mozilla.com/wpush/v2/a','https://wns2-par02p.notify.windows.com/w/?token=a','https://web.push.apple.com/a']) { r = await w.fetch(req('/push/sub','POST',body(e)), env); chk('przyjęty adres '+e, r.status===200); }
r = await w.fetch(req('/push/off','POST',{id:'keytest01'}), env); chk('push/off działa bez klucza', r.status===200 && !JSON.parse(kv.get('sched')).keytest01);
r = await w.fetch(req('/push/key'), {...env, PUSH_KEY:undefined}); chk('push/key nie wymaga klucza', r.status===200);
kv.set('sched', JSON.stringify({obcy0001:{sub:{endpoint:'https://obcy.example/x'},times:[m+600000],at:now}, moj00001:{sub:{endpoint:FCM+'m'},times:[m+600000],at:now}})); sent.length=0; status=201;
await w.scheduled({scheduledTime:m+600000}, env, {waitUntil:(p)=>p}); await new Promise(r=>setTimeout(r,50));
chk('cron: wpis z obcym adresem usunięty bez zapytania, działający bez klucza dalej dostaje push', sent.length===1 && sent[0].u===FCM+'m' && !JSON.parse(kv.get('sched')).obcy0001 && !!JSON.parse(kv.get('sched')).moj00001);
const pol={...env, POLAR_CLIENT_ID:'a', POLAR_CLIENT_SECRET:'b'};
r = await w.fetch(req('/'), pol); let tx=await r.text(); chk('strona główna: klucz ustawiony, bez jego treści', tx.includes('Klucz powiadomień (PUSH_KEY): ustawiony') && !tx.includes(KEY));
r = await w.fetch(req('/'), {...pol, PUSH_KEY:''}); chk('strona główna: brak klucza', (await r.text()).includes('Klucz powiadomień (PUSH_KEY): brak'));
r = await w.fetch(req('/auth/start?return='+encodeURIComponent(env.ALLOWED_ORIGIN+'/MyLife/')+'&nonce=n'), pol); chk('Polar: domyślny zakres tylko treningi i sporty', new URL(r.headers.get('Location')).searchParams.get('scope')==='training_sessions:read sports:read');
console.log('wynik', ok, bad);
