"""Wspólne ścieżki testów. Wszystko liczone względem repozytorium."""
import os
import socket
import time

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(TOOLS))        # folder aplikacji
OUT = os.path.join(ROOT, 'tests', 'out')              # wyniki (ignorowane przez git)
PDF = os.path.join(OUT, 'jadlospis_przykladowy_06.07.2026.pdf')
EAN_Y4M = os.path.join(OUT, 'ean.y4m')                # atrapa aparatu: kod kreskowy
CAM_Y4M = os.path.join(OUT, 'cam.y4m')                # atrapa aparatu: wydruk składu ciała (brak)


def shots(name):
    d = os.path.join(OUT, 'shots' + name) + os.sep
    os.makedirs(d, exist_ok=True)
    return d


def wait_port(srv, port, timeout=10):
    """Czeka, aż lokalny serwer testu (proces srv) przyjmie połączenie."""
    end = time.monotonic() + timeout
    while True:
        if srv.poll() is not None:
            raise RuntimeError(f'Serwer na porcie {port} zakończył pracę (port zajęty?)')
        try:
            socket.create_connection(('localhost', int(port)), timeout=1).close()
            return
        except OSError:
            if time.monotonic() > end:
                srv.kill()
                raise RuntimeError(f'Serwer na porcie {port} nie wystartował w {timeout} s')
            time.sleep(0.05)


async def stab(pg, tab):
    """v91: Ustawienia mają zakładki Ogólne / Dane / Integracje (`gen` / `dat` / `int`). Wybiera zakładkę przed użyciem jej kontrolek."""
    sel = f'[data-a=sttab][data-v={tab}]'
    await pg.wait_for_selector(sel, timeout=5000)
    await pg.click(sel)
    await pg.wait_for_timeout(60)
