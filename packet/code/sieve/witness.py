"""Return the first prefix in the published census order and count its cycles."""
import argparse
import csv
import hashlib
import io
import sys
from math import gcd

from rules import divisors, old, select


def cycle_count(h, r, s):
    """Apply the five-width formula on [0,h) for a census prefix."""
    if not gcd(h, r) <= s <= h:
        raise ValueError("prefix outside the reduced domain")
    a, b = r, h-r
    while max(a, b) > s:
        if a > b:
            a -= min((a-1)//b, (a-s+b-1)//b)*b
        else:
            b -= min((b-1)//a, (b-s+a-1)//a)*a
    v = h % s
    widths = [v, s-v, s-b, a+b-s, s-a]
    count = 0
    while widths:
        widths = [w for w in widths if w]
        if not widths:
            break
        total = sum(widths)
        left = 0
        for i, width in enumerate(widths):
            if 2*(left+width) > total:
                difference = abs(total-2*left-width)
                if difference:
                    widths[i] %= difference
                else:
                    count += width
                    widths.pop(i)
                break
            left += width
    return count


def recover(h, r, g, rule):
    if rule == 'U':
        return r+1
    if rule == 'natural':
        return (h+g-1)//2
    d = h//g
    m = (h+2*r-1)//(2*r)
    if rule.startswith('L('):
        a, b = (m-1)*r, h-m*r
        widths = (1, 2) if rule == 'L(1,2)' else (
            t for t in divisors(r-abs(a-b)) if 2 < t < g)
        for t in widths:
            for e in (t, -t):
                if (gcd(a, b-2*e) if a>b else gcd(b, a+2*e)) == 1:
                    return m*r+e
    if rule == 'M':
        return 21*((d-2)//6)+15
    if rule == 'T':
        j = (2*(h+r)+3*r)//(6*r)
        for e in (-1, 1):
            s = j*r+e
            w = h+r-3*s
            if r<s<h and 1<=abs(w)<=r and w%2:
                if gcd(w, (r-s if w>0 else s-r)-2*e) == 1:
                    return s
    if rule in ('short', 'tail'):
        offset = (g if rule=='short' else r)-1
        for D in divisors(gcd(h, offset))[1:]:
            if gcd(h, offset+D)==D:
                return offset+D if rule=='short' else h-D+1
    raise ValueError(f"no prefix certified for {(h,r,rule)}")


def witness(h, r):
    g = gcd(h, r)
    if h%2 or not r%2 or not 0<r<h or g<3:
        raise ValueError("expected even h, odd 0<r<h and gcd(h,r)>=3")
    rule = old(h, r, g)
    method = rule
    if rule == 'outside':
        method, s = select(h, r)
    else:
        s = recover(h, r, g, rule)
    if s is None or cycle_count(h, r, s) != 1:
        raise ArithmeticError((h,r,rule,s))
    return h+1,h+r,h,r,rule,method,s,1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=int, nargs='*', metavar='INTEGER')
    parser.add_argument('--census', action='store_true')
    parser.add_argument('--csv', action='store_true', help='emit every census row to stdout')
    args = parser.parse_args()
    columns = ('k','n0','h','r','baseline','first_rule','s','cycles')
    buffer = io.StringIO(newline='')
    writer = csv.writer(buffer, delimiter=',', quotechar='"', doublequote=True,
                        quoting=csv.QUOTE_MINIMAL, lineterminator='\n')

    def serialize(fields):
        buffer.seek(0)
        buffer.truncate()
        writer.writerow(fields)
        return buffer.getvalue().encode('ascii')
    if not args.census:
        if len(args.base)!=2:
            parser.error('supply h and r, or --census')
        h, r = args.base
        if not (2 <= h <= 10000 and h % 2 == 0 and 0 < r < h and r % 2 and gcd(h, r) >= 3):
            parser.error('use a census base: even 2 <= h <= 10000, odd 0 < r < h, gcd(h,r) >= 3')
        sys.stdout.buffer.write(serialize(columns))
        sys.stdout.buffer.write(serialize(witness(h, r)))
        return
    if args.base:
        parser.error('--census takes no base')
    digest = hashlib.sha256()
    total = 0
    if args.csv:
        sys.stdout.buffer.write(serialize(columns))
    for h in range(2,10001,2):
        for r in range(1,h,2):
            if gcd(h,r)<3:
                continue
            data = serialize(witness(h, r))
            digest.update(data)
            if args.csv:
                sys.stdout.buffer.write(data)
            total += 1
    print('verified prefixes',total,'row sha256',digest.hexdigest(),
          file=sys.stderr if args.csv else sys.stdout)


if __name__ == '__main__':
    main()
