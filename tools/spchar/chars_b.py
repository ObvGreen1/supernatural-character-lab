"""CHR-005..013: child Dean, infant Sam, Jessica, Constance, Woman in White, Joseph, Troy, Amy, Rachel."""
from __future__ import annotations

import numpy as np

from art import cloth, denim, gradient, leather, metal, shade
from assemble import build
from base import Body
from common import (bare_legs, boot_colors, denim_legs, dress_shoe_colors, fabric, female_adult, female_curvy,
                    female_petite, hand_sec, male_adult, male_older, matching_arms, pelvis_faces, plain_tee,
                    shade_paint, shoe_colors, shorts_legs, sleeve_sec, sneaker_colors, trouser_legs,
                    child_body, infant_body)
from draw import (back_draw, circle, compose, draw_tee, fill, folds, hline, jacket_draw, make, nline, side_draw,
                  vline)
from draw2 import (cardigan_draw, collar_wings, gown_draw, gown_skirt, hoodie_strings, onesie_draw, tank_draw)
from gear import add_pentagram_necklace, chain_draw
from paints import layer, plain_faces, simple_outer, tee_inner
from wardrobe import add_extra, add_skirt, sec


# ============================================================================ CHR-005
def child_dean() -> "Character":
    b = child_body(age=4, boot_top=3.3)
    skin_c = "#e0b08d"
    look = {
        "skin": skin_c,
        "hair": {"base": "#8a6238", "light": "#b98e58", "dark": "#5c3f22", "brow": "#6f4f2c", "style": "quiff",
                 "vol": 0.78},
        "hairstyle": "short light-brown boy's hair with a soft quiff",
        "outfit": "rust-orange striped-sleeve kid tee, blue jeans, white sneakers (casual play clothes)",
        "face": {"iris": "#6d7d52", "iris_hi": "#93a374", "brow": "#6f4f2c", "brow_thick": 1, "brow_row": 5,
                 "brow_slant": 0, "eye_row": 6, "eye_h": 2, "mouth_row": 12, "smile": 0.6, "mouth_w": 2,
                 "stubble": 0.0, "hollow": 0.0, "age": 0, "lips": "#c98274", "lip_hi": "#db9a8c", "lash": "#3a2a1e",
                 "lashes": 0.25, "blush": 0.28, "blush_c": "#e39a86", "nose_w": 0.55, "nose_h": 0.95, "nose_d": 0.34,
                 "nose_y": 0.49, "catchlight": True},
    }

    def kid_logo(arr, w, h, rng):
        fill(arr, 4.4, 6.0, 11.6, 7.1, "#f0e6cf", 0.92)
        fill(arr, 4.4, 7.8, 11.6, 8.7, "#2c3e66", 0.9)
        fill(arr, 7.0, 5.1, 9.0, 6.0, "#f0e6cf", 0.9)
        return arr

    inner = tee_inner("#b5532f", neck="crew", logo=kid_logo, undershirt=skin_c, key="cdean_tee")
    lc = cloth(shade("#b5532f", 0.94), amp=3.2, weave=0.015, key="cdean_tl")
    inner["front_lower"] = make(lc, folds(2, 0.10), key="cdean_fl")
    inner["back_lower"] = make(cloth(shade("#b5532f", 0.9), key="cdean_bl"), back_draw(yoke=None, center_seam=False, hem=False, folds_n=2), key="cdean_bl2")
    inner["side_lower"] = cloth(shade("#b5532f", 0.86), amp=3.0, key="cdean_sl")
    jeans_c = "#3e5a80"
    sleeves = sleeve_sec(make(cloth("#b5532f", amp=3.2, weave=0.015, key="cdean_sl_u"),
                              lambda a, w, h, r: (fill(a, 0.0, 10.5, 16.0, 12.0, "#f0e6cf", 0.88),
                                                  fill(a, 0.0, 13.2, 16.0, 14.6, "#2c3e66", 0.88), a)[2],
                              key="cdean_sl_u2"))
    arms = {"mode": "short", "upper": sleeves, "lower": sleeve_sec(shade_paint(skin_c, 1.0, "cdean_fore")),
            "hand": hand_sec(skin_c)}
    legs = denim_legs(b, jeans_c, sneaker_colors("#ebe8e0", "#c6c2b8", accent="#2f4a78"), boot_top=3.3,
                      key="cdean_jeans")
    outfit = {"inner": inner, "pelvis": pelvis_faces(jeans_c, "denim", key="cdean_pelvis")}
    return build("CHR-005", "default", "Dean Winchester (Child, ~4)", b, look, outfit, arms, legs)


