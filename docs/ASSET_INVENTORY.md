# Project Asset Inventory

**Last consolidated:** 2026-01-01 (branch `main`, merged from `asset-rendering-foundation`)
**Scope:** Every project asset found inside the repository, in `E:\The Supernatural Project\assets`,
`E:\The Supernatural Project\deliverables`, `E:\The Supernatural Project\tools\spchar` and the older
`E:\The Supernatural Project\supernatural-character-lab` working copy.

**Totals:** **29 assets** — 25 characters (`CHR-001` .. `CHR-025`, 31 variants), 1 production vehicle
in progress (`VEH-001`), and 3 framework test/demo assets (`VEH-900`, `PROP-900`, `BLD-900`).
All 31 character variants and VEH-001 are present. No model or texture file is missing from the
committed library.

> Status wording follows the project's status rules (`docs/characters/STATUS_TRACKER.md`). Nothing in
> this library is marked **Approved**. The 25 characters are **Awaiting review** (offline validation
> and in-game load/pose checks passed; Blockbench desktop validation not run). VEH-001 is
> **In progress** (loads and renders in-game; visual review/sign-off not finalised).

## Repository layout

| Path | Contents |
| --- | --- |
| `assets/characters/CHR-001` ... `CHR-025` | Full legacy character folders: every variant `.bbmodel`, editable PNG atlas (`textures/`), previews (`previews/`), in-game `screenshot*.png`, `README.md`, `REFERENCES.md`, `VALIDATION.md` |
| `assets/vehicles/VEH-001/` | 1967 Chevrolet Impala asset: `asset.json`, `default.bbmodel`, `materials.json`, `textures/` (29 PNGs), `exports/` (GLB/OBJ/MTL), `source/` (Python generator/exporter/renderer/validator), `screenshots/`, `README.md` |
| `assets/vehicles/VEH-900/`, `assets/props/PROP-900/`, `assets/buildings/BLD-900/` | Framework demo/test assets: `asset.json`, `default.bbmodel` (embedded 16x16 textures), `screenshot.png` (original from external `assets/`) and `screenshot_gametest.png` (fresh GameTest capture) |
| `assets/_showcase/` | Curated in-game/showcase screenshots: general showcase + mannequin shots, legacy character showcase set, and VEH-001 HD GameTest views (including before/after and lamp states) |
| `tools/spchar/` | Python source pipeline that generates the 25 character assets (models, embedded/editable atlases, previews, per-asset docs and reports) plus `in_game_results.json` |
| `docs/characters/` | Character collection reports copied from `deliverables/` (`ASSET_INVENTORY.md` per-variant stats, `STATUS_TRACKER.md`, `VALIDATION_SUMMARY.md`, `IN_GAME_VALIDATION.md`, `UNRESOLVED_ISSUES.md`, `DELIVERABLES_README.md`, `in_game/screenshots/`) |
| `docs/ASSET_FRAMEWORK.md` | Renderer/asset framework reference (categories, metadata, materials, components, animations, tests) |

Runtime folders (`run/`, `build/`, `.gradle/`), Python caches (`__pycache__/`, `*.pyc`) and logs are
intentionally excluded from version control. The `.gitignore` still ignores ad-hoc `/run`-type
`.bbmodel` files, with an explicit exception for `assets/**/*.bbmodel` so the library is tracked.

## Deployment notes

The repository `assets/` tree is the canonical asset library; the mod reads a config root at
`<game folder>/config/supernatural_character_lab/`. To use the library in the lab or a game client:

- Characters: copy `assets/characters/CHR-001` ... `CHR-025` into
  `config/supernatural_character_lab/models/` (legacy slots, full compatibility). On a brand-new
  config, `assets/characters/CHR-xxx` can also be copied to
  `config/supernatural_character_lab/assets/characters/CHR-xxx`; single-variant characters load
  directly, while multi-variant characters (`CHR-019`, `CHR-023`, `CHR-024`, `CHR-025`, which have
  no `default.bbmodel`) should use the legacy `models/` slots or be given metadata.
- New-style assets: copy `assets/vehicles/VEH-001` (or `VEH-900`, `PROP-900`, `BLD-900`) to
  `config/supernatural_character_lab/assets/<category>/<ID>/`, then `/spasset reload` and
  `/spasset spawn <ID>` (for VEH-001 the folder name must be `VEH-001`).
- GameTest hooks: `LAB_MODELS` points at a legacy models folder and `LAB_ASSET` points at one
  new-style asset folder; both copy into the disposable `build/run/clientGameTest` config.

