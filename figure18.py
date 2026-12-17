"""Render the unlabelled SVG using Figure 1's grouping and palette."""
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parent
ROW_BREAKS = (2, 6, 10, 14)
COL_BREAKS = (1, 3, 5, 7, 9, 11, 15, 19, 23, 27)


def palette():
    source = (ROOT / "colouring18.tex").read_text(encoding="utf-8")
    colours = dict(re.findall(r"\\definecolor\{cell([0-4])\}\{HTML\}\{([A-F0-9]{6})\}", source))
    if len(set(colours.values())) != 5:
        raise ValueError("Expected five distinct colours in the paper")
    return colours


def start(i, breaks):
    """Each tile is 24 units wide, with gaps of 1 or 5 units."""
    return 5 + 25*i + 4*sum(i >= b for b in breaks)


def svg(rows):
    if len(rows) != 18 or any(len(row) != 31 or set(row) - set("01234") for row in rows):
        raise ValueError("Expected an 18 by 31 five-colouring")
    width = start(30, COL_BREAKS) + 29
    height = start(17, ROW_BREAKS) + 29
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc"',
        f'     viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
        '  <title id="title">A rectangle-free five-colouring of the 18 × 31 grid</title>',
        '  <desc id="desc">Wider gaps separate the row and column orbits under two '
        'commuting involutions. Figure 1 in the paper gives the colour of each cell '
        'as a digit.</desc>',
        '  <rect width="100%" height="100%" fill="white"/>',
    ]
    for k, colour in sorted(palette().items()):
        path = "".join(f"M{start(c, COL_BREAKS)} {start(r, ROW_BREAKS)}h24v24h-24z"
                       for r, row in enumerate(rows) for c, digit in enumerate(row) if digit == k)
        lines.append(f'  <path id="colour{k}" fill="#{colour}" d="{path}"/>')
    return "\n".join(lines + ["</svg>", ""])


if __name__ == "__main__":
    grid = (ROOT / "colouring18.txt").read_text(encoding="ascii").splitlines()
    (ROOT / "grid18.svg").write_text(svg(grid), encoding="utf-8")