# ============================================================================ CHR-006
def infant_sam() -> "Character":
    b = infant_body()
    skin_c = "#e3b696"
    look = {
        "skin": skin_c,
        "hair": {"base": "#8a6a45", "light": "#b08c60", "dark": "#5f472c", "brow": "#8a6a45", "style": "fringe",
                 "vol": 0.42},
        "hairstyle": "fine baby hair, light brown, swept to the side",
        "outfit": "pale-blue footed sleep-and-play onesie with envelope neck, snap crotch and duck/star motif",
        "face": {"iris": "#5b7fa6", "iris_hi": "#86a9c9", "brow": "#8a6a45", "brow_thick": 1, "brow_row": 4,
                 "brow_slant": 0, "eye_row": 6, "eye_h": 2, "mouth_row": 12, "smile": 0.55, "mouth_w": 2,
                 "stubble": 0.0, "hollow": 0.0, "age": 0, "lips": "#cf8d84", "lip_hi": "#e2a69d", "lash": "#7a5a3a",
                 "lashes": 0.2, "blush": 0.34, "blush_c": "#e5988a", "nose_w": 0.42, "nose_h": 0.7, "nose_d": 0.26,
                 "nose_y": 0.47, "catchlight": True},
    }
    onesie_c = "#cfdcec"
    base = cloth(onesie_c, amp=3.0, weave=0.015, key="sam_onesie")
    front = make(base, onesie_draw(base=onesie_c, trim="#8fa9c4", motif="duck", snap=True), key="sam_onesie_f")
    back = make(cloth(shade(onesie_c, 0.94), key="sam_onesie_b"), back_draw(yoke=None, center_seam=False, hem=False, folds_n=2), key="sam_onesie_b2")
    side = make(cloth(shade(onesie_c, 0.9), key="sam_onesie_s"), side_draw(yoke=None, hem=False, seam_x=4.0), key="sam_onesie_s2")
    inner = {"front": front, "back": back, "side": side, "top": cloth("#dbe6f2", key="sam_onesie_t")}
    suit_faces = make(cloth(shade(onesie_c, 0.97), amp=3.0, weave=0.015, key="sam_suit"), folds(1, 0.10), key="sam_suit_f")
    foot_p = cloth("#dbe5f1", amp=3.0, key="sam_sleeper_foot")
    legs = {"kind": "sleeper", "suit": suit_faces, "foot": foot_p, "sole": "#9fb0c2"}
    outfit = {"inner": inner, "pelvis": {"front": make(base, onesie_draw(base=onesie_c, trim="#8fa9c4", motif=None, snap=True), key="sam_onesie_pf"),
                                          "back": cloth(shade(onesie_c, 0.95), amp=3.0, key="sam_onesie_pb"),
                                          "side": cloth(shade(onesie_c, 0.9), amp=3.0, key="sam_onesie_ps"),
                                          "top": cloth(onesie_c, key="sam_onesie_pt")}}
    arms = {"mode": "long", "upper": sleeve_sec(cloth(onesie_c, amp=3.0, key="sam_sl_u")),
            "lower": sleeve_sec(cloth(shade(onesie_c, 0.96), amp=3.0, key="sam_sl_l")),
            "hand": hand_sec(skin_c), "cuff": sleeve_sec(cloth("#8fa9c4", amp=2.5, key="sam_sl_c"))}
    return build("CHR-006", "default", "Sam Winchester (Infant)", b, look, outfit, arms, legs)


