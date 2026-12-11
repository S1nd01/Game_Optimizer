"""Isolate Nanite root capacity, foliage detail and Lumen RAM guard."""
from pathlib import Path
import re
from generate_profiles import SOURCE
from generate_texture_profiles import variants as texture_variants

OUTPUT = Path(__file__).resolve().parent / "generated" / "nanite-lumen"
GUARD = re.compile(rb"^[ \t]*LumenPriorRamReserveMB[ \t]*=", re.IGNORECASE | re.MULTILINE)


def set_key(source: bytes, key: bytes, original: int, value: int) -> bytes:
    pattern = re.compile(rb"^([ \t]*" + re.escape(key) + rb"[ \t]*=[ \t]*)([0-9]+)([ \t]*(?:[;#][^\r\n]*)?)(\r?$)", re.MULTILINE | re.IGNORECASE)
    matches = list(pattern.finditer(source))
    if len(matches) != 1 or int(matches[0].group(2)) != original:
        raise ValueError(f"Expected exactly one pristine {key!r}={original}")
    m = matches[0]
    return source[:m.start(2)] + str(value).encode("ascii") + source[m.end(2):]


def variants(source: bytes) -> dict[str, bytes]:
    if GUARD.search(source):
        raise ValueError("Use pristine upstream INI")
    previous = texture_variants(source)
    result = {}
    for memory in (0, 1):
        baseline = previous[f"memory-{memory}-vt-0-reserve-0"]
        # Insert after a known [Fixes] key from previous generator.
        anchor = re.search(rb"^AdaptiveUploadMemory=[01](\r?\n)", baseline, re.MULTILINE)
        if not anchor:
            raise ValueError("Missing prior profile anchor")
        pos, newline = anchor.end(), anchor.group(1)
        def guard(value):
            return baseline[:pos] + f"LumenPriorRamReserveMB={value}".encode("ascii") + newline + baseline[pos:]
        base = guard(0)
        # Verify defaults even in baseline.
        set_key(base, b"NaniteInitialRootPages", 3072, 3072)
        set_key(base, b"FoliageDetailTrim", 0, 0)
        result[f"memory-{memory}-baseline"] = base
        result[f"memory-{memory}-nanite-stock"] = set_key(base, b"NaniteInitialRootPages", 3072, 0)
        result[f"memory-{memory}-nanite-4096"] = set_key(base, b"NaniteInitialRootPages", 3072, 4096)
        result[f"memory-{memory}-foliage-trim"] = set_key(base, b"FoliageDetailTrim", 0, 1)
        result[f"memory-{memory}-lumen-ram-2048"] = guard(2048)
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
