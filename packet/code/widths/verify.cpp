// C++17. All coordinates and ranks start at zero. See REPORT.md for the cut.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>

using Vec = std::vector<int>;
using Mask = std::vector<unsigned char>;
using Five = std::array<int,5>;

struct Count {
    int cycles = 0;
    int cells = 0;
};

Count walk(const Vec& next, const Vec& length = {}) {
    Mask used(next.size());
    Count count;
    for (int i = 0; i < int(next.size()); ++i) {
        if (used[i]) continue;
        ++count.cycles;
        int x = i;
        while (!used.at(x)) {
            used[x] = 1;
            count.cells += length.empty() ? 1 : length[x];
            x = next[x];
        }
        if (x != i) throw std::logic_error("nonpermutation");
    }
    return count;
}

// Direct board traces. A cell is indexed just after its horizontal move.
// Build the two physical successors by sorting filled cells in every row and
// column. A run only schedules simultaneous copies to consecutive addresses:
// each ordinary board edge transports one trace ID, including for large k.
struct Run { int src, dst, width; };
struct Plan {
    std::vector<Run> regular;
    int jump_src = -1;
    int jump_col = -1;
};
class Board {
    int n, k, h;
    std::vector<std::array<Plan,2>> plans;
public:
    Board(int size, int diagonals) : n(size), k(diagonals), h(k-1), plans(n) {
        std::vector<Vec> rows(n), cols(n);
        for (int r = 0; r < n; ++r) for (int c = 0; c < n; ++c) {
            int d = (r-c+n)%n;
            if (d < k) {
                int cell = c*k+d;
                rows[r].push_back(cell);
                cols[c].push_back(cell);
            }
        }
        Vec right(n*k);
        for (const Vec& row : rows) for (int i = 0; i < k; ++i)
            right[row[i]] = row[(i+1)%k];
        for (int c = 0; c < n; ++c) for (int sign = 0; sign < 2; ++sign) {
            Plan& plan = plans[c][sign];
            Vec target(k);
            for (int i = 0; i < k; ++i) {
                int cell = cols[c][i];
                int vertical = cols[c][(i+(sign ? k-1 : 1))%k];
                target[cell%k] = right[vertical];
            }
            for (int d = 0; d < k; ++d) {
                int dd = target[d]%k, cc = target[d]/k;
                if (dd == h) {
                    if (plan.jump_src != -1) throw std::logic_error("duplicate landing");
                    plan.jump_src = d;
                    plan.jump_col = cc;
                } else {
                    if (cc != (c+1)%n) throw std::logic_error("unexpected regular edge");
                    auto& runs = plan.regular;
                    if (!runs.empty() && runs.back().src+runs.back().width == d
                        && runs.back().dst+runs.back().width == dd)
                        ++runs.back().width;
                    else runs.push_back({d,dd,1});
                }
            }
            if (plan.jump_src < 0) throw std::logic_error("missing landing");
        }
    }
    Count trace(const Mask& reverse) const {
        Vec current(k), following(k), next(h+n), length(h+n);
        std::iota(current.begin(),current.end(),0);
        auto close = [&](int start, int target, int after) {
            next[start] = target;
            length[start] = after-std::max(0,start-h);
        };
        for (int c = 0; c < n; ++c) {
            current[h] = h+c;
            const Plan& plan = plans[c][reverse[c]];
            for (Run r : plan.regular)
                std::copy_n(current.data()+r.src,r.width,following.data()+r.dst);
            close(current[plan.jump_src],h+plan.jump_col,c+1);
            current.swap(following);
        }
        for (int d = 0; d < h; ++d) close(current[d],d,n);
        return walk(next,length);
    }
};

// Literal (row,column) torus, row move first. Scanning past blanks here avoids
// importing the diagonal update or the section from Board.
Count literal(const Mask& reverse, int k) {
    int n = reverse.size();
    Vec next(n*k);
    auto offset = [n](int r, int c) {return (r-c+n)%n;};
    for (int c = 0; c < n; ++c) {
        for (int d = 0; d < k; ++d) {
            int r = (c+d)%n, cc = c;
            do { if (++cc == n) cc = 0; } while (offset(r,cc) >= k);
            int rr = r;
            do { rr = (rr+(reverse[cc] ? n-1 : 1))%n; } while (offset(rr,cc) >= k);
            next[c*k+d] = cc*k+offset(rr,cc);
        }
    }
    return walk(next);
}

// Lemma 4.9, positive first return to the chosen columns under -h.
struct Return {
    Vec first, product;
    int cycles;
};
Return lemma(const Mask& selected, int h) {
    int n = selected.size();
    Vec rank(n,-1), columns;
    for (int c = 0; c < n; ++c) if (selected[c]) {
        rank[c] = columns.size();
        columns.push_back(c);
    }
    Return ret;
    int s = columns.size();
    for (int c : columns) {
        do {
            c -= h;
            if (c < 0) c += n;
        } while (rank[c] < 0);
        ret.first.push_back(rank[c]);
        ret.product.push_back((rank[c]+h)%s);
    }
    ret.cycles = walk(ret.product).cycles;
    return ret;
}

int pieces(const Vec& f) {
    int count = 1;
    for (int i = 1; i < int(f.size()); ++i) count += f[i] != f[i-1]+1;
    return count;
}

