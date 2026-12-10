# MyLife – zasady pracy dla modelu

Aplikacja osobista (PWA, Android): planer, dieta, finanse, trening, rozliczenia, nawyki, cele.
Właściciel pisze po polsku. Odpowiadaj po polsku; teksty w aplikacji też są po polsku.

## Zanim zaczniesz
1. Pracuj na aktualnym kodzie z `https://github.com/tomaszpohl/MyLife` (gałąź `main`), nie na wcześniejszych kopiach ani paczkach.
2. Uruchom `py tests/run.py` (Linux: `python3 tests/run.py`), żeby znać stan przed zmianą.
3. Przeczytaj dokumenty projektu dotyczące zmienianego modułu:
   - Moduł ze specyfikacją w `claude/spec/` (Nawyki, `claude/spec/nawyki.md`; Planer dnia, `claude/spec/planer.md`; Rozliczenia, `claude/spec/rozliczenia.md`; Cele, `claude/spec/cele.md`; Finanse, `claude/spec/finanse.md`; Trening, `claude/spec/trening.md`; Dieta, `claude/spec/dieta.md`; Platforma – ekran główny, „Dziś”, Podsumowanie, wyszukiwarka, skróty, nawigacja, powiadomienia, Ustawienia i kopia danych, `claude/spec/platforma.md`): przeczytaj specyfikację. Pierwszeństwo: decyzja właściciela > specyfikacja > kod.
   - Zakres bieżącej pracy: `claude/backlog.md` („Poprawki zdecydowane”) i punkt 9 specyfikacji modułu. Numeracja pozycji jest osobna dla każdego modułu i zaczyna się od 1.
   - Dawne `design.md` i `dev.md` są archiwum poza projektem i repozytorium; nie są potrzebne do pracy. Historia techniczna od v61: `claude/dev-od-v61.md`.

## Jak pracować
- Gdy potrzebna jest decyzja, zapytaj (ponumerowane warianty i rekomendacja). Nie rozstrzygaj sam i nie zmieniaj nic poza zleconym zakresem.
- Przy większej zmianie najpierw pytania i plan, potem czekaj na akceptację.
- Zmiana wyglądu: najpierw makieta, potem wdrożenie.
- Jedna rozmowa to jedna funkcja lub poprawka.
- Mów wprost, czego nie sprawdziłeś (np. telefonu, aparatu, prawdziwych kont).

## Technika
- Czysty HTML, CSS i JS, bez kompilacji i bez nowych zależności bez zgody właściciela.
- Dane w `localStorage` na telefonie. Zmiana formatu wymaga migracji starych danych i starych kopii JSON (albo zgodności bez migracji, gdy tak zdecydował właściciel).
- Biblioteki w `lib/` są dołączone lokalnie. Aplikacja ma działać offline.
- Publikacja: GitHub Pages z gałęzi `main`. Adres aplikacji się nie zmienia.

## Mapa plików
| Obszar | Pliki |
| --- | --- |
| Powłoka, planer, router, Ustawienia, kopia | `index.html`, `styles.css`, `app.js`, `core.js`, `sw.js`, `manifest.webmanifest` |
| Ekrany wspólne | `today-ui.js`, `summary-ui.js`, `search-ui.js`, `shortcuts.js`, `xlsx-export.js` |
| Dieta | `diet-pdf.js`, `diet-core.js`, `diet-ui.js`, `diet-prod.js`, `diet-scan.js` |
| Skład ciała | `body-ui.js`, `body-cam.js`, `body-ocr.js`, `ocr-worker.js` |
| Finanse | `fin-core.js`, `fin-ui.js`, `fin-import.js` (tylko `norm`), `pay-from.js` |
| Trening | `train-core.js`, `train-ui.js`, `train-rec.js`, `train-rec-ui.js`, `train-muscles.js`, `polar.js`, `polar-ui.js`, `polar-sports.js` |
| Rozliczenia | `settle-core.js`, `settle-ui.js` |
| Nawyki | `habits-core.js`, `habits-ui.js` |
| Cele | `goals-core.js`, `goals-ui.js` |
| Usługi zewnętrzne | `gcal.js`, `gcal-ui.js`, `notif.js`, `notif-ui.js` (Polar: wiersz Trening) |
| Pośrednik Cloudflare | `worker.js` |
| Wydanie wersji (PowerShell) | `tools/wydaj.ps1` |

