import unittest
from rendering_experiments import make_plan, commands, PROBE, SHADOW, FOG

OBSERVED = {
    "active": {"lumen": True, "virtual_shadows": True, "volumetric_fog": True,
               "nanite": True, "temporal_upscaler": True},
    "cvars": {PROBE: 16, SHADOW: 0.0, FOG: 8},
    "foliage_trim": 0, "frame_generation": False,
}


class RenderingTests(unittest.TestCase):
    def test_isolation(self):
        plan = make_plan(OBSERVED)
        self.assertEqual(len(plan["experiments"]), 4)
        self.assertEqual(plan["skipped"], {})
        self.assertEqual([x["expected_after"] for x in plan["experiments"]],
                         [{SHADOW: .5}, {FOG: 12}, {PROBE: 32}, {"FoliageDetailTrim": 1}])
        for item in plan["experiments"]:
            self.assertEqual(len(item["cvars"]) + len(item["fix_ini"]), 1)
        self.assertEqual(OBSERVED["cvars"][PROBE], 16)

    def test_missing_and_invalid(self):
        plan = make_plan({"frame_generation": False, "active": OBSERVED["active"],
                          "cvars": {PROBE: True, SHADOW: float("nan"), FOG: "8"}})
        self.assertEqual(plan["experiments"], [])
        self.assertEqual(len(plan["skipped"]), 4)

    def test_no_further_reduction(self):
        plan = make_plan({**OBSERVED, "cvars": {PROBE: 32, SHADOW: 2, FOG: 16},
                          "foliage_trim": 1})
        self.assertEqual(plan["experiments"], [])

    def test_confirm_active(self):
        self.assertEqual(make_plan({**OBSERVED, "active": {}})["experiments"], [])
        with self.assertRaises(ValueError):
            make_plan({**OBSERVED, "frame_generation": True})

    def test_commands_pairing(self):
        lines = commands(make_plan(OBSERVED))
        self.assertEqual(len(lines), 24)
        self.assertIn("-Scenario gpu-check", lines[0])
        self.assertIn("-Pass perf", lines[0])
        self.assertIn("-Scenario leyawiin-forest", commands(make_plan(OBSERVED), scenario="leyawiin-forest")[0])
        self.assertIn("-Pass all", commands(make_plan(OBSERVED), scenario="leyawiin-forest")[0])
        with self.assertRaises(ValueError):
            commands(make_plan(OBSERVED), scenario="invalid")
        self.assertIn("shadow-bias-A1", lines[0])
        self.assertIn("shadow-bias-B1", lines[1])
        self.assertIn("shadow-bias-B2", lines[2])
        self.assertIn("shadow-bias-A2", lines[3])
        self.assertNotIn("-Cvars", lines[0])
        self.assertIn(SHADOW, lines[1])
        self.assertIn("-FixIni @{ FoliageDetailTrim = 0 }", lines[18])
        self.assertIn("-FixIni @{ FoliageDetailTrim = 1 }", lines[19])
        with self.assertRaises(ValueError):
            commands(make_plan(OBSERVED), 2)


if __name__ == "__main__":
    unittest.main()
