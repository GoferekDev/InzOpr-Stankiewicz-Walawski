## F03 - Anulowanie zlecenia przez klienta
- Wejście: Numer zlecenia, Aktualny Stan Zlecenia
- Trasa: `POST /status/<numer>`. Kontroler wywołuje model
- Sukces: model zapisuje; kontroler uaktualnia stan zlecenia.
- Kolizja: brak zapisu; kontroler odsyła formularz z komunikatem.