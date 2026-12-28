import tempfile
import unittest
from pathlib import Path

from fisa_lucrari.core import add, listing, move


class Tests(unittest.TestCase):
    def test_add_and_move(self):
        with tempfile.TemporaryDirectory() as folder:
            db = str(Path(folder) / "jobs.sqlite")
            job_id = add(db, "Popescu", "0700", "Apel", "cere CI")
            move(db, job_id, "Dosar")
            rows = listing(db)
            self.assertEqual(rows[0]["stage"], "Dosar")
            self.assertEqual(rows[0]["name"], "Popescu")


if __name__ == "__main__":
    unittest.main()
