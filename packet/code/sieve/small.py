"""S. Generate the full test domain before applying the older guarantees."""
from collections import Counter
from math import gcd
import subprocess
import sys

from cycles import board, lemma
from rules import band_count, divisor_candidates, divisors, select


def exclusion(h, r, g, u, d, measured, tally):
    primes = [p for p in divisors(u) if p > 1 and len(divisors(p)) == 2 and g%p]
    # For J=0 the premise and the outcome do not depend on z.
    losses = sum(measured((h+r-e)//2) != 1 for e in (1,-1))
    assert losses <= len(primes)
    if len(primes) < 2:
        assert losses < 2
        tally['strict J=0'] += 1
    else:
        tally['non-strict J=0'] += 1
    for z in divisors(d-u)[1:]:
        if z > r or gcd(z,r) != 1:
            continue
        base, powers = 1, [1]
        while (d-u) % (base*z) == 0 and base*z <= r:
            base *= z
            powers.append(base)
            count = len(powers)
            upper = 0
            for p in primes:
                order, residue = 1, z*z % p
                while residue != 1:
                    order += 1
                    residue = (residue*z*z) % p
                upper += (count+order-1)//order
            failed = sum(measured((h+r-sign*b)//2) != 1
                         for b in powers for sign in (1,-1))
            assert failed <= upper
            if upper < 2*count:
                assert failed < 2*count
                tally['strict J>=1'] += 1
            else:
                tally['non-strict J>=1'] += 1


def inspect(h, r, pipe, tally):
    n, g = h+r, gcd(h,r)
    a, b = h-2*r, 3*r-h
    cache = {}

    def measured(s):
        if s not in cache:
            count = lemma(h,n,s)
            assert board(h,n,s) == count
            pipe.write(f'{h} {r} {s} {count}\n')
            cache[s] = count
        return cache[s]

    tally['bases'] += 1
    rows = list(divisor_candidates(h,r))
    lengths = [s for _,_,_,_,s,_ in rows]
    assert len(lengths) == len(set(lengths))
    # Enumerate admissible remainders starting from the other endpoint s.
    reference = set()
    for s in range(r+1,h):
        for level in (n//s,n//s+1):
            w = n-level*s
            if level >= 2 and 1 <= abs(w) <= r and (s-r) % abs(w) == 0:
                reference.add(s)
    assert reference == set(lengths)
    ordered = []
    if b > 0:
        tally['band bases'] += 1
        for e in (-2,-1,1,2):
            assert measured(r+e) == gcd(3,a)
            tally['band four'] += 1
        ordered.append(r+1)
    for level, divisor, sign, q, s, count in rows:
        assert measured(s) == count
        tally[f'div sign {sign}'] += 1
        tally['div tours'] += count == 1
        tally['q=1'] += q == 1
        if level == 2 and gcd(divisor,r) == 1:
            assert count == gcd(r//g,h-sign*divisor)
    ordered += lengths
    if b > 0:
        for f in range(1,a//3+1):
            assert measured(r+f) == band_count(a,b,f)
            tally['all f'] += 1
            tally['3f=a'] += 3*f == a
            if f >= 4 and f & (f-1) == 0:
                tally['doubling'] += 1
                tally['doubling 3f=a'] += 3*f == a
                ordered.append(r+f)
    _, s = select(h,r)
    first = next((v for v in ordered if measured(v) == 1), None)
    assert first == s
    tally['selector tours'] += s is not None
    exclusion(h,r,g,r//g,h//g,measured,tally)
    tally['distinct board lengths'] += len(cache)


if __name__ == '__main__':
    tally = Counter()
    with subprocess.Popen([sys.argv[1]], stdin=subprocess.PIPE, text=True) as physical:
        for h in range(2,401,2):
            for r in range(1,h//2,2):
                g = gcd(h,r)
                if g >= 3 and r//g >= 3:
                    inspect(h,r,physical.stdin,tally)
        physical.stdin.close()
        assert physical.wait() == 0
    for label,count in sorted(tally.items()):
        print(label, count)
