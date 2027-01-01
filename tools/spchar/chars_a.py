"""CHR-001..004: Dean (adult), Sam (adult), John, Mary."""
from __future__ import annotations

from art import P, cloth, denim, gradient, leather, metal, plaid, shade
from assemble import build
from base import Body
from common import (bare_legs, boot_colors, denim_legs, dress_shoe_colors, hand_sec, leg_face_set, male_adult,
                    male_broad, male_older, male_slim, male_tall, female_adult, female_petite, shade_paint,
                    shoe_colors, shorts_legs, sleeve_sec, sneaker_colors, trouser_legs, fabric)
from draw import (back_draw, circle, compose, draw_tee, fill, folds, hline, jacket_draw, logo_bands, logo_pentagram,
                  logo_smurfs, logo_star, make, nline, noise_region, side_draw, vline)
from draw2 import cardigan_draw, coat_skirt, gown_draw, gown_skirt, hoodie_strings, pajama_draw, uniform_shirt
from gear import add_belt_pouches_simple, add_cap, chain_draw
from paints import layer, plain_faces, simple_outer, tee_inner
from wardrobe import add_extra, add_skirt, sec


# ============================================================================ CHR-001
def dean() -> "Character":
    b = male_adult(chest_hw=4.28, chest_hd=2.25, waist_hw=3.82, waist_hd=2.05, shoulder_x=6.42, arm_w=4.0,
                   arm_d=4.08, leg_x=2.1, leg_w=3.95, leg_d=3.95, boot_top=5.7)
    skin_c = "#d49b76"
    look = {
        "skin": skin_c,
        "hair": {"base": "#6b5034", "light": "#a07a4e", "dark": "#3c2a1b", "brow": "#49341f", "style": "quiff",
                 "vol": 1.05},
        "hairstyle": "short dark-blond quiff, sideburns",
        "outfit": "dark-brown leather jacket (open, zip pockets, cuff bands) over grey crew-neck tee, blue jeans, "
                  "dark leather boots, brown belt",
        "face": {"iris": "#6d7d52", "iris_hi": "#93a374", "brow": "#4a3522", "brow_thick": 1, "brow_row": 5,
                 "brow_slant": 1, "eye_row": 6, "eye_h": 2, "mouth_row": 12, "smile": 0.3, "stubble": 0.42,
                 "stubble_c": "#59463a", "hollow": 0.25, "cleft": True, "age": 1, "lips": "#b47b67",
                 "lash": "#281d16", "lashes": 0.25, "blush": 0.0},
    }
    jeans_c = "#3b567c"
    jp = denim(jeans_c, key="dean_jeans")
    inner = tee_inner("#70726e", neck="crew", undershirt=skin_c, key="dean_tee")
    inner["front_lower"] = cloth("#656763", amp=3.2, weave=0.015, key="dean_tee_lower")
    inner["side_lower"] = inner["side"]
    inner["back_lower"] = make(cloth("#6b6d69", key="dean_teeb"), back_draw(yoke=None, center_seam=False, hem=False, folds_n=2), key="deantb")
    jacket_base = leather("#4b3020", amp=5.0, key="dean_jacket")
    tee_folds = folds(2, 0.12)
    outer = simple_outer(
        jacket_base,
        front=jacket_draw(inner="#6f716d", style="open", panel=5.0, lapel=True, pockets="zip", zipper=True,
                          trim="#93815e", draw_inner=tee_folds, yoke=True, hem=True),
        back=back_draw(yoke=4.5, center_seam=True, hem=True, folds_n=2),
        key="dean_outer", pad=0.38, bottom=14.0,
    )
    outfit = {
        "inner": inner,
        "outer": outer,
        "pelvis": {"front": jp, "back": denim(shade(jeans_c, 0.9), key="deanjb"),
                   "side": denim(shade(jeans_c, 1.05), key="deanjside"), "top": jp},
        "belt": {"color": "#2d2119", "buckle_color": "#b29a66", "half_width": 0.95},
        "collar": {"type": "jacket", "color": "#4b3020", "paint": leather("#4b3020", key="dean_collar")},
    }
    arms = {
        "mode": "long",
        "upper": sleeve_sec(leather("#4b3020", amp=5.0, key="dean_sleeve_u"),
                            outer=make(leather("#4b3020", key="dean_sleeve_uo"), side_draw(yoke=2.2, hem=False), key="deansu_o")),
        "lower": sleeve_sec(leather("#4b3020", amp=5.0, key="dean_sleeve_l")),
        "hand": hand_sec(skin_c),
        "cuff": sleeve_sec(leather("#3a2517", amp=4.0, key="dean_cuff")),
    }
    legs = denim_legs(b, jeans_c, boot_colors("#2b1d15", "#120f0d"), boot_top=5.7, key="dean_jeans")

    def after(ch, b, look):
        pass

    return build("CHR-001", "default", "Dean Winchester (Adult)", b, look, outfit, arms, legs, after)


