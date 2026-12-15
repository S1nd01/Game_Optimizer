"""Read-only installed-game discovery; no game processes are launched."""
import json
import os
from pathlib import Path
import re

TOKEN = re.compile(r'\s+|//[^\r\n]*|"(?:\\.|[^"\\])*"|[{}]|[^\s{}"]+')

def read_vdf(path):
    text = path.read_text(encoding="utf-8-sig", errors="strict")
    tokens = []
    pos = 0
    while pos < len(text):
        match = TOKEN.match(text, pos)
        if not match:
            raise ValueError("Malformed VDF")
        token = match.group()
        pos = match.end()
        if token.isspace() or token.startswith("//"):
            continue
        tokens.append(token)
    def value(token):
        return re.sub(r'\\(["\\])', r'\1', token[1:-1]) if token.startswith('"') else token
    def parse(i, nested=False, depth=0):
        if depth > 64:
            raise ValueError("VDF nesting limit")
        result = {}
        while i < len(tokens):
            key = tokens[i]
            i += 1
            if key == "}":
                if not nested:
                    raise ValueError("Unexpected closing brace")
                return result, i
            if key == "{" or i >= len(tokens) or tokens[i] == "}":
                raise ValueError("Missing VDF key/value")
            item = tokens[i]
            i += 1
            if item == "{":
                item, i = parse(i, True, depth+1)
            else:
                item = value(item)
            result[value(key).lower()] = item
        if nested:
            raise ValueError("Unclosed VDF block")
        return result, i
    return parse(0)[0]

STEAM_ADAPTERS = {"2623190": "oblivion-remastered"}

def safe_child(root, name):
    if not isinstance(name, str) or not name or Path(name).is_absolute():
        return None
    root = root.resolve()
    candidate = (root / name).resolve()
    if candidate == root or root not in candidate.parents:
        return None
    return candidate

def default_steam_roots():
    roots = []
    if os.name == "nt":
        import winreg
        for hive, key in [(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam"),
                          (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam")]:
            try:
                with winreg.OpenKey(hive, key) as handle:
                    name = "SteamPath" if hive == winreg.HKEY_CURRENT_USER else "InstallPath"
                    roots.append(Path(winreg.QueryValueEx(handle, name)[0]))
            except OSError:
                pass
    for var in ("ProgramFiles(x86)", "ProgramFiles"):
        if os.environ.get(var):
            roots.append(Path(os.environ[var]) / "Steam")
    return roots

def steam_games(roots, warnings):
    libraries = set()
    for root in roots:
        root = Path(root).resolve()
        libraries.add(root)
        file = root / "steamapps" / "libraryfolders.vdf"
        if not file.is_file():
            continue
        try:
            entries = read_vdf(file).get("libraryfolders", {})
            if not isinstance(entries, dict):
                raise ValueError("Invalid library list")
            for key, entry in entries.items():
                if not key.isdigit():
                    continue
                path = entry.get("path") if isinstance(entry, dict) else entry
                if isinstance(path, str) and Path(path).is_absolute():
                    libraries.add(Path(path).resolve())
        except (OSError, ValueError) as exc:
            warnings.append(f"{file}: {exc}")
    for library in sorted(libraries):
        for manifest in sorted((library / "steamapps").glob("appmanifest_*.acf")):
            try:
                data = read_vdf(manifest).get("appstate")
                if not isinstance(data, dict):
                    raise ValueError("Missing AppState")
                appid, title = data.get("appid"), data.get("name")
                if not isinstance(appid, str) or not appid.isdigit() or not isinstance(title, str):
                    raise ValueError("Missing app ID/name")
                if manifest.stem != "appmanifest_" + appid:
                    raise ValueError("Manifest ID mismatch")
                path = safe_child(library / "steamapps" / "common", data.get("installdir"))
                if path is None or not path.is_dir():
                    continue
                yield {"launcher": "steam", "id": appid, "name": title,
                       "path": str(path), "adapter": STEAM_ADAPTERS.get(appid)}
            except (OSError, ValueError) as exc:
                warnings.append(f"{manifest}: {exc}")

def epic_games(folder, warnings):
    for manifest in sorted(Path(folder).glob("*.item")):
        try:
            data = json.loads(manifest.read_text(encoding="utf-8-sig"))
            if not isinstance(data, dict):
                raise ValueError("Invalid Epic manifest")
            if data.get("bIsIncompleteInstall") or data.get("bIsDLC"):
                continue
            appid, title, install = (data.get(key) for key in
                                    ("AppName", "DisplayName", "InstallLocation"))
            if not all(isinstance(x, str) and x for x in (appid, title, install)):
                continue
            path = Path(install)
            if path.is_absolute() and path.is_dir():
                yield {"launcher": "epic", "id": appid, "name": title,
                       "path": str(path.resolve()), "adapter": None}
        except (OSError, ValueError) as exc:
            warnings.append(f"{manifest}: {exc}")

def discover(steam_roots=None, epic_dir=None, manual=None):
    warnings = []
    if steam_roots is None:
        steam_roots = default_steam_roots()
    if epic_dir is None and os.environ.get("ProgramData"):
        epic_dir = Path(os.environ["ProgramData"]) / "Epic/EpicGamesLauncher/Data/Manifests"
    games = list(steam_games(steam_roots, warnings))
    if epic_dir is not None:
        games.extend(epic_games(epic_dir, warnings))
    for raw in manual or []:
        path = Path(raw).resolve()
        if not path.is_file() or path.suffix.lower() != ".exe":
            warnings.append(f"{raw}: not an existing .exe")
            continue
        games.append({"launcher": "manual", "id": str(path), "name": path.stem,
                      "path": str(path.parent), "executable": str(path), "adapter": None})
    unique = {(g["launcher"], g["id"], g["path"]): g for g in games}
    return {"games": sorted(unique.values(), key=lambda g: (g["name"].casefold(), g["path"])),
            "warnings": warnings}
