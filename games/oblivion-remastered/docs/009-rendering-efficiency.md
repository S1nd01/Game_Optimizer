# Experiment 009 — Rendering efficiency

All seven prior runtime patches passed Windows CI. No game-executable selftests or hardware results yet. This phase intentionally does not add a C++ hook: the upstream renderer already has LumenCardsNarrow, LumenScanCull, AtmosphereDirtyFilter, AtmosphereLightFastPath, WaterInfoSkip, WaterInfoSpread and WaterRebuildSkip enabled. Do not duplicate or stack unvalidated runtime quality changes. Their installation depends on game build and loader; verify logs. Keep software Lumen and Nanite enabled, hardware RT and frame generation off for the baseline.

## Single-variable candidates

- Directional virtual shadow resolution bias: actual observed value +0.5, capped at 2; only if VSM active and value in [-2, 2). A bias change is not a guaranteed shadow pixel or VRAM reduction; inspect fine shadows, moving sunlight and shimmering. The moving-light bias is untouched.
- Volumetric fog XY grid: one step (4->6, 6->8, 8->12, 12->16), only if enabled. Keep depth slices and fog enabled; inspect fog/light shafts and temporal artifacts. Theoretical XY cell count scales inversely with grid size squared, not total frame time.
- Lumen screen probe spacing: 8->16 or 16->32 only if active, a more visible fallback. Doubling spacing may roughly quarter regular screen probes (not all adaptive probes, not GPU time). Inspect indirect-light detail, flicker, ghosting and interiors. Do not disable GI or reflections.
- FoliageDetailTrim=1: existing upstream checked CVar path, no new hook. Compare with 0 only when Nanite and temporal upscaler active. Restart for both arms. Never use level 2. Upstream measured 1.4–1.7 ms in its different test setup, not on this laptop.
- Water/particles: leave original paths as-is pending pass-specific profiling. No arbitrary reduction of particle count, shadow disablement or forced Engine.ini edits.

The CVar documentation is general UE documentation; the installed UE5.3-derived game may expose, clamp or override values differently. Only test actual registered values read back from game. Reject ignored/overwritten variables or visually unacceptable changes. If a feature is off or values unknown, skip it. The generator is a plan, not an installer and not a measurement.

## Use

Copy rendering-baseline.example.json to a new file, fill active feature booleans and numeric CVar readbacks from the actual game console/benchmark bridge (query names without setting them; if unavailable keep null), confirm FG off and record baseline graphics/settings/driver separately. With the game closed, from the Game_Optimizer game module:
```powershell
python rendering_experiments.py rendering-baseline.json
```
Review emitted commands and expectations. Before running any command, back up save/config/installed DLL and INI; use upstream docs/benchmark.md and tools/Setup-Bench.ps1 for required tools, matching game/loader and permissions. Do NOT let the stock benchmark kit silently replace the patched DLL; verify installed hash and log. Commands are for the upstream checkout root, with the same installed patched DLL and the same known baseline INI in all runs. -Profile own preserves the selected graphics configuration; verify 1080p, DLSS Balanced and FG off. Start from the baseline with earlier experimental flags off, then repeat only winners with independently validated flags enabled. No automatic changes are applied by the planner. First test one pair, then run all three alternating A/B pairs. Use stable power/temperature, warm cache, and identical routes; report results per scene. After each run verify effective settings and readbacks across transitions. Benchmark scripts temporarily change configs/saves and restore when closed; follow their recovery instructions if interrupted. Do not use -Force to close a normal session.

Measure GPU Busy if available, FPS, P99/P99.9, >50/100 ms hitches per minute, RAM/VRAM, loading durations, fixed screenshots and video. Use analyze_frametimes.py on gameplay-only single swap chain CSVs. Compare medians and range of repeats; count no gain if run-to-run variation overlaps substantially. A candidate must improve actual target-scene GPU time or throughput without meaningful degradation in tail latency or visible quality. Evaluate at uncapped first, then capped 30 FPS with timed movement/audio. Do not sum isolated gains; retest combined winners. The planner makes no automatic quality judgment or claim of FPS. It changes no installed files; rollback is return to baseline settings and close benchmark as documented.

References: Epic Lumen Performance Guide (https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-for-unreal-engine), Virtual Shadow Maps (https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-shadow-maps-in-unreal-engine), In-Camera VFX Best Practices (https://dev.epicgames.com/documentation/en-us/unreal-engine/in-camera-vfx-best-practices-in-unreal-engine). Upstream source and docs pinned v2.0.0.
