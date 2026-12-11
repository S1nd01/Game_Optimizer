"""Generate reviewable, single-variable rendering benchmark commands.

Input is manually recorded, verified CVar readback from the actual game.
This program never launches the game or changes any installed configuration.
"""
import argparse
import json
import math
from pathlib import Path

PROBE = "r.Lumen.ScreenProbeGather.DownsampleFactor"
SHADOW = "r.Shadow.Virtual.ResolutionLodBiasDirectional"
FOG = "r.VolumetricFog.GridPixelSize"


def number(value):
    return type(value) is int or (type(value) is float and math.isfinite(value))


def make_plan(observed):
    if not isinstance(observed, dict):
        raise ValueError("Expected an object containing active features and cvars")
    active = observed.get("active", {})
    cvars = observed.get("cvars", {})
    if not isinstance(active, dict) or not isinstance(cvars, dict):
        raise ValueError("active and cvars must be objects")
    if observed.get("frame_generation") is not False:
        raise ValueError("Confirm that frame generation is off before planning")
    experiments = []
    skipped = {}

    def add(name, feature, key, candidate):
        old = cvars.get(key)
        if active.get(feature) is not True:
            skipped[name] = "Feature not confirmed active"
        elif not number(old):
            skipped[name] = "Missing or invalid measured CVar"
        else:
            new = candidate(old)
            if new is None or new <= old:
                skipped[name] = "No supported conservative next step"
            else:
                experiments.append({"name": name, "cvars": {key: new},
                                    "fix_ini": {}, "expected_before": {key: old},
                                    "expected_after": {key: new}})

    # These are experimental steps, not universal recommended values.
    add("shadow-bias", "virtual_shadows", SHADOW,
        lambda old: min(old + 0.5, 2.0) if -2 <= old < 2 else None)
    add("fog-grid", "volumetric_fog", FOG,
        lambda old: {4: 6, 6: 8, 8: 12, 12: 16}.get(old))
    add("lumen-probes", "lumen", PROBE,
        lambda old: {8: 16, 16: 32}.get(old))
    if active.get("nanite") is True and active.get("temporal_upscaler") is True and observed.get("foliage_trim") == 0 and type(observed.get("foliage_trim")) is int:
        experiments.append({"name": "foliage-trim", "cvars": {},
                            "fix_ini": {"FoliageDetailTrim": 1},
                            "expected_before": {"FoliageDetailTrim": 0},
                            "expected_after": {"FoliageDetailTrim": 1}})
    else:
        skipped["foliage-trim"] = "Confirm Nanite, temporal upscaler and FoliageDetailTrim=0"
    return {"experiments": experiments, "skipped": skipped}


def commands(plan, repeats=3, scenario="gpu-check"):
    if scenario not in ("gpu-check", "leyawiin-forest", "cheydinhal"):
        raise ValueError("Unsupported benchmark scenario")
    if type(repeats) is not int or not 3 <= repeats <= 10:
        raise ValueError("Use 3..10 paired runs")
    # Only use known labels, CVar keys and finite numeric values from make_plan.
    pass_mode = "perf" if scenario == "gpu-check" else "all"
    common = (r".\tools\Run-Benchmark.ps1" + f" -Scenario {scenario} -Profile own"
              f" -Session fresh -After close -MenuPsoWait -Pass {pass_mode}")
    output = []
    for exp in plan["experiments"]:
        name = exp["name"]
        if name not in ("shadow-bias", "fog-grid", "lumen-probes", "foliage-trim"):
            raise ValueError("Unknown experiment")
        for i in range(1, repeats + 1):
            # Alternate order to reduce thermal/order bias across pairs.
            a = common + f" -Label render-{name}-A{i}"
            b = common + f" -Label render-{name}-B{i}"
            if exp["cvars"]:
                items = []
                for key, value in exp["cvars"].items():
                    if key not in (PROBE, SHADOW, FOG) or not number(value):
                        raise ValueError("Invalid CVar")
                    items.append(f"'{key}' = {value}")
                b += " -Cvars @{ " + "; ".join(items) + " }"
            if exp["fix_ini"]:
                if exp["fix_ini"] != {"FoliageDetailTrim": 1}:
                    raise ValueError("Unexpected INI override")
                a += " -FixIni @{ FoliageDetailTrim = 0 }"
                b += " -FixIni @{ FoliageDetailTrim = 1 }"
            output.extend((a, b) if i % 2 else (b, a))
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observed", type=Path)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--scenario", choices=("gpu-check", "leyawiin-forest", "cheydinhal"), default="gpu-check")
    args = parser.parse_args()
    plan = make_plan(json.loads(args.observed.read_text(encoding="utf-8-sig")))
    print("# Candidate readback expectations (verify after every load)")
    print(json.dumps(plan, indent=2))
    print("# Review commands; execute individually from upstream checkout only after setup.")
    print("\n".join(commands(plan, args.repeats, args.scenario)))


if __name__ == "__main__":
    main()