## Testy
- Wszystkie: `py tests/run.py`. Wybrane: `py tests/run.py 55 60`. Logi: `tests/out/`.
- Wymagane: `playwright`, `pillow`, `reportlab`, `openpyxl`, Chromium, Node.js.
- Testy interfejsu: Playwright, widok 390×844. Układ sprawdzają pliki `layout*.py`.
- Nowa funkcja ma nowy test w `tests/tools/` (`testNN.py`). Ścieżki tylko z `tests/tools/paths.py`.
- `test42.py` jest ręczny i pomijany, gdy brak nagrania z kamery.
- Test nie może zależeć od dnia tygodnia ani od dzisiejszej daty (np. „wczoraj” bywa poza paskiem tygodnia w poniedziałek): dzień ustaw jawnie (np. przez `App.S.sel`), a dane buduj względem ustalonej daty.
- Czerwony test oznacza błąd do wyjaśnienia. Nie usuwaj i nie osłabiaj sprawdzeń, żeby przeszedł; przy zmianie decyzji zmieniaj w teście tylko kliknięcie, nie sprawdzenia.

## Nowa wersja
1. Podbij `VERSION` w `sw.js` (`mylife-vN`) i `APP_VERSION` w `app.js`.
2. Nowy plik aplikacji dodaj do `index.html` i do listy plików offline w `sw.js`.
3. Dopisz krótki wpis (ok. 10 linii: zakres, decyzje, testy, niesprawdzone; format w `claude/wydawanie.md`) na górze `claude/dev-od-v61.md`. Szczegóły techniczne daj do commita, nie do wpisu. Nie dopisuj „Historii zmian” w `README.md`. Zaktualizuj specyfikację w `claude/spec/`, jeśli zmieniło się opisane w niej zachowanie (także przez zmianę w innym module): nagłówek „Stan: vNN”, punkt 9 („Brak otwartych decyzji.”).
4. Uruchom wszystkie testy.
5. Dostarcz tylko pełną paczkę `mylife-pwa-vN.zip`: aplikacja razem z `tests/` (bez `tests/out/`) i `.gitignore`. Paczki nie wgrywa się przez stronę GitHub.
6. Wypisz pliki usunięte w tej wersji (kopiowanie paczki ich nie usuwa) albo napisz, że nic nie usunięto.
7. Napisz, czy zmienił się `worker.js` (wymaga osobnego wdrożenia w Cloudflare).
8. Na końcu odpowiedzi z paczką podaj właścicielowi komendę ze skryptu `tools/wydaj.ps1` z wpisanym numerem wersji (sekcja „Komendy właściciela”).

## Komendy właściciela (PowerShell)
Skrypt `tools/wydaj.ps1` rozpakowuje paczkę z folderu Pobrane, sprawdza numer wersji w `sw.js`, kopiuje pliki, uruchamia testy i dopiero po potwierdzeniu robi `git add`, `commit` i `push` (albo, przy błędzie, przywraca ostatnią opublikowaną wersję). Nie wysyłaj zmian do repozytorium za właściciela: commit i push robi on.

Uruchomienie z folderu repozytorium (`C:\Users\Tomek\mylife-porzadki\MyLife-czyste`), z numerem wersji zamiast 77:
```powershell
powershell -ExecutionPolicy Bypass -File .\tools\wydaj.ps1 -V 77
```
Skrypt zatrzymuje się, gdy folder ma niezapisane zmiany, gdy brakuje paczki albo gdy `sw.js` nie zawiera `mylife-vN`. Pliki usunięte w danej wersji trzeba usunąć ręcznie (`git rm <plik>`) i uruchomić testy jeszcze raz. Przed publikacją przejrzyj listę z `git status`: zrzuty, PDF-y, prawdziwe dane albo zmiany w `tests/`, o których nie było mowy, oznaczają zatrzymanie (repozytorium jest publiczne). Nagłówek `README.md` („wersja NN”) poprawia osobny commit po publikacji. Gdy zmieni się sam skrypt, podaj nową wersję pliku w paczce.

## Nie rób
- Nie dodawaj do repozytorium zrzutów ekranu, PDF-ów, kopii danych ani prawdziwych danych. Repozytorium jest publiczne. W testach tylko dane zmyślone.
- Nie umieszczaj w kodzie haseł, tokenów ani kluczy.
- Nie zmieniaj nazw istniejących kluczy `localStorage` (także starego `mylive.v1`): użytkownik straciłby dane.
- Nie zmieniaj adresu aplikacji.
- Nie modyfikuj bibliotek w `lib/`.
- Nie wysyłaj zmian do repozytorium bez wyraźnej prośby.