## Asset inventory

Paths in the tables are relative to the repository root unless stated otherwise. "Editable source"
lists files that can be edited directly (Blockbench `.bbmodel`, editable PNG atlases, Python
generators/metadata) as opposed to generated previews/exports.

### Production / production-candidate assets

| ID | Name | Category | Description | Model / source | Export | Textures | Editable source preserved | Status | Test / Production | Missing files / notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VEH-001 | 1967 Chevrolet Impala 4-door hardtop (Sport Sedan), black | Vehicle | Detailed 1960s four-door hardtop: 49 nodes, 128 meshes, 11,616 faces, 29 materials; components `hood`, `trunk`, `lights_on`, `tail_lights_on`, `door_fl/fr/rl/rr`; animations `wheels_roll`, `doors_open`; 327 engine bay, switchable lamps, full-bright emissive faces. | `assets/vehicles/VEH-001/default.bbmodel`; generator in `assets/vehicles/VEH-001/source/build.py` (+ `render.py`, `export.py`, `validate.py`) | `assets/vehicles/VEH-001/exports/VEH-001.glb`, `VEH-001.obj`, `VEH-001.mtl` | `assets/vehicles/VEH-001/textures/*.png` (29 editable PNGs incl. `lamp_lit.png`, `tail_lit.png`, `battery.png`); embedded copies in `.bbmodel`; metadata in `asset.json`, `materials.json` | Yes: `.bbmodel`, 29 PNGs, `asset.json`, `materials.json`, 4 Python sources | In progress (loads/renders in GameTest; awaiting final visual review, not Approved) | Production asset in progress | No package files missing. Blockbench desktop validation not recorded; 14 static renders in `screenshots/` predate parts of the rework — current HD in-game views are under `assets/_showcase/vehicles/VEH-001/`. |

### Characters — CHR-001 .. CHR-025 (31 variants)

Every character folder contains `README.md`, `REFERENCES.md`, `VALIDATION.md`, `textures/` with one
editable PNG atlas per variant, `previews/` (`<variant>_turnaround.png`, `<variant>_posed.png`) and
one in-game `screenshot*.png` per variant. Each `.bbmodel` embeds the same PNG atlas and uses the
shared six-group cube rig (`head`, `arm_right`, `arm_left`, `leg_right`, `leg_left`, `body`).
All are **Awaiting review**; they are production character candidates. Per-variant cube/quad/atlas
statistics are in `docs/characters/ASSET_INVENTORY.md`.

