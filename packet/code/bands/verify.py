"""Deterministic integer checks for the three band formulas."""
from collections import Counter, defaultdict
from math import gcd
import json


def cycle_count(image):
    seen = bytearray(len(image))
    count = 0
    for start in range(len(image)):
        if seen[start]:
            continue
        x = start
        while not seen[x]:
            seen[x] = 1
            x = image[x]
        assert x == start, "map is not a permutation"
        count += 1
    return count


def board(h, n, s):
    # Enumerate occupied cells. Link their physical neighbours by sorting
    # column indices in each row and row indices in each column.
    rows = [[] for _ in range(n)]
    cols = [[] for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if (i - j) % n <= h:
                cell = i * n + j
                rows[i].append(cell)
                cols[j].append(cell)
    right, vertical = {}, {}
    for row in rows:
        for p, x in enumerate(row):
            right[x] = row[(p + 1) % len(row)]
    for j, col in enumerate(cols):
        sign = -1 if j < s else 1
        for p, x in enumerate(col):
            vertical[x] = col[(p + sign) % len(col)]
    visited = set()
    count = 0
    for start in right:
        if start in visited:
            continue
        x = start
        while x not in visited:
            visited.add(x)
            x = vertical[right[x]]
        assert x == start
        count += 1
    assert len(visited) == n * (h + 1)
    return count


def first_return(h, n, s, direction=-1):
    hits = []
    for start in range(s):
        x = (start + direction * h) % n
        while x >= s:
            x = (x + direction * h) % n
        hits.append(x)
    return hits


def lemma(h, hits):
    return cycle_count([(x + h) % len(hits) for x in hits])


def reverse_blocks(*widths):
    assert min(widths) >= 0
    end = sum(widths)
    image = []
    for w in widths:
        image.extend(range(end - w, end))
        end -= w
    return cycle_count(image)


def split_off(number, primes_from):
    # Return the coprime part after removing shared prime powers.
    while (factor := gcd(number, primes_from)) > 1:
        number //= factor
    return number


def omega(number):
    count = 0
    p = 2
    while p * p <= number:
        if number % p == 0:
            count += 1
            number = split_off(number, p)
        p += 1
    return count + (number > 1)


E_TABLE = {(1, 0): (1, 3), (1, 1): (3, 1), (1, 2): (1, 1),
           (3, 0): (3, 1), (3, 1): (1, 1), (3, 2): (1, 3)}
stats = defaultdict(Counter)


class Base:
    def __init__(self, h, r):
        self.h, self.r = h, r
        self.g = gcd(h, r)
        self.d, self.u = h // self.g, r // self.g
        self.values = {}

    def observe(self, claim, s):
        h, n = self.h, self.h + self.r
        assert self.g <= s < h
        if s not in self.values:
            hits = first_return(h, n, s)
            count = lemma(h, hits)
            # Check a nonminimal representative, before composing the maps.
            assert hits == first_return(h, n + h, s)
            if h <= 60:
                for size in (n, n + h):
                    assert board(h, size, s) == count, (h, size, s, count)
            self.values[s] = count, hits
        stats[claim]["lengths"] += 1
        stats[claim]["small_lengths"] += h <= 60
        return self.values[s]

    def record_base(self, claim):
        stats[claim]["bases"] += 1
        stats[claim]["small_bases"] += self.h <= 60


def check_e(base):
    base.record_base("E")
    r = base.r
    a, b = base.h - 3*r, 4*r - base.h
    pair = tuple(base.observe("E", r + sign)[0] for sign in (1, -1))
    assert pair == E_TABLE[a % 4, b % 3] and min(pair) == 1
    stats["E"][f"row {a%4},{b%3}"] += 1


def check_c(base):
    base.record_base("C")
    h, r, g = base.h, base.r, base.g
    a, b = h - 2*r, 3*r - h
    V = h - r
    three = a // split_off(a, 3)
    H = split_off(a // three, g)
    folded_max = split_off(V, g)
    successful, predicted, folded = set(), set(), set()
    for f in range(1, V):
        s = r + f
        actual, hits = base.observe("C", s)
        # Rotation +r on the terminal interval of size r+B. Split at
        # s-r and B. At f=a both choices give the very same return map.
        for B in ([a, V] if f == a else [a if f < a else V]):
            expected_hits = [x+r if x < f else x+r-B if x < B else x-B
                             for x in range(s)]
            assert hits == expected_hits, (h, r, f, B)
        c = (b + 3*f) % (2*f)
        if 2*f <= a:
            widths = ((a-2*f) % (3*f), c, 2*f-c, f)
            branch = 1
        elif f <= a:
            widths = ((V-f) % (2*f), 2*f-a, a-f, f)
            branch = 2
        else:
            widths = ((V-f) % (2*f), f-a, a, f)
            branch = 3
        assert actual == reverse_blocks(*widths), (h, r, f, widths, actual)
        stats["C"][f"branch {branch}"] += 1
        if a % f == 0:
            q = a // f
            expected = f + gcd(c, 2*f) if q % 3 == 0 else gcd(f, g)
            assert actual == expected
            stats["C"][f"divisor q mod 3 = {q%3}"] += 1
            if actual == 1:
                successful.add(f)
            if g % 3 and f % three == 0 and H % (f // three) == 0:
                predicted.add(f)
        if 2*f > a and V % f == 0:
            assert actual == gcd(f, g)
            assert (actual == 1) == (folded_max % f == 0)
            stats["C"]["folded divisors"] += 1
            if actual == 1:
                folded.add(f)
        if f == a-1 and (b+2) % (a-1) == 0:
            assert actual == 1
            stats["C"]["a-1 witnesses"] += 1
    assert predicted == successful
    assert (three in successful) == (g % 3 != 0)
    assert bool(folded) == (2*folded_max > a)
    assert not folded or max(folded) == folded_max
    stats["C"]["successful divisors of a"] += len(successful)
    stats["C"]["3 does not divide g"] += g % 3 != 0
    stats["C"]["g=3"] += g == 3


def check_b(base, z, v):
    name = "B z=1" if z == 1 else "B z>1"
    base.record_base(name)
    g, u, r = base.g, base.u, base.r
    q = (g-1) // (2*z)
    multiplier = r + (u+v)*q
    center = (z+1)*r + v//2
    assert r < multiplier < 2*r < center < base.h
    pair = tuple(base.observe(name, s)[0] for s in (multiplier, center))
    assert pair == (gcd(g, u+v), gcd(g, v))
    failures = sum(c > 1 for c in pair)
    assert failures <= min(2, omega(g))
    stats[name][f"{failures} failed"] += 1
    if z == 1 and g == 3:
        assert min(pair) == 1
        stats[name]["g=3"] += 1
        if v % 3:
            assert pair[1] == base.observe("B g=3 extra", 2*r+v)[0] == 1


def main():
    # This asymmetric board detects an erroneous sign before rank rotation.
    assert board(12, 21, 10) == lemma(12, first_return(12, 21, 10)) == 1
    assert lemma(12, first_return(12, 21, 10, 1)) == 3
    for h in range(2, 401, 2):
        for r in range(1, h, 2):
            base = Base(h, r)
            g, u, d = base.g, base.u, base.d
            if g < 3 or u < 3 or 2*u >= d:
                continue
            if 3*r < h < 4*r:
                check_e(base)
            if 2*r < h < 3*r:
                check_c(base)
            z, v = divmod(d, 2*u)
            if 0 < v < u and (g-1) % (2*z) == 0 and gcd(u, g-1) == gcd(r, 2*z-1) == 1:
                check_b(base, z, v)
    print(json.dumps({"mismatches": 0, "counts": stats}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
