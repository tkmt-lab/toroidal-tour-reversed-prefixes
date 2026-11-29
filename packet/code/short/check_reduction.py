"""Post-freeze check of the printed Q recurrence against explicit exchange cycles."""
import csv
import gzip
from pathlib import Path


def reduction(widths):
    blocks = [w for w in widths if w]
    fixed = 0
    while blocks:
        total = sum(blocks)
        left = 0
        for i, width in enumerate(blocks):
            if 2*(left+width) > total:
                break
            left += width
        right = total-left-width
        shift = abs(right-left)
        if shift:
            blocks[i] %= shift
        else:
            fixed += width
            blocks[i] = 0
        if blocks[i] == 0:
            del blocks[i]
    return fixed


if __name__ == "__main__":
    count = 0
    with gzip.open((Path(__file__).resolve().parents[2]/"evidence/short/short.tsv.gz"), "rt") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            k, g, delta = (int(row[key]) for key in ("k", "g", "delta"))
            s = g+delta
            r = (k-1) % s
            assert reduction([r,s-r,delta,g-delta,delta]) == int(row["Q"]), row
            count += 1
    print(f"Q recurrence matched {count} explicit exchanges")

