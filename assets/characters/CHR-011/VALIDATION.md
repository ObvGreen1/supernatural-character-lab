# Validation Report - CHR-011: Troy Squire

**Generated:** 2026-12-30  
**Overall offline result:** **PASS** - 1/1 variants passed; 46/46 individual checks passed.  
**Validator:** `tools/spchar/build.py::validate_model` - strict JSON parser, Blockbench 5.0 root/schema checks, geometry/texture/rig checks from ASSETS.md sections 4, 7 and 11, and `core.load_model`, which mirrors the accepted subset of `Model.java`.  
**Blockbench desktop:** **NOT RUN** (application unavailable in this environment; not claimed as passed).  

## Variant `default` - default.bbmodel

**Result: PASS** (46/46 checks)

### File and texture facts

| Property | Value |
| --- | --- |
| Model file | `default.bbmodel` (57,008 bytes) |
| Editable atlas | `textures/chr-011_default.png` (15,532 bytes) |
| Embedded PNG | data URI, 15,532 bytes, 256x256 px, fully opaque |
| PNG SHA-256 (embedded = editable) | `03296bfe0a11e1725f6e3160cd116db0437ac2bdec655f81dc75acf914f99acf` |
| Resolution / UV size | 256 x 256 |
| Texture entries | 1 (all faces use index 0) |
| Cubes / cube faces | 44 cubes, 264 faces |
| UUIDs | 44 unique element UUIDs + 6 unique group UUIDs, no overlap |
| Bounds (model px) | X -8.13..8.13, Y 0.00..32.70, Z -4.54..4.36 |
| Size | 16.26 W x 8.90 D x 32.70 H px (2.04 blocks tall); head_top 32.00 px |
| Atlas usage | top 56 px used of 256 px; UV area sum 6,350 px^2 |
| Loader mirror | 264 quads, skipped 0, textures 1, roles: arm_left, arm_right, head, leg_left, leg_right |

### Groups and pivots

| Group | Cubes | Actual origin | Expected pivot | Pivot check |
| --- | --- | --- | --- | --- |
| `head` | 12 | [0.0, 24.0, 0.0] | [0.0, 24.0, 0.0] | PASS |
| `arm_right` | 4 | [6.25, 23.3, 0.0] | [6.25, 23.3, 0.0] | PASS |
| `arm_left` | 4 | [-6.25, 23.3, 0.0] | [-6.25, 23.3, 0.0] | PASS |
| `leg_right` | 7 | [2.04, 12.0, 0.0] | [2.04, 12.0, 0.0] | PASS |
| `leg_left` | 7 | [-2.04, 12.0, 0.0] | [-2.04, 12.0, 0.0] | PASS |
| `body` | 10 | [0.0, 12.0, 0.0] | [0.0, 12.0, 0.0] | PASS |

### Automated checks

