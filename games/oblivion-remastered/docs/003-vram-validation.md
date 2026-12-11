# Experiment 003 — controlled VRAM A/B validation

No runtime policy changes in this commit. Use the same patched DLL and the same game settings in both arms. Generate complete INIs from the pinned upstream, differing only by AdaptiveGpuPool=0 (A) or 1 (B). Keep GpuPoolKeepMB=384 in both. The generator refuses ambiguous/mutated inputs or overwriting edited outputs.

From the game module:
```powershell
python -m unittest -v test_profiles.py test_adaptive_profiles.py test_frametimes.py
python generate_adaptive_profiles.py
```

Files: generated/adaptive/baseline-384.ini and adaptive-384.ini. Build/test the DLL following [002](002-adaptive-vram-pool.md). Back up the installed DLL and INI; test only a successful build matching the game/loader. Copy only one profile as OblivionPerfFix.ini next to the correct DLL when the game is closed. Restart between runs. Restore backups to roll back. Never install both loader variants.

Capture gameplay-only intervals using PresentMon on the game process and one swap chain, with frame generation off. Same save, route, graphics, driver, shader-cache condition, power/thermal state. Exclude loading screens consistently, record their duration separately. Run A/B/A/B/A/B uncapped first, then compare at the 30 FPS cap. Also compare original upstream DLL against patched A to check integration. Log VRAM usage/budget and pool statistics from OblivionPerfFix.log, save a separate log per run. Capture identical visual locations and check texture pop-in and real-time movement/audio. Do not mix runs or remove individual hitch frames.

```powershell
python analyze_frametimes.py A1.csv B1.csv A2.csv B2.csv A3.csv B3.csv
```

CSV must have MsBetweenPresents, or specify an explicitly verified interval column in milliseconds with --column. These are present intervals, not guaranteed displayed intervals. Use display intervals separately if available and check dropped frames/pacing. FPS=N/sum(intervals in seconds); lows=1000/mean(slowest ceil(N*fraction) intervals); percentile=nearest rank. Hitches per minute normalized by captured interval duration. Each file produces its own JSON summary; compare medians of repeated runs and variation, not pooled frame samples. No claim that 30 FPS eliminates slow motion; use a timed gameplay recording to check independently.

Acceptance: fewer >50/100 ms hitches and improved tail latency beyond run variation without worse average FPS, texture pop-in or crashes. If B loses, retain A or test the static 256/128 profiles. The 256 MiB reserve, 128 MiB hysteresis and five recovery samples remain hypotheses.

Local tests: GCC C++20 with warnings-as-errors and UBSan passed the policy tests; 4 adaptive profile tests and 5 frame analysis tests passed on synthetic inputs. Real game benchmark and full Windows DLL build not yet verified.
