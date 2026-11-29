from bisect import bisect_left
from functools import lru_cache
from math import gcd, isqrt

from cycles import reverse_blocks


def divisors(n):
    small = [v for v in range(1, isqrt(n) + 1) if n % v == 0]
    return small + [n // v for v in reversed(small) if v*v != n]


def divisor_candidates(h, r):
    n = h + r
    for level in range(2, (n - 1) // r + 1):
        delta = n - level*r
        for b in divisors(delta):
            if b > r:
                break
            for sign in (1, -1):
                q, rem = divmod(delta // b - sign, level)
                s = r + b*q
                if rem == 0 and q >= 1 and s < h:
                    yield level, b, sign, q, s, gcd(r, (level - 1)*b*q)


def band_count(a, b, f):
    assert 3*f <= a
    c = (b + 3*f) % (2*f)
    return reverse_blocks(((a - 2*f) % (3*f), c, 2*f-c, f))


def select(h, r):
    assert 3 <= r // gcd(h, r) and 2*r < h
    a, b = h-2*r, 3*r-h
    if b > 0 and a % 3:
        return 'band', r+1
    for level, divisor, sign, q, s, count in divisor_candidates(h, r):
        if count == 1:
            return f'div/{level}/{divisor}/{sign}/{q}', s
    f = 4
    while b > 0 and 3*f <= a:
        if band_count(a, b, f) == 1:
            return f'double/{f}', r+f
        f *= 2
    return 'outside', None


@lru_cache(maxsize=8192)
def ordered_blocks(d, u):
    tails = []
    for j in range(d+u):
        v = j*u % (d+u)
        i = bisect_left(tails, v)
        if i == len(tails):
            tails.append(v)
            if len(tails) == d//2 + 1:
                return True
        else:
            tails[i] = v
    return False


def old(h, r, g):
    # First applicable rule. B1 and the d=2u-2 part of A1 lie in U.
    if 2*r >= h:
        return 'U'
    d, u = h//g, r//g
    if u == 1:
        return 'natural'
    m = (h + 2*r - 1)//(2*r)
    left, right = (m-1)*r, h-m*r

    def lower(e):
        if left > right:
            return gcd(left, right-2*e)
        return gcd(right, left+2*e)

    if any(lower(e) == 1 for e in (1,-1,2,-2)):
        return 'L(1,2)'
    for t in divisors(r-abs(left-right)):
        if 2 < t < g and (lower(t) == 1 or lower(-t) == 1):
            return 'L(div)'
    # The special V displacement divides r-|A-B|=a in its band.
    if g == 7 and u == 3 and d % 330 == 2:
        return 'M'
    j = (2*(h+r) + 3*r)//(6*r)
    if j >= 2 and j != m:
        for e in (-1,1):
            s = j*r+e
            w = h+r-3*s
            if r < s < h and 1 <= abs(w) <= r and w % 2:
                angle = (r-s) if w > 0 else (s-r)
                if gcd(w, angle-2*e) == 1:
                    return 'T'
    for delta in divisors(gcd(h, g-1))[1:]:
        if gcd(h, g-1+delta) == delta:
            return 'short'
    for delta in divisors(gcd(h, r-1))[1:]:
        if gcd(h, r-1+delta) == delta:
            return 'tail'
    if ordered_blocks(d, u):
        return 'published5.4'
    # The finite published k-lists are entirely below this bound. This
    # guard requires independent prior coverage there, even at gaps in a list.
    assert h+1 > 245 and h+r < h*(h-1)
    return 'outside'
