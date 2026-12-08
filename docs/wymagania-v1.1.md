# Wymagania wersji 1.1
Kolejność: F06 przed F07, bo dodawanie nowej funkcjonalności do starego panelu, aby potem od razu go zmienić nie ma sensu.
## F06 - Zarządzanie zleceniem w Panelu technika
- Potrzeba i źródło: W obecnej wersji technik ma bardzo ograniczone możliwości zarządzania zleceniami i większość musi robić modyfikując rekordy w bazie danych, zlecenia na panelu nie są posortowane i nie da się ich wyszukiwać. Bardzo słabe UX 
- Użytkownik: jako Technik chcę wygodnie zarządzać i przeglądać zlecenia, aby usprawnić sprawowanie usług.
- W zakresie: Usunięcie komponentu zmiany stanu na delivered, ponieważ wpisywanie id ręcznie nie jest dobrym pomysłem. Każde zlecenie na liście powinno się rozwijać i oferować opcje zarządzania takie jak zmiana stanu, informacje dotyczące zlecenia. 
- Poza zakresem: Wysyłanie kosztorysu.
- Powiązanie z architekturą: widok: "w05_tech", model "zlecenie.py", i kontroler "zlecenia.py".
- Zależność od drugiej funkcji: Zależność od funkcji F04, natomiast zostaje ona zastąpiona przez tą.

| Kryterium | Stan początkowy | Działanie | Oczekiwany wynik |
| --- | --- | --- | --- |
| F06-K1 typowy | Lista zawiera zlecenia | Klikam na jedno ze zleceń, uaktualniam jego stan, zatwierdzam zmiane | Rekord zlecenia zmienia swój stan |
| F06-K2 błędny | Na liście znajduje się zlecenie ze stanem "CANCELLED" albo "COMPLETED" | Próbuje zmienić stan zlecenia rekordowi ze stanem "CANCELLED" albo "COMPLETED"  | Formularz do zmiany stanu nie występuje w rekordach ze statusem "CANCELLED" albo "COMPLETED"|
| F06-K3 brzegowy | Lista zawiera przynajmniej jedno zlecenie ze stanem wyższym niż NEW | Próbuje zmienić stan na poprzedni np. z powrotem na "NEW" | Opcje zmiany na poprzednie stany nie są widoczne, dodatkowo przy zatwierdzaniu system sprawdza czy zmieniamy na wyższy stan, jeżeli nie to pojawia się komunikat: "Nie można zmienić stanu zlecenia na niższy" |

Notatka: Przypadek brzegowy może powodować problemy, ponieważ jeżeli technik np. przez przypadek uaktualni stan na wyższy niż powinien to będzie musiał go zmieniać z poziomu bazy danych. W przyszłości przyda się jakieś narzędzie administratorskie które pozwoli korygować tego typu błędy.

## F07 - Wyszukiwanie Zleceń w Panelu Technika
- Potrzeba i źródło: Z czasem w systemie pojawi się wiele różnych zleceń. Coraz ciężej będzie znaleźć technikom to którego potrzebują.
- Użytkownik: Jako technik chcę znaleźć zlecenie przy pomocy paska wyszukiwania, aby szybciej móc wykonać swoją pracę.
- W zakresie: Pasek wyszukiwania na górze listy zleceń. Zlecenia wyświetlane przez listę są sortowane na podstawie tego jak zbliżone są do wyszukiwanej frazy.
- Poza zakresem: Zaawansowane algorytmy wyszukiwania. Dodatkowe sposoby sortowania.
- Powiązanie z architekturą: [ekran, dane lub moduł]Widok w05_tech.html, model zlecenie.py, kontroler zlecenia.py.
- Zależność od drugiej funkcji: Potrzebuje listy zleceń z F06.

| Kryterium | Stan początkowy | Działanie | Oczekiwany wynik |
| --------- | --------------- | --------- | ---------------- |
| F07-K1 typowy | W pasek wyszukiwania jest wpisany numer zlecenia. | Nacikam "wyszukaj". | Na górze listy pojawia się oczekiwane zlecenie. Poniżej są zlecenia o zbliżonym numerze. |
| F07-K2 błędny | W pasek wyszukiwania jest wpisana fraza która nie odpowiada żadnemu istniejącemu zleceniu. | Naciskam "wyszukaj". | Lista zleceń jest pusta i wyświetla komunikat o tym że nie ma takiego zlecenia. |
| F07-K3 brzegowy | Pasek wyszukiwania zawiera znaki nie będące liczbami, lub przedrostkiem "IRIS-". | Naciskam "wyszukaj". | Algorytm przetwarza jedynie cyfry występujące w zapytaniu. |
| F07-K4 brzegowy | Pasek wyszukiwania zawiera nadmiarowe spacje lub małe litery w miejsce dużych i vice-versa. | Naciskam "wyszukaj". | Puste znaki są ignorowane przez zapytanie, tak samo jak wielkość liter. |
| F07-K5 brzegowy | W pasku wyszukiwania znajduje się już maksymalna ilość znaków (przykładowo 16). | Próbuję wpisać kolejny znak. | Znak nie zostaje wpisany. Wyświetla się informacja o maksymalnej długości wyszukiwania. |