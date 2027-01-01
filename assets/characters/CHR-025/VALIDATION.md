# Validation Report - CHR-025: Motel and Hotel Clerks (2 variants)

**Generated:** 2026-12-30  
**Overall offline result:** **PASS** - 2/2 variants passed; 92/92 individual checks passed.  
**Validator:** `tools/spchar/build.py::validate_model` - strict JSON parser, Blockbench 5.0 root/schema checks, geometry/texture/rig checks from ASSETS.md sections 4, 7 and 11, and `core.load_model`, which mirrors the accepted subset of `Model.java`.  
**Blockbench desktop:** **NOT RUN** (application unavailable in this environment; not claimed as passed).  

## Variant `motel_clerk` - motel_clerk.bbmodel

**Result: PASS** (46/46 checks)

### File and texture facts

| Property | Value |
| --- | --- |
| Model file | `motel_clerk.bbmodel` (53,954 bytes) |
| Editable atlas | `textures/chr-025_motel_clerk.png` (15,382 bytes) |
| Embedded PNG | data URI, 15,382 bytes, 256x256 px, fully opaque |
| PNG SHA-256 (embedded = editable) | `df11ba958e01890cd81759a0b5dd0b0f06c87eaf82a2ccfebeee497cec59dd1a` |
| Resolution / UV size | 256 x 256 |
| Texture entries | 1 (all faces use index 0) |
| Cubes / cube faces | 40 cubes, 240 faces |
| UUIDs | 40 unique element UUIDs + 6 unique group UUIDs, no overlap |
| Bounds (model px) | X -8.20..8.20, Y 0.00..32.51, Z -4.62..4.36 |
| Size | 16.40 W x 8.98 D x 32.51 H px (2.03 blocks tall); head_top 31.90 px |
| Atlas usage | top 61 px used of 256 px; UV area sum 6,398 px^2 |
| Loader mirror | 240 quads, skipped 0, textures 1, roles: arm_left, arm_right, head, leg_left, leg_right |

### Groups and pivots

| Group | Cubes | Actual origin | Expected pivot | Pivot check |
| --- | --- | --- | --- | --- |
| `head` | 12 | [0.0, 24.0, 0.0] | [0.0, 24.0, 0.0] | PASS |
| `arm_right` | 4 | [6.3, 23.3, 0.0] | [6.3, 23.3, 0.0] | PASS |
| `arm_left` | 4 | [-6.3, 23.3, 0.0] | [-6.3, 23.3, 0.0] | PASS |
| `leg_right` | 5 | [2.06, 12.0, 0.0] | [2.06, 12.0, 0.0] | PASS |
| `leg_left` | 5 | [-2.06, 12.0, 0.0] | [-2.06, 12.0, 0.0] | PASS |
| `body` | 10 | [0.0, 12.0, 0.0] | [0.0, 12.0, 0.0] | PASS |

### Automated checks

