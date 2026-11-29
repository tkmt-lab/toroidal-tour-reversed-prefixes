"""Cross-check the domain totals by enumerating primitive (d,u) and odd scales g."""
import csv
import sys
from collections import Counter
from math import gcd, isqrt
from pathlib import Path


def bases(limit):
    for d in range(2, (limit-1)//3+1, 2):
        for u in range(1, d, 2):
            if gcd(d, u) == 1:
                for g in range(3, (limit-1)//d+1, 2):
                    yield d, u, g


def domain_counts():
    counts = Counter()
    for d, u, g in bases(401):
        h, r = d*g, u*g
        lengths = set()
        if 2*u >= d:
            counts["U_equal" if d == 2 else "U_strict"] += 1
            counts["E_upper"] += 1
            lengths.add(r+1)
        elif u == 1:
            counts["E_u1"] += 1
            lengths.add((h+g-1)//2)
        else:
            m = 1 + (d//2)//u
            A, B = (m-1)*r, h-m*r
            side = "A" if A>B else "B"
            width = r-abs(A-B)
            for t in range(1,g):
                if width % t == 0:
                    counts["L_"+side+"_plus"] += 1
                    counts["L_"+side+"_minus"] += 1
                    counts["L_five"] += 2
                    counts["L_three"] += 2
                    lengths.update((m*r+t,m*r-t))
            fixed = max(A,B)//g
            prime_factors = set()
            for p in range(3,fixed+1,2):
                if fixed%p == 0 and all(p%i for i in range(2,1+isqrt(p))):
                    prime_factors.add(p)
            counts["L_PP"] += len(prime_factors)<=1
            v = d-2*u
            counts["L_V"] += 2*(3*u>d and v//2<g and gcd(v,g)==1)
            counts["E_normal_count"] += 4
            excluded = all(gcd(max(A,B), B-2*t if A>B else A+2*t)>1
                           for t in (1,-1,2,-2))
            counts["E_four_excluded_bases"] += excluded
            for j in range(3,d//u+1,2):
                if j == m:
                    continue
                for e in (-1,1):
                    s = j*r+e
                    if r<s<h and 1<=abs(h+r-3*s)<=r:
                        counts["E_T_geometry"] += 1
                        counts["E_T_after_four"] += excluded
                        lengths.add(s)
            if g==7 and u==3 and d%6==2:
                counts["E_M_shape"] += 1
                counts["E_M_after_four"] += excluded
                lengths.add(7*(d-3*((d-2)//6))+1)
        for s in range(r+1,h):
            # All nonzero signed representatives w in [-r,r] of h+r mod s.
            for w in {(h+r)%s, (h+r)%s-s} - {0}:
                if abs(w)>r:
                    continue
                counts["E_induce_twice"] += 1
                lengths.add(s)
                z = (w+s-h)%r
                counts["E_singleton"] += abs(w)==1 and gcd(z,r)==1
                for t in {z-r,z,z+r} - {0}:
                    counts["E_induced_gcd"] += abs(t)<=abs(w) and (r-abs(w))%t==0
        counts["board_vs_lemma"] += len(lengths)
    return counts


def read_rows(path):
    with path.open() as stream:
        rows = list(csv.DictReader(line for line in stream if not line.startswith("#")))
    assert len({r["check"] for r in rows}) == len(rows)
    assert all(int(r["mismatches"])==0 for r in rows)
    return {r["check"]: (int(r["cases"]),int(r["one_cycle"])) for r in rows}


def literal(k,n,s):
    cells = {(i,j) for i in range(n) for j in range(n) if (i-j)%n<k}
    unseen = cells.copy()
    count = 0
    while unseen:
        start = i,j = next(iter(unseen))
        while (i,j) in unseen:
            unseen.remove((i,j))
            j = (j+1)%n
            while (i,j) not in cells:
                j = (j+1)%n
            sign = -1 if j<s else 1
            i = (i+sign)%n
            while (i,j) not in cells:
                i = (i+sign)%n
        assert (i,j) == start
        count += 1
    return count


def return_count(k,n,s,sign):
    unseen = set(range(s))
    count = 0
    while unseen:
        start = x = next(iter(unseen))
        while x in unseen:
            unseen.remove(x)
            x = (x+sign*(k-1))%n
            while x>=s:
                x = (x+sign*(k-1))%n
            x = (x+k-1)%s
        assert x==start
        count += 1
    return count


def main(folder):
    rows = read_rows(folder/"small.csv")
    counts = domain_counts()
    assert counts == Counter({name: v[0] for name,v in rows.items()})
    total = sum(1 for _ in bases(1999))
    for order in ("old","new"):
        rows = read_rows(folder/"coverage.csv")
        chosen = {k:v for k,v in rows.items() if k.startswith("cover_"+order+"_first/")}
        assert sum(v[0] for v in chosen.values())==total
        assert all(n==one for n,one in chosen.values())
        assert chosen["cover_"+order+"_first/outside"]==(0,0)
    rows = read_rows(folder/"diagnostic.txt")
    assert rows["diagnostic/M"] == (1,1) and rows["diagnostic/T"] == (6,3)
    lines = (folder/"diagnostic.txt").read_text().splitlines()
    first_board = [line for line in lines if line.startswith("# ") and " k=2325 " in line]
    assert rows["diagnostic/board"] == (len(first_board),
                                         sum(line.endswith("cycles=1") for line in first_board))
    control = literal(13,21,10), return_count(13,21,10,-1), return_count(13,21,10,1)
    assert control==(1,1,3)
    lifts = 0
    for d,u,g in bases(23):
        h,r = d*g,u*g
        for s in range(g,h):
            original=literal(h+1,h+r,s)
            for lam in (1,2):
                n=h+r+lam*h
                assert literal(h+1,n,s)==return_count(h+1,n,s,-1)==original
                lifts+=1
    print(f"bases k<=401: {sum(1 for _ in bases(401))}")
    print(f"bases k<=1999: {total}")
    print(f"small domain counts matched; both cover selections matched {total} tours")
    print(f"direction control (board,-h,+h): {control}; lifted literal controls: {lifts}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent)
