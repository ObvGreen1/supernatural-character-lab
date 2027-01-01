# Validation Report - CHR-019: Constance's Two Ghost Children

**Generated:** 2026-12-30  
**Overall offline result:** **PASS** - 2/2 variants passed; 92/92 individual checks passed.  
**Validator:** `tools/spchar/build.py::validate_model` - strict JSON parser, Blockbench 5.0 root/schema checks, geometry/texture/rig checks from ASSETS.md sections 4, 7 and 11, and `core.load_model`, which mirrors the accepted subset of `Model.java`.  
**Blockbench desktop:** **NOT RUN** (application unavailable in this environment; not claimed as passed).  

## Variant `child_a` - child_a.bbmodel

**Result: PASS** (46/46 checks)

### File and texture facts

| Property | Value |
| --- | --- |
| Model file | `child_a.bbmodel` (44,379 bytes) |
| Editable atlas | `textures/chr-019_child_a.png` (10,366 bytes) |
| Embedded PNG | data URI, 10,366 bytes, 256x256 px, fully opaque |
| PNG SHA-256 (embedded = editable) | `fdbdf74973844086e17f40a9e63467e142b1dca1659d9e231a2669841d360de6` |
| Resolution / UV size | 256 x 256 |
| Texture entries | 1 (all faces use index 0) |
| Cubes / cube faces | 36 cubes, 216 faces |
| UUIDs | 36 unique element UUIDs + 6 unique group UUIDs, no overlap |
| Bounds (model px) | X -6.15..6.15, Y 0.00..23.22, Z -4.42..4.46 |
| Size | 12.30 W x 8.88 D x 23.22 H px (1.45 blocks tall); head_top 22.60 px |
| Atlas usage | top 50 px used of 256 px; UV area sum 3,900 px^2 |
| Loader mirror | 216 quads, skipped 0, textures 1, roles: arm_left, arm_right, head, leg_left, leg_right |

### Groups and pivots

| Group | Cubes | Actual origin | Expected pivot | Pivot check |
| --- | --- | --- | --- | --- |
| `head` | 12 | [0.0, 15.55, 0.0] | [0.0, 15.55, 0.0] | PASS |
| `arm_right` | 4 | [4.85, 14.85, 0.0] | [4.85, 14.85, 0.0] | PASS |
| `arm_left` | 4 | [-4.85, 14.85, 0.0] | [-4.85, 14.85, 0.0] | PASS |
| `leg_right` | 4 | [1.62, 8.15, 0.0] | [1.62, 8.15, 0.0] | PASS |
| `leg_left` | 4 | [-1.62, 8.15, 0.0] | [-1.62, 8.15, 0.0] | PASS |
| `body` | 8 | [0.0, 8.15, 0.0] | [0.0, 8.15, 0.0] | PASS |

### Automated checks

