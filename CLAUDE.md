# MyLife – zasady pracy dla modelu

Aplikacja osobista (PWA, Android): planer, dieta, finanse, trening, rozliczenia, nawyki, cele.
Właściciel pisze po polsku. Odpowiadaj po polsku; teksty w aplikacji też są po polsku.

## Zanim zaczniesz
1. Pracuj na aktualnym kodzie z `https://github.com/tomaszpohl/MyLife` (gałąź `main`), nie na wcześniejszych kopiach ani paczkach.
2. Uruchom `py tests/run.py` (Linux: `python3 tests/run.py`), żeby znać stan przed zmianą.
3. Przeczytaj dokumenty projektu dotyczące zmienianego modułu:
   - Moduł ze specyfikacją w `claude/spec/` (Nawyki, `claude/spec/nawyki.md`; Planer dnia, `claude/spec/planer.md`; Rozliczenia, `claude/spec/rozliczenia.md`; Cele, `claude/spec/cele.md`; Finanse, `claude/spec/finanse.md`; Trening, `claude/spec/trening.md`; Dieta, `claude/spec/dieta.md`; Platforma – ekran główny, „Dziś”, Podsumowanie, wyszukiwarka, skróty, nawigacja, powiadomienia, Ustawienia i kopia danych, `claude/spec/platforma.md`): przeczytaj specyfikację. Pierwszeństwo: decyzja właściciela > specyfikacja > kod.
   - Zakres bieżącej pracy i pełny opis decyzji: `claude/backlog.md` („Poprawki zdecydowane”); punkt 9 specyfikacji modułu ma tylko jednoliniowe odsyłacze. Numeracja pozycji jest osobna dla każdego modułu; numerów nie używa się ponownie.
   - Gdy chcesz zaproponować inne rozwiązanie: `claude/decyzje.md` (odrzucone warianty) i „Znane ograniczenia” w `claude/backlog.md`.
   - Dawne `design.md` i `dev.md` są archiwum poza projektem i repozytorium; nie są potrzebne do pracy. Historia techniczna od v61: `claude/dev-od-v61.md`.

## Jak pracować
- Gdy potrzebna jest decyzja, zapytaj (ponumerowane warianty i rekomendacja). Nie rozstrzygaj sam i nie zmieniaj nic poza zleconym zakresem.
- Przy większej zmianie najpierw pytania i plan, potem czekaj na akceptację.
- Zmiana wyglądu: najpierw makieta, potem wdrożenie.
- Jedna rozmowa to jedna wersja. Może obejmować kilka pozycji z backlogu.
- Mów wprost, czego nie sprawdziłeś (np. telefonu, aparatu, prawdziwych kont).
- Komendy dla właściciela podawaj w rozmowie jako bloki do wklejenia w PowerShell, bez plików `.ps1`.

## Skille

Używaj, jeśli są dostępne w tej sesji. Zasady tego pliku są ważniejsze niż instrukcja skilla. Wynik zapisz w dokumentach projektu, w ich układzie; nowym plikiem może być tylko test. Bez zgody właściciela skill niczego nie instaluje, nie zmienia konfiguracji, nie wychodzi poza zlecony zakres i nie wysyła danych do zewnętrznych usług.

- `engineering:debug`: błąd bez oczywistej przyczyny. Przyczynę wpisz do `claude/dev-od-v61.md` i dodaj test.
- `e2e-test-generator:e2e-test-generator`: test ważnej czynności przez interfejs, w Playwright i w układzie `tests/tools/`. Pomiń skrypt mapy i przeczytaj kod. Elementy wskazuj przez istniejące `data-a`.
- `engineering:code-review`: przed paczką, gdy zmieniły się dane, obliczenia, usuwanie albo kilka plików. Błędy w zleconym zakresie popraw, pozostałe zgłoś.
- `engineering:tech-debt`: przegląd kodu co 10–20 wersji, na prośbę właściciela; wnioski do „Porządki w projekcie” w backlogu.

## Technika
- Czysty HTML, CSS i JS, bez kompilacji i bez nowych zależności bez zgody właściciela.
- Dane w `localStorage` na telefonie. Zmiana formatu wymaga migracji starych danych i starych kopii JSON (albo zgodności bez migracji, gdy tak zdecydował właściciel).
- Biblioteki w `lib/` są dołączone lokalnie. Aplikacja ma działać offline. Czcionki też są w repozytorium (`fonts/`); nie ładuj nic z zewnętrznych serwerów.
- Publikacja: GitHub Pages z gałęzi `main`. Adres aplikacji się nie zmienia.

## Mapa plików
| Obszar | Pliki |
| --- | --- |
| Powłoka, planer, router, Ustawienia, kopia | `index.html`, `styles.css`, `app.js`, `settings-ui.js` (Ustawienia i kopia), `core.js`, `sw.js`, `manifest.webmanifest` |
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
| Dokumentacja i testy w chmurze | `README.md` (jedna strona), `INSTALACJA.md` (publikacja, Cloudflare, usługi), `.github/workflows/testy.yml` |
| Czcionki | `fonts/` (od v88: IBM Plex Sans i Space Grotesk, `woff2`, licencje OFL; `@font-face` na początku `styles.css`, pliki w `SHELL` w `sw.js`) |

