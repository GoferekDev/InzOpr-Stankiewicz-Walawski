## F03 - Anulowanie zlecenia przez klienta
- Wejście: Numer zlecenia, Aktualny Stan Zlecenia
- Trasa: `POST /status/<numer>`. Kontroler wywołuje model
- Sukces: model zapisuje; kontroler uaktualnia stan zlecenia.
- Kolizja: brak zapisu; kontroler odsyła formularz z komunikatem.


1. PLAN

Prompt:

https://github.com/GoferekDev/InzOpr-Stankiewicz-Walawski
Przeczytaj AGENTS.md, architekture MVC i kod funkcji F03. Wskaż, gdzie działa reguła kolizji. Zaproponuj zmianę i wymień pliki. Na razie nie edytuj

Odpowiedź modelu:

1. Gdzie działa reguła kolizji w funkcji F03 (POST /status/<numer>)

Zgodnie z AGENTS.md, docs/architektura-mvc.md oraz docs/przeplywy.md, funkcja F03 (Anulowanie zlecenia przez klienta) realizowana jest w architekturze MVC w trzech warstwach:

    Model – główna reguła kolizji (iris-system/models/zlecenie.py, funkcja anuluj_zlecenie, linie 98–114):

        W linii 99 model pobiera zlecenie przez pobierz_zlecenie_po_numerze(numer).

        W liniach 103–104 znajduje się właściwa reguła kolizji:
        Python

        if zlecenie["status"] != "NEW":
            return False, "Nie można anulować zlecenia. Sprzęt został już dostarczony do serwisu."

        Gdy status jest inny niż NEW, model nie wykonuje UPDATE zlecenie ani INSERT INTO anulowanie i nie zatwierdza transakcji (db.commit()), zwracając (False, komunikat).

        W iris-system/db.py dodatkowym ograniczeniem na poziomie schematu jest zlecenie_id INTEGER UNIQUE w tabeli anulowanie, które blokuje powtórny wpis anulowania dla tego samego zlecenia.

    Kontroler – obsługa kolizji w przepływie HTTP (iris-system/controllers/zlecenia.py, funkcja w04_status, linie 40–52):

        Dla żądania POST /status/<numer> kontroler wywołuje ok, error_msg = anuluj_zlecenie(numer) (linia 47).

        Przy kolizji (ok == False) kontroler nie wykonuje przekierowania (PRG), lecz ponownie renderuje w04_status.html z error=error_msg (linia 50).

    Widok – blokada prezentacyjna i wyświetlanie komunikatu (iris-system/templates/w04_status.html, linie 17 oraz 27–35):

        Blok {% if error %} (linia 17) wyświetla komunikat błędu z kontrolera.

        Warunek {% if zlecenie.status == 'NEW' %} (linie 27–35) ukrywa przycisk Anuluj Zamówienie dla statusów DELIVERED i CANCELLED.

2. Zidentyfikowane problemy w obecnej regule kolizji i proponowana zmiana

Obecna implementacja ma trzy konkretne luki przy kolizji:

    Niespójny komunikat dla statusu CANCELLED: warunek zlecenie["status"] != "NEW" zwraca komunikat o dostarczeniu sprzętu do serwisu nawet wtedy, gdy zlecenie było już wcześniej anulowane (CANCELLED).

    Podatność na wyścig (TOCTOU): sprawdzenie statusu w Pythonie (SELECT) i modyfikacja (UPDATE zlecenie SET status = 'CANCELLED' WHERE numer = ?) nie są atomowe w jednym warunku WHERE status = 'NEW'. Przy równoległym przyjęciu sprzętu przez technika (DELIVERED) lub podwójnym POST możliwe jest nadpisanie statusu albo nieobsłużony wyjątek sqlite3.IntegrityError z ograniczenia UNIQUE w tabeli anulowanie.

    Nieaktualny widok po równoległej kolizji: w w04_status() rekord zlecenie jest pobierany przed anuluj_zlecenie(numer) (linia 42), więc przy kolizji spowodowanej równoległą zmianą statusu w bazie widok otrzyma stary status (NEW) i nadal pokaże aktywny przycisk anulowania.

Proponowane rozwiązanie:

    Zmodyfikować anuluj_zlecenie() w modelu tak, aby wykonywało atomową aktualizację warunkową (UPDATE zlecenie SET status = 'CANCELLED' WHERE numer = ? AND status = 'NEW') i sprawdzało cursor.rowcount przed wstawieniem rekordu do anulowanie (z obsługą błędu/rollbackiem przy naruszeniu spójności).

    Rozróżnić komunikaty kolizji zależnie od aktualnego statusu (CANCELLED vs DELIVERED / inny status niż NEW).

    W kontrolerze w04_status() po nieudanym anuluj_zlecenie(numer) ponownie pobrać szczegóły zlecenia (pobierz_szczegoly_zlecenia(numer)), aby widok w04_status.html zawsze odzwierciedlał bieżący stan z bazy danych.