| # | Area | Check | Result | Detail |
| --- | --- | --- | --- | --- |
| 1 | JSON | Valid strict JSON (no comments, trailing commas or non-finite numbers) | PASS | 44379 chars |
| 2 | JSON | Required root properties present | PASS | meta, name, resolution, textures, elements, groups, outliner |
| 3 | JSON | meta = {format_version: 5.0, model_format: free, box_uv: true} | PASS | {"box_uv": true, "format_version": "5.0", "model_format": "free"} |
| 4 | JSON | Non-empty model name | PASS | Ghost Child (Boy, 1981) |
| 5 | JSON | Variant / asset naming matches [a-z0-9_]+ and slot rules | PASS | CHR-019/child_a.bbmodel |
| 6 | JSON | Resolution is a positive square Blockbench texture size (256x256 used for detail) | PASS | 256 x 256 |
| 7 | Texture | At least one embedded texture entry | PASS | 1 texture(s) |
| 8 | Texture | All texture entries are embedded PNG data URIs (no external paths) | PASS | 1 embedded URI(s) |
| 9 | Texture | Base64 decodes and every embedded payload is a real PNG | PASS | 256x256 PNG |
| 10 | Texture | PNG pixel size matches resolution and uv_width/uv_height | PASS | PNG 256x256, resolution 256x256, uv (256.0, 256.0) |
| 11 | Texture | Embedded atlas is fully opaque (entityCutout-safe, no transparent holes) | PASS | alpha range 255-255 |
| 12 | Texture | Editable PNG source exists and is byte-identical to the embedded texture | PASS | chr-019_child_a.png (10366 bytes) |
| 13 | Geometry | At least one element | PASS | 36 element(s) |
| 14 | Geometry | Cube elements only (no mesh, no per-vertex geometry, no external references) | PASS | 36/36 cubes |
| 15 | Geometry | Element fields restricted to supported cube properties (type/from/to/uuid/faces/origin/rotation/inflate + Blockbench flags) | PASS | no unsupported fields |
| 16 | Geometry | Every element has a unique, valid UUID | PASS | 36 unique of 36 |
| 17 | Geometry | Unique, non-empty cube names | PASS | 36 names |
| 18 | Geometry | Valid finite coordinates; from < to on all three axes | PASS | all cubes positive-volume |
| 19 | Geometry | Valid origin/rotation vectors and non-negative finite inflate | PASS | origin [0,0,0] except rotated collars; rotation 0 on cubes; inflate >= 0 |
| 20 | Geometry | All cubes visible and exported | PASS | 36 visible/exported |
| 21 | Geometry | Every cube has all six faces (north, south, east, west, up, down) | PASS | 36 cubes x 6 sides = 216 faces |
| 22 | Geometry | Every face references a valid texture index (0 = embedded atlas) | PASS | 216 faces -> texture 0 |
| 23 | Texture | All UVs are pixel-rectangle [u1,v1,u2,v2] within the texture and non-degenerate | PASS | 216 UV rects within 256x256 |
| 24 | Geometry | No per-vertex UV objects; face fields limited to uv/texture/rotation | PASS | rect UVs only |
| 25 | Rig | groups[] has the six required group names, no duplicates, unique valid UUIDs | PASS | 6 groups: body, head, arm_right, arm_left, leg_right, leg_left |
| 26 | Rig | Only the six canonical groups are used (no unrecognised/misleading group names, no extra static groups) | PASS | exactly 6 |
| 27 | Rig | Outliner lists each group once, matching groups[] by UUID, name and origin | PASS | 6 groups in outliner |
| 28 | Rig | Every cube is referenced in the outliner exactly once; no dangling or duplicate references | PASS | 36 cubes, 36 outliner refs |
| 29 | Rig | groups[].children matches outliner membership for every group | PASS | consistent |
| 30 | Rig | Each cube belongs to exactly one group (clothing/gear follows one body part) | PASS | 36/36 cubes assigned |
| 31 | Rig | head pivot = neck (0, torso_top, 0) | PASS | origin [0.0, 15.55, 0.0], expected [0.0, 15.55, 0.0] |
| 32 | Rig | arm_right pivot = right shoulder (+shoulder_x, torso_top-0.7, 0) | PASS | origin [4.85, 14.85, 0.0], expected [4.85, 14.85, 0.0] |
| 33 | Rig | arm_left pivot = left shoulder (-shoulder_x, torso_top-0.7, 0) | PASS | origin [-4.85, 14.85, 0.0], expected [-4.85, 14.85, 0.0] |
| 34 | Rig | leg_right pivot = right hip (+leg_x, hip_y, 0) | PASS | origin [1.62, 8.15, 0.0], expected [1.62, 8.15, 0.0] |
| 35 | Rig | leg_left pivot = left hip (-leg_x, hip_y, 0) | PASS | origin [-1.62, 8.15, 0.0], expected [-1.62, 8.15, 0.0] |
| 36 | Rig | body pivot = torso/hip pivot (0, hip_y, 0) | PASS | origin [0.0, 8.15, 0.0], expected [0.0, 8.15, 0.0] |
| 37 | Rig | Hair, headwear, masks and other head gear follow the head group | PASS | head group: 12 cubes (8 hair cubes) |
| 38 | Rig | Sleeves, cuffs, gloves and hands follow their arm group (right = _r, left = _l) | PASS | arm_right 4 cubes, arm_left 4 cubes |
| 39 | Rig | Trousers, boots, bare legs and fins follow their leg group (right = _r, left = _l) | PASS | leg_right 4 cubes, leg_left 4 cubes |
| 40 | Rig | Jackets, shirts, belts, skirts, packs and torso gear follow the body group | PASS | body group: 8 cubes |
| 41 | Rig | Required content: head+hair, upper arm+hand, foot/fin and pelvis+torso cubes exist in their groups | PASS | groups: head=12, arm_right=4, arm_left=4, leg_right=4, leg_left=4, body=8 |
| 42 | Rig | Right arm/leg cubes sit on +X (character right); left arm/leg cubes sit on -X | PASS | +X = character right, -X = character left |
| 43 | Loader mirror | core.load_model (mirror of Model.java) parses the file | PASS | 216 quads, 1 embedded texture(s) |
| 44 | Loader mirror | Zero unsupported/skipped elements | PASS | skipped=0 |
| 45 | Loader mirror | Every cube face produced a render quad | PASS | 216/216 quads |
| 46 | Loader mirror | All five poseable roles detected (head, arm_right, arm_left, leg_right, leg_left) | PASS | arm_left, arm_right, head, leg_left, leg_right |

