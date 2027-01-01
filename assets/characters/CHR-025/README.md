# CHR-025 - Motel and Hotel Clerks (2 variants)

**Current status:** Awaiting review &nbsp;|&nbsp; **Priority:** E &nbsp;|&nbsp; **Role:** Background NPCs &nbsp;|&nbsp; **Research:** Researched - hotel clerk designed to brief

**Variants:** `motel_clerk.bbmodel`, `hotel_clerk.bbmodel`

Part of the 25-asset Supernatural character collection (31 variants total). Cube-only Blockbench 5.0 (`free`, `box_uv: true`) models with real embedded 256x256 PNG atlases, built for the fixed `supernatural-character-lab` loader (Minecraft Java 26.3 / Fabric).

## Design summary

### `motel_clerk` - Motel Clerk (Tired Man)

![CHR-025 motel_clerk turnaround](previews/motel_clerk_turnaround.png)

![CHR-025 motel_clerk posed preview](previews/motel_clerk_posed.png)

- **Hairstyle / head:** short brown-grey hair, tired side part
- **Outfit:** olive-brown open knit cardigan over a pale-yellow shirt, dark trousers, brown shoes, grey-brown mustache (tired night-shift motel clerk)
- **Skin tone:** `#d2a380`
- **Geometry:** 40 cube elements; exactly six pose groups (`head`, `arm_right`, `arm_left`, `leg_right`, `leg_left`, `body`); shared rig convention across the collection.

### `hotel_clerk` - Hotel Clerk (Front Desk)

![CHR-025 hotel_clerk turnaround](previews/hotel_clerk_turnaround.png)

![CHR-025 hotel_clerk posed preview](previews/hotel_clerk_posed.png)

- **Hairstyle / head:** dark brown hair swept back into a neat bun
- **Outfit:** crisp white button-front shirt with a burgundy necktie, black trousers, black dress shoes, engraved name badge (professional hotel front desk)
- **Skin tone:** `#dcae90`
- **Geometry:** 40 cube elements; exactly six pose groups (`head`, `arm_right`, `arm_left`, `leg_right`, `leg_left`, `body`); shared rig convention across the collection.

## Files in this folder

| File | Purpose |
| --- | --- |
| `motel_clerk.bbmodel` | Loadable model; embedded 256x256 PNG atlas (`data:image/png;base64,...`) |
| `textures/chr-025_motel_clerk.png` | Editable PNG atlas, byte-identical to the embedded texture |
| `previews/motel_clerk_turnaround.png` | Front / three-quarter / side / back neutral preview |
| `previews/motel_clerk_posed.png` | T-pose (in-game pose) and offline demo stride pose |
| `hotel_clerk.bbmodel` | Loadable model; embedded 256x256 PNG atlas (`data:image/png;base64,...`) |
| `textures/chr-025_hotel_clerk.png` | Editable PNG atlas, byte-identical to the embedded texture |
| `previews/hotel_clerk_turnaround.png` | Front / three-quarter / side / back neutral preview |
| `previews/hotel_clerk_posed.png` | T-pose (in-game pose) and offline demo stride pose |
| `README.md` | This file |
| `REFERENCES.md` | Reference basis, verified elements, uncertainties, licensing notes |
| `VALIDATION.md` | Full automated check results and validation limitations |

## Quality and validation summary

| Variant | Cubes | Quads (loader) | Height | Atlas | JSON/geometry/rig checks | In-game |
| --- | --- | --- | --- | --- | --- | --- |
| `motel_clerk` | 40 | 240 | 32.51 px (2.03 blocks) | 256x256 embedded PNG, editable copy | PASS - 46/46 | Passed - loaded + posed; evidence: 0018_row6_idle.png, 0019_row6_tpose.png |
| `hotel_clerk` | 40 | 240 | 32.27 px (2.02 blocks) | 256x256 embedded PNG, editable copy | PASS - 46/46 | Passed - loaded + posed; evidence: 0018_row6_idle.png, 0019_row6_tpose.png |

## Read next

- [REFERENCES.md](REFERENCES.md) - reference sources, what is verified, what is interpretive or provisional.
- [VALIDATION.md](VALIDATION.md) - every automated check, pivots, texture hashes, and what was **not** run.
- Collection documents at the models root: `../ASSET_INVENTORY.md`, `../STATUS_TRACKER.md`, `../VALIDATION_SUMMARY.md`, `../IN_GAME_VALIDATION.md`, `../UNRESOLVED_ISSUES.md`.

## Important validation note

Blockbench desktop is not installed in the build environment and was **not** run on these files. Validation covers strict JSON, Blockbench 5.0 root/schema rules, geometry, embedded PNG integrity, UV bounds, rig groups/pivots, the loader mirror (`Model.java` subset), offline rendered previews and the in-game showcase run recorded in `../IN_GAME_VALIDATION.md`. Open the model in Blockbench desktop for final editor validation before marking it Approved.

## Licensing

Supernatural and its characters are the property of Warner Bros. Television and the respective rights holders. This is an unofficial fan project. Reference pages were consulted for internal development only; no third-party images, episode frames, textures or downloaded models are bundled or redistributed. All cube geometry and texture atlases in this folder are original procedural work created for this project.
