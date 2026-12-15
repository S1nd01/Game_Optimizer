# Adaptive optimizer — experimental foundation

Goal: maximize stable performance with minimum 30 FPS and desired 60 FPS, preserving quality when possible. Neither target is guaranteed.

## Current CLI (Python 3.9+ on Windows)
```powershell
python optimizer.py games
python optimizer.py hardware
python optimizer.py plan oblivion-remastered --target 60
python optimizer.py benchmark capture.csv --column frametime_ms --target 60
git submodule update --init --recursive
python optimizer.py generate oblivion-remastered
python -m unittest test_optimizer
```

The benchmark CSV must contain one positive frame duration in milliseconds per row, filtered to one game process and one consistent capture scenario. At least 60 seconds are required for a provisional pass, average FPS >= target and slowest 1% mean frame duration equivalent FPS >= 90% of target. Repeat comparable captures before declaring stability; the CLI does not collect telemetry automatically yet.

The generator creates experimental INI variants using the pinned Oblivion module; it does not install them. Hardware detection reports CPU, RAM, GPU names and NVIDIA VRAM when nvidia-smi is available. Other vendors' VRAM, active GPU selection, drive type and utilization remain unimplemented.

## Design
- Discovery: installed-game catalogs and manual executable path.
- Hardware probe: GPU/CPU/RAM/VRAM, driver, storage, temperatures, utilization.
- Game adapter: versioned supported settings, bounded candidates, safe validation, anti-cheat restrictions, config paths.
- Generic engine families: shared metadata and diagnosis, never blindly apply engine cvars.
- Capture: frame times plus utilization; baseline and repeatable benchmark scenarios.
- Policy: target 30 first, then 60, choose the highest quality validated candidate; budget and stop conditions.
- Transaction: preview diff, exact backup, atomic write, restore after failure, verify the game is closed.
- History: per game/build/device baseline, metrics and changes; invalidate results after relevant updates.

Unknown games are read-only until a verified adapter exists. Binary patching, DLL injection and anti-cheat bypass are out of the automatic core. The existing Oblivion research remains isolated. No performance gain has been measured by this implementation.

## Discovery (experimental)
`python optimizer.py discover` enumerates Steam libraries and Epic manifests.
Override locations with `--steam-root D:\Steam --epic-dir D:\Manifests` or add an existing executable with `--manual D:\Games\Game.exe`. No games are launched. Steam app 2623190 is mapped to the existing Oblivion adapter; all other identities remain read-only until verified. Xbox/GOG/Ubisoft and automatic engine detection are not implemented. Results can include launcher tools or non-game applications. Run `python -m unittest discover -v` for the unit suite.
