#include "adaptive_pso_menu_budget.h"
#include <cassert>
#include <cstdint>
#include <limits>
#include <iostream>

using opf::AdaptivePsoMenuBudget;
constexpr auto M = AdaptivePsoMenuBudget::MiB;
int main() {
    AdaptivePsoMenuBudget p;
    assert(AdaptivePsoMenuBudget::Initial(-1) == 1);
    assert(AdaptivePsoMenuBudget::Initial(4) == 2);
    for (int i = 0; i < 4; ++i) assert(p.Step(4, false, 2560*M, 2560*M) == 2);
    assert(p.Step(4, false, 2560*M, 2560*M) == 4);
    assert(p.Step(4, false, 1536*M, 2560*M) == 4);
    assert(p.Step(4, false, 1536*M-1, 2560*M) == 2);
    for (int i = 0; i < 4; ++i) assert(p.Step(4, false, 3000*M, 3000*M) == 2);
    assert(p.Step(4, false, 3000*M, 2560*M-1) == 2);
    for (int i = 0; i < 4; ++i) assert(p.Step(4, false, 3000*M, 3000*M) == 2);
    assert(p.Step(4, false, 3000*M, 3000*M) == 4);
    assert(p.Step(4, true, 6000*M, 6000*M) == 2);
    for (int i = 0; i < 5; ++i) p.Step(4, false, 3000*M, 3000*M);
    assert(p.Step(4, false, 0, 3000*M) == 2);
    assert(p.Step(4, false, 3000*M, 0) == 2);
    for (int i = 0; i < 5; ++i) p.Step(4, false, 3000*M, 3000*M);
    assert(p.Step(4, false, 3000*M, 1536*M-1) == 2);
    assert(p.Step(1, false, 100*M, 100*M) == 1);
    for (int i = 0; i < 5; ++i) p.Step(1, false, 3000*M, 3000*M);
    assert(p.Step(1, false, 3000*M, 3000*M) == 1);
    p.Reset();
    assert(p.Step(16, false, 3000*M, 3000*M) == 2);
    for (int config = -2; config <= 32; ++config) {
        for (std::uint64_t free = 0; free <= 3072; free += 16) {
            p.Reset();
            for (int i = 0; i < 5; ++i) {
                const int v = p.Step(config, false, free*M, free*M);
                assert(v >= 1 && v <= AdaptivePsoMenuBudget::Normalize(config));
                if (free < 2560) assert(v <= 2);
            }
        }
    }
    std::cout << "PSO menu budget assertions passed\n";
}
