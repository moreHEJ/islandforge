import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from islandforge import generate, main, studio_script


class IslandTests(unittest.TestCase):
    def test_seed_is_repeatable(self):
        self.assertEqual(generate(42), generate(42))
        self.assertNotEqual(generate(42), generate(43))

    def test_grid_bounds_and_unique_coordinates(self):
        tiles = generate(99, 12, 8)
        self.assertGreater(len(tiles), 100)
        self.assertEqual(len(tiles), len({(t.x, t.z) for t in tiles}))
        self.assertTrue(all(abs(t.x) <= 96 and abs(t.z) <= 96 and t.height >= 2 for t in tiles))

    def test_clear_center_and_valid_tree_biomes(self):
        tiles = generate(0, trees=.5)
        center = [t for t in tiles if abs(t.x) <= 10 and abs(t.z) <= 10]
        self.assertEqual(len(center), 9)
        self.assertTrue(all(t.biome == "grass" and not t.tree and t.height == 10 for t in center))
        self.assertTrue(all(not t.tree or t.biome == "grass" for t in tiles))
        self.assertFalse(any(t.tree for t in generate(0, trees=0)))

    def test_invalid_args(self):
        for kwargs in ({"radius": 3}, {"radius": 33}, {"cell": 0}, {"trees": -1}, {"trees": float("nan")}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                generate(0, **kwargs)

    def test_script_contains_data_and_is_non_destructive(self):
        tiles = generate(42)
        script = studio_script(tiles, 42, 10, 12)
        self.assertIn("IslandForge_42", script)
        self.assertIn("model.Parent = workspace", script)
        self.assertNotIn(":Destroy(", script)
        self.assertNotIn(":Clear(", script)
        self.assertEqual(script.count('  {'), len(tiles))

    def test_cli_writes_and_protects_existing_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "island.lua"
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main(["--output", str(out), "--seed", "123"]), 0)
                original = out.read_text()
                with self.assertRaises(SystemExit):
                    main(["--output", str(out)])
                self.assertEqual(out.read_text(), original)
                self.assertEqual(main(["--output", str(out), "--overwrite"]), 0)
                self.assertNotEqual(out.read_text(), original)


if __name__ == "__main__":
    unittest.main()
