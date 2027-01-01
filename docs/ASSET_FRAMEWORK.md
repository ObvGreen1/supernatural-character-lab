# Supernatural Character Lab — Asset Framework Technical Reference

This document describes what the asset framework implements today. Anything not listed here as
implemented is either under **Current limitations** or **Future extension points** below.

**Maturity:** this is a development preview tool, not a production-ready general asset pipeline.
The unit suite and the development-client GameTest have been run on this branch; gameplay,
dedicated-server operation, production performance and features listed under limitations remain
unverified or unimplemented. Claims in this repository are limited to what has actually been
executed and described below.

## 1. Architecture overview

The code is split so that geometry, metadata, animation and validation do not depend on Minecraft
rendering classes:

| Package / class | Responsibility |
|---|---|
| `dev.supernatural.lab.model.Model` | Parses `.bbmodel` JSON into faces, textures, component nodes and rest-pose bounds. Also contains the shared placeholder mannequin. |
| `dev.supernatural.lab.model.material.Material` | Parses and stores material definitions (type, colour, alpha, side mode, roughness/metallic, emissive flag/colour). |
| `dev.supernatural.lab.asset.Asset` | Reads one asset folder's `asset.json`, discovers variants, parses states/animations/materials/attachments and validates metadata against a model. |
| `dev.supernatural.lab.asset.Assets` | Registry, category/legacy discovery, background model prefetch, parsed-model cache, reload generation counter and synchronous/command lookup. |
| `dev.supernatural.lab.asset.AssetBounds` | Block-space bounds derived from model geometry plus scale, unit conversion, rotation, offset and optional explicit bounds; centring shift shared by entity dimensions and renderer. |
| `dev.supernatural.lab.asset.AssetPlacement` | Pure world placement matrix for a preview entity (position, yaw, centring, asset scale/rotation/offset), used by attachment world transforms. |
| `dev.supernatural.lab.asset.AssetAttachment` | Named attachment point with component reference, local transform and world-space transform API. |
| `dev.supernatural.lab.animation.Animation` | Keyframe tracks, interpolation, loop/speed sampling. |
| `dev.supernatural.lab.animation.AnimationController` | Per-preview playback state: start, stop, reset, pause, resume, speed. |
| `dev.supernatural.lab.animation.PoseLibrary` | Built-in character poses (`idle`, `tpose`, `walk`, `sit`) evaluated through the same motion path as keyframes. |
| `dev.supernatural.lab.PreviewEntity` | Common preview entity for every category, synced asset/variant/pose/animation/component state, dynamic dimensions. |
| `dev.supernatural.lab.Lab` | Registration, `/spasset` and `/spchar` commands. |
| `dev.supernatural.lab.client.PreviewRenderer` | Extracts render state, computes culling bounds, evaluates component/pose/animation transforms and submits geometry. |
| `dev.supernatural.lab.client.render.RenderCache` | Render-thread ownership of `DynamicTexture` resources and background model/texture decode tasks. |
| `dev.supernatural.lab.client.LabClient` | Registers the renderer and runs stale-resource cleanup on client ticks. |

### Resource lifecycle

1. `/spasset reload` rescans folders with `asset.json` only. Model geometry and embedded PNGs are
   not parsed on the render thread.
2. `Assets.reload()` increments the volatile generation and, under the cache lock, clears the
   parsed-model cache before queuing every variant on a small daemon worker pool. Workers commit a
   result only if their generation and asset instance are still current, so a slow old reload can
   never poison the new cache.
3. Model parsing and PNG validation/decoding run on those worker threads. `RenderCache` then
   decodes the already-validated PNG bytes into `NativeImage` buffers on its own worker pool. Its
   `prepare()` call on the render thread is non-blocking while a worker is in flight; once ready it
   uploads images as `DynamicTexture`s and registers them under internal
   `supernatural_character_lab:preview/<n>` identifiers on the render thread.
4. Images are content-addressed by a SHA-256 digest of their PNG bytes. Identical textures shared
   by several assets, variants or texture slots are uploaded once per generation; later users close
   their duplicate `NativeImage` and reuse the registered identifier.
5. When the generation changes, stale registered textures are released, cached render data is
   dropped and any in-flight worker results close their native images instead of uploading. The
   shared white fallback texture lives for the client session.
6. Missing, undecodable or corrupt textures fall back to the shared white texture and log/report a
   useful error instead of crashing. Models with no faces use the grey placeholder mannequin and
   report the reason.

No filesystem reads, JSON parsing or PNG decoding occur in the renderer's per-frame path.

## 2. Supported asset categories

IDs follow `PREFIX-NNN` (three digits; for legacy characters the existing folders use
`CHR-001`..`CHR-025`). The prefix determines the category:

