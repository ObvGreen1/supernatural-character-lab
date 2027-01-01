# Supernatural Character Lab

A Minecraft 26.3 (Fabric, Java 25) development tool for previewing Blockbench assets:
characters, creatures, vehicles, weapons, props, furniture, environments and buildings.
The same preview entity, renderer, material, component and animation framework handles every
category; there is no per-vehicle or per-character special-case renderer.

Full technical reference: [docs/ASSET_FRAMEWORK.md](docs/ASSET_FRAMEWORK.md).
Committed asset library and status: [docs/ASSET_INVENTORY.md](docs/ASSET_INVENTORY.md) (characters
in `assets/characters/`, new-style assets in `assets/<category>/<ID>/`, generator in `tools/spchar/`).

## Build and test

- `gradlew.bat build` builds `build\libs\*.jar` and runs the JUnit tests.
  Install the JAR with Fabric Loader and Fabric API.
- `gradlew.bat test` runs the unit tests (JUnit 5 only, no extra dependencies).
- `gradlew.bat runClient` starts the development client. Cheats must be on to use commands.
  Its config root is `run\config\supernatural_character_lab\`; place the legacy
  `models\CHR-001` ... `models\CHR-025` folders and/or new-style `assets\<category>\<ID>`
  folders there before launching. Missing model files intentionally fall back to the grey
  placeholder mannequin and report `model file not found` from `/spchar info` or
  `/spasset info`.
- `gradlew.bat runClientGameTest` (configured in `build.gradle` with `enableGameTests = true`)
  generates original demo assets, verifies demo dimensions/components/attachments, spawns
  vehicles/props/buildings and characters, asserts command results and writes screenshots to
  `build\run\clientGameTest\screenshots`. With `LAB_MODELS` set it also copies CHR-001..CHR-025
  into the disposable GameTest config, reloads them and captures one screenshot per model
  variant.
- Set `LAB_MODELS` to a models folder before `gradlew.bat test --no-daemon --rerun-tasks` to run
  the full compatibility audit of CHR-001..CHR-025: parsing, PNG decoding, UVs, hierarchy, roles,
  proportions, poses and multiple variants.

## Folders (under `config\supernatural_character_lab\`)

| Category | New folder | Legacy folder (still supported) | ID prefix |
|---|---|---|---|
| Characters | `assets\characters\CHR-026` | `models\CHR-001` … `models\CHR-025` | CHR |
| Creatures | `assets\creatures\CRE-001` | — | CRE |
| Vehicles | `assets\vehicles\VEH-001` | — | VEH |
| Weapons | `assets\weapons\WPN-001` | — | WPN |
| Props | `assets\props\PROP-001` | — | PROP |
| Furniture | `assets\furniture\FUR-001` | — | FUR |
| Environment | `assets\environment\ENV-001` | — | ENV |
| Buildings | `assets\buildings\BLD-001` | — | BLD |

IDs are a prefix, a hyphen and three digits. Each lowercase `.bbmodel` filename in a folder is a
variant (`default.bbmodel`, `open.bbmodel`, …). A new-style character folder only replaces its
legacy CHR slot when it contains a model, so existing characters keep working without migration.
Run `/spasset reload` after changing files.

## Model format

`.bbmodel` only: cubes, meshes (triangles and quads), rotated elements, nested groups with pivots,
multiple embedded or in-folder PNG textures, per-face UVs and colours. 16 units = 1 block by
default (`units_per_block` changes this), Y is up, models rest facing north (`-Z`). Group names
become component IDs. Broken or unsupported data is reported by validation rather than skipped
silently. GLB/glTF and `.bbmodel`-embedded animations are not supported; see limitations in the
technical reference for the explicit rationale.

## `asset.json` (optional)

```json
{
  "name": "Demo truck",
  "description": "Multi-part vehicle preview",
  "model": "default.bbmodel",
  "scale": 1.0,
  "units_per_block": 16,
  "rotation": [0, 0, 0],
  "offset": [0, 0, 0],
  "materials": {
    "paint": {"type": "opaque", "color": "#D9772B", "roughness": 0.6},
    "glass": {"type": "translucent", "color": "#99CCEE99", "doubleSided": false},
    "lamp":  {"type": "emissive", "color": "#FFF3B0"}
  },
  "components": {
    "spare_wheel": {"visible": false},
    "door_left": {"material": "paint", "states": {"open": {"rotation": [0, -65, 0]}}}
  },
  "animations": {
    "roll": {
      "length": 2, "loop": true,
      "tracks": {"wheel_1": {"rotation": [[0, 0, 0, 0], [2, 360, 0, 0]]}}
    }
  },
  "attachments": {
    "vehicle_driver": {"component": "body", "position": [0, 14, 0]}
  }
}
```

- Materials are keyed by texture name. Types: `cutout` (default), `opaque`, `translucent`,
  `emissive`. Objects also accept `color`, `alpha`, `doubleSided`, `roughness`, `metallic` and
  `emissive`/`emissive_color`. Roughness/metallic are stored for future shading and shown in
  `info`; emissive renders at full brightness only on its own faces and does not light the world.
  Rendering is vanilla entity shading, not PBR.
- Components support `visible` (also Blockbench group visibility), a `material` override naming
  an entry in `materials` (inherited by descendants; textures stay unchanged), and named state
  presets.
- States and keyframes accept `rotation` (degrees), `position` (Blockbench units) and `scale`.
  Keys are `[seconds, x, y, z]` or objects with `time`, `value` and optional `interpolation`
  (`linear`, `step` or `smooth`). Playback supports loop/non-loop, duration, speed, start, stop,
  pause, resume and reset. Movement pivots on the group origin and carries child groups.
- Optional `dimensions: [w,h,d]` or `bounds: {"min":[..],"max":[..]}` declare block-space bounds
  (unioned with computed model bounds). `origin` is added to `offset`.
- Character roles include `head`, `neck`, `body`/`torso`, `left_arm`/`right_arm`,
  `left_hand`/`right_hand`, `left_leg`/`right_leg`, `left_foot`/`right_foot`.

## Commands

`/spasset`:

`list [category]`, `spawn <id> [variant] [count]`, `info <id>`, `pose <id> idle|tpose|walk|sit`,
`animation <id> <name>`, `animation stop|reset|pause|resume <id>`,
`animation speed <id> <0.01..16>`, `component list <id>`,
`component set <id> <component> <state|rest>`, `showcase`, `reload`, `remove [all]`.

`/spchar` keeps `list`, `spawn`, `info`, `pose`, `showcase`, `remove` and `reload` for legacy
and new characters.

This is a development preview tool, not a production-ready general asset pipeline. Verification is
limited to the unit suite and the development-client GameTest described above; gameplay and
dedicated-server use are not tested.

## Known limitations (summary)

- GLB/glTF is not implemented or claimed; export `.bbmodel` from Blockbench. Rationale and future
  extension point are documented in [docs/ASSET_FRAMEWORK.md](docs/ASSET_FRAMEWORK.md#3-supported-model-formats-and-glbgltf-decision).
- `.bbmodel` animations are not imported; define keyframes in `asset.json`.
- No GUI inspection screen; command-based inspection is implemented.
- Attachment points are declared/validated and expose local and world-space transforms, but are
  not yet used to spawn equipment or attached entities.
- Normal maps, standalone emissive textures and rendered roughness/metallic are not supported.
  Roughness/metallic are stored/displayed only. Preview shadows/collision use vanilla defaults
  (previews are static and non-colliding).
- Animations step at 20 Hz client ticks without partial-tick interpolation. Very large models
  still build vertex data during render submission from cached geometry; performance is not
  benchmarked.
- Models parse and PNGs decode off the render thread; GPU texture registration/release and stale
  resource cleanup happen on the render thread and client tick.
