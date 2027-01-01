# Supernatural Character Collection - Deliverables

**Generated:** 2026-12-30  
**Scope:** 25 character assets (CHR-001 .. CHR-025), **31 variants**, cube-only Blockbench `.bbmodel` files with real embedded PNG atlases for Minecraft Java 26.3 / Fabric (`supernatural-character-lab`).

## Where the drop-in models are

The ready-to-use models folder is:

```
supernatural-character-lab/run/config/supernatural_character_lab/models/
```

Copy `CHR-001` .. `CHR-025` from there into `<game folder>/config/supernatural_character_lab/models/` (overwrite the empty slot folders). The Character Lab gametest copied exactly these `.bbmodel` files into its run folder and loaded them through the unmodified mod.

## Deliverables checklist (ASSETS.md section 14)

| # | Requirement | Where |
| --- | --- | --- |
| 1 | All 25 character folders | `supernatural-character-lab/run/config/supernatural_character_lab/models/CHR-001..025/` |
| 2 | All required `.bbmodel` files | 31 files, one per variant, in the same folders |
| 3 | All required variants | CHR-019 `child_a`/`child_b`; CHR-023 `male_01`/`female_01`/`male_02`/`female_02`; CHR-024 `diver_a`/`diver_b`; CHR-025 `motel_clerk`/`hotel_clerk`; all others `default` |
| 4 | Real embedded PNG texture data | `textures[0].source = data:image/png;base64,...` in every `.bbmodel` (256x256 opaque PNG) |
| 5 | Editable PNG source textures | `CHR-XXX/textures/chr-xxx_<variant>.png`, byte-identical to the embedded PNG |
| 6 | Consistent poseable group structure | `head`, `arm_right`, `arm_left`, `leg_right`, `leg_left`, `body` in every variant; pivots validated |
| 7 | Preview images | `CHR-XXX/previews/<variant>_turnaround.png` and `<variant>_posed.png` |
| 8 | Complete asset inventory | `ASSET_INVENTORY.md` |
| 9 | Validation report for every model | `CHR-XXX/VALIDATION.md` (one per asset, covering all 31 variants) + `VALIDATION_SUMMARY.md` + `deliverables/` copies |
| 10 | List of unresolved issues | `UNRESOLVED_ISSUES.md` |
| 11 | Blockbench validation summary | `VALIDATION_SUMMARY.md` section 2 - **not run; 0/31 validated in Blockbench desktop (not claimed)** |
| 12 | In-game validation summary | `IN_GAME_VALIDATION.md` + `in_game/screenshots/` |

## Status at a glance

- Offline automated validation: **PASS** - 1426/1426 checks across 31 variants.
- In-game Character Lab validation: **PASSED - 31/31 loaded and posed**.
- Blockbench desktop validation: **NOT RUN** (not installed / no supported headless validator) - offline format checks pass, but this is not a Blockbench pass.
- Tracker status: **Awaiting review** for assets that passed everything available; none are marked **Approved** until manual review and Blockbench desktop opening are recorded.

## Documents in this folder

| File | Contents |
| --- | --- |
| `ASSET_INVENTORY.md` | Every asset/variant, cube and quad counts, sizes, atlases, validation and in-game status |
| `STATUS_TRACKER.md` | 25-asset tracker with all required columns and allowed statuses |
| `VALIDATION_SUMMARY.md` | Aggregate offline, Blockbench (not run) and in-game summaries, per-asset links |
| `IN_GAME_VALIDATION.md` | Character Lab gametest evidence and per-variant load/pose results |
| `UNRESOLVED_ISSUES.md` | Open items, provisional designs and follow-up actions |
| `in_game/screenshots/` | Copies of the gametest screenshots (showcase, overview, close-up idle and T-pose rows) |

## How the assets were produced

- Original procedural generator under `tools/spchar/` (Python + numpy + Pillow): `build.py` exports models, atlases, previews, validation and documentation; `render.py` produces offline previews that mirror the mod's camera/UV/pose semantics; `in_game_results.json` records the reviewed gametest run.
- Rebuild everything with `python tools/spchar/build.py` from the project root.
- The existing loader files (`Model.java`, `Slots.java`, `PreviewRenderer.java`) were inspected and left unmodified.