# ============================================================================ CHR-002
def sam_adult() -> "Character":
    b = male_tall(torso_top=24.75, head_h=8.15, head_hd=3.95, hip_y=12.35, chest_hw=4.02, chest_hd=2.1,
                  waist_hw=3.6, waist_hd=1.95, shoulder_x=6.15, arm_w=3.7, arm_d=3.82, arm_len=15.1,
                  leg_x=2.02, leg_w=3.72, leg_d=3.8, boot_top=5.5, neck_hw=1.62)
    skin_c = "#dfb08c"
    look = {
        "skin": skin_c,
        "hair": {"base": "#5b3f29", "light": "#8c6540", "dark": "#34210f", "brow": "#3f2a19", "style": "long",
                 "length": 6.6, "fringe": "parted", "wave": 0.45, "front_locks": True, "siderow": True},
        "hairstyle": "shaggy shoulder-length brown hair, parted fringe framing the face",
        "outfit": "open dusty-blue overshirt with rolled sleeves and patch pockets over a light grey graphic tee, "
                  "dark blue jeans, brown boots",
        "face": {"iris": "#6a4d2f", "iris_hi": "#8d6d47", "brow": "#3f2a19", "brow_thick": 1, "brow_row": 5,
                 "brow_slant": 0, "eye_row": 6, "eye_h": 2, "mouth_row": 12, "smile": 0.55, "stubble": 0.14,
                 "stubble_c": "#6a5a4a", "hollow": 0.12, "age": 0, "lips": "#c28a73", "lip_hi": "#d49e88",
                 "lash": "#2c2018", "lashes": 0.20, "blush": 0.08, "nose_w": 0.74, "nose_h": 1.95, "nose_d": 0.52},
    }
    jeans_c = "#34496b"
    jp = denim(jeans_c, key="sam_jeans")
    inner = tee_inner("#e2e0d9", neck="crew", logo=logo_bands, undershirt=skin_c, key="sam_tee")
    inner["front_lower"] = cloth("#d8d6cf", amp=3.0, weave=0.015, key="sam_tee_lower")
    inner["back_lower"] = make(cloth("#dcdad3", key="sam_teeb"), back_draw(yoke=None, center_seam=False, hem=False, folds_n=2), key="samtb")
    shirt_base = cloth("#5d7488", amp=3.8, weave=0.035, key="sam_shirt")
    outer = simple_outer(
        shirt_base,
        front=jacket_draw(inner="#e2e0d9", style="open", panel=4.5, lapel=True, pockets="patch", zipper=False,
                          trim="#d5dde2", draw_inner=logo_bands, yoke=True, hem=True),
        back=back_draw(yoke=4.4, center_seam=True, hem=True, folds_n=2),
        key="sam_outer", pad=0.34, bottom=14.3,
    )
    outfit = {
        "inner": inner, "outer": outer,
        "pelvis": {"front": jp, "back": denim(shade(jeans_c, 0.9), key="samjb"),
                   "side": denim(shade(jeans_c, 1.05), key="samjs"), "top": jp},
        "belt": {"color": "#2d2520", "buckle_color": "#a89670", "half_width": 0.9},
        "collar": {"type": "shirt", "color": "#5d7488"},
    }
    fore = sleeve_sec(gradient(shade(skin_c, 1.0), shade(skin_c, 0.9), amp=1.8, key="sam_forearm"))
    arms = {
        "mode": "rolled",
        "upper": sleeve_sec(cloth("#5d7488", amp=3.8, weave=0.035, key="sam_sleeve_u")),
        "lower": fore,
        "hand": hand_sec(skin_c),
        "cuff": sleeve_sec(cloth(shade("#5d7488", 1.15), amp=3.4, weave=0.035, key="sam_cuff")),
    }
    legs = denim_legs(b, jeans_c, boot_colors("#4a3727", "#1a1512"), boot_top=5.5, key="sam_jeans")
    return build("CHR-002", "default", "Sam Winchester (Adult)", b, look, outfit, arms, legs)


