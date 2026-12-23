// Test tras /off/* pośrednika (v55) – atrapa Open Food Facts i Cache API
import W from '../out/worker.mjs';
let ok = 0, bad = 0; const chk = (n, c) => { if (c) ok++; else { bad++; console.log('FAIL', n); } };
const store = new Map();
globalThis.caches = { default: { match: async (r) => { const v = store.get(r.url); return v ? new Response(v.body, { status: v.status }) : undefined; }, put: async (r, resp) => { store.set(r.url, { body: await resp.text(), status: resp.status }); } } };
const calls = []; let rate = false;
globalThis.fetch = async (url, o) => {
  calls.push({ url: String(url), ua: o && o.headers && o.headers['User-Agent'] });
  if (rate) return new Response('{}', { status: 429 });
  const u = new URL(url);
  if (u.pathname.startsWith('/api/v2/product/5900000000011')) return Response.json({ status: 1, product: { product_name: 'Baton', product_name_pl: 'Baton zbożowy', brands: 'Sante,X', nutriments: { 'energy-kcal_100g': 395.04, proteins_100g: 5 }, quantity: '24 g', product_quantity: '24' } });
  if (u.pathname.startsWith('/api/v2/product/5900000000080')) return Response.json({ status: 1, product: { product_name: 'Wafelek', nutriments: {}, quantity: '38 g', product_quantity: 38 } });
  if (u.pathname.startsWith('/api/v2/product/5900000000066')) return Response.json({ status: 1, product: { product_name: 'Napój energetyczny', nutriments: { 'energy-kj_100g': 188.3 }, quantity: '250 ml', product_quantity: 250, product_quantity_unit: 'ml' } });
  if (u.pathname.startsWith('/api/v2/product/')) return Response.json({ status: 0, status_verbose: 'product not found' }, { status: 404 });
  if (u.pathname === '/cgi/search.pl') {
    const q = u.searchParams.get('search_terms');
    if (u.hostname.startsWith('pl.') && q === 'czekolada') return Response.json({ count: 1, products: [{ code: '5900000000042', product_name_pl: 'Czekolada mleczna', nutriments: { 'energy-kcal_100g': 535 }, quantity: '100 g', product_quantity: 100 }, { code: '', product_name: 'bez kodu' }] });
    if (u.hostname.startsWith('world.') && q === 'zelki') return Response.json({ count: 1, products: [{ code: '5900000000059', product_name: 'Żelki owocowe', nutriments: { 'energy-kcal_100g': 343 } }] });
    return Response.json({ count: 0, products: [] });
  }
  return new Response('?', { status: 500 });
};
const env = { ALLOWED_ORIGIN: 'https://app.example', POLAR_CLIENT_ID: 'x', POLAR_CLIENT_SECRET: 'y' };
const ctx = { waitUntil: (p) => p };
const get = async (p, e) => { const r = await W.fetch(new Request('https://w.example' + p), e || env, ctx); let j = null; try { j = await r.clone().json(); } catch (x) {} return { r, j }; };

let { r, j } = await get('/off/product/5900000000011');
chk('product 200', r.status === 200);
chk('product fields', j.product.name === 'Baton zbożowy – Sante' && j.product.kcal100 === 395 && j.product.unit === 'g' && j.product.pieceG === 24 && j.product.ean === '5900000000011');
chk('no macros', !('proteins' in j.product) && Object.keys(j.product).join() === 'ean,name,kcal100,unit,pieceG');
chk('cors', r.headers.get('Access-Control-Allow-Origin') === 'https://app.example');
chk('user-agent bez wersji i e-maila (stara aplikacja, brak zmiennej)', calls[0].ua === 'MyLife (aplikacja osobista; https://app.example)');
chk('fields param', calls[0].url.indexOf('fields=') > 0 && calls[0].url.startsWith('https://world.openfoodfacts.org/api/v2/product/'));
const n1 = calls.length; ({ r, j } = await get('/off/product/5900000000011'));
chk('cached', calls.length === n1 && j.product.kcal100 === 395);
({ r, j } = await get('/off/product/5900000000080'));
chk('no kcal -> null', r.status === 200 && j.product.kcal100 === null && j.product.pieceG === 38);
({ r, j } = await get('/off/product/5900000000066'));
chk('kJ -> kcal, ml', j.product.kcal100 === 45 && j.product.unit === 'ml' && j.product.pieceG === 250);
({ r, j } = await get('/off/product/5901234123457'));
chk('not found 404', r.status === 404 && j.error === 'not_found');
({ r, j } = await get('/off/product/12ab'));
chk('bad code', r.status === 404);
({ r, j } = await get('/off/search?q=czekolada'));
chk('search pl', r.status === 200 && j.products.length === 1 && j.products[0].name === 'Czekolada mleczna' && j.products[0].kcal100 === 535);
({ r, j } = await get('/off/search?q=zelki'));
chk('search fallback world', j.products.length === 1 && j.products[0].ean === '5900000000059' && calls.filter((c) => c.url.indexOf('zelki') > 0).length === 2);
({ r, j } = await get('/off/search?q=a'));
chk('short q 400', r.status === 400);
rate = true; ({ r, j } = await get('/off/search?q=nowe'));
chk('rate 429', r.status === 429 && j.error === 'rate');
rate = false;
r = await W.fetch(new Request('https://w.example/off/product/1', { method: 'OPTIONS' }), env, ctx);
chk('options', r.status === 204);
({ r, j } = await get('/off/product/5900000000011', { ALLOWED_ORIGIN: 'https://app.example' }));
chk('works without Polar vars', r.status === 200);
({ r } = await get('/'));
chk('root text', (await r.text()).indexOf('Open Food Facts') > 0);
// v96 (Dieta 2): wersja z ?v=, e-mail ze zmiennej OFF_CONTACT (zmyślony); wersja nie dzieli bufora
{
  rate = false; const env2 = Object.assign({}, env, { OFF_CONTACT: 'kontakt@example.com' });
  store.clear(); let n = calls.length;
  await get('/off/product/5900000000011?v=96', env2);
  chk('user-agent: wersja i e-mail', calls[n].ua === 'MyLife/96 (kontakt@example.com)');
  n = calls.length; await get('/off/product/5900000000011?v=97', env2); chk('inna wersja trafia w bufor', calls.length === n);
  await get('/off/product/5900000000011', env2); chk('brak wersji trafia w ten sam bufor', calls.length === n);
  store.clear(); n = calls.length; await get('/off/search?q=czekolada&v=96', env2); chk('szukanie: wersja w nagłówku, nie w zapytaniu do OFF', calls[n].ua === 'MyLife/96 (kontakt@example.com)' && !new URL(calls[n].url).searchParams.has('v'));
  n = calls.length; await get('/off/search?q=czekolada&v=97', env2); chk('szukanie: bufor mimo innej wersji', calls.length === n);
  for (const bad of ['to nie e-mail', 'a(b)@x.pl', 'ą@x.pl']) { store.clear(); n = calls.length; await get('/off/product/5900000000011?v=96x', Object.assign({}, env, { OFF_CONTACT: bad })); chk('zła zmienna i zła wersja pominięte: ' + bad, calls[n].ua === 'MyLife (aplikacja osobista; https://app.example)'); }
}
console.log('WYNIK', [ok, bad]);
