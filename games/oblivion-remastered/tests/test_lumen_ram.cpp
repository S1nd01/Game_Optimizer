#include "lumen_prior_ram.h"
#include <cassert>
#include <cstdint>
#include <limits>
#include <iostream>

using opf::LumenPriorRamAllowed;
using opf::LumenRamReserveClamp;
constexpr std::uint64_t M = 1ull << 20;
constexpr std::uint64_t block = 2600000ull * 80;
int main() {
    assert(LumenRamReserveClamp(-1) == 0);
    assert(LumenRamReserveClamp(10000) == 8192);
    assert(LumenPriorRamAllowed(0, block, 0));
    assert(!LumenPriorRamAllowed(0, block, 2048));
    assert(!LumenPriorRamAllowed(block-1, block, 2048));
    assert(!LumenPriorRamAllowed(block+2048*M-1, block, 2048));
    assert(LumenPriorRamAllowed(block+2048*M, block, 2048));
    assert(!LumenPriorRamAllowed(1, std::numeric_limits<std::uint64_t>::max(), 1));
    for (std::uint64_t free = 0; free <= 4096; ++free)
        for (int reserve : {0, 512, 1024, 2048, 4096})
            assert(LumenPriorRamAllowed(free*M, block, reserve) ==
                   (!reserve || free*M >= block + static_cast<std::uint64_t>(reserve)*M));
    std::cout << "Lumen RAM guard assertions passed\n";
}
