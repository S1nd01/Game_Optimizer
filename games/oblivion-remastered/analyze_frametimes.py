"""Summarize a gameplay-only PresentMon CSV for one process and swap chain."""
import argparse
import csv
import json
import math
from statistics import mean


def summarize(values):
    if not values or any(not math.isfinite(v) or v <= 0 for v in values):
        raise ValueError("Frame intervals must be finite and positive")
    ordered = sorted(values)
    n = len(ordered)
    seconds = sum(ordered) / 1000
    def percentile(p):
        return ordered[math.ceil(n * p) - 1]
    def low(fraction):
        return 1000 / mean(ordered[-math.ceil(n * fraction):])
    return {
        "frames": n, "interval_seconds": seconds,
        "mean_fps": n / seconds, "1pct_low_fps": low(.01),
        "0.1pct_low_fps": low(.001), "p99_ms": percentile(.99),
        "p99.9_ms": percentile(.999),
        "over_50ms_per_min": sum(v > 50 for v in ordered) * 60 / seconds,
        "over_100ms_per_min": sum(v > 100 for v in ordered) * 60 / seconds,
    }


def read_intervals(stream, column):
    reader = csv.DictReader(stream)
    if not reader.fieldnames or column not in reader.fieldnames:
        raise ValueError(f"Missing interval column: {column}")
    identities = [k for k in ("Application", "ProcessID", "SwapChainAddress") if k in reader.fieldnames]
    seen = set()
    values = []
    for i, row in enumerate(reader, 2):
        seen.add(tuple(row[k] for k in identities))
        if len(seen) > 1:
            raise ValueError("Multiple processes or swap chains; filter the capture first")
        raw = row[column]
        if i == 2 and raw in (None, "", "0", "0.0"):
            continue  # initial present may not have a previous interval
        try:
            values.append(float(raw))
        except (ValueError, TypeError) as error:
            raise ValueError(f"Invalid frame interval at CSV row {i}") from error
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="+")
    parser.add_argument("--column", default="MsBetweenPresents", help="positive interval in milliseconds, not a timestamp")
    args = parser.parse_args()
    for path in args.csv:
        with open(path, newline="", encoding="utf-8-sig") as stream:
            result = summarize(read_intervals(stream, args.column))
        print(json.dumps({"file": path, "column": args.column, **result}, indent=2))


if __name__ == "__main__":
    main()
