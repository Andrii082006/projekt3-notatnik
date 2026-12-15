# Projekt 3 – Inteligentny notatnik lokalny
## Kamień milowy 1 (laboratorium 10)
Autor/ka: [uzupełnij przed oddaniem]

### Cel i wymagania
Lokalny notatnik z trwałym zapisem w SQLite. Etap pierwszy obejmuje model danych, inicjalizację bazy, repozytorium i testy. Python 3.9 lub nowszy; bez dodatkowych bibliotek.

### Uruchomienie
Rozpakuj ZIP, otwórz terminal w katalogu projekt3 i wykonaj:

```bash
python main.py
```

Na Windows można użyć `py` zamiast `python`. Baza `data/notes.db` powstaje automatycznie. Menu konsolowe demonstruje dodawanie, listowanie, odczyt, edycję, usuwanie z potwierdzeniem i wyszukiwanie. Daty są zapisane w UTC.

### Testy
```bash
python -m unittest discover -s tests -v
```
Testy używają osobnych tymczasowych baz, nie modyfikują danych użytkownika.

### Dane demonstracyjne
```bash
python seed.py
```
- Plan nauki: wyszukanie `SQLite` znajduje notatkę po treści.
- Łódź i O'Brien: wyszukanie `łódź` lub `O'Brien` znajduje notatkę bez utraty znaków.
- Lista zakupów: edycja zmienia datę modyfikacji, a usunięcie usuwa rekord.

### Architektura
`models.py` – model Note; `repository.py` – SQL, walidacja i transakcje; `main.py` – menu; `seed.py` – dane przykładowe; `tests/` – testy. Zapytania przekazują dane przez parametry `?`. Kontekst transakcji zatwierdza zmiany lub je wycofuje, a closing zamyka połączenie. Wyszukiwanie używa casefold i instr, aby obsłużyć polskie litery oraz dosłowne znaki specjalne.

### Prywatność i ograniczenia
Dane pozostają lokalnie, brak połączeń sieciowych. Etap 1 nie zawiera GUI, Ollama ani migracji istniejących schematów; są to zadania dalszych etapów. Menu konsolowe przyjmuje treść w jednym wierszu, repozytorium obsługuje również tekst wielowierszowy.

### Źródła i narzędzia
- Instrukcja projektowa Programowanie V, Projekt 3, 5 października 2026, s. 2, 5–7.
- Dokumentacja sqlite3 wskazana w instrukcji: https://docs.python.org/3/library/sqlite3.html
- ChatGPT (OpenAI): wygenerowanie kodu, testów i dokumentacji na podstawie instrukcji. Przed obroną należy samodzielnie przeanalizować kod.

### Dziennik zmian
- Wersja 0.1: model danych, automatyczna inicjalizacja SQLite, CRUD, wyszukiwanie, menu konsolowe, dane demonstracyjne i testy. Dziennik zastępuje na tym etapie historię Git; nie utworzono fikcyjnych commitów.