# ============================================================================ CHR-003
def john() -> "Character":
    b = male_adult(torso_top=24.0, chest_hw=4.28, chest_hd=2.3, waist_hw=3.98, waist_hd=2.18, shoulder_x=6.42,
                   arm_w=4.0, arm_d=4.1, leg_x=2.12, leg_w=4.0, leg_d=4.0, boot_top=5.65)
    skin_c = "#c68f6d"
    look = {
        "skin": skin_c,
        "hair": {"base": "#35281e", "light": "#5b4733", "dark": "#1c1510", "brow": "#2a1f17", "style": "crop",
                 "vol": 0.85},
        "hairstyle": "short dark receding crop",
        "outfit": "long dark-brown duster coat worn open over an olive-grey henley, dark jeans, practical brown boots, "
                  "belt",
        "face": {"iris": "#5c5038", "iris_hi": "#7f7150", "brow": "#2c2118", "brow_thick": 1, "brow_row": 5,
                 "brow_slant": 1, "eye_row": 6, "eye_h": 2, "mouth_row": 12, "smile": -0.45, "mouth_w": 3,
                 "stubble": 0.52, "stubble_c": "#4c4038", "hollow": 0.38, "age": 3, "lips": "#a06a57",
                 "lash": "#231a15", "lashes": 0.25, "blush": 0.0, "nose_w": 0.78, "nose_h": 1.95, "nose_d": 0.6},
    }

    def henley(arr, w, h, rng):
        fill(arr, 7.25, 2.2, 8.75, 6.2, "#000000", 0.16)
        nline(arr, 8.75, 2.4, 8.75, 6.1, "#000000", 0.42, 0.26)
        nline(arr, 7.25, 2.4, 7.25, 6.1, "#ffffff", 0.08, 0.22)
        for y in (3.2, 4.3, 5.4):
            circle(arr, 8.0, y, 0.34, "#000000", 0.45)
            circle(arr, 7.92, y, 0.19, "#d8d2c2", 0.9)
        return arr

    coat_base = cloth("#3b332c", amp=4.2, weave=0.025, key="john_coat")
    inner = tee_inner("#777564", neck="crew", logo=henley, undershirt=skin_c, key="john_henley")
    inner["front_lower"] = cloth("#6d6b5b", amp=3.2, weave=0.02, key="john_hl")
    inner["back_lower"] = make(cloth("#6f6d5d", key="john_hb"), back_draw(yoke=None, center_seam=False, hem=False, folds_n=2), key="johnhb")
    outer = simple_outer(
        coat_base,
        front=jacket_draw(inner="#6f6e5d", style="open", panel=4.6, lapel=True, pockets="slash", zipper=False,
                          trim="#8d7c62", draw_inner=henley, yoke=True, hem=True),
        back=back_draw(yoke=4.6, center_seam=True, hem=True, folds_n=3),
        key="john_outer", pad=0.38, bottom=14.1,
    )
    outfit = {
        "inner": inner, "outer": outer,
        "pelvis": {"front": denim("#2f3c50", key="johnjp"), "back": denim("#2a3547", key="johnjb"),
                   "side": denim("#334156", key="johnjs"), "top": denim("#2f3c50", key="johnjt")},
        "belt": {"color": "#2a211b", "buckle_color": "#9c8a68", "half_width": 0.95},
        "collar": {"type": "coat", "color": "#3b332c", "paint": cloth("#3b332c", amp=4.2, weave=0.025, key="john_collar")},
    }
    arms = {
        "mode": "long",
        "upper": sleeve_sec(cloth("#3b332c", amp=4.2, weave=0.025, key="john_sleeve_u"),
                            outer=make(cloth("#3b332c", key="john_sleeve_uo"), side_draw(yoke=2.0, hem=False), key="johnsu")),
        "lower": sleeve_sec(cloth("#3b332c", amp=4.0, weave=0.025, key="john_sleeve_l")),
        "hand": hand_sec(skin_c),
        "cuff": sleeve_sec(cloth(shade("#3b332c", 0.82), amp=3.5, key="john_cuff")),
    }
    legs = denim_legs(b, "#2f3c50", boot_colors("#2e2018", "#120f0d"), boot_top=5.65, key="john_jeans")

    def after(ch, b, look):
        add_skirt(ch, b, "coat_tail", 8.35, 14.28, b.chest_hw + 0.38, b.chest_hd + 0.38,
                  front=make(coat_base, coat_skirt(style="open", inner="#334255", button_col="#8d7c62", hem_band=True, key="ct"), key="john_tail_f"),
                  back=make(coat_base, coat_skirt(style="plain", hem_band=True, slit_back=2.2, key="ctb"), key="john_tail_b"),
                  side=make(coat_base, side_draw(yoke=None, hem=True), key="john_tail_s"))

    return build("CHR-003", "default", "John Winchester", b, look, outfit, arms, legs, after)


