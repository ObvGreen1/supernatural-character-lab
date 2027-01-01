# Validation Summary - Supernatural Character Collection

**Generated:** 2026-12-30  
**Scope:** 25 assets, 31 variants  
**Offline automated validation:** **PASS** - 1426/1426 checks across 31 models  
**In-game validation:** **PASSED** - all 31 variants loaded through the Character Lab and responded to `/spchar pose` (see `IN_GAME_VALIDATION.md`).  
**Blockbench desktop validation:** **NOT RUN** - 0 of 31 variants have been opened in Blockbench desktop. Offline Blockbench 5.0 schema/format checks passed for all 31, but this is not the same as Blockbench validation.

## 1. Automated offline validation (31 variants)

| Area | What was checked | Result |
| --- | --- | --- |
| JSON / root | Strict JSON, required root properties (`meta`, `name`, `resolution`, `textures`, `elements`, `groups`, `outliner`), exact meta block, square resolution, variant naming | PASS - 31/31 |
| Geometry | Cube-only elements, supported fields, unique valid UUIDs, finite positive-volume coordinates, rotation/inflate, all six faces per cube, no per-vertex UVs | PASS - 31/31 |
| Texture | Embedded PNG data URIs only, valid base64, real decodable PNGs, 256x256 opaque atlases, pixels match resolution/UV size, editable PNG byte-identical, all UV rectangles in bounds | PASS - 31/31 |
| Rig | Exactly the six required groups, unique group UUIDs, outliner matches groups, every cube referenced once, each cube in one group, pivots equal neck/shoulder/hip/torso joints | PASS - 31/31 |
| Attachment | Hair/headwear/masks follow `head`; sleeves/cuffs/gloves/hands follow arms; trousers/boots/fins follow legs; jackets/belts/skirts/packs follow `body`; right = +X/_r, left = -X/_l | PASS - 31/31 |
| Loader mirror | `core.load_model` (mirror of `Model.java`): parses, zero skipped elements, all cube faces become quads, all five poseable roles detected | PASS - 31/31 |
| File / editable sources | 31 `.bbmodel` files, 31 editable PNG atlases, byte-identical embedded PNG, deterministic or seeded generation | PASS - 31/31 |

Totals: 1,380 cube elements, 8,280 render quads, 442.7 KiB embedded PNG data. Per-check tables are in each asset's `VALIDATION.md`; the per-variant check count and result are in `ASSET_INVENTORY.md`.

## 2. Blockbench validation summary

| Item | Result |
| --- | --- |
| Models opened and validated in Blockbench desktop | **0 of 31 variants validated - NOT RUN** |
| Reason | Blockbench desktop is not installed in this environment and no supported headless/CLI Blockbench validator was available. |
| Offline Blockbench-format conformance (not a substitute) | PASS - 31/31: `meta` = `{format_version: 5.0, model_format: free, box_uv: true}`; valid root properties; groups with origins; outliner embedding cube UUIDs; embedded base64 PNG textures; cube elements with per-face pixel UVs. |
| Required follow-up | Open each `CHR-XXX/<variant>.bbmodel` in Blockbench desktop, confirm it loads without repair dialogs, groups/pivots are intact, texture is visible, and optionally re-save. Only then record Blockbench validation as passed. |

No claim is made that any file was opened in Blockbench desktop.

## 3. In-game validation summary (Character Lab, Minecraft Java 26.3 / Fabric)

| Item | Result |
| --- | --- |
| Mod used | Existing `supernatural-character-lab` Fabric mod (`build/libs`), loader files `Model.java`, `Slots.java`, `PreviewRenderer.java` untouched |
| Variants loaded in showcase | 31 / 31 |
| Variants posed with `/spchar pose <id> tpose` | 31 / 31 |
| Texture display, orientation, missing faces, obvious clipping | Checked in showcase, overview, per-row idle and per-row T-pose screenshots - no loader errors |
| Details and evidence screenshots | `IN_GAME_VALIDATION.md`, `deliverables/in_game/screenshots/` |

## 4. Visual validation summary

