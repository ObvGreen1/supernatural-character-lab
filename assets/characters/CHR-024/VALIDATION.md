# Validation Report - CHR-024: Wetsuit Divers (2 variants)

**Generated:** 2026-12-30  
**Overall offline result:** **PASS** - 2/2 variants passed; 92/92 individual checks passed.  
**Validator:** `tools/spchar/build.py::validate_model` - strict JSON parser, Blockbench 5.0 root/schema checks, geometry/texture/rig checks from ASSETS.md sections 4, 7 and 11, and `core.load_model`, which mirrors the accepted subset of `Model.java`.  
**Blockbench desktop:** **NOT RUN** (application unavailable in this environment; not claimed as passed).  

## Variant `diver_a` - diver_a.bbmodel

**Result: PASS** (46/46 checks)

### File and texture facts

| Property | Value |
| --- | --- |
| Model file | `diver_a.bbmodel` (72,629 bytes) |
| Editable atlas | `textures/chr-024_diver_a.png` (14,836 bytes) |
| Embedded PNG | data URI, 14,836 bytes, 256x256 px, fully opaque |
| PNG SHA-256 (embedded = editable) | `3f33faa821dbb4619f55597b3895adf6f9a1f6c19dd82f7244beb141b939689f` |
| Resolution / UV size | 256 x 256 |
| Texture entries | 1 (all faces use index 0) |
| Cubes / cube faces | 66 cubes, 396 faces |
| UUIDs | 66 unique element UUIDs + 6 unique group UUIDs, no overlap |
| Bounds (model px) | X -8.60..8.60, Y 0.00..34.35, Z -12.60..5.27 |
| Size | 17.20 W x 17.87 D x 34.35 H px (2.15 blocks tall); head_top 32.00 px |
| Atlas usage | top 74 px used of 256 px; UV area sum 6,463 px^2 |
| Loader mirror | 396 quads, skipped 0, textures 1, roles: arm_left, arm_right, head, leg_left, leg_right |

### Groups and pivots

| Group | Cubes | Actual origin | Expected pivot | Pivot check |
| --- | --- | --- | --- | --- |
| `head` | 26 | [0.0, 24.0, 0.0] | [0.0, 24.0, 0.0] | PASS |
| `arm_right` | 5 | [6.6, 23.3, 0.0] | [6.6, 23.3, 0.0] | PASS |
| `arm_left` | 5 | [-6.6, 23.3, 0.0] | [-6.6, 23.3, 0.0] | PASS |
| `leg_right` | 5 | [2.14, 12.0, 0.0] | [2.14, 12.0, 0.0] | PASS |
| `leg_left` | 5 | [-2.14, 12.0, 0.0] | [-2.14, 12.0, 0.0] | PASS |
| `body` | 20 | [0.0, 12.0, 0.0] | [0.0, 12.0, 0.0] | PASS |

### Automated checks

