"""Isolate the frame deadline ceiling from the legacy streaming threshold."""
from pathlib import Path
import re
from generate_profiles import SOURCE
from generate_shader_profiles import variants as previous_variants

OUTPUT = Path(__file__).resolve().parent / "generated" / "frame-budget"
FLAG = re.compile(rb"^[ \t]*FrameBudgetTargetFPS[ \t]*=", re.IGNORECASE | re.MULTILINE)
SKIP = re.compile(rb"^([ \t]*StreamInHeavySkipMs[ \t]*=[ \t]*)([0-9]+)([ \t]*(?:[;#][^\r\n]*)?)(\r?\n|$)", re.IGNORECASE | re.MULTILINE)


def variants(source: bytes) -> dict[str, bytes]:
    if FLAG.search(source):
        raise ValueError("Use pristine upstream INI")
    previous = previous_variants(source)
    result = {}
    for memory in (0, 1):
        base = previous[f"memory-{memory}-pso-auto-adaptive-0"]
        matches = list(SKIP.finditer(base))
        if len(matches) != 1 or matches[0].group(2) != b"17":
            raise ValueError("Expected exactly one StreamInHeavySkipMs=17")
        for key, value in ((b"StreamInBudget", b"1"),
                           (b"StreamRegisterGranularity", b"1"),
                           (b"NpcCreationPacing", b"1")):
            p = re.compile(rb"^[ \t]*" + key + rb"[ \t]*=[ \t]*([0-9]+)[ \t]*(?:[;#][^\r\n]*)?\r?$",
                           re.IGNORECASE | re.MULTILINE)
            if p.findall(base) != [value]:
                raise ValueError(f"Unexpected prerequisite {key!r}")
        m = matches[0]
        newline = m.group(4) or (b"\r\n" if b"\r\n" in base else b"\n")
        prefix = b"" if m.group(4) else newline
        for threshold in (17, 28):
            line = m.group(1) + str(threshold).encode("ascii") + m.group(3) + m.group(4)
            for target in (0, 30):
                flag = prefix + f"FrameBudgetTargetFPS={target}".encode("ascii") + newline
                result[f"memory-{memory}-skip-{threshold}-target-{target}"] = (
                    base[:m.start()] + line + flag + base[m.end():])
    return result


def main():
    files = variants(SOURCE.read_bytes())
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        path = OUTPUT / f"{name}.ini"
        if path.exists() and path.read_bytes() != data:
            raise FileExistsError(f"Refusing to overwrite modified output: {path}")
    for name, data in files.items():
        path = OUTPUT / f"{name}.ini"
        if not path.exists():
            with path.open("xb") as output:
                output.write(data)
        print(path)


if __name__ == "__main__":
    main()
