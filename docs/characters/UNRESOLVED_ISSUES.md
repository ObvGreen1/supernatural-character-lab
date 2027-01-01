# Unresolved Issues and Follow-up Actions

**Generated:** 2026-12-30  
**Collection state:** all 25 assets (31 variants) exist, pass the offline validator and were exercised in the in-game Character Lab run where recorded below. They are **not** marked Approved; the items below are the reasons and the follow-up required before final sign-off.

## 1. Blockbench desktop validation has not been run (blocking for 'Approved')

- **Issue:** ASSETS.md requires the model to open in Blockbench and asks for a Blockbench validation summary. Blockbench desktop is not installed in this environment and no supported headless validator was available.
- **Current mitigation:** strict JSON parsing, Blockbench 5.0 `free` format root/schema checks, full geometry / texture / rig validation and the `Model.java` loader mirror all pass (see `VALIDATION_SUMMARY.md`).
- **Action required:** open each `CHR-XXX/<variant>.bbmodel` in Blockbench desktop. Confirm no import errors, six groups with pivots, visible embedded texture, and a correct front view. Record results in `STATUS_TRACKER.md`; only then may an asset move from `Awaiting review` to `Approved`.
- **Affected:** all 25 assets / 31 variants. **Claim status:** Blockbench validation is NOT claimed.

## 2. Provisional designs awaiting reference confirmation

