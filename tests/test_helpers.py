"""Tests of the helpers that need neither the data nor an API key.

    .venv/bin/python -m unittest discover tests
"""
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import coder  # noqa: E402
import harness  # noqa: E402
import stats  # noqa: E402


class ClassMember(unittest.TestCase):
    def test_plain_function_is_indented(self):
        self.assertEqual(harness.as_class_member("def f(self):\n    return 1"),
                         "    def f(self):\n        return 1")

    def test_classeval_layout_is_indented(self):
        # ClassEval stores the first line unindented and the body at class depth.
        member = harness.as_class_member("def f(self):\n        return 1")
        self.assertEqual(member, "    def f(self):\n        return 1")

    def test_broken_code_gives_none(self):
        self.assertIsNone(harness.as_class_member("def f(self:\n    return 1"))

    def test_stub_keeps_the_signature(self):
        method = {"method_name": "size", "method_description": 'def size(self) -> int:\n    """How many."""'}
        self.assertEqual(harness.stub(method), "def size(self) -> int:\n    return None")


class ExtractMethod(unittest.TestCase):
    def test_takes_the_method_from_a_code_block(self):
        reply = "Here it is:\n```python\ndef f(self):\n    return 1\n```"
        self.assertEqual(coder.extract_method(reply, "f"), "def f(self):\n    return 1")

    def test_keeps_only_the_asked_method_of_a_class(self):
        reply = "```python\nclass A:\n    @staticmethod\n    def f():\n        return 1\n\n    def g(self):\n        pass\n```"
        self.assertEqual(coder.extract_method(reply, "f"), "@staticmethod\ndef f():\n    return 1")

    def test_keeps_a_broken_method_for_the_stub(self):
        self.assertEqual(coder.extract_method("```python\ndef f(self:\n```", "f"), "def f(self:")

    def test_no_method_gives_none(self):
        self.assertIsNone(coder.extract_method("I cannot write it.", "f"))
        self.assertFalse(coder.usable(None))


class Stats(unittest.TestCase):
    def test_wilson(self):
        low, high = stats.wilson(5, 10)
        self.assertAlmostEqual(low, 0.2366, places=4)
        self.assertAlmostEqual(high, 0.7634, places=4)
        self.assertTrue(all(math.isnan(x) for x in stats.wilson(0, 0)))

    def test_mcnemar(self):
        self.assertEqual(stats.mcnemar_p(0, 0), 1.0)
        self.assertAlmostEqual(stats.mcnemar_p(0, 6), 0.03125)
        self.assertEqual(stats.mcnemar_p(2, 5), stats.mcnemar_p(5, 2))

    def test_cohen_kappa(self):
        self.assertEqual(stats.cohen_kappa(["a", "b"], ["a", "b"]), 1.0)
        self.assertEqual(stats.cohen_kappa(["a", "b", "a", "b"], ["a", "a", "b", "b"]), 0.0)

    def test_agreement(self):
        rows = [{"verdict": "OK", "passed": True}, {"verdict": "NOT OK", "passed": False},
                {"verdict": "OK", "passed": False}, {"verdict": None, "passed": True}]
        a = stats.agreement(rows)
        self.assertEqual(a["n"], 3)  # the unreadable verdict is left out
        self.assertEqual((a["tpr"], a["tnr"]), (1.0, 0.5))
        self.assertEqual(stats.agreement([]), {"n": 0})


if __name__ == "__main__":
    unittest.main()
