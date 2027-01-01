# CHR-019 - Constance's Two Ghost Children

**Current status:** Awaiting review &nbsp;|&nbsp; **Priority:** E &nbsp;|&nbsp; **Role:** Supernatural child characters &nbsp;|&nbsp; **Research:** Researched - garments interpretive

**Variants:** `child_a.bbmodel`, `child_b.bbmodel`

Part of the 25-asset Supernatural character collection (31 variants total). Cube-only Blockbench 5.0 (`free`, `box_uv: true`) models with real embedded 256x256 PNG atlases, built for the fixed `supernatural-character-lab` loader (Minecraft Java 26.3 / Fabric).

## Design summary

### `child_a` - Ghost Child (Boy, 1981)

![CHR-019 child_a turnaround](previews/child_a_turnaround.png)

![CHR-019 child_a posed preview](previews/child_a_posed.png)

- **Hairstyle / head:** short dark 1981-style boy's hair, side parted
- **Outfit:** pale button-front knee-length nightshirt (striped weave, chest pocket, small buttons) over dark trousers, barefoot; pale ghost skin
- **Skin tone:** `#cfd8db`
- **Geometry:** 36 cube elements; exactly six pose groups (`head`, `arm_right`, `arm_left`, `leg_right`, `leg_left`, `body`); shared rig convention across the collection.

### `child_b` - Ghost Child (Girl, 1981)

![CHR-019 child_b turnaround](previews/child_b_turnaround.png)

![CHR-019 child_b posed preview](previews/child_b_posed.png)

- **Hairstyle / head:** very long dark hair, centre-parted, tied at the sides with pale pink ribbons
- **Outfit:** pale-blue and white high-neck lace nightgown with ruffle collar, empire ribbon sash and floor-length gathered skirt, barefoot; pale ghost skin
- **Skin tone:** `#cfd8dc`
- **Geometry:** 42 cube elements; exactly six pose groups (`head`, `arm_right`, `arm_left`, `leg_right`, `leg_left`, `body`); shared rig convention across the collection.

## Files in this folder

| File | Purpose |
| --- | --- |
| `child_a.bbmodel` | Loadable model; embedded 256x256 PNG atlas (`data:image/png;base64,...`) |
| `textures/chr-019_child_a.png` | Editable PNG atlas, byte-identical to the embedded texture |
| `previews/child_a_turnaround.png` | Front / three-quarter / side / back neutral preview |
| `previews/child_a_posed.png` | T-pose (in-game pose) and offline demo stride pose |
| `child_b.bbmodel` | Loadable model; embedded 256x256 PNG atlas (`data:image/png;base64,...`) |
| `textures/chr-019_child_b.png` | Editable PNG atlas, byte-identical to the embedded texture |
| `previews/child_b_turnaround.png` | Front / three-quarter / side / back neutral preview |
| `previews/child_b_posed.png` | T-pose (in-game pose) and offline demo stride pose |
| `README.md` | This file |
| `REFERENCES.md` | Reference basis, verified elements, uncertainties, licensing notes |
| `VALIDATION.md` | Full automated check results and validation limitations |

## Quality and validation summary

| Variant | Cubes | Quads (loader) | Height | Atlas | JSON/geometry/rig checks | In-game |
| --- | --- | --- | --- | --- | --- | --- |
| `child_a` | 36 | 216 | 23.22 px (1.45 blocks) | 256x256 embedded PNG, editable copy | PASS - 46/46 | Passed - loaded + posed; evidence: 0012_row4_idle.png, 0013_row4_tpose_a.png |
| `child_b` | 42 | 252 | 22.43 px (1.40 blocks) | 256x256 embedded PNG, editable copy | PASS - 46/46 | Passed - loaded + posed; evidence: 0012_row4_idle.png, 0013_row4_tpose_a.png |

## Read next

- [REFERENCES.md](REFERENCES.md) - reference sources, what is verified, what is interpretive or provisional.
- [VALIDATION.md](VALIDATION.md) - every automated check, pivots, texture hashes, and what was **not** run.
- Collection documents at the models root: `../ASSET_INVENTORY.md`, `../STATUS_TRACKER.md`, `../VALIDATION_SUMMARY.md`, `../IN_GAME_VALIDATION.md`, `../UNRESOLVED_ISSUES.md`.

## Important validation note

Blockbench desktop is not installed in the build environment and was **not** run on these files. Validation covers strict JSON, Blockbench 5.0 root/schema rules, geometry, embedded PNG integrity, UV bounds, rig groups/pivots, the loader mirror (`Model.java` subset), offline rendered previews and the in-game showcase run recorded in `../IN_GAME_VALIDATION.md`. Open the model in Blockbench desktop for final editor validation before marking it Approved.

## Licensing

Supernatural and its characters are the property of Warner Bros. Television and the respective rights holders. This is an unofficial fan project. Reference pages were consulted for internal development only; no third-party images, episode frames, textures or downloaded models are bundled or redistributed. All cube geometry and texture atlases in this folder are original procedural work created for this project.
