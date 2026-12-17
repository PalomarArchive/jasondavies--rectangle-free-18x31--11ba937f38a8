"""Check the independent representations and both counts in the proof."""
from collections import Counter
from itertools import combinations, product
from math import comb
from pathlib import Path
import re
import unittest

from construction18 import WORDS, board
from figure18 import COL_BREAKS, ROW_BREAKS, svg
from verify18 import verify

ROOT = Path(__file__).resolve().parent
GRID = (ROOT / "colouring18.txt").read_text(encoding="ascii").splitlines()
PAPER = (ROOT / "colouring18.tex").read_text(encoding="utf-8")


def swaps(n, pairs):
    p = list(range(n))
    for i, j in pairs:
        p[i], p[j] = j, i
    return p


# Specify the actions independently of the bit formulas in construction18.py.
H_ROWS = [(2, 4), (3, 5), (6, 8), (7, 9), (10, 12), (11, 13), (14, 16), (15, 17)]
H_COLS = [(1, 2), (7, 8), (9, 10), (11, 13), (12, 14), (15, 17), (16, 18),
          (19, 21), (20, 22), (23, 25), (24, 26), (27, 29), (28, 30)]
H = swaps(18, H_ROWS), swaps(31, H_COLS), "01234"
A = (swaps(18, [(i, i+1) for i in range(0, 18, 2)]),
     swaps(31, [(j, j+1) for j in range(3, 31, 2)]), "10324")


def orbit(pair):
    a, b = pair
    return {tuple(sorted((r, s))) for i, j in ((a, b), (A[0][a], A[0][b]))
            for r, s in ((i, j), (H[0][i], H[0][j]))}


def witnesses():
    pattern = r"\\witness\{(\d+),(\d+)\}\{(\d+)\}((?:\{(?:\d+|--)\}){5})"
    for r, s, size, row in re.findall(pattern, PAPER):
        yield int(r), int(s), int(size), re.findall(r"\{(\d+|--)\}", row)


def pair_rows():
    return re.findall(r"\\pairrow\{(\d+),(\d+)\}\{([0-4]+)\}", PAPER)


class Certificate(unittest.TestCase):
    def test_grid(self):
        self.assertEqual(verify("\n".join(GRID)), [112, 112, 112, 112, 110])
        self.assertEqual(comb(18, 2)*comb(31, 2), 71145)
        self.assertEqual(board(), GRID)
        self.assertEqual(sum(len("".join(s.split())) for s in WORDS.values()), 142)

    def test_rejects_damage(self):
        for bad in (GRID[:-1], [GRID[0][:-1]] + GRID[1:], [GRID[0]] * 2 + GRID[2:],
                    [GRID[0].replace("4", "5", 1)] + GRID[1:]):
            with self.assertRaises(ValueError):
                verify("\n".join(bad))

    def test_lean_grid(self):
        source = (ROOT / "Colouring18.lean").read_text(encoding="utf-8")
        rows = re.findall(r"\[([0-4](?:,[0-4]){30})\]", source)
        self.assertEqual([row.replace(",", "") for row in rows], GRID)
        self.assertNotRegex(source, r"\b(sorry|admit|native_decide)\b")

    def test_paper_and_svg(self):
        self.assertEqual(re.findall(r"\\gridrow\{([0-4]+)\}", PAPER), GRID)
        keys = re.findall(r"\\key\{(\d)\}\{(\d+)\}", PAPER)
        self.assertEqual(keys, [(k, str("".join(GRID).count(k))) for k in "01234"])
        table = [line.rstrip("\\").replace("&", " ").split() for line in PAPER.splitlines()
                 if re.match(r"^\d+ & ", line)]
        self.assertEqual(table, [[str(i), *word.split()] for i, word in WORDS.items()])
        self.assertEqual((ROOT / "grid18.svg").read_text(encoding="utf-8"), svg(GRID))

    def test_involutions(self):
        for rows, cols, colours in (H, A):
            for i, j in product(range(18), range(31)):
                self.assertEqual(GRID[rows[i]][cols[j]], colours[int(GRID[i][j])])
        for h, a, breaks in zip(H[:2], A[:2], (ROW_BREAKS, COL_BREAKS)):
            groups = set()
            for i in range(len(h)):
                self.assertEqual((h[h[i]], a[a[i]]), (i, i))
                self.assertEqual(h[a[i]], a[h[i]])
                groups.add(min(i, a[i], h[i], h[a[i]]))
            self.assertEqual(sorted(groups), [0, *breaks])

    def test_agreements(self):
        unseen = set(combinations(range(18), 2))
        marks = Counter()
        for r, s, size, entries in witnesses():
            group = orbit((r, s))
            self.assertEqual((r, s), min(group))
            self.assertTrue(group <= unseen)
            unseen -= group
            self.assertEqual(size, len(group))
            for k, entry in zip("01234", entries, strict=True):
                common = [str(j) for j in range(31) if GRID[r][j] == GRID[s][j] == k]
                self.assertEqual(common, [] if entry == "--" else [entry])
            marks[size, 5-entries.count("--")] += 1
        self.assertFalse(unseen)
        self.assertEqual(marks, {(1, 1): 1, (2, 3): 1, (2, 4): 2, (2, 5): 9,
                                 (4, 4): 2, (4, 5): 30})
        self.assertEqual(sum(t*k*n for (t, k), n in marks.items()), 745)
        self.assertIn("at columns 14, 11 and 10 in colours 0, 1 and 4", PAPER)
        self.assertEqual([GRID[2][j] for j in (14, 11, 10)], list("014"))
        self.assertEqual([GRID[5][j] for j in (14, 11, 10)], list("014"))

    def test_column_count_and_bound(self):
        columns = list(zip(*GRID))
        counts = [[c.count(k) for k in "01234"] for c in columns]
        self.assertEqual(counts[0], [4, 4, 4, 4, 2])
        self.assertEqual([sorted(row) for row in counts[1:]], [[3, 3, 4, 4, 4]]*30)
        self.assertEqual(sum(comb(d, 2) for v in counts for d in v), 745)
        for d in range(19):
            self.assertGreaterEqual(comb(d, 2), 3*d-6)
        self.assertEqual(5*comb(18, 2)//(3*18-5*6), 31)

    def test_paired_blocks(self):
        heads = [int(j) for j in re.findall(r"\\paircol\{(\d+)\}", PAPER)]
        self.assertEqual(heads, [j for j, _ in H_COLS])
        self.assertEqual([(int(i), int(j)) for i, j, _ in pair_rows()], H_ROWS)
        for i, j, digits in pair_rows():
            p, q = GRID[int(i)], GRID[int(j)]
            self.assertEqual(digits, "".join(p[a]+q[a] for a, _ in H_COLS))
            for a, b in H_COLS:
                self.assertNotEqual(p[a], q[a])
                self.assertEqual(p[a]+q[a], q[b]+p[b])


if __name__ == "__main__":
    unittest.main()