| Prefix | Category | New-style folder |
|---|---|---|
| `CHR` | `characters` | `assets/characters/CHR-026/` |
| `CRE` | `creatures` | `assets/creatures/` |
| `VEH` | `vehicles` | `assets/vehicles/` |
| `WPN` | `weapons` | `assets/weapons/` |
| `PROP` | `props` | `assets/props/` |
| `FUR` | `furniture` | `assets/furniture/` |
| `ENV` | `environment` | `assets/environment/` |
| `BLD` | `buildings` | `assets/buildings/` |

Legacy character folders `config/supernatural_character_lab/models/CHR-001` through `CHR-025`
continue to register and load. If a new-style folder for the same CHR ID contains a real
`.bbmodel`, it replaces the legacy slot. Empty new-style character folders leave the legacy slot
untouched.

There is no special-case renderer for any category. A car, a weapon, a room and a character use
the same scalar metadata, bounds calculation, material system, component hierarchy and renderer.

## 3. Supported model formats and GLB/glTF decision

### Blockbench `.bbmodel`

The parser supports:

- Cube elements (`"type": "cube"` or omitted type) with `from`, `to`, `inflate`, `origin`,
  `rotation`, per-face `uv`, UV `rotation` (90-degree steps), `texture` index and optional
  per-face `color` tint (`0`/unset means no tint; element-level `color` is Blockbench's outliner
  marker index and is ignored for rendering).
- Mesh elements (`"type": "mesh"`) with named vertices, triangle and quad faces, per-vertex UVs
  and element origin/rotation. Quads may arrive out of order; they are re-ordered the same way
  Blockbench does. Faces with more than four vertices are rejected with a validation problem.
- Nested groups with `name`, `origin`, `rotation`, optional `translation`/`scale` and children,
  including mixed child element UUIDs and child group objects.
- Multiple embedded (`data:image/png;base64,...`) and external PNG textures. External sources must
  resolve to a file inside the same model folder; `..` escapes are rejected.
- Texture references by index on cube and mesh faces, including untextured faces (`null` or
  omitted texture).
- Multiple textures and per-resource UV resolution via `resolution` and per-texture
  `uv_width`/`uv_height`.

Unsupported or broken data is never silently ignored. Reported problems include missing or
duplicate UUIDs, outliner references to missing elements, elements not reachable from the
outliner, missing cube `from`/`to`, unknown face names, missing texture indices, missing,
non-finite or wrong-size UVs, degenerate zero-area faces, mesh faces with missing vertices or
fewer than three corners, unsupported element types (for example `locator`), zero component scale
axes, invalid base64 PNG data, PNG headers that are not valid PNG images and PNG files whose
  pixel data cannot actually be decoded (`ImageIO.read` validation).

Elements with `visibility: false` or `export: false` are intentionally skipped as hidden authoring
data and are not errors. Group names are lowercased and sanitised to component IDs; duplicate
component IDs are renamed with a validation problem.

### BBModel animations

Animations embedded inside `.bbmodel` are **not imported**. The parser reads geometry, groups
and textures. Keyframe animations are authored in `asset.json` (section 9). This is a documented
limitation rather than a claimed feature.

### GLB/glTF 2.0

GLB/glTF is **not implemented** in this revision. The omission is deliberate:

- The project requirement is minimal dependencies, and no maintained Minecraft-26.3-compatible
  glTF loader is already present. Adding a general glTF library would bring a second material,
  coordinate and animation model into the project for a feature that is not yet used by any
  current asset.
- The existing pipeline is built around Blockbench's coordinate units, group hierarchy and
  separate `asset.json` metadata, which is the established authoring workflow for the character
  collection and the planned Impala. Blockbench exports `.bbmodel` directly.
- The shared `Model` representation (component nodes, textured triangle/quad faces, material
  records, attachments) is format-neutral enough to host a future glTF importer without changing
  the renderer, animation controller or asset registry.

A `.glb` or `.gltf` file placed in an asset folder is therefore not discovered as a variant and
is not claimed to render. Convert models to `.bbmodel` in Blockbench for now. Adding a glTF
importer is listed under future extension points.

## 4. Coordinate system

- Geometry and node origins/translations are stored in Blockbench pixel units, Y up, facing
  north (`-Z`) at rest.
- `units_per_block` defaults to `16` and can be changed per asset. `scale` is a single number or
  `[x, y, z]`, each greater than 0 and at most 64. All three scale axes are supported.
- Placement order is: translate by `offset` (plus any `origin`), rotate by Z then Y then X in
  degrees (Blockbench Euler order), then scale by `scale / units_per_block`. The same matrix is
  used for rendering and for block-space bounds.
