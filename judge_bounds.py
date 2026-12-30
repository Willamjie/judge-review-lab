"""Compare two judges on a fixed set of answers with incomplete reviews.

Each verdict has three bits in the order fulfillment, factuality, tool use.
1 means pass, 0 means fail, and ? means no review for that field.
Run this file to try four invented library-assistant examples.
"""

from itertools import product
from typing import Iterable, Tuple

Row = Tuple[str, str, str]
Interval = Tuple[int, int]
_TRIPLES = tuple("".join(bits) for bits in product("01", repeat=3))

# Synthetic library queries. Columns are baseline, candidate, reference.
ROWS = [
    ("011", "111", "111"),  # Locate a title on a specific shelf.
    ("101", "111", "111"),  # Confirm the title's original language.
    ("111", "110", "110"),  # Check whether the correct branch was queried.
    ("011", "111", "1?1"),  # Find an e-book. Edition details await review.
]


def bounds(rows: Iterable[Row], errors: int = 0) -> Interval:
    """Return the smallest and largest possible net change in exact matches.

    Each row is (baseline, candidate, reference), e.g. ("011", "111", "1?1").
    Only a reference may contain ?. A judge gets one match if all three
    bits equal the completed reference. The change is candidate minus baseline.

    With errors=1, up to one row may disregard all observed reference bits.
    Each endpoint can choose a different row. The endpoints are attainable
    counts on this collection, with no assumptions about future answers.
    """
    if type(errors) is not int or errors not in (0, 1):
        raise ValueError("errors must be 0 or 1")

    lower = upper = max_drop = max_rise = 0
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, (list, tuple)) or len(row) != 3:
            raise ValueError(f"Row {index} needs a baseline, candidate and reference")
        baseline, candidate, ref = row
        if baseline not in _TRIPLES or candidate not in _TRIPLES:
            raise ValueError(f"Row {index} needs two three-bit judge verdicts")
        if not isinstance(ref, str) or len(ref) != 3 or set(ref) - set("01?"):
            raise ValueError(f"Row {index} needs three reference symbols from 0, 1, ?")

        changes = []
        for triple in _TRIPLES:
            if all(bit == "?" or bit == value for bit, value in zip(ref, triple)):
                changes.append(int(candidate == triple) - int(baseline == triple))
        lo, hi = min(changes), max(changes)
        lower += lo
        upper += hi

        # With arbitrary reference values, distinct judges can gain or lose
        # one match. Identical judges always tie. Spend the allowance once.
        if errors and baseline != candidate:
            max_drop = max(max_drop, lo + 1)
            max_rise = max(max_rise, 1 - hi)

    return lower - max_drop, upper + max_rise


def decision(interval: Interval) -> str:
    """Act only when all possible reference completions favor the same judge."""
    lo, hi = interval
    if lo > hi:
        raise ValueError("The lower bound cannot exceed the upper bound")
    if lo > 0:
        return "adopt"
    if hi < 0:
        return "retain"
    return "defer"


if __name__ == "__main__":
    print("Synthetic library examples | net change in exact matches")
    for budget in (0, 1):
        result = bounds(ROWS, errors=budget)
        print(f"Possible incorrect references: {budget}   "
              f"[{result[0]}, {result[1]}]   {decision(result)}")
