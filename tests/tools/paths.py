"""Wspólne ścieżki testów. Wszystko liczone względem repozytorium."""
import os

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
