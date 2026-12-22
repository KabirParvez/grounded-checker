import subprocess
import sys
import unittest
from pathlib import Path

from checker import check
from examples import CASES, REFERENCE


class CheckerTests(unittest.TestCase):
    def test_examples_in_order(self):
        results = check(REFERENCE, " ".join(c for c, _ in CASES))
        self.assertEqual([(r["claim"], r["verdict"]) for r in results], CASES)
        self.assertEqual(results[2]["word_coverage"], 1)

    def test_word_forms(self):
        for word in ("return", "returns", "returned"):
            self.assertEqual(check("Return products.", word + " products.")[0]["verdict"],
                             "supported")
        self.assertEqual(check(REFERENCE, "Refund issued.")[0]["verdict"], "supported")

    def test_unrelated(self):
        self.assertEqual(check(REFERENCE, "Gift wrapping is free.")[0]["verdict"],
                         "unsupported")

    def test_reverse_negation(self):
        self.assertEqual(check("Fees are covered.", "Fees aren't covered.")[0]["verdict"],
                         "unsupported")

    def test_medium_coverage(self):
        self.assertEqual(check("Returns accepted.", "Online returns accepted.")[0]["verdict"],
                         "partial")

    def test_required_fact(self):
        for index, missing in [(1, False), (3, True)]:
            output = subprocess.check_output(
                [sys.executable, str(Path(__file__).with_name("checker.py")),
                 "--require", str(index)], text=True)
            self.assertEqual("Required fact missing" in output, missing)