| # | Area | Check | Result | Detail |
| --- | --- | --- | --- | --- |
| 1 | JSON | Valid strict JSON (no comments, trailing commas or non-finite numbers) | PASS | 72629 chars |
| 2 | JSON | Required root properties present | PASS | meta, name, resolution, textures, elements, groups, outliner |
| 3 | JSON | meta = {format_version: 5.0, model_format: free, box_uv: true} | PASS | {"box_uv": true, "format_version": "5.0", "model_format": "free"} |
| 4 | JSON | Non-empty model name | PASS | Diver A (Wetsuit, Blue Fins) |
| 5 | JSON | Variant / asset naming matches [a-z0-9_]+ and slot rules | PASS | CHR-024/diver_a.bbmodel |
| 6 | JSON | Resolution is a positive square Blockbench texture size (256x256 used for detail) | PASS | 256 x 256 |
| 7 | Texture | At least one embedded texture entry | PASS | 1 texture(s) |
| 8 | Texture | All texture entries are embedded PNG data URIs (no external paths) | PASS | 1 embedded URI(s) |
| 9 | Texture | Base64 decodes and every embedded payload is a real PNG | PASS | 256x256 PNG |
| 10 | Texture | PNG pixel size matches resolution and uv_width/uv_height | PASS | PNG 256x256, resolution 256x256, uv (256.0, 256.0) |
| 11 | Texture | Embedded atlas is fully opaque (entityCutout-safe, no transparent holes) | PASS | alpha range 255-255 |
| 12 | Texture | Editable PNG source exists and is byte-identical to the embedded texture | PASS | chr-024_diver_a.png (14836 bytes) |
| 13 | Geometry | At least one element | PASS | 66 element(s) |
| 14 | Geometry | Cube elements only (no mesh, no per-vertex geometry, no external references) | PASS | 66/66 cubes |
| 15 | Geometry | Element fields restricted to supported cube properties (type/from/to/uuid/faces/origin/rotation/inflate + Blockbench flags) | PASS | no unsupported fields |
| 16 | Geometry | Every element has a unique, valid UUID | PASS | 66 unique of 66 |
| 17 | Geometry | Unique, non-empty cube names | PASS | 66 names |
| 18 | Geometry | Valid finite coordinates; from < to on all three axes | PASS | all cubes positive-volume |
| 19 | Geometry | Valid origin/rotation vectors and non-negative finite inflate | PASS | origin [0,0,0] except rotated collars; rotation 0 on cubes; inflate >= 0 |
| 20 | Geometry | All cubes visible and exported | PASS | 66 visible/exported |
| 21 | Geometry | Every cube has all six faces (north, south, east, west, up, down) | PASS | 66 cubes x 6 sides = 396 faces |
| 22 | Geometry | Every face references a valid texture index (0 = embedded atlas) | PASS | 396 faces -> texture 0 |
| 23 | Texture | All UVs are pixel-rectangle [u1,v1,u2,v2] within the texture and non-degenerate | PASS | 396 UV rects within 256x256 |
| 24 | Geometry | No per-vertex UV objects; face fields limited to uv/texture/rotation | PASS | rect UVs only |
| 25 | Rig | groups[] has the six required group names, no duplicates, unique valid UUIDs | PASS | 6 groups: body, head, arm_right, arm_left, leg_right, leg_left |
| 26 | Rig | Only the six canonical groups are used (no unrecognised/misleading group names, no extra static groups) | PASS | exactly 6 |
| 27 | Rig | Outliner lists each group once, matching groups[] by UUID, name and origin | PASS | 6 groups in outliner |
| 28 | Rig | Every cube is referenced in the outliner exactly once; no dangling or duplicate references | PASS | 66 cubes, 66 outliner refs |
| 29 | Rig | groups[].children matches outliner membership for every group | PASS | consistent |
| 30 | Rig | Each cube belongs to exactly one group (clothing/gear follows one body part) | PASS | 66/66 cubes assigned |
| 31 | Rig | head pivot = neck (0, torso_top, 0) | PASS | origin [0.0, 24.0, 0.0], expected [0.0, 24.0, 0.0] |
| 32 | Rig | arm_right pivot = right shoulder (+shoulder_x, torso_top-0.7, 0) | PASS | origin [6.6, 23.3, 0.0], expected [6.6, 23.3, 0.0] |
| 33 | Rig | arm_left pivot = left shoulder (-shoulder_x, torso_top-0.7, 0) | PASS | origin [-6.6, 23.3, 0.0], expected [-6.6, 23.3, 0.0] |
| 34 | Rig | leg_right pivot = right hip (+leg_x, hip_y, 0) | PASS | origin [2.14, 12.0, 0.0], expected [2.14, 12.0, 0.0] |
| 35 | Rig | leg_left pivot = left hip (-leg_x, hip_y, 0) | PASS | origin [-2.14, 12.0, 0.0], expected [-2.14, 12.0, 0.0] |
| 36 | Rig | body pivot = torso/hip pivot (0, hip_y, 0) | PASS | origin [0.0, 12.0, 0.0], expected [0.0, 12.0, 0.0] |
| 37 | Rig | Hair, headwear, masks and other head gear follow the head group | PASS | head group: 26 cubes (8 hair cubes) |
| 38 | Rig | Sleeves, cuffs, gloves and hands follow their arm group (right = _r, left = _l) | PASS | arm_right 5 cubes, arm_left 5 cubes |
| 39 | Rig | Trousers, boots, bare legs and fins follow their leg group (right = _r, left = _l) | PASS | leg_right 5 cubes, leg_left 5 cubes |
| 40 | Rig | Jackets, shirts, belts, skirts, packs and torso gear follow the body group | PASS | body group: 20 cubes |
| 41 | Rig | Required content: head+hair, upper arm+hand, foot/fin and pelvis+torso cubes exist in their groups | PASS | groups: head=26, arm_right=5, arm_left=5, leg_right=5, leg_left=5, body=20 |
| 42 | Rig | Right arm/leg cubes sit on +X (character right); left arm/leg cubes sit on -X | PASS | +X = character right, -X = character left |
| 43 | Loader mirror | core.load_model (mirror of Model.java) parses the file | PASS | 396 quads, 1 embedded texture(s) |
| 44 | Loader mirror | Zero unsupported/skipped elements | PASS | skipped=0 |
| 45 | Loader mirror | Every cube face produced a render quad | PASS | 396/396 quads |
| 46 | Loader mirror | All five poseable roles detected (head, arm_right, arm_left, leg_right, leg_left) | PASS | arm_left, arm_right, head, leg_left, leg_right |