- Component local transform order: translate by `origin + translation`, rotate Z/Y/X, scale,
  translate back by `-origin`. A parent transform multiplies every descendant, so moving a door
  moves its window and handle, and moving a parent wheel group moves its child rim group.
- The renderer turns the entity by `180 - entityYaw` around Y so that a resting north-facing model
  faces the same direction as a Minecraft entity with that yaw. Legacy characters keep their
  original front orientation.
- Preview placement centres the asset's horizontal footprint on the entity origin and puts the
  asset's lowest point at the entity Y coordinate. The shared shift is
  `(-(minX+maxX)/2, -minY, -(minZ+maxZ)/2)`; spawn commands place the entity at the requested
  block position without a per-model vertical correction, and the renderer applies the same shift
  before asset offset, rotation and scale. Bounds remain raw block-space extents before this
  preview centring shift; `AssetBounds.centered()` applies it when needed.

## 5. Scale, dimensions, origin and bounds

`AssetBounds` converts the rest-pose model bounds through the full placement matrix. That means
rotation, per-axis scale, unit conversion and offset all affect the bounding box, culling box and
preview entity dimensions.

Optional metadata can add or replace bounds:

- `dimensions: [width, height, depth]` or `{"width":..,"height":..,"depth":..}` defines a
  block-space box centred on X/Z with its bottom at Y=0.
- `bounds: {"min":[x,y,z],"max":[x,y,z]}` defines an exact block-space box. `max` must be greater
  than `min` on every axis.
- `origin: [x,y,z]` is added to `offset` as a placement convenience.
- `explicit bounds` are translated by the asset offset and unioned with the computed model bounds,
  so a too-small explicit box cannot cause geometry to be culled.

`PreviewEntity.getDimensions()` uses the same centred bounds: entity height is the full bounds
height and its square horizontal box uses `max(width, depth)`, enclosing the exact rendered
footprint whose bottom-centre is at the entity origin. This lets a vehicle with a non-zero origin
and a humanoid character share the same placement rule without sinking or floating. The renderer
applies the identical centring shift before scale/rotation/offset, so the entity AABB and drawn
model agree.

The renderer's frustum culling box is centred on the entity, spans the full vertical bounds plus
a margin, and uses the horizontal radius (half diagonal) plus margin so rotation at any yaw and
animated/swinging parts are not culled. This is intentionally at least as large as the entity
collision/selection box.

## 6. Material system

Materials are keyed by texture name under `materials` in `asset.json`. Any texture without an
entry uses the default `cutout` material. A material is either a type string or an object:

```json
"materials": {
  "paint":  {"type": "opaque", "color": "#FF8040", "alpha": 1.0,
             "doubleSided": true, "roughness": 0.6, "metallic": 0.2},
  "glass":  {"type": "translucent", "color": "#99CCEE99", "doubleSided": false},
  "lamp":   {"type": "emissive", "color": "#FFF3B0", "emissive_color": "#FFFFFF00"},
  "leaves": "cutout"
}
```

Supported fields and behaviour:

- `type`: `opaque`, `cutout`, `translucent` (alias `transparent`) or `emissive`. Unknown types are
  validation problems and fall back to `cutout`.
- `color`: `#RRGGBB`, `#AARRGGBB`, or a three/four-element channel array (`0..1`, or `0..255` when
  any channel exceeds 1). Multiplied with per-face tint colours.
- `alpha`: 0..1 multiplier applied to the base colour alpha. Alpha below 255 in a `translucent`
  material is rendered with entity translucency.
- `doubleSided`: defaults to `true` to preserve the original lab's no-cull look. `false` selects
  culling render types where Minecraft provides one.
- `roughness` and `metallic`: parsed, range-checked and stored, and shown by `/spasset info`.
  They are **not** used for shading because Minecraft's entity vertex/render pipeline does not
  expose a PBR material input. This is a Minecraft-compatible approximation, not PBR.
- `emissive` (boolean) or `emissive_color`/`emissive`: enables full-bright rendering
  (`light = full sky/block light`). Emissive does not illuminate neighbouring blocks or entities.
- `emissive texture` and normal maps are not supported; see limitations.

Render type mapping:

| Material | Render type |
|---|---|
| `opaque`, double-sided | `entityCutout` (no backface cull, opaque pixels) |
| `opaque`, single-sided | `entitySolid` |
| `translucent`, double-sided | `entityTranslucent` |
| `translucent`, single-sided | `entityTranslucentCull` |
| `cutout`, double-sided | `entityCutout` |
| `cutout`, single-sided | `entityCutoutCull` |
| `emissive`, opaque | full-bright `entityCutout` / `entityCutoutCull` |
| `emissive` with alpha/translucent, double-sided | full-bright `entityTranslucent` |
| `emissive` with alpha/translucent, single-sided | full-bright `entityTranslucentCull` |