# ============================================================================ CHR-004
def mary() -> "Character":
    b = female_adult(torso_top=23.8, head_h=7.75, hip_y=12.3, chest_hw=3.72, waist_hw=3.16, waist_hd=1.86,
                     shoulder_x=5.72, arm_w=3.3, arm_d=3.45, arm_len=14.2, leg_x=1.84, leg_w=3.5)
    skin_c = "#e4b89d"
    look = {
        "skin": skin_c,
        "hair": {"base": "#d6ad66", "light": "#f2d898", "dark": "#a0783e", "brow": "#9a7845", "style": "long",
                 "length": 8.2, "fringe": "parted", "wave": 0.55, "front_locks": True, "siderow": True},
        "hairstyle": "long wavy light-blond hair falling over the shoulders",
        "outfit": "long loose cream-white nightgown with round lace neckline, puff sleeves, gathered flowing skirt, barefoot",
        "face": {"iris": "#6d89a3", "iris_hi": "#96b4cd", "brow": "#9a7845", "brow_thick": 1, "brow_row": 5,
                 "brow_slant": -1, "eye_row": 6, "eye_h": 2, "mouth_row": 12, "smile": 0.45, "mouth_w": 3,
                 "stubble": 0.0, "hollow": 0.14, "age": 0, "lips": "#c68079", "lip_hi": "#dc9a92", "lash": "#4b3520",
                 "lashes": 0.65, "blush": 0.28, "blush_c": "#de9688", "nose_w": 0.52, "nose_h": 1.25, "nose_d": 0.36,
                 "catchlight": True},
    }
    gown_base = cloth("#eae3d5", amp=3.0, weave=0.035, top=0.04, bottom=-0.06, key="mary_gown")
    gown_side_base = cloth("#e4ddcf", amp=3.0, weave=0.035, key="mary_gown_side")
    inner = {
        "front": make(gown_base, gown_draw(style="cream", neck="round", ribbon=None, lace=True, fold_n=4), key="mary_gown_f"),
        "back": make(gown_base, back_draw(yoke=None, center_seam=False, hem=False, folds_n=4), key="mary_gown_b"),
        "side": make(gown_side_base, side_draw(yoke=None, hem=False, seam_x=4.0), key="mary_gown_s"),
        "top": cloth("#efe9dd", key="mary_gown_t"),
        "front_lower": make(gown_base, compose(folds(3, 0.14), lambda a, w, h, r: circle_wrap(a)), key="mary_gown_fl"),
        "back_lower": make(gown_base, back_draw(yoke=None, center_seam=False, hem=False, folds_n=3), key="mary_gown_bl"),
        "side_lower": make(gown_side_base, compose(folds(1, 0.12)), key="mary_gown_sl"),
    }
    outfit = {"inner": inner, "pelvis": {"front": gown_base, "back": gown_base, "side": gown_side_base, "top": gown_base}}
    arm_cloth = cloth("#eae3d5", amp=3.0, weave=0.035, key="mary_sleeve")
    arms = {
        "mode": "puff",
        "upper": sleeve_sec(arm_cloth),
        "lower": sleeve_sec(cloth("#e6dfd1", amp=3.0, weave=0.035, key="mary_sleeve_l")),
        "hand": hand_sec(skin_c),
        "cuff": sleeve_sec(make(cloth("#f2eee4", amp=2.2, key="mary_cuff_b"), folds(3, 0.10)), top=cloth("#f2eee4")),
    }
    legs = bare_legs(b, skin_c)
    sk1 = cloth("#eae3d5", amp=3.0, weave=0.035, key="mary_sk1")
    sk2 = cloth("#e7e0d2", amp=3.0, weave=0.035, key="mary_sk2")

    def after(ch, b, look):
        hw1, hd1 = b.waist_hw + 0.72, b.waist_hd + 0.74
        add_skirt(ch, b, "gown_skirt_upper", 7.85, 13.55, hw1, hd1,
                  front=make(sk1, gown_skirt(style="cream", tiered=True, tear=0.0, lace_edge=False, fold_n=4), key="ms1f"),
                  back=make(sk1, compose(back_draw(yoke=None, center_seam=False, hem=False, folds_n=4)), key="ms1b"),
                  side=make(gown_side_base, folds(2, 0.12), key="ms1s"),
                  bottom=cloth("#cfc8ba", key="msbottom"))
        hw2, hd2 = b.waist_hw + 1.38, b.waist_hd + 1.38
        add_skirt(ch, b, "gown_skirt_lower", 2.35, 8.2, hw2, hd2,
                  front=make(sk2, gown_skirt(style="cream", tiered=True, tear=0.0, lace_edge=True, fold_n=5), key="ms2f"),
                  back=make(sk2, compose(folds(4, 0.14)), key="ms2b"),
                  side=make(sk2, folds(3, 0.14), key="ms2s"),
                  bottom=cloth("#c8c1b4", key="ms2bottom"))

    return build("CHR-004", "default", "Mary Winchester", b, look, outfit, arms, legs, after)


def circle_wrap(a):
    return a


BUILDERS = {
    "CHR-001:default": dean,
    "CHR-002:default": sam_adult,
    "CHR-003:default": john,
    "CHR-004:default": mary,
}