### Visual and in-game validation

- Offline previews generated: `previews/diver_a_turnaround.png` (front, three-quarter, side, back) and `previews/diver_a_posed.png` (T-pose + demo stride pose). Reviewed during generation for silhouette, face, hair, clothing layers, orientation and obvious clipping.
- In-game: **PASSED** - loaded through the Character Lab showcase and posed via `/spchar pose`; see `../IN_GAME_VALIDATION.md` (evidence: 0015_row5_idle.png, 0017_row5_tpose_b.png).

## Variant `diver_b` - diver_b.bbmodel

**Result: PASS** (46/46 checks)

### File and texture facts

| Property | Value |
| --- | --- |
| Model file | `diver_b.bbmodel` (66,432 bytes) |
| Editable atlas | `textures/chr-024_diver_b.png` (13,453 bytes) |
| Embedded PNG | data URI, 13,453 bytes, 256x256 px, fully opaque |
| PNG SHA-256 (embedded = editable) | `2533d5a269d7aff5a1bb2af30ce81bff718a6bf2ff6d20734bbdea3b11406712` |
| Resolution / UV size | 256 x 256 |
| Texture entries | 1 (all faces use index 0) |
| Cubes / cube faces | 60 cubes, 360 faces |
| UUIDs | 60 unique element UUIDs + 6 unique group UUIDs, no overlap |
| Bounds (model px) | X -7.91..7.91, Y 0.00..33.70, Z -12.60..5.05 |
| Size | 15.82 W x 17.65 D x 33.70 H px (2.11 blocks tall); head_top 31.35 px |
| Atlas usage | top 69 px used of 256 px; UV area sum 5,524 px^2 |
| Loader mirror | 360 quads, skipped 0, textures 1, roles: arm_left, arm_right, head, leg_left, leg_right |

### Groups and pivots

| Group | Cubes | Actual origin | Expected pivot | Pivot check |
| --- | --- | --- | --- | --- |
| `head` | 20 | [0.0, 23.55, 0.0] | [0.0, 23.55, 0.0] | PASS |
| `arm_right` | 5 | [6.12, 22.85, 0.0] | [6.12, 22.85, 0.0] | PASS |
| `arm_left` | 5 | [-6.12, 22.85, 0.0] | [-6.12, 22.85, 0.0] | PASS |
| `leg_right` | 5 | [1.99, 12.0, 0.0] | [1.99, 12.0, 0.0] | PASS |
| `leg_left` | 5 | [-1.99, 12.0, 0.0] | [-1.99, 12.0, 0.0] | PASS |
| `body` | 20 | [0.0, 12.0, 0.0] | [0.0, 12.0, 0.0] | PASS |