| ID | Name | Category | Description (role / outfit summary) | Variants and model/source files | Export | Textures | Editable source preserved | Status | Test / Production | Missing files / notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CHR-001 | Dean Winchester (Adult) | Character | Primary playable character; dark-brown leather jacket over grey tee, blue jeans, dark boots. | `default` — `assets/characters/CHR-001/default.bbmodel` | None (runtime is `.bbmodel`) | `textures/chr-001_default.png` + embedded | `.bbmodel`, editable PNG, `tools/spchar` generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run (blocks Approval). |
| CHR-002 | Sam Winchester (Adult) | Character | Important NPC; dusty-blue overshirt over light grey graphic tee, dark jeans, brown boots. | `default` — `assets/characters/CHR-002/default.bbmodel` | None | `textures/chr-002_default.png` + embedded | `.bbmodel`, editable PNG, generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run. |
| CHR-003 | John Winchester | Character | NPC; long dark-brown duster coat over olive-grey henley, dark jeans, brown boots. | `default` — `assets/characters/CHR-003/default.bbmodel` | None | `textures/chr-003_default.png` + embedded | `.bbmodel`, editable PNG, generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run. |
| CHR-004 | Mary Winchester | Character | NPC / flashback; cream-white long nightgown, puff sleeves, barefoot. | `default` — `assets/characters/CHR-004/default.bbmodel` | None | `textures/chr-004_default.png` + embedded | `.bbmodel`, editable PNG, generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run. |
| CHR-005 | Dean Winchester (Child, ~4) | Character | Flashback character; rust-orange striped-sleeve kid tee, blue jeans, white sneakers. | `default` — `assets/characters/CHR-005/default.bbmodel` | None | `textures/chr-005_default.png` + embedded | `.bbmodel`, editable PNG, generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run. |
| CHR-006 | Sam Winchester (Infant) | Character | Infant character; pale-blue footed onesie with envelope neck and duck/star motif. | `default` — `assets/characters/CHR-006/default.bbmodel` | None | `textures/chr-006_default.png` + embedded | `.bbmodel`, editable PNG, generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run. |
| CHR-007 | Jessica Moore | Character | NPC; cropped light-blue graphic tee, white shorts, barefoot. | `default` — `assets/characters/CHR-007/default.bbmodel` | None | `textures/chr-007_default.png` + embedded | `.bbmodel`, editable PNG, generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run. |
| CHR-008 | Constance Welch (Human, 1981) | Character | NPC / flashback; provisional 1981 cream blouse, rust-brown trousers, tan shoes. | `default` — `assets/characters/CHR-008/default.bbmodel` | None | `textures/chr-008_default.png` + embedded | `.bbmodel`, editable PNG, generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run; outfit provisional. |
| CHR-009 | Constance Welch (Woman in White) | Character | Supernatural antagonist; torn long white tiered dress with ragged wet hem, barefoot. | `default` — `assets/characters/CHR-009/default.bbmodel` | None | `textures/chr-009_default.png` + embedded | `.bbmodel`, editable PNG, generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run. |
| CHR-010 | Joseph Welch | Character | NPC; tan knit cardigan over pale blue-grey shirt, brown slacks, dark loafers. | `default` — `assets/characters/CHR-010/default.bbmodel` | None | `textures/chr-010_default.png` + embedded | `.bbmodel`, editable PNG, generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run. |
| CHR-011 | Troy Squire | Character | NPC; dark navy casual jacket over maroon shirt, blue jeans, dark sneakers. | `default` — `assets/characters/CHR-011/default.bbmodel` | None | `textures/chr-011_default.png` + embedded | `.bbmodel`, editable PNG, generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run. |
| CHR-012 | Amy Hein | Character | NPC; long-sleeve plum top, blue jeans, light sneakers, pentagram pendant. | `default` — `assets/characters/CHR-012/default.bbmodel` | None | `textures/chr-012_default.png` + embedded | `.bbmodel`, editable PNG, generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run. |
| CHR-013 | Rachel (Amy's Friend) | Character | NPC; provisional open teal hoodie over white tee, khaki trousers, light sneakers. | `default` — `assets/characters/CHR-013/default.bbmodel` | None | `textures/chr-013_default.png` + embedded | `.bbmodel`, editable PNG, generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run; outfit provisional. |
| CHR-014 | Sheriff Pierce | Character | Law enforcement NPC; tan sheriff shirt with badge, dark brown trousers, duty belt, mustache. | `default` — `assets/characters/CHR-014/default.bbmodel` | None | `textures/chr-014_default.png` + embedded | `.bbmodel`, editable PNG, generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run. |
| CHR-015 | Deputy Jaffe | Character | Law enforcement NPC; tan deputy shirt, charcoal trousers, black boots, goatee. | `default` — `assets/characters/CHR-015/default.bbmodel` | None | `textures/chr-015_default.png` + embedded | `.bbmodel`, editable PNG, generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run. |
| CHR-016 | Deputy Hein | Character | Law enforcement NPC; long-sleeve tan deputy shirt, brown-grey trousers, duty belt. | `default` — `assets/characters/CHR-016/default.bbmodel` | None | `textures/chr-016_default.png` + embedded | `.bbmodel`, editable PNG, generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run. |
| CHR-017 | Luis (Ghoul Costume) | Character | NPC; provisional ghoul/zombie costume with green-grey makeup and ragged dark clothes. | `default` — `assets/characters/CHR-017/default.bbmodel` | None | `textures/chr-017_default.png` + embedded | `.bbmodel`, editable PNG, generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run; costume details provisional. |
| CHR-018 | The Demon (Azazel, Human Host) | Character | Supernatural entity; charcoal-black open leather jacket, black shirt, dark trousers, black shoes. | `default` — `assets/characters/CHR-018/default.bbmodel` | None | `textures/chr-018_default.png` + embedded | `.bbmodel`, editable PNG, generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run. |
| CHR-019 | Constance's Two Ghost Children | Character | Supernatural child characters; pale ghost skin, pale knee-length nightshirt over dark trousers. | `child_a` — `assets/characters/CHR-019/child_a.bbmodel`; `child_b` — `assets/characters/CHR-019/child_b.bbmodel` | None | `textures/chr-019_child_a.png`, `textures/chr-019_child_b.png` + embedded | `.bbmodel` ×2, editable PNGs, generator | Awaiting review | Production candidate | No asset.json; no `default.bbmodel` (multi-variant; use `models/` legacy slot or metadata); Blockbench desktop validation not run. |
| CHR-020 | Firefighter | Character | Background emergency personnel; tan/ochre turnout gear with reflective bands, black helmet. | `default` — `assets/characters/CHR-020/default.bbmodel` | None | `textures/chr-020_default.png` + embedded | `.bbmodel`, editable PNG, generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run. |
| CHR-021 | Police Officer | Character | Background law enforcement; light-blue uniform shirt, navy trousers, peaked cap, duty belt. | `default` — `assets/characters/CHR-021/default.bbmodel` | None | `textures/chr-021_default.png` + embedded | `.bbmodel`, editable PNG, generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run. |
| CHR-022 | Paramedic | Character | Background emergency personnel; blue EMS jacket with reflective stripes/Star-of-Life, cargo trousers. | `default` — `assets/characters/CHR-022/default.bbmodel` | None | `textures/chr-022_default.png` + embedded | `.bbmodel`, editable PNG, generator | Awaiting review | Production candidate | No asset.json; Blockbench desktop validation not run. |
| CHR-023 | Neighbours and Residents (4 variants) | Character | Background civilians; four distinct outfits/hairstyles (male_01, female_01, male_02, female_02). | `male_01`, `female_01`, `male_02`, `female_02` — `assets/characters/CHR-023/<variant>.bbmodel` | None | `textures/chr-023_male_01.png`, `chr-023_female_01.png`, `chr-023_male_02.png`, `chr-023_female_02.png` + embedded | `.bbmodel` ×4, editable PNGs, generator | Awaiting review | Production candidate | No asset.json; no `default.bbmodel` (multi-variant); Blockbench desktop validation not run. |
| CHR-024 | Wetsuit Divers (2 variants) | Character | Background divers; dark wetsuit with orange stripe, hooded mask, snorkel, fins, scuba tank, weight belt. | `diver_a`, `diver_b` — `assets/characters/CHR-024/<variant>.bbmodel` | None | `textures/chr-024_diver_a.png`, `chr-024_diver_b.png` + embedded | `.bbmodel` ×2, editable PNGs, generator | Awaiting review | Production candidate | No asset.json; no `default.bbmodel` (multi-variant); Blockbench desktop validation not run. |
| CHR-025 | Motel and Hotel Clerks (2 variants) | Character | Background NPCs; olive-brown cardigan over pale-yellow shirt (motel) and designed hotel clerk variant. | `motel_clerk`, `hotel_clerk` — `assets/characters/CHR-025/<variant>.bbmodel` | None | `textures/chr-025_motel_clerk.png`, `chr-025_hotel_clerk.png` + embedded | `.bbmodel` ×2, editable PNGs, generator | Awaiting review | Production candidate | No asset.json; no `default.bbmodel` (multi-variant); Blockbench desktop validation not run. |

### Framework test / demo assets

These three assets are the fixed framework test set. They are generated/verified by the GameTest and
kept in the repository as regression fixtures. They are **not** production content.

| ID | Name | Category | Description | Model / source | Export | Textures | Editable source preserved | Status | Test / Production | Missing files / notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VEH-900 | Demo truck | Vehicle (test) | Large truck-sized nested vehicle with `hood`, `door_left`, `door_right`, hidden `spare`, `roll` animation, driver/passenger attachments. | `assets/vehicles/VEH-900/default.bbmodel`; `asset.json` | None (runtime `.bbmodel`) | 6 embedded 16x16 textures in `.bbmodel`; `screenshot.png`, `screenshot_gametest.png` | `.bbmodel` + `asset.json` (also generated by GameTest) | Test fixture (works) | Test | No separate texture PNGs or export; intended as framework test only. |
| PROP-900 | Demo lamp | Prop (test) | Multi-component lamp with mesh pyramid, translucent glass, emissive core, `spin` animation, attachment `lampshade_mount`, scale 1.5. | `assets/props/PROP-900/default.bbmodel`; `asset.json` | None | 6 embedded 16x16 textures in `.bbmodel`; `screenshot.png`, `screenshot_gametest.png` | `.bbmodel` + `asset.json` | Test fixture (works) | Test | No separate texture PNGs or export; intended as framework test only. |
| BLD-900 | Demo room | Building (test) | Large room section used to test culling from entity origin and edge views. | `assets/buildings/BLD-900/default.bbmodel`; `asset.json` | None | 6 embedded 16x16 textures in `.bbmodel`; `screenshot.png`, `screenshot_gametest.png` | `.bbmodel` + `asset.json` | Test fixture (works) | Test | No separate texture PNGs or export; intended as framework test only. |

## Showcase screenshots

| Location | Contents |
| --- | --- |
| `assets/_showcase/showcase_all.png`, `legacy_showcase.png`, `mannequin_walk.png`, `mannequin_tpose_after_reload.png` | Latest GameTest captures (all assets, legacy character showcase, mannequin states). |
| `assets/_showcase/characters/` | Original `_showcase` set from external `E:\The Supernatural Project\assets\characters\_showcase` (same four names; 3 byte-identical to the latest captures, the original `showcase_all.png` differs and is preserved here). |
| `assets/_showcase/vehicles/VEH-001/` | 17 HD 1920x1080 GameTest views: front/rear/side/top/front-left/rear-left, open components, night, engine bay, grille close-up, interior front/rear, door interiors, lights-on/off night views, and `before_after.png`. |
| `docs/characters/in_game/screenshots/` | 20 character-collection in-game captures (`0000_probe_cube.png` ... `0019_row6_tpose.png`) copied from `deliverables/in_game/screenshots/`. |

## External sources and disposition

| External location | What was found | Disposition |
| --- | --- | --- |
| `E:\The Supernatural Project\assets\characters\CHR-001..025` | `.bbmodel` + `screenshot*.png` per variant | Screenshots and models matched committed folders; copied into `assets/characters/`. |
| `E:\The Supernatural Project\assets\characters\_showcase` | 4 showcase PNGs | Preserved under `assets/_showcase/characters/`. |
| `E:\The Supernatural Project\assets\vehicles\VEH-900`, `props\PROP-900`, `buildings\BLD-900` | `asset.json`, `default.bbmodel`, `screenshot.png` | Copied byte-for-byte into `assets/<category>/<ID>/`; fresh GameTest captures kept as `screenshot_gametest.png`. |
| `E:\The Supernatural Project\supernatural-character-lab\run\config\supernatural_character_lab\models` | Full character drop-in folders (31 `.bbmodel`, 31 editable textures, 62 previews, 75 docs) | Copied into `assets/characters/`; `.bbmodel` hashes verified identical to the external `assets/characters` copies. |
| `E:\The Supernatural Project\deliverables` | 6 reports + 20 in-game screenshots | Copied to `docs/characters/` (reports plus `in_game/screenshots/`; original `README.md` kept as `DELIVERABLES_README.md`). |
| `E:\The Supernatural Project\tools\spchar` | 18 Python generator files + `in_game_results.json` | Copied to `tools/spchar/`; `__pycache__` excluded. Note: `build.py` still expects the original sibling layout `../supernatural-character-lab` and `../deliverables`; adjust paths if re-running from this repo. |
| `E:\The Supernatural Project\supernatural-character-lab` | Older working copy with full legacy character drop-in plus generated `build/`, `run/`, `.gradle/`, logs | Source/asset files already represented by the repo/asset copies; runtime clutter and older build outputs were not committed. |
| `C:\Users\ObvGreen\Downloads\files` | Earlier VEH-001 delivery (`VEH-001.bundle`, `.zip`, `.glb`, preview PNGs) | Superseded by the committed `assets/vehicles/VEH-001/` (commit history preserves the original import); original downloads left untouched and not duplicated into the repo. |

## Missing files and open items

- **No missing runtime model or texture files:** all 29 assets and all 31 character variants are present
  with their `.bbmodel` and textures (external PNG atlases for characters; 29 PNGs for VEH-001;
  embedded 16x16 textures for the 900 demo assets).
- **Characters:** Blockbench desktop validation was not run for any asset, so none can be marked
  `Approved` yet (tracked in `docs/characters/UNRESOLVED_ISSUES.md`). Three outfits are explicitly
  provisional in their asset docs (CHR-008, CHR-013, CHR-017). Character folders have no `asset.json`
  (legacy loader contract); multi-variant folders have no `default.bbmodel` by design.
- **VEH-001:** package is complete (model, metadata, textures, editable sources, exports, renders),
  but review sign-off and Blockbench desktop validation are pending; status remains **In progress**.
- **900 test assets:** by design they have no separate export files or standalone texture PNGs; their
  textures are embedded in `.bbmodel` and their metadata is in `asset.json`.
- **Large binaries / Git LFS:** not used. The largest files are `VEH-001.obj` (3.8 MB) and
  `VEH-001.default.bbmodel` (2.0 MB); total library is ~40 MB, so normal Git storage is sufficient.