Face normals are transformed with the inverse-transpose of each component's model transform
(precomputed per node per frame), so non-uniform scale on a node or asset keeps normals correct
instead of skewing them like a plain direction transform. Shading uses those normals and the
entity's current block/sky light; emissive faces override light to full brightness (`0xF000F0`).
Emissive materials only make their own faces full-bright; they do not illuminate surrounding blocks,
entities or world geometry. Alpha is multiplied into vertex colour; translucent materials use
Minecraft's translucent entity render types for sorting, and `doubleSided: false` selects the
culling variants where available. This is a Minecraft-compatible approximation, not PBR.

## 7. Texture requirements

- Textures are PNG only. Embedded Blockbench base64 PNGs and external PNG files inside the model
  folder are supported.
- Every texture has its own resolution; UVs are normalised using the model `resolution` or the
  texture's `uv_width`/`uv_height`.
- Missing, empty, invalid-base64, non-PNG or corrupt-pixel PNG textures are reported during
  parsing/validation (validation actually decodes pixel data, not just the header) and rendered
  with the shared white fallback texture.
- PNG decoding failures during render preparation are logged and also fall back to white.
- Reloading releases every `DynamicTexture` registered for previous generations. Identical PNG
  bytes are hashed and share one registered texture per generation, including across assets and
  variants, avoiding duplicate uploads.
- `model.textures` preserves multiple textures per model; each face references one texture index.

## 8. Component hierarchy

Each group becomes a named `Model.Node` with:

- `id`: sanitised unique component ID.
- `role`: canonical character role when recognised (`head`, `neck`, `body`,
  `arm_right`, `arm_left`, `hand_right`, `hand_left`, `leg_right`, `leg_left`,
  `foot_right`, `foot_left`), otherwise empty.
- `parent`: parent node or null.
- `origin`: pivot in Blockbench units.
- `rotation`: rest rotation in degrees.
- `translation`, `scale`: rest translation/scale.

Recognised aliases include `torso`→`body`, `left_arm`/`arm_left`→`arm_left`, `right_hand`/
`hand_right`→`hand_right`, `left_foot`/`foot_left`→`foot_left`, and upper-leg/arm variants.
A model does not need a humanoid rig: vehicles, props and buildings simply use their own group
names, which become component IDs usable in states, animations and attachments.

A group's Blockbench `visibility: false` is preserved on its node and hides that component and
its descendants. Per-component metadata in `asset.json` can hide a component (`"visible": false`)
or override its material (`"material": "<key>"`, naming an entry under `materials`) for every
face in the component and its descendants; textures are unchanged. Hides and overrides are
resolved when render batches are prepared and take effect after `/spasset reload`.

Component states are optional motion presets in `asset.json`:

```json
"components": {
  "spare_wheel": {"visible": false},
  "door_left": {
    "material": "glass",
    "states": {
      "open":   {"rotation": [0, -65, 0]},
      "closed": {"rotation": [0, 0, 0]}
    }
  }
}
```

States are applied on top of the rest pose and are addressable with
`/spasset component set <id> <component> <state|rest>`. A state's `scale` must have non-zero axes.
Metadata naming a component absent from the loaded model is a validation problem, as is a
`material` override that does not name a defined entry in `materials`. `/spasset component list`
shows each component's parent, role, visibility, material override and states.

## 9. Animation system

Named animations live under `animations` in `asset.json`:

```json
"animations": {
  "roll": {
    "length": 2.0,
    "loop": true,
    "speed": 1.0,
    "tracks": {
      "wheel_1": {
        "rotation": [[0, 0, 0, 0], [2, 360, 0, 0]],
        "position": {"interpolation": "smooth", "keys": [{"time": 0, "value": [0, 0, 0]}]},
        "scale": [[0, 1, 1, 1], [2, 1, 1, 1]]
      }
    }
  }
}
```

- Track channels: `rotation` (degrees), `position` (Blockbench units added to component
  translation), `scale` (multiplied with component scale). Unknown channels or components are
  validation problems.
- Keys: `[timeSeconds, x, y, z]` or `{"time": seconds, "value": [x, y, z],
  "interpolation": "linear|step|smooth"}`. `ease` is accepted as an alias of `smooth`.
- Interpolation can be set per animation (default), per track (`{"interpolation": ..., "keys":
  [...]}`) or per key. `step` holds the previous value until the next key time; `smooth` uses
  smoothstep; the default is `linear`.
- `length` defaults to the latest key time and must be positive. `loop` defaults to `true`;
  `false`/`"once"`/`"hold"` clamps at the end. `speed` must be positive and scales the animation's
  own sample time. Non-finite values, empty tracks and negative key times are rejected with
  validation problems.
