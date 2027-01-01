# In-Game Validation - Character Lab Showcase Run

**Status:** **Passed**  
**Run date:** 2026-12-30  
**Mod:** existing `supernatural-character-lab` Fabric mod, Minecraft Java 26.3; `Model.java`, `Slots.java` and `PreviewRenderer.java` were not modified.  
**Command:** `.\gradlew.bat runClientGameTest --console=plain` (from `supernatural-character-lab/`)  
**Models under test:** `supernatural-character-lab/run/config/supernatural_character_lab/models/CHR-001..025/` (the canonical drop-in folder). Gradle recreates the gametest run directory on every run, so `LabTest.copyCollection` copies these 31 `.bbmodel` files into `build/run/clientGameTest/config/supernatural_character_lab/models/` at the start of the test, where the unmodified mod reads them through `Slots.ROOT`.

## Summary

Final recorded gametest run (BUILD SUCCESSFUL, 1m 13s). The test copied the 31 canonical .bbmodel files into the ephemeral gametest config folder, confirmed a checker-cube probe through the real loader, deleted the probe file and reloaded, ran /spchar showcase, then photographed every variant up close (idle) and re-posed it with /spchar pose <ID> tpose. All 31 variants across 25 assets loaded with 1 embedded texture, 0 unsupported elements and all five poseable parts; the showcase spawned 31 models, every variant appeared in its close-up row and every variant responded to tpose (arms horizontal, hair/headwear, sleeves/gloves, trousers/boots/fins and torso clothing/gear following their groups). No model load errors or command failures occurred.

## Log check

Checked supernatural-character-lab/build/run/clientGameTest/logs/latest.log and the Gradle console output of the recorded run. 0 'Could not load' lines. 0 'Unknown variant' / 'No CHR-0xx previews are spawned' command failures. The test logged 'copied 31 collection .bbmodel files'. /spchar showcase reported 'Showcase: 31 models.' Each of the 31 real /spchar info responses reported 'unsupported elements: 0', 'embedded textures: 1', 'posable parts: arm_left, arm_right, head, leg_left, leg_right' and 'status: loads, awaiting your review' (the probe cube was also reported, then deleted). 'Set tpose on N preview(s)' was logged for every posed ID: 22 single-variant IDs with N=1, CHR-019 / CHR-024 / CHR-025 with N=2 (both variants in one batch) and CHR-023 with N=3 (batch A), covering 31 variants in total. The only ERROR / exception lines in latest.log are the offline dev environment's authentication / Realms 401 failures and the startup 'Illegal option value 0 for Anisotropic Filtering' message; none mention supernatural_character_lab or a model file.

## Evidence screenshots

