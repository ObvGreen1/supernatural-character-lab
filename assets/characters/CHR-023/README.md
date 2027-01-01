# CHR-023 - Neighbours and Residents (4 variants)

**Current status:** Awaiting review &nbsp;|&nbsp; **Priority:** S1 &nbsp;|&nbsp; **Role:** Background civilians &nbsp;|&nbsp; **Research:** Researched - generic civilian collection

**Variants:** `male_01.bbmodel`, `female_01.bbmodel`, `male_02.bbmodel`, `female_02.bbmodel`

Part of the 25-asset Supernatural character collection (31 variants total). Cube-only Blockbench 5.0 (`free`, `box_uv: true`) models with real embedded 256x256 PNG atlases, built for the fixed `supernatural-character-lab` loader (Minecraft Java 26.3 / Fabric).

## Design summary

### `male_01` - Civilian Man (Mustache)

![CHR-023 male_01 turnaround](previews/male_01_turnaround.png)

![CHR-023 male_01 posed preview](previews/male_01_posed.png)

- **Hairstyle / head:** short brown-grey hair, side combed
- **Outfit:** beige-brown zip-up casual jacket over a green tee, khaki trousers, brown shoes, brown mustache
- **Skin tone:** `#d5a583`
- **Geometry:** 39 cube elements; exactly six pose groups (`head`, `arm_right`, `arm_left`, `leg_right`, `leg_left`, `body`); shared rig convention across the collection.

### `female_01` - Civilian Woman (Auburn Bob)

![CHR-023 female_01 turnaround](previews/female_01_turnaround.png)

![CHR-023 female_01 posed preview](previews/female_01_posed.png)

- **Hairstyle / head:** auburn bob, softly curled under at the jaw
- **Outfit:** cream knit cardigan worn open over a rose-pink blouse, navy trousers, dark flats
- **Skin tone:** `#e0b092`
- **Geometry:** 37 cube elements; exactly six pose groups (`head`, `arm_right`, `arm_left`, `leg_right`, `leg_left`, `body`); shared rig convention across the collection.

### `male_02` - Civilian Young Man (Hoodie)

![CHR-023 male_02 turnaround](previews/male_02_turnaround.png)

![CHR-023 male_02 posed preview](previews/male_02_posed.png)

- **Hairstyle / head:** short black hair styled up in soft spikes
- **Outfit:** blue zip hoodie worn open over a white tee, dark jeans, grey/white sneakers
- **Skin tone:** `#dcab88`
- **Geometry:** 42 cube elements; exactly six pose groups (`head`, `arm_right`, `arm_left`, `leg_right`, `leg_left`, `body`); shared rig convention across the collection.

### `female_02` - Civilian Young Woman (Denim Jacket)

![CHR-023 female_02 turnaround](previews/female_02_turnaround.png)

![CHR-023 female_02 posed preview](previews/female_02_posed.png)

- **Hairstyle / head:** blonde hair pulled back into a high ponytail
- **Outfit:** denim jacket worn open over a lavender top, dark jeans, brown ankle boots
- **Skin tone:** `#e2b697`
- **Geometry:** 48 cube elements; exactly six pose groups (`head`, `arm_right`, `arm_left`, `leg_right`, `leg_left`, `body`); shared rig convention across the collection.

## Files in this folder

| File | Purpose |
| --- | --- |
| `male_01.bbmodel` | Loadable model; embedded 256x256 PNG atlas (`data:image/png;base64,...`) |
| `textures/chr-023_male_01.png` | Editable PNG atlas, byte-identical to the embedded texture |
| `previews/male_01_turnaround.png` | Front / three-quarter / side / back neutral preview |
| `previews/male_01_posed.png` | T-pose (in-game pose) and offline demo stride pose |
| `female_01.bbmodel` | Loadable model; embedded 256x256 PNG atlas (`data:image/png;base64,...`) |
| `textures/chr-023_female_01.png` | Editable PNG atlas, byte-identical to the embedded texture |
| `previews/female_01_turnaround.png` | Front / three-quarter / side / back neutral preview |
| `previews/female_01_posed.png` | T-pose (in-game pose) and offline demo stride pose |
| `male_02.bbmodel` | Loadable model; embedded 256x256 PNG atlas (`data:image/png;base64,...`) |
| `textures/chr-023_male_02.png` | Editable PNG atlas, byte-identical to the embedded texture |
| `previews/male_02_turnaround.png` | Front / three-quarter / side / back neutral preview |
| `previews/male_02_posed.png` | T-pose (in-game pose) and offline demo stride pose |
| `female_02.bbmodel` | Loadable model; embedded 256x256 PNG atlas (`data:image/png;base64,...`) |
| `textures/chr-023_female_02.png` | Editable PNG atlas, byte-identical to the embedded texture |
| `previews/female_02_turnaround.png` | Front / three-quarter / side / back neutral preview |
| `previews/female_02_posed.png` | T-pose (in-game pose) and offline demo stride pose |
| `README.md` | This file |
| `REFERENCES.md` | Reference basis, verified elements, uncertainties, licensing notes |
| `VALIDATION.md` | Full automated check results and validation limitations |

## Quality and validation summary

| Variant | Cubes | Quads (loader) | Height | Atlas | JSON/geometry/rig checks | In-game |
| --- | --- | --- | --- | --- | --- | --- |
| `male_01` | 39 | 234 | 32.57 px (2.04 blocks) | 256x256 embedded PNG, editable copy | PASS - 46/46 | Passed - loaded + posed; evidence: 0015_row5_idle.png, 0016_row5_tpose_a.png |
| `female_01` | 37 | 222 | 32.40 px (2.02 blocks) | 256x256 embedded PNG, editable copy | PASS - 46/46 | Passed - loaded + posed; evidence: 0015_row5_idle.png, 0016_row5_tpose_a.png |
| `male_02` | 42 | 252 | 33.00 px (2.06 blocks) | 256x256 embedded PNG, editable copy | PASS - 46/46 | Passed - loaded + posed; evidence: 0015_row5_idle.png, 0016_row5_tpose_a.png |
| `female_02` | 48 | 288 | 32.27 px (2.02 blocks) | 256x256 embedded PNG, editable copy | PASS - 46/46 | Passed - loaded + posed; evidence: 0015_row5_idle.png, 0017_row5_tpose_b.png |

## Read next

- [REFERENCES.md](REFERENCES.md) - reference sources, what is verified, what is interpretive or provisional.
- [VALIDATION.md](VALIDATION.md) - every automated check, pivots, texture hashes, and what was **not** run.
- Collection documents at the models root: `../ASSET_INVENTORY.md`, `../STATUS_TRACKER.md`, `../VALIDATION_SUMMARY.md`, `../IN_GAME_VALIDATION.md`, `../UNRESOLVED_ISSUES.md`.

## Important validation note

Blockbench desktop is not installed in the build environment and was **not** run on these files. Validation covers strict JSON, Blockbench 5.0 root/schema rules, geometry, embedded PNG integrity, UV bounds, rig groups/pivots, the loader mirror (`Model.java` subset), offline rendered previews and the in-game showcase run recorded in `../IN_GAME_VALIDATION.md`. Open the model in Blockbench desktop for final editor validation before marking it Approved.

## Licensing

Supernatural and its characters are the property of Warner Bros. Television and the respective rights holders. This is an unofficial fan project. Reference pages were consulted for internal development only; no third-party images, episode frames, textures or downloaded models are bundled or redistributed. All cube geometry and texture atlases in this folder are original procedural work created for this project.
