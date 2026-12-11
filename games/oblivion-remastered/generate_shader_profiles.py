"""Isolate startup PSO worker count and adaptive menu dispatch pacing."""
from pathlib import Path
import re
from generate_profiles import SOURCE
from generate_nanite_lumen_profiles import variants as previous_variants

OUTPUT = Path(__file__).resolve().parent / "generated" / "shader"
FLAG = re.compile(rb"^[ \t]*AdaptivePsoMenuBudget[ \t]*=", re.IGNORECASE | re.MULTILINE)
POOL = re.compile(rb"^([ \t]*PsoCompileThreadPool[ \t]*=[ \t]*)(-?[0-9]+)([ \t]*(?:[;#][^\r\n]*)?)(\r?\n|$)", re.IGNORECASE | re.MULTILINE)


def variants(source: bytes) -> dict[str, bytes]:
    if FLAG.search(source):
        raise ValueError("Use pristine upstream INI")
    previous = previous_variants(source)
    result = {}
    for memory in (0, 1):
        base = previous[f"memory-{memory}-baseline"]
        matches = list(POOL.finditer(base))
        if len(matches) != 1 or matches[0].group(2) != b"-1":
            raise ValueError("Expected exactly one PsoCompileThreadPool=-1")
        for key, value in ((b"TaskWaitDeadlockGuard", b"1"),
                           (b"PsoPrecompileFast", b"1"),
                           (b"PsoPrecompileFastBudgetMs", b"4"),
                           (b"PsoPrecompileColdQueue", b"1000"),
                           (b"PsoPrecompileFastInGameMenus", b"0"),
                           (b"ShaderScreenAfterDriverChange", b"1")):
            p = re.compile(rb"^[ \t]*" + key + rb"[ \t]*=[ \t]*(-?[0-9]+)[ \t]*(?:[;#][^\r\n]*)?\r?$",
                           re.IGNORECASE | re.MULTILINE)
            values = p.findall(base)
            if values != [value]:
                raise ValueError(f"Unexpected prerequisite {key!r}")
        m = matches[0]
        newline = m.group(4) or (b"\r\n" if b"\r\n" in base else b"\n")
        prefix = b"" if m.group(4) else newline
        for label, threads in (("auto", -1), ("4", 4), ("6", 6)):
            pool_line = m.group(1) + str(threads).encode("ascii") + m.group(3) + m.group(4)
            for adaptive in (0, 1):
                flag = prefix + f"AdaptivePsoMenuBudget={adaptive}".encode("ascii") + newline
                result[f"memory-{memory}-pso-{label}-adaptive-{adaptive}"] = (
                    base[:m.start()] + pool_line + flag + base[m.end():])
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
