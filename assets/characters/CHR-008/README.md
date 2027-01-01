# CHR-008 - Constance Welch (Human, 1981)

> **PROVISIONAL ELEMENTS:** this asset contains clearly labelled provisional design choices where Pilot references could not verify the details. See [REFERENCES.md](REFERENCES.md).

**Current status:** Awaiting review &nbsp;|&nbsp; **Priority:** E &nbsp;|&nbsp; **Role:** NPC / flashback character &nbsp;|&nbsp; **Research:** Researched - provisional outfit

**Variants:** `default.bbmodel`

Part of the 25-asset Supernatural character collection (31 variants total). Cube-only Blockbench 5.0 (`free`, `box_uv: true`) models with real embedded 256x256 PNG atlases, built for the fixed `supernatural-character-lab` loader (Minecraft Java 26.3 / Fabric).

## Design summary

### `default` - Constance Welch (Human, 1981)

![CHR-008 default turnaround](previews/default_turnaround.png)

![CHR-008 default posed preview](previews/default_posed.png)

- **Hairstyle / head:** long black hair, softly feathered 1981 blow-dry
- **Outfit:** PROVISIONAL 1981 civilian: cream button-front blouse with pointed collar tucked into high-waisted rust-brown trousers, tan low-heeled shoes
- **Skin tone:** `#c69a76`
- **Geometry:** 45 cube elements; exactly six pose groups (`head`, `arm_right`, `arm_left`, `leg_right`, `leg_left`, `body`); shared rig convention across the collection.

## Files in this folder

| File | Purpose |
| --- | --- |
| `default.bbmodel` | Loadable model; embedded 256x256 PNG atlas (`data:image/png;base64,...`) |
| `textures/chr-008_default.png` | Editable PNG atlas, byte-identical to the embedded texture |
| `previews/default_turnaround.png` | Front / three-quarter / side / back neutral preview |
| `previews/default_posed.png` | T-pose (in-game pose) and offline demo stride pose |
| `README.md` | This file |
| `REFERENCES.md` | Reference basis, verified elements, uncertainties, licensing notes |
| `VALIDATION.md` | Full automated check results and validation limitations |

## Quality and validation summary

| Variant | Cubes | Quads (loader) | Height | Atlas | JSON/geometry/rig checks | In-game |
| --- | --- | --- | --- | --- | --- | --- |
| `default` | 45 | 270 | 32.67 px (2.04 blocks) | 256x256 embedded PNG, editable copy | PASS - 46/46 | Passed - loaded + posed; evidence: 0006_row2_idle.png, 0007_row2_tpose_a.png |

## Read next

- [REFERENCES.md](REFERENCES.md) - reference sources, what is verified, what is interpretive or provisional.
- [VALIDATION.md](VALIDATION.md) - every automated check, pivots, texture hashes, and what was **not** run.
- Collection documents at the models root: `../ASSET_INVENTORY.md`, `../STATUS_TRACKER.md`, `../VALIDATION_SUMMARY.md`, `../IN_GAME_VALIDATION.md`, `../UNRESOLVED_ISSUES.md`.

## Important validation note

Blockbench desktop is not installed in the build environment and was **not** run on these files. Validation covers strict JSON, Blockbench 5.0 root/schema rules, geometry, embedded PNG integrity, UV bounds, rig groups/pivots, the loader mirror (`Model.java` subset), offline rendered previews and the in-game showcase run recorded in `../IN_GAME_VALIDATION.md`. Open the model in Blockbench desktop for final editor validation before marking it Approved.

## Licensing

Supernatural and its characters are the property of Warner Bros. Television and the respective rights holders. This is an unofficial fan project. Reference pages were consulted for internal development only; no third-party images, episode frames, textures or downloaded models are bundled or redistributed. All cube geometry and texture atlases in this folder are original procedural work created for this project.