- Animations are evaluated by pure classes with no rendering dependency. `PreviewEntity` owns an
  `AnimationController`; `/spasset` updates synced playback fields and the controller advances on
  client ticks. `start` resets to time 0, `stop` clears the animation, `reset` restarts from
  frame 0 while keeping the animation and speed, `pause`/`resume` freeze and continue playback,
  and `speed` accepts 0.01–16. Playback time is independent of entity age. The client tick that
  receives a start/reset epoch change skips advancement so the first rendered frame is frame 0.
- Poses (`idle`, `tpose`, `walk`, `sit`) use the same motion composition path and now include
  `head`, `neck`, arms, legs and a neutral body. They are not implemented as renderer sine waves.

Built-in demo animations (created by the game test) cover wheel rotation, lamp spinning, and
door/hood states.

## 10. Attachment points

Attachments are named transforms on a component:

```json
"attachments": {
  "hand_right": {"component": "hand_right"},
  "vehicle_driver": {"component": "body", "position": [0, 14, 0], "rotation": [0, 0, 0], "scale": [1, 1, 1]}
}
```

`component` is required and validated against the loaded model. `position`, `rotation` (degrees)
and `scale` are local offsets applied after the component's current transform. `AssetAttachment`
exposes `transform(model, motion)` (including current state/animation motion) and
`restTransform(model)`, plus `worldTransform(model, motion, placement)` and
`worldRestTransform(model, placement)`. The placement is an `AssetPlacement` containing entity
position/yaw, bounds centring shift and the asset's scale/units/rotation/offset; it mirrors the
renderer's matrix exactly. Parent hierarchy, component motion and the local attachment TRS are
all composed, so the result is a world-space matrix for any named point.
`/spasset info` lists attachment components and local transforms.

Unit test `boundsCenteringAndWorldAttachmentTransformsAgree` demonstrates the API with a small
nested object (rotating root, child `arm`, attachment with local TRS) and verifies world-space
points with and without component motion. Demo assets also exercise `vehicle_driver` and
`lampshade_mount` attachments in the GameTest. Attachments remain transform queries; spawning or
equipment items at them is not implemented; see limitations.

## 11. Asset folder structure and metadata

```
config/supernatural_character_lab/
  models/CHR-001/            legacy character slot (kept compatible)
  ...
  models/CHR-025/
  assets/characters/CHR-026/
  assets/creatures/CRE-001/
  assets/vehicles/VEH-001/
  assets/weapons/WPN-001/
  assets/props/PROP-001/
  assets/furniture/FUR-001/
  assets/environment/ENV-001/
  assets/buildings/BLD-001/
```

Each asset folder contains one or more lowercase `.bbmodel` files (each filename is a variant,
for example `default.bbmodel`, `open.bbmodel`, `damaged.bbmodel`) and an optional `asset.json`.
If no `.bbmodel` exists, a placeholder variant is shown and a problem is reported.

`asset.json` fields:

| Field | Type | Meaning |
|---|---|---|
| `name` | string | Display name (defaults to the ID). |
| `description` | string | Shown by `/spasset info`. |
| `category` | string | Optional; must match the ID prefix's category if present. |
| `model` | string | Default `.bbmodel` filename or variant name. Must exist and use lowercase letters, numbers and `_`. |
| `scale` | number or `[x,y,z]` | Per-axis scale, > 0 and ≤ 64. |
| `units_per_block` | number | Blockbench units per block, default 16, > 0 and ≤ 4096. |
| `rotation` | `[x,y,z]` | Placement rotation in degrees (applied Z, Y, X). |
| `offset` | `[x,y,z]` | Placement translation in blocks. |
| `origin` | `[x,y,z]` | Additional placement translation in blocks (added to `offset`). |
| `dimensions` | `[w,h,d]` or object | Explicit block dimensions. |
| `bounds` | `{"min":[..],"max":[..]}` | Explicit block-space bounding box. |
| `materials` | object | Material definitions keyed by texture name. |
| `components` | object | Component metadata: `visible`, `material` override and `states` presets. |
| `animations` | object | Named keyframe animations. |
| `attachments` | object | Named attachment points. |

### Example character `asset.json`

```json
{
  "name": "Adult Dean Winchester",
  "description": "CHR-001 character preview",
  "scale": 1.0,
  "materials": {
    "skin": {"type": "cutout", "doubleSided": true},
    "hair": {"type": "cutout", "doubleSided": true},
    "jacket": {"type": "opaque", "roughness": 0.8}
  },
  "components": {
    "head": {"states": {"look_left": {"rotation": [0, -25, 0]}}},
    "arm_right": {"states": {"raise": {"rotation": [-70, 0, 0]}}},
    "arm_left": {"states": {"raise": {"rotation": [-70, 0, 0]}}}
  },
  "attachments": {
    "hand_right": {"component": "hand_right"},
    "hand_left": {"component": "hand_left"},
    "back": {"component": "body", "position": [0, 18, 3]}
  }
}
```

