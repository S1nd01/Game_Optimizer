"""Generate controlled VT/residency profiles with earlier policies fixed."""
from pathlib import Path
import re
from generate_profiles import SOURCE
from generate_upload_profiles import variants as memory_variants

OUTPUT = Path(__file__).resolve().parent / "generated" / "texture-residency"
EXISTING = re.compile(rb"^[ \t]*(AdaptiveVtStreaming|ResidencyLocalReserveMB)[ \t]*=", re.IGNORECASE | re.MULTILINE)
ANCHOR = re.compile(rb"^AdaptiveUploadMemory=([01])(\r?\n)", re.MULTILINE)


def variants(source: bytes) -> dict[str, bytes]:
    if EXISTING.search(source):
        raise ValueError("Use pristine upstream INI")
    previous = memory_variants(source)
    result = {}
    for memory in (0, 1):
        data = previous[f"pool-{memory}-upload-{memory}"]
        matches = list(ANCHOR.finditer(data))
        if len(matches) != 1:
            raise ValueError("Expected one upload policy flag")
        anchor = matches[0]
        pos, newline = anchor.end(), anchor.group(2)
        for vt in (0, 1):
            for reserve in (0, 256):
                flags = (f"AdaptiveVtStreaming={vt}".encode() + newline
                         + f"ResidencyLocalReserveMB={reserve}".encode() + newline)
                result[f"memory-{memory}-vt-{vt}-reserve-{reserve}"] = data[:pos] + flags + data[pos:]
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
