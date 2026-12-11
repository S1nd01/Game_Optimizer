#include "frame_budget_threshold.h"
#include <cassert>
#include <cmath>
#include <iostream>

using opf::FrameBudgetThreshold;
using opf::FrameBudgetTargetNormalize;
int main() {
    static_assert(FrameBudgetTargetNormalize(0) == 0);
    static_assert(FrameBudgetTargetNormalize(23) == 0);
    static_assert(FrameBudgetTargetNormalize(61) == 0);
    static_assert(FrameBudgetTargetNormalize(24) == 24);
    static_assert(FrameBudgetTargetNormalize(60) == 60);
    assert(FrameBudgetThreshold(17.0f, 30) == 17.0f);
    assert(FrameBudgetThreshold(28.0f, 30) == 28.0f);
    assert(std::fabs(FrameBudgetThreshold(40.0f, 30)-28.333333f) < 0.00001f);
    assert(FrameBudgetThreshold(40.0f, 0) == 40.0f);
    assert(FrameBudgetThreshold(40.0f, -1) == 40.0f);
    for (int fps = -5; fps <= 100; ++fps)
        for (int tenth = 0; tenth <= 2000; ++tenth) {
            const float legacy = tenth/10.0f;
            const float actual = FrameBudgetThreshold(legacy, fps);
            assert(actual <= legacy);
            if (fps < 24 || fps > 60) assert(actual == legacy);
            else {
                const float ceiling = 1000.0f/fps - 5.0f;
                assert(actual <= ceiling);
                assert(actual == (legacy < ceiling ? legacy : ceiling));
            }
        }
    std::cout << "Frame budget threshold assertions passed\n";
}
