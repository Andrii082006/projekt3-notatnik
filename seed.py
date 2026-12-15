from pathlib import Path
from repository import NoteRepository


def main():
    repo = NoteRepository(Path(__file__).parent / 'data' / 'notes.db')
    for title, content in [('Plan nauki', 'Powtórzyć SQLite i Python.'),
                           ("Łódź i O'Brien", 'Zażółć gęślą jaźń.'),
                           ('Lista zakupów', 'Chleb, mleko, jabłka.')]:
        if not any(n.title == title and n.content == content for n in repo.list_all()):
            repo.add(title, content)
    print('Dane demonstracyjne gotowe.')


if __name__ == '__main__':
    main()
