import sqlite3
from contextlib import contextmanager, closing
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Optional, List
from models import Note


class NoteRepository:
    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    @contextmanager
    def connect(self):
        # Kontekst transakcji zatwierdza zmiany lub wykonuje rollback.
        # closing dodatkowo zamyka połączenie z bazą.
        with closing(sqlite3.connect(self.db_path)) as connection:
            connection.row_factory = sqlite3.Row
            connection.create_function('casefold', 1, str.casefold)
            with connection:
                yield connection

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.execute('''CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL CHECK(length(trim(title)) > 0),
                content TEXT NOT NULL CHECK(length(trim(content)) > 0),
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )''')

    @staticmethod
    def validate(title: str, content: str) -> None:
        if not title.strip() or not content.strip():
            raise ValueError('Tytuł i treść nie mogą być puste.')

    @staticmethod
    def now() -> str:
        return datetime.now(timezone.utc).isoformat(timespec='microseconds')

    def add(self, title: str, content: str) -> int:
        self.validate(title, content)
        timestamp = self.now()
        with self.connect() as connection:
            cursor = connection.execute(
                'INSERT INTO notes(title, content, created_at, updated_at) VALUES (?, ?, ?, ?)',
                (title.strip(), content, timestamp, timestamp))
            return int(cursor.lastrowid)

    def get(self, note_id: int) -> Optional[Note]:
        with self.connect() as connection:
            row = connection.execute('SELECT * FROM notes WHERE id = ?', (note_id,)).fetchone()
            return Note(**dict(row)) if row else None

    def list_all(self) -> List[Note]:
        return self.search('')

    def search(self, phrase: str) -> List[Note]:
        # instr wyszukuje dosłowny fragment, także znaki % i _.
        with self.connect() as connection:
            rows = connection.execute('''SELECT * FROM notes
                WHERE instr(casefold(title), casefold(?)) > 0
                   OR instr(casefold(content), casefold(?)) > 0
                ORDER BY updated_at DESC, id DESC''', (phrase, phrase)).fetchall()
            return [Note(**dict(row)) for row in rows]

    def update(self, note_id: int, title: str, content: str) -> bool:
        self.validate(title, content)
        with self.connect() as connection:
            connection.execute('BEGIN IMMEDIATE')
            row = connection.execute('SELECT updated_at FROM notes WHERE id = ?', (note_id,)).fetchone()
            if row is None:
                return False
            # Data modyfikacji rośnie nawet przy bardzo szybkich zapisach.
            previous = datetime.fromisoformat(row['updated_at'])
            timestamp = max(datetime.now(timezone.utc), previous + timedelta(microseconds=1)).isoformat(timespec='microseconds')
            cursor = connection.execute('UPDATE notes SET title = ?, content = ?, updated_at = ? WHERE id = ?',
                                        (title.strip(), content, timestamp, note_id))
            return cursor.rowcount == 1

    def delete(self, note_id: int) -> bool:
        with self.connect() as connection:
            cursor = connection.execute('DELETE FROM notes WHERE id = ?', (note_id,))
            return cursor.rowcount == 1
