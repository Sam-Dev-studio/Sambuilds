import argparse
import io
import unittest

import tally


class TallyTests(unittest.TestCase):
    def setUp(self):
        self.db = tally.connect(":memory:")
        self.addCleanup(self.db.close)

    def test_amounts_are_exact(self):
        self.assertEqual(tally.to_cents("0.10") + tally.to_cents("0.20"), 30)

    def test_bad_amounts_are_rejected(self):
        for text in ("-1", "0", "abc", "1.999", "NaN", "inf"):
            with self.subTest(text), self.assertRaises(argparse.ArgumentTypeError):
                tally.to_cents(text)

    def test_report_covers_only_the_month(self):
        tally.add(self.db, 500, "Food", spent_on="2026-01-05")
        tally.add(self.db, 700, "food", spent_on="2026-01-20")
        tally.add(self.db, 900, "food", spent_on="2026-02-01")
        tally.set_budget(self.db, "FOOD", 1000)
        self.assertEqual(tally.report(self.db, "2026-01"), [("food", 1200, 1000)])

    def test_remove(self):
        expense = tally.add(self.db, 100, "misc")
        self.assertTrue(tally.remove(self.db, expense))
        self.assertFalse(tally.remove(self.db, expense))

    def test_export_neutralises_formulas(self):
        tally.add(self.db, 100, "misc", "=HYPERLINK(1)", "2026-01-01")
        out = io.StringIO()
        tally.export_csv(self.db, out)
        self.assertIn("'=HYPERLINK(1)", out.getvalue())


if __name__ == "__main__":
    unittest.main()
