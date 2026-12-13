# 001 – Miejsce reguły dostępności przewoźnika (F02)

- **Status:** przyjęta (Lab 05)
- **Kontekst:** w F02 (UC3 / UC13) spedytor przypisuje przewoźnika do zlecenia `Opłacone`. Przewoźnik nie może dostać ładunku cięższego niż ładowność pojazdu ani drugiego transportu w tym samym dniu załadunku. Według UC3 (rozszerzenie 2.A) system ma wtedy wyświetlić ostrzeżenie o braku wolnych pojazdów i zasugerować zmianę daty. W v1.0 oba warunki były sklejone w jednym `if` wewnątrz `przydziel_przewoznika()` i dawały ten sam komunikat, bez podania przyczyny i bez sugestii zmiany daty.
- **Opcje:**
  1. Sprawdzać dostępność w kontrolerze `controllers/spedytor.py` przed wywołaniem modelu.
  2. Zostawić regułę wewnątrz `przydziel_przewoznika()` (stan v1.0).
  3. Wydzielić regułę do osobnej funkcji modelu `sprawdz_dostepnosc_przewoznika(db, zlecenie, przewoznik)`, którą wywołuje `przydziel_przewoznika()`.
- **Decyzja:** opcja 3. Reguła zostaje w modelu (`models/zlecenie.py`), obok funkcji zapisu, ale jako osobna funkcja, która niczego nie zapisuje i zwraca `(True, None)` albo `(False, komunikat)`. Komunikat zaczyna się od tekstu z dokumentacji PSI („Wybrany przewoźnik nie posiada wolnych pojazdów w danym terminie.”) i dopisuje przyczynę; przy kolizji dodaje sugestię zmiany daty z UC3 2.A.
- **Dlaczego nie opcja 1:** kontroler musiałby wykonywać SQL, co łamie zasadę z AGENTS.md i rozbiłoby regułę na dwie warstwy (status zlecenia sprawdza model).
- **Skutek:**
  - regułę testujemy bez kontrolera i widoku: `tests/test_f02_regula.py` (5 testów);
  - trasa `POST /spedytor/przydziel/<id_zlecenia>`, `schema.sql` i widok `spedytor/pulpit.html` bez zmian;
  - tę samą funkcję można w przyszłości użyć w widoku W02 do odfiltrowania niedostępnych przewoźników z listy (UC3 krok 2) – zapisane jako planowane w mapie MVC.