- 31/31 variants have a four-view neutral turnaround and a two-panel posed preview in their `previews/` folder.
- Offline previews were reviewed during generation for silhouette, face detail, hairstyle, clothing layers, palette and obvious clipping.
- In-game screenshots were reviewed for load, texture correctness, orientation, posing and obvious visual defects.
- Human art-direction review and actor-likeness sign-off remain open (all assets are `Awaiting review`).

## 5. Per-asset validation reports

| ID | Asset | Variants | Offline checks | Result | Report |
| --- | --- | --- | --- | --- | --- |
| CHR-001 | Dean Winchester (Adult) | `default` | 46/46 | PASS | `CHR-001/VALIDATION.md` |
| CHR-002 | Sam Winchester (Adult) | `default` | 46/46 | PASS | `CHR-002/VALIDATION.md` |
| CHR-003 | John Winchester | `default` | 46/46 | PASS | `CHR-003/VALIDATION.md` |
| CHR-004 | Mary Winchester | `default` | 46/46 | PASS | `CHR-004/VALIDATION.md` |
| CHR-005 | Dean Winchester (Child, ~4) | `default` | 46/46 | PASS | `CHR-005/VALIDATION.md` |
| CHR-006 | Sam Winchester (Infant) | `default` | 46/46 | PASS | `CHR-006/VALIDATION.md` |
| CHR-007 | Jessica Moore | `default` | 46/46 | PASS | `CHR-007/VALIDATION.md` |
| CHR-008 | Constance Welch (Human, 1981) | `default` | 46/46 | PASS | `CHR-008/VALIDATION.md` |
| CHR-009 | Constance Welch (Woman in White) | `default` | 46/46 | PASS | `CHR-009/VALIDATION.md` |
| CHR-010 | Joseph Welch | `default` | 46/46 | PASS | `CHR-010/VALIDATION.md` |
| CHR-011 | Troy Squire | `default` | 46/46 | PASS | `CHR-011/VALIDATION.md` |
| CHR-012 | Amy Hein | `default` | 46/46 | PASS | `CHR-012/VALIDATION.md` |
| CHR-013 | Rachel (Amy's Friend) | `default` | 46/46 | PASS | `CHR-013/VALIDATION.md` |
| CHR-014 | Sheriff Pierce | `default` | 46/46 | PASS | `CHR-014/VALIDATION.md` |
| CHR-015 | Deputy Jaffe | `default` | 46/46 | PASS | `CHR-015/VALIDATION.md` |
| CHR-016 | Deputy Hein | `default` | 46/46 | PASS | `CHR-016/VALIDATION.md` |
| CHR-017 | Luis (Ghoul Costume) | `default` | 46/46 | PASS | `CHR-017/VALIDATION.md` |
| CHR-018 | The Demon (Azazel, Human Host) | `default` | 46/46 | PASS | `CHR-018/VALIDATION.md` |
| CHR-019 | Constance's Two Ghost Children | `child_a`, `child_b` | 92/92 | PASS | `CHR-019/VALIDATION.md` |
| CHR-020 | Firefighter | `default` | 46/46 | PASS | `CHR-020/VALIDATION.md` |
| CHR-021 | Police Officer | `default` | 46/46 | PASS | `CHR-021/VALIDATION.md` |
| CHR-022 | Paramedic | `default` | 46/46 | PASS | `CHR-022/VALIDATION.md` |
| CHR-023 | Neighbours and Residents (4 variants) | `male_01`, `female_01`, `male_02`, `female_02` | 184/184 | PASS | `CHR-023/VALIDATION.md` |
| CHR-024 | Wetsuit Divers (2 variants) | `diver_a`, `diver_b` | 92/92 | PASS | `CHR-024/VALIDATION.md` |
| CHR-025 | Motel and Hotel Clerks (2 variants) | `motel_clerk`, `hotel_clerk` | 92/92 | PASS | `CHR-025/VALIDATION.md` |

## 6. Note on validation honesty

Offline validation is strong evidence of structural and loader correctness, and the in-game run proves the models load, texture, orient and pose in the actual Character Lab. It does not replace opening the files in Blockbench desktop, nor human art review. Those two items are deliberately left open in the tracker.
