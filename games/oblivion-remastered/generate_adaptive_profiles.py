"""Produce identical A/B INIs except for the opt-in adaptive policy."""
from pathlib import Path
import re

from generate_profiles import SOURCE, with_pool_limit

OUTPUT = Path(__file__).resolve().parent / "generated" / "adaptive"
KEY = re.compile(rb"^\s*AdaptiveGpuPool\s*=", re.IGNORECASE | re.MULTILINE)
ANCHOR = re.compile(rb"^([ \t]*GpuPoolKeepMB[ \t]*=[ \t]*384[ \t]*(?:[;#][^\r\n]*)?)(\r?\n|$)", re.MULTILINE | re.IGNORECASE)


def variants(source: bytes) -> dict[str, bytes]:
    if KEY.search(source):
        raise ValueError("AdaptiveGpuPool already exists; use the pristine upstream INI")
    baseline = with_pool_limit(source, 384)
    if baseline != source:
        raise ValueError("Baseline differs from upstream")
    anchors = list(ANCHOR.finditer(baseline))
    if len(anchors) != 1:
        raise ValueError("Expected exactly one 384 MiB pool key")
    anchor = anchors[0]
    newline = anchor.group(2) or (b"\r\n" if b"\r\n" in baseline else b"\n")
    pos = anchor.end()
    prefix = b"" if anchor.group(2) else newline

    def insert(data: bytes, flag: int) -> bytes:
        return data[:pos] + prefix + b"AdaptiveGpuPool=" + str(flag).encode("ascii") + newline + data[pos:]

    return {"baseline-384": insert(baseline, 0), "adaptive-384": insert(baseline, 1)}


def main() -> None:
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
