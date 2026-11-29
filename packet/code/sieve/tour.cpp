#include <cstdint>
#include <iostream>

// Walk a single physical cell until its first return. Exact period nk
// certifies that this orbit alone accounts for the entire filled board.
int main() {
    int k, n, s;
    int tests = 0;
    std::int64_t total = 0;
    while (std::cin >> k >> n >> s) {
        int col = 0, diagonal = 0;
        const int h = k-1;
        const std::int64_t size = std::int64_t(n)*k;
        std::int64_t period = 0;
        do {
            if (col < s)
                diagonal = diagonal == 0 ? h : diagonal-1;
            else
                diagonal = diagonal == h ? 0 : diagonal+1;
            if (diagonal == 0) {
                col -= h;
                if (col < 0) col += n;
                diagonal = h;
            } else {
                if (++col == n) col = 0;
                --diagonal;
            }
            ++period;
            if (period > size) return 2;
        } while (col || diagonal);
        if (period != size) {
            std::cerr << k << ' ' << n << ' ' << s << " period " << period << '\n';
            return 1;
        }
        ++tests;
        total += period;
    }
    if (!std::cin.eof() || !tests) return 2;
    std::cout << tests << " tours, " << total << " single physical steps\n";
}
