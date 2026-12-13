# System Spedycyjny „NaWczoraj”

## Kod i dokumentacja (Lab 05)

Aplikacja znajduje się w katalogu [`NaWczoraj-MVP-v1.0/`](NaWczoraj-MVP-v1.0/README.md) (instrukcja uruchomienia w jej README).

- [Architektura MVC](NaWczoraj-MVP-v1.0/docs/architektura-mvc.md)
- [Przepływ F02 i wyniki prób](NaWczoraj-MVP-v1.0/docs/przeplywy.md)
- [Decyzja 001 – reguła dostępności przewoźnika](NaWczoraj-MVP-v1.0/docs/decyzje/001-regula-dostepnosci-przewoznika.md)
- [Instrukcje dla agentów (AGENTS.md)](NaWczoraj-MVP-v1.0/AGENTS.md)

---

## Opis Projektu
„NaWczoraj” to aplikacja webowa zaprojektowana w celu eliminacji rozproszonej komunikacji oraz usprawnienia procesów w branży spedycyjnej. System cyfryzuje pełną ścieżkę zlecenia transportowego – od pierwszego zapytania ofertowego, przez wycenę i realizację, aż po rozliczenie na podstawie dokumentu POD (*Proof of Delivery*).

---

## Zakres MVP (Wersja V1)

W wersji V1 system skupia się na krytycznym obiegu informacji i obejmuje następujące funkcjonalności:
* **F01 (Panel Klienta):** Składanie zapytań o transport oraz podgląd historii zleceń.
* **F02 (Pulpit Spedytora):** Kalkulacja stawek netto, przypisywanie przewoźników i weryfikacja dokumentów POD.
* **F03 (Panel Przewoźnika):** Podgląd przydzielonych tras oraz wgrywanie pliku potwierdzenia dostawy (POD).
* **F04 (Panel Magazyniera):** Obsługa rampy, ruchu towarów oraz potwierdzanie załadunku.

> *Uwaga: Zaawansowane moduły analityczne oraz automatyczna obsługa reklamacji (szkód transportowych) zostały zaplanowane do wersji V2.*

---

## Architektura Bazy Danych (MVP)

Model relacyjny bazy danych opiera się na 6 kluczowych tabelach:
1. **`Uzytkownicy`** – Tabela bazowa obsługująca konta systemowe.
2. **`Klienci`** – Powiązani relacją 1:N z użytkownikami.
3. **`Spedytory`** – Powiązani relacją 1:N z użytkownikami.
4. **`Przewoznici`** – Powiązani relacją 1:N z użytkownikami.
5. **`Zlecenia`** – Główna tabela procesowa łącząca Klienta, Spedytora i Przewoźnika za pomocą kluczy obcych.
6. **`DokumentyPOD`** – Tabela przechowująca pliki potwierdzeń dostawy w ścisłej relacji 1:1 z tabelą zleceń.

---

## Widoki Interfejsu i Walidacja

| ID Widoku | Nazwa / Rola | Główne Zadanie | Przykładowe Walidacje i Komunikaty Błędów |
| :--- | :--- | :--- | :--- |
| **W01** | Panel Klienta | Nowe zapytanie i podgląd tras | • Brak wagi/miast: *„Wypełnij wszystkie wymagane pola trasa i ładunek.”* |
| **W02** | Pulpit Spedytora | Giełda, wycena i przypisanie | • Brak wolnych pojazdów: *„Wybrany przewoźnik nie posiada wolnych pojazdów w danym terminie.”* |
| **W03** | Panel Przewoźnika | Realizacja tras i upload POD | • Zły format pliku: *„Dopuszczalne formaty plików to JPG, PNG oraz PDF.”* |
| **W04** | Panel Magazyniera | Obsługa rampy | • *Zdefiniowane operacyjnie na poziomie przepływu rampy.* |

---

## Przepływ Procesu (Workflow)

1. **Składanie zapytań (Klient - W01):** Wprowadzenie danych trasy oraz wagi ładunku.
2. **Wycena (Spedytor - W02):** Ustalenie stawki netto i przypisanie wolnego przewoźnika.
3. **Realizacja (Przewoźnik - W03):** Wykonanie transportu i wgranie pliku POD (JPG, PNG, PDF).
4. **Rozliczenie (Spedytor - W02):** Weryfikacja dokumentu POD i zamknięcie zlecenia.

---

## Plan Rozwoju (Wersja V2)
* **UC1:** Automatyczna obsługa protokołów szkód i reklamacji ubezpieczeniowych.
* **UC16 / W05:** Rozbudowany panel analityczno-raportowy dla Właściciela firmy (marże, eksport do PDF/XLS).
