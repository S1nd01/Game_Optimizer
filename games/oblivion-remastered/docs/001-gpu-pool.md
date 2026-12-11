# Experiment 001 — GPU memory pooling

Status: proposed, not benchmarked. Target: discrete 4 GB GPU with 16 GB system RAM.

## Original implementation

[src/memory/gpu_pool_keep.cpp, lines 430–446](https://github.com/LTSharpe/OblivionRemasteredPerformanceFix/blob/v2.0.0/src/OblivionPerfFix/src/memory/gpu_pool_keep.cpp#L430-L446) computes a live cache limit from the configured MB, memory relief, and DXGI usage/budget. It already releases cached empty pools when memory is tight, with 512 MiB hysteresis before enabling retention again. Spare pools share the same configured cap. This is not a texture-pool size or a hard limit on total VRAM.

## Change

Only the active INI key in [Fixes] changes:

```diff
- GpuPoolKeepMB=384
+ GpuPoolKeepMB=128
```

Also test 256. All other keys, including GpuPoolSpareAhead, remain unchanged. No visual settings or C++ functions are changed. The profile generator scans the input once: O(n) time and O(n) auxiliary memory in the size of the INI. The runtime pooling algorithm is unchanged.

Hypothesis: lower maximum retained memory may reduce pressure on a 4 GB GPU, but may also increase pool allocation/destruction and stutters. A 256 MiB reduction in the cap does not imply 256 MiB of actual savings.

## Benchmark procedure

- First compare stock game versus upstream v2.0.0 with default configuration; then compare 384/256/128 with the same DLL.
- Same resolution, upscaler, graphics, save/route, power mode and shader-cache condition. Disable frame generation and FPS cap for throughput comparisons.
- Run at least three repeats per configuration, alternate order, record average FPS, 1% lows, p99 frame time, >50 ms and >100 ms frames per minute, DXGI usage/budget, free RAM, and [poolkeep] reuse/release log counters if available.
- Use the upstream benchmark kit (Imperial City flight), then a representative forest and city traversal. Repeat the winning profile at a 30 FPS cap.
- Compare matching screenshots and watch for texture pop-in and delayed streaming. Keep the original config unless the improvement exceeds run-to-run variation without meaningful visual regressions.

No performance result is asserted until measurements exist.