Use with the legacy `models/CHR-001/default.bbmodel` folder; no migration is required.

### Example vehicle `asset.json`

```json
{
  "name": "1967 Chevrolet Impala (test chassis)",
  "description": "Vehicle framework demonstration",
  "scale": 1.0,
  "materials": {
    "paint": {"type": "opaque", "color": "#B21E1E", "roughness": 0.35, "metallic": 0.5},
    "chrome": {"type": "opaque", "roughness": 0.15, "metallic": 0.9},
    "glass": {"type": "translucent", "color": "#99CCEE99", "doubleSided": false},
    "headlight": {"type": "emissive", "color": "#FFF3B0"},
    "taillight": {"type": "emissive", "color": "#FF2A2A"}
  },
  "components": {
    "door_fl": {"states": {"open": {"rotation": [0, 60, 0]}}},
    "door_fr": {"states": {"open": {"rotation": [0, -60, 0]}}},
    "door_rl": {"states": {"open": {"rotation": [0, 60, 0]}}},
    "door_rr": {"states": {"open": {"rotation": [0, -60, 0]}}},
    "hood": {"states": {"open": {"rotation": [-50, 0, 0]}}},
    "trunk": {"states": {"open": {"rotation": [55, 0, 0]}}}
  },
  "animations": {
    "wheels_roll": {
      "length": 2.0,
      "loop": true,
      "tracks": {
        "wheel_fl": {"rotation": [[0, 0, 0, 0], [2, 360, 0, 0]]},
        "wheel_fr": {"rotation": [[0, 0, 0, 0], [2, 360, 0, 0]]},
        "wheel_rl": {"rotation": [[0, 0, 0, 0], [2, 360, 0, 0]]},
        "wheel_rr": {"rotation": [[0, 0, 0, 0], [2, 360, 0, 0]]}
      }
    }
  },
  "attachments": {
    "vehicle_driver": {"component": "body", "position": [-6, 14, -6]},
    "vehicle_passenger": {"component": "body", "position": [6, 14, -6]},
    "vehicle_trunk": {"component": "body", "position": [0, 14, 30]}
  }
}
```

### Example multi-component prop `asset.json`

```json
{
  "name": "Desk lamp",
  "description": "Rotating lamp with a separate base, arm and shade",
  "scale": 0.75,
  "materials": {
    "metal": {"type": "opaque", "roughness": 0.4, "metallic": 0.7},
    "glass": {"type": "translucent", "doubleSided": true},
    "bulb": {"type": "emissive"}
  },
  "components": {
    "base": {"states": {"rest": {"rotation": [0, 0, 0]}}},
    "arm": {"states": {"tilt": {"rotation": [35, 0, 0]}}},
    "shade": {"states": {"tilt": {"rotation": [20, 0, 0]}}}
  },
  "animations": {
    "swivel": {
      "length": 3.0,
      "loop": true,
      "tracks": {
        "top": {"rotation": [[0, 0, 0, 0], [1.5, 0, 180, 0], [3, 0, 360, 0]]}
      }
    }
  },
  "attachments": {
    "prop_mount": {"component": "base", "position": [0, 0, 0]}
  }
}
```

### Example animation definition

```json
{
  "animations": {
    "door_open": {
      "length": 1.0,
      "loop": false,
      "speed": 1.0,
      "tracks": {
        "door_left": {
          "rotation": {
            "interpolation": "smooth",
            "keys": [
              {"time": 0.0, "value": [0, 0, 0]},
              {"time": 1.0, "value": [0, -65, 0]}
            ]
          }
        }
      }
    }
  }
}
```

## 12. Commands

Permissions: game-master level or higher; cheats enabled in the development client.

General namespace `/spasset`:

- `list [characters|creatures|vehicles|weapons|props|furniture|environment|buildings]`
- `spawn <id> [variant] [count]` (count 1–20; spawning places the asset on the ground using its
  dynamic bounds and faces the command source)
- `info <id>` — name, category, description, folder, model/variant, scale/units/rotation/offset,
  bounds dimensions, faces/cubes/meshes/textures, materials, components, states, animations,
  attachments and validation problems
- `pose <id> idle|tpose|walk|sit`
- `animation <id> <name>`
- `animation stop <id>`, `animation reset <id>`, `animation pause <id>`,
  `animation resume <id>`, `animation speed <id> <0.01..16>`