### Automated checks

| # | Area | Check | Result | Detail |
| --- | --- | --- | --- | --- |
| 1 | JSON | Valid strict JSON (no comments, trailing commas or non-finite numbers) | PASS | 66432 chars |
| 2 | JSON | Required root properties present | PASS | meta, name, resolution, textures, elements, groups, outliner |
| 3 | JSON | meta = {format_version: 5.0, model_format: free, box_uv: true} | PASS | {"box_uv": true, "format_version": "5.0", "model_format": "free"} |
| 4 | JSON | Non-empty model name | PASS | Diver B (Wetsuit, Red Fins) |
| 5 | JSON | Variant / asset naming matches [a-z0-9_]+ and slot rules | PASS | CHR-024/diver_b.bbmodel |
| 6 | JSON | Resolution is a positive square Blockbench texture size (256x256 used for detail) | PASS | 256 x 256 |
| 7 | Texture | At least one embedded texture entry | PASS | 1 texture(s) |
| 8 | Texture | All texture entries are embedded PNG data URIs (no external paths) | PASS | 1 embedded URI(s) |
| 9 | Texture | Base64 decodes and every embedded payload is a real PNG | PASS | 256x256 PNG |
| 10 | Texture | PNG pixel size matches resolution and uv_width/uv_height | PASS | PNG 256x256, resolution 256x256, uv (256.0, 256.0) |
| 11 | Texture | Embedded atlas is fully opaque (entityCutout-safe, no transparent holes) | PASS | alpha range 255-255 |
| 12 | Texture | Editable PNG source exists and is byte-identical to the embedded texture | PASS | chr-024_diver_b.png (13453 bytes) |
| 13 | Geometry | At least one element | PASS | 60 element(s) |
| 14 | Geometry | Cube elements only (no mesh, no per-vertex geometry, no external references) | PASS | 60/60 cubes |
| 15 | Geometry | Element fields restricted to supported cube properties (type/from/to/uuid/faces/origin/rotation/inflate + Blockbench flags) | PASS | no unsupported fields |
| 16 | Geometry | Every element has a unique, valid UUID | PASS | 60 unique of 60 |
| 17 | Geometry | Unique, non-empty cube names | PASS | 60 names |
| 18 | Geometry | Valid finite coordinates; from < to on all three axes | PASS | all cubes positive-volume |
| 19 | Geometry | Valid origin/rotation vectors and non-negative finite inflate | PASS | origin [0,0,0] except rotated collars; rotation 0 on cubes; inflate >= 0 |
| 20 | Geometry | All cubes visible and exported | PASS | 60 visible/exported |
| 21 | Geometry | Every cube has all six faces (north, south, east, west, up, down) | PASS | 60 cubes x 6 sides = 360 faces |
| 22 | Geometry | Every face references a valid texture index (0 = embedded atlas) | PASS | 360 faces -> texture 0 |
| 23 | Texture | All UVs are pixel-rectangle [u1,v1,u2,v2] within the texture and non-degenerate | PASS | 360 UV rects within 256x256 |
| 24 | Geometry | No per-vertex UV objects; face fields limited to uv/texture/rotation | PASS | rect UVs only |
| 25 | Rig | groups[] has the six required group names, no duplicates, unique valid UUIDs | PASS | 6 groups: body, head, arm_right, arm_left, leg_right, leg_left |
| 26 | Rig | Only the six canonical groups are used (no unrecognised/misleading group names, no extra static groups) | PASS | exactly 6 |
| 27 | Rig | Outliner lists each group once, matching groups[] by UUID, name and origin | PASS | 6 groups in outliner |
| 28 | Rig | Every cube is referenced in the outliner exactly once; no dangling or duplicate references | PASS | 60 cubes, 60 outliner refs |
| 29 | Rig | groups[].children matches outliner membership for every group | PASS | consistent |
| 30 | Rig | Each cube belongs to exactly one group (clothing/gear follows one body part) | PASS | 60/60 cubes assigned |
| 31 | Rig | head pivot = neck (0, torso_top, 0) | PASS | origin [0.0, 23.55, 0.0], expected [0.0, 23.55, 0.0] |
| 32 | Rig | arm_right pivot = right shoulder (+shoulder_x, torso_top-0.7, 0) | PASS | origin [6.12, 22.85, 0.0], expected [6.12, 22.85, 0.0] |
| 33 | Rig | arm_left pivot = left shoulder (-shoulder_x, torso_top-0.7, 0) | PASS | origin [-6.12, 22.85, 0.0], expected [-6.12, 22.85, 0.0] |
| 34 | Rig | leg_right pivot = right hip (+leg_x, hip_y, 0) | PASS | origin [1.99, 12.0, 0.0], expected [1.99, 12.0, 0.0] |
| 35 | Rig | leg_left pivot = left hip (-leg_x, hip_y, 0) | PASS | origin [-1.99, 12.0, 0.0], expected [-1.99, 12.0, 0.0] |
| 36 | Rig | body pivot = torso/hip pivot (0, hip_y, 0) | PASS | origin [0.0, 12.0, 0.0], expected [0.0, 12.0, 0.0] |
| 37 | Rig | Hair, headwear, masks and other head gear follow the head group | PASS | head group: 20 cubes (1 hair cubes) |
| 38 | Rig | Sleeves, cuffs, gloves and hands follow their arm group (right = _r, left = _l) | PASS | arm_right 5 cubes, arm_left 5 cubes |
| 39 | Rig | Trousers, boots, bare legs and fins follow their leg group (right = _r, left = _l) | PASS | leg_right 5 cubes, leg_left 5 cubes |
| 40 | Rig | Jackets, shirts, belts, skirts, packs and torso gear follow the body group | PASS | body group: 20 cubes |
| 41 | Rig | Required content: head+hair, upper arm+hand, foot/fin and pelvis+torso cubes exist in their groups | PASS | groups: head=20, arm_right=5, arm_left=5, leg_right=5, leg_left=5, body=20 |
| 42 | Rig | Right arm/leg cubes sit on +X (character right); left arm/leg cubes sit on -X | PASS | +X = character right, -X = character left |
| 43 | Loader mirror | core.load_model (mirror of Model.java) parses the file | PASS | 360 quads, 1 embedded texture(s) |
| 44 | Loader mirror | Zero unsupported/skipped elements | PASS | skipped=0 |
| 45 | Loader mirror | Every cube face produced a render quad | PASS | 360/360 quads |
| 46 | Loader mirror | All five poseable roles detected (head, arm_right, arm_left, leg_right, leg_left) | PASS | arm_left, arm_right, head, leg_left, leg_right |

### Visual and in-game validation

- Offline previews generated: `previews/diver_b_turnaround.png` (front, three-quarter, side, back) and `previews/diver_b_posed.png` (T-pose + demo stride pose). Reviewed during generation for silhouette, face, hair, clothing layers, orientation and obvious clipping.
- In-game: **PASSED** - loaded through the Character Lab showcase and posed via `/spchar pose`; see `../IN_GAME_VALIDATION.md` (evidence: 0015_row5_idle.png, 0017_row5_tpose_b.png).

## Not performed / limitations of this report

- **Blockbench desktop was not run.** No model in this folder is claimed to have passed Blockbench validation. The files follow the Blockbench 5.0 `free` JSON layout (meta, resolution, textures, elements, groups, outliner) and should open in Blockbench desktop, but that remains to be confirmed manually.
- Visual review is an agent self-review of offline renders and in-game screenshots, not a human art-director sign-off. Actor likeness and frame-exact costume details are not verified.
- The validator cannot execute Blockbench's own importer, so Blockbench-specific quirks (beyond the documented format) are not exercised here.
- Z-fighting / clipping is checked by visual inspection of neutral, posed and in-game views only; no automated triangle-level clipping test exists for cubes.
