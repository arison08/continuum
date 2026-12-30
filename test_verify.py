"""Check the published tables and challenge the recount on modified copies."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import verify


class EvidenceTests(unittest.TestCase):
    def test_recorded_results(self):
        self.assertEqual(verify.recovery(verify.EVIDENCE), (5, 11, 660_335_833))
        self.assertEqual(verify.scores(verify.EVIDENCE), 16)
        self.assertEqual(verify.helper(verify.EVIDENCE), list(range(3, 17)))

    def test_modified_records(self):
        cases = [
            ("recovery", 6, 1, "9", "discontinuous"),
            ("recovery", 7, 2, "shared", "transition"),
            ("recovery", 6, 3, "0", "increase"),
            ("recovery", 6, 3, "746560261", "recovery result"),
            ("scores", 3, 2, "0" * 64, "differs"),
            ("scores", 3, 3, "1" * 64, "differs"),
            ("scores", 3, 1, "short", "invalid digest"),
            ("helper", 3, 2, "A", "altered-helper"),
            ("helper", 16, 0, "15", "step number"),
            ("helper", 15, 1, "?", "invalid token"),
            ("helper", 16, None, None, "16 rows"),
        ]
        for name, row, column, value, error in cases:
            with self.subTest(name=name, row=row, column=column), TemporaryDirectory() as tmp:
                directory = Path(tmp)
                for source in verify.EVIDENCE.glob("*.csv"):
                    (directory / source.name).write_bytes(source.read_bytes())
                target = directory / (name + ".csv")
                with target.open(newline="") as stream:
                    rows = list(csv.reader(stream))
                if column is None:
                    rows.pop(row)
                else:
                    rows[row][column] = value
                with target.open("w", newline="") as stream:
                    csv.writer(stream).writerows(rows)
                with self.assertRaisesRegex(ValueError, error):
                    verify.main(directory)