# ============================================================================ CHR-007
def jessica() -> "Character":
    b = female_adult(chest_hw=3.8, chest_hd=2.1, waist_hw=3.28, waist_hd=1.9, hip_y=12.3, torso_top=23.8,
                     shoulder_x=5.8, arm_w=3.35, leg_x=1.86, leg_w=3.55)
    skin_c = "#d8a37e"
    look = {
        "skin": skin_c,
        "hair": {"base": "#3a281c", "light": "#5e432c", "dark": "#1f140d", "brow": "#2a1c12", "style": "long",
                 "length": 8.3, "fringe": "parted", "wave": 0.5, "front_locks": True, "siderow": True},
        "hairstyle": "long dark-brown hair, slightly wavy, parted fringe",
        "outfit": "cropped light-blue Smurfs graphic tee (bare midriff), very short white shorts, barefoot",
        "face": {"iris": "#5a4630", "iris_hi": "#86694a", "brow": "#2a1c12", "brow_thick": 1, "brow_row": 5,
                 "brow_slant": -1, "eye_row": 6, "eye_h": 2, "mouth_row": 12, "smile": 0.65, "mouth_w": 3,
                 "teeth": True, "stubble": 0.0, "hollow": 0.14, "age": 0, "lips": "#c67e74", "lip_hi": "#de9a8e",
                 "lash": "#1f1712", "lashes": 0.7, "blush": 0.26, "blush_c": "#dd9384", "nose_w": 0.5, "nose_h": 1.2,
                 "nose_d": 0.34, "catchlight": True},
    }
    tee_c = "#79b0d8"
    tee_base = cloth(tee_c, amp=3.2, weave=0.02, key="jess_tee")
    front = make(tee_base, compose(draw_tee(neck="scoop", undershirt=skin_c, draw_logo=None, hem=False, key="jess_tee_d"),
                                   lambda a, w, h, r: logo_smurfs_r(a, w, h, r)), key="jess_tee_f")
    front_l = make(cloth(shade(tee_c, 0.94), amp=3.2, weave=0.02, key="jess_tee_l"),
                   lambda a, w, h, r: (folds(2, 0.10)(a, w, h, r), hline(a, 15.25, "#000000", 0.32, thick=0.32),
                                       hline(a, 14.8, "#ffffff", 0.12, thick=0.2), a)[3], key="jess_tee_fl")
    back = make(cloth(shade(tee_c, 0.96), key="jess_tee_b"), back_draw(yoke=None, center_seam=False, hem=False, folds_n=2), key="jess_tee_b2")
    inner = {"front": front, "back": back, "side": make(cloth(shade(tee_c, 0.9), key="jess_ts"), side_draw(yoke=None, hem=False, seam_x=4.0), key="jess_ts2"),
             "top": cloth(tee_c, key="jess_tt"), "front_lower": front_l, "back_lower": back, "side_lower": cloth(shade(tee_c, 0.86), key="jess_tsl")}
    skin_mid = shade_paint(skin_c, 1.0, "jess_mid")
    mid = {"front": skin_mid, "back": shade_paint(skin_c, 0.95, "jess_midb"), "side": shade_paint(skin_c, 0.92, "jess_mids")}
    shorts_c = "#e8e4da"
    outfit = {"inner": inner, "crop_y": 18.2, "midriff_top": 19.35, "midriff": mid,
              "pelvis": pelvis_faces(shorts_c, "denim", key="jess_shorts")}
    arms = {"mode": "short", "upper": sleeve_sec(cloth(tee_c, amp=3.2, weave=0.02, key="jess_sl_u")),
            "lower": sleeve_sec(skin_mid), "hand": hand_sec(skin_c)}
    legs = shorts_legs(b, color=shorts_c, skin_c=skin_c, short_len=2.45, material="denim", key="jess_shorts")
    return build("CHR-007", "default", "Jessica Moore", b, look, outfit, arms, legs)


def logo_smurfs_r(arr, w, h, rng):
    from draw import logo_smurfs
    return logo_smurfs(arr, w, h, rng)


# ============================================================================ CHR-008
def constance_human() -> "Character":
    b = female_adult(chest_hw=3.74, chest_hd=2.06, waist_hw=3.2, waist_hd=1.86, hip_y=12.3, torso_top=23.85,
                     shoulder_x=5.76, arm_w=3.3, arm_d=3.45, leg_x=1.84, leg_w=3.5, boot_top=5.0)
    skin_c = "#c69a76"
    look = {
        "skin": skin_c,
        "hair": {"base": "#1c1614", "light": "#3a2f2a", "dark": "#0c0908", "brow": "#1c1512", "style": "long",
                 "length": 8.8, "fringe": "parted", "wave": 0.3, "front_locks": True, "siderow": True},
        "hairstyle": "long black hair, softly feathered 1981 blow-dry",
        "outfit": "PROVISIONAL 1981 civilian: cream button-front blouse with pointed collar tucked into high-waisted "
                  "rust-brown trousers, tan low-heeled shoes",
        "face": {"iris": "#4a3524", "iris_hi": "#73583f", "brow": "#1c1512", "brow_thick": 1, "brow_row": 5,
                 "brow_slant": -1, "eye_row": 6, "eye_h": 2, "mouth_row": 12, "smile": 0.35, "mouth_w": 3,
                 "stubble": 0.0, "hollow": 0.16, "age": 0, "lips": "#b06e62", "lip_hi": "#c9877b", "lash": "#15100d",
                 "lashes": 0.65, "blush": 0.16, "blush_c": "#c1836f", "nose_w": 0.55, "nose_h": 1.3, "nose_d": 0.36,
                 "catchlight": True},
    }
    blouse_c = "#e6d2b4"
    blouse_base = cloth(blouse_c, amp=3.0, weave=0.02, key="con_blouse")
    blouse_front = make(blouse_base, compose(
        jacket_draw(inner=skin_c, style="button", panel=3.6, lapel=False, pockets=None, zipper=False, trim="#c9b596",
                    buttons=4, button_color="#d9c9ac", v_depth=2.9, yoke=False, hem=False),
        lambda a, w, h, r: (folds(2, 0.10)(a, w, h, r), collar_wings(a, blouse_c, wing_col=shade(blouse_c, 0.9), inner=skin_c), a)[2],
    ), key="con_blouse_f")
    inner = {"front": blouse_front,
             "back": make(cloth(shade(blouse_c, 0.96), key="con_bb"), back_draw(yoke=4.4, center_seam=True, hem=False, folds_n=2), key="con_bb2"),
             "side": make(cloth(shade(blouse_c, 0.92), key="con_bs"), side_draw(yoke=None, hem=False, seam_x=4.0), key="con_bs2"),
             "top": cloth(blouse_c, key="con_bt")}
    trouser_c = "#7a4b32"
    outfit = {"inner": inner, "pelvis": pelvis_faces(trouser_c, "cloth", key="con_pelvis", weave=0.02),
              "belt": {"color": "#3b2418", "half_width": 0.8, "buckle_color": "#b99b62"},
              "collar": {"type": "shirt", "color": blouse_c, "paint": cloth(blouse_c, amp=2.6, weave=0.02, key="con_collar")}}
    arms = matching_arms(blouse_c, skin_c, key="con_sleeve", weave=0.02, cuff=shade(blouse_c, 0.9))
    legs = trouser_legs(b, trouser_c, {"kind": "dress", "boot": "#8a5a36", "sole": "#3a2416"}, boot_top=5.0,
                        key="con_trousers", weave=0.02)
    return build("CHR-008", "default", "Constance Welch (Human, 1981)", b, look, outfit, arms, legs)


