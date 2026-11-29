#include <cstdint>
#include <iostream>
#include <vector>

// Input rows are (odd k, odd n, prefix s). State (x,d) is a marked cell
// just after the row move, with column x and diagonal d = row-column mod n.
int main() {
    int k,n,s;
    while (std::cin >> k >> n >> s) {
        if (k<3 || k%2==0 || n<=k || n%2==0 || s<1 || s>=n) return 2;
        const uint64_t cells=uint64_t(k)*n;
        std::vector<uint64_t> seen((cells+63)/64);
        uint64_t cycles=0, visited=0;
        for (uint64_t first=0; first<cells; ++first) {
            if ((seen[first/64]>>(first%64))&1) continue;
            int x=first%n, d=first/n;
            uint64_t i=first;
            ++cycles;
            do {
                uint64_t mask=uint64_t(1)<<(i%64);
                if (seen[i/64]&mask) return 3;
                seen[i/64]|=mask;
                ++visited;
                d+=(x<s ? -1 : 1);
                if (d<0) d+=k;
                if (d==k) d=0;
                if (d==0) {
                    d=k-1; x-=k-1;
                    if (x<0) x+=n;
                } else {
                    --d; ++x;
                    if (x==n) x=0;
                }
                i=uint64_t(d)*n+x;
            } while (i!=first);
        }
        if (visited!=cells) return 4;
        std::cout << cycles << '\n';
    }
    return std::cin.eof() ? 0 : 5;
}
