#include "adaptive_upload_budget.h"
#include <cassert>
#include <cstdint>
#include <iostream>

using opf::AdaptiveUploadBudget;
constexpr auto M = AdaptiveUploadBudget::MiB;
constexpr auto B = 3584 * M;
int tick(AdaptiveUploadBudget& p, int free, bool relief = false) {
    return p.Step(relief, B - static_cast<std::uint64_t>(free) * M, B);
}
int main() {
    AdaptiveUploadBudget p;
    for (int i = 0; i < 4; ++i) assert(tick(p, 640) == 16);
    assert(tick(p, 640) == 24);
    for (int i = 0; i < 4; ++i) assert(tick(p, 1664) == 24);
    assert(tick(p, 1664) == 32);
    for (int i = 0; i < 4; ++i) assert(tick(p, 2176) == 32);
    assert(tick(p, 2176) == 40);
    assert(tick(p, 2048) == 40);
    assert(tick(p, 2047) == 32);
    assert(tick(p, 1536) == 32);
    assert(tick(p, 1535) == 24);
    assert(tick(p, 512) == 24);
    assert(tick(p, 511) == 16);
    for (int i = 0; i < 4; ++i) assert(tick(p, 640) == 16);
    assert(tick(p, 639) == 16);
    for (int i = 0; i < 4; ++i) assert(tick(p, 640) == 16);
    assert(tick(p, 640) == 24);
    assert(tick(p, 3000, true) == 16);
    for (int i = 0; i < 15; ++i) tick(p, 3000);
    assert(tick(p, 3000) == 40);
    assert(p.Step(false, B, B) == 16);
    assert(p.Step(false, B + M, B) == 16);
    assert(p.Step(false, 0, 0) == 16);
    assert(AdaptiveUploadBudget::Limit(8, 16) == 8);
    assert(AdaptiveUploadBudget::Limit(24, 16) == 16);
    assert(AdaptiveUploadBudget::Limit(24, 40) == 24);
    for (int free = 0; free <= 3072; ++free) {
        p.Reset();
        int result = 16;
        for (int i = 0; i < 15; ++i) result = tick(p, free);
        assert(result == 16 || result == 24 || result == 32 || result == 40);
        assert(result < 24 || free >= 512);
        assert(result < 32 || free >= 1536);
        assert(result < 40 || free >= 2048);
        for (int cap = 0; cap <= 64; ++cap)
            assert(AdaptiveUploadBudget::Limit(cap, result) <= cap);
        assert(tick(p, 0) == 16);
    }
    std::cout << "Adaptive upload policy: all assertions passed\n";
}
