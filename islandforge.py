"""Generate repeatable island blockouts for Roblox Studio without dependencies."""
from __future__ import annotations

import argparse
import math
import random
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Tile:
    x: int
    z: int
    height: int
    biome: str
    tree: bool = False


def generate(seed: int, radius: int = 12, cell: int = 10, trees: float = .12) -> tuple[Tile, ...]:
    """Generate an island grid; heights are measured above sea level in studs."""
    if not 4 <= radius <= 32:
        raise ValueError("radius must be between 4 and 32")
    if not 4 <= cell <= 30:
        raise ValueError("cell must be between 4 and 30")
    if not 0 <= trees <= .5:
        raise ValueError("trees must be between 0 and 0.5")
    rng = random.Random(seed)
    phase1, phase2 = rng.random() * math.tau, rng.random() * math.tau
    tiles = []
    for z in range(-radius, radius + 1):
        for x in range(-radius, radius + 1):
            d = math.hypot(x, z) / radius
            angle = math.atan2(z, x)
            edge = 0.92 + .065 * math.sin(angle * 3 + phase1) + .035 * math.cos(angle * 5 + phase2)
            if d >= edge:
                continue
            inland = 1 - d / edge
            wave = (math.sin(x * .57 + phase1) + math.cos(z * .49 + phase2)) * .7
            height = max(2, round(2 + inland * (cell * 1.8) + wave))
            biome = "sand" if inland < .19 else "stone" if inland > .63 and height > cell else "grass"
            tree = biome == "grass" and rng.random() < trees
            # Keep the center available as a building/spawn area.
            if abs(x) <= 1 and abs(z) <= 1:
                biome, tree, height = "grass", False, max(3, cell)
            tiles.append(Tile(x * cell, z * cell, height, biome, tree))
    return tuple(tiles)


def studio_script(tiles: tuple[Tile, ...], seed: int, cell: int, radius: int) -> str:
    """Return a self-contained script for Roblox Studio's Command Bar."""
    rows = []
    for t in tiles:
        rows.append(f'  {{{t.x}, {t.z}, {t.height}, "{t.biome}", {str(t.tree).lower()}}},')
    data = "\n".join(rows)
    width = (radius * 2 + 5) * cell
    return f'''-- IslandForge: seed {seed}. Run in Studio edit mode, not a live game.
-- Creates a new model; previous maps and Workspace.Terrain are not touched.
local tiles = {{
{data}
}}
local cell = {cell}
local size = {width}
local model = Instance.new("Model")
model.Name = "IslandForge_{seed}"
local land = Instance.new("Folder")
land.Name = "Land"
land.Parent = model
local foliage = Instance.new("Folder")
foliage.Name = "Foliage"
foliage.Parent = model
local materials = {{
    sand = {{Enum.Material.Sand, Color3.fromRGB(209, 190, 143)}},
    grass = {{Enum.Material.Grass, Color3.fromRGB(91, 140, 72)}},
    stone = {{Enum.Material.Slate, Color3.fromRGB(116, 123, 123)}},
}}
local function part(parent, name, size, position, material, color, shape)
    local p = Instance.new("Part")
    p.Name = name
    p.Anchored = true
    p.Size = size
    p.Position = position
    p.Material = material
    p.Color = color
    p.TopSurface = Enum.SurfaceType.Smooth
    p.BottomSurface = Enum.SurfaceType.Smooth
    if shape then p.Shape = shape end
    p.Parent = parent
    return p
end
local water = part(model, "WaterPreview", Vector3.new(size, 1, size),
    Vector3.new(0, -0.5, 0), Enum.Material.Glass, Color3.fromRGB(38, 133, 171))
water.Transparency = 0.45
water.CanCollide = false
water.CanTouch = false
for _, tile in ipairs(tiles) do
    local x, z, h, biome, tree = table.unpack(tile)
    local style = materials[biome]
    part(land, biome, Vector3.new(cell, h + 4, cell),
        Vector3.new(x, (h - 4) / 2, z), style[1], style[2])
    if tree then
        local trunk = cell * 0.48
        part(foliage, "Trunk", Vector3.new(cell * 0.15, trunk, cell * 0.15),
            Vector3.new(x, h + trunk / 2, z), Enum.Material.Wood, Color3.fromRGB(105, 78, 51))
        part(foliage, "Crown", Vector3.new(cell * 0.62, cell * 0.58, cell * 0.62),
            Vector3.new(x, h + trunk, z), Enum.Material.Grass,
            Color3.fromRGB(55, 116, 64), Enum.PartType.Ball)
    end
end
model.Parent = workspace
game:GetService("Selection"):Set({{model}})
print("IslandForge: created " .. #tiles .. " land tiles in " .. model.Name)
'''


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--radius", type=int, default=12, help="4–32 tiles")
    parser.add_argument("--cell", type=int, default=10, help="4–30 studs")
    parser.add_argument("--trees", type=float, default=.12, help="0–0.5 probability on grass")
    parser.add_argument("--output", type=Path, default=Path("island.lua"))
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)
    try:
        tiles = generate(args.seed, args.radius, args.cell, args.trees)
        script = studio_script(tiles, args.seed, args.cell, args.radius)
        with args.output.open("w" if args.overwrite else "x", encoding="utf-8") as file:
            file.write(script)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"IslandForge: {exc}\n")
    print(f"Generated {len(tiles)} tiles, {sum(t.tree for t in tiles)} trees: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
