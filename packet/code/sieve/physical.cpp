#include "../cover/board.hpp"
#include <memory>

// Input is grouped by board. Build physical row/column successors only once.
int main() {
    int h, r, s, expected, previous_h = -1, previous_r = -1;
    long long tests = 0;
    std::unique_ptr<Board> board;
    while (std::cin >> h >> r >> s >> expected) {
        if (h != previous_h || r != previous_r) {
            board = std::make_unique<Board>(h+r, h+1);
            previous_h = h;
            previous_r = r;
        }
        Mask reverse(h+r);
        std::fill_n(reverse.begin(), s, 1);
        Count result = board->trace(reverse);
        if (result.cells != (h+r)*(h+1) || result.cycles != expected) {
            std::cerr << h << ' ' << r << ' ' << s << ' ' << result.cycles
                      << " expected " << expected << '\n';
            return 1;
        }
        ++tests;
    }
    if (!std::cin.eof() || tests == 0) return 2;
    std::cout << "physical board vs lemma: " << tests << " matched\n";
}
