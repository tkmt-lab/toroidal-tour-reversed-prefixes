"""Reconstruct both progressions and walk all requested physical board paths."""
import csv
from math import gcd, lcm

from cycles import board
from rules import divisors

FOUR = (1, -1, 2, -2)


def odd_part(v):
    return v // (v & -v)


def progression(depth, g, outside):
    z = lcm(*(g+2*e for e in FOUR), odd_part(g-1), odd_part(3*g-1))
    w = lcm(*(abs((6*i-1)*g-2*e) for i in range(-depth,depth+1)
              if i for e in FOUR))
    b = (6*depth+5)*g-2
    half = (3*g+1)//2
    congruences = [(12,1), (z,0), (w,-5*pow(6,-1,w)),
                   (b,depth-2*pow(3*g,-1,b)),
                   (half, -pow(3,-1,half) if outside else 0)]
    residue, period = 0, 1
    for modulus, a in congruences:
        common = gcd(modulus, period)
        if (a-residue) % common:
            return None
        reduced = modulus//common
        step = ((a-residue)//common * pow(period//common, -1, reduced)) % reduced
        residue += period * step
        period *= reduced
    if residue < 3*depth+20:
        residue += ((3*depth+20-residue+period-1)//period)*period
    assert all((residue-a) % m == period % m == 0 for m,a in congruences)
    return residue, period


def main():
    with open('obstruction.csv', 'w') as out:
        log = csv.writer(out, lineterminator='\n')
        log.writerow(('L','branch','test','i','e','s','cycles'))
        for depth in (1,2,3):
            g = 15
            while not all(progression(depth,g,v) for v in (False,True)):
                g += 24  # 3|g, g=7 mod 8
            for outside in (False,True):
                q, period = progression(depth,g,outside)
                h, r, m = g*(6*q+2), 3*g, q+1
                n = h+r
                branch = 'outside' if outside else 'H1'
                displacements = [sign*t for t in divisors(2*g) if t < g for sign in (1,-1)]

                def record(name, i, e, s):
                    c = board(h,n,s)
                    log.writerow((depth,branch,name,i,e,s,c))
                    return c

                window = []
                for i in range(-depth,depth+1):
                    for e in displacements:
                        s = (m-i)*r+e
                        c = record('window',i,e,s)
                        assert c > 1 and r < s < h
                        if e in FOUR:
                            expected = g+2*e if i == 0 else abs(n-2*s)-r+gcd(r,s-h)
                            assert c == expected
                        else:
                            assert c >= gcd(g,e)
                        window.append(c)
                s = (m-depth-1)*r+1
                assert record('next',depth+1,1,s) == 1
                for i in (depth+1, -depth-1):
                    for e in displacements:
                        if (i,e) != (depth+1,1):
                            record('same_depth',i,e,(m-i)*r+e)
                j = (2*q+1)//3
                for e in (-1,1):
                    c = record('T',m-j,e,j*r+e)
                    assert c == gcd(2*g-3*e,2*g*q) > 1
                tail = record('tail','','',h-1)
                assert (tail != 1) == outside
                assert gcd(h,g-1) == 2 and gcd(h,r-1) == 4
                print(depth,branch,'g',g,'q',q,'period',period,'k',h+1,'n',n,'window',len(window),
                      'min',min(window),'max',max(window),'next',1,'tail',tail)


if __name__ == '__main__':
    main()