- `component list <id>`
- `component set <id> <component> <state|rest>`
- `showcase` (all assets, up to 100 previews)
- `remove`, `remove all`
- `reload`

Character compatibility namespace `/spchar` keeps `list`, `spawn`, `info`, `pose`, `showcase`,
`remove` and `reload`. `/spchar list` lists only `CHR-*` assets; `/spchar pose`
accepts the same pose names. `/spchar` spawn/info/pose return failures for unknown IDs or poses
with the same useful messages as `/spasset`.

## 13. Validation and error reporting

Validation is two-stage and always returns a report:

1. `Asset.read` records metadata problems while parsing `asset.json` (invalid JSON or types,
   category mismatch, bad scale/units/dimensions/bounds, invalid materials, invalid animations,
   missing model filename, malformed attachments).
2. `Asset.validate(model)` adds model-parser problems, empty geometry, missing component/model
   references for states/animations/attachments, non-finite transforms, zero state/attachment
   scale axes, unknown material types, and materials that do not match a texture name in the
   model.

`Assets.load` catches model read/parse failures and returns the shared placeholder mannequin with
the exception message appended to the problem list. A broken model never crashes the game.
`/spasset info <id>` prints the complete ordered problem list for each variant. `/spchar info`
continues to show the same status through the shared implementation.

## 14. Automated tests and manual procedures

### Unit tests

Run `gradlew.bat test` (or `gradlew.bat build`). Tests use JUnit 5 only; no extra dependencies.
Coverage includes:

- `ModelParsingTest`: cubes, rotations/origins, multiple cubes, multiple textures, per-face UVs
  and UV rotation, triangles/quads, quad untangling, normals, inverse-transpose normal matrix
  under non-uniform scale, nested groups, UUID problems, missing/unknown faces, texture index/UV
  errors, degenerate geometry, unsupported types, external texture containment, invalid PNG
  headers and corrupt PNG pixel data, role aliases, group visibility parsing and malformed
  visibility reporting.
- `MetadataAndBoundsTest`: full metadata parsing, materials/colours/alpha/emissive, explicit
  dimensions and `min`/`max` bounds, scale/units/rotation/offset bounds, bounds centring and
  model-above/below/around-origin cases, component hierarchy and pivot propagation, component
  visibility/state/material override parsing and inheritance, attachment transforms with motion,
  world-space attachment transforms via `AssetPlacement` with a small test object, invalid
  metadata reports, variant precedence, bulk assets and large meshes.
- `AnimationTest`: linear/step/smooth, looping/non-looping, position/scale, speed, invalid
  animation rejection, controller start/stop/reset/pause/resume/speed including reset keeping the
  animation active and first-frame sampling, pose library including legs, arms, neck and
  non-humanoid components.
- `AssetRegistryTest`: folder initialisation, legacy slots, reload generation/cache
  invalidation, broken/missing model fallback.
- `AssetTest`: original regression tests, legacy CHR slot registration, and the optional legacy
  compatibility audit.

To verify real legacy assets, set `LAB_MODELS` to the models directory and run tests with a
fresh Gradle daemon:

```powershell
$env:LAB_MODELS = 'C:\path\to\config\supernatural_character_lab\models'
./gradlew.bat test --no-daemon --rerun-tasks
```

The optional `existingModelsLoad` test audits every `.bbmodel` under `LAB_MODELS`: it verifies
CHR-001..CHR-025 are present, parses each model with zero validation problems, decodes every
embedded/external PNG pixel buffer, checks UVs are finite and non-degenerate, checks the required
character roles exist, checks upright proportions and vertical placement, checks left/right arm
pivots, exercises head/arm/leg poses through `PoseLibrary` transforms, and reports multi-variant
IDs (CHR-019/023/024/025). Any failure fails the test with the offending model and reason; nothing
is silently replaced with a placeholder. The source folder is only read.

### In-game game test

`build.gradle` enables Fabric's client GameTest source set with `enableGameTests = true`, so
`gradlew.bat runClientGameTest` is the configured GameTest task. It starts the development client,
generates original demo assets under the run config, spawns them and writes screenshots to
`build/run/clientGameTest/screenshots`. The generated demos are:

- `VEH-900`: large truck-sized vehicle with nested `body` hierarchy (`hood`, `door_left`,
  `door_right`, `wheel_1..4`), glass/emissive/paint materials, door/hood states, wheel roll
  animation, two attachment points.
- `PROP-900`: multi-component lamp with mesh pyramid, translucent glass, emissive core, nested
  hierarchy, spin animation and `lampshade_mount` attachment.
- `BLD-900`: large room section to test culling from the entity origin and from an edge view.