| # | Area | Check | Result | Detail |
| --- | --- | --- | --- | --- |
| 1 | JSON | Valid strict JSON (no comments, trailing commas or non-finite numbers) | PASS | 53954 chars |
| 2 | JSON | Required root properties present | PASS | meta, name, resolution, textures, elements, groups, outliner |
| 3 | JSON | meta = {format_version: 5.0, model_format: free, box_uv: true} | PASS | {"box_uv": true, "format_version": "5.0", "model_format": "free"} |
| 4 | JSON | Non-empty model name | PASS | Motel Clerk (Tired Man) |
| 5 | JSON | Variant / asset naming matches [a-z0-9_]+ and slot rules | PASS | CHR-025/motel_clerk.bbmodel |
| 6 | JSON | Resolution is a positive square Blockbench texture size (256x256 used for detail) | PASS | 256 x 256 |
| 7 | Texture | At least one embedded texture entry | PASS | 1 texture(s) |
| 8 | Texture | All texture entries are embedded PNG data URIs (no external paths) | PASS | 1 embedded URI(s) |
| 9 | Texture | Base64 decodes and every embedded payload is a real PNG | PASS | 256x256 PNG |
| 10 | Texture | PNG pixel size matches resolution and uv_width/uv_height | PASS | PNG 256x256, resolution 256x256, uv (256.0, 256.0) |
| 11 | Texture | Embedded atlas is fully opaque (entityCutout-safe, no transparent holes) | PASS | alpha range 255-255 |
| 12 | Texture | Editable PNG source exists and is byte-identical to the embedded texture | PASS | chr-025_motel_clerk.png (15382 bytes) |
| 13 | Geometry | At least one element | PASS | 40 element(s) |
| 14 | Geometry | Cube elements only (no mesh, no per-vertex geometry, no external references) | PASS | 40/40 cubes |
| 15 | Geometry | Element fields restricted to supported cube properties (type/from/to/uuid/faces/origin/rotation/inflate + Blockbench flags) | PASS | no unsupported fields |
| 16 | Geometry | Every element has a unique, valid UUID | PASS | 40 unique of 40 |
| 17 | Geometry | Unique, non-empty cube names | PASS | 40 names |
| 18 | Geometry | Valid finite coordinates; from < to on all three axes | PASS | all cubes positive-volume |
| 19 | Geometry | Valid origin/rotation vectors and non-negative finite inflate | PASS | origin [0,0,0] except rotated collars; rotation 0 on cubes; inflate >= 0 |
| 20 | Geometry | All cubes visible and exported | PASS | 40 visible/exported |
| 21 | Geometry | Every cube has all six faces (north, south, east, west, up, down) | PASS | 40 cubes x 6 sides = 240 faces |
| 22 | Geometry | Every face references a valid texture index (0 = embedded atlas) | PASS | 240 faces -> texture 0 |
| 23 | Texture | All UVs are pixel-rectangle [u1,v1,u2,v2] within the texture and non-degenerate | PASS | 240 UV rects within 256x256 |
| 24 | Geometry | No per-vertex UV objects; face fields limited to uv/texture/rotation | PASS | rect UVs only |
| 25 | Rig | groups[] has the six required group names, no duplicates, unique valid UUIDs | PASS | 6 groups: body, head, arm_right, arm_left, leg_right, leg_left |
| 26 | Rig | Only the six canonical groups are used (no unrecognised/misleading group names, no extra static groups) | PASS | exactly 6 |
| 27 | Rig | Outliner lists each group once, matching groups[] by UUID, name and origin | PASS | 6 groups in outliner |
| 28 | Rig | Every cube is referenced in the outliner exactly once; no dangling or duplicate references | PASS | 40 cubes, 40 outliner refs |
| 29 | Rig | groups[].children matches outliner membership for every group | PASS | consistent |
| 30 | Rig | Each cube belongs to exactly one group (clothing/gear follows one body part) | PASS | 40/40 cubes assigned |
| 31 | Rig | head pivot = neck (0, torso_top, 0) | PASS | origin [0.0, 24.0, 0.0], expected [0.0, 24.0, 0.0] |
| 32 | Rig | arm_right pivot = right shoulder (+shoulder_x, torso_top-0.7, 0) | PASS | origin [6.3, 23.3, 0.0], expected [6.3, 23.3, 0.0] |
| 33 | Rig | arm_left pivot = left shoulder (-shoulder_x, torso_top-0.7, 0) | PASS | origin [-6.3, 23.3, 0.0], expected [-6.3, 23.3, 0.0] |
| 34 | Rig | leg_right pivot = right hip (+leg_x, hip_y, 0) | PASS | origin [2.06, 12.0, 0.0], expected [2.06, 12.0, 0.0] |
| 35 | Rig | leg_left pivot = left hip (-leg_x, hip_y, 0) | PASS | origin [-2.06, 12.0, 0.0], expected [-2.06, 12.0, 0.0] |
| 36 | Rig | body pivot = torso/hip pivot (0, hip_y, 0) | PASS | origin [0.0, 12.0, 0.0], expected [0.0, 12.0, 0.0] |
| 37 | Rig | Hair, headwear, masks and other head gear follow the head group | PASS | head group: 12 cubes (8 hair cubes) |
| 38 | Rig | Sleeves, cuffs, gloves and hands follow their arm group (right = _r, left = _l) | PASS | arm_right 4 cubes, arm_left 4 cubes |
| 39 | Rig | Trousers, boots, bare legs and fins follow their leg group (right = _r, left = _l) | PASS | leg_right 5 cubes, leg_left 5 cubes |
| 40 | Rig | Jackets, shirts, belts, skirts, packs and torso gear follow the body group | PASS | body group: 10 cubes |
| 41 | Rig | Required content: head+hair, upper arm+hand, foot/fin and pelvis+torso cubes exist in their groups | PASS | groups: head=12, arm_right=4, arm_left=4, leg_right=5, leg_left=5, body=10 |
| 42 | Rig | Right arm/leg cubes sit on +X (character right); left arm/leg cubes sit on -X | PASS | +X = character right, -X = character left |
| 43 | Loader mirror | core.load_model (mirror of Model.java) parses the file | PASS | 240 quads, 1 embedded texture(s) |
| 44 | Loader mirror | Zero unsupported/skipped elements | PASS | skipped=0 |
| 45 | Loader mirror | Every cube face produced a render quad | PASS | 240/240 quads |
| 46 | Loader mirror | All five poseable roles detected (head, arm_right, arm_left, leg_right, leg_left) | PASS | arm_left, arm_right, head, leg_left, leg_right |

### Visual and in-game validation

- Offline previews generated: `previews/motel_clerk_turnaround.png` (front, three-quarter, side, back) and `previews/motel_clerk_posed.png` (T-pose + demo stride pose). Reviewed during generation for silhouette, face, hair, clothing layers, orientation and obvious clipping.
- In-game: **PASSED** - loaded through the Character Lab showcase and posed via `/spchar pose`; see `../IN_GAME_VALIDATION.md` (evidence: 0018_row6_idle.png, 0019_row6_tpose.png).

## Variant `hotel_clerk` - hotel_clerk.bbmodel

**Result: PASS** (46/46 checks)

### File and texture facts

| Property | Value |
| --- | --- |
| Model file | `hotel_clerk.bbmodel` (47,621 bytes) |
| Editable atlas | `textures/chr-025_hotel_clerk.png` (10,623 bytes) |
| Embedded PNG | data URI, 10,623 bytes, 256x256 px, fully opaque |
| PNG SHA-256 (embedded = editable) | `25b31faa7f28209940bcbff2accda40fb435701315f31e60febcb7434f7999a6` |
| Resolution / UV size | 256 x 256 |
| Texture entries | 1 (all faces use index 0) |
| Cubes / cube faces | 40 cubes, 240 faces |
| UUIDs | 40 unique element UUIDs + 6 unique group UUIDs, no overlap |
| Bounds (model px) | X -7.37..7.37, Y 0.00..32.27, Z -4.24..5.74 |
| Size | 14.74 W x 9.98 D x 32.27 H px (2.02 blocks tall); head_top 31.55 px |
| Atlas usage | top 44 px used of 256 px; UV area sum 4,279 px^2 |
| Loader mirror | 240 quads, skipped 0, textures 1, roles: arm_left, arm_right, head, leg_left, leg_right |

### Groups and pivots

| Group | Cubes | Actual origin | Expected pivot | Pivot check |
| --- | --- | --- | --- | --- |
| `head` | 12 | [0.0, 23.8, 0.0] | [0.0, 23.8, 0.0] | PASS |
| `arm_right` | 4 | [5.76, 23.1, 0.0] | [5.76, 23.1, 0.0] | PASS |
| `arm_left` | 4 | [-5.76, 23.1, 0.0] | [-5.76, 23.1, 0.0] | PASS |
| `leg_right` | 5 | [1.84, 12.3, 0.0] | [1.84, 12.3, 0.0] | PASS |
| `leg_left` | 5 | [-1.84, 12.3, 0.0] | [-1.84, 12.3, 0.0] | PASS |
| `body` | 10 | [0.0, 12.3, 0.0] | [0.0, 12.3, 0.0] | PASS |

