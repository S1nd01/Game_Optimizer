#include "adaptive_pool_budget.h"
#include <cassert>
#include <cstdint>
#include <iostream>

using opf::AdaptivePoolBudget;
constexpr auto M = AdaptivePoolBudget::MiB;
constexpr auto B = 3584 * M;
int tick(AdaptivePoolBudget& p, int free, int cap = 384, bool relief = false) {
    return p.Step(cap, relief, B - free * M, B);
}
void warm(AdaptivePoolBudget& p) {
    for (int i = 0; i < 15; ++i) tick(p, 1024);
    assert(tick(p, 1024) == 384);
}
int main() {
    AdaptivePoolBudget p;
    for (int i = 0; i < 4; ++i) assert(tick(p, 512) == 0);
    assert(tick(p, 512) == 128);
    for (int i = 0; i < 4; ++i) assert(tick(p, 640) == 128);
    assert(tick(p, 640) == 256);
    for (int i = 0; i < 5; ++i) tick(p, 768);
    assert(tick(p, 640) == 384);
    assert(tick(p, 600) == 256);
    assert(tick(p, 400) == 128);
    assert(tick(p, 383) == 0);
    warm(p);
    assert(tick(p, 1024, 384, true) == 0);
    for (int i = 0; i < 4; ++i) assert(tick(p, 1024) == 0);
    assert(tick(p, 511) == 0);
    for (int i = 0; i < 4; ++i) assert(tick(p, 1024) == 0);
    assert(tick(p, 1024) == 128);
    assert(p.Step(384, false, 0, 0) == 0);
    assert(p.Step(384, false, B + M, B) == 0);
    assert(p.Step(384, false, B, B) == 0);
    warm(p);
    assert(tick(p, 1024, 64) == 0);
    for (int i = 0; i < 4; ++i) tick(p, 1024, 64);
    assert(tick(p, 320, 64) == 64);
    assert(tick(p, 319, 64) == 0);
    assert(tick(p, 1024, -1) == 0);
    for (int i = 0; i < 20; ++i) tick(p, 1024, 4096);
    assert(tick(p, 1024, 4096) == 384);
    // Sweep pressure, including boundaries; returned cap must always fit.
    for (int cap = 0; cap <= 512; ++cap) {
        p.Reset();
        for (int free = 1024; free >= 0; --free) {
            const int value = tick(p, free, cap);
            assert(value >= 0 && value <= cap && value <= 384);
            assert(!value || free >= 256 + value);
        }
    }
    std::cout << "Adaptive pool policy: all assertions passed\n";
}