Before spawning, `verifyDemos()` asserts vehicle dimensions/components/hierarchy/materials/wheel
animation, door pivot preservation and rotation, attachment world transforms, prop mesh/material
override/spin/attachment, and large building bounds. The in-world test asserts spawn counts,
entity bounding boxes against shared centred bounds, removal, showcase counts, reload generation
increment and preview survival, plus screenshot capture for:

- `/spasset` commands: `spawn`, `info`, `component list`, `component set` (open and rest),
  `animation`, `animation speed`, `animation pause`, `animation reset`, `animation resume`,
  `animation stop`, `list`, `showcase`, `remove`, `remove all`, plus day/night lighting.
- `/spchar` commands: `spawn <id> <count>`, `list`, `info`, `pose`, `showcase`, `remove`,
  `reload`, plus post-reload rendering.
- Vehicle closed/open/paused/side/night views, prop animation frames and night view, building and
  edge-of-building culling views, full asset showcase and legacy character showcase.

The generated files are a worked example of the folder and metadata formats. Game-test
verification is only claimed when that task has actually been run and its screenshots/log
inspected.

When `LAB_MODELS` points at a legacy models folder before `runClientGameTest`, the test copies
`CHR-NNN/*.bbmodel` files into the disposable run config (read-only for the source folder) so
the character spawn/pose/reload screenshots exercise real legacy models instead of the
placeholder. Without `LAB_MODELS`, the placeholder mannequin is used.

## 15. Current limitations

- GLB/glTF 2.0 is not supported (see section 3 for the explicit justification).
- Animations embedded in `.bbmodel` are not imported; keyframes are defined in `asset.json`.
- No in-game browsing/inspection GUI. The command interface (`/spasset`) and `/spasset info`
  were prioritised to keep the renderer core reliable; the world preview entity itself is the
  inspection surface. A GUI remains an extension point.
- Attachments expose local and world-space transforms (with component motion and placement), but
  no command or gameplay code spawns or attaches spawned items or entities to them.
- Normal maps, standalone emissive textures, roughness and metallic maps are not rendered.
  Roughness/metallic values are stored and displayed only.
- Shadows are not custom-rendered for preview entities; the preview is a static, non-colliding,
  non-damageable entity and relies on vanilla entity rendering defaults.
- Animations advance once per client tick (20 Hz) without sub-tick partial interpolation; the
  first frame after start/reset is shown without advancing.
- Component visibility/material overrides are static metadata resolved on reload, not live
  runtime toggles or animated channels; states/animations cover transforms only.
- `bounds`/`dimensions` are authored in blocks; there is no automatic mesh decomposition or
  collision hull generation.
- External textures must live inside the model folder; there is no arbitrary texture search path.
- Parsed models and textures are cached per generation and reloaded on demand, but very large
  models still generate their vertex data in the render submission path (using cached geometry
  and transforms, not disk I/O). Performance is not benchmarked.
- The preview entity is static: no physics, movement, vehicle driving or gameplay.
- Only the listed extensions/categories are discovered; non-matching folder names, uppercase
  `.bbmodel` filenames and non-`.bbmodel` model files are ignored.

## 16. Future extension points

- A glTF/GLB importer producing `Model.Node`/`Model.Face`/`Material` data, reusing the renderer
  and animation controller.
- A `.bbmodel` animation importer mapping Blockbench animator UUIDs to component IDs and merging
  into the same `Animation` model.
- An inspection screen listing categories/assets/variants and driving spawn, pose, animation,
  state and reload actions through the same server/command layer.
- Attachment spawning/equipment once gameplay allows item attachment.
- Runtime/animated component visibility, per-state material switches and material slots per face.
- Optional batched GPU buffers or a cached vertex pipeline for very large models.
- Normal/emissive texture maps if the project moves to a custom shaded pipeline that exposes
  them to entity rendering.

## 17. Architectural decisions

- Keep `.bbmodel` as the primary authoring format because the existing 25 characters and the
  planned vehicle workflow already use Blockbench.
- Keep metadata in JSON and geometry in model files; no Java per-asset classes.
- Keep animation evaluation and model parsing independent of Minecraft so they are unit-testable.
- Use the generation counter plus a render-thread `RenderCache` to make reload safe: worker
  threads parse/decode, the render thread registers/releases GPU textures.
- Use block-space `AssetBounds` plus one shared centring shift for entity dimensions, culling,
  renderer placement and attachment world transforms so large and off-origin assets agree
  everywhere.
- Deduplicate GPU texture uploads by PNG content digest per generation, and transform normals
  with the inverse-transpose so non-uniform scale stays lit correctly.
- Default materials to `doubleSided` cutout to preserve the visual behaviour of the original
  character lab while allowing stricter culling and translucency per material.
