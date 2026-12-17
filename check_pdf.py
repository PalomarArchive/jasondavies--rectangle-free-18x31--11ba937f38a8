"""Check the printed proof tables and the digits and fills of both PDF figures."""
from collections import defaultdict
from pathlib import Path
from subprocess import check_output
from xml.etree import ElementTree

from construction18 import WORDS
from figure18 import palette
from test18 import GRID, pair_rows, witnesses

ROOT = Path(__file__).resolve().parent
PDF = ROOT / "colouring18.pdf"


def check_text(doc):
    title = "A Rectangle-Free Five-Colouring of the 18 × 31 Grid"
    author = "Jason Davies"
    email = "jason@jasondavies.com"
    meta = {m.get("name"): m.get("content") for m in doc.findall(".//{*}meta")}
    if doc.findtext(".//{*}title") != title or meta.get("Author") != author:
        raise ValueError("Incorrect title or author in PDF metadata")
    urls = check_output(["pdfinfo", "-url", PDF], encoding="utf-8").split()
    for link in ("mailto:" + email, "https://arxiv.org/abs/1005.3750v2"):
        if link not in urls:
            raise ValueError(f"Missing link to {link}")
    text = check_output(["pdftotext", "-raw", PDF, "-"], encoding="utf-8")
    first, proof, last = [" ".join(page.split()) for page in text.strip().split("\f")]
    for item in (title, author, email, "17 December 2026", "Abstract.", "n ≤ 31"):
        if item not in first:
            raise ValueError(f"Missing from page 1: {item}")
    if "??" in text:
        raise ValueError("Unresolved reference in the PDF")

    for i, words in WORDS.items():
        if f"{i} " + " ".join(words.split()) not in proof:
            raise ValueError(f"Incorrect seed table at row {i}")
    for r, s, size, entries in witnesses():
        line = f"{r}, {s} {size} " + " ".join(entries).replace("--", "–")
        if line not in proof:
            raise ValueError(f"Incorrect agreement table at rows {r}, {s}")
    if "2,400,256 layouts" not in last or "1,506 exact covers" not in last:
        raise ValueError("Missing search counts on page 3")
    print("PDF byline, links, seed table, agreement table and search counts verified.")


def check_figure(page, number, expected):
    colours = {k: bytes.fromhex(value) for k, value in palette().items()}
    # Smaller axis labels have their own baselines. Select the rightmost
    # digits on each grid baseline, excluding any row numbers.
    n = len(expected[0])
    by_y = defaultdict(list)
    for word in page.findall(".//{*}word"):
        if word.text in colours:
            x, y = [(float(word.get(a+"Min")) + float(word.get(a+"Max")))/2 for a in "xy"]
            by_y[round(y, 1)].append((x, word.text))
    rows = sorted((y, sorted(line)[-n:]) for y, line in by_y.items() if len(line) >= n)
    if ["".join(k for x, k in line) for y, line in rows] != expected:
        raise ValueError(f"Incorrect grid digits on page {number}")

    ppm = check_output(["pdftoppm", "-f", str(number), "-l", str(number),
                        "-singlefile", "-r", "144", PDF])
    magic, size, depth, pixels = ppm.split(b"\n", 3)
    width, height = map(int, size.split())
    if magic != b"P6" or depth != b"255" or len(pixels) != 3*width*height:
        raise ValueError("Expected an RGB bitmap from pdftoppm")
    for i, (y, line) in enumerate(rows):
        for j, (x, k) in enumerate(line):
            # Sample on both sides of the printed digit, four points away.
            for dx in (-4, 4):
                offset = 3*(int(2*y)*width + int(2*(x+dx)))
                fill = pixels[offset:offset+3]
                if max(abs(a-b) for a, b in zip(fill, colours[k], strict=True)) > 2:
                    raise ValueError(f"Incorrect fill on page {number} at ({i},{j})")
    print(f"Verified all {n*len(rows)} digits and colour fills on page {number}.")


def check():
    doc = ElementTree.fromstring(check_output(["pdftotext", "-bbox", PDF, "-"]))
    pages = doc.findall(".//{*}page")
    if len(pages) != 3:
        raise ValueError(f"Expected three pages, got {len(pages)}")
    check_text(doc)
    check_figure(pages[0], 1, GRID)
    check_figure(pages[2], 3, [digits for i, j, digits in pair_rows()])


if __name__ == "__main__":
    check()
