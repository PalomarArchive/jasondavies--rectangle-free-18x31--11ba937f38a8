"""Check all rectangles in a proposed 18 by 31 grid using only the standard library."""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path


def verify(text):
    grid = text.splitlines()
    if len(grid) != 18 or any(len(row) != 31 or set(row) - set("01234") for row in grid):
        raise ValueError("Expected 18 lines of 31 digits from 0 to 4")
    for i, j in combinations(range(18), 2):
        for a, b in combinations(range(31), 2):
            if grid[i][a] == grid[i][b] == grid[j][a] == grid[j][b]:
                raise ValueError(f"Rectangle in colour {grid[i][a]} at rows {i},{j} "
                                 f"and columns {a},{b} (zero-based)")
    totals = Counter("".join(grid))
    return [totals[k] for k in "01234"]


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("grid", type=Path, nargs="?",
                        default=Path(__file__).with_name("colouring18.txt"))
    args = parser.parse_args()
    try:
        sizes = verify(args.grid.read_text(encoding="ascii"))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"Valid 18 x 31 five-colouring. Checked {comb(18, 2)*comb(31, 2):,} rectangles, "
          "zero monochromatic.")
    print("Colour sizes in order 0 to 4", *sizes)