3. Lista plików do zmiany i kluczowe punkty implementacji

(Brak nowych plików — zmiana zamyka się w istniejącej strukturze MVC)

    iris-system/models/zlecenie.py

        W anuluj_zlecenie(numer, powod="Anulowane przez klienta online"):

            Zachować walidację istnienia zlecenia (if not zlecenie).

            Rozróżnić komunikat błędu przed/po próbie aktualizacji: osobny komunikat dla CANCELLED (np. "Zlecenie zostało już wcześniej anulowane.") oraz dla DELIVERED/innego statusu ("Nie można anulować zlecenia. Sprzęt został już dostarczony do serwisu.").

            Wykonać atomowe zapytanie UPDATE zlecenie SET status = 'CANCELLED' WHERE numer = ? AND status = 'NEW'.

            Jeśli cursor.rowcount == 0, wykonać db.rollback(), ponownie odczytać aktualny status zlecenia i zwrócić odpowiedni komunikat kolizji bez zapisu do anulowanie.

            Dopiero gdy cursor.rowcount == 1, wykonać INSERT INTO anulowanie i db.commit().

    iris-system/controllers/zlecenia.py

        W funkcji w04_status(numer) w gałęzi POST, gdy ok jest False:

            Przed wywołaniem render_template("w04_status.html", ...) ponownie pobrać zlecenie = pobierz_szczegoly_zlecenia(numer).

            Jeśli zlecenie w międzyczasie przestało istnieć, obsłużyć brak rekordu przekierowaniem/komunikatem jak dla GET; w przeciwnym razie wyrenderować w04_status.html ze świeżym obiektem zlecenie i error=error_msg.

    iris-system/templates/w04_status.html (opcjonalnie bez zmian strukturalnych)

        Nie wymaga zmian logiki — po odświeżeniu zlecenie w kontrolerze szablon automatycznie ukryje przycisk Anuluj Zamówienie i pokaże poprawny status oraz blok {{ error }}.

Odstępstwa od opisu (docs/architektura-mvc.md / docs/przeplywy.md):

    Rozszerzenie z jednego ogólnego komunikatu błędu na rozróżnienie między DELIVERED a CANCELLED oraz atomizacja warunku AND status = 'NEW' w SQL wykraczają poza uproszczony opis z MVP 1.0, ponieważ eliminują mylący komunikat przy ponownym anulowaniu i zabezpieczają bazę przed stanem wyścigu bez naruszania podziału MVC.

4. Lista testów do przeprowadzenia po wprowadzeniu zmiany

    Poprawne anulowanie zlecenia NEW: POST /status/<numer> dla zlecenia o statusie NEW zmienia status na CANCELLED, dodaje wpis w anulowanie i ukrywa przycisk anulowania.

    Kolizja – zlecenie w statusie DELIVERED: ręczne lub ponowione żądanie POST /status/<numer> po przyjęciu sprzętu przez technika nie zmienia statusu, nie dodaje rekordu do anulowanie i wyświetla komunikat o dostarczeniu sprzętu.

    Kolizja – zlecenie już CANCELLED (np. podwójne wysłanie / dwie karty): drugi POST /status/<numer> nie rzuca IntegrityError, nie zmienia danych w bazie i zwraca komunikat właściwy dla zlecenia już anulowanego.

    Kolizja przy równoległej zmianie stanu (NEW -> DELIVERED między GET a POST): po kliknięciu Anuluj Zamówienie na nieodświeżonej karcie W04 widok odświeża wyświetlany status na DELIVERED, ukrywa przycisk anulowania i pokazuje komunikat kolizji.

    Nieistniejące zlecenie: POST /status/IRIS-0000 zwraca błąd bez modyfikacji bazy danych.

    Trwałość po restarcie serwera: po restarcie aplikacji statusy z testów 1–4 w app.db pozostają spójne i bez duplikatów w anulowanie.


Plan został zatwierdzony.

2. Implementacja
Prompt:
Zatwierdzam. Wprowadź zmiany tylko do plików z planu i uaktualnij architekture MVC. Nie wykonuj jeszcze testów.

Odpowiedz modelu:

