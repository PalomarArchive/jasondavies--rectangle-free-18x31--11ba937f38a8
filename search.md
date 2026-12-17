# Finding the 18 × 31 colouring

[search18.cpp](search18.cpp) covers the grid with five disjoint
rectangle-free masks, one per colour. Symmetry reduces most of the
problem to filling 104 blocks of size $2\times2$. An exact cover
chooses two colours per block. A binary linear system assigns them
to opposite diagonals.

## Reproduce the result

The search requires a C++17 compiler such as GCC or Clang.

```sh
make search18
./search18 > candidate.txt
python3 verify18.py candidate.txt
cmp candidate.txt colouring18.txt
```

The program checks both templates, coverage and every pair of rows
before printing the first solution (layout 79,388, cover 83).
Diagnostics go to standard error. The `--all` flag continues the
search through every layout but still prints only the first solution.
Run `make check-search` to do this and check the output as above.

## Two commuting involutions

Number rows, columns and colours from zero. Label positions within
each group of four by $00,01,10,11$ in order.

| Rows, columns or colours | $H$ | $A$ |
|---|---|---|
| Rows 0, 1 | Fixed | Exchange |
| Rows 2–17, in fours | Flip first bit | Flip second bit |
| Column 0 | Fixed | Fixed |
| Columns 1, 2 | Exchange | Fixed |
| Columns 3–6, in pairs | Fixed | Exchange |
| Columns 7–10, in pairs | Exchange | Exchange |
| Columns 11–30, in fours | Flip first bit | Flip second bit |
| Colours | Fixed | $(0\ 1)(2\ 3)$ |

The involutions $H$ and $A$ generate a Klein four-group. Under $H$,
two rows and five columns are fixed. The rest form eight moving row
pairs and thirteen moving column pairs.

In each block where moving pairs cross, $H$ swaps opposite corners
and preserves colours. The two diagonals must therefore be monochromatic
and of different colours. For example, $H$ swaps rows 2 and 4 and
columns 1 and 2, so 43 in those rows of column 1 forces 34 in column 2.
Figure 2 in the [paper](colouring18.pdf) shows all 104 blocks.

## Two templates

A mask lists the rows of one colour in each column, with bit $i$ set
for row $i$. It is rectangle-free if and only if any two lists share
at most one row. Permuting rows and columns preserves this property.

* **Colour 4** uses $E$ (110 cells), invariant under both involutions.
  Its columns comprise one pair, 12 triples and 18 sets of size four.
  Rows 0 and 1 each contain seven cells, the others six.
* **Colours 0 and 2** use two copies of $T$ (112 cells), with 12 triples
  and 19 sets of size four. In $T$, $H$ fixes rows 16 and 17 and columns
  0–4, swapping consecutive pairs of the remaining rows and columns.
  Each placement must respect $H$.
* **Colours 1 and 3** are the $A$-images of colours 0 and 2 respectively.

## Assign row pairs and fixed columns

The two cells of $T$ where fixed rows meet fixed columns both lie in
row 16. Map it to row 0, exchanging colours within an $A$-pair if needed.
Try the $8!$ assignments of moving row pairs and $5!$ assignments of
fixed columns. On these columns, the copy of $T$, its $A$-image and
$E$ must be disjoint.

Each moving row has six cells in $E$, leaving 25 for the other four
colours. Each contributes six or seven, so exactly one contributes seven.
The four moving rows with seven cells in $T$ form two $H$-pairs.
They must go to different groups of four, or the $A$-image would give
each row a second colour with seven cells.

For each copy and its $A$-image, record the two groups in which a
colour occurs seven times per row and the cells occupied in the fixed
columns. Match two records if their groups are disjoint and their
cells partition the space left by $E$ in the fixed columns.
Keeping one order per match gives
**2,400,256 layouts**.

## Assign moving column pairs

In either column of a moving pair, count the cells of one mask in
each fixed row and each moving row pair. Each count is zero or one.
Two cells in a row pair would force two more in the partner column,
forming a rectangle. These ten counts are independent of the order
within each pair. Summed over all masks, they must give one per fixed
row and two per moving row pair.

The map $A$ swaps adjacent entries of the count vector. It preserves
three moving column pairs as sets and exchanges the other ten in twos.
For each of these eight orbits, list the assignments that meet the
totals. An exact cover chooses one assignment per orbit and uses each
of the 13 column pairs once per copy of $T$. Across all layouts there
are **1,506 exact covers**.

## Choose the diagonals

Label the diagonals 0 and 1. Reversing a row or column pair adds 1
modulo two to the label in each affected block. Each copy of $T$ needs
eight row bits and thirteen column bits. The diagonals of $E$ are fixed.
For an $A$-image, account also for the reversal of column pairs $(7,8)$
and $(9,10)$.

The labels in each block must sum to 1 modulo two. This gives
$8\cdot13=104$ equations in $2(8+13)=42$ variables per cover.
**Only one system is consistent.** Its rank is 40. The two free bits
let us apply $H$ independently to either copy of $T$ without changing
its mask.

These counts apply only to the chosen templates and conventions.
The search leaves open whether all rectangle-free five-colourings of
this grid are equivalent under permutations of rows, columns and colours.
