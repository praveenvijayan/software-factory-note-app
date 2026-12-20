import os
import subprocess
import sys
import tempfile
import unittest

SRC = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, SRC)

import notes  # noqa: E402
from notes.store import NoteStore  # noqa: E402


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False)
        self.tmp.close()
        self.path = self.tmp.name
        os.unlink(self.path)
        self.env = self._env_with_notes_file(self.path)

    def tearDown(self):
        try:
            os.unlink(self.path)
        except FileNotFoundError:
            pass
        try:
            os.rmdir(self.path)
        except (FileNotFoundError, OSError):
            pass

    def _env_with_notes_file(self, path):
        env = dict(os.environ, PYTHONPATH=os.path.abspath(SRC))
        env["NOTES_FILE"] = path
        return env

    def run_cli(self, args, env=None):
        if env is None:
            env = self.env
        return subprocess.run(
            [sys.executable, "-m", "notes"] + args,
            capture_output=True,
            text=True,
            env=env,
        )

    def test_add_saves_note_and_prints_id(self):
        r = self.run_cli(["add", "Title", "Body text"])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), "Added note 1")

        store = NoteStore(self.path)
        note = store.get(1)
        self.assertEqual(note.title, "Title")
        self.assertEqual(note.body, "Body text")

    def test_add_without_body(self):
        r = self.run_cli(["add", "Title"])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), "Added note 1")

        store = NoteStore(self.path)
        note = store.get(1)
        self.assertEqual(note.body, "")

    def test_list_empty_store(self):
        r = self.run_cli(["list"])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), "No notes.")

    def test_list_notes_in_creation_order(self):
        self.run_cli(["add", "First", "body1"])
        self.run_cli(["add", "Second", "body2"])
        r = self.run_cli(["list"])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "1\tFirst\n2\tSecond\n")

    def test_show_prints_title_blank_line_body(self):
        self.run_cli(["add", "Title", "Body"])
        r = self.run_cli(["show", "1"])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "Title\n\nBody\n")

    def test_delete_removes_note(self):
        self.run_cli(["add", "Title", "Body"])
        r = self.run_cli(["delete", "1"])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), "Deleted note 1")

        store = NoteStore(self.path)
        self.assertEqual(store.list(), [])

    def test_show_missing_id(self):
        r = self.run_cli(["show", "999"])
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stderr.strip(), "Note 999 not found")
        self.assertEqual(r.stdout, "")

    def test_delete_missing_id(self):
        r = self.run_cli(["delete", "999"])
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stderr.strip(), "Note 999 not found")
        self.assertEqual(r.stdout, "")

    def test_non_numeric_id_show(self):
        r = self.run_cli(["show", "abc"])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("abc", r.stderr)
        self.assertEqual(r.stdout, "")

    def test_non_numeric_id_delete(self):
        r = self.run_cli(["delete", "abc"])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("abc", r.stderr)
        self.assertEqual(r.stdout, "")

    def test_missing_title(self):
        r = self.run_cli(["add"])
        self.assertNotEqual(r.returncode, 0)
        self.assertTrue(r.stderr.strip())
        self.assertEqual(r.stdout, "")
        self.assertFalse(os.path.exists(self.path))

    def test_blank_title(self):
        r = self.run_cli(["add", ""])
        self.assertNotEqual(r.returncode, 0)
        self.assertTrue(r.stderr.strip())
        self.assertEqual(r.stdout, "")
        self.assertFalse(os.path.exists(self.path))

    def test_default_store_file_is_home_dot_notes_json(self):
        with tempfile.TemporaryDirectory() as home:
            env = dict(os.environ, PYTHONPATH=os.path.abspath(SRC), HOME=home)
            env.pop("NOTES_FILE", None)
            r = self.run_cli(["add", "T", "B"], env=env)
            self.assertEqual(r.returncode, 0, r.stderr)
            expected_path = os.path.join(home, ".notes.json")
            self.assertTrue(os.path.exists(expected_path))
            store = NoteStore(expected_path)
            self.assertEqual(store.get(1).title, "T")

    def test_cli_notes_visible_through_notestore(self):
        r = self.run_cli(["add", "Title", "Body"])
        self.assertEqual(r.returncode, 0, r.stderr)
        store = NoteStore(self.path)
        self.assertEqual(len(store.list()), 1)
        self.assertEqual(store.get(1).title, "Title")

    def test_error_boundary_corrupt_store(self):
        with open(self.path, "w") as fh:
            fh.write("not valid json")
        r = self.run_cli(["list"])
        self.assertEqual(r.returncode, 1)
        self.assertTrue(r.stderr.startswith("error:"))
        self.assertNotIn("Traceback", r.stderr)

    def test_error_boundary_unreadable_file(self):
        self.run_cli(["add", "Title", "Body"])
        os.chmod(self.path, 0o000)
        try:
            r = self.run_cli(["list"])
            self.assertEqual(r.returncode, 1)
            self.assertTrue(r.stderr.startswith("error:"))
        finally:
            os.chmod(self.path, 0o644)

    def test_error_boundary_notes_file_is_directory(self):
        os.mkdir(self.path)
        try:
            r = self.run_cli(["list"])
            self.assertEqual(r.returncode, 1)
            self.assertTrue(r.stderr.startswith("error:"))
        finally:
            os.rmdir(self.path)

    def test_argparse_usage_error_exit_code_two(self):
        r = self.run_cli(["add"])
        self.assertEqual(r.returncode, 2)

    def test_version_still_works(self):
        r = self.run_cli(["--version"])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), f"notes {notes.__version__}")


if __name__ == "__main__":
    unittest.main()
