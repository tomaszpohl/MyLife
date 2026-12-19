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

# v88 (Platforma 13): czcionki są w aplikacji – pliki z @font-face istnieją, są w SHELL, brak odwołań do Google i zewnętrznych stylów
css = read('styles.css')
fonts = re.findall(r"@font-face\s*\{[^}]*?url\(([^)]+)\)", css)
fonts = [u.strip('\'"') for u in fonts]
chk('@font-face: jest 12 plików czcionek (6 wariantów × latin i latin-ext)', len(fonts) == 12 and len(set(fonts)) == 12, len(fonts))
chk('@font-face: pliki czcionek istnieją', fonts and all(os.path.isfile(os.path.join(ROOT, u)) for u in fonts), [u for u in fonts if not os.path.isfile(os.path.join(ROOT, u))])
chk('@font-face: pliki czcionek są w SHELL (aplikacja działa offline od pierwszego uruchomienia)', fonts and all(u in shell for u in fonts), [u for u in fonts if u not in shell])
chk('licencje czcionek (OFL) są w repozytorium', all(os.path.isfile(os.path.join(ROOT, 'fonts', n)) for n in ('LICENSE-IBM-Plex-Sans.txt', 'LICENSE-Space-Grotesk.txt')))
chk('index.html i styles.css nie odwołują się do Google Fonts', not re.search(r'fonts\.(googleapis|gstatic)\.com', html + css))
chk('sw.js nie obsługuje już Google Fonts ani pamięci „mylive-fonts” (stara pamięć jest czyszczona)', not re.search(r'fonts\.(googleapis|gstatic)\.com|mylive-fonts', sw))
ext = [u for u in re.findall(r'<link[^>]*href="(https?:[^"]+)"', html)]
chk('index.html nie ładuje zewnętrznych zasobów (link)', not ext, ext)

print('WYNIK', ok)
raise SystemExit(1 if ok[1] else 0)
