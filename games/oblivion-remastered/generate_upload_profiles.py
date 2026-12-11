"""Four controlled GPU pool / upload policy combinations."""
from pathlib import Path
import re
from generate_profiles import SOURCE
from generate_adaptive_profiles import variants as pool_variants

OUTPUT = Path(__file__).resolve().parent / "generated" / "upload"
UPLOAD_KEY = re.compile(rb"^[ \t]*AdaptiveUploadMemory[ \t]*=", re.IGNORECASE | re.MULTILINE)
POOL_KEY = re.compile(rb"^AdaptiveGpuPool=([01])(\r?\n)", re.MULTILINE)


def variants(source: bytes) -> dict[str, bytes]:
    if UPLOAD_KEY.search(source):
        raise ValueError("AdaptiveUploadMemory already exists; use the pristine upstream INI")
    result = {}
    for pool, data in enumerate(pool_variants(source).values()):
        matches = list(POOL_KEY.finditer(data))
        if len(matches) != 1 or matches[0].group(1) != str(pool).encode("ascii"):
            raise ValueError("Unexpected GPU pool flag")
        anchor = matches[0]
        pos, newline = anchor.end(), anchor.group(2)
        for upload in (0, 1):
            flag = b"AdaptiveUploadMemory=" + str(upload).encode("ascii") + newline
            result[f"pool-{pool}-upload-{upload}"] = data[:pos] + flag + data[pos:]
    return result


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
