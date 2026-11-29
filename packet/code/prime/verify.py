"""Run from this directory with Python 3 and the compiled board and prefix programs."""
from collections import Counter, defaultdict
from math import gcd, isqrt, lcm
import subprocess


def primes(n):
    return [p for p in range(2, n + 1) if all(p % d for d in range(2, isqrt(p) + 1))]


def cycles(perm):
    pending = set(range(len(perm)))
    assert set(perm) == pending
    count = 0
    while pending:
        first = x = next(iter(pending))
        while x in pending:
            pending.remove(x)
            x = perm[x]
        assert x == first
        count += 1
    return count


def board(rows):
    payload = ''.join(f'{k} {n} {s}\n' for k, n, s in rows)
    counts = subprocess.run(['./board'], input=payload, text=True, capture_output=True, check=True)
    result = list(map(int, counts.stdout.splitlines()))
    assert len(rows) == len(result)
    return result


def exchange_cycles(bands):
    """Count cycles of integer interval translations (domain start, image start, length)."""
    def order(key):
        ids = sorted(range(len(bands)), key=lambda i: bands[i][key])
        cursor = 0
        for i in ids:
            assert bands[i][key] == cursor
            cursor += bands[i][2]
        return ids

    top, bottom = order(0), order(1)
    length = [n for _, _, n in bands]
    count = 0
    while top:
        a, b = top[-1], bottom[-1]
        if a == b:
            count += length[a]
            top.pop()
            bottom.pop()
            continue
        if length[a] >= length[b]:
            winner, loser, fixed, moving = a, b, top, bottom
        else:
            winner, loser, fixed, moving = b, a, bottom, top
        i = moving.index(winner) + 1
        # One full round moves every label to the right of the winner once.
        period = sum(length[label] for label in moving[i:])
        rounds = (length[winner] - 1) // period
        if rounds:
            length[winner] -= rounds * period
            continue
        length[winner] -= length[loser]
        moving.insert(i, moving.pop())
        if length[winner] == 0:
            fixed.pop()
            moving.remove(winner)
    return count


def compressed(h, r, s):
    """First-return on the board section of pack §1. No prime or visit-order input."""
    assert gcd(h, r) <= s <= h
    if s < r:
        images = []
        for x in range(s):
            y = (x-h) % r
            while y >= s:
                y = (y-h) % r
            images.append((y+h) % s)
        return cycles(images)
    # Until the first wrap in h, the column moves by +r. On wrapping
    # it enters [0,r) and has residue x-h mod r.
    start = s-r
    split = start + (h-start) % r
    cuts = sorted({0, start, split, s})
    bands = []
    for x, end in zip(cuts, cuts[1:]):
        y = x+r if x < start else (x-h) % r
        image = (y+h) % s
        first = min(end-x, s-image)
        bands.append((x, image, first))
        if x+first < end:
            bands.append((x+first, 0, end-x-first))
    return exchange_cycles(bands)


def visit(r, z, b):
    # Read the actual visits along +z, including every nonempty orbit.
    unseen = set(range(r))
    successor = [-1] * b
    while unseen:
        x = next(iter(unseen))
        trace = []
        while x in unseen:
            unseen.remove(x)
            if x < b:
                trace.append(x)
            x = (x+z) % r
        for i, x in enumerate(trace):
            successor[x] = trace[(i+1) % len(trace)]
    assert sorted(successor) == list(range(b))
    return successor


def omega(n):
    factors = 0
    for i in range(2, isqrt(n)+1):
        if n % i == 0:
            factors += 1
            while n % i == 0:
                n //= i
    return factors + (n > 1)