- **CHR-008 Constance Welch (Human, 1981):** PROVISIONAL OUTFIT: the Pilot presents Constance mainly as the Woman in White ghost; a clear full-body reference for her living-human clothing could not be verified. The cream button-front blouse, high-waisted rust-brown trousers and tan low-heeled shoes are a labelled provisional 1981 civilian design.
- **CHR-013 Rachel (Amy's Friend):** PROVISIONAL OUTFIT: a reliable full-body clothing reference could not be verified from the available Pilot material. The open teal zip hoodie, white tee, khaki trousers, light sneakers and long wavy reddish-brown hair are a clearly labelled provisional early-2000s civilian design.
- **CHR-017 Luis (Ghoul Costume):** PROVISIONAL GARMENT DETAILS: available references confirm the zombie / ghoul costume but not the exact garment cut. Green-grey makeup skin, dark sunken sockets, messy spiked dark hair, a ragged dark-brown torn jacket over a dirty off-white torn tee, ragged dark trousers and worn dark shoes are a clearly labelled provisional costume design.

These are labelled PROVISIONAL in the model metadata (`outfit`), README, REFERENCES and tracker. Replace with reference-verified designs once reliable Pilot frames are available; the rest of the technical pipeline can stay unchanged.

## 3. Interpretive designs that are not flagged provisional but are not frame-exact

- **CHR-003 John Winchester:** duster coat + henley are an interpretive practical-hunter outfit; John is only briefly seen in the Pilot flashback.
- **CHR-018 The Demon:** human-host representation and yellow eyes are reference-grounded, but the black jacket/shirt wardrobe is interpretive.
- **CHR-020 / 021 / 022 emergency personnel:** generic background roles; faces, badge shapes and exact equipment layouts are original designs without real-world department insignia.
- **CHR-023 civilians:** original background residents, not named Pilot characters.
- **CHR-024 divers:** 'two male sheriff's divers' is verified; wetsuit stripe colours, mask styles, snorkels, fin and tank colours are interpretive but intentionally distinct.
- **CHR-025 clerk variants:** the motel clerk is the Pilot character; the hotel clerk is an original design required by the brief. The cardigan outfit and the hotel clerk's shirt/tie are interpretive.
- **CHR-005 / 006 child and infant clothing:** colours, stripe/duck motifs and onesie print are stylised readings of brief Pilot flashback visibility.

## 4. Actor likeness and art-direction review

- Faces are original painted cube textures with small 3D nose/ear geometry; they convey age, build, hair, palette and expression but are not portraits.
- Human art-direction review is still pending; all assets are therefore `Awaiting review` even where every automated and in-game check passed.

## 5. Fixed-loader rendering limitations (no loader changes made)

- **Ghost translucency / glow (CHR-009, CHR-019):** the loader renders with `entityCutout` and opaque atlases; alpha-blended translucency, ghost glow or wet highlights are unavailable. Ghostliness is represented only by pale desaturated palettes, dark sockets, wet hair strands and ragged dress geometry/texture. Adding effects would require loader changes, which are out of scope.
- **Emissive / metallic / transparent materials:** not supported. Yellow demon eyes, badges, reflective stripes, radio LEDs and dive-mask lenses are painted values, not emissive or transparent surfaces.
- **Pose set:** the loader exposes only `idle` and `tpose` and poses only the six canonical groups. The offline 'demo stride' preview uses an offline-only pose function and is not claimable in-game. Extra joints (fingers, elbows, knees, jaw, cloth, tank hoses) are not independently poseable.
- **Cloth and equipment are rigid cubes:** skirts, coat tails, cardigan fronts, tank and hoses are attached to their body group and do not simulate secondary motion; extreme poses can produce intersections (e.g. long skirts vs. legs, pendant vs. head pitch).

## 6. Texture atlas resolution (256x256 vs. 64x64 default)

- ASSETS.md uses 64x64 as the default and allows larger resolutions when the loader supports them and extra detail is justified. The loader reads `resolution` and `uv_width`/`uv_height`; all 31 atlases are 256x256 opaque PNGs with per-face painted patches (faces, hair, fabric, leather, stitching, badges, prints).
- If a strict 64x64 maximum is required later, the generator must be re-tuned (texture scale 1.0 -> 0.25 or fewer patches); detail will drop. This is a conscious, documented trade-off, not an oversight.

## 7. Minor visual notes from review (non-blocking)

- **CHR-022 Paramedic:** the chest Star-of-Life patch is small and reads blocky at 256 px; the back emblem is clearer.
- **CHR-020 Firefighter:** cube-built helmet dome reads slightly shallow from some angles (rear brim and gold shield still make it recognisable).
- **CHR-023 female_01:** the beige cardigan back is visible beneath the auburn bob from the rear, as designed for an open cardigan.
- **CHR-024 divers:** masks cover the eye region, reducing face visibility compared with other assets.
- **CHR-012 Amy Hein:** the pentagram pendant follows the torso group, not the head/neck; head pitch can visually overlap it.
- **CHR-019 child_b:** floor-length skirt hides the legs in normal views and may intersect them in extreme leg poses.

## 8. Licensing and public distribution

- Supernatural characters and the Pilot are third-party intellectual property (Warner Bros. Television and related rights holders). These fan-made original assets are suitable for the private/internal project; public distribution needs a rights review.
- **CHR-007 Jessica Moore:** the cropped tee has a simplified original block-art motif referencing The Smurfs (trademark of IMPS / Peyo). Review before public distribution.
- **CHR-002 Sam Winchester / other tees:** any chest graphics are original abstract patterns; no third-party artwork is copied.
- No third-party reference images, episode frames, models or textures are bundled in the asset folders; all cube geometry and textures were generated procedurally for this project.

## 9. In-game validation scope

- Verified in the actual mod: all 31 variants load, texture, render with correct orientation, and respond to `tpose`; no 'Could not load' errors were logged.
- Not verified in-game: custom poses beyond `idle`/`tpose`, dynamic motion (walk/run/attack animations do not exist in the Character Lab), extreme-angle clipping, and performance with large numbers of entities spawned at once.
- Scope of the evidence: 20 screenshots (probe, default showcase, raised overview, six idle close-up rows and eleven T-pose close-up batches) at 854x480 with HUD visible. The specific observations below are carried over from the screenshot review:
  - In-game screenshots cover the front of every variant plus the four-row showcase grid; back and side details were reviewed only in the offline turnarounds and previews, not in dedicated in-game back views. The back-mounted dive tanks on CHR-024 are therefore visible only in the offline turnarounds, and the back emblems on CHR-022 were only reviewed offline.
  - Close-ups are 854x480 with the HUD visible, so small chest details (badges, nameplates, pentagram pendant, Star-of-Life patch, chest radio, hotel clerk name badge) read blockier in-game than in the 256 px offline previews.
  - CHR-019 child_b's floor-length skirt hides the legs in the in-game idle and T-pose views, as designed; leg clipping at extreme angles cannot be tested with the existing poses.

## 10. Summary of follow-up actions

1. Open all 31 `.bbmodel` files in Blockbench desktop and record pass/fail (blocks `Approved`).
2. Confirm or replace provisional designs for CHR-008, CHR-013, CHR-017 against high-resolution Pilot frames.
3. Human art review of all 25 assets (likeness, costume accuracy, palette) and any requested polish.
4. Decide whether 256x256 atlases are acceptable or a strict 64x64 budget is needed.
5. Legal/trademark review before any public distribution (Supernatural IP, Smurfs motif).
6. Re-run `tools/spchar/build.py`, sync into the game folder and re-run the gametest after any change.
