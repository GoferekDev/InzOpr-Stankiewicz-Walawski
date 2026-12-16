# Roadmap Implementacyjny Projektu: Iris

- Wersja dokumentu: 2.0
- Autorzy: Mateusz Walawski, Wiktor Stankiewicz

## Cykl 1 (MVP) – Podstawowy obieg zlecenia (Ukończono)
Etap obejmuje wdrożenie lekkiego szkieletu aplikacji w architekturze MVC (Python 3, Flask, SQLite) obsługującego podstawową ścieżkę klienta oraz autoryzację pracownika.

### Zadanie / Moduł	Zakres prac i komponenty	Kryterium ukończenia
- Inicjalizacja bazy i MVC	Utworzenie schematu SQLite (klient, technik, formularz_zgloszenia, urzadzenie, kategoria_uslugi, zlecenie, anulowanie), wymuszenie PRAGMA foreign_keys = ON w db.py oraz konfiguracja aplikacji w app.py.	Baza danych inicjuje się poprawnie wraz ze słownikiem kategorii usług.
- F01: Zgłoszenie online	Walidacja formularza, generowanie unikalnego numeru IRIS-XXXX, zapis do bazy ze statusem NEW (w02_form.html, w03_success.html).	Klient może wysłać formularz i otrzymuje wygenerowany identyfikator zlecenia.
- F02 & F03: Podgląd i anulowanie	Wyszukiwarka po numerze (w01_index.html), widok szczegółów (w04_status.html) oraz atomowa anulacja (NEW $\rightarrow$ CANCELLED) z obsługą kolizji transakcyjnych.	Klient sprawdza status i może anulować zlecenie wyłącznie przed dostarczeniem sprzętu.
- F04 & F05: Logowanie i przyjęcie sprzętu	Uwierzytelnianie technika oparte o ciasteczko technik_zalogowany (w05_tech.html) oraz prosta zmiana statusu NEW $\rightarrow$ DELIVERED.	Technik loguje się do panelu i może oznaczyć sprzęt jako dostarczony.

## Cykl 2 – Usprawnienie UX Panelu Technika (W trakcie)
Etap koncentruje się na przebudowie widoku w05_tech.html oraz logiki w zlecenie.py, aby wyeliminować ręczną edycję bazy danych przez serwisantów.

- F06 – Zarządzanie zleceniami z poziomu listy (przed F07):
Usunięcie starego formularza ręcznego wpisywania ID do zmiany statusu na DELIVERED (zastąpienie funkcji F04).
    - Wdrożenie rozwijanych wierszy zleceń na liście z pełnymi informacjami o zgłoszeniu oraz   formularzem zmiany statusu.
    - Implementacja blokady cofania statusów (walidacja po stronie frontu i backendu zwracająca komunikat: "Nie można zmienić stanu zlecenia na niższy") oraz ukrycie formularza edycji dla stanów końcowych (CANCELLED, COMPLETED).
- F07 – Wyszukiwarka zleceń w panelu technika:
    - Dodanie paska wyszukiwania nad listą zleceń z ograniczeniem długości wejścia do 16 znaków i komunikatem o przekroczeniu limitu.
    - Implementacja algorytmu czyszczącego zapytanie (ignorowanie spacji, wielkości liter oraz znaków niebędących cyframi lub przedrostkiem IRIS-) i sortującego wyniki według stopnia dopasowania.
- Moduł diagnostyki i kosztorysowania (RepairService):
    - Formularz dodawania diagnozy i kwoty kosztorysu w panelu technika.
    - Powiadomienia e-mail dla klienta z linkiem do akceptacji lub odrzucenia wyceny w widoku statusu zlecenia (odrzucenie automatycznie przełącza zlecenie w stan COMPLETED bez naprawy).

## Cykl 3 – Interfejs v2
Etap opiera się na wprowadzeniu nowego interfejsu aplikacji opartego na dawnym DEMO.

- Przyrównanie wyglądu widoków `w01`, `w02`, `w03` i `w04` do tego z wersji DEMO.
- Przerobienienie widoku `w05` aby był spójny stylistycznie z pozostałymi.

## Cykl 4 - Usprawnienie doświadczenia klienta
W tym etapie zostaną usprawnione funkcje służące klientowi do interakcji z serwisem.

- Panel zlecenia v2
    - Nowy sposób dostępu
    - Rozbudowany interfejs
- Mail z potwierdzeniem złożenia zlecenia
- Możliwość akceptacji zaproponowanego kosztorysu
- Strona "About"

## Cykl 5 - Dodatkowe funkcje panelu technika

- Zmiana hasła konta technika
- Hostowanie panelu w innym miejscu (opcjonalne)