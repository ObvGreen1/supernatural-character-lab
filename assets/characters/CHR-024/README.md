# CHR-024 - Wetsuit Divers (2 variants)

**Current status:** Awaiting review &nbsp;|&nbsp; **Priority:** E &nbsp;|&nbsp; **Role:** Background characters &nbsp;|&nbsp; **Research:** Researched - gear details interpretive

**Variants:** `diver_a.bbmodel`, `diver_b.bbmodel`

Part of the 25-asset Supernatural character collection (31 variants total). Cube-only Blockbench 5.0 (`free`, `box_uv: true`) models with real embedded 256x256 PNG atlases, built for the fixed `supernatural-character-lab` loader (Minecraft Java 26.3 / Fabric).

## Design summary

### `diver_a` - Diver A (Wetsuit, Blue Fins)

![CHR-024 diver_a turnaround](previews/diver_a_turnaround.png)

![CHR-024 diver_a posed preview](previews/diver_a_posed.png)

- **Hairstyle / head:** short dark hair under the mask strap
- **Outfit:** diving wetsuit (#1c2025) with #e8862a stripe, hooded dive mask with tinted lens and strap, snorkel, mouthpiece, gloves, #2f6f9e fins, scuba tank on the back with valve and hose, weight belt
- **Skin tone:** `#d0a07d`
- **Geometry:** 66 cube elements; exactly six pose groups (`head`, `arm_right`, `arm_left`, `leg_right`, `leg_left`, `body`); shared rig convention across the collection.

### `diver_b` - Diver B (Wetsuit, Red Fins)

![CHR-024 diver_b turnaround](previews/diver_b_turnaround.png)

![CHR-024 diver_b posed preview](previews/diver_b_posed.png)

- **Hairstyle / head:** short cropped blond hair under the mask strap
- **Outfit:** diving wetsuit (#1a1e23) with #2fa3b8 stripe, hooded dive mask with tinted lens and strap, snorkel, mouthpiece, gloves, #b8322a fins, scuba tank on the back with valve and hose, weight belt
- **Skin tone:** `#d8aa86`
- **Geometry:** 60 cube elements; exactly six pose groups (`head`, `arm_right`, `arm_left`, `leg_right`, `leg_left`, `body`); shared rig convention across the collection.

## Files in this folder

| File | Purpose |
| --- | --- |
| `diver_a.bbmodel` | Loadable model; embedded 256x256 PNG atlas (`data:image/png;base64,...`) |
| `textures/chr-024_diver_a.png` | Editable PNG atlas, byte-identical to the embedded texture |
| `previews/diver_a_turnaround.png` | Front / three-quarter / side / back neutral preview |
| `previews/diver_a_posed.png` | T-pose (in-game pose) and offline demo stride pose |
| `diver_b.bbmodel` | Loadable model; embedded 256x256 PNG atlas (`data:image/png;base64,...`) |
| `textures/chr-024_diver_b.png` | Editable PNG atlas, byte-identical to the embedded texture |
| `previews/diver_b_turnaround.png` | Front / three-quarter / side / back neutral preview |
| `previews/diver_b_posed.png` | T-pose (in-game pose) and offline demo stride pose |
| `README.md` | This file |
| `REFERENCES.md` | Reference basis, verified elements, uncertainties, licensing notes |
| `VALIDATION.md` | Full automated check results and validation limitations |

## Quality and validation summary

| Variant | Cubes | Quads (loader) | Height | Atlas | JSON/geometry/rig checks | In-game |
| --- | --- | --- | --- | --- | --- | --- |
| `diver_a` | 66 | 396 | 34.35 px (2.15 blocks) | 256x256 embedded PNG, editable copy | PASS - 46/46 | Passed - loaded + posed; evidence: 0015_row5_idle.png, 0017_row5_tpose_b.png |
| `diver_b` | 60 | 360 | 33.70 px (2.11 blocks) | 256x256 embedded PNG, editable copy | PASS - 46/46 | Passed - loaded + posed; evidence: 0015_row5_idle.png, 0017_row5_tpose_b.png |

## Read next

- [REFERENCES.md](REFERENCES.md) - reference sources, what is verified, what is interpretive or provisional.
- [VALIDATION.md](VALIDATION.md) - every automated check, pivots, texture hashes, and what was **not** run.
- Collection documents at the models root: `../ASSET_INVENTORY.md`, `../STATUS_TRACKER.md`, `../VALIDATION_SUMMARY.md`, `../IN_GAME_VALIDATION.md`, `../UNRESOLVED_ISSUES.md`.

## Important validation note

Blockbench desktop is not installed in the build environment and was **not** run on these files. Validation covers strict JSON, Blockbench 5.0 root/schema rules, geometry, embedded PNG integrity, UV bounds, rig groups/pivots, the loader mirror (`Model.java` subset), offline rendered previews and the in-game showcase run recorded in `../IN_GAME_VALIDATION.md`. Open the model in Blockbench desktop for final editor validation before marking it Approved.

## Licensing

Supernatural and its characters are the property of Warner Bros. Television and the respective rights holders. This is an unofficial fan project. Reference pages were consulted for internal development only; no third-party images, episode frames, textures or downloaded models are bundled or redistributed. All cube geometry and texture atlases in this folder are original procedural work created for this project.
