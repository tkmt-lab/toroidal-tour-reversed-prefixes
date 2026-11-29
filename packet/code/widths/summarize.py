"""Read counts.csv from stdin and independently tally the finite test domains."""
import csv
from collections import Counter
from math import gcd
import sys

reader = csv.DictReader(sys.stdin)
totals = {}
domains = Counter()
observed = {}
for row in reader:
    kind = row.pop("claim")
    data = {field: int(value) for field, value in row.items()}
    k = data.pop("k")
    if (k, kind) in observed or data["mismatches"]:
        raise ValueError((k, kind, data))
    observed[k, kind] = data
    totals.setdefault(kind, Counter()).update({f: data[f] for f in
        ("cases", "mismatches", "tours", "literal")})

def check(k, kind, field, expected):
    if observed[k, kind][field] != expected:
        raise ValueError((k, kind, field, expected, observed[k, kind]))

for h in range(2, 401, 2):
    count = Counter({"B-square": h})
    # Enumerate residues, independent of the board program's range of n.
    for r in range(1, h, 2):
        g = gcd(r, h)
        n = 2*h+1 if r == 1 else h+r
        domains["bases"] += 1
        domains["g>=3 bases"] += g >= 3
        count["B"] += n-g
        count["B-lift"] += max(0, 2*h-n+1)
        domains["g>=3 lengths"] += (n-g) * (g >= 3)
        domains["B cell moves"] += (n-g) * (h+1)*n
        for u in range(2, g+1):
            if gcd(g+u-1,h) == u:
                count["A"] += 1
                domains["A delta=1" if u == 2 else "A delta>1"] += 1
        for D in range(2, gcd(r-1,h)+1):
            if gcd(r-1,h)%D == 0:
                success = gcd(h//D,(r-1)//D+1) == 1
                count["B-tail"] += 1
                count["tail tours"] += success
                domains["g>=3 tail"] += g >= 3
                domains["g>=3 tail tours"] += success and g >= 3
        if g >= 3:
            largest = gcd(r-1,h)
            H = gcd(h,r+largest-1) == largest
            H1 = gcd(h,r+1) == 2
            domains["H success"] += H
            domains["H1 success"] += H1
            domains["H or H1 success"] += H or H1
        if h//g >= 4 and g >= 3 and r == h-g:
            count["C"] += 1
            domains["C dense" if g%3 == 0 else "C spaced"] += 1
    for kind in ("A", "B", "B-tail", "C", "B-lift", "B-square"):
        check(h+1,kind,"cases",count[kind])
    for kind in ("A", "C"):
        check(h+1,kind,"tours",count[kind])
    check(h+1,"B-tail","tours",count["tail tours"])
    for kind in ("B", "B-square", "B-lift"):
        if observed[h+1,kind]["max_first"] > 3 or observed[h+1,kind]["max_product"] > 4:
            raise ValueError(("piece bound",h+1,kind))
if len(observed) != 200*6:
    raise ValueError("unexpected rows")

for k, v in domains.items():
    print(f"{k}: {v:,}")
for kind, values in totals.items():
    print(kind, dict(values))
for tag in ("first", "product"):
    cases = [(v["max_"+tag], k, v["n_"+tag], v["s_"+tag])
             for (k, kind), v in observed.items() if kind == "B"]
    maximum = max(c[0] for c in cases)
    print(tag, "maximum and first witness (k,n,s)", min(c for c in cases if c[0] == maximum))
