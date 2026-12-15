# NaWczoraj – System Zarządzania Przesyłkami Ekspresowymi (MVP v1.0 → v1.1)

**Zespół:** Jakub Pryzmont, Szymon Trzpil\
**Przedmiot:** Inżynieria Oprogramowania (prowadzący: Artur Samojluk)

**NaWczoraj** to lekka aplikacja webowa wspierająca obsługę pilnych przesyłek kurierskich i drobnicowych w modelu B2B/B2C. System łączy cztery role operacyjne (**Klient**, **Spedytor**, **Magazynier**, **Przewoźnik**) oraz udostępnia publiczne śledzenie przesyłek po numerze trackingowym bez konieczności logowania.

---

## Zakres funkcjonalny

### Wersja MVP v1.0 (zaimplementowana)

* **F01 – Składanie zlecenia transportowego** (Klient): utworzenie nowego zlecenia z nadaniem unikalnego numeru śledzenia (`NW-RRRR-NNN`) i statusem `NOWE`.
* **F02 – Przydzielanie przewoźnika z kontrolą dostępności** (Spedytor): przypisanie przewoźnika do zlecenia `NOWE` po weryfikacji reguły braku kolizji okien czasowych (decyzja architektoniczna ADR-001).
* **F03 – Potwierdzenie załadunku na rampie** (Magazynier): zmiana statusu zlecenia z `PRZYPISANE` na `WYDANE`.
* **F04 – Realizacja dostawy i rejestracja POD** (Przewoźnik): odbiór ładunku (`W_DRODZE`) oraz zamknięcie dostawy (`DOSTARCZONE`) z zapisem potwierdzenia odbioru (POD).
* **F05 – Publiczne śledzenie przesyłki** (Odbiorca / bez logowania): podgląd aktualnego statusu i historii zdarzeń przesyłki na podstawie numeru trackingowego.
* **F06 – Trwały zapis stanu w lokalnej bazie SQLite**: pełna persystencja zleceń, użytkowników, pojazdów i dokumentów POD po restarcie serwera.

### Plan iteracji v1.1 (specyfikacja wymagań – Lab 06)

* **F07 – Filtrowanie zleceń po statusie na pulpicie spedytora**: szybkie zawężanie listy zleceń na `/spedytor` do wybranego etapu realizacji (`NOWE`, `PRZYPISANE`, `WYDANE`, `W_DRODZE`, `DOSTARCZONE`).
* **F08 – Uwagi operacyjne do zlecenia**: opcjonalne wytyczne logistyczne (0–160 znaków) dodawane przez Klienta i widoczne dla ról operacyjnych.

---

## Dokumentacja projektu (Markdown)

* [Architektura MVC i mapa plików](docs/architektura-mvc.md)
* [Przepływy funkcji i wyniki weryfikacji](docs/przeplywy.md)
* [Decyzja architektoniczna 001 – Reguła dostępności przewoźnika](docs/decyzje/001-regula-dostepnosci-przewoznika.md)
* [Wymagania wersji 1.1 – Karty funkcji F07 i F08 (Lab 06)](docs/wymagania-v1.1.md)
* [Dobór technologii i narzędzi](docs/technologie.md)
* [Prompty MVC i historia iteracji v1.0](docs/prompty-mvc-v1.0.md)
* [Plan i wyniki testów MVP v1.0](docs/testy-v1.0.md)
* [Instrukcje dla agenta kodowania](AGENTS.md)

---

## Uruchomienie aplikacji lokalnie

Wymagany **Python 3.10+** oraz standardowy menedżer pakietów `pip`.

### 1. Utworzenie środowiska wirtualnego i instalacja zależności

**Windows (PowerShell):**

```powershell
cd NaWczoraj-MVP-v1.0
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**macOS / Linux:**

```bash
cd NaWczoraj-MVP-v1.0
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

### 2. Inicjalizacja bazy danych SQLite (`nawczoraj.db`)

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\python.exe -m flask --app app init-db
```

**macOS / Linux:**

```bash
.venv/bin/python -m flask --app app init-db
```

*(Polecenie tworzy schemat z `schema.sql` i ładuje dane demonstracyjne z `seed.sql`.)*

### 3. Uruchomienie serwera deweloperskiego

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\python.exe -m flask --app app run
```

**macOS / Linux:**

```bash
.venv/bin/python -m flask --app app run
```

Aplikacja będzie dostępna pod adresem: `http://127.0.0.1:5000`.

### 4. Uruchomienie testów automatycznych

```bash
python -m pytest -q
```