### Visual and in-game validation

- Offline previews generated: `previews/child_a_turnaround.png` (front, three-quarter, side, back) and `previews/child_a_posed.png` (T-pose + demo stride pose). Reviewed during generation for silhouette, face, hair, clothing layers, orientation and obvious clipping.
- In-game: **PASSED** - loaded through the Character Lab showcase and posed via `/spchar pose`; see `../IN_GAME_VALIDATION.md` (evidence: 0012_row4_idle.png, 0013_row4_tpose_a.png).

## Variant `child_b` - child_b.bbmodel

**Result: PASS** (46/46 checks)

### File and texture facts

| Property | Value |
| --- | --- |
| Model file | `child_b.bbmodel` (54,089 bytes) |
| Editable atlas | `textures/chr-019_child_b.png` (14,367 bytes) |
| Embedded PNG | data URI, 14,367 bytes, 256x256 px, fully opaque |
| PNG SHA-256 (embedded = editable) | `841b29a6e482c07ba045176053546e70e9a4567242a73478753ff5ecd319a212` |
| Resolution / UV size | 256 x 256 |
| Texture entries | 1 (all faces use index 0) |
| Cubes / cube faces | 42 cubes, 252 faces |
| UUIDs | 42 unique element UUIDs + 6 unique group UUIDs, no overlap |
| Bounds (model px) | X -6.00..6.00, Y 0.00..22.43, Z -4.45..4.77 |
| Size | 12.00 W x 9.22 D x 22.43 H px (1.40 blocks tall); head_top 21.30 px |
| Atlas usage | top 57 px used of 256 px; UV area sum 5,350 px^2 |
| Loader mirror | 252 quads, skipped 0, textures 1, roles: arm_left, arm_right, head, leg_left, leg_right |

### Groups and pivots

| Group | Cubes | Actual origin | Expected pivot | Pivot check |
| --- | --- | --- | --- | --- |
| `head` | 24 | [0.0, 14.35, 0.0] | [0.0, 14.35, 0.0] | PASS |
| `arm_right` | 4 | [4.45, 13.65, 0.0] | [4.45, 13.65, 0.0] | PASS |
| `arm_left` | 4 | [-4.45, 13.65, 0.0] | [-4.45, 13.65, 0.0] | PASS |
| `leg_right` | 2 | [1.5, 7.45, 0.0] | [1.5, 7.45, 0.0] | PASS |
| `leg_left` | 2 | [-1.5, 7.45, 0.0] | [-1.5, 7.45, 0.0] | PASS |
| `body` | 6 | [0.0, 7.45, 0.0] | [0.0, 7.45, 0.0] | PASS |