# ============================================================================ CHR-009
def woman_in_white() -> "Character":
    b = female_adult(chest_hw=3.76, chest_hd=2.08, waist_hw=3.12, waist_hd=1.84, hip_y=12.3, torso_top=23.8,
                     shoulder_x=5.74, arm_w=3.26, arm_d=3.42, arm_len=14.25, leg_x=1.84, leg_w=3.46)
    skin_c = "#c8d2d7"
    dark_socket = []
    for sx in (2, 3, 4, 5, 10, 11, 12, 13):
        dark_socket.append((sx, 7, "#3a3d47", 0.42))
    for sx in (1, 6, 9, 14):
        dark_socket.append((sx, 8, "#444854", 0.32))
    look = {
        "skin": skin_c,
        "hair": {"base": "#16151a", "light": "#2e3138", "dark": "#09080b", "brow": "#15141a", "style": "long",
                 "length": 9.4, "fringe": "curtain", "wave": 0.75, "front_locks": True, "siderow": True},
        "hairstyle": "long wet black hair, centre-parted, hanging past the shoulders",
        "outfit": "torn, low-cut long white tiered dress with ragged wet hem, barefoot",
        "face": {"iris": "#2b3038", "iris_hi": "#4a5058", "brow": "#15141a", "brow_thick": 1, "brow_row": 5,
                 "brow_slant": -1, "eye_row": 6, "eye_h": 2, "mouth_row": 12, "smile": -0.35, "mouth_w": 3,
                 "stubble": 0.0, "hollow": 0.5, "age": 1, "lips": "#8a8a9c", "lip_hi": "#a3a3b4", "lash": "#0e0d12",
                 "lashes": 0.55, "blush": 0.0, "nose_w": 0.52, "nose_h": 1.3, "nose_d": 0.36, "marks": dark_socket,
                 "catchlight": False, "sclera": "#c9cfd6"},
    }
    g_c = "#dfe6e8"
    gown_base = cloth(g_c, amp=3.0, weave=0.012, key="wiw_gown")
    gown_side_base = cloth(shade(g_c, 0.95), amp=3.0, weave=0.012, key="wiw_gown_s")
    inner = {
        "front": make(gown_base, gown_draw(style="ghost_white", neck="v", ribbon=None, lace=False, tear=0.5, fold_n=4,
                                           skin_hex=skin_c), key="wiw_gown_f"),
        "back": make(gown_base, back_draw(yoke=None, center_seam=False, hem=False, folds_n=4), key="wiw_gown_b"),
        "side": make(gown_side_base, side_draw(yoke=None, hem=False, seam_x=4.0), key="wiw_gown_sd"),
        "top": cloth(shade(g_c, 1.02), key="wiw_gown_t"),
        "front_lower": make(gown_base, compose(folds(3, 0.15), gown_draw(style="ghost_white", neck="v", lace=False,
                                                                        tear=0.6, fold_n=3, skin_hex=skin_c)), key="wiw_gown_fl"),
        "back_lower": make(gown_base, back_draw(yoke=None, center_seam=False, hem=False, folds_n=3), key="wiw_gown_bl"),
        "side_lower": make(gown_side_base, folds(1, 0.12), key="wiw_gown_sl"),
    }
    outfit = {"inner": inner, "pelvis": {"front": gown_base, "back": gown_base, "side": gown_side_base, "top": gown_base}}
    arm_c = cloth(g_c, amp=3.0, weave=0.012, key="wiw_sleeve")
    arms = {"mode": "long", "upper": sleeve_sec(arm_c), "lower": sleeve_sec(cloth(shade(g_c, 0.97), amp=3.0, key="wiw_sleeve_l")),
            "hand": hand_sec(skin_c), "cuff": sleeve_sec(make(cloth(shade(g_c, 0.99), amp=2.6, key="wiw_cuff"), folds(3, 0.14)),
                                                          top=cloth(shade(g_c, 1.02), key="wiw_cuff_t"))}
    legs = bare_legs(b, skin_c)
    sk1 = cloth(shade(g_c, 0.98), amp=3.0, weave=0.012, key="wiw_sk1")
    sk2 = cloth(shade(g_c, 0.96), amp=3.0, weave=0.012, key="wiw_sk2")

    def after(ch, b, look):
        hw1, hd1 = b.waist_hw + 0.74, b.waist_hd + 0.76
        add_skirt(ch, b, "dress_skirt_upper", 7.9, 13.55, hw1, hd1,
                  front=make(sk1, gown_skirt(style="ghost_white", tiered=True, tear=0.45, lace_edge=False, fold_n=4), key="wiw_s1f"),
                  back=make(sk1, compose(folds(4, 0.15), gown_skirt(style="ghost_white", tiered=True, tear=0.6, lace_edge=False, fold_n=3)), key="wiw_s1b"),
                  side=make(gown_side_base, folds(2, 0.12), key="wiw_s1s"),
                  bottom=cloth("#7d8a92", key="wiw_s1bot"))
        hw2, hd2 = b.waist_hw + 1.42, b.waist_hd + 1.42
        add_skirt(ch, b, "dress_skirt_lower", 2.15, 8.25, hw2, hd2,
                  front=make(sk2, gown_skirt(style="ghost_white", tiered=True, tear=1.0, lace_edge=False, fold_n=5), key="wiw_s2f"),
                  back=make(sk2, compose(folds(4, 0.15), gown_skirt(style="ghost_white", tiered=True, tear=1.2, lace_edge=False, fold_n=4)), key="wiw_s2b"),
                  side=make(sk2, compose(folds(3, 0.14), gown_skirt(style="ghost_white", tiered=True, tear=1.0, lace_edge=False, fold_n=2)), key="wiw_s2s"),
                  bottom=cloth("#6f7c85", key="wiw_s2bot"))
        # long wet strands of hair escaping over the front of the dress
        wet = make(cloth("#1a1a20", amp=3.0, key="wiw_wet"), folds(2, 0.3), key="wiw_wet2")
        for s in (1, -1):
            from base import mr, sfx
            lo, hi = mr(s, b.chest_hw * 0.42, b.chest_hw * 0.42 + 1.05)
            ch.cube(f"wet_hair_strand{sfx(s)}", "head", (lo, b.torso_top - 5.6, -(b.chest_hd + 0.62)),
                    (hi, b.torso_top + 1.2, -(b.chest_hd + 0.1)), all=wet, north=wet, down=wet)

    return build("CHR-009", "default", "Woman in White", b, look, outfit, arms, legs, after)


