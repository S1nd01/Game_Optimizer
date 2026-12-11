# Experiment 004 — Adaptive Upload Memory

Experimental, opt-in. Builds on experiment 002 without changing its GPU pool policy. Apply 0001 then 0002 to the pinned upstream v2.0.0 commit. No FPS improvement claimed until hardware benchmarks.

The original fast allocator keeps 24 pages (96 MiB of nominal page capacity, game default 5); pre-grow raises the floor to 40 pages (160 MiB) when not tight. The existing pre-grow tight flag enters within 1024 MiB of the DXGI budget and clears with another 512 MiB of headroom. It remains in force. Upload pages may already reside in system RAM, and these counts are retention floors, not caps on demand or guarantees of residency.

Our separate controller starts at 16 pages. Reductions happen on the next monitor sample; recovery increases one level after five consecutive samples with 128 MiB extra headroom. Unknown budget, over-budget or upstream relief resets the policy. Default configuration:

| Ceiling | Min headroom to retain | Recovery threshold | Nominal page capacity |
|---|---:|---:|---:|
| 16 | 0 | startup | 64 MiB |
| 24 | 512 MiB | 640 MiB | 96 MiB |
| 32 | 1536 MiB | 1664 MiB | 128 MiB |
| 40 | 2048 MiB | 2176 MiB | 160 MiB |

The monitor bounds the configured retention floor and pre-grow target, never increases either configured value. At <=24 pages, suppress background pre-grow through its existing tight flag (also preserves the upstream tight flag at all levels). If upstream relief disables UploadMemoryKeep, the original vanilla floor/ramp takes priority; LoadPeakKeepsBack's loading-only hand-back and original loading floor remain untouched. LoadStagingRam remains unchanged. The setter may restore the engine's original floor if a configured value is lower. The controller does not directly free resources, change GPU fences, move heaps, modify upload throughput or change graphics. Reduction of nominal floor from 40 to 16 is 96 MiB; actual freed memory can be smaller, zero, or in system RAM. Existing long-lived empty upload-pool retention is NOT changed.

Complexity O(1), two integers of state, at most three downward steps per sample. No new threads, locks or dynamic allocations. The monitor publishes via existing upstream setters.

Enable in [Fixes] with AdaptiveUploadMemory=1; off by default. Keep UploadMemoryKeep=1 and UploadPagePreGrow=1. Restart for clean A/B. The generated factorial profiles isolate AdaptiveGpuPool and AdaptiveUploadMemory; first compare 00 vs 01 (same patched DLL, pool off), then 10 vs 11, and compare with upstream DLL. Run >=3 repeats, same graphics, route, shader-cache condition. Record [adaptiveupload], [upload], [upage], [mem], frametime metrics and texture pop-in. Consider enabling UploadPageStats=1 equally in all arms if more detail is needed. A reduction in floor can increase allocation churn, especially when uploads live in RAM. Reject regressions. Use 30 FPS capped verification and check timed movement/audio independently.

Standalone test: tests/test_adaptive_upload.cpp. Full DLL and policy CI use the existing workflow; upstream executable-based selftests and real RTX 3050 benchmark remain required. See 003 for capture methodology. Roll back by AdaptiveUploadMemory=0 and restarting (or restore original DLL/INI); undo source patches in reverse order.
