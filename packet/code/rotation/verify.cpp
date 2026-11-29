#include <algorithm>
#include <array>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <optional>
#include <stdexcept>
#include <tuple>
#include <vector>

using std::vector;

int mod(int x, int n) {
    int rem = x % n;
    return rem < 0 ? rem + n : rem;
}

// Build the physical board once per base. IDs follow rows, columns increase
// within each row, and each column list is in increasing row order.
class Board {
    vector<int> up, down, arrival_column;

public:
    Board(int n, int k) {
        vector<vector<int>> rows(n), columns(n);
        int count = 0;
        for (int i = 0; i < n; ++i) {
            for (int j = 0; j < n; ++j) {
                if (mod(i - j, n) < k) {
                    rows[i].push_back(count);
                    columns[j].push_back(count++);
                }
            }
        }
        vector<int> right(count), above(count), below(count), column(count);
        for (int c = 0; c < n; ++c) {
            if (int(rows[c].size()) != k || int(columns[c].size()) != k)
                throw std::logic_error("incorrect line length");
            for (int a = 0; a < k; ++a) {
                right[rows[c][a]] = rows[c][(a + 1) % k];
                int id = columns[c][a];
                above[id] = columns[c][mod(a - 1, k)];
                below[id] = columns[c][(a + 1) % k];
                column[id] = c;
            }
        }
        for (int next : right) {
            up.push_back(above[next]);
            down.push_back(below[next]);
            arrival_column.push_back(column[next]);
        }
    }

    int cycles(int s) const {
        vector<int> next(up.size());
        for (size_t i = 0; i < up.size(); ++i)
            next[i] = arrival_column[i] < s ? up[i] : down[i];
        vector<bool> visited(next.size());
        int count = 0;
        for (int i = 0; i < int(next.size()); ++i) {
            if (visited[i]) continue;
            ++count;
            int x = i;
            do {
                if (visited[x]) throw std::logic_error("board is not a permutation");
                visited[x] = true;
                x = next[x];
            } while (x != i);
        }
        return count;
    }
};

// Count connected components of the reduced permutation by joining its edges.
int product_cycles(int r, int b, int z, int A) {
    vector<int> parent(r);
    std::iota(parent.begin(), parent.end(), 0);
    auto root = [&](int x) {
        while (parent[x] != x) {
            parent[x] = parent[parent[x]];
            x = parent[x];
        }
        return x;
    };
    int count = r;
    for (int x = 0; x < r; ++x) {
        int local = (x < b) ? mod(x + A, b) : x;
        int from = root(x), to = root(mod(local + z, r));
        if (from != to) {
            parent[from] = to;
            --count;
        }
    }
    return count;
}

int inverse_order(int n, int width, int stride) {
    if (std::gcd(n, stride) != 1) return 0;
    int m = 1;
    while (mod(stride * m, n) != 1) ++m;
    for (int sign : {1, -1})
        if ((width - 1) * mod(sign * m, n) < n) return sign;
    return 0;
}

int traced_order(int n, int width, int stride) {
    vector<int> visits;
    int x = 0, period = 0;
    do {
        if (x < width) visits.push_back(x);
        ++period;
        x = mod(x + stride, n);
    } while (x != 0);
    if (period != n) return 0;
    for (int sign : {1, -1}) {
        bool adjacent = true;
        for (int i = 0; i < width; ++i)
            adjacent &= visits[(i + 1) % width] == mod(visits[i] + sign, width);
        if (adjacent) return sign;
    }
    return 0;
}

int omega(int n) {
    int count = 0;
    for (int p = 2; p <= n / p; ++p) {
        if (n % p) continue;
        ++count;
        do { n /= p; } while (n % p == 0);
    }
    return count + (n > 1);
}

bool prime(int n) {
    if (n < 2) return false;
    for (int d = 2; d <= n / d; ++d)
        if (n % d == 0) return false;
    return true;
}

struct Example {
    int k, r, s, actual, predicted;
};
struct Stats {
    int cases = 0, direct_fail = 0, mismatch = 0;
    std::optional<Example> first;

