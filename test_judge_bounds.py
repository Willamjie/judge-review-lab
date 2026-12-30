"""Cross-check endpoint calculations against exhaustive reference assignments."""

import unittest
from itertools import product

from judge_bounds import ROWS, bounds, decision


def exhaustive(rows, budget):
    """Try every completed reference collection, counting contradicted rows."""
    totals = []
    for refs in product([f"{i:03b}" for i in range(8)], repeat=len(rows)):
        changes = violations = 0
        for (old, new, partial), ref in zip(rows, refs):
            violations += any(x != "?" and x != y for x, y in zip(partial, ref))
            changes += (new == ref) - (old == ref)
        if violations <= budget:
            totals.append(changes)
    return min(totals), max(totals)


class ReviewTests(unittest.TestCase):
    def test_library_examples(self):
        self.assertEqual(bounds(ROWS), (3, 4))
        self.assertEqual(bounds(ROWS, errors=1), (1, 4))
        self.assertEqual(decision(bounds(ROWS, errors=1)), "adopt")

    def test_shared_unreviewed_field(self):
        self.assertEqual(bounds([("011", "111", "1?1")]), (0, 1))
        self.assertEqual(bounds([("011", "111", "101")]), (0, 0))

    def test_one_error_is_shared_across_rows(self):
        rows = [("000", "111", "111")] * 3
        self.assertEqual(bounds(rows, errors=1), (1, 3))
        self.assertEqual(bounds(rows[:2], errors=1), (0, 2))
        self.assertEqual(decision(bounds(rows[:2], errors=1)), "defer")

    def test_empty_and_identical(self):
        self.assertEqual(bounds([], errors=1), (0, 0))
        self.assertEqual(bounds([("111", "111", "???")], errors=1), (0, 0))
        self.assertEqual(decision((0, 0)), "defer")

    def test_swap_judges(self):
        reverse = [(new, old, ref) for old, new, ref in ROWS]
        self.assertEqual(bounds(reverse, errors=1), (-4, -1))
        self.assertEqual(decision(bounds(reverse, errors=1)), "retain")

    def test_all_joint_assignments(self):
        cases = [ROWS, [("001", "110", "??0"), ("111", "010", "111"),
                        ("101", "101", "001"), ("010", "110", "?1?")]]
        for rows, budget in product(cases, (0, 1)):
            with self.subTest(rows=rows, budget=budget):
                self.assertEqual(bounds(iter(rows), budget), exhaustive(rows, budget))

    def test_bad_input(self):
        for row in [("111",), ("?10", "111", "1?1"), ("111", "101", "XX1"),
                    ("111", "001", None), ("111", "10", "000")]:
            with self.assertRaises(ValueError):
                bounds([row])
        for budget in (-1, 2, 0.5, "1"):
            with self.assertRaises(ValueError):
                bounds(ROWS, budget)
        with self.assertRaises(ValueError):
            decision((1, -1))


if __name__ == "__main__":
    unittest.main()
