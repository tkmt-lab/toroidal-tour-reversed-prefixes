// g++ -std=c++17 -Wall -Wextra -O3 verify.cpp -o verify
#include <algorithm>
#include <array>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>

struct Orbits {
    int count = 0;
    int first_length = 0;
};

// Count all cycles and reject any path entering a previously processed cycle.
Orbits trace(const std::vector<int>& next) {
    Orbits result;
    std::vector<unsigned char> seen(next.size());
    for (int start = 0; start < int(next.size()); ++start) {
        if (seen[start]) continue;
        int cell = start, length = 0;
        while (!seen[cell]) {
            seen[cell] = true;
            cell = next[cell];
            ++length;
        }
        if (cell != start) throw std::logic_error("map is not a permutation");
        if (start == 0) result.first_length = length;
        ++result.count;
    }
    return result;
}

// Cell ID = column*k + ((row-column) mod n). Each row is listed from its
// leftmost filled position on the torus, each column from its diagonal cell.
class Board {
    int n, k;
    std::vector<int> right;
public:
    Board(int size, int diagonals) : n(size), k(diagonals), right(n*k) {
        for (int row = 0; row < n; ++row) {
            int col = (row - k + 1 + n) % n;
            int first = col*k + k-1;
            int prev = first;
            for (int offset = k-2; offset >= 0; --offset) {
                if (++col == n) col = 0;
                int cell = col*k + offset;
                right[prev] = cell;
                prev = cell;
            }
            right[prev] = first;
        }
    }

    Orbits run(int s) const {
        std::vector<int> vertical(n*k), move(n*k);
        for (int col = 0; col < n; ++col) {
            int base = col*k;
            for (int d = 0; d < k; ++d) {
                int next = col < s ? d-1 : d+1;
                if (next < 0) next = k-1;
                if (next == k) next = 0;
                vertical[base+d] = base+next;
            }
        }
        for (int cell = 0; cell < n*k; ++cell) move[cell] = vertical[right[cell]];
        return trace(move);
    }
};

// Costa–Dalai–Pasotti, Lemma 4.9. Ranks of the prefix are its 0-based columns.
int lemma_cycles(int n, int k, int s) {
    std::vector<int> next(s);
    for (int e = 0; e < s; ++e) {
        int column = e;
        do {
            column -= k-1;
            if (column < 0) column += n;
        } while (column >= s);
        next[e] = (column + k-1) % s;
    }
    return trace(next).count;
}

// Exchange entire integer blocks in reverse order, keeping each block increasing.
int exchange_cycles(std::array<int,5> widths) {
    int size = std::accumulate(widths.begin(), widths.end(), 0);
    std::vector<int> next(size);
    int src = 0, dst = size;
    for (int width : widths) {
        dst -= width;
        for (int i = 0; i < width; ++i) next[src+i] = dst+i;
        src += width;
    }
    return trace(next).count;
}

bool short_intervals() {
    std::cout << "k\tn\tg\tdelta\tboard_cycles\tfirst_length\treturn_cycles\tQ\n";
    bool ok = true;
    for (int k = 3; k <= 401; k += 2) {
        for (int n = k; n <= 2*k-1; n += 2) {
            Board board(n,k);
            int g = std::gcd(n,k-1);
            for (int delta = 0; delta < g && g+delta < n; ++delta) {
                int s = g+delta, r = (k-1) % s;
                Orbits b = board.run(s);
                int l = lemma_cycles(n,k,s);
                int q = exchange_cycles({r,s-r,delta,g-delta,delta});
                ok &= b.count == l && l == q && (q == 1) == (b.first_length == n*k);
                std::cout << k << '\t' << n << '\t' << g << '\t' << delta << '\t'
                          << b.count << '\t' << b.first_length << '\t' << l << '\t' << q << '\n';
            }
        }
    }
    return ok;
}

bool family() {
    std::cout << "g\tB\th\tk\tn\ts\trole\tboard_cycles\tfirst_length\tcells\n";
    bool ok = true;
    for (int g : {3,5,7}) {
        for (int B : {0,1,2,3}) {
            int period = 2;
            for (int s = g; s <= g+B; ++s) period = std::lcm(period,s);
            int h0 = period;
            while (h0 < 2*(g+B+1)) h0 += period;
            for (int h : {h0,2*h0}) {
                int k = h+1, n = h+g;
                Board board(n,k);
                auto check = [&](int s, bool witness) {
                    Orbits b = board.run(s);
                    std::cout << g << '\t' << B << '\t' << h << '\t' << k << '\t' << n
                              << '\t' << s << '\t' << (witness ? "witness" : "window")
                              << '\t' << b.count << '\t' << b.first_length << '\t' << n*k << '\n';
                    ok &= b.count == (witness ? 1 : g) && (b.first_length == n*k) == witness;
                };
                for (int s = g; s <= g+B; ++s) check(s,false);
                check(h/2+(g-1)/2,true);
            }
        }
    }
    return ok;
}

int main(int argc, char** argv) {
    if (argc == 2 && std::string(argv[1]) == "short") return short_intervals() ? 0 : 1;
    if (argc == 2 && std::string(argv[1]) == "family") return family() ? 0 : 1;
    std::cerr << "usage: verify short|family\n";
    return 2;
}
