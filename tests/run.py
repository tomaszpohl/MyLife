"""Uruchamia wszystkie testy: py tests/run.py  (Windows)  lub  python3 tests/run.py

py tests/run.py            wszystkie
py tests/run.py 55 60      tylko pliki z „55” lub „60” w nazwie

Potrzebne: pip install playwright pillow reportlab openpyxl ; playwright install chromium ; Node.js (testy workera).
"""
import glob, os, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, 'tools')
sys.path.insert(0, TOOLS)
from paths import ROOT, OUT, PDF, EAN_Y4M, CAM_Y4M

ENV = dict(os.environ, PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1')


def prepare():
    missing = []
    for module, name in (('playwright', 'playwright'), ('PIL', 'pillow'), ('reportlab', 'reportlab'), ('openpyxl', 'openpyxl')):
        try:
            __import__(module)
        except ImportError:
            missing.append(name)
    if missing:
        raise SystemExit('Brakuje pakietów. Zainstaluj: py -m pip install ' + ' '.join(missing))
    os.makedirs(OUT, exist_ok=True)
    shutil.copyfile(os.path.join(ROOT, 'worker.js'), os.path.join(OUT, 'worker.mjs'))
    for script in ('mkmenu.py', 'mkean.py'):
        subprocess.run([sys.executable, os.path.join(TOOLS, script)], check=True, env=ENV)


def find_tests():
    files = [os.path.join(HERE, 'wtest.mjs'), os.path.join(TOOLS, 'wtest55.mjs')]
    for pattern in ('test*.py', 'smoke*.py', 'layout*.py'):
        files += glob.glob(os.path.join(TOOLS, pattern))
    files.sort(key=os.path.basename)
    if sys.argv[1:]:
        files = [f for f in files if any(a in os.path.basename(f) for a in sys.argv[1:])]
    return files


def run(path):
    name = os.path.basename(path)
    if name == 'test42.py' and not os.path.exists(CAM_Y4M):
        return name, 'POMINIĘTY', 0, 0, 0, 'brak nagrania z kamery (tests/out/cam.y4m)'
    if path.endswith('.mjs'):
        node = shutil.which('node')
        if not node:
            return name, 'POMINIĘTY', 0, 0, 0, 'brak Node.js'
        cmd = [node, path]
    else:
        cmd = [sys.executable, path]
    start = time.time()
    try:
        r = subprocess.run(cmd, cwd=os.path.dirname(path), env=ENV, capture_output=True, timeout=300)
        text = (r.stdout + r.stderr).decode('utf-8', 'replace')
        code = r.returncode
    except subprocess.TimeoutExpired as e:
        text, code = (e.stdout or b'').decode('utf-8', 'replace') + '\nPRZEKROCZONY CZAS', -1
    with open(os.path.join(OUT, name + '.log'), 'w', encoding='utf-8') as f:
        f.write(text)
    ok = len(re.findall(r'(?m)^ *OK\b', text))
    fails = re.findall(r'(?m)^ *FAIL\b.*$', text)
    # część testów podsumowuje inaczej: „WYNIK [ok, błędy]”, „PROBLEMY [...]”, „problemów: N”
    summary = re.search(r'WYNIK \[\s*(\d+),\s*(\d+)\s*\]', text)
    if summary:
        ok = max(ok, int(summary.group(1)))
        if int(summary.group(2)) and not fails:
            fails = [summary.group(0)]
    fails += re.findall(r'(?m)^PROBLEMY (?!\[\]).*$|^.*problemów: [1-9].*$|^.*błędy JS: \[.+\].*$', text) if name.startswith('layout') else []
    status = 'OK' if code == 0 and not fails else 'BŁĄD'
    note = fails[0].strip() if fails else ((text.strip().splitlines() or [''])[-1] if code else '')
    return name, status, ok, len(fails), int(time.time() - start), note


def coverage():
    """Raport informacyjny: ile akcji data-a z kodu aplikacji występuje w kodzie testów (nie: zostało wykonanych)."""
    def read(path):
        with open(path, encoding='utf-8') as f:
            return f.read()
    tests = ''.join(read(p) for p in glob.glob(os.path.join(TOOLS, '*.py')))
    used = set(re.findall(r'data-a\\?=\\?["\']?([A-Za-z0-9_-]+)', tests))
    total, rows = set(), []
    for path in glob.glob(os.path.join(ROOT, '*.js')):
        # nazwy składane w kodzie (data-a="x${…}") są pomijane
        acts = set(re.findall(r'data-a=\\?["\']?([A-Za-z0-9_-]+)(?![A-Za-z0-9_$-])', read(path)))
        if acts:
            total |= acts
            rows.append((len(acts & used) / len(acts), os.path.basename(path), len(acts & used), len(acts)))
    pct = lambda a, b: f'{int(100 * a / b + 0.5)}%' if b else '—'
    print('\nPokrycie akcji data-a w testach (informacyjnie)')
    print(f'{"Plik":<24}{"W testach":>10}{"Akcji":>7}{"%":>6}')
    for _, name, hit, n in sorted(rows):
        print(f'{name:<24}{hit:>10}{n:>7}{pct(hit, n):>6}')
    print(f'{"Razem (bez powtórzeń)":<24}{len(total & used):>10}{len(total):>7}{pct(len(total & used), len(total)):>6}')


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding='utf-8', errors='replace')
    prepare()
    tests = find_tests()
    if not tests:
        raise SystemExit('Nie ma testów pasujących do: ' + ' '.join(sys.argv[1:]))
    with ThreadPoolExecutor(max_workers=int(os.environ.get('JOBS', '4'))) as pool:
        results = list(pool.map(run, tests))
    print(f'{"Plik":<16}{"Wynik":<11}{"OK":>5}{"FAIL":>6}{"s":>5}  Uwaga')
    for name, status, ok, fail, sec, note in results:
        print(f'{name:<16}{status:<11}{ok:>5}{fail:>6}{sec:>5}  {note[:90]}')
    count = lambda s: sum(1 for r in results if r[1] == s)
    print(f'\nPliki: {count("OK")} OK, {count("BŁĄD")} z błędem, {count("POMINIĘTY")} pominięte. Logi: {OUT}')
    coverage()
    sys.exit(1 if count('BŁĄD') else 0)


if __name__ == '__main__':
    main()
