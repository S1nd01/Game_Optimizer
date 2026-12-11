"""Compare matched real-world action durations, not frame intervals.

CSV columns: action,pair,reference_seconds,candidate_seconds.
Each pair must use the same action, starting conditions and endpoints.
The ratio measures observed relative pace, not engine DeltaTime.
"""
import argparse
import csv
import json
import math
from statistics import median


def summarize(rows):
    groups = {}
    seen = set()
    for row in rows:
        action = row["action"].strip()
        pair = row["pair"].strip()
        if not action or not pair or (action, pair) in seen:
            raise ValueError("Missing or repeated action/pair identifier")
        seen.add((action, pair))
        a, b = float(row["reference_seconds"]), float(row["candidate_seconds"])
        if not all(math.isfinite(x) and x > 0 for x in (a, b)):
            raise ValueError("Durations must be positive finite seconds")
        ratio = a / b
        if not math.isfinite(ratio) or ratio <= 0:
            raise ValueError("Invalid relative pace")
        groups.setdefault(action, []).append((a, b, ratio))
    if not groups:
        raise ValueError("No observations")
    result = {}
    for action, values in groups.items():
        if len(values) < 3:
            raise ValueError(f"{action}: need at least three matched pairs")
        ratios = [v[2] for v in values]
        result[action] = {
            "pairs": len(values),
            "reference_median_s": median(v[0] for v in values),
            "candidate_median_s": median(v[1] for v in values),
            "relative_pace_median": median(ratios),
            "relative_pace_min": min(ratios),
            "relative_pace_max": max(ratios),
            "median_deviation_percent": (median(ratios)-1)*100,
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    args = parser.parse_args()
    with open(args.csv, newline="", encoding="utf-8-sig") as f:
        print(json.dumps(summarize(csv.DictReader(f)), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