# ============================================================================ CHR-010
def joseph_welch() -> "Character":
    b = male_older(chest_hw=4.18, chest_hd=2.28, waist_hw=4.02, waist_hd=2.2, shoulder_x=6.32, arm_w=3.9,
                   leg_x=2.08, leg_w=3.9, head_hw=4.02, head_h=7.9, boot_top=5.25)
    skin_c = "#d2a383"
    look = {
        "skin": skin_c,
        "hair": {"base": "#8a8a86", "light": "#b9b9b4", "dark": "#5a5a57", "brow": "#77776f", "style": "crop",
                 "vol": 0.62},
        "hairstyle": "short greying hair, receding hairline",
        "outfit": "unbuttoned tan knit cardigan over a pale blue-grey collared shirt, brown slacks, dark brown loafers",
        "face": {"iris": "#6f7f8a", "iris_hi": "#96a8b3", "brow": "#77776f", "brow_thick": 1, "brow_row": 5,
                 "brow_slant": -1, "eye_row": 6, "eye_h": 2, "mouth_row": 12, "smile": -0.35, "mouth_w": 3,
                 "stubble": 0.22, "stubble_c": "#8a8078", "hollow": 0.42, "age": 3, "lips": "#a87868", "lip_hi": "#bd8e7c",
                 "lash": "#5a5148", "lashes": 0.2, "blush": 0.0, "nose_w": 0.76, "nose_h": 1.9, "nose_d": 0.6},
    }
    shirt_c = "#c7d2dc"
    shirt_base = cloth(shirt_c, amp=3.0, weave=0.02, key="jos_shirt")

    def shirt_inner(arr, w, h, rng):
        folds(2, 0.10)(arr, w, h, rng)
        fill(arr, 7.3, 3.0, 8.7, 16.0, "#000000", 0.10)
        nline(arr, 8.7, 3.2, 8.7, 15.9, "#000000", 0.36, 0.2)
        for y in (4.2, 6.6, 9.0, 11.4, 13.8):
            circle(arr, 8.0, y, 0.34, "#000000", 0.42)
            circle(arr, 7.92, y, 0.19, "#e6e9ec", 0.9)
        collar_wings(arr, shirt_c, wing_col=shade(shirt_c, 0.88), inner="#c9a78e")
        return arr

    inner = {"front": make(shirt_base, shirt_inner, key="jos_sf"),
             "back": make(shirt_base, back_draw(yoke=4.4, center_seam=True, hem=False, folds_n=2), key="jos_sb"),
             "side": make(cloth(shade(shirt_c, 0.93), key="jos_ss"), side_draw(yoke=None, hem=False, seam_x=4.0), key="jos_ss2"),
             "top": cloth(shirt_c, key="jos_st")}
    card_c = "#8d7a5b"
    card_base = cloth(card_c, amp=3.8, weave=0.02, key="jos_card")
    card_front = cardigan_draw(inner="#c7d2dc", panel=4.4, buttons=5, button_col="#4a3626", draw_inner=shirt_inner,
                               knit="#3a2f22")

    def card_back(arr, w, h, rng):
        folds(2, 0.12)(arr, w, h, rng)
        for x in np.arange(1.0, 16.0, 1.15):
            vline(arr, x, "#000000", 0.16, 1.0, 15.2, thick=0.26)
            vline(arr, x + 0.55, "#ffffff", 0.05, 1.2, 15.0, thick=0.16)
        fill(arr, 0.0, 14.2, 16.0, 16.0, "#000000", 0.24)
        for x in np.arange(0.6, 16.0, 0.75):
            vline(arr, x, "#000000", 0.25, 14.2, 16.0, thick=0.2)
        return arr

    def card_side(arr, w, h, rng):
        side_draw(yoke=3.0, hem=True, seam_x=8.0)(arr, w, h, rng)
        for x in np.arange(2.0, 15.0, 1.6):
            vline(arr, x, "#000000", 0.15, 0.0, 15.0, thick=0.24)
        return arr

    outer = {"front": make(card_base, card_front, key="jos_cf"), "back": make(cloth(shade(card_c, 0.95), key="jos_cb"), card_back, key="jos_cb2"),
             "side": make(cloth(shade(card_c, 0.9), key="jos_cs"), card_side, key="jos_cs2"),
             "top": cloth(card_c, key="jos_ct"), "pad": 0.36, "bottom": 14.1}
    trouser_c = "#5b4737"
    outfit = {"inner": inner, "outer": outer, "pelvis": pelvis_faces(trouser_c, "cloth", key="jos_pelvis", weave=0.02),
              "belt": {"color": "#2f231a", "half_width": 0.85, "buckle_color": "#a8946a"},
              "collar": {"type": "shirt", "color": shirt_c, "paint": cloth(shirt_c, amp=2.6, weave=0.02, key="jos_collar")}}
    arms = matching_arms(card_c, skin_c, key="jos_sleeve", weave=0.02, cuff="#6d5c42")
    legs = trouser_legs(b, trouser_c, dress_shoe_colors("#4a3324", "#1c140e"), boot_top=5.25, key="jos_trousers", weave=0.02)
    return build("CHR-010", "default", "Joseph Welch", b, look, outfit, arms, legs)