    void add(int k, int r, int s, int exact, int actual, int predicted) {
        ++cases;
        direct_fail += exact > 1;
        if (actual == predicted) return;
        ++mismatch;
        if (!first || std::tie(k, r, s) < std::tie(first->k, first->r, first->s))
            first = Example{k, r, s, actual, predicted};
    }
    void print() const {
        std::cout << ' ' << cases << ' ' << direct_fail << ' ' << mismatch;
        if (first)
            std::cout << " (" << first->k << ',' << first->r << ',' << first->s
                      << ',' << first->actual << ',' << first->predicted << ')';
        else std::cout << " none";
        std::cout << '\n';
    }
};

int main() {
    // Each signed row reports the number of non-one-cycle physical boards too.
    enum Row { P, JQ, Q, QRANK, JR, R, RRANK, R2, ROWS };
    const char* names[] = {"P", "JQ", "Q", "Q_gcd", "JR", "R", "R_gcd", "R_prime2"};
    std::array<std::array<Stats, 2>, ROWS> stats{};
    int bases = 0, bound_checks = 0, bound_violations = 0;
    int worst_fail = 0, tight = 0;
    std::optional<Example> bound_first;
    long long cells = 0;
    for (int k = 3; k <= 301; k += 2) {
        int h = k - 1;
        for (int r = 1; r < h; r += 2) {
            int g = std::gcd(h, r);
            if (g < 3 || r < 3 * g || 2 * r >= h) continue;
            ++bases;
            int n = h + r, H = h - r;
            int j = (n + r) / (2 * r), W = n - 2 * j * r;
            Board board(n, k);
            std::array<int, 2> q_fail{};
            for (int s = g; s < h; ++s) {
                int w = n - 2 * s, b = std::abs(w);
                if (!b || b > r || H % b == 0) continue;
                int eta = w > 0 ? 1 : -1, side = w > 0 ? 1 : 0;
                int z = r - s, A = eta * z;
                int exact = board.cycles(s);
                cells += n * k;
                auto check = [&](Row row, int actual, int predicted) {
                    stats[row][side].add(k, r, s, exact, actual, predicted);
                };
                check(P, exact, product_cycles(r, b, z, A));
                if (prime(b)) {
                    int eps = inverse_order(r, b, z);
                    check(JQ, traced_order(r, b, z), eps);
                    if (eps) {
                        int divisor_target = H - 2 * eta * eps;
                        check(Q, exact > 1, divisor_target % b == 0);
                        check(QRANK, exact, std::gcd(b, divisor_target));
                        q_fail[side] += exact > 1;
                    }
                }
                int t = j * r - s, l = std::abs(t);
                if (!prime(l) || l > b) continue;
                int eps = inverse_order(b, l, t + A);
                check(JR, traced_order(b, l, t + A), eps);
                if (!eps) continue;
                int sigma = t > 0 ? 1 : -1;
                int v = eta * W - r + sigma * eps;
                check(R, exact > 1, (2 * v) % std::abs(w - W) == 0);
                check(RRANK, exact, std::gcd(l, v));
                if (l == 2) check(R2, exact, 1);
            }
            int bound = omega(H * H - 4);
            for (int side : {0, 1}) {
                int f = q_fail[side];
                ++bound_checks;
                worst_fail = std::max(worst_fail, f);
                tight += f == bound;
                if (f > bound) {
                    ++bound_violations;
                    if (!bound_first) bound_first = Example{k, r, 2 * side - 1, f, bound};
                }
            }
        }
    }
    std::cout << "bases " << bases << "\nphysical_cell_visits " << cells
              << "\nclaim eta cases physical_fail mismatches min_(k,r,s,actual,predicted)\n";
    int errors = bound_violations;
    for (int row = 0; row < ROWS; ++row) {
        for (int side : {0, 1}) {
            std::cout << names[row] << ' ' << (2 * side - 1);
            stats[row][side].print();
            errors += stats[row][side].mismatch;
        }
    }
    std::cout << "Q_bound checks " << bound_checks << " violations " << bound_violations
              << " max_observed_fail " << worst_fail << " equalities " << tight << " first ";
    if (bound_first)
        std::cout << bound_first->k << ',' << bound_first->r << ',' << bound_first->s
                  << ',' << bound_first->actual << ',' << bound_first->predicted;
    else std::cout << "none";
    std::cout << '\n' << (errors ? "FAIL" : "PASS") << '\n';
    return errors != 0;
}
