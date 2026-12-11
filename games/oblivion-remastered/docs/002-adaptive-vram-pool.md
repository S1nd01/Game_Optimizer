# Experiment 002 — Adaptive GPU pool budget (experimental)

Upstream v2.0.0, pinned commit fe08ed1672de3d9af5b70b3c11790c606208c9b6. This is a candidate, not a measured improvement. Keep experiment 001 as the static comparison.

## Original vs proposed

The original GpuPoolKeepBudgetStep returns the configured cap or zero with 512 MiB recovery hysteresis. It already retires only empty eligible pools, gradually, through existing hooks. Do not modify those hooks. The patch adds an opt-in alternative policy at the existing monitor-thread call site in core/main.cpp; core/common.h adds a config field and core/config.cpp reads it. The new header is pure C++20 with no Windows dependency. When disabled, the original budget policy is used. At adaptive startup the retention and spare caps begin at zero until valid telemetry supports recovery.

With GpuPoolKeepMB=384, observed headroom H = max(0, DXGI budget - current usage). Reserve 256 MiB in the admission calculation. Reduce immediately to the highest tier whose cap plus reserve fits H; increase one tier only after five consecutive monitor samples with another 128 MiB of headroom:

| Tier | Minimum to retain | Minimum to enter from next lower tier |
|---|---:|---:|
| 128 MiB | 384 MiB | 512 MiB |
| 256 MiB | 512 MiB | 640 MiB |
| 384 MiB | 640 MiB | 768 MiB |

Unknown budget, over-budget or upstream relief sets the cap to zero. A cap change resets recovery. Configured maximum is clamped to 0..384 in adaptive mode. Upstream spare pools share the same cap and retain their existing half-cap rule. The controller does not allocate/free resources itself. Headroom is conservative: usage can already include cached allocations; a reduced cap is not guaranteed freed memory, and DXGI sampling is not a real-time guarantee. This may increase allocation churn; benchmark it. No texture, Lumen, Nanite, physics or simulation settings are touched.

Complexity O(1) per sample, at most three tier reductions and three integer state fields; no locks or dynamic allocation added by the controller. State belongs to the existing monitor thread; publishing uses the upstream setters, with their existing synchronization. Thresholds are hypotheses for 4 GiB hardware, not established optima.

## Apply (Windows, developer PowerShell)

From Game_Optimizer root on feature/adaptive-vram-pool:

```powershell
git submodule update --init --recursive
cd games/oblivion-remastered/upstream
git status --short
git apply --check ../patches/0001-adaptive-vram-pool.patch
git apply ../patches/0001-adaptive-vram-pool.patch
cl /nologo /std:c++20 /EHsc /W4 /I src/OblivionPerfFix/src/memory ../tests/test_adaptive_pool.cpp /Fe:adaptive_pool_test.exe
if ($LASTEXITCODE -ne 0) { throw "test build failed" }
.\adaptive_pool_test.exe
if ($LASTEXITCODE -ne 0) { throw "test failed" }
cd src/OblivionPerfFix
.\build.ps1 -SelfTest
```

Use a clean upstream checkout; stop if apply/check/test fails. Build with VS 2022+ C++ x64 tools and Windows SDK. Do not install an untested build. Follow upstream install docs for the matching game build and route. Back up the installed DLL and INI. Add exactly one key in [Fixes] to opt in: AdaptiveGpuPool=1 (keep GpuPoolKeepMB=384). Default is 0, original behavior. A restart is preferred for A/B tests. Roll back by setting 0 and restarting, or restoring the original DLL/INI. To undo the source patch, use git apply -R --check then git apply -R from the submodule root.

## Validation

Standalone C++ policy compiled locally with GCC C++20, warnings as errors and UBSan; assertions passed (policy only). Includes boundary transitions, five-sample recovery, relief, unknown/over budget, arbitrary cap changes, and 513 × 1025 cap/headroom sweep (525,825 steps). Windows DLL build and upstream selftests not executed yet; apply against a real checkout and test there before installing.

Compare original DLL and patched DLL with adaptive disabled, then original 384/256/128 and adaptive 384 enabled. Same GPU settings, warmed cache, route, power/thermal conditions; at least three repeats. Log [adaptivepool], [poolkeep], [poolspare], [mem], frame time, P99/P99.9, >50/100 ms hitches and pool reuse/creation. A useful policy must reduce hitches without increasing churn or visual streaming regressions. Confirm actual 30 FPS capped and no time dilation using video/timed gameplay. No release or claim of FPS gain before results.
