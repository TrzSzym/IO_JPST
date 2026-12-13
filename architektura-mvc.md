# Architektura MVC – System Spedycyjny „NaWczoraj” (v1.0, aktualizacja Lab 05)

## 1. Podział odpowiedzialności w architekturze MVC

Aplikacja została uporządkowana zgodnie z wzorcem **Model–Widok–Kontroler (MVC)**:

* **Model (`models/`, `db.py`, `schema.sql`)** – odpowiada za połączenie z bazą SQLite, egzekwowanie kluczy obcych (`PRAGMA foreign_keys = ON`), wykonywanie zapytań parametryzowanych oraz realizację reguł biznesowych i walidacji (m.in. kompletność trasy i ładunku, dodatnia kwota wyceny, dostępność i ładowność przewoźnika w terminie, weryfikacja rozszerzeń plików POD).
* **Widok (`templates/`, `static/css/style.css`)** – odpowiada wyłącznie za warstwę prezentacji: nawigację między rolami (W01–W04, F03), formularze wejściowe, tabele zleceń, oś postępu realizacji oraz wyświetlanie komunikatów `flash` (sukcesu i błędów). Widoki nie zawierają zapytań SQL ani logiki biznesowej.
* **Kontroler (`controllers/*.py`, `app.py`)** – odbiera żądania HTTP (`GET` i `POST`), pobiera parametry formularzy lub pliki, wywołuje odpowiednie funkcje warstwy Modelu i decyduje o przekierowaniu (`redirect`) lub wyrenderowaniu szablonu (`render_template`).

---

## 2. Mapa plików projektu

| Plik / Katalog | Warstwa MVC | Odpowiedzialność |
| :--- | :--- | :--- |
| `app.py` | Konfiguracja / Kontroler główny | Tworzenie instancji aplikacji Flask (`create_app`), rejestracja Blueprintów, komenda CLI `init-db`. |
| `db.py` | Model (warstwa danych) | Zarządzanie połączeniem `sqlite3` w kontekście żądania, włączanie `PRAGMA foreign_keys = ON`, inicjalizacja bazy. |
| `schema.sql`, `seed.sql` | Model (schemat i dane) | Definicja 6 tabel relacyjnych (`Uzytkownicy`, `Klienci`, `Spedytorzy`, `Przewoznici`, `Zlecenia`, `DokumentyPOD`) oraz dane demonstracyjne. |
| `models/uzytkownik.py` | Model | Pobieranie list klientów, spedytorów i przewoźników na potrzeby widoków i walidacji. |
| `models/zlecenie.py` | Model | Logika funkcji **F01** (`utworz_zapytanie`, `wycen_zlecenie`, `oplac_zlecenie`), **F02** (`przydziel_przewoznika`, `sprawdz_dostepnosc_przewoznika`), **F03** (`znajdz_po_numerze`, `aktualizuj_lokalizacje`) oraz **W04** (`obsluz_rampe`). |
| `models/dokument_pod.py` | Model | Logika funkcji **F04** (`zapisz_dokument_pod` z walidacją rozszerzeń JPG/PNG/PDF oraz `zweryfikuj_i_rozlicz_zlecenie`). |
| `controllers/klient.py` | Kontroler | Obsługa tras `/klient` dla widoku **W01** (składanie zapytania, opłacanie wyceny). |
| `controllers/spedytor.py` | Kontroler | Obsługa tras `/spedytor` dla widoku **W02** (wycena zlecenia, przydział przewoźnika, weryfikacja POD i rozliczenie). |
| `controllers/przewoznik.py` | Kontroler | Obsługa tras `/przewoznik` dla widoku **W03** (aktualizacja lokalizacji, wgrywanie pliku POD). |
| `controllers/magazynier.py` | Kontroler | Obsługa tras `/magazynier` dla widoku **W04** (obsługa przyjęć i wydań towaru na rampie). |
| `controllers/sledzenie.py` | Kontroler | Obsługa tras `/sledzenie` dla funkcji **F03** (wyszukiwanie i podgląd statusu po `nr_zlecenia`). |
| `templates/base.html` | Widok | Szablon bazowy z paskiem przełączania ról i obsługą komunikatów walidacji. |
| `templates/klient/panel.html` | Widok (**W01**) | Formularz nowego zapytania o transport oraz lista zleceń klienta. |
| `templates/spedytor/pulpit.html` | Widok (**W02**) | Pulpit wycen, przypisywania przewoźników oraz rozliczania dokumentów POD. |
| `templates/przewoznik/panel.html` | Widok (**W03**) | Lista przydzielonych tras, aktualizacja lokalizacji i formularz wysyłki pliku POD. |
| `templates/magazynier/rampa.html` | Widok (**W04**) | Panel obsługi ramp magazynowych (przyjęcia i załadunki). |
| `templates/sledzenie/status.html` | Widok (**F03**) | Wyszukiwarka po numerze zlecenia oraz oś postępu realizacji. |
| `tests/test_mvp.py`, `tests/test_f02_regula.py` | Testy | Testy ścieżek HTTP F01–F04 oraz testy jednostkowe reguły modelu F02. |