def small():
    stats = Counter()
    rows, theory = [], []
    for h in range(2, 301, 2):
        for r in range(1, h//2, 2):
            g = gcd(h, r)
            if g < 3 or r//g < 3:
                continue
            stats['bases'] += 1
            H = h-r
            for b in primes(r)[1:]:
                if H % b == 0:
                    continue
                for eta in (-1, 1):
                    s = (h+r-eta*b)//2
                    z, A = r-s, eta*(r-s)
                    D = gcd(r, z)
                    V = visit(r, z, b)
                    prediction = max(D-b, 0) + cycles([V[(i+A) % b] for i in range(b)])
                    q = None
                    if D == 1:
                        stats['unit'] += 1
                        steps = {(y-x) % b for x, y in enumerate(V)}
                        u = pow(z, -1, r)
                        matches = []
                        for a in range(1, b):
                            step = pow(a, -1, b)
                            delta = b*u-a*r
                            if step*delta > -r and (b-step)*delta < r:
                                matches.append(step)
                                assert a in (b*u//r, b*u//r+1)
                        assert matches == (list(steps) if len(steps) == 1 else [])
                        if matches:
                            q, = matches
                            assert prediction == gcd(b, H-2*eta*q)
                    two = D == b-2 and D > 1
                    if two:
                        v = pow(A, -1, b)
                        assert prediction == (1 if 3*min(v, b-v) < b else 3)
                    rows.append((h+1, h+r, s))
                    theory.append((prediction, eta, b, q, two))
    failures = defaultdict(set)
    for row, direct, (prediction, eta, b, q, two) in zip(rows, board(rows), theory):
        k, n, s = row
        h = k-1
        r = n-h
        assert direct == prediction == compressed(h, r, s), (row, direct, prediction)
        if q is not None:
            ell = min(q, b-q)
            group = (h, r, eta, ell)
            failures[group]
            if direct > 1:
                failures[group].add(b)
                assert (h-r-2*eta*q) % b == 0
            stats['P1 single' if direct == 1 else 'P1 multiple'] += 1
            stats['P1 adjacent' if ell == 1 else 'P1 other'] += 1
        if two:
            stats[f'P2 cycles={direct}'] += 1
    for (h, r, eta, ell), failed in failures.items():
        assert len(failed) <= omega(abs((h-r)**2-4*ell**2))
    print('small', dict(sorted(stats.items())), 'eligible', len(rows), 'bound groups', len(failures))
    print('small cells traversed', sum(k*n for k,n,s in rows))


def J(modulus, width, step):
    if gcd(modulus, step) == 1:
        u = pow(step, -1, modulus)
        for eps in (1, -1):
            if (width-1)*(eps*u % modulus) < modulus:
                return eps
    return 0


def families(h, r):
    n = h+r
    j = (n+r)//(2*r)
    W = n-2*j*r
    out = {'width': [], 'half': []}
    for p in primes(r):
        for sign in (-1, 1):
            if p > 2 and (h-r) % p:
                s = (n-sign*p)//2
                eps = J(r, p, r-s)
                if eps:
                    out['width'].append((s, p, sign*p, eps))
            t = sign*p
            w = W+2*t
            s = j*r-t
            if p <= abs(w) <= r and (h-r) % abs(w):
                eps = J(abs(w), p, t+(1 if w>0 else -1)*(r-s))
                if eps:
                    out['half'].append((s, p, w, eps))
    return out


def large():
    h, r = 30144, 123
    entries = families(h,r)
    targets = sorted({v[0] for group in entries.values() for v in group})
    counts = board([(h+1,h+r,s) for s in targets+[5,9,15133]])
    assert counts == [compressed(h,r,s) for s in targets+[5,9,15133]]
    print('minimal', entries, 's:cycles', list(zip(targets+[5,9,15133], counts)))
    assert entries == {'width': [(15130,7,7,-1),(15128,11,11,1)], 'half': [(15124,5,19,-1)]}
    assert counts == [5,11,7,1,9,1]
    j = (2*(h+r)+3*r)//(6*r)
    old_T = [(j*r+e, compressed(h,r,j*r+e)) for e in (-1,1)]
    assert old_T == [(10085,11),(10087,5)]
    print('minimal old T', old_T)
    print('minimal old lower e=-2,-1,1,2', [gcd(15015,9-2*e) for e in (-2,-1,1,2)])
    r = 231
    period = lcm(*range(1, 2*r+1))
    print('M0', period)
    image = []
    for x in range(9):
        y = (x-28) % r
        while y >= 9:
            y = (y-28) % r
        image.append((y+28) % 9)
    assert cycles(image) == 1
    print('sequence nine images', image)
    for i in (1,2,3):
        h = 28+2*r*i*period
        entries = families(h,r)
        rows = [(w,eps,compressed(h,r,s)) for s,p,w,eps in entries['width']]
        assert sorted(rows) == [(-3,1,3),(3,-1,3),(5,1,5)] and not entries['half']
        c = compressed(h,r,9)
        assert c == 1
        print('m/M0', i, 'width (w,eps,cycles)', rows, 'half', len(entries['half']), 's=9', c)



def controls():
    # Literal row/column lists independently check the diagonal-coordinate walker.
    k, n = 7, 9
    cells = [(i,j) for i in range(n) for j in range(n) if (i-j) % n < k]
    index = {point: idx for idx, point in enumerate(cells)}
    rows = [[j for row,j in cells if row == i] for i in range(n)]
    cols = [[i for i,c in cells if c == j] for j in range(n)]
    counts = []
    for s in range(1,n):
        perm = []
        for i,j in cells:
            row = rows[i]
            col = row[(row.index(j)+1) % k]
            ordered = cols[col]
            dest = ordered[(ordered.index(i)+(-1 if col<s else 1)) % k]
            perm.append(index[dest,col])
        counts.append(cycles(perm))
    assert board([(k,n,s) for s in range(1,n)]) == counts
    assert any(c != 1 for c in counts) and 1 in counts
    # A wrong sign in P1 must be detectable in the admissible small range.
    for h in range(2,301,2):
        for r in range(1,h//2,2):
            g = gcd(h,r)
            if g < 3 or r//g < 3:
                continue
            for b in primes(r)[1:]:
                if (h-r) % b == 0:
                    continue
                for eta in (-1,1):
                    s = (h+r-eta*b)//2
                    z = r-s
                    if gcd(r,z) != 1:
                        continue
                    steps = {(y-x) % b for x,y in enumerate(visit(r,z,b))}
                    if len(steps) == 1:
                        q, = steps
                        wrong = gcd(b,h-r+2*eta*q)
                        if wrong != gcd(b,h-r-2*eta*q):
                            actual, = board([(h+1,h+r,s)])
                            assert actual != wrong
                            print('controls literal', counts, 'reversed sign rejected',
                                  (h+1,h+r,s), 'actual', actual, 'wrong', wrong)
                            return
    raise AssertionError('sign control did not discriminate')


def minimality():
    res = subprocess.run(['./prefix','--witnesses'], text=True, capture_output=True, check=True)
    verified = Counter()
    unresolved = []
    for line in res.stdout.splitlines():
        label, *fields = line.split()
        if label == 'target_bases':
            print(line)
            continue
        h,r = map(int, fields[:2])
        if label in ('width','half'):
            s = int(fields[2])
            n = h+r
            j = (n+r)//(2*r)
            w = n-2*s
            b = abs(w)
            eta = 1 if w>0 else -1
            assert 1 < b <= r and (h-r) % b
            if label == 'width':
                p = b
                assert p % 2 and J(r,p,r-s)
            else:
                t = j*r-s
                p = abs(t)
                assert p <= b and J(b,p,t+eta*(r-s))
            assert p >= 2 and all(p % d for d in range(2,isqrt(p)+1))
            assert compressed(h,r,s) == 1
            verified[label] += 1
            continue
        assert label == 'residual'
        g = gcd(h,r)
        if gcd(h,g+1) == 2:
            tag, D, s = 'short', 2, g+1
        else:
            divisors = [d for d in range(2,gcd(h,r-1)+1)
                        if h%d == 0 and (r-1)%d == 0 and gcd(h,r+d-1) == d]
            if not divisors:
                unresolved.append((h+1,h+r))
                continue
            D = divisors[0]
            tag, s = 'tail', h-D+1
        assert compressed(h,r,s) == 1
        print('old', h+1,h+r, tag, D, 's',s)
        verified[tag] += 1
    assert unresolved == [(30145,30267)]
    print('prefix witnesses',dict(verified),'remaining',unresolved)


if __name__ == '__main__':
    controls()
    minimality()
    small()
    large()
    print('PASS')
