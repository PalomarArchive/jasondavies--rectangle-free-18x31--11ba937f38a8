# A Rectangle-Free Five-Colouring of the 18 × 31 Grid

**Jason Davies** · [jason@jasondavies.com](mailto:jason@jasondavies.com) · 17 December 2026

[Paper (PDF)](colouring18.pdf) · [LaTeX source](colouring18.tex) · [Grid (text)](colouring18.txt) · [Figure (SVG)](grid18.svg) · [Lean proof](Colouring18.lean)

**An 18-row grid admits a rectangle-free five-colouring if and only if
it has at most 31 columns.** In the grid below, no two rows agree in the
same colour twice. Deleting columns gives every smaller width.

<p align="center">
  <a href="colouring18.pdf"><img src="grid18.svg" width="630" alt="The 18 × 31 colouring. Wider gaps separate the row and column orbits of two commuting involutions."></a>
</p>

**Why 31?** In each column, a colour occurring $d$ times contributes
$\binom{d}{2} \ge 3d-6$ agreements between rows. Summing over five colours
gives at least $3\cdot18-5\cdot6=24$ agreements per column. With 32 columns
there would be at least 768 agreements but only $5\binom{18}{2}=765$
combinations of a row pair and a colour. A repeat would give a
monochromatic rectangle.

**Why does this grid work?** Two symmetries reduce 153 row pairs to 45
representatives. Table 2 in the [paper](colouring18.pdf) certifies at
least 745 distinct combinations of a row pair and a colour. Counting by
column gives exactly 745 agreements, so none repeats.

In graph terms, colouring each edge by the cell where its row and column
meet gives a five-colouring of $K_{18,31}$ with no monochromatic $C_4$.

## Verify the result

From the repository root, run `make check` or the individual commands below.
They require Python 3.10+ (standard library only) and the
[pinned Lean toolchain](lean-toolchain).

```sh
python3 verify18.py
python3 test18.py
lean Colouring18.lean
```

* [verify18.py](verify18.py) checks the [grid](colouring18.txt) format
  and all 71,145 rectangles. It also accepts a path to another grid
  with 18 lines of 31 digits from 0 to 4.
* [test18.py](test18.py) compares the grid with the construction, Lean
  table, SVG and paper. It checks both symmetries, all 45 orbits of row
  pairs and both counts of the 745 agreements.
* [Colouring18.lean](Colouring18.lean) checks all 765 combinations to prove
  `Colouring18.exists_five_colouring`, then proves `Colouring18.width_bound`
  for arbitrary width. It uses only Lean core, including `decide +kernel`
  for finite computations, and ends with an axiom audit.

## Check the Lean statements

[Challenge.lean](Challenge.lean) states both results independently of the
grid. The first asks for a colouring `Fin 18 → Fin 31 → Fin 5` in which
four equal corner colours force the row or column indices to coincide.
The second bounds the width of any such five-colouring with 18 rows.

Comparator checks both statements marked `sorry` against the complete
proofs in [Colouring18.lean](Colouring18.lean). On Linux with
[Bubblewrap](https://github.com/containers/bubblewrap), run the same
commands as [GitHub Actions](.github/workflows/lean.yml).

```sh
lake build
lake comparator --paranoid
```

Comparator replays both proofs with Lean and five additional checkers.
The [configuration](comparator.json) permits only `propext`,
`Classical.choice` and `Quot.sound`. The [Palomar metadata](formalization.yaml)
records the scope, sources and review.

## Reconstruct the grid or repeat the search

Run `python3 construction18.py` to expand the 142 digits in Table 1 into
the full grid. Colours 0 to 3 each occupy 112 cells and colour 4 occupies 110.

The [search program](search18.cpp) needs only two single-colour templates
and a C++17 compiler. The [search notes](search.md) explain how it chooses
two colours for each block and assigns them to diagonals.

```sh
make search18
./search18 > candidate.txt
python3 verify18.py candidate.txt
```

Run `make check-search` to enumerate all layouts for these templates
and compare the first solution byte for byte with the published grid.

## Rebuild and check the paper

Run `pdflatex colouring18.tex` twice to build the paper from the
[self-contained source](colouring18.tex). Alternatively, `make paper`
builds the PDF and regenerates the SVG from `colouring18.txt`.

Run `make check-paper` with Python and Poppler (`pdfinfo`, `pdftotext`
and `pdftoppm`) to verify the byline, links, tables and search counts.
It also checks the digits and colours of all 558 cells in Figure 1 and
all 208 entries in Figure 2.

## Licence

The repository is licensed under [Apache 2.0](LICENSE).