| Screenshot | What it shows |
| --- | --- |
| `in_game/screenshots/0000_probe_cube.png` | Probe checker cube (test_cube, written by the test) rendered through the real loader before the collection run, confirming embedded PNG + UV + rotation handling. The probe entity and file are deleted and /spchar reload is run before the showcase. |
| `in_game/screenshots/0001_showcase.png` | Default-vantage /spchar showcase screenshot: 31 models spawned in the four-row grid (9+9+9+4); the front row (CHR-001..CHR-009) is fully visible and the back rows show behind it. |
| `in_game/screenshots/0002_showcase_overview.png` | Raised, backed-off overview of the same 31-model showcase grid (camera +4 up, -4 back, pitch 22): all four rows and all 31 variants are visible. |
| `in_game/screenshots/0003_row1_idle.png` | Row 1 idle, left to right: CHR-001 Dean, CHR-002 Sam, CHR-003 John, CHR-004 Mary, CHR-005 child Dean, CHR-006 infant Sam. |
| `in_game/screenshots/0004_row1_tpose_a.png` | Row 1 T-pose batch A: CHR-001, CHR-002, CHR-003 after /spchar pose <ID> tpose. |
| `in_game/screenshots/0005_row1_tpose_b.png` | Row 1 T-pose batch B: CHR-004, CHR-005, CHR-006. |
| `in_game/screenshots/0006_row2_idle.png` | Row 2 idle, left to right: CHR-007 Jess, CHR-008 Constance (living human), CHR-009 Woman in White, CHR-010 Joseph, CHR-011 Troy, CHR-012 Amy. |
| `in_game/screenshots/0007_row2_tpose_a.png` | Row 2 T-pose batch A: CHR-007, CHR-008, CHR-009. |
| `in_game/screenshots/0008_row2_tpose_b.png` | Row 2 T-pose batch B: CHR-010, CHR-011, CHR-012. |
| `in_game/screenshots/0009_row3_idle.png` | Row 3 idle, left to right: CHR-013 Rachel, CHR-014 Sheriff Pierce, CHR-015 Deputy Jaffe, CHR-016 Deputy Hein, CHR-017 Luis (ghoul costume), CHR-018 The Demon. |
| `in_game/screenshots/0010_row3_tpose_a.png` | Row 3 T-pose batch A: CHR-013, CHR-014, CHR-015. |
| `in_game/screenshots/0011_row3_tpose_b.png` | Row 3 T-pose batch B: CHR-016, CHR-017, CHR-018. |
| `in_game/screenshots/0012_row4_idle.png` | Row 4 idle, left to right: CHR-019 child_a (boy ghost), CHR-019 child_b (girl ghost), CHR-020 Firefighter, CHR-021 Police Officer, CHR-022 Paramedic. |
| `in_game/screenshots/0013_row4_tpose_a.png` | Row 4 T-pose batch A: CHR-019 child_a, CHR-019 child_b, CHR-020. |
| `in_game/screenshots/0014_row4_tpose_b.png` | Row 4 T-pose batch B: CHR-021, CHR-022. |
| `in_game/screenshots/0015_row5_idle.png` | Row 5 idle, left to right: CHR-023 male_01, female_01, male_02, female_02, CHR-024 diver_a, diver_b. |
| `in_game/screenshots/0016_row5_tpose_a.png` | Row 5 T-pose batch A: CHR-023 male_01, female_01, male_02. |
| `in_game/screenshots/0017_row5_tpose_b.png` | Row 5 T-pose batch B: CHR-023 female_02, CHR-024 diver_a, diver_b. |
| `in_game/screenshots/0018_row6_idle.png` | Row 6 idle, left to right: CHR-025 motel_clerk, hotel_clerk. |
| `in_game/screenshots/0019_row6_tpose.png` | Row 6 T-pose (single batch): CHR-025 motel_clerk, hotel_clerk. |

The raw screenshots are in `deliverables/in_game/screenshots/` and in `supernatural-character-lab/build/run/clientGameTest/screenshots/`. The gametest is `supernatural-character-lab/src/gametest/java/dev/supernatural/lab/test/LabTest.java`.

## Per-variant results

