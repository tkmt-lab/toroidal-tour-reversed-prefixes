#include <algorithm>
#include <string>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <vector>

using std::gcd;
constexpr int last_h = 30144, last_r = 123;

int mod(int x, int n) { return (x % n + n) % n; }

// Return zero when no inverse exists (all moduli used here exceed one).
int inverse(int x, int n) {
    int a = n, b = mod(x,n), u = 0, v = 1;
    while (b) {
        int q = a/b;
        int c = a-q*b, w = u-q*v;
        a=b; b=c; u=v; v=w;
    }
    return a == 1 ? mod(u,n) : 0;
}

int adjacent(int n, int size, int step) {
    int inv = inverse(step,n);
    if (!inv) return 0;
    if ((size-1)*inv < n) return 1;
    if ((size-1)*(n-inv) < n) return -1;
    return 0;
}

int winning_length(int h, int r, int W, const std::vector<int>& primes, bool half) {
    for (int p : primes) {
        if (p > r) break;
        if (!half && p == 2) continue;
        for (int sign : {-1,1}) {
            int w = half ? W+2*sign*p : sign*p;
            int b = std::abs(w);
            if (b < p || b > r || (h-r)%b == 0) continue;
            int eta = w>0 ? 1 : -1;
            int z = (w-(h-r))/2;
            if (half) {
                int eps = adjacent(b,p,sign*p+eta*z);
                if (eps && (eta*W-r+sign*eps)%p != 0) return (h+r-w)/2;
            } else {
                int eps = adjacent(r,b,z);
                if (eps && (h-r-2*eta*eps)%b != 0) return (h+r-w)/2;
            }
        }
    }
    return 0;
}

int main(int argc, char** argv) {
    bool witnesses = argc==2 && std::string(argv[1])=="--witnesses";
    if (argc!=1 && !witnesses) return 2;
    std::vector<int> primes;
    for (int p=2; p<last_h/2; ++p) {
        bool prime = true;
        for (int q : primes) {
            if (q*q > p) break;
            if (p%q == 0) { prime=false; break; }
        }
        if (prime) primes.push_back(p);
    }
    long total=0, lower=0, width=0, half=0, remaining=0;
    for (int h=2; h<=last_h; h+=2) {
        for (int r=1; 2*r<h; r+=2) {
            if (h==last_h && r>last_r) break;
            int g=gcd(h,r);
            if (g<3 || r/g<3) continue;
            ++total;
            int j=(h+2*r)/(2*r), W=h+r-2*j*r;
            int L=(j-1)*r, larger=std::max(L,L+W);
            bool ok=false;
            for (int e : {-2,-1,1,2})
                if (gcd(larger,W-2*e)==1) ok=true;
            if (ok) { ++lower; continue; }
            int s = winning_length(h,r,W,primes,false);
            if (s) {
                ++width;
                if (witnesses) std::cout << "width " << h << " " << r << " " << s << "\n";
                continue;
            }
            s = winning_length(h,r,W,primes,true);
            if (s) {
                ++half;
                if (witnesses) std::cout << "half " << h << " " << r << " " << s << "\n";
                continue;
            }
            ++remaining;
            std::cout << "residual " << h << " " << r << "\n";
        }
    }
    std::cout << "target_bases " << total << " lower " << lower << " width " << width
              << " half " << half << " residual " << remaining << "\n";
}
