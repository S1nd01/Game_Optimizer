"""Build v0.9.0-alpha profiles; never edit the installed game."""
from pathlib import Path
import re
from generate_profiles import SOURCE
from generate_frame_budget_profiles import variants as frame_variants

OUTPUT = Path(__file__).resolve().parent / "generated" / "alpha"


def replace_fix(data, key, old, new):
    # Restrict the replacement to a unique active key in [Fixes].
    section = None
    pattern = re.compile(rb"^([ \t]*" + key.encode("ascii") + rb"[ \t]*=[ \t]*)(-?\d+)([ \t]*(?:[;#].*)?)$", re.I)
    lines = data.splitlines(keepends=True)
    found = []
    for i, line in enumerate(lines):
        body = line.rstrip(b"\r\n")
        ending = line[len(body):]
        header = re.fullmatch(rb"[ \t]*\[([^\]]+)\][ \t]*(?:[;#].*)?", body.removeprefix(b"\xef\xbb\xbf"))
        if header:
            section = header.group(1).lower()
        match = pattern.fullmatch(body)
        if match:
            found.append((i, section, match, ending))
    if len(found) != 1 or found[0][1] != b"fixes" or int(found[0][2].group(2)) != old:
        raise ValueError(f"Expected one [Fixes] {key}={old}")
    i, _, match, ending = found[0]
    lines[i] = match.group(1) + str(new).encode("ascii") + match.group(3) + ending
    return b"".join(lines)


def variants(source):
    prev = frame_variants(source)
    baseline = prev["memory-0-skip-17-target-0"]
    # Confirm all upstream prerequisites, including physics mode.
    for key, value in (("PhysicsSubstepCap", 1), ("VtStreamingUploads", 0),
                       ("ResidencyFreshNew", 1), ("UploadMemoryKeep", 1),
                       ("UploadPagePreGrow", 1), ("GpuPoolKeepMB", 384)):
        replace_fix(baseline, key, value, value)
    memory = prev["memory-1-skip-17-target-0"]
    physics = replace_fix(baseline, "PhysicsSubstepCap", 1, 0)
    lab = memory
    for key, old, new in (("AdaptiveVtStreaming", 0, 1),
                          ("ResidencyLocalReserveMB", 0, 256),
                          ("LumenPriorRamReserveMB", 0, 2048),
                          ("PsoCompileThreadPool", -1, 6),
                          ("AdaptivePsoMenuBudget", 0, 1),
                          ("FrameBudgetTargetFPS", 0, 30),
                          ("StreamInHeavySkipMs", 17, 28),
                          ("FoliageDetailTrim", 0, 1)):
        lab = replace_fix(lab, key, old, new)
    return {
        "alpha-00-baseline": baseline,
        "alpha-01-memory": memory,
        "alpha-02-physics-stock": physics,
        "alpha-03-integrated-lab": lab,
    }


def main():
    profiles = variants(SOURCE.read_bytes())
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name, data in profiles.items():
        path = OUTPUT / f"{name}.ini"
        if path.exists() and path.read_bytes() != data:
            raise FileExistsError(f"Refusing to overwrite modified output: {path}")
    for name, data in profiles.items():
        path = OUTPUT / f"{name}.ini"
        if not path.exists():
            with path.open("xb") as f:
                f.write(data)
        print(path)


if __name__ == "__main__":
    main()
