import getpass
import sqlite3
import os
from werkzeug.security import generate_password_hash
from db import DEFAULT_DB_PATH


def dodaj_technika():
    # Upewniamy się, że baza i tabela 'technik' istnieją
    if not os.path.exists(DEFAULT_DB_PATH):
        raise FileNotFoundError(
            f"Błąd: Plik bazy danych nie istnieje pod ścieżką: {DEFAULT_DB_PATH}. "
            "Uruchom najpierw główną aplikację, aby zainicjować bazę."
        )

    print("=== Dodawanie nowego konta technika ===")
    login = input("Podaj login nowego technika: ").strip()
    if not login:
        print("Błąd: Login nie może być pusty.")
        return

    # getpass ukrywa wpisywane znaki w terminalu dla bezpieczeństwa
    haslo = getpass.getpass("Podaj hasło: ")
    if not haslo:
        print("Błąd: Hasło nie może być puste.")
        return

    haslo_powtorz = getpass.getpass("Powtórz hasło: ")
    if haslo != haslo_powtorz:
        print("Błąd: Podane hasła nie są identyczne.")
        return

    # Haszowanie hasła dokładnie tą samą metodą, której używa aplikacja w db.py i zlecenie.py
    password_hash = generate_password_hash(haslo)

    conn = sqlite3.connect(DEFAULT_DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO technik (login, password_hash) VALUES (?, ?)",
            (login, password_hash),
        )
        conn.commit()
        print(f"Sukces! Technik '{login}' został pomyślnie dodany do bazy danych.")
    except sqlite3.IntegrityError:
        print(f"Błąd: Technik o loginie '{login}' już istnieje w bazie danych.")
    except sqlite3.Error as e:
        print(f"Wystąpił błąd bazy danych: {e}")
    finally:
        conn.close()


if __name__ == "__main__":
    dodaj_technika()