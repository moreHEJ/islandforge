# IslandForge

A small, dependency-free Python CLI that generates repeatable island blockouts for Roblox Studio. Designed for developers who want to prototype an island before investing time in terrain sculpting and landscaping.

## Features

- Seeded island shape and height generation
- Sand, grass and stone regions
- Optional seeded tree placement
- Flat, clear central 3 × 3 tile area for a spawn or plaza
- Export to a standalone Roblox Studio Command Bar script
- No external packages, account credentials or network requests

## Quick start

Requirements: Python 3.10+ and Roblox Studio.

```bash
python islandforge.py --seed 42 --radius 12 --cell 10 --trees 0.12 --output island.lua
```

Open a **test place** in Roblox Studio in edit mode. Enable the Command Bar from the View menu, inspect the generated Lua file, paste its contents into the Command Bar, and run it. A new model named `IslandForge_42` is created and selected. Move, modify or delete the model as needed. This tool deliberately does not clear or write to existing native Roblox terrain.

| Option | Meaning | Default |
| --- | --- | --- |
| `--seed` | Reproduce an island | 42 |
| `--radius` | Island radius in tiles (4–32) | 12 |
| `--cell` | Tile width in studs (4–30) | 10 |
| `--trees` | Tree probability on eligible grass (0–0.5) | 0.12 |
| `--output` | Output Lua file | island.lua |
| `--overwrite` | Allow replacing an existing output | off |

A ready-to-use default example is included in `examples/default-island.lua`; you can reproduce it with the quick-start command. Use smaller radii for quick prototypes and larger radii only after checking part counts and performance.

## Development

From this repository root:

```bash
python -m unittest discover -s tests -v
```

The Python tests check deterministic output, tile geometry constraints, central clearing, input validation, and export behavior. The generated script still needs testing inside Roblox Studio; Python tests do not validate Studio runtime behavior.

## Scope and limitations

IslandForge generates a **blockout made of anchored parts**, not sculpted Roblox Terrain, smooth terrain meshes, natural water physics, pathfinding or production-ready art. Each land cell is a part, and each tree adds two parts. Large maps may require optimization and manual landscaping.

## Contributing

Issues and pull requests are welcome. Describe the problem, include a seed and parameters to reproduce it, and include tests for changes to the generator. See CONTRIBUTING.md.

Licensed under MIT.
