# Instrukcje dla agentów

## Projekt i granice zmian
- NaWczoraj: system spedycyjny w Pythonie 3.10+, Flasku 3 i SQLite (`sqlite3`, Jinja2). Zachowuj podział MVC.
- Przed pracą przeczytaj [README.md](README.md), [docs/architektura-mvc.md](docs/architektura-mvc.md) i [docs/przeplywy.md](docs/przeplywy.md).
- Reguły biznesowe i SQL zmieniaj tylko w `models/` (np. `models/zlecenie.py`, `models/dokument_pod.py`).
- Kontrolery (`controllers/*.py`) tylko odczytują żądanie, wywołują model i robią `flash` + `redirect` / `render_template`.
- Widoki (`templates/`) tylko prezentują dane – bez SQL i bez reguł biznesowych.
- Używaj wyłącznie zapytań parametryzowanych (`?`). Nie składaj SQL z napisów.
- Komunikaty walidacji z dokumentacji PSI (np. „Wybrany przewoźnik nie posiada wolnych pojazdów w danym terminie.”) zachowuj dosłownie; można je tylko uzupełnić.
- Zmiany tras (`url_prefix`, adresy POST), `schema.sql`, `seed.sql` i `requirements.txt` uzgodnij z zespołem przed edycją.
- Używaj lokalnej bazy `nawczoraj.db` i danych z `seed.sql`. Nie commituj pliku bazy ani plików z `static/uploads/pod/`. Nie ujawniaj kluczy ani haseł.
- Commit, push i wdrożenie tylko na wyraźne polecenie.

## Komendy z katalogu głównego aplikacji
- Instalacja: `python -m pip install -r requirements.txt` (w aktywnym `.venv`)
- Reset bazy do danych startowych: usuń `nawczoraj.db` (`rm nawczoraj.db` / PowerShell: `Remove-Item nawczoraj.db`), potem `python -m flask --app app init-db`.
  Uwaga: samo `init-db` na istniejącej bazie NIE cofa zmian (`CREATE TABLE IF NOT EXISTS` + `INSERT OR IGNORE`).
- Start lokalny: `python -m flask --app app run` → http://127.0.0.1:5000
- Testy: `python -m unittest discover -s tests -v`
- Tylko reguła F02: `python -m unittest tests.test_f02_regula -v`
- Przegląd zmian: `git status --short` i `git diff HEAD`

## Sposób pracy
- Najpierw opisz plan i listę plików. Poczekaj na akceptację przed edycją.
- Jeśli kod różni się od opisu w `docs/`, wskaż rozbieżność przed zmianą.
- Po zmianie zaktualizuj `docs/architektura-mvc.md` i opis przepływu w `docs/przeplywy.md`.
- Po zmianie wypisz zmienione pliki, uruchomione komendy i wyniki testów.
- Oznacz testy, których nie udało się uruchomić, i podaj powód.
