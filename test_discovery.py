import json
from pathlib import Path
import tempfile
import unittest
from discovery import discover, read_vdf

class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.steam = self.root / "Steam"
        self.other = self.root / "Other Library"
        self.epic = self.root / "Epic"
        for p in (self.steam / "steamapps", self.other / "steamapps", self.epic):
            p.mkdir(parents=True)
    def manifest(self, library, appid, name, folder):
        (library / "steamapps/common" / folder).mkdir(parents=True, exist_ok=True)
        (library / "steamapps" / f"appmanifest_{appid}.acf").write_text(
            f'"AppState" {{ "appid" "{appid}" "name" "{name}" "installdir" "{folder}" }}',
            encoding="utf-8")
    def test_multiple_libraries_and_verified_adapter(self):
        (self.steam / "steamapps/libraryfolders.vdf").write_text(
            '"libraryfolders" { "1" { "path" ' + json.dumps(str(self.other)) + ' } }',
            encoding="utf-8")
        self.manifest(self.other, "2623190", "Oblivion", "Oblivion")
        self.manifest(self.steam, "123", "Unknown", "Unknown")
        rows = discover([self.steam], self.epic)["games"]
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["adapter"], "oblivion-remastered")
        self.assertIsNone(rows[1]["adapter"])
    def test_epic_and_manual(self):
        exe = self.root / "Game.exe"
        exe.touch()
        (self.epic / "good.item").write_text(json.dumps({
            "AppName":"a", "DisplayName":"Epic game", "InstallLocation":str(self.root)}))
        (self.epic / "bad.item").write_text("{")
        result = discover([], self.epic, [exe, self.root / "missing.exe"])
        self.assertEqual(len(result["games"]), 2)
        self.assertEqual(len(result["warnings"]), 2)
        self.assertTrue(all(g["adapter"] is None for g in result["games"]))
    def test_malformed_and_traversal(self):
        (self.steam / "steamapps/appmanifest_1.acf").write_text(
            '"AppState" { "appid" "1" "name" "Bad" "installdir" ".." }')
        (self.steam / "steamapps/appmanifest_2.acf").write_text('"AppState" {')
        result = discover([self.steam], self.epic)
        self.assertEqual(result["games"], [])
        self.assertEqual(len(result["warnings"]), 1)
    def test_vdf_escaped_path(self):
        p = self.root / "vdf"
        p.write_text(r'"root" { "path" "D:\\Steam Library" }')
        self.assertEqual(read_vdf(p)["root"]["path"], r"D:\Steam Library")
