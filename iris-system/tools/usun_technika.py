import sqlite3
import os
import string
import random
from db import DEFAULT_DB_PATH

def random_string(size=6, chars=string.ascii_uppercase + string.digits):
    return ''.join(random.choice(chars) for _ in range(size))

def usun_technika():
    # Upewniamy się, że baza i tabela 'technik' istnieją
    if not os.path.exists(DEFAULT_DB_PATH):
        raise FileNotFoundError(
            f"Błąd: Plik bazy danych nie istnieje pod ścieżką: {DEFAULT_DB_PATH}. "
            "Uruchom najpierw główną aplikację, aby zainicjować bazę."
        )

    print("!!!UWAGA: Usunięcia konta NIE DA SIĘ COFNĄĆ!!!")
    login_del = input("Wpisz login konta technika które chcesz usunąć: ").strip()
    if not login_del:
        print("Błąd: Login nie może być pusty.")
        return

    login_exists = True
    conn = sqlite3.connect(DEFAULT_DB_PATH)
    try:
        cursor = conn.cursor()
        res = cursor.execute(
            "SELECT login FROM technik WHERE login=?",
            [login_del]
        )
        login_exists = res.fetchone() is not None
    except sqlite3.Error as e:
        login_exists = False
        print(f"Wystąpił błąd bazy danych: {e}")
    finally:
        conn.close()

    if not login_exists:
        print("Błąd: Taki technik nie istnieje.")
        return

    confirm_word = random_string(8)
    print(f"Czy na pewno chesz to zrobić? Potwierdź wpisując następujące hasło: {confirm_word} ")
    if input() != confirm_word:
        print("Błędnie wpisane hasło. Próba anulowana.")
        return
    print("Powtórz hasło jeszcze raz: ")
    if input() != confirm_word:
        print("Błędnie wpisane hasło. Próba anulowana.")
        return

    conn = sqlite3.connect(DEFAULT_DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM technik WHERE login=?",
            [login_del]
        )
        conn.commit()
        print(f"Sukces! Technik '{login_del}' został pomyślnie usunięty z bazy danych.")
    except sqlite3.Error as e:
        print(f"Wystąpił błąd bazy danych: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    usun_technika()