| ID | Variant | Loaded | Posed (`tpose`) | Evidence rows | Notes |
| --- | --- | --- | --- | --- | --- |
| CHR-001 | `default` | PASS | PASS | 0003_row1_idle.png, 0004_row1_tpose_a.png | Row 1 position 1. Leather jacket, grey tee, jeans and boots clear; jacket layers follow the torso in T-pose. |
| CHR-002 | `default` | PASS | PASS | 0003_row1_idle.png, 0004_row1_tpose_a.png | Row 1 position 2. Clearly taller than CHR-001/003, long brown hair and rolled-sleeve overshirt visible. |
| CHR-003 | `default` | PASS | PASS | 0003_row1_idle.png, 0004_row1_tpose_a.png | Row 1 position 3. Dark duster, henley and weathered face visible; coat follows body in T-pose. |
| CHR-004 | `default` | PASS | PASS | 0003_row1_idle.png, 0005_row1_tpose_b.png | Row 1 position 4. Cream nightgown with tiers, long blond hair and bare feet visible. |
| CHR-005 | `default` | PASS | PASS | 0003_row1_idle.png, 0005_row1_tpose_b.png | Row 1 position 5. Child proportions, rust striped-sleeve tee and sneakers visible; arms/legs pose correctly. |
| CHR-006 | `default` | PASS | PASS | 0003_row1_idle.png, 0005_row1_tpose_b.png | Row 1 position 6. Infant proportions and pale-blue footed sleeper visible; smallest model in the collection. |
| CHR-007 | `default` | PASS | PASS | 0006_row2_idle.png, 0007_row2_tpose_a.png | Row 2 position 1. Cropped blue tee with block-art motif, white shorts and bare feet visible. |
| CHR-008 | `default` | PASS | PASS | 0006_row2_idle.png, 0007_row2_tpose_a.png | Row 2 position 2. Living-human Constance distinct from CHR-009 (dry hair, blouse/trousers, normal skin). Provisional outfit, see REFERENCES.md. |
| CHR-009 | `default` | PASS | PASS | 0006_row2_idle.png, 0007_row2_tpose_a.png | Row 2 position 3. Pale skin, dark eye sockets, wet black hair and torn tiered white dress visible. |
| CHR-010 | `default` | PASS | PASS | 0006_row2_idle.png, 0008_row2_tpose_b.png | Row 2 position 4. Tan cardigan, pale shirt, brown slacks and grey hair visible. |
| CHR-011 | `default` | PASS | PASS | 0006_row2_idle.png, 0008_row2_tpose_b.png | Row 2 position 5. Navy jacket over maroon shirt, jeans and sneakers visible. |
| CHR-012 | `default` | PASS | PASS | 0006_row2_idle.png, 0008_row2_tpose_b.png | Row 2 position 6. Plum top, jeans and chest pentagram pendant visible. |
| CHR-013 | `default` | PASS | PASS | 0009_row3_idle.png, 0010_row3_tpose_a.png | Row 3 position 1. Teal hoodie, white tee, khakis and red-brown hair visible. Provisional outfit, see REFERENCES.md. |
| CHR-014 | `default` | PASS | PASS | 0009_row3_idle.png, 0010_row3_tpose_a.png | Row 3 position 2. Tan short-sleeve uniform, moustache, badge and duty belt visible. |
| CHR-015 | `default` | PASS | PASS | 0009_row3_idle.png, 0010_row3_tpose_a.png | Row 3 position 3. Tan deputy uniform, goatee, dark trousers and black duty belt visible. |
| CHR-016 | `default` | PASS | PASS | 0009_row3_idle.png, 0011_row3_tpose_b.png | Row 3 position 4. Tan long-sleeve deputy uniform, heavier build and grey-brown hair visible. |
| CHR-017 | `default` | PASS | PASS | 0009_row3_idle.png, 0011_row3_tpose_b.png | Row 3 position 5. Green-grey skin, ragged dark jacket and torn tee visible. Provisional garment details, see REFERENCES.md. |
| CHR-018 | `default` | PASS | PASS | 0009_row3_idle.png, 0011_row3_tpose_b.png | Row 3 position 6. Yellow eyes, pale face, black leather jacket and black shirt visible. |
| CHR-019 | `child_a` | PASS | PASS | 0012_row4_idle.png, 0013_row4_tpose_a.png | Row 4 position 1. Boy ghost: child proportions, dark side-parted hair, pale nightshirt and dark trousers visible. |
| CHR-019 | `child_b` | PASS | PASS | 0012_row4_idle.png, 0013_row4_tpose_a.png | Row 4 position 2. Girl ghost: long dark hair with pink ribbons and high-neck pale-blue gown. Floor-length skirt covers the legs as designed. |
| CHR-020 | `default` | PASS | PASS | 0012_row4_idle.png, 0013_row4_tpose_a.png | Row 4 position 3. Tan turnout gear, reflective bands, black helmet with gold shield and chest radio visible; radio reads small at game resolution. |
| CHR-021 | `default` | PASS | PASS | 0012_row4_idle.png, 0014_row4_tpose_b.png | Row 4 position 4. Light-blue shirt, navy trousers, peaked cap with badge, tie and duty belt visible. |
| CHR-022 | `default` | PASS | PASS | 0012_row4_idle.png, 0014_row4_tpose_b.png | Row 4 position 5. Navy EMS jacket, reflective stripes, gloves and cargo trousers visible; the chest Star-of-Life patch is small/blocky at game resolution (back emblem clearer offline). |
| CHR-023 | `male_01` | PASS | PASS | 0015_row5_idle.png, 0016_row5_tpose_a.png | Row 5 position 1. Older man, moustache, beige zip jacket over green tee and khaki trousers visible. |
| CHR-023 | `female_01` | PASS | PASS | 0015_row5_idle.png, 0016_row5_tpose_a.png | Row 5 position 2. Auburn bob, cream cardigan over rose blouse, navy trousers and flats visible. |
| CHR-023 | `male_02` | PASS | PASS | 0015_row5_idle.png, 0016_row5_tpose_a.png | Row 5 position 3. Black spiky hair, blue zip hoodie over white tee, dark jeans and sneakers visible. |
| CHR-023 | `female_02` | PASS | PASS | 0015_row5_idle.png, 0017_row5_tpose_b.png | Row 5 position 4. Blonde ponytail, denim jacket over lavender top, dark jeans and brown ankle boots visible. |
| CHR-024 | `diver_a` | PASS | PASS | 0015_row5_idle.png, 0017_row5_tpose_b.png | Row 5 position 5. Broad diver: dark wetsuit with orange stripe, single-lens mask, yellow snorkel, blue fins, weight belt. Back-mounted tank is behind the torso from the front (see offline turnaround). |
| CHR-024 | `diver_b` | PASS | PASS | 0015_row5_idle.png, 0017_row5_tpose_b.png | Row 5 position 6. Slimmer diver: shaved blond hair, teal stripe, double-lens mask, white snorkel, red fins, weight belt. Back-mounted tank is behind the torso from the front (see offline turnaround). |
| CHR-025 | `motel_clerk` | PASS | PASS | 0018_row6_idle.png, 0019_row6_tpose.png | Row 6 position 1. Tired older man with moustache, olive-brown cardigan over pale-yellow shirt and dark trousers visible. |
| CHR-025 | `hotel_clerk` | PASS | PASS | 0018_row6_idle.png, 0019_row6_tpose.png | Row 6 position 2. Dark hair in a bun, white shirt, burgundy tie, name badge and black trousers visible. |