Zmiany zostały wprowadzone w lokalnym klonie repozytorium (/tmp/inzopr) wyłącznie do wskazanych plików, bez uruchamiania testów:

    iris-system/models/zlecenie.py

        Dodano funkcję pomocniczą _komunikat_kolizji_anulowania(status), rozróżniającą komunikaty dla statusów CANCELLED, DELIVERED oraz innych statusów różnych od NEW.

        W anuluj_zlecenie() zastąpiono bezwarunkowe UPDATE atomowym zapytaniem UPDATE zlecenie SET status = 'CANCELLED' WHERE numer = ? AND status = 'NEW', sprawdzono cursor.rowcount przed zapisem do anulowanie oraz dodano wycofanie transakcji (db.rollback()) w przypadku kolizji lub sqlite3.IntegrityError.

    iris-system/controllers/zlecenia.py

        W w04_status() dla nieudanego POST ponownie pobierane są aktualne szczegóły zlecenia (pobierz_szczegoly_zlecenia(numer)), dzięki czemu widok w04_status.html otrzymuje bieżący status z bazy i komunikat błędu.

    docs/architektura-mvc.md

        Zaktualizowano opis funkcji F03 o atomową aktualizację warunkową z obsługą kolizji transakcji, rozróżnienie komunikatów błędu oraz odświeżanie danych zlecenia w kontrolerze w04_status().

3. Testy

Prompt:
Na koniec wykonaj testy

Odpowiedź modelu:
Wykonano zestaw 7 automatycznych testów (unittest z użyciem Flask test_client na izolowanej bazie SQLite) — wszystkie zakończyły się wynikiem pozytywnym (7/7 OK):

    Poprawne anulowanie NEW: zmiana statusu na CANCELLED, dodanie 1 rekordu w anulowanie, ukrycie przycisku anulowania w widoku.

    Kolizja dla DELIVERED: brak zmiany statusu i brak zapisu w anulowanie, komunikat o dostarczeniu sprzętu do serwisu.

    Kolizja dla już CANCELLED (ponowny POST): brak błędu IntegrityError i brak duplikatu w anulowanie, komunikat "Zlecenie zostało już wcześniej anulowane.".

    Równoległa zmiana stanu (NEW -> DELIVERED) między GET a POST: widok W04 odświeżył status na DELIVERED, ukrył przycisk anulowania i wyświetlił komunikat kolizji.

    Wyścig TOCTOU w modelu anuluj_zlecenie: atomowy warunek WHERE numer = ? AND status = 'NEW' zablokował nadpisanie statusu DELIVERED i wycofał transakcję bez wpisu do anulowanie.

    Nieistniejące zlecenie (IRIS-0000): zwrócenie komunikatu błędu bez modyfikacji bazy.

    Trwałość po restarcie aplikacji: po ponownym utworzeniu aplikacji na tej samej bazie zachowane zostały statusy CANCELLED i DELIVERED oraz spójna liczba wpisów w anulowanie.


Zweryfikowano poprawność testów.

1. 

Status: Pozytywny
Dane wejsciowe: Zlecenie ze statusem NEW
Wynik Oczekiwany: Zmiana statusu zlecenia na CANCELLED, dodanie rekordu, ukrycie przycisku anulowania.
Wynik Faktyczny: (Taki sam)

2. 

Status: Pozytywny
Dane wejsciowe: Zlecenie ze statusem DELIVERED
Wynik Oczekiwany: Status pozostaje taki sam, brak nowego zapisu w bazie danych, Komunikat
Wynik Faktyczny: (Taki sam)

3.

Status: Pozytywny
Dane wejsciowe: Zlecenie ze statusem CANCELLED
Wynik Oczekiwany: Brak błędów lub duplikatów w bazie danych, komunikat
Wynik Faktyczny: (Taki sam)

4.

Status: Pozytywny
Dane wejsciowe: Zlecenie ze statusem NEW
Wynik Oczekiwany: ukryty przycisk do anulowania, zmieniony tekst, komunikat kolizji
Wynik Faktyczny: (Taki sam)

5. 

Status: Pozytywny
Dane wejsciowe: Zlecenie ze statusem NEW
Wynik Oczekiwany: zablokowanie nadpisania, komunikat
Wynik Faktyczny: (Taki sam)

6. 

Status: Pozytywny
Dane wejsciowe: Zlecenie IRIS-0000
Wynik Oczekiwany: Komunikat błędu, brak aktualizacji bazy danych
Wynik Faktyczny: (Taki sam)

7. 

Status: Pozytywny
Dane wejsciowe: Dowolny niepusty stan bazy danych
Wynik Oczekiwany: Zachowany stan bazy danych.
Wynik Faktyczny: (Taki sam)