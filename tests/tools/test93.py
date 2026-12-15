# v79: spójność service workera (Platforma 11). Bez przeglądarki, nie zależy od daty.
from paths import ROOT
import os, re

ok = [0, 0]
def chk(n, c, x=''): ok[0 if c else 1] += 1; print(('OK  ' if c else 'FAIL'), n, ('→ ' + str(x)) if x != '' else '')
def read(name):
    with open(os.path.join(ROOT, name), encoding='utf-8') as f:
        return f.read()
def local(u): return u[2:] if u.startswith('./') else u

sw, html, app = read('sw.js'), read('index.html'), read('app.js')
block = re.search(r'const SHELL = \[(.*?)\];', sw, re.S)
shell = [local(u) or 'index.html' for u in re.findall(r"'([^']*)'", block.group(1))] if block else []
chk('SHELL odczytany z sw.js', len(shell) > 0, len(shell))

scripts = re.findall(r'<script[^>]*\ssrc="([^"]+)"', html)
styles = [m.group(1) for tag in re.findall(r'<link[^>]*>', html) if 'rel="stylesheet"' in tag
          for m in [re.search(r'href="([^"]+)"', tag)] if m]
for label, found in (('skrypty', scripts), ('style', styles)):
    mine = [local(u) for u in found if not re.match(r'https?:|//', u)]
    missing = [u for u in mine if u not in shell]
    chk(f'{label} z index.html są w SHELL', mine and not missing, missing or len(mine))

gone = [u for u in shell if not os.path.isfile(os.path.join(ROOT, u))]
chk('pliki z SHELL istnieją', shell and not gone, gone)

version = re.search(r"const VERSION = '([^']*)'", sw)
vn = re.fullmatch(r'mylife-v(\d+)', version.group(1)) if version else None
chk('VERSION ma postać mylife-vNN', vn, version.group(1) if version else 'brak')
appv = re.search(r"const APP_VERSION = 'v(\d+)\b[^']*'", app)
chk('APP_VERSION zgadza się z VERSION', vn and appv and vn.group(1) == appv.group(1),
    (vn.group(1) if vn else '?', appv.group(1) if appv else '?'))

print('WYNIK', ok)
raise SystemExit(1 if ok[1] else 0)
