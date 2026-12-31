# MyLife – instalacja i konfiguracja

Jedna instrukcja do publikacji aplikacji, instalacji na telefonie i konfiguracji usług zewnętrznych. Opis działania aplikacji i modułów jest w specyfikacjach projektu, nie tutaj.

## 1. Publikacja (GitHub Pages)

1. Repozytorium zawiera aplikację w katalogu głównym (pliki `index.html`, `sw.js` i pozostałe, nie ich folder).
2. Settings → Pages → Source: „Deploy from a branch”, Branch: `main`, folder `/ (root)` → Save.
3. Adres aplikacji: `https://<login>.github.io/<nazwa-repozytorium>/`. Po każdym wypchnięciu na `main` strona aktualizuje się sama.

Adres aplikacji się nie zmienia. Dane na telefonie są do niego przypisane.

## 2. Instalacja na telefonie (Android)

1. Otwórz adres aplikacji w **Chrome**.
2. Menu ⋮ → **Zainstaluj aplikację** (albo „Dodaj do ekranu głównego”).
3. Uruchom MyLife z ikony. Od tej chwili działa bez internetu.

Przed zmianą telefonu lub czyszczeniem danych Chrome zapisz kopię do pliku: Ustawienia → karta „Kopia danych”. Kopia nie obejmuje ustawień powiadomień, klucza powiadomień ani połączeń z Kalendarzem Google, Polar i Open Food Facts; po zmianie telefonu łączy się je od nowa.

## 3. Aktualizacja i sprawdzenie wersji

Aplikacja sama pobiera nową wersję po wypchnięciu na `main` i przeładowuje się. GitHub Pages może przez kilka minut podawać poprzednią wersję. Numer wersji telefonu: Ustawienia → karta „Przechowywanie danych” → wiersz „Wersja aplikacji”.

## 4. Test na komputerze

W katalogu repozytorium uruchom `python -m http.server 8000` i otwórz `http://localhost:8000` (w Chrome: narzędzia deweloperskie → widok telefonu). Testy automatyczne: `CLAUDE.md`, sekcja „Testy”.

## 5. Pośrednik w Cloudflare (`worker.js`)

Jeden Worker obsługuje Polar Flow, powiadomienia i Open Food Facts. Pełna lista adresów i zmiennych jest w komentarzu na początku `worker.js`. Konfiguracja (jednorazowo):

1. Workers & Pages → utwórz Workera i wklej kod z `worker.js`. Nazwij go np. `mylife-api`, bez nazw innych firm, bo nazwa jest częścią adresu.
2. Settings → Variables and Secrets:
   - `ALLOWED_ORIGIN` – adres aplikacji bez ścieżki, np. `https://<login>.github.io` (tekst),
   - `POLAR_CLIENT_ID` i `POLAR_CLIENT_SECRET` – z `admin.polaraccesslink.com` (sekret tylko dla drugiej zmiennej); potrzebne tylko do Polar Flow,
   - `OFF_CONTACT` – Twój kontaktowy e-mail (tekst, opcjonalnie); Worker podaje go Open Food Facts w nagłówku `User-Agent`. Adres wpisujesz tylko w Cloudflare, nigdy w kodzie,
   - `PUSH_KEY` – własny klucz do powiadomień (**sekret**; co najmniej 16 znaków, bez spacji i polskich liter), np. długi losowy tekst z menedżera haseł; ten sam tekst wpisujesz potem w aplikacji (punkt 8). Bez tej zmiennej Worker nie przyjmuje godzin powiadomień. Klucza nie wpisuj w kodzie ani w repozytorium.
3. Powiadomienia: Workers & Pages → KV → *Create namespace* (np. `mylife-push`). Worker → Settings → Bindings → *Add* → KV namespace, nazwa zmiennej **`PUSH`**. Worker → Settings → Triggers → Cron Triggers → *Add* → `* * * * *` (co minutę).
4. Sprawdzenie: adres Workera w przeglądarce pokazuje „Powiadomienia (KV „PUSH”): gotowe” i „Klucz powiadomień (PUSH_KEY): ustawiony” (ten opis pojawia się, gdy są też zmienne Polar). Klucze powiadomień (VAPID) Worker tworzy sam przy pierwszym użyciu.

Plan bezpłatny Cloudflare wystarcza. Gdy nowa wersja aplikacji zmienia `worker.js`, wklej jego nowy kod w Cloudflare (zmienne i powiązanie KV zostają).

## 6. Kalendarz Google