## Testy
- Wszystkie: `py tests/run.py`. Wybrane: `py tests/run.py 55 60`. Logi: `tests/out/`.
- Wymagane: `playwright`, `pillow`, `reportlab`, `openpyxl`, Chromium, Node.js.
- Testy interfejsu: Playwright, widok 390×844. Układ sprawdzają pliki `layout*.py`.
- Zmiana w CSS lub stylach, która nie ma zmieniać wyglądu: porównaj zrzuty i wyliczone style przed i po skryptem `tests/tools/zrzuty.py` (opis w `claude/spec/platforma.md`, punkt 8). Wyniki zapisuj poza repozytorium; `run.py` tego skryptu nie uruchamia. Starszą wersję z Google Fonts porównuj ze zmienną `ZRZUTY_FONTY=<folder fonts/>`, żeby obie miały te same czcionki.
- Nowa funkcja ma nowy test w `tests/tools/` (`testNN.py`). Ścieżki tylko z `tests/tools/paths.py`.
- `test42.py` jest ręczny i pomijany, gdy brak nagrania z kamery.
- GitHub Actions (`.github/workflows/testy.yml`, od v89): po wypchnięciu na `main` i ręcznie (Actions → Testy → Run workflow, także dla innej gałęzi) uruchamia `python3 tests/run.py` na Ubuntu (Python 3.12, Node.js 22, `playwright` z Chromium, `pillow`, `reportlab`, `openpyxl`) i pokazuje wynik przy commicie; przy błędzie dołącza logi z `tests/out/` na 7 dni. Nie zastępuje testów lokalnych przed publikacją. GitHub Pages publikuje z `main` po wypchnięciu, więc wynik pojawia się dopiero po publikacji. `test42.py` jest tam pomijany jak lokalnie. Czerwony wynik traktuj jak lokalny (timeout lub nakładkę aparatu uruchom jeszcze raz osobno). W workflow nie ma sekretów, a w testach tylko dane zmyślone (repozytorium jest publiczne); nowy krok wymagający dostępu do sieci albo zależności zgłoś właścicielowi.
- Test nie może zależeć od dnia tygodnia ani od dzisiejszej daty (np. „wczoraj” bywa poza paskiem tygodnia w poniedziałek): dzień ustaw jawnie (np. przez `App.S.sel`), a dane buduj względem ustalonej daty.
- Test, który zawiódł przez timeout albo nakładkę aparatu przy uruchomieniu równoległym (zdarzało się np. `test55.py`, `test64_2.py`), uruchom jeszcze raz osobno (`py tests/run.py NN`). Jeśli przejdzie, odnotuj to we wpisie o wersji; jeśli nie, to błąd.
- Czerwony test oznacza błąd do wyjaśnienia. Nie usuwaj i nie osłabiaj sprawdzeń, żeby przeszedł; przy zmianie decyzji zmieniaj w teście tylko kliknięcie, nie sprawdzenia.

## Nowa wersja
1. Podbij `VERSION` w `sw.js` (`mylife-vN`) i `APP_VERSION` w `app.js`.
2. Nowy plik aplikacji dodaj do `index.html` i do listy plików offline w `sw.js`.
3. Dopisz krótki wpis (do 15 linii plus lista testów: zakres, decyzje, testy, niesprawdzone; format w `claude/wydawanie.md`) na górze `claude/dev-od-v61.md`. Szczegóły techniczne daj do commita, nie do wpisu. Nie dopisuj „Historii zmian” w `README.md`. Zaktualizuj specyfikację w `claude/spec/`, jeśli zmieniło się opisane w niej zachowanie (także przez zmianę w innym module): nagłówek „Stan: vNN”; opis decyzji przenieś z backlogu do opisu stanu i usuń odsyłacz z punktu 9 („Brak otwartych decyzji.”). W `claude/backlog.md` pozycja przechodzi wtedy z „Poprawek zdecydowanych” do „Do sprawdzenia na telefonie” (numer, wersja, punkty) i znika dopiero, gdy właściciel napisze „testy OK”.
4. Uruchom wszystkie testy.
5. Dostarcz tylko pełną paczkę `mylife-pwa-vN.zip`: aplikacja razem z `tests/` (bez `tests/out/`), `.github/` i `.gitignore`. Paczki nie wgrywa się przez stronę GitHub.
6. Wypisz pliki usunięte w tej wersji (kopiowanie paczki ich nie usuwa) albo napisz, że nic nie usunięto.
7. Napisz, czy zmienił się `worker.js` (wymaga osobnego wdrożenia w Cloudflare).
8. Na końcu odpowiedzi z paczką przypomnij właścicielowi o testach przed publikacją i podaj komendy PowerShell z `claude/wydawanie.md` z wpisanym numerem wersji (komend nie kopiuj do `CLAUDE.md`). Przy każdej wersji dodaj krótką listę „sprawdź na telefonie” (miejsce wejścia i oczekiwany wynik); właściciel przechodzi ją po publikacji. Gdy wersja zmienia natywne kontrolki (zegar, kalendarz, klawiatura, przeciąganie palcem, przewijanie), zaznacz punkty, które właściciel sprawdza też przed publikacją (krok 1a w `claude/wydawanie.md`; platforma testowa: Android).

## Nie rób
- Nie dodawaj do repozytorium zrzutów ekranu, PDF-ów, kopii danych (`mylife-kopia-….json`), eksportów `.xlsx` ani prawdziwych danych. Repozytorium jest publiczne. W testach tylko dane zmyślone.
- Nie umieszczaj w kodzie haseł, tokenów ani kluczy.
- Nie zmieniaj nazw istniejących kluczy `localStorage` (także starego `mylive.v1`): użytkownik straciłby dane.
- Nie zmieniaj adresu aplikacji.
- Nie modyfikuj bibliotek w `lib/`.
- Nie wysyłaj zmian do repozytorium bez wyraźnej prośby.