## What was exercised in-game

- The real mod loaded each file from its normal config folder via the client renderer (not a separate viewer). `LabTest.java` (gametest source only) copies the canonical `.bbmodel` files into the ephemeral gametest config at test start; `Model.java`, `Slots.java`, `Lab.java` and `PreviewRenderer.java` are unchanged.
- Probe checker cube: a single 16x16 checker-textured cube (`test_cube`, written by the test) was rendered through the same loader first to confirm embedded PNG + UV + rotation handling. The probe entity and its file are then deleted and `/spchar reload` is run, so the probe is not counted as an asset variant and does not appear in the showcase.
- `/spchar list` and `/spchar info <ID>` for all 25 IDs: every one of the 31 real variants reported `unsupported elements: 0`, `embedded textures: 1`, `posable parts: arm_left, arm_right, head, leg_left, leg_right` and `status: loads, awaiting your review`.
- `/spchar showcase`: spawned all 31 real variants in the four-row showcase grid (9 + 9 + 9 + 4). The `showcase` screenshot captures the grid from the default ground vantage (pitch 15) and `showcase_overview` captures the whole grid from a raised, backed-off viewpoint (+4 up, -4 back, pitch 22).
- Close-up idle screenshots (`row1_idle` .. `row6_idle`): every variant spawned at 4.6 blocks from the camera, facing it, in six rows ordered like the collection (6 / 6 / 6 / 5 / 6 / 2 variants). Models appear left to right in the same order as the `Evidence rows` column.
- Close-up T-pose screenshots (`rowN_tpose...`): after `/spchar pose <ID> tpose`, every variant is re-posed through the existing command and photographed in batches of at most three at wider spacing, so horizontal arms never overlap between characters. This checks that the six groups pivot in-game (arms horizontal, clothing and gear following their body part).
- Note: the loader supports only `idle` and `tpose` poses; no extra joints or poses were added or claimed.

## Notes and remaining in-game limitations

- Screenshots are rendered at the default gametest window size (854x480) with the HUD visible. Idle rows use 1.6-block spacing (2.2 for the two-model row) at a 4.6-block viewing distance; T-pose batches use 2.2-block spacing. Camera pitch is 5 degrees for the close-ups.
- The close-ups show the front of each model. Back and side details were reviewed in the offline turnarounds and, where visible, in the showcase grid; no dedicated in-game back-view screenshots were taken.
- "No clipping" is judged by eye from idle and T-pose views; extreme custom poses are not possible with the existing loader (only `idle` and `tpose`).
- Blockbench desktop validation is still not run; in-game validation does not replace it.

## In-game observations carried to unresolved issues

- In-game screenshots cover the front of every variant plus the four-row showcase grid; back and side details were reviewed only in the offline turnarounds and previews, not in dedicated in-game back views. The back-mounted dive tanks on CHR-024 are therefore visible only in the offline turnarounds, and the back emblems on CHR-022 were only reviewed offline.
- Close-ups are 854x480 with the HUD visible, so small chest details (badges, nameplates, pentagram pendant, Star-of-Life patch, chest radio, hotel clerk name badge) read blockier in-game than in the 256 px offline previews.
- CHR-019 child_b's floor-length skirt hides the legs in the in-game idle and T-pose views, as designed; leg clipping at extreme angles cannot be tested with the existing poses.
