"""F. Enumerate the minimal bases and emit every exception selected by S."""
import csv
from collections import Counter
from math import gcd
from pathlib import Path

from cycles import board, lemma
from rules import old, select


def main():
    counts = Counter()
    rows = []
    for h in range(2, 10001, 2):
        for r in range(1, h, 2):
            g = gcd(h, r)
            if g == 1:
                continue
            rule = old(h, r, g)
            counts[rule] += 1
            if rule == 'outside':
                method, s = select(h, r)
                assert s is not None, (h, r)
                direct = board(h, h+r, s)
                reduced = lemma(h, h+r, s)
                assert direct == reduced == 1, (h, r, s, direct, reduced)
                rows.append((h+1, h+r, g, h//g, r//g, method, s, direct, reduced))
    # Different enumeration of the denominator, weighted by admissible g.
    denominator = sum(((10000//d-1)//2) * sum(gcd(u, d) == 1 for u in range(1,d,2))
                      for d in range(2, 10000//3+1, 2))
    assert sum(counts.values()) == denominator
    with Path('outside.csv').open('w') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(('k','n','g','d','u','selection','s','board','lemma'))
        writer.writerows(rows)
    for rule, count in counts.items():
        print(rule, count)
    print('total', denominator)
    print('outside verified', len(rows))


if __name__ == '__main__':
    main()