# ============================================================================ CHR-011
def troy_squire() -> "Character":
    b = male_adult(chest_hw=4.1, chest_hd=2.18, waist_hw=3.74, waist_hd=2.02, shoulder_x=6.25, arm_w=3.86,
                   arm_d=3.95, leg_x=2.04, leg_w=3.84, boot_top=5.3)
    skin_c = "#d6a47f"
    look = {
        "skin": skin_c,
        "hair": {"base": "#2a221d", "light": "#4a3c30", "dark": "#14100d", "brow": "#221b16", "style": "crop",
                 "vol": 0.9},
        "hairstyle": "short dark brown hair, gently textured on top",
        "outfit": "dark navy casual jacket worn open over a deep red/maroon shirt, blue jeans, dark casual sneakers",
        "face": {"iris": "#4f6b8a", "iris_hi": "#7a96b3", "brow": "#221b16", "brow_thick": 1, "brow_row": 5,
                 "brow_slant": 0, "eye_row": 6, "eye_h": 2, "mouth_row": 12, "smile": 0.2, "mouth_w": 3,
                 "stubble": 0.12, "stubble_c": "#6a5748", "hollow": 0.18, "age": 0, "lips": "#b87a68", "lip_hi": "#cc917e",
                 "lash": "#1c1511", "lashes": 0.25, "blush": 0.0, "nose_w": 0.7, "nose_h": 1.7, "nose_d": 0.54},
    }
    tee_c = "#8e2f33"
    inner = plain_tee(tee_c, skin_c, neck="crew", key="troy_tee")
    jk_c = "#2b3342"
    outer = simple_outer(cloth(jk_c, amp=3.8, weave=0.025, key="troy_jk"),
                         front=jacket_draw(inner=tee_c, style="open", panel=4.8, lapel=True, pockets="slash", zipper=False,
                                           trim="#4a566b", draw_inner=folds(2, 0.10), yoke=True, hem=True),
                         key="troy_outer", pad=0.36, bottom=14.1)
    jeans_c = "#3a4d6e"
    outfit = {"inner": inner, "outer": outer, "pelvis": pelvis_faces(jeans_c, "denim", key="troy_pelvis"),
              "belt": {"color": "#26201c", "half_width": 0.9, "buckle_color": "#b0b0ac"},
              "collar": {"type": "jacket", "color": jk_c, "paint": cloth(jk_c, amp=3.4, weave=0.025, key="troy_collar")}}
    arms = matching_arms(jk_c, skin_c, key="troy_sleeve", cuff="#222836", weave=0.025)
    legs = denim_legs(b, jeans_c, {"kind": "sneakers", "boot": "#3b3f45", "sole": "#d9d6ce", "lace": "#c9c6be",
                                   "trim": "#2a2d33"}, boot_top=5.3, key="troy_jeans")
    return build("CHR-011", "default", "Troy Squire", b, look, outfit, arms, legs)