| # | Area | Check | Result | Detail |
| --- | --- | --- | --- | --- |
| 1 | JSON | Valid strict JSON (no comments, trailing commas or non-finite numbers) | PASS | 57008 chars |
| 2 | JSON | Required root properties present | PASS | meta, name, resolution, textures, elements, groups, outliner |
| 3 | JSON | meta = {format_version: 5.0, model_format: free, box_uv: true} | PASS | {"box_uv": true, "format_version": "5.0", "model_format": "free"} |
| 4 | JSON | Non-empty model name | PASS | Troy Squire |
| 5 | JSON | Variant / asset naming matches [a-z0-9_]+ and slot rules | PASS | CHR-011/default.bbmodel |
| 6 | JSON | Resolution is a positive square Blockbench texture size (256x256 used for detail) | PASS | 256 x 256 |
| 7 | Texture | At least one embedded texture entry | PASS | 1 texture(s) |
| 8 | Texture | All texture entries are embedded PNG data URIs (no external paths) | PASS | 1 embedded URI(s) |
| 9 | Texture | Base64 decodes and every embedded payload is a real PNG | PASS | 256x256 PNG |
| 10 | Texture | PNG pixel size matches resolution and uv_width/uv_height | PASS | PNG 256x256, resolution 256x256, uv (256.0, 256.0) |
| 11 | Texture | Embedded atlas is fully opaque (entityCutout-safe, no transparent holes) | PASS | alpha range 255-255 |
| 12 | Texture | Editable PNG source exists and is byte-identical to the embedded texture | PASS | chr-011_default.png (15532 bytes) |
| 13 | Geometry | At least one element | PASS | 44 element(s) |
| 14 | Geometry | Cube elements only (no mesh, no per-vertex geometry, no external references) | PASS | 44/44 cubes |
| 15 | Geometry | Element fields restricted to supported cube properties (type/from/to/uuid/faces/origin/rotation/inflate + Blockbench flags) | PASS | no unsupported fields |
| 16 | Geometry | Every element has a unique, valid UUID | PASS | 44 unique of 44 |
| 17 | Geometry | Unique, non-empty cube names | PASS | 44 names |
| 18 | Geometry | Valid finite coordinates; from < to on all three axes | PASS | all cubes positive-volume |
| 19 | Geometry | Valid origin/rotation vectors and non-negative finite inflate | PASS | origin [0,0,0] except rotated collars; rotation 0 on cubes; inflate >= 0 |
| 20 | Geometry | All cubes visible and exported | PASS | 44 visible/exported |
| 21 | Geometry | Every cube has all six faces (north, south, east, west, up, down) | PASS | 44 cubes x 6 sides = 264 faces |
| 22 | Geometry | Every face references a valid texture index (0 = embedded atlas) | PASS | 264 faces -> texture 0 |
| 23 | Texture | All UVs are pixel-rectangle [u1,v1,u2,v2] within the texture and non-degenerate | PASS | 264 UV rects within 256x256 |
| 24 | Geometry | No per-vertex UV objects; face fields limited to uv/texture/rotation | PASS | rect UVs only |
| 25 | Rig | groups[] has the six required group names, no duplicates, unique valid UUIDs | PASS | 6 groups: body, head, arm_right, arm_left, leg_right, leg_left |
| 26 | Rig | Only the six canonical groups are used (no unrecognised/misleading group names, no extra static groups) | PASS | exactly 6 |
| 27 | Rig | Outliner lists each group once, matching groups[] by UUID, name and origin | PASS | 6 groups in outliner |
| 28 | Rig | Every cube is referenced in the outliner exactly once; no dangling or duplicate references | PASS | 44 cubes, 44 outliner refs |
| 29 | Rig | groups[].children matches outliner membership for every group | PASS | consistent |
| 30 | Rig | Each cube belongs to exactly one group (clothing/gear follows one body part) | PASS | 44/44 cubes assigned |
| 31 | Rig | head pivot = neck (0, torso_top, 0) | PASS | origin [0.0, 24.0, 0.0], expected [0.0, 24.0, 0.0] |
| 32 | Rig | arm_right pivot = right shoulder (+shoulder_x, torso_top-0.7, 0) | PASS | origin [6.25, 23.3, 0.0], expected [6.25, 23.3, 0.0] |
| 33 | Rig | arm_left pivot = left shoulder (-shoulder_x, torso_top-0.7, 0) | PASS | origin [-6.25, 23.3, 0.0], expected [-6.25, 23.3, 0.0] |
| 34 | Rig | leg_right pivot = right hip (+leg_x, hip_y, 0) | PASS | origin [2.04, 12.0, 0.0], expected [2.04, 12.0, 0.0] |
| 35 | Rig | leg_left pivot = left hip (-leg_x, hip_y, 0) | PASS | origin [-2.04, 12.0, 0.0], expected [-2.04, 12.0, 0.0] |
| 36 | Rig | body pivot = torso/hip pivot (0, hip_y, 0) | PASS | origin [0.0, 12.0, 0.0], expected [0.0, 12.0, 0.0] |
| 37 | Rig | Hair, headwear, masks and other head gear follow the head group | PASS | head group: 12 cubes (8 hair cubes) |
| 38 | Rig | Sleeves, cuffs, gloves and hands follow their arm group (right = _r, left = _l) | PASS | arm_right 4 cubes, arm_left 4 cubes |
| 39 | Rig | Trousers, boots, bare legs and fins follow their leg group (right = _r, left = _l) | PASS | leg_right 7 cubes, leg_left 7 cubes |
| 40 | Rig | Jackets, shirts, belts, skirts, packs and torso gear follow the body group | PASS | body group: 10 cubes |
| 41 | Rig | Required content: head+hair, upper arm+hand, foot/fin and pelvis+torso cubes exist in their groups | PASS | groups: head=12, arm_right=4, arm_left=4, leg_right=7, leg_left=7, body=10 |
| 42 | Rig | Right arm/leg cubes sit on +X (character right); left arm/leg cubes sit on -X | PASS | +X = character right, -X = character left |
| 43 | Loader mirror | core.load_model (mirror of Model.java) parses the file | PASS | 264 quads, 1 embedded texture(s) |
| 44 | Loader mirror | Zero unsupported/skipped elements | PASS | skipped=0 |
| 45 | Loader mirror | Every cube face produced a render quad | PASS | 264/264 quads |
| 46 | Loader mirror | All five poseable roles detected (head, arm_right, arm_left, leg_right, leg_left) | PASS | arm_left, arm_right, head, leg_left, leg_right |

### Visual and in-game validation

- Offline previews generated: `previews/default_turnaround.png` (front, three-quarter, side, back) and `previews/default_posed.png` (T-pose + demo stride pose). Reviewed during generation for silhouette, face, hair, clothing layers, orientation and obvious clipping.
- In-game: **PASSED** - loaded through the Character Lab showcase and posed via `/spchar pose`; see `../IN_GAME_VALIDATION.md` (evidence: 0006_row2_idle.png, 0008_row2_tpose_b.png).

## Not performed / limitations of this report

- **Blockbench desktop was not run.** No model in this folder is claimed to have passed Blockbench validation. The files follow the Blockbench 5.0 `free` JSON layout (meta, resolution, textures, elements, groups, outliner) and should open in Blockbench desktop, but that remains to be confirmed manually.
- Visual review is an agent self-review of offline renders and in-game screenshots, not a human art-director sign-off. Actor likeness and frame-exact costume details are not verified.
- The validator cannot execute Blockbench's own importer, so Blockbench-specific quirks (beyond the documented format) are not exercised here.
- Z-fighting / clipping is checked by visual inspection of neutral, posed and in-game views only; no automated triangle-level clipping test exists for cubes.
