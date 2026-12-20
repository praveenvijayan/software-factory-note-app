import os
import subprocess
import sys
import unittest

SRC = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, SRC)

import notes  # noqa: E402
from notes.__main__ import main  # noqa: E402


class VersionTest(unittest.TestCase):
    def test_version_is_semver(self):
        parts = notes.__version__.split(".")
        self.assertEqual(len(parts), 3)
        self.assertTrue(all(p.isdigit() for p in parts))

    def test_cli_prints_version(self):
        env = dict(os.environ, PYTHONPATH=os.path.abspath(SRC))
        r = subprocess.run([sys.executable, "-m", "notes", "--version"], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), f"notes {notes.__version__}")

    def test_no_command_prints_help(self):
        self.assertEqual(main([]), 0)


if __name__ == "__main__":
    unittest.main()
