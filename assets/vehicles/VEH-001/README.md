# VEH-001 — 1967 Chevrolet Impala 4-door hardtop (Sport Sedan), black

Status: **in progress**.

## Files
- `default.bbmodel` — editable model (Blockbench free-mesh format), textures embedded
- `asset.json`, `materials.json`, `textures/` — metadata, material definitions, 17 PNGs
- `exports/VEH-001.glb` (hierarchy and pivots, metres), `exports/VEH-001.obj` + `.mtl`
- `screenshots/`, `source/` (`build.py` regenerates everything; `render.py`, `export.py`, `validate.py`)

`build.py` overwrites `default.bbmodel`; hand edits made in Blockbench are lost if you re-run it.

## Install in the lab
Copy this folder to `config/supernatural_character_lab/assets/vehicles/VEH-001/`, then `/spasset reload`,
`/spasset spawn VEH-001`. States: `/spasset component set VEH-001 door_fl open` (also door_fr/rl/rr, hood, trunk).
Animations: `wheels_roll`, `doors_open`.

## Coordinates
16 units = 1 block = 1 m (1 in = 0.4064 units). Y up, forward -Z, car's left (driver) is -X.
Origin: ground level, centreline, mid-length. Placement offset [0,0,0]; the lab centres the footprint itself.
Model bounds: [-16.99, 0, -43.32] to [16.99, 22.11, 43.32] units (with mirrors), about 2.12 x 1.38 x 5.42 blocks.

## Dimensions
| Measure | inches | metres/blocks | units | Source / note |
|---|---|---|---|---|
| Overall length | 213.2 | 5.415 | 86.64 | published; model matches |
| Width, no mirrors | 79.9 | 2.029 | 32.47 | published; model 79.84 |
| Width with mirrors | 83.6 | 2.123 | 33.98 | model |
| Height | 54.5 | 1.384 | 22.15 | published (Sport Sedan); model 54.41 |
| Wheelbase | 119 | 3.023 | 48.36 | published |
| Front track | 62.5 | 1.587 | 25.40 | published |
| Rear track | 62.4 | 1.585 | 25.36 | published |
| Tyre diameter | 27.5 | 0.699 | 11.18 | estimate for 8.25-14 |
| Wheel (rim) diameter | 14 | 0.356 | 5.69 | published; modelled rim face is 15.2 in including lip |
| Ground clearance | 7.0 | 0.178 | 2.84 | ESTIMATE; no source found (lowest point is the frame rail) |

Wheel centres (units): x = ±12.70 front / ±12.68 rear, y = 5.59, z = -29.30 front / 19.06 rear.
Published figures: automobile-catalog.com, conceptcarz.com, oldride.com. Shape traced by eye from photographs
(side elevation, front, rear three-quarter, tail lamps, interior) viewed through Bing image search.
The photos are not stored in the repository. No true top-down reference was found.

## Component hierarchy (pivots in units)
- `body` — pivot [0.00, 0.00, -43.32]
- `roof` — pivot [0.00, 0.00, -43.32]
- `hood` — pivot [0.00, 14.39, -17.92]
- `trunk` — pivot [0.00, 15.69, 24.34]
- `front_bumper` — pivot [0.00, 0.00, -43.32]
- `rear_bumper` — pivot [0.00, 0.00, -43.32]
- `front_grille` — pivot [0.00, 0.00, -43.32]
- `headlights` — pivot [0.00, 0.00, -43.32]
- `rear_lights` — pivot [0.00, 0.00, -43.32]
- `window_glass` — pivot [0.00, 0.00, -43.32]
- `chrome_trim` — pivot [0.00, 0.00, -43.32]
- `interior` — pivot [0.00, 0.00, -43.32]
  - `front_bench` — pivot [0.00, 0.00, -43.32]
  - `rear_bench` — pivot [0.00, 0.00, -43.32]
  - `dashboard` — pivot [0.00, 0.00, -43.32]
  - `instrument_cluster` — pivot [0.00, 0.00, -43.32]
  - `floor` — pivot [0.00, 0.00, -43.32]
  - `headliner` — pivot [0.00, 0.00, -43.32]
  - `steering_wheel` — pivot [-6.91, 13.82, -10.00]
- `door_fl` — pivot [-15.61, 9.75, -17.88]
  - `door_fl_glass` — pivot [0.00, 0.00, -43.32]
  - `door_fl_trim` — pivot [0.00, 0.00, -43.32]
  - `door_fl_interior` — pivot [0.00, 0.00, -43.32]
  - `mirror_l` — pivot [-15.44, 15.04, -15.28]
- `door_rl` — pivot [-15.61, 9.75, 0.24]
  - `door_rl_glass` — pivot [0.00, 0.00, -43.32]
  - `door_rl_trim` — pivot [0.00, 0.00, -43.32]
  - `door_rl_interior` — pivot [0.00, 0.00, -43.32]
- `door_fr` — pivot [15.61, 9.75, -17.88]
  - `door_fr_glass` — pivot [0.00, 0.00, -43.32]
  - `door_fr_trim` — pivot [0.00, 0.00, -43.32]
  - `door_fr_interior` — pivot [0.00, 0.00, -43.32]
  - `mirror_r` — pivot [15.44, 15.04, -15.28]
- `door_rr` — pivot [15.61, 9.75, 0.24]
  - `door_rr_glass` — pivot [0.00, 0.00, -43.32]
  - `door_rr_trim` — pivot [0.00, 0.00, -43.32]
  - `door_rr_interior` — pivot [0.00, 0.00, -43.32]
- `wheel_fl` — pivot [-12.70, 5.59, -29.30]
- `wheel_fr` — pivot [12.70, 5.59, -29.30]
- `wheel_rl` — pivot [-12.68, 5.59, 19.06]
- `wheel_rr` — pivot [12.68, 5.59, 19.06]

The brief's "side mirrors" are `mirror_l` / `mirror_r`, parented to the front doors so they move with them.
Door glass, trim and inner panels are children of their door.

## Open-state rotations
Doors ±62° about Y; hood +42° about X; trunk -55° about X; wheels spin about X (negative = forward).

## Materials
See `materials.json`. One texture per material. Paint, chrome and polished metal use a baked
reflection gradient mapped by surface direction, because the lab does not render roughness or metallic.
Because it is baked, highlights do not move as parts or the car rotate.

## Testing
- Repository `Model.load` and `Asset.validate`, compiled standalone with Java 21, Gson and JOML from
  source: no parser problems, no validation problems (41 components, 95 meshes, 9496 triangles/quads).
- `validate.py`: outliner integrity, no degenerate faces, doors swing outward, hood/trunk lift, wheels stay on axle.
- GLB and OBJ load in trimesh.
- **Not done:** not run in Minecraft, not opened in Blockbench or Blender, repository Gradle tests not run,
  no collision check of opening panels through their full travel. Screenshots come from `source/render.py`,
  an offline approximation of Minecraft lighting.

## Known limitations
- Front fascia simplified; no lettering or emblems (plain chrome strips stand in).
- Small dark notches where bumper ends meet the body.
- Engine bay and trunk are plain dark cavities; no door jambs or window frames inside openings beyond basic faces.
- No side-marker lamps, antenna, fixed lower interior detail such as seat belts.
- Windows do not roll down. Lamps are always full-bright.
- Lab preview has no collision or driving. It does not load GLB/OBJ; it uses the `.bbmodel`.
