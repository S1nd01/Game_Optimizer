#include "adaptive_vt_budget.h"
#include "residency_local_room.h"
#include <cassert>
#include <cstdint>
#include <limits>
#include <iostream>

using opf::AdaptiveVtBudget;
using opf::ResidencyLocalRoom;
using opf::ResidencyReserveClamp;
constexpr auto M = AdaptiveVtBudget::MiB;
constexpr auto B = 3584 * M;
int tick(AdaptiveVtBudget& p, int free, bool relief = false, int loading = 0) {
    return p.Step(relief, loading, B - static_cast<std::uint64_t>(free) * M, B);
}
int main() {
    AdaptiveVtBudget p;
    for (int i = 0; i < 4; ++i) assert(tick(p, 1536) == 0);
    assert(tick(p, 1536) == 8);
    assert(tick(p, 1280) == 8);
    assert(tick(p, 1279) == 0);
    for (int i = 0; i < 4; ++i) assert(tick(p, 1536) == 0);
    assert(tick(p, 1535) == 0);
    for (int i = 0; i < 4; ++i) assert(tick(p, 1536) == 0);
    assert(tick(p, 1536) == 8);
    assert(tick(p, 2000, true) == 0);
    for (int i = 0; i < 5; ++i) tick(p, 2000);
    assert(tick(p, 2000, false, 1) == 0);
    for (int i = 0; i < 5; ++i) tick(p, 2000);
    assert(tick(p, 2000, false, -1) == 0);
    assert(p.Step(false, 0, B, B) == 0);
    assert(p.Step(false, 0, B + M, B) == 0);
    assert(p.Step(false, 0, 0, 0) == 0);
    assert(ResidencyReserveClamp(-1) == 0);
    assert(ResidencyReserveClamp(2048) == 1024);
    assert(ResidencyLocalRoom(3200*M, B, 128*M, 256*M));
    assert(!ResidencyLocalRoom(3201*M, B, 128*M, 256*M));
    assert(ResidencyLocalRoom(3201*M, B, 128*M, 0));
    assert(!ResidencyLocalRoom(B, B, 0, 0));
    assert(!ResidencyLocalRoom(0, B, B, 0));
    assert(!ResidencyLocalRoom(0, 0, 0, 0));
    assert(!ResidencyLocalRoom(1, B, std::numeric_limits<std::uint64_t>::max(), 0));
    for (std::uint64_t free = 0; free <= 3072; ++free)
        for (std::uint64_t size : {0ull, 32ull, 64ull, 128ull, 512ull}) {
            const bool original = ResidencyLocalRoom(B-free*M, B, size*M, 0);
            const bool guarded = ResidencyLocalRoom(B-free*M, B, size*M, 256*M);
            assert(original == (size < free));
            assert(!guarded || original);
            assert(guarded == (size < free && free-size >= 256));
        }
    std::cout << "Texture and residency assertions passed\n";
}
