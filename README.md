# MyLife

Osobista aplikacja na telefon z Androidem (PWA): planer dnia, dieta, finanse, trening, rozliczenia, nawyki i cele. Działa bez internetu, a dane zostają tylko na telefonie. Czysty HTML, CSS i JavaScript, bez kompilacji.

## Moduły

- **Plan dnia** – zadania z podzadaniami, powtarzaniem i opcjonalną godziną; widoki Dzień, Tydzień i Miesiąc.
- **Dieta** – jadłospisy z PDF od dietetyka, plan posiłków, lista zakupów, dziennik, waga, skład ciała ze zdjęcia wydruku, produkty i skaner kodów.
- **Finanse** – majątek, wydatki z planerem, wynik, poduszka bezpieczeństwa, cele finansowe, inwestycje i emerytura (tylko PLN).
- **Trening** – treningi, plany, postępy, partie mięśniowe i aktywności cykliczne; treningi z Polar Flow.
- **Rozliczenia** – należności, zobowiązania i rozliczenia grupowe.
- **Nawyki** – odhaczanie, serie i statystyki.
- **Cele** – cele z kamieniami milowymi i miernikami z innych modułów.
- **Wspólne** – ekran główny, „Dziś”, Podsumowanie miesiąca, wyszukiwarka funkcji, pasek skrótów, powiadomienia, Ustawienia i kopia danych.

## Instalacja na telefonie

Aplikacja jest publikowana przez GitHub Pages z gałęzi `main`. Na telefonie otwórz jej adres w Chrome, wybierz menu ⋮ → „Zainstaluj aplikację” i uruchom MyLife z ikony. Dane są przypisane do adresu aplikacji, więc go nie zmieniaj; przed zmianą telefonu zapisz kopię danych (Ustawienia → Kopia danych).

Publikacja, aktualizacja, konfiguracja pośrednika w Cloudflare i połączenie usług (Kalendarz Google, Polar Flow, powiadomienia): [INSTALACJA.md](INSTALACJA.md).

## Dane i usługi zewnętrzne

Dane są w pamięci przeglądarki na telefonie (`localStorage`). Poza telefon wychodzi tylko to, co włączysz w Ustawieniach:

| Usługa | Co wychodzi |
| --- | --- |
| Kalendarz Google | zadania z godziną (po połączeniu konta) |
| Polar Flow | odczyt treningów przez pośrednika w Cloudflare; nic nie jest wysyłane do Polar |
| Powiadomienia | godziny przypomnień i adres subskrypcji push, przez pośrednika; treść zostaje na telefonie |
| Open Food Facts | kod lub nazwa szukanego produktu, przez pośrednika (domyślnie wyłączone) |

Biblioteki (`lib/`) i czcionki (`fonts/`) są w repozytorium, a ich licencje leżą obok plików. Aplikacja niczego nie ładuje z zewnętrznych serwerów.

## Testy

```
python3 tests/run.py      # Windows: py tests/run.py
```

Wymagania i zasady testów: [CLAUDE.md](CLAUDE.md), sekcja „Testy”. Po wypchnięciu na `main` testy uruchamia też GitHub Actions (workflow „Testy”), a wynik widać przy commicie.

## Struktura plików

Mapa plików jest w [CLAUDE.md](CLAUDE.md), sekcja „Mapa plików”.

## Dokumentacja

Specyfikacje modułów i platformy (`claude/spec/`), dziennik wersji (`claude/dev-od-v61.md`) i backlog (`claude/backlog.md`) są w dokumentach projektu MyLife w Claude, nie w repozytorium. Zasady pracy nad kodem: [CLAUDE.md](CLAUDE.md).
