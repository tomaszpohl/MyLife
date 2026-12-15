"""Wspólna atrapa Google dla testów: Kalendarz (API v3, kalendarz „primary”), logowanie (przekierowanie) i unieważnienie tokenu.

Adresy według gcal.js. Zdarzenia są w pamięci (events), żądania w dzienniku (calls). Żadne żądanie do Google nie wychodzi do sieci.
    g = GCalMock(); await g.install(page)
    g.fail = 429            # każde żądanie API kończy się tym kodem (401, 403, 429, 5xx); None = działa
    g.fail_methods = {'POST'}   # błąd tylko dla tych metod; None = wszystkie
    g.offline = True        # brak sieci (żądanie API przerwane)
    g.login = 'ok'          # wynik logowania: 'ok', 'access_denied', 'bad_state'
"""
import json
from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qs, quote, unquote, urlsplit

EVENTS_PATH = '/calendar/v3/calendars/primary/events'
CORS = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': '*'}


class GCalMock:
    def __init__(self, base=datetime(2026, 3, 11, 9, 0, tzinfo=timezone.utc)):
        self.base = base
        self.reset()

    def reset(self):
        self.events, self.gone = {}, set()
        self.calls, self.logins, self.revoked, self.unexpected = [], [], [], []
        self.fail, self.fail_methods, self.offline, self.login = None, None, False, 'ok'
        self._ev = self._tick = self._tok = 0

    def _stamp(self):
        self._tick += 1
        return (self.base + timedelta(seconds=self._tick)).strftime('%Y-%m-%dT%H:%M:%S.000Z')

    def add(self, **event):
        """Wydarzenie utworzone po stronie Google."""
        self._ev += 1
        event.update(id='ev%d' % self._ev, updated=self._stamp())
        self.events[event['id']] = event
        return event

    def count(self, method):
        return sum(1 for c in self.calls if c['method'] == method)

    async def install(self, page):
        await page.route('https://www.googleapis.com/**', self._api)
        await page.route('https://accounts.google.com/**', self._auth)
        await page.route('https://oauth2.googleapis.com/**', self._revoke)

    async def _json(self, route, status, body=None):
        if body is None:
            await route.fulfill(status=status, headers=CORS)
        else:
            await route.fulfill(status=status, content_type='application/json', headers=CORS, body=json.dumps(body))

    async def _api(self, route):
        r = route.request
        url = urlsplit(r.url)
        if not url.path.startswith(EVENTS_PATH):
            self.unexpected.append(r.url)
            return await route.abort()
        method, eid = r.method, unquote(url.path[len(EVENTS_PATH):].strip('/'))
        self.calls.append({'method': method, 'id': eid, 'query': parse_qs(url.query), 'auth': r.headers.get('authorization', '')})
        if self.offline:
            return await route.abort('internetdisconnected')
        if self.fail and (self.fail_methods is None or method in self.fail_methods):
            return await self._json(route, self.fail, {'error': {'code': self.fail, 'message': 'Błąd atrapy %d' % self.fail}})
        missing = {'error': {'code': 404, 'message': 'Not Found'}}
        if method == 'GET' and not eid:
            return await self._json(route, 200, {'items': list(self.events.values())})
        if method == 'GET':
            if eid in self.gone:
                return await self._json(route, 200, {'id': eid, 'status': 'cancelled'})
            return await self._json(route, 200, self.events[eid]) if eid in self.events else await self._json(route, 404, missing)
        if method == 'POST':
            return await self._json(route, 200, self.add(**json.loads(r.post_data)))
        if eid not in self.events:
            return await self._json(route, 404, missing)
        if method == 'PATCH':
            self.events[eid].update(json.loads(r.post_data), updated=self._stamp())
            return await self._json(route, 200, self.events[eid])
        if method == 'DELETE':
            del self.events[eid]
            self.gone.add(eid)
            return await self._json(route, 204)
        self.unexpected.append(method + ' ' + r.url)
        await route.abort()

    async def _auth(self, route):
        q = {k: v[0] for k, v in parse_qs(urlsplit(route.request.url).query).items()}
        self.logins.append(q)
        state = 'inny' if self.login == 'bad_state' else q.get('state', '')
        if self.login == 'access_denied':
            frag = 'error=access_denied&state=' + quote(state)
        else:
            self._tok += 1
            frag = 'access_token=atrapa-%d&token_type=Bearer&expires_in=3600&state=%s' % (self._tok, quote(state))
        target = json.dumps(q.get('redirect_uri', '') + '#' + frag)
        await route.fulfill(status=200, content_type='text/html', body='<!doctype html><script>location.replace(%s)</script>' % target)

    async def _revoke(self, route):
        q = parse_qs(urlsplit(route.request.url).query)
        self.revoked.append(q.get('token', [''])[0])
        await route.fulfill(status=200, body='')