# ============================================================================ CHR-012
def amy_hein() -> "Character":
    b = female_adult(chest_hw=3.76, chest_hd=2.08, waist_hw=3.2, waist_hd=1.88, hip_y=12.3, torso_top=23.8,
                     shoulder_x=5.78, arm_w=3.33, arm_d=3.48, leg_x=1.86, leg_w=3.54, boot_top=5.0)
    skin_c = "#dfb291"
    look = {
        "skin": skin_c,
        "hair": {"base": "#7a5a3a", "light": "#a98a62", "dark": "#4d351f", "brow": "#5b4028", "style": "long",
                 "length": 8.5, "fringe": "parted", "wave": 0.45, "front_locks": True, "siderow": True},
        "hairstyle": "long light-brown hair with a soft side part",
        "outfit": "long-sleeve plum top, blue jeans, light sneakers, pentagram-in-circle pendant on a chain",
        "face": {"iris": "#5b7fa8", "iris_hi": "#86a8cc", "brow": "#5b4028", "brow_thick": 1, "brow_row": 5,
                 "brow_slant": -1, "eye_row": 6, "eye_h": 2, "mouth_row": 12, "smile": 0.35, "mouth_w": 3,
                 "stubble": 0.0, "hollow": 0.14, "age": 0, "lips": "#c47f76", "lip_hi": "#dc9a8e", "lash": "#2e2018",
                 "lashes": 0.62, "blush": 0.22, "blush_c": "#e09a8a", "nose_w": 0.5, "nose_h": 1.2, "nose_d": 0.34,
                 "catchlight": True},
    }
    top_c = "#6a2d4a"
    top_base = cloth(top_c, amp=3.4, weave=0.02, key="amy_top")
    chain = chain_draw(drop=9.5, chain="#d6d0c4", width_top=2.7)
    front = make(top_base, compose(draw_tee(neck="crew", undershirt=skin_c, hem=False, key="amy_top_d"), chain), key="amy_top_f")
    back = make(cloth(shade(top_c, 0.96), key="amy_tb"), back_draw(yoke=None, center_seam=False, hem=False, folds_n=2), key="amy_tb2")
    side = make(cloth(shade(top_c, 0.9), key="amy_ts"), side_draw(yoke=None, hem=False, seam_x=4.0), key="amy_ts2")
    lc = shade(top_c, 0.95)
    inner = {"front": front, "back": back, "side": side, "top": cloth(top_c, key="amy_tt"),
             "front_lower": make(cloth(lc, amp=3.2, weave=0.02, key="amy_tl"), folds(2, 0.10), key="amy_tl2"),
             "back_lower": make(cloth(shade(top_c, 0.93), key="amy_tlb"), back_draw(yoke=None, center_seam=False, hem=False, folds_n=2), key="amy_tlb2"),
             "side_lower": cloth(shade(top_c, 0.88), amp=3.0, key="amy_tls")}
    jeans_c = "#3f5878"
    outfit = {"inner": inner, "pelvis": pelvis_faces(jeans_c, "denim", key="amy_pelvis"),
              "belt": {"color": "#33241a", "half_width": 0.78, "buckle_color": "#c0b08a"}}
    arms = matching_arms(top_c, skin_c, key="amy_sleeve", weave=0.02, cuff=shade(top_c, 0.86))
    legs = denim_legs(b, jeans_c, sneaker_colors("#dedbd2", "#bdb9ae", accent="#7a8fa8"), boot_top=5.0, key="amy_jeans")

    def after(ch, b, look):
        add_pentagram_necklace(ch, b, drop_y=4.1, size=1.3, metal_c="#c9b273")

    return build("CHR-012", "default", "Amy Hein", b, look, outfit, arms, legs, after)


