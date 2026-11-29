// Physical board walker shared with the all-length check.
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
