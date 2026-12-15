import sqlite3
import tempfile
import unittest
from pathlib import Path
from repository import NoteRepository


class RepositoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'data' / 'notes.db'
        self.repo = NoteRepository(self.path)

    def test_initialization(self):
        self.assertTrue(self.path.exists())
        self.repo.initialize()
        self.assertEqual(self.repo.list_all(), [])

    def test_create_read(self):
        note_id = self.repo.add('Plan', 'Nauka Pythona')
        note = self.repo.get(note_id)
        self.assertEqual((note.title, note.content), ('Plan', 'Nauka Pythona'))
        self.assertEqual(note.created_at, note.updated_at)

    def test_list(self):
        self.repo.add('A', 'a')
        self.repo.add('B', 'b')
        self.assertEqual(len(self.repo.list_all()), 2)

    def test_update_dates(self):
        note_id = self.repo.add('A', 'a')
        before = self.repo.get(note_id)
        self.assertTrue(self.repo.update(note_id, 'B', 'b'))
        after = self.repo.get(note_id)
        self.assertEqual((after.title, after.content), ('B', 'b'))
        self.assertEqual(before.created_at, after.created_at)
        self.assertGreater(after.updated_at, before.updated_at)

    def test_delete(self):
        note_id = self.repo.add('A', 'a')
        self.assertTrue(self.repo.delete(note_id))
        self.assertIsNone(self.repo.get(note_id))
        self.assertFalse(self.repo.delete(note_id))

    def test_search_polish_and_apostrophe(self):
        note_id = self.repo.add("Łódź O'Brien", 'Zażółć gęślą jaźń')
        self.assertEqual(self.repo.search('łódź')[0].id, note_id)
        self.assertEqual(self.repo.search("O'Brien")[0].id, note_id)
        self.assertEqual(self.repo.search('GĘŚLĄ')[0].id, note_id)

    def test_literal_search_and_sql(self):
        text = "'); DROP TABLE notes; --"
        note_id = self.repo.add('100%_test', text)
        self.assertEqual(self.repo.get(note_id).content, text)
        self.assertEqual(len(self.repo.search('%_')), 1)
        self.assertEqual(self.repo.search("' OR 1=1 --"), [])

    def test_empty_validation(self):
        for title, content in [('', 'x'), ('x', '  '), ('\t', 'x')]:
            with self.assertRaises(ValueError):
                self.repo.add(title, content)
        note_id = self.repo.add('A', 'a')
        with self.assertRaises(ValueError):
            self.repo.update(note_id, '', 'b')
        self.assertEqual(self.repo.get(note_id).content, 'a')

    def test_restart(self):
        note_id = self.repo.add('Trwałość', 'Zapis po restarcie')
        reopened = NoteRepository(self.path)
        self.assertEqual(reopened.get(note_id), self.repo.get(note_id))

    def test_missing(self):
        self.assertIsNone(self.repo.get(999))
        self.assertFalse(self.repo.update(999, 'A', 'B'))
        self.assertFalse(self.repo.delete(999))

    def test_rollback(self):
        with self.assertRaises(sqlite3.IntegrityError):
            with self.repo.connect() as connection:
                connection.execute('INSERT INTO notes(title, content, created_at, updated_at) VALUES (?, ?, ?, ?)', ('A', 'B', 'x', 'x'))
                connection.execute('INSERT INTO notes(title, content, created_at, updated_at) VALUES (?, ?, ?, ?)', ('', 'B', 'x', 'x'))
        self.assertEqual(self.repo.list_all(), [])


if __name__ == '__main__':
    unittest.main()
