from math import gcd, prod

from cycles import board, lemma
from rules import band_count, divisor_candidates, select


def check(h,r,s):
    c = board(h,h+r,s)
    if h < 100000:
        assert c == lemma(h,h+r,s)
    return c


def signed(g,d,u,divs):
    h,r = g*d, g*u
    return [check(h,r,(h+r-e*b)//2) for b in divs for e in (1,-1)]


def main():
    print('strict equality', signed(7,248,45,[1,29]))
    h,r = 216,105
    print('both signs fail',signed(3,72,35,[1]))
    assert (2,37,1,1,142,1) in divisor_candidates(h,r)
    print('q=1', check(h,r,142), 'q=0', check(h,r,r))
    full = []
    closed = 0
    for residue in range(0,192,6):
        a = 192+residue
        remaining = set(range(1,128,2))
        for f in (4,8,16,32,64):
            remaining = {b for b in remaining if band_count(a,b,f) != 1}
            if residue == 114:
                print('A=114', f, sorted({b%(2*f) for b in remaining}))
        closed += 64-len(remaining)
        if not remaining:
            full.append(residue)
    print('residue pairs', closed, 2048-closed, full)

    for k,n in [(84477,97671),(35593,50607),(16636633,23198187)]:
        h,r = k-1,n-k+1
        rule,s = select(h,r)
        print(k,n,rule,s,check(h,r,s))
    for k,n,depth,offsets in [(2885,3339,1,[-1]),(30217,30411,1,[1,-1,2,-2]),
                              (66137,70651,1,[1,-1,2,-2]),(66137,70651,2,[2])]:
        h,r = k-1,n-k+1
        j = (h+2*r-1)//(2*r)-depth
        print('below', k,depth, [check(h,r,j*r+e) for e in offsets])
    p = 204992129276839
    factors = [2,3,3,23,223711,2213347]
    from math import isqrt
    assert prod(factors) == p-1 and pow(11,p-1,p) == 1
    for v in set(factors):
        assert all(v%i for i in range(2,isqrt(v)+1))
        assert pow(11,(p-1)//v,p) != 1
    u = 9*p-46
    h,r = 3*(2*u+46),3*u
    print('finite cutoff', [check(h,r,r+f) for f in (4,8,16,32,10)])
    # The only potentially coprime divisors at level 2 are 1 and p.
    assert h-r == 27*p and gcd(r,p) == 1
    print('cutoff signed divisors', [check(h,r,(h+r-e*b)//2)
                                      for b in (1,p) for e in (1,-1)])
    # Sign reversal in the first return gives the wrong answer on this board.
    h,n,s = 12,21,10
    from cycles import cycles
    wrong = []
    for x in range(s):
        y = (x+h)%n
        while y >= s:
            y = (y+h)%n
        wrong.append((y+h)%s)
    print('step sign control', board(h,n,s),lemma(h,n,s),cycles(wrong))
    assert board(h,n,s) == lemma(h,n,s) == 1 and cycles(wrong) == 3


if __name__ == '__main__':
    main()
