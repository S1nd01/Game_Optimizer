# Oblivion Remastered — Performance & Fidelity

Upstream: [LTSharpe/OblivionRemasteredPerformanceFix](https://github.com/LTSharpe/OblivionRemasteredPerformanceFix), MIT, tag v2.0.0, commit `fe08ed1672de3d9af5b70b3c11790c606208c9b6`. Original code and license are retained in the pinned submodule.

## Setup

From the repository root, after checking out `develop`:

```powershell
git submodule update --init --recursive
cd games/oblivion-remastered
python -m unittest -v test_profiles.py
python generate_profiles.py
```

Python 3.9+ required. The generator reads the original INI and creates three complete variants under `generated/`; it does not edit the game, the original source or the original INI. Back up your installed `OblivionPerfFix.ini`, then manually copy one generated file over it (rename to `OblivionPerfFix.ini`). Use only the matching v2.0.0 DLL. Restart the game between variants. Restore the backup after testing.

Read [experiment 001](docs/001-gpu-pool.md) before testing. No C++ changes yet. No measured improvement yet.