### Automated checks

| # | Area | Check | Result | Detail |
| --- | --- | --- | --- | --- |
| 1 | JSON | Valid strict JSON (no comments, trailing commas or non-finite numbers) | PASS | 54089 chars |
| 2 | JSON | Required root properties present | PASS | meta, name, resolution, textures, elements, groups, outliner |
| 3 | JSON | meta = {format_version: 5.0, model_format: free, box_uv: true} | PASS | {"box_uv": true, "format_version": "5.0", "model_format": "free"} |
| 4 | JSON | Non-empty model name | PASS | Ghost Child (Girl, 1981) |
| 5 | JSON | Variant / asset naming matches [a-z0-9_]+ and slot rules | PASS | CHR-019/child_b.bbmodel |
| 6 | JSON | Resolution is a positive square Blockbench texture size (256x256 used for detail) | PASS | 256 x 256 |
| 7 | Texture | At least one embedded texture entry | PASS | 1 texture(s) |
| 8 | Texture | All texture entries are embedded PNG data URIs (no external paths) | PASS | 1 embedded URI(s) |
| 9 | Texture | Base64 decodes and every embedded payload is a real PNG | PASS | 256x256 PNG |
| 10 | Texture | PNG pixel size matches resolution and uv_width/uv_height | PASS | PNG 256x256, resolution 256x256, uv (256.0, 256.0) |
| 11 | Texture | Embedded atlas is fully opaque (entityCutout-safe, no transparent holes) | PASS | alpha range 255-255 |
| 12 | Texture | Editable PNG source exists and is byte-identical to the embedded texture | PASS | chr-019_child_b.png (14367 bytes) |
| 13 | Geometry | At least one element | PASS | 42 element(s) |
| 14 | Geometry | Cube elements only (no mesh, no per-vertex geometry, no external references) | PASS | 42/42 cubes |
| 15 | Geometry | Element fields restricted to supported cube properties (type/from/to/uuid/faces/origin/rotation/inflate + Blockbench flags) | PASS | no unsupported fields |
| 16 | Geometry | Every element has a unique, valid UUID | PASS | 42 unique of 42 |
| 17 | Geometry | Unique, non-empty cube names | PASS | 42 names |
| 18 | Geometry | Valid finite coordinates; from < to on all three axes | PASS | all cubes positive-volume |
| 19 | Geometry | Valid origin/rotation vectors and non-negative finite inflate | PASS | origin [0,0,0] except rotated collars; rotation 0 on cubes; inflate >= 0 |
| 20 | Geometry | All cubes visible and exported | PASS | 42 visible/exported |
| 21 | Geometry | Every cube has all six faces (north, south, east, west, up, down) | PASS | 42 cubes x 6 sides = 252 faces |
| 22 | Geometry | Every face references a valid texture index (0 = embedded atlas) | PASS | 252 faces -> texture 0 |
| 23 | Texture | All UVs are pixel-rectangle [u1,v1,u2,v2] within the texture and non-degenerate | PASS | 252 UV rects within 256x256 |
| 24 | Geometry | No per-vertex UV objects; face fields limited to uv/texture/rotation | PASS | rect UVs only |
| 25 | Rig | groups[] has the six required group names, no duplicates, unique valid UUIDs | PASS | 6 groups: body, head, arm_right, arm_left, leg_right, leg_left |
| 26 | Rig | Only the six canonical groups are used (no unrecognised/misleading group names, no extra static groups) | PASS | exactly 6 |
| 27 | Rig | Outliner lists each group once, matching groups[] by UUID, name and origin | PASS | 6 groups in outliner |
| 28 | Rig | Every cube is referenced in the outliner exactly once; no dangling or duplicate references | PASS | 42 cubes, 42 outliner refs |
| 29 | Rig | groups[].children matches outliner membership for every group | PASS | consistent |
| 30 | Rig | Each cube belongs to exactly one group (clothing/gear follows one body part) | PASS | 42/42 cubes assigned |
| 31 | Rig | head pivot = neck (0, torso_top, 0) | PASS | origin [0.0, 14.35, 0.0], expected [0.0, 14.35, 0.0] |
| 32 | Rig | arm_right pivot = right shoulder (+shoulder_x, torso_top-0.7, 0) | PASS | origin [4.45, 13.65, 0.0], expected [4.45, 13.65, 0.0] |
| 33 | Rig | arm_left pivot = left shoulder (-shoulder_x, torso_top-0.7, 0) | PASS | origin [-4.45, 13.65, 0.0], expected [-4.45, 13.65, 0.0] |
| 34 | Rig | leg_right pivot = right hip (+leg_x, hip_y, 0) | PASS | origin [1.5, 7.45, 0.0], expected [1.5, 7.45, 0.0] |
| 35 | Rig | leg_left pivot = left hip (-leg_x, hip_y, 0) | PASS | origin [-1.5, 7.45, 0.0], expected [-1.5, 7.45, 0.0] |
| 36 | Rig | body pivot = torso/hip pivot (0, hip_y, 0) | PASS | origin [0.0, 7.45, 0.0], expected [0.0, 7.45, 0.0] |
| 37 | Rig | Hair, headwear, masks and other head gear follow the head group | PASS | head group: 24 cubes (18 hair cubes) |
| 38 | Rig | Sleeves, cuffs, gloves and hands follow their arm group (right = _r, left = _l) | PASS | arm_right 4 cubes, arm_left 4 cubes |
| 39 | Rig | Trousers, boots, bare legs and fins follow their leg group (right = _r, left = _l) | PASS | leg_right 2 cubes, leg_left 2 cubes |
| 40 | Rig | Jackets, shirts, belts, skirts, packs and torso gear follow the body group | PASS | body group: 6 cubes |
| 41 | Rig | Required content: head+hair, upper arm+hand, foot/fin and pelvis+torso cubes exist in their groups | PASS | groups: head=24, arm_right=4, arm_left=4, leg_right=2, leg_left=2, body=6 |
| 42 | Rig | Right arm/leg cubes sit on +X (character right); left arm/leg cubes sit on -X | PASS | +X = character right, -X = character left |
| 43 | Loader mirror | core.load_model (mirror of Model.java) parses the file | PASS | 252 quads, 1 embedded texture(s) |
| 44 | Loader mirror | Zero unsupported/skipped elements | PASS | skipped=0 |
| 45 | Loader mirror | Every cube face produced a render quad | PASS | 252/252 quads |
| 46 | Loader mirror | All five poseable roles detected (head, arm_right, arm_left, leg_right, leg_left) | PASS | arm_left, arm_right, head, leg_left, leg_right |

### Visual and in-game validation

- Offline previews generated: `previews/child_b_turnaround.png` (front, three-quarter, side, back) and `previews/child_b_posed.png` (T-pose + demo stride pose). Reviewed during generation for silhouette, face, hair, clothing layers, orientation and obvious clipping.
- In-game: **PASSED** - loaded through the Character Lab showcase and posed via `/spchar pose`; see `../IN_GAME_VALIDATION.md` (evidence: 0012_row4_idle.png, 0013_row4_tpose_a.png).

## Not performed / limitations of this report

- **Blockbench desktop was not run.** No model in this folder is claimed to have passed Blockbench validation. The files follow the Blockbench 5.0 `free` JSON layout (meta, resolution, textures, elements, groups, outliner) and should open in Blockbench desktop, but that remains to be confirmed manually.
- Visual review is an agent self-review of offline renders and in-game screenshots, not a human art-director sign-off. Actor likeness and frame-exact costume details are not verified.
- The validator cannot execute Blockbench's own importer, so Blockbench-specific quirks (beyond the documented format) are not exercised here.
- Z-fighting / clipping is checked by visual inspection of neutral, posed and in-game views only; no automated triangle-level clipping test exists for cubes.
