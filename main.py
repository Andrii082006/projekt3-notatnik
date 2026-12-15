from pathlib import Path
from repository import NoteRepository


def main():
    repo = NoteRepository(Path(__file__).parent / 'data' / 'notes.db')
    while True:
        print('\n1. Dodaj  2. Lista  3. Odczytaj  4. Edytuj  5. Usuń  6. Szukaj  0. Wyjście')
        try:
            choice = input('Wybór: ').strip()
            if choice == '0':
                break
            if choice == '1':
                print('ID:', repo.add(input('Tytuł: '), input('Treść: ')))
            elif choice in ('2', '6'):
                notes = repo.list_all() if choice == '2' else repo.search(input('Szukaj: '))
                for note in notes:
                    print(f'{note.id}: {note.title} | {note.updated_at}')
                if not notes:
                    print('Brak notatek.')
            elif choice in ('3', '4', '5'):
                note_id = int(input('ID: '))
                note = repo.get(note_id)
                if note is None:
                    print('Nie znaleziono notatki.')
                    continue
                if choice == '3':
                    print(note.title, note.content, 'Utworzono: ' + note.created_at,
                          'Zmieniono: ' + note.updated_at, sep='\n')
                elif choice == '4':
                    print('Zapisano.' if repo.update(note_id, input('Nowy tytuł: '), input('Nowa treść: ')) else 'Brak notatki.')
                elif input('Usunąć notatkę? (t/n): ').strip().lower() == 't':
                    print('Usunięto.' if repo.delete(note_id) else 'Brak notatki.')
            else:
                print('Nieznana opcja.')
        except ValueError as error:
            print('Błąd:', error)
        except (EOFError, KeyboardInterrupt):
            break


if __name__ == '__main__':
    main()