---

## 3. Moduły funkcji F02 – Planowanie i zlecanie transportu (Lab 05)

- Kontroler: [spedytor.py](../controllers/spedytor.py), funkcja `przydziel()`.
  Odbiera formularz `POST /spedytor/przydziel/<id_zlecenia>` (pole `id_przewoznika`), sprawdza tylko, czy pole jest wypełnione, wywołuje model, zapisuje `flash` i przekierowuje na `/spedytor/`.
- Model: [zlecenie.py](../models/zlecenie.py)
  - `przydziel_przewoznika()` – sprawdza status `Opłacone`, istnienie przewoźnika, wywołuje regułę dostępności i zapisuje przydział (`status = 'W transporcie'`).
  - `sprawdz_dostepnosc_przewoznika()` – reguła F02: ładowność ≥ waga oraz brak innego zlecenia `W transporcie` tego przewoźnika w tym samym `data_zaladunku`. Nic nie zapisuje.
  - Dane: [db.py](../db.py), tabele `Zlecenia` i `Przewoznici` w [schema.sql](../schema.sql), dane startowe w [seed.sql](../seed.sql).
- Widok: [spedytor/pulpit.html](../templates/spedytor/pulpit.html) (lista zleceń, formularz wyboru przewoźnika) oraz [base.html](../templates/base.html) (komunikaty `flash`).
- Testy: [test_f02_regula.py](../tests/test_f02_regula.py) (reguła modelu) i [test_mvp.py](../tests/test_mvp.py) (ścieżka HTTP).

## 4. Zależności

Strzałka oznacza „korzysta z”.

- `app.py` → rejestruje Blueprint `controllers/spedytor.py`
- `controllers/spedytor.py` → wywołuje `models/zlecenie.py`, `models/uzytkownik.py`, `models/dokument_pod.py`; renderuje `templates/spedytor/pulpit.html`
- `models/zlecenie.py` → używa `db.py` (`get_db()`); `przydziel_przewoznika()` → `sprawdz_dostepnosc_przewoznika()`
- `db.py` → plik `nawczoraj.db`, struktura z `schema.sql`, dane z `seed.sql`
- `templates/spedytor/pulpit.html` → rozszerza `templates/base.html`; nie korzysta z modelu ani bazy

```mermaid
flowchart LR
    W[Widok<br/>spedytor/pulpit.html] -- POST /spedytor/przydziel --> K[Kontroler<br/>spedytor.przydziel]
    K -- wywołuje --> M[Model<br/>przydziel_przewoznika]
    M -- używa --> R[Reguła<br/>sprawdz_dostepnosc_przewoznika]
    M -- używa --> D[db.py]
    R -- używa --> D
    D --> B[(SQLite<br/>nawczoraj.db)]
    K -- flash + redirect / renderuje --> W
    W -. planowane .-> R
```

### Działające i planowane elementy F02

| Element | Stan |
| :--- | :--- |
| Przydział przewoźnika do zlecenia `Opłacone`, zmiana statusu na `W transporcie` | działa |
| Reguła ładowności i kolizji terminu w `sprawdz_dostepnosc_przewoznika()` | działa (Lab 05) |
| Komunikat z przyczyną i sugestią zmiany daty (UC3, rozszerzenie 2.A) | działa (Lab 05) |
| Lista w W02 pokazuje tylko dostępnych przewoźników (UC3 krok 2) | planowane |
| Generowanie dokumentów i powiadomienie przewoźnika (UC3 krok 4 / UC13) | planowane |
| Logowanie i uprawnienia ról (obecnie przełącznik ról w pasku) | planowane |

---

## 5. Przepływ żądania na przykładzie funkcji F02 (Planowanie transportu)

1. **Widok (`templates/spedytor/pulpit.html`)**: Spedytor wybiera z listy rozwijanej przewoźnika dla zlecenia o statusie `Opłacone` i wysyła formularz `POST /spedytor/przydziel/<id_zlecenia>`.
2. **Kontroler (`controllers/spedytor.py`)**: Funkcja `przydziel(id_zlecenia)` odczytuje `id_przewoznika` z `request.form` i wywołuje `przydziel_przewoznika(id_zlecenia, id_przewoznika)`.
3. **Model (`models/zlecenie.py`)**: Funkcja pobiera zlecenie oraz przewoźnika z SQLite, sprawdza czy `status == 'Opłacone'`, a następnie wywołuje `sprawdz_dostepnosc_przewoznika()`, która sprawdza ładowność pojazdu (`ladownosc >= waga_kg`) oraz brak kolizji w `data_zaladunku`. W razie niespełnienia warunku zwraca komunikat błędu; przy poprawnych danych aktualizuje rekord w tabeli `Zlecenia` (`status = 'W transporcie'`).
4. **Kontroler → Widok**: Kontroler zapisuje komunikat w `flash(...)` i wykonuje przekierowanie `redirect(url_for("spedytor.pulpit"))`, po czym szablon prezentuje zaktualizowany stan zlecenia.