# ============================================================================ CHR-013
def rachel() -> "Character":
    b = female_adult(chest_hw=3.72, chest_hd=2.06, waist_hw=3.2, waist_hd=1.86, hip_y=12.25, torso_top=23.7,
                     shoulder_x=5.76, arm_w=3.32, arm_d=3.46, leg_x=1.86, leg_w=3.52, boot_top=5.0)
    skin_c = "#e0b495"
    look = {
        "skin": skin_c,
        "hair": {"base": "#7a3f26", "light": "#a35d3a", "dark": "#4a2414", "brow": "#5a2e1c", "style": "long",
                 "length": 8.7, "fringe": "swept", "wave": 0.85, "front_locks": True, "siderow": True},
        "hairstyle": "long wavy reddish-brown hair, side-swept fringe",
        "outfit": "PROVISIONAL: open teal zip hoodie over a white tee, khaki trousers, light sneakers",
        "face": {"iris": "#6f7d4e", "iris_hi": "#94a26e", "brow": "#5a2e1c", "brow_thick": 1, "brow_row": 5,
                 "brow_slant": -1, "eye_row": 6, "eye_h": 2, "mouth_row": 12, "smile": 0.5, "mouth_w": 3,
                 "stubble": 0.0, "hollow": 0.13, "age": 0, "lips": "#c68076", "lip_hi": "#dc9a8e", "lash": "#3a2016",
                 "lashes": 0.6, "blush": 0.2, "blush_c": "#e0998a", "nose_w": 0.52, "nose_h": 1.2, "nose_d": 0.34,
                 "catchlight": True},
    }
    inner = plain_tee("#eceae3", skin_c, neck="crew", key="rachel_tee")
    hood_c = "#2f7f78"
    hood_base = cloth(hood_c, amp=3.8, weave=0.03, key="rachel_hood")
    outer = simple_outer(hood_base,
                         front=jacket_draw(inner="#eceae3", style="open", panel=4.7, lapel=False, pockets="slash",
                                           zipper=True, trim="#c9d2d6", draw_inner=compose(folds(2, 0.10), hoodie_strings(y_end=6.4)),
                                           yoke=False, hem=True),
                         key="rachel_outer", pad=0.38, bottom=14.3,
                         back=back_draw(yoke=None, center_seam=False, hem=True, folds_n=2))
    trouser_c = "#9b8a6a"
    outfit = {"inner": inner, "outer": outer, "pelvis": pelvis_faces(trouser_c, "cloth", key="rachel_pelvis", weave=0.02),
              "collar": {"type": "hood", "color": hood_c, "paint": cloth(hood_c, amp=3.2, weave=0.03, key="rachel_hoodc")}}
    arms = matching_arms(hood_c, skin_c, key="rachel_sleeve", weave=0.03, cuff="#256861")
    legs = trouser_legs(b, trouser_c, sneaker_colors("#e6e2d8", "#c6c1b5", accent="#4f8f88"), boot_top=5.0,
                        key="rachel_khaki", weave=0.02)
    return build("CHR-013", "default", "Rachel (Amy's Friend)", b, look, outfit, arms, legs)


BUILDERS = {
    "CHR-005:default": child_dean,
    "CHR-006:default": infant_sam,
    "CHR-007:default": jessica,
    "CHR-008:default": constance_human,
    "CHR-009:default": woman_in_white,
    "CHR-010:default": joseph_welch,
    "CHR-011:default": troy_squire,
    "CHR-012:default": amy_hein,
    "CHR-013:default": rachel,
}