1. W Google Cloud Console utwórz projekt, włącz Google Calendar API, skonfiguruj ekran zgody (Zewnętrzni, tryb „Testowanie”, dodaj siebie jako użytkownika testowego) i utwórz klienta OAuth „Aplikacja internetowa”:
   - autoryzowane źródło JavaScript = początek adresu aplikacji (np. `https://<login>.github.io`, bez ścieżki i ukośnika),
   - autoryzowany identyfikator URI przekierowania = pełny adres aplikacji (dokładny adres pokazuje Ustawienia → „Kalendarz Google” → „Adres przekierowania”).
2. Ustawienia → „Kalendarz Google” → wpisz identyfikator klienta (kończy się na `.apps.googleusercontent.com`) → „Połącz z Kalendarzem Google”.
3. Wybierz datę początku synchronizacji i tryb (wysyłanie zadań, pobieranie wydarzeń albo oba) → „Połącz i synchronizuj”. Po zalogowaniu aplikacja wraca do Ustawień. W trybie testowym Google pokaże ostrzeżenie „Google nie zweryfikował tej aplikacji” – „Kontynuuj”.

Logowanie jest ważne ok. godziny. Po jego wygaśnięciu „Synchronizuj teraz” przechodzi na chwilę do strony logowania Google i wraca.

## 7. Polar Flow

1. Worker z punktu 5 ze zmiennymi `ALLOWED_ORIGIN`, `POLAR_CLIENT_ID` i `POLAR_CLIENT_SECRET`. W kliencie Polar (`admin.polaraccesslink.com`) wpisz adres przekierowania `https://<adres workera>/auth/callback`.
2. Ustawienia → „Polar Flow” → adres Workera (musi zaczynać się od `https://`) i „Synchronizuj od daty (włącznie)” → „Połącz z Polar Flow”.
3. Aplikacja przejdzie do logowania Polar i po zgodzie wróci do Ustawień, pobierając treningi od wybranej daty.

## 8. Powiadomienia

Wymagają Workera z punktu 5 (KV `PUSH`, cron i sekret `PUSH_KEY`) oraz aplikacji zainstalowanej z Chrome. Na telefonie: Ustawienia → „Powiadomienia” → karta „Na tym telefonie” → wpisz klucz (ten sam tekst co `PUSH_KEY`) → „Zapisz klucz i włącz powiadomienia” → zgoda Androida. Adres Workera jest ten sam co w karcie Polar Flow.

Klucz zostaje na telefonie i nie trafia do kopii danych; po zmianie telefonu wpisz go ponownie. Gdy klucza brakuje albo jest zły, aplikacja pokazuje notkę na ekranie głównym i komunikat w Powiadomieniach. Worker przyjmuje tylko adresy usług push Google, Mozilli, Microsoftu i Apple.

### Przejście z wersji 96 lub starszej (powiadomienia już włączone)

Kolejność jest ważna: najpierw aplikacja, potem Worker.

1. Cloudflare → Worker → Settings → Variables and Secrets → *Add* → typ *Secret*, nazwa `PUSH_KEY`, wartość: Twój klucz → zapisz i wdroż (*Deploy*). Zapisz klucz też w menedżerze haseł, bo Cloudflare nie pokaże go ponownie. Dotychczasowy Worker ignoruje tę zmienną.
2. Opublikuj aplikację w wersji 97 i otwórz ją na telefonie. Na ekranie głównym pojawi się notka o kluczu.
3. Notka → „Wpisz klucz” → wklej klucz → „Zapisz i sprawdź”. Dotychczasowy Worker przyjmie godziny, ale klucza jeszcze nie sprawdza.
4. Cloudflare → Worker → *Edit code* → zastąp cały kod nowym `worker.js` → *Deploy*. Zmienne, KV i cron zostają.
5. Na telefonie: Powiadomienia → „Zmień klucz” → zostaw puste pole → „Zapisz i sprawdź”. Komunikat „Włączone na tym telefonie” oznacza, że Worker sprawdził i przyjął klucz.

Godziny wysłane wcześniej działają do 7 dni, więc przerwa między krokami nie wyłącza powiadomień od razu.

Zmiana klucza później: zmień `PUSH_KEY` w Cloudflare i od razu wpisz nowy klucz w aplikacji („Zmień klucz”).

## 9. Open Food Facts

Używa tego samego Workera (adresy `/off/…`); jedyna dodatkowa zmienna to opcjonalna `OFF_CONTACT` (punkt 5). Worker przedstawia się Open Food Facts jako „MyLife/numer wersji (kontakt)”. Po nazwie aplikacja szuka dopiero po dotknięciu „Szukaj” albo klawisza Enter, nie częściej niż co 12 sekund. Włączenie: Ustawienia → „Produkty spoza jadłospisu” → „Szukaj produktów online (Open Food Facts)”.
