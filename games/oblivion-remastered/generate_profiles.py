"""Generate controlled GPU pool experiments from the pinned upstream INI."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "upstream" / "src" / "OblivionPerfFix" / "OblivionPerfFix.ini"
OUTPUT = ROOT / "generated"
LIMITS = (384, 256, 128)
SECTION = re.compile(rb"^[ \t]*\[([^\]]+)\][ \t]*(?:[;#].*)?$")
KEY = re.compile(rb"^([ \t]*GpuPoolKeepMB[ \t]*=[ \t]*)(\d+)([ \t]*(?:[;#].*)?)$", re.IGNORECASE)


def with_pool_limit(source: bytes, limit: int) -> bytes:
    """Change exactly one active key under [Fixes], preserving other bytes."""
    if limit not in LIMITS:
        raise ValueError("Unsupported experiment")
    section = b""
    matches = 0
    result = []
    for line in source.splitlines(keepends=True):
        body = line.rstrip(b"\r\n")
        ending = line[len(body):]
        header = SECTION.fullmatch(body.removeprefix(b"\xef\xbb\xbf"))
        if header:
            section = header.group(1).lower()
        match = KEY.fullmatch(body) if section == b"fixes" else None
        if match:
            matches += 1
            if int(match.group(2)) != 384:
                raise ValueError("Unexpected upstream default: expected 384")
            line = match.group(1) + str(limit).encode("ascii") + match.group(3) + ending
        result.append(line)
    if matches != 1:
        raise ValueError(f"Expected one GpuPoolKeepMB under [Fixes], found {matches}")
    return b"".join(result)


def main() -> None:
    source = SOURCE.read_bytes()
    variants = {limit: with_pool_limit(source, limit) for limit in LIMITS}
    OUTPUT.mkdir(exist_ok=True)
    for limit, data in variants.items():
        path = OUTPUT / f"OblivionPerfFix-pool-{limit}.ini"
        if path.exists() and path.read_bytes() != data:
            raise FileExistsError(f"Refusing to overwrite modified output: {path}")
        if not path.exists():
            with path.open("xb") as output:
                output.write(data)
        print(path)


if __name__ == "__main__":
    main()
