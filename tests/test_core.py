import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from fisa_lucrari.cli import main
from fisa_lucrari.core import InputError, add, drop, init, listing, move


class Tests(unittest.TestCase):
    def test_add_and_move(self):
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "jobs.json")
            job_id = add(path, "Popescu", "0700", "Apel", "cere CI")
            move(path, job_id, "Dosar")
            rows = listing(path)
            self.assertEqual(rows[0]["stage"], "Dosar")
            self.assertEqual(rows[0]["name"], "Popescu")
            doc = json.loads(Path(path).read_text(encoding="utf-8"))
            self.assertEqual(doc["version"], 1)
            self.assertEqual(doc["jobs"][0]["id"], job_id)
            self.assertIn("T", doc["jobs"][0]["updated_at"])
            names = sorted(item.name for item in Path(folder).iterdir())
            self.assertEqual(names, ["jobs.json"])

    def test_init_drop_and_missing_id(self):
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "jobs.json")
            self.assertFalse(Path(path).exists())
            self.assertTrue(init(path))
            self.assertFalse(init(path))
            first = add(path, "Popescu", "0700", "Apel", "")
            second = add(path, "Popescu", "0701", "Teren", "nota")
            self.assertEqual(second, first + 1)
            drop(path, first)
            with self.assertRaises(InputError):
                move(path, first, "Dosar")
            with self.assertRaises(InputError):
                drop(path, first)
            self.assertEqual(listing(path)[0]["id"], second)
            self.assertEqual(listing(path)[0]["stage"], "Teren")
            third = add(path, "Popescu", "0702", "Dosar", "")
            self.assertEqual(third, second + 1)

    def test_unknown_stage(self):
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "jobs.json")
            with self.assertRaises(InputError):
                add(path, "Popescu", "0700", "Gresit", "")
            self.assertFalse(Path(path).exists())

    def test_cli_file_flag_and_bad_input(self):
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "jobs.json")
            out = io.StringIO()
            err = io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = main(
                    [
                        "add",
                        "--file",
                        path,
                        "--name",
                        "Popescu",
                        "--phone",
                        "07xx",
                        "--stage",
                        "Apel",
                        "--note",
                        "cere CI",
                    ]
                )
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out.getvalue()), {"id": 1})
            self.assertEqual(err.getvalue(), "")

            out = io.StringIO()
            err = io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = main(["move", "--file", path, "--id", "1", "--stage", "NuExista"])
            self.assertEqual(code, 2)
            self.assertEqual(out.getvalue(), "")
            self.assertNotIn("Traceback", err.getvalue())
            self.assertIn("error", json.loads(err.getvalue()))

            out = io.StringIO()
            err = io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = main(["drop", "--file", path, "--id", "9"])
            self.assertEqual(code, 2)
            self.assertIn("error", json.loads(err.getvalue()))
            self.assertEqual(len(listing(path)), 1)

            out = io.StringIO()
            with redirect_stdout(out):
                code = main(["list", "--file", path])
            self.assertEqual(code, 0)
            rows = json.loads(out.getvalue())
            self.assertEqual(rows[0]["name"], "Popescu")
            self.assertEqual(rows[0]["stage"], "Apel")

    def test_jobs_file_env(self):
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "alt.json")
            previous = os.environ.get("JOBS_FILE")
            os.environ["JOBS_FILE"] = path
            try:
                out = io.StringIO()
                with redirect_stdout(out):
                    code = main(["init"])
                self.assertEqual(code, 0)
                self.assertTrue(json.loads(out.getvalue())["created"])
                self.assertTrue(Path(path).is_file())
            finally:
                if previous is None:
                    os.environ.pop("JOBS_FILE", None)
                else:
                    os.environ["JOBS_FILE"] = previous


if __name__ == "__main__":
    unittest.main()