struct Window {
    int a, b, p, q, t;
};
Window induce(int n, int h, int s) {
    int a = n-h, b = h;
    while (std::max(a,b) > s) {
        if (a > b) a -= b;
        else b -= a;
    }
    return {a,b,s-a,a+b-s,s-b};
}

int Q(Five w) {
    int answer = 0;
    for (;;) {
        int total = std::accumulate(w.begin(),w.end(),0);
        if (!total) return answer;
        int left = 0;
        for (int& middle : w) {
            if (2*(left+middle) > total) {
                int shift = std::abs(total-middle-2*left);
                if (shift) middle %= shift;
                else {
                    answer += middle;
                    middle = 0;
                }
                break;
            }
            left += middle;
        }
    }
}

struct Stats {
    long long cases = 0, fails = 0, tours = 0, literals = 0;
    int max_first = 0, max_product = 0;
    int nf = 0, sf = 0, np = 0, sp = 0;
    void record(bool ok, int cycles, bool full, int n, int s,
                int first = 0, int product = 0) {
        ++cases;
        fails += !ok;
        tours += cycles == 1;
        literals += full;
        if (first > max_first) {max_first = first; nf = n; sf = s;}
        if (product > max_product) {max_product = product; np = n; sp = s;}
    }
    void print(int k, const char* claim) const {
        std::cout << k << ',' << claim << ',' << cases << ',' << fails << ','
                  << tours << ',' << literals << ',' << max_first << ',' << nf
                  << ',' << sf << ',' << max_product << ',' << np << ',' << sp << '\n';
    }
};

bool test_k(int k) {
    Stats A,B,H,C,lifts,square;
    int h = k-1;
    for (int n = k; n <= 3*h-1; n += 2) {
        bool lift = n > 2*h+1;
        bool base = n > k && !lift;
        Stats& window = lift ? lifts : (base ? B : square);
        int r = n%h, g = std::gcd(n,h), d = h/g;
        Board physical(n,k);
        Mask prefix(n);
        int lo = lift ? n-h : g, hi = lift ? 2*h : n-1;
        std::fill_n(prefix.begin(),lo-1,1);
        for (int s = lo; s <= hi; ++s) {
            prefix[s-1] = 1;
            Count direct = physical.trace(prefix);
            Return ret = lemma(prefix,h);
            int delta = s-g;
            bool isA = delta >= 1 && delta < g && std::gcd(s,h) == delta+1;
            bool full = k <= 19 || isA;
            bool ok = direct.cells == n*k && direct.cycles == ret.cycles;
            if (full) {
                Count raw = literal(prefix,k);
                ok &= raw.cells == direct.cells && raw.cycles == direct.cycles;
            }
            if (isA) A.record(ok && direct.cycles == 1,direct.cycles,full,n,s);
            if (base && s < h) {
                int D = h-s+1;
                if (h%D == 0 && (r-1)%D == 0)
                    H.record(ok && direct.cycles == std::gcd(h,r+D-1)-D+1,
                             direct.cycles,full,n,s);
            }
            Window w = induce(n,h,s);
            int v = h%s;
            bool pointwise = true;
            for (int x = 0; x < s; ++x) {
                int dx = x < w.p ? w.a : (x < w.p+w.q ? w.a-w.b : -w.b);
                pointwise &= ret.first[x] == x+dx;
            }
            int f = pieces(ret.first), p = pieces(ret.product);
            bool pass = ok && pointwise && f <= 3 && p <= 4 &&
                        Q({v,s-v,w.t,w.q,w.p}) == direct.cycles;
            if (s >= h) pass &= direct.cycles == s-h+std::gcd(h,n-s);
            window.record(pass,direct.cycles,full,n,s,f,p);
            if (!pass || (isA && direct.cycles != 1))
                std::cerr << "prefix failure k,n,s=" << k << ',' << n << ',' << s << '\n';
        }
        if (base && g >= 3 && r == h-g && d >= 4) {
            Mask E(n);
            bool dense = g%3 == 0;
            int blocks = dense ? d-1 : d/2-1, stride = dense ? 1 : 2;
            int partial = dense ? 1 : (g+1)/2;
            for (int j = 0; j <= blocks; ++j)
                std::fill_n(E.begin()+j*stride*g, j == blocks ? partial : g, 1);
            Count direct = physical.trace(E), raw = literal(E,k);
            Return ret = lemma(E,h);
            int s = blocks*g+partial;
            C.record(direct.cells == n*k && raw.cells == n*k && raw.cycles == 1
                     && direct.cycles == 1 && ret.cycles == 1, direct.cycles,true,n,s);
        }
    }
    A.print(k,"A"); B.print(k,"B"); H.print(k,"B-tail"); C.print(k,"C");
    lifts.print(k,"B-lift"); square.print(k,"B-square");
    return A.fails+B.fails+H.fails+C.fails+lifts.fails+square.fails == 0;
}

int main(int argc, char** argv) {
    if (argc != 3) return 2;
    int lo = std::stoi(argv[1]), hi = std::stoi(argv[2]);
    if (lo < 3 || lo%2 == 0 || hi%2 == 0 || hi < lo) return 2;
    bool ok = true;
    std::cout << "k,claim,cases,mismatches,tours,literal,max_first,n_first,s_first,"
                 "max_product,n_product,s_product\n";
    for (int k = lo; k <= hi; k += 2) ok &= test_k(k);
    return ok ? 0 : 1;
}
