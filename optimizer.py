"""Read-only adaptive planning and benchmark evaluation for Windows games."""
import argparse
import csv
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
from discovery import discover

ROOT = Path(__file__).resolve().parent
GAMES = {
    "oblivion-remastered": {
        "name": "Oblivion Remastered",
        "engine": "Unreal Engine 5",
        "generator": "games/oblivion-remastered/generate_profiles.py",
        "status": "experimental",
    },
}

def hardware():
    if os.name != "nt":
        raise RuntimeError("Hardware detection requires Windows.")
    script = (
        "$ErrorActionPreference='Stop'; "
        "[Console]::OutputEncoding=[System.Text.Encoding]::UTF8; "
        "$c=Get-CimInstance Win32_Processor; "
        "$m=Get-CimInstance Win32_ComputerSystem; "
        "$g=Get-CimInstance Win32_VideoController; "
        "[pscustomobject]@{cpu=@($c|ForEach-Object {$_.Name}); "
        "ram_bytes=$m.TotalPhysicalMemory; "
        "gpus=@($g|ForEach-Object {$_.Name})} | ConvertTo-Json -Compress"
    )
    p = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive",
                        "-Command", script], capture_output=True, check=True,
                       encoding="utf-8-sig", timeout=30)
    info = json.loads(p.stdout)
    info["nvidia"] = []
    smi = shutil.which("nvidia-smi")
    if smi:
        try:
            p = subprocess.run([smi, "--query-gpu=name,memory.total,driver_version",
                                "--format=csv,noheader,nounits"],
                               capture_output=True, check=True, text=True, timeout=15)
            for name, memory, driver in csv.reader(p.stdout.splitlines()):
                info["nvidia"].append({"name": name.strip(),
                                       "vram_mib": int(memory.strip()),
                                       "driver": driver.strip()})
        except (OSError, ValueError, subprocess.SubprocessError):
            info["nvidia_warning"] = "VRAM query unavailable"
    return info

def evaluate(samples, target):
    if target not in (30, 60):
        raise ValueError("Target must be 30 or 60")
    frames = list(samples)
    if len(frames) < 100 or any(not math.isfinite(x) or x <= 0 for x in frames):
        raise ValueError("At least 100 positive, finite frame durations required")
    total = math.fsum(frames)
    tail = sorted(frames, reverse=True)[:math.ceil(len(frames) * .01)]
    mean_fps = 1000 * len(frames) / total
    low = 1000 * len(tail) / math.fsum(tail)
    p99 = sorted(frames)[math.ceil(len(frames) * .99) - 1]
    return {"frames": len(frames), "duration_s": total / 1000,
            "average_fps": mean_fps, "one_percent_low_fps": low,
            "p99_frametime_ms": p99,
            "target_fps": target,
            "target_budget_ms": 1000 / target,
            "provisional_pass": total >= 60000 and mean_fps >= target and low >= .9 * target}

def load_csv(path, column):
    with open(path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or column not in reader.fieldnames:
            raise ValueError("Missing frame duration column: " + column)
        return [float(row[column]) for row in reader]

def plan(game, info, target):
    adapter = GAMES.get(game)
    ram = info.get("ram_bytes")
    gpus = info.get("nvidia") or []
    single_vram = gpus[0].get("vram_mib") if len(gpus) == 1 else None
    priorities = ["capture baseline; inspect frame pacing and utilization"]
    if isinstance(ram, (int, float)) and ram <= 16 * 1024**3:
        priorities.append("measure system memory pressure and paging")
    if single_vram is not None and single_vram <= 4096:
        priorities.append("measure VRAM pressure; test supported texture and streaming settings")
    priorities.append("test supported resolution scaling if GPU-bound")
    return {"game": game, "adapter": adapter, "hardware": info,
            "minimum_fps": 30, "target_fps": target, "priorities": priorities,
            "status": "baseline_required" if adapter else "unsupported_read_only",
            "writes_game_files": False,
            "fps_prediction": None}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    subs.add_parser("games")
    subs.add_parser("hardware")
    p = subs.add_parser("discover")
    p.add_argument("--steam-root", action="append")
    p.add_argument("--epic-dir")
    p.add_argument("--manual", action="append")
    p = subs.add_parser("plan")
    p.add_argument("game")
    p.add_argument("--target", type=int, choices=[30, 60], default=60)
    p = subs.add_parser("benchmark")
    p.add_argument("csv")
    p.add_argument("--column", default="frametime_ms")
    p.add_argument("--target", type=int, choices=[30, 60], default=60)
    p = subs.add_parser("generate")
    p.add_argument("game", choices=GAMES)
    args = parser.parse_args()
    try:
        if args.command == "games":
            result = GAMES
        elif args.command == "discover":
            result = discover(args.steam_root, args.epic_dir, args.manual)
        elif args.command == "hardware":
            result = hardware()
        elif args.command == "plan":
            result = plan(args.game, hardware(), args.target)
        elif args.command == "benchmark":
            samples = load_csv(args.csv, args.column)
            result = {"minimum": evaluate(samples, 30),
                      "desired": evaluate(samples, args.target)}
        else:
            subprocess.run([sys.executable, str(ROOT / GAMES[args.game]["generator"])],
                           cwd=ROOT, check=True)
            return
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        parser.exit(1, f"Error: {error}\n")

if __name__ == "__main__":
    main()
