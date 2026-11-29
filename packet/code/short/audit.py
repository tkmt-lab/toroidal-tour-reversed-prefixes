"""Check the delivered TSV coverage, cycle counts, and literal small-board controls."""
import csv
import gzip
import math
from collections import Counter
from pathlib import Path

ROOT = (Path(__file__).resolve().parents[2]/"evidence/short")


def literal_board(k, n, s):
    """Move on (row, col), stepping across holes one position at a time."""
    def advance(cell):
        row, col = cell
        col = (col + 1) % n
        while (row - col) % n >= k:
            col = (col + 1) % n
        step = -1 if col < s else 1
        row = (row + step) % n
        while (row - col) % n >= k:
            row = (row + step) % n
        return row, col

    seen = set()
    cycles = first = 0
    for row in range(n):
        for col in range(n):
            cell = row, col
            if (row - col) % n >= k or cell in seen:
                continue
            start = cell
            while cell not in seen:
                seen.add(cell)
                cell = advance(cell)
            assert cell == start
            cycles += 1
            if start == (0, 0):
                first = len(seen)
    assert len(seen) == n*k
    return cycles, first


def short():
    with gzip.open(ROOT / "short.tsv.gz", "rt") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        rows = {}
        for row in reader:
            k, n, g, delta, b, first, l, q = (
                int(row[key]) for key in
                ("k", "n", "g", "delta", "board_cycles", "first_length", "return_cycles", "Q")
            )
            key = k, n, delta
            assert key not in rows
            assert g == math.gcd(n, k-1)
            rows[key] = b, first, l, q

    groups, controls = {}, 0
    for k in range(3, 402, 2):
        for n in range(k, 2*k, 2):
            g = math.gcd(n, k-1)
            group = "full" if n == k else ("g>=5" if g >= 5 else f"g={g}")
            stats = groups.setdefault(group, Counter())
            stats["bases"] += 1
            for delta in range(min(g, n-g)):
                b, first, l, q = rows.pop((k, n, delta))
                assert b == l == q and (b == 1) == (first == n*k)
                assert 1 <= first <= n*k and 1 <= q <= g+delta
                if k <= 15:
                    assert (b, first) == literal_board(k, n, g+delta)
                    controls += 1
                stats["candidates"] += 1
                stats["tours"] += int(b == 1)
                stats["cells"] += n*k
    assert not rows
    for group, stats in groups.items():
        print(group, dict(stats))
    print("literal controls", controls)


def family():
    with (ROOT / "family.tsv").open() as stream:
        groups = {}
        for row in csv.DictReader(stream, delimiter="\t"):
            g, B, h, k, n, s, b, first, cells = (
                int(row[key]) for key in
                ("g", "B", "h", "k", "n", "s", "board_cycles", "first_length", "cells")
            )
            assert k == h+1 and n == h+g and g == math.gcd(n, h) and cells == n*k
            key = g, B, h
            lengths = groups.setdefault(key, set())
            assert s not in lengths
            lengths.add(s)
            if row["role"] == "window":
                assert g <= s <= g+B and h % s == 0 and b == g and 0 < first < cells
            else:
                assert row["role"] == "witness" and g+B < s == h//2+(g-1)//2 < n
                assert b == 1 and first == cells
    assert {(g, B) for g, B, h in groups} == {
        (g, B) for g in (3, 5, 7) for B in range(4)
    }
    for g, B in {(g, B) for g, B, h in groups}:
        assert sum(key[:2] == (g, B) for key in groups) == 2
    for (g, B, h), lengths in groups.items():
        assert lengths == set(range(g, g+B+1)) | {h//2+(g-1)//2}
    print("family windows", sum(len(v)-1 for v in groups.values()), "witnesses", len(groups))


if __name__ == "__main__":
    short()
    family()

