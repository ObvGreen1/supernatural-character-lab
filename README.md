# Supernatural Character Lab

A Minecraft 26.3 (Fabric, Java 25) development tool for previewing your own Blockbench models:
characters, creatures, vehicles, weapons, props, furniture, environments and buildings.

## Build and test
- `gradlew.bat build` builds `build\libs\*.jar` and runs the unit tests. Install the JAR with Fabric Loader and Fabric API.
- `gradlew.bat runClient` starts the development client. Cheats must be on to use the commands.
- `gradlew.bat runClientGameTest` builds demo assets, spawns them and saves screenshots to `build\run\clientGameTest\screenshots`.
  The demo assets are generated in `src\gametest`, which also serves as a worked example.
- Set `LAB_MODELS` to a models folder before `gradlew.bat test` to check that every file in it parses.

## Folders (under `config\supernatural_character_lab\`)
| Category | Folder | ID |
|---|---|---|
| Characters (old location, still works) | `models\CHR-001` to `CHR-025` | CHR |
| Characters | `assets\characters\CHR-026` | CHR |
| Creatures / vehicles / weapons | `assets\creatures`, `vehicles`, `weapons` | CRE, VEH, WPN |
| Props / furniture | `assets\props`, `furniture` | PROP, FUR |
| Environment / buildings | `assets\environment`, `buildings` | ENV, BLD |

IDs are the prefix, a hyphen and three digits. Each `.bbmodel` in a folder is a variant
(lowercase letters, numbers, `_`). Run reload after changing files.

## Model format
`.bbmodel` only: cubes, meshes (triangles and quads), nested groups and embedded PNG textures.
16 units = 1 block, Y is up, models face north (-Z). Group names become component ids (lowercased).
Animations stored inside the .bbmodel are not imported.

## asset.json (optional)
```json
{
  "name": "Demo truck",
  "scale": 1.0,
  "materials": { "glass": "translucent", "lamp": "emissive" },
  "components": { "door_left": { "states": { "open": { "rotation": [0, -65, 0] } } } },
  "animations": { "roll": { "length": 2, "loop": true,
    "tracks": { "wheel_1": { "rotation": [[0, 0, 0, 0], [2, 360, 0, 0]] } } } },
  "attachments": { "vehicle_driver": { "component": "body" } }
}
```
- Materials are keyed by texture name: `cutout` (default), `opaque`, `translucent`, `emissive` (full brightness,
  on/off transparency only; it does not light the world).
- States and keyframes take `rotation` (degrees), `position` (units) and `scale`. Keys are `[seconds, x, y, z]`,
  interpolated linearly. Movement turns around the group origin and carries child groups.
- A character uses the same format, with groups `head`, `left_arm`, `right_arm`, `left_leg`, `right_leg`.

## Commands (`/spasset`)
`list [category]`, `spawn <id> [variant] [count]`, `info <id>`, `pose <id> idle|tpose|walk|sit`,
`animation <id> <name>`, `animation stop|reset <id>`, `component list <id>`,
`component set <id> <component> <state|rest>`, `showcase`, `reload`, `remove [all]`.

`/spchar` keeps `list`, `spawn`, `info`, `pose`, `showcase`, `remove` and `reload` for characters.

## Code layout
`model` parses geometry, `asset` handles discovery, metadata, validation and keyframes,
`PreviewEntity` and `Lab` are the server side, and `client` renders.

## Not implemented
- GLB/glTF. Export through Blockbench for now.
- Attaching items to attachment points (they are only declared and checked).
- Animation pause and speed, and restarting from the first frame.
- Normal, roughness and metallic maps; entity shadows; an inspection screen.
- Models load on first use, on the game thread, so very large ones may stutter. Performance is not measured.
- Previews have no collision and stay at the height where they were spawned.
