# Przepływy funkcji – System Spedycyjny „NaWczoraj”

## F02 – Planowanie i zlecanie transportu (UC3 / UC13)

- **Kto i gdzie zaczyna:** Spedytor w widoku W02 (`/spedytor/`), w wierszu zlecenia o statusie `Opłacone`.
- **Wejście:** `id_zlecenia` (z adresu formularza) i `id_przewoznika` (lista rozwijana).
- **Trasa:** `POST /spedytor/przydziel/<id_zlecenia>` → `controllers/spedytor.py: przydziel()` → `models/zlecenie.py: przydziel_przewoznika()` → `sprawdz_dostepnosc_przewoznika()`.
- **Reguły modelu:**
  1. zlecenie ma status `Opłacone`;
  2. przewoźnik istnieje;
  3. `ladownosc >= waga_kg`;
  4. przewoźnik nie ma innego zlecenia `W transporcie` z tą samą `data_zaladunku`.
- **Sukces:** model ustawia `id_przewoznika`, `status = 'W transporcie'`, `status_rampy = 'Awizowane do załadunku'` i lokalizację; kontroler pokazuje komunikat sukcesu i przekierowuje na `/spedytor/`.
- **Błąd (brak wolnego pojazdu):** brak zapisu, zlecenie zostaje `Opłacone`; kontroler przekierowuje na `/spedytor/` z komunikatem „Wybrany przewoźnik nie posiada wolnych pojazdów w danym terminie.” + przyczyna (ładowność albo kolizja z numerem zlecenia i sugestią zmiany daty).
- **Brak wyboru przewoźnika:** kontroler odpowiada „Wybierz przewoźnika z listy przed zatwierdzeniem transportu.” (bez wywołania modelu).

### Stan początkowy prób

Każdą próbę zaczynamy od świeżej bazy: zatrzymać serwer, usunąć `nawczoraj.db`, uruchomić `python -m flask --app app init-db`, potem `python -m flask --app app run`.

Z `seed.sql`:
- `ZL/2026/0002` – `Opłacone`, 11 500 kg, załadunek `2026-11-22`, bez przewoźnika;
- `ZL/2026/0003` – `W transporcie`, przewoźnik #4 Trans-Pol (24 000 kg), załadunek `2026-11-18`;
- przewoźnik #5 Szybki-Trans Bus – ładowność 3 500 kg.

### Wyniki prób (10.12.2026)

| Próba | Dane wejściowe i kroki | Wynik oczekiwany | Wynik faktyczny | Status |
| :--- | :--- | :--- | :--- | :--- |
| **P1 – poprawna** | W02, `ZL/2026/0002`, wybrać *Trans-Pol Sp. z o.o.* (#4), kliknąć „Zleć transport (F02)”, potem odświeżyć stronę (F5). | Przydział zapisany, status `W transporcie`, przewoźnik widoczny przy zleceniu także po odświeżeniu. | Komunikat: „Przewoźnik Trans-Pol Sp. z o.o. (Ciągnik + Naczepa 24t) został przypisany do zlecenia ZL/2026/0002.” Po ponownym `GET /spedytor/` zlecenie ma status `W transporcie` i przewoźnika Trans-Pol. | ✅ zgodny |
| **P2 – błędna (ładowność)** | W02, `ZL/2026/0002`, wybrać *Szybki-Trans Bus* (#5, 3 500 kg), kliknąć „Zleć transport (F02)”. | Komunikat o braku wolnych pojazdów z przyczyną, brak zapisu, zlecenie dalej `Opłacone`. | Komunikat: „Wybrany przewoźnik nie posiada wolnych pojazdów w danym terminie. Ładowność pojazdu (3500 kg) jest mniejsza niż waga ładunku (11500 kg).” W `/sledzenie/?nr=ZL/2026/0002` status `Opłacone`. | ✅ zgodny |
| **P3 – błędna (kolizja terminu)** | W01: nowe zapytanie (Palety testowe, 2000 kg, Łódź → Gdynia, data `2026-11-18`) → `ZL/2026/0004`. W02: wycena 1500 zł, „Zaksięguj opłacenie”. Potem przypisać *Trans-Pol* (#4). | Odmowa: pojazd #4 jest zajęty 2026-11-18 przez `ZL/2026/0003`; sugestia zmiany daty; brak zapisu. | Komunikat: „Wybrany przewoźnik nie posiada wolnych pojazdów w danym terminie. Pojazd realizuje zlecenie ZL/2026/0003 w dniu 2026-11-18. Zmień datę załadunku lub wybierz innego przewoźnika.” Zlecenie `ZL/2026/0004` pozostaje `Opłacone`. | ✅ zgodny |

Próby wykonano na kodzie po zmianie z decyzji 001 (klient testowy Flaska na świeżej bazie z `seed.sql`; te same kroki można powtórzyć ręcznie w przeglądarce).

Testy automatyczne: `python -m unittest discover -s tests -v` → **Ran 11 tests … OK** (6 testów z `test_mvp.py` + 5 testów reguły z `test_f02_regula.py`).

> Przed oddaniem: druga osoba z zespołu odtwarza P1–P3 według README i wpisuje tu swoje wyniki / datę.

| Odtworzył(a) | Data | P1 | P2 | P3 | Uwagi |
| :--- | :--- | :--- | :--- | :--- | :--- |
| _(imię)_ | | | | | |

### Praca z agentem kodowania – zachowane polecenie i wynik

**Polecenie (etap planu):**

> Przeczytaj AGENTS.md, docs/architektura-mvc.md i kod funkcji F02 (`controllers/spedytor.py: przydziel`, `models/zlecenie.py: przydziel_przewoznika`). Wskaż, gdzie działa reguła dostępności przewoźnika i czy zgadza się z UC3 (rozszerzenie 2.A z dokumentacji PSI). Zaproponuj zmianę i wymień pliki. Na razie nie edytuj.

**Odpowiedź agenta (skrót):**
- Reguła jest już w modelu (`przydziel_przewoznika()`), kontroler nie zawiera SQL – podział MVC jest zgodny z mapą.
- Rozbieżność z UC3 2.A: ładowność i kolizja dają ten sam komunikat, bez przyczyny i bez sugestii zmiany daty.
- Rozbieżność z README: `flask init-db` na istniejącej bazie nie przywraca danych startowych (`INSERT OR IGNORE`), więc nie nadaje się do resetu przed próbami.
- Propozycja: wydzielić `sprawdz_dostepnosc_przewoznika()` w `models/zlecenie.py`, rozszerzyć komunikat (zachowując tekst z PSI), dodać `tests/test_f02_regula.py`, uaktualnić `docs/architektura-mvc.md`, `docs/przeplywy.md`, README i AGENTS.md. Bez zmian tras, `schema.sql` i szablonów.
- Dodatkowo zaproponowano odfiltrowanie niedostępnych przewoźników z listy w W02.

**Decyzja zespołu:**
- **Przyjęte:** wydzielenie reguły do osobnej funkcji modelu, komunikat z przyczyną i sugestią zmiany daty, nowe testy reguły, poprawka instrukcji resetu bazy w README/AGENTS.md. Uzasadnienie: zgodność z UC3 2.A i możliwość testowania reguły bez widoku (decyzja 001).
- **Zmienione:** komunikat ma zaczynać się dokładnie od tekstu z dokumentacji PSI, żeby nie psuć istniejącego testu i zgodności z opisem widoku W02.
- **Odłożone:** filtrowanie listy przewoźników w W02 – zmienia widok i kontroler, więc wykracza poza „jedną poprawkę”; zapisane jako planowane w mapie MVC.
