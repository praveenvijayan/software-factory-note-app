import dataclasses
import os
import sys
import tempfile
import unittest

SRC = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, SRC)

from notes.store import Note, NoteStore  # noqa: E402


class NoteStoreTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False)
        self.tmp.close()
        self.path = self.tmp.name

    def tearDown(self):
        try:
            os.unlink(self.path)
        except FileNotFoundError:
            pass

    def test_add_returns_one_and_creates_file_on_empty_store(self):
        store = NoteStore(self.path)
        note_id = store.add("Title", "Body")

        self.assertEqual(note_id, 1)
        self.assertTrue(os.path.exists(self.path))

        notes = store.list()
        self.assertEqual(len(notes), 1)
        self.assertEqual(notes[0].id, 1)
        self.assertEqual(notes[0].title, "Title")
        self.assertEqual(notes[0].body, "Body")

    def test_ids_never_reused_after_delete(self):
        store = NoteStore(self.path)
        store.add("one")
        store.add("two")
        store.add("three")
        store.delete(2)
        next_id = store.add("four")

        self.assertEqual(next_id, 4)
        self.assertEqual([note.id for note in store.list()], [1, 3, 4])

    def test_ids_never_reused_after_delete_and_restart(self):
        store = NoteStore(self.path)
        store.add("one")
        store.add("two")
        store.delete(2)
        del store

        store2 = NoteStore(self.path)
        next_id = store2.add("three")

        self.assertEqual(next_id, 3)
        self.assertEqual([note.id for note in store2.list()], [1, 3])

    def test_list_returns_notes_in_creation_order(self):
        store = NoteStore(self.path)
        store.add("A")
        store.add("B")
        store.add("C")

        titles = [note.title for note in store.list()]
        self.assertEqual(titles, ["A", "B", "C"])

    def test_get_returns_note_with_iso_utc_timestamp(self):
        store = NoteStore(self.path)
        note_id = store.add("Title", "Body")
        note = store.get(note_id)

        self.assertIsInstance(note, Note)
        self.assertEqual(note.id, note_id)
        self.assertEqual(note.title, "Title")
        self.assertEqual(note.body, "Body")
        self.assertRegex(
            note.created_at, r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$"
        )

    def test_delete_removes_note(self):
        store = NoteStore(self.path)
        note_id = store.add("Title")
        store.delete(note_id)

        self.assertEqual(store.list(), [])
        with self.assertRaises(KeyError):
            store.get(note_id)

    def test_get_and_delete_raise_key_error_for_missing_id(self):
        store = NoteStore(self.path)
        with self.assertRaises(KeyError):
            store.get(1)

        store.add("Title")
        with self.assertRaises(KeyError):
            store.get(2)
        with self.assertRaises(KeyError):
            store.delete(2)

    def test_add_raises_value_error_for_empty_or_whitespace_title(self):
        missing_path = self.path + ".new-file"
        store = NoteStore(missing_path)

        for bad_title in ["", "   ", "\t\n"]:
            with self.subTest(title=repr(bad_title)):
                with self.assertRaises(ValueError):
                    store.add(bad_title)
                self.assertEqual(store.list(), [])
                self.assertFalse(os.path.exists(missing_path))

    def test_data_survives_restart(self):
        store = NoteStore(self.path)
        first_id = store.add("Title", "Body")
        del store

        store2 = NoteStore(self.path)
        note = store2.get(first_id)
        self.assertEqual(note.title, "Title")
        self.assertEqual(note.body, "Body")
        self.assertEqual([n.id for n in store2.list()], [first_id])

        second_id = store2.add("Another")
        self.assertEqual(second_id, first_id + 1)

    def test_missing_file_is_empty_store(self):
        path = self.path + ".does-not-exist"
        store = NoteStore(path)

        self.assertEqual(store.list(), [])
        self.assertFalse(os.path.exists(path))

    def test_note_is_dataclass_with_fields_in_order(self):
        fields = [f.name for f in dataclasses.fields(Note)]
        self.assertTrue(dataclasses.is_dataclass(Note))
        self.assertEqual(fields, ["id", "title", "body", "created_at"])


if __name__ == "__main__":
    unittest.main()
