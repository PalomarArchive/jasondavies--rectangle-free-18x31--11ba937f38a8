"""Expand the 142 digits of the paper's seed table using two commuting involutions."""

# The columns form one singleton, five pairs and five groups of four.
# On row zero keep just the first column of each H-orbit.
WORDS = {
    0:  "4 0  00 22 1  1  30   43   34   21   42",
    2:  "1 43 43 02 21 34 1430 0042 2241 1003 2311",
    6:  "2 41 30 41 24 31 0221 4033 0023 0324 1401",
    10: "2 12 43 10 34 20 4003 0332 0412 1142 1234",
    14: "1 31 02 43 20 14 4302 1301 4013 4032 4322",
}


def h_row(i):
    return i if i < 2 else 2 + ((i - 2) ^ 2)


def h_col(j):
    if j == 0 or 3 <= j <= 6:
        return j
    if j < 11:
        return 1 + ((j - 1) ^ 1)
    return 11 + ((j - 11) ^ 2)


def a_col(j):
    return j if j < 3 else 3 + ((j - 3) ^ 1)


def board():
    cells = {}
    for i, words in WORDS.items():
        columns = [j for j in range(31) if i != 0 or j <= h_col(j)]
        for j, k in zip(columns, "".join(words.split()), strict=True):
            for r, c in {(i, j), (h_row(i), h_col(j))}:
                cells[r, c] = k
                cells[r ^ 1, a_col(c)] = "10324"[int(k)]
    return ["".join(cells[i, j] for j in range(31)) for i in range(18)]


if __name__ == "__main__":
    from verify18 import verify

    text = "\n".join(board()) + "\n"
    verify(text)
    print(text, end="")
