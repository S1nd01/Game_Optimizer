# RTX 3050 4 GB — Performance & Fidelity roadmap

Status: proposed engineering roadmap; no performance results claimed. This extends experiment 001, not a change to the upstream DLL. Baseline upstream v2.0.0 (fe08ed1672de3d9af5b70b3c11790c606208c9b6).

## Target hardware
ASUS TUF A15 FA506NC, Ryzen 5 7535HS (6C/12T), RTX 3050 Laptop 4 GiB, 16 GiB DDR5; future 32 GiB is a separate test condition. Confirm exact GPU/TGP, driver, game build, power and thermal conditions at baseline.

## Objective and acceptance
Prioritize actual 30 FPS presentation (33.33 ms/frame) with minimal hitching and no simulation slowdown, then maximize visual quality. Uncapped 35–45 FPS is a stretch goal, not a prediction. At a 30 FPS cap, target 1% low >=27 FPS (ideal 29–30), 0.1% low >=24 FPS (ideal 27–30), rare >100 ms frames (ideal zero on repeatable gameplay routes). Report P99/P99.9 frame times and counts of >50 and >100 ms frames per minute; define 1%/0.1% low calculation consistently. Exclude loading screens from gameplay metrics but report separately. Verify real-time gameplay/animation/audio using timed recordings at the same save and route, not FPS alone. Frame generation off for validation. A lower cap is not a successful 30 FPS release.

## Visual contract
- Preserve Lumen software illumination and Nanite; no complete disablement. Preserve environmental identity, no severe texture blur, pervasive pop-in or broken effects.
- Accept one-step reductions in shadows, reflections, effects, hair, cloth visual detail, foliage and view distance; reduce textures only when memory pressure warrants it. Hardware RT off. No gameplay or physics behavior changes.
- Start at 1080p output with DLSS Balanced, Medium textures/foliage/view distance if memory allows, Low shadows/reflections/effects, Low software Lumen, Low hair/cloth and Medium post-processing. Exact menu availability and visual impact must be checked on the installed build.
- Compare DLSS Quality (~1280x720 internal), Balanced (~1114x626), Performance (~960x540), approximate standard scale factors; Performance at 1080p is an opt-in fallback only after checking blur, ghosting and vegetation shimmer. 900p output is an optional last resort, not the default.
- Compare fixed screenshots and video in interiors, woods, cities, combat and night scenes. Reject conspicuous regressions even if faster. No automatic visual degradation in initial releases.

## Roadmap
| Milestone | Work and source areas | Gate |
|---|---|---|
| 0.1.0 | Existing pool experiment: 384/256/128 MiB using generator | Profiles differ only in GpuPoolKeepMB; source unchanged |
| 0.2.0 | Reproducible baseline: stock vs upstream; PresentMon, DXGI, log analysis; GPU Busy if available, CPU/GPU clocks, RAM/commit and thermals | >=3 repeat runs per config, same route/settings, distinguish GPU/CPU/memory bottlenecks |
| 0.3.0 | Selective graphical optimization: menu presets first, then individually validated Engine.ini CVars; DLSS and visual checks | Pareto selection: best visual quality meeting stability criteria, or document unmet target |
| 0.4.0 | Adaptive memory: memory_monitor.cpp, gpu_pool_keep.cpp, gpu_pool_spare.cpp; retain existing DXGI budget/relief behavior; test bounded gradual policy and hysteresis only if profile data justifies | Unit tests for unknown budget, low RAM, transitions, no unsigned underflow; fewer memory hitches without allocation churn or visual regression |
| 0.5.0 | Shader scheduling: pso_precompile.cpp, pso_pool.cpp; compare automatic pool vs 4 and 6 workers; keep deadlock guards | Cold and warm cache runs separate; no deadlocks, regressions or prolonged loading |
| 0.6.0 | Streaming/frame budget: stream_granularity.cpp, stream_behind_loading.cpp; compare thresholds and time budgets, bounded deferral | Lower tail latency without asset starvation/pop-in or altered gameplay |
| 0.7.0 | Rendering: lumen_cards_narrow.cpp, lumen_scan_cull.cpp, nanite_stream_buffers.cpp, foliage_detail_trim.cpp; profile first, avoid duplicating upstream work | Measurable GPU or CPU time savings, fixed-image and motion checks, compatibility/selftests |
| 0.8.0 | Integration, 30 FPS cap, 60/120 Hz or VRR as appropriate, long sessions and timed gameplay/physics/audio checks | No crashes attributable to changes, no evident slowdown, stable presentation |
| 1.0.0 | Release validated RTX 3050 profile and any justified source patches, rollback, attribution and reproducible build | All acceptance gates passed; report limits and measured results |

## Benchmark methodology
Uncapped diagnostic runs first, capped verification after. At least 3 repeats; alternate configurations, same route/save/graphics/driver/power state, distinguish cold vs warm shader cache. Include Imperial City, forest traversal, combat and interior/door transitions; record loading separately. Keep RAM configuration fixed; 32 GiB retest separately. Do not clear shader cache between warm runs. Use measured run-to-run variance to judge changes. A saturated GPU calls for rendering or upscaling investigation, memory pressure for residency/pooling, CPU bottleneck for scheduling. GPU Busy alone is not conclusive. Do not change multiple independent variables without isolated comparisons.

## Study and version control
For each experiment document original algorithm, exact before/after diff, data structures, time/space complexity, synchronization and failure modes, hypothesis, measurements, screenshots, rollback. Use feature branches and PRs; main remains stable. Source changes must live in a writable fork or tracked patch series against pinned upstream, not uncommitted edits to the submodule. Run upstream C++ selftests and new regression tests where applicable before release. No claim that a test passed unless executed.

## References
- Upstream source and benchmark: https://github.com/LTSharpe/OblivionRemasteredPerformanceFix/tree/v2.0.0
- Hardware benchmark (historical, not this laptop): https://www.notebookcheck.net/The-Elder-Scrolls-IV-Oblivion-Remastered-review-Technology-and-benchmarks.1016625.0.html
- Existing experiment: [001-gpu-pool.md](001-gpu-pool.md)