### Automated checks

| # | Area | Check | Result | Detail |
| --- | --- | --- | --- | --- |
| 1 | JSON | Valid strict JSON (no comments, trailing commas or non-finite numbers) | PASS | 47621 chars |
| 2 | JSON | Required root properties present | PASS | meta, name, resolution, textures, elements, groups, outliner |
| 3 | JSON | meta = {format_version: 5.0, model_format: free, box_uv: true} | PASS | {"box_uv": true, "format_version": "5.0", "model_format": "free"} |
| 4 | JSON | Non-empty model name | PASS | Hotel Clerk (Front Desk) |
| 5 | JSON | Variant / asset naming matches [a-z0-9_]+ and slot rules | PASS | CHR-025/hotel_clerk.bbmodel |
| 6 | JSON | Resolution is a positive square Blockbench texture size (256x256 used for detail) | PASS | 256 x 256 |
| 7 | Texture | At least one embedded texture entry | PASS | 1 texture(s) |
| 8 | Texture | All texture entries are embedded PNG data URIs (no external paths) | PASS | 1 embedded URI(s) |
| 9 | Texture | Base64 decodes and every embedded payload is a real PNG | PASS | 256x256 PNG |
| 10 | Texture | PNG pixel size matches resolution and uv_width/uv_height | PASS | PNG 256x256, resolution 256x256, uv (256.0, 256.0) |
| 11 | Texture | Embedded atlas is fully opaque (entityCutout-safe, no transparent holes) | PASS | alpha range 255-255 |
| 12 | Texture | Editable PNG source exists and is byte-identical to the embedded texture | PASS | chr-025_hotel_clerk.png (10623 bytes) |
| 13 | Geometry | At least one element | PASS | 40 element(s) |
| 14 | Geometry | Cube elements only (no mesh, no per-vertex geometry, no external references) | PASS | 40/40 cubes |
| 15 | Geometry | Element fields restricted to supported cube properties (type/from/to/uuid/faces/origin/rotation/inflate + Blockbench flags) | PASS | no unsupported fields |
| 16 | Geometry | Every element has a unique, valid UUID | PASS | 40 unique of 40 |
| 17 | Geometry | Unique, non-empty cube names | PASS | 40 names |
| 18 | Geometry | Valid finite coordinates; from < to on all three axes | PASS | all cubes positive-volume |
| 19 | Geometry | Valid origin/rotation vectors and non-negative finite inflate | PASS | origin [0,0,0] except rotated collars; rotation 0 on cubes; inflate >= 0 |
| 20 | Geometry | All cubes visible and exported | PASS | 40 visible/exported |
| 21 | Geometry | Every cube has all six faces (north, south, east, west, up, down) | PASS | 40 cubes x 6 sides = 240 faces |
| 22 | Geometry | Every face references a valid texture index (0 = embedded atlas) | PASS | 240 faces -> texture 0 |
| 23 | Texture | All UVs are pixel-rectangle [u1,v1,u2,v2] within the texture and non-degenerate | PASS | 240 UV rects within 256x256 |
| 24 | Geometry | No per-vertex UV objects; face fields limited to uv/texture/rotation | PASS | rect UVs only |
| 25 | Rig | groups[] has the six required group names, no duplicates, unique valid UUIDs | PASS | 6 groups: body, head, arm_right, arm_left, leg_right, leg_left |
| 26 | Rig | Only the six canonical groups are used (no unrecognised/misleading group names, no extra static groups) | PASS | exactly 6 |
| 27 | Rig | Outliner lists each group once, matching groups[] by UUID, name and origin | PASS | 6 groups in outliner |
| 28 | Rig | Every cube is referenced in the outliner exactly once; no dangling or duplicate references | PASS | 40 cubes, 40 outliner refs |
| 29 | Rig | groups[].children matches outliner membership for every group | PASS | consistent |
| 30 | Rig | Each cube belongs to exactly one group (clothing/gear follows one body part) | PASS | 40/40 cubes assigned |
| 31 | Rig | head pivot = neck (0, torso_top, 0) | PASS | origin [0.0, 23.8, 0.0], expected [0.0, 23.8, 0.0] |
| 32 | Rig | arm_right pivot = right shoulder (+shoulder_x, torso_top-0.7, 0) | PASS | origin [5.76, 23.1, 0.0], expected [5.76, 23.1, 0.0] |
| 33 | Rig | arm_left pivot = left shoulder (-shoulder_x, torso_top-0.7, 0) | PASS | origin [-5.76, 23.1, 0.0], expected [-5.76, 23.1, 0.0] |
| 34 | Rig | leg_right pivot = right hip (+leg_x, hip_y, 0) | PASS | origin [1.84, 12.3, 0.0], expected [1.84, 12.3, 0.0] |
| 35 | Rig | leg_left pivot = left hip (-leg_x, hip_y, 0) | PASS | origin [-1.84, 12.3, 0.0], expected [-1.84, 12.3, 0.0] |
| 36 | Rig | body pivot = torso/hip pivot (0, hip_y, 0) | PASS | origin [0.0, 12.3, 0.0], expected [0.0, 12.3, 0.0] |
| 37 | Rig | Hair, headwear, masks and other head gear follow the head group | PASS | head group: 12 cubes (8 hair cubes) |
| 38 | Rig | Sleeves, cuffs, gloves and hands follow their arm group (right = _r, left = _l) | PASS | arm_right 4 cubes, arm_left 4 cubes |
| 39 | Rig | Trousers, boots, bare legs and fins follow their leg group (right = _r, left = _l) | PASS | leg_right 5 cubes, leg_left 5 cubes |
| 40 | Rig | Jackets, shirts, belts, skirts, packs and torso gear follow the body group | PASS | body group: 10 cubes |
| 41 | Rig | Required content: head+hair, upper arm+hand, foot/fin and pelvis+torso cubes exist in their groups | PASS | groups: head=12, arm_right=4, arm_left=4, leg_right=5, leg_left=5, body=10 |
| 42 | Rig | Right arm/leg cubes sit on +X (character right); left arm/leg cubes sit on -X | PASS | +X = character right, -X = character left |
| 43 | Loader mirror | core.load_model (mirror of Model.java) parses the file | PASS | 240 quads, 1 embedded texture(s) |
| 44 | Loader mirror | Zero unsupported/skipped elements | PASS | skipped=0 |
| 45 | Loader mirror | Every cube face produced a render quad | PASS | 240/240 quads |
| 46 | Loader mirror | All five poseable roles detected (head, arm_right, arm_left, leg_right, leg_left) | PASS | arm_left, arm_right, head, leg_left, leg_right |

### Visual and in-game validation

- Offline previews generated: `previews/hotel_clerk_turnaround.png` (front, three-quarter, side, back) and `previews/hotel_clerk_posed.png` (T-pose + demo stride pose). Reviewed during generation for silhouette, face, hair, clothing layers, orientation and obvious clipping.
- In-game: **PASSED** - loaded through the Character Lab showcase and posed via `/spchar pose`; see `../IN_GAME_VALIDATION.md` (evidence: 0018_row6_idle.png, 0019_row6_tpose.png).

## Not performed / limitations of this report

- **Blockbench desktop was not run.** No model in this folder is claimed to have passed Blockbench validation. The files follow the Blockbench 5.0 `free` JSON layout (meta, resolution, textures, elements, groups, outliner) and should open in Blockbench desktop, but that remains to be confirmed manually.
- Visual review is an agent self-review of offline renders and in-game screenshots, not a human art-director sign-off. Actor likeness and frame-exact costume details are not verified.
- The validator cannot execute Blockbench's own importer, so Blockbench-specific quirks (beyond the documented format) are not exercised here.
- Z-fighting / clipping is checked by visual inspection of neutral, posed and in-game views only; no automated triangle-level clipping test exists for cubes.
