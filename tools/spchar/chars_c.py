"""CHR-014..018: Sheriff Pierce, Deputy Jaffe, Deputy Hein, Luis (ghoul costume), The Demon (Azazel's host)."""
from __future__ import annotations

import numpy as np

from art import cloth, denim, gradient, leather, metal, shade
from assemble import build
from base import Body
from common import (boot_colors, denim_legs, dress_shoe_colors, hand_sec, male_adult, male_broad, male_older, male_slim,
                    matching_arms, pelvis_faces, plain_tee, shade_paint, shoe_colors, sleeve_sec, trouser_legs)
from draw import back_draw, circle, compose, draw_tee, fill, folds, hline, jacket_draw, make, nline, side_draw, vline
from draw2 import collar_wings, uniform_shirt
from gear import add_duty_pouches
from paints import layer, plain_faces, simple_outer, tee_inner
from wardrobe import add_extra, sec


# ------------------------------------------------------------------ helpers
def uniform_inner(shirt_c, front_draw, key):
    """Tan uniform shirt: decorated chest, plain continuous lower panels, back and sides."""
    base = cloth(shirt_c, amp=3.2, weave=0.025, key=key)
    lower_c = shade(shirt_c, 0.96)

    def lower_front(arr, w, h, rng):
        folds(2, 0.10)(arr, w, h, rng)
        hline(arr, 15.1, "#000000", 0.24, thick=0.32)
        return arr

    return {
        "front": make(base, front_draw, key=key + "_f"),
        "back": make(cloth(shade(shirt_c, 0.97), amp=3.0, key=key + "_b0"), back_draw(yoke=4.4, center_seam=True, hem=False, folds_n=2), key=key + "_b"),
        "side": make(cloth(shade(shirt_c, 0.92), amp=3.0, key=key + "_s0"), side_draw(yoke=None, hem=False, seam_x=4.0), key=key + "_s"),
        "top": cloth(shade(shirt_c, 1.03), key=key + "_t"),
        "front_lower": make(cloth(lower_c, amp=3.2, key=key + "_lf0"), lower_front, key=key + "_lf"),
        "back_lower": make(cloth(shade(shirt_c, 0.93), amp=3.0, key=key + "_lb0"), back_draw(yoke=None, center_seam=False, hem=False, folds_n=2), key=key + "_lb"),
        "side_lower": cloth(shade(shirt_c, 0.88), amp=3.0, key=key + "_ls"),
    }


def uniform_face(**kw):
    base = {"iris": "#5a6f86", "iris_hi": "#86a0b8", "brow_thick": 1, "brow_row": 5, "brow_slant": 0, "eye_row": 6,
            "eye_h": 2, "mouth_row": 12, "smile": -0.25, "mouth_w": 3, "stubble": 0.2, "hollow": 0.3, "age": 2,
            "lash": "#2a221c", "lashes": 0.2, "blush": 0.0, "nose_w": 0.74, "nose_h": 1.8, "nose_d": 0.56}
    base.update(kw)
    return base


def mustache_marks(col, alpha=0.9, wide=False):
    xs = range(4, 12) if wide else range(5, 11)
    m = [(x, 11, col, alpha) for x in xs]
    m += [(4, 11, col, alpha * 0.8), (11, 11, col, alpha * 0.8)]
    return m


def stache_draw(col, alpha=0.9, wide=False, y=11):
    """Draw a blocky moustache on a 16x16 uniform-shirt front canvas."""
    xs = range(4, 12) if wide else range(5, 11)
    m = [(x, y, col, alpha) for x in xs] + [(4, y, col, alpha * 0.8), (11, y, col, alpha * 0.8)]
    if wide:
        m += [(4, y - 1, col, alpha * 0.7), (11, y - 1, col, alpha * 0.7)]
    return m


def a_px(arr, w, h, x, y, col, a):
    px = int(x * w / 16.0)
    py = int(y * h / 16.0)
    if 0 <= px < w and 0 <= py < h:
        arr[py, px] = arr[py, px] * (1 - a) + np.array([int(col[i:i + 2], 16) for i in (1, 3, 5)]) * a


def apply_marks(arr, w, h, marks):
    for (x, y, col, a) in marks:
        a_px(arr, w, h, x, y, col, a)
    return arr


# ============================================================================ CHR-014
def sheriff_pierce() -> "Character":
    b = male_older(chest_hw=4.2, chest_hd=2.28, waist_hw=4.05, waist_hd=2.2, shoulder_x=6.36, arm_w=3.95, arm_d=4.05,
                   leg_x=2.1, leg_w=3.95, leg_d=3.95, boot_top=5.4, head_hw=4.02, head_h=7.95)
    skin_c = "#d3a07e"
    shirt_c = "#c4a56e"
    trouser_c = "#3d3026"
    arm_skin = sleeve_sec(shade_paint(skin_c, 1.0, "pierce_fore"))
    look = {
        "skin": skin_c,
        "hair": {"base": "#5f564b", "light": "#8a8072", "dark": "#3a332c", "brow": "#554c42", "style": "crop",
                 "vol": 0.72},
        "hairstyle": "short grey-brown hair, thinning at the front",
        "outfit": "tan sheriff's uniform shirt with epaulets, gold star badge and nameplate, dark brown trousers, "
                  "black duty belt with holster/radio/cuffs, brown boots, grey-brown mustache",
        "face": uniform_face(iris="#6a7a86", iris_hi="#93a4ae", brow="#554c42", stubble=0.3, stubble_c="#8a8178",
                             hollow=0.45, age=3, smile=-0.4, lips="#a87868", lip_hi="#bd8e7c",
                             marks=mustache_marks("#6f675c", 0.92, wide=True)),
    }
    front_draw = uniform_shirt(shirt_c, badge=True, pockets=True, nameplate=True, star_badge=True, badge_col="#d9b45a")

    def pierce_front(arr, w, h, rng):
        front_draw(arr, w, h, rng)
        apply_marks(arr, w, h, mustache_marks("#6f675c", 0.92, wide=True))
        return arr

    inner = uniform_inner(shirt_c, pierce_front, "pierce_shirt")
    outfit = {"inner": inner, "pelvis": pelvis_faces(trouser_c, "cloth", key="pierce_pelvis", weave=0.02),
              "collar": {"type": "shirt", "color": shirt_c, "paint": cloth(shirt_c, amp=2.6, weave=0.025, key="pierce_collar")}}
    arms = matching_arms(shirt_c, skin_c, key="pierce_sleeve", mode="short", weave=0.025)
    arms["lower"] = arm_skin
    legs = trouser_legs(b, trouser_c, boot_colors("#3a2a1e", "#120f0c"), boot_top=5.4, key="pierce_trousers", weave=0.02)

    def after(ch, b, look):
        add_duty_pouches(ch, b, color="#141414", side="both", radio=True, holster=True, cuffs=True)

    return build("CHR-014", "default", "Sheriff Pierce", b, look, outfit, arms, legs, after)


# ============================================================================ CHR-015
def deputy_jaffe() -> "Character":
    b = male_adult(chest_hw=4.12, chest_hd=2.2, waist_hw=3.74, waist_hd=2.02, shoulder_x=6.3, arm_w=3.86, arm_d=3.95,
                   leg_x=2.05, leg_w=3.84, leg_d=3.86, boot_top=5.45)
    skin_c = "#6c462f"
    shirt_c = "#c6a771"
    trouser_c = "#2c2826"
    arm_skin = sleeve_sec(shade_paint(skin_c, 1.0, "jaffe_fore"))
    goatee = [(7, 13, "#17110d", 0.9), (8, 13, "#17110d", 0.9), (6, 14, "#17110d", 0.85), (7, 14, "#17110d", 0.92),
              (8, 14, "#17110d", 0.92), (9, 14, "#17110d", 0.85), (7, 15, "#17110d", 0.92), (8, 15, "#17110d", 0.92),
              (6, 11, "#17110d", 0.75), (9, 11, "#17110d", 0.75), (5, 11, "#17110d", 0.6), (10, 11, "#17110d", 0.6)]
    look = {
        "skin": skin_c,
        "hair": {"base": "#18120f", "light": "#2e241e", "dark": "#0a0706", "brow": "#150f0c", "style": "shaved",
                 "vol": 0.5},
        "hairstyle": "very short cropped black hair, faded sides",
        "outfit": "tan sheriff's deputy uniform shirt with epaulets, gold star badge and nameplate, dark charcoal "
                  "trousers, black duty belt with holster/radio/cuffs, black boots, trimmed goatee",
        "face": uniform_face(skin_hi=shade(skin_c, 1.12), skin_shadow=shade(skin_c, 0.86), iris="#3c2a1e",
                             iris_hi="#634832", brow="#150f0c", stubble=0.55, stubble_c="#241a15", hollow=0.26,
                             age=1, smile=0.05, lips="#7a4c3c", lip_hi="#95604c", lash="#0f0b09",
                             nose_w=0.8, nose_h=1.9, nose_d=0.6, marks=goatee),
    }
    front_draw = uniform_shirt(shirt_c, badge=True, pockets=True, nameplate=True, star_badge=True, badge_col="#d9b45a")

    def jaffe_front(arr, w, h, rng):
        front_draw(arr, w, h, rng)
        apply_marks(arr, w, h, goatee)
        return arr

    inner = uniform_inner(shirt_c, jaffe_front, "jaffe_shirt")
    outfit = {"inner": inner, "pelvis": pelvis_faces(trouser_c, "cloth", key="jaffe_pelvis", weave=0.02),
              "collar": {"type": "shirt", "color": shirt_c, "paint": cloth(shirt_c, amp=2.6, weave=0.025, key="jaffe_collar")}}
    arms = matching_arms(shirt_c, skin_c, key="jaffe_sleeve", mode="short", weave=0.025)
    arms["lower"] = arm_skin
    legs = trouser_legs(b, trouser_c, boot_colors("#171514", "#0c0b0a"), boot_top=5.45, key="jaffe_trousers", weave=0.02)

    def after(ch, b, look):
        add_duty_pouches(ch, b, color="#151515", side="both", radio=True, holster=True, cuffs=True)

    return build("CHR-015", "default", "Deputy Jaffe", b, look, outfit, arms, legs, after)


# ============================================================================ CHR-016
def deputy_hein() -> "Character":
    b = male_older(chest_hw=4.3, chest_hd=2.34, waist_hw=4.22, waist_hd=2.3, shoulder_x=6.44, arm_w=4.0, arm_d=4.1,
                   leg_x=2.12, leg_w=4.02, leg_d=4.02, boot_top=5.35, head_hw=4.05, head_h=7.95)
    skin_c = "#d6a686"
    shirt_c = "#c2a36c"
    trouser_c = "#332c28"
    look = {
        "skin": skin_c,
        "hair": {"base": "#5a4f46", "light": "#82766a", "dark": "#362e28", "brow": "#4f453c", "style": "crop",
                 "vol": 0.82},
        "hairstyle": "short brown-grey hair, slightly fuller on top",
        "outfit": "tan sheriff's deputy uniform shirt (long sleeves) with epaulets, gold star badge and nameplate, "
                  "dark brown-grey trousers, duty belt with holster/radio/cuffs, brown boots",
        "face": uniform_face(iris="#7a6a52", iris_hi="#a08e72", brow="#4f453c", stubble=0.28, stubble_c="#8f8278",
                             hollow=0.36, age=2, smile=-0.15, lips="#ad7f6d", lip_hi="#c2937f",
                             nose_w=0.84, nose_h=1.95, nose_d=0.62),
    }
    front_draw = uniform_shirt(shirt_c, badge=True, pockets=True, nameplate=True, star_badge=True, badge_col="#d9b45a")
    inner = uniform_inner(shirt_c, front_draw, "hein_shirt")
    outfit = {"inner": inner, "pelvis": pelvis_faces(trouser_c, "cloth", key="hein_pelvis", weave=0.02),
              "collar": {"type": "shirt", "color": shirt_c, "paint": cloth(shirt_c, amp=2.6, weave=0.025, key="hein_collar")}}
    arms = matching_arms(shirt_c, skin_c, key="hein_sleeve", mode="long", weave=0.025, cuff=shade(shirt_c, 0.88))
    legs = trouser_legs(b, trouser_c, boot_colors("#3b2c20", "#130f0d"), boot_top=5.35, key="hein_trousers", weave=0.02)

    def after(ch, b, look):
        add_duty_pouches(ch, b, color="#171717", side="both", radio=True, holster=True, cuffs=True)

    return build("CHR-016", "default", "Deputy Hein", b, look, outfit, arms, legs, after)


# ============================================================================ CHR-017
def luis() -> "Character":
    b = male_slim(chest_hw=4.02, chest_hd=2.12, waist_hw=3.66, waist_hd=1.98, shoulder_x=6.14, arm_w=3.7, arm_d=3.84,
                  leg_x=2.0, leg_w=3.7, leg_d=3.8, boot_top=5.3)
    skin_c = "#95a48c"
    dark_eye = []
    for sx in (1, 6, 9, 14):
        dark_eye.append((sx, 7, "#2d3a30", 0.62))
    for sx in (2, 3, 4, 5, 10, 11, 12, 13):
        dark_eye.append((sx, 9, "#31403a", 0.55))
        dark_eye.append((sx, 8, "#394a40", 0.3))
    for sx in (2, 3, 4, 5, 10, 11, 12, 13):
        dark_eye.append((sx, 5, "#3c4d41", 0.35))
    # fake stitched scars + gaunt cheek shading
    dark_eye += [(3, 10, "#4a5a4c", 0.6), (4, 11, "#4a5a4c", 0.6), (5, 12, "#4a5a4c", 0.6),
                 (12, 11, "#4a5a4c", 0.55), (13, 12, "#4a5a4c", 0.55)]
    look = {
        "skin": skin_c,
        "hair": {"base": "#2a2c26", "light": "#4a4e44", "dark": "#161815", "brow": "#1e211c", "style": "spiky",
                 "vol": 0.9},
        "hairstyle": "messy spiked dark hair (tousled ghoul costume)",
        "outfit": "PROVISIONAL ghoul / zombie costume: green-grey makeup with dark sunken eyes, ragged dark brown "
                  "torn jacket over a dirty off-white torn tee, ragged dark trousers, worn dark shoes",
        "face": uniform_face(skin_hi=shade(skin_c, 1.1), skin_shadow=shade(skin_c, 0.84), iris="#7d9a58",
                             iris_hi="#a9c47a", brow="#1e211c", stubble=0.42, stubble_c="#3f4c40", hollow=0.62,
                             age=2, smile=-0.55, mouth_w=3, lips="#5f7060", lip_hi="#76886f", lash="#1a1f19",
                             sclera="#cfd6c4", blush=0.0, nose_w=0.7, nose_h=1.8, nose_d=0.56, marks=dark_eye,
                             catchlight=False),
    }

    def torn_tee(arr, w, h, rng):
        # ragged neckline + tears
        fill(arr, 5.0, 0.0, 11.0, 1.9, "#4c5348", 0.85)
        for (x, y0, y1) in ((3, 9.5, 12.0), (6, 12.5, 15.2), (9, 10.0, 11.8), (12, 12.2, 15.5), (13, 4.0, 6.5)):
            vline(arr, x, "#4c5348", 0.72, y0, y1, thick=0.42)
        fill(arr, 0.0, 14.9, 16.0, 16.0, "#4c5348", 0.35)
        return arr

    tee_base = cloth("#b4b3a2", amp=3.6, weave=0.02, key="luis_tee")
    inner = {
        "front": make(tee_base, compose(draw_tee(neck="crew", undershirt=skin_c, hem=False, key="luis_tee_d"), torn_tee), key="luis_tf"),
        "back": make(cloth(shade("#b4b3a2", 0.95), key="luis_tb0"), compose(back_draw(yoke=None, center_seam=False, hem=False, folds_n=2), torn_tee), key="luis_tb"),
        "side": make(cloth(shade("#b4b3a2", 0.9), key="luis_ts0"), side_draw(yoke=None, hem=False, seam_x=4.0), key="luis_ts"),
        "top": cloth("#b4b3a2", key="luis_tt"),
        "front_lower": make(cloth(shade("#b4b3a2", 0.94), key="luis_tl"), compose(folds(2, 0.12), torn_tee), key="luis_tlf"),
        "back_lower": make(cloth(shade("#b4b3a2", 0.9), key="luis_tlb"), torn_tee, key="luis_tlbf"),
        "side_lower": cloth(shade("#b4b3a2", 0.86), key="luis_tls"),
    }
    jk_c = "#5a4a3a"
    jk_base = cloth(jk_c, amp=4.4, weave=0.03, key="luis_jk")

    def rag_back(arr, w, h, rng):
        back_draw(yoke=4.6, center_seam=True, hem=False, folds_n=3)(arr, w, h, rng)
        for (x, y0, y1) in ((2, 10.5, 14.2), (5, 12.0, 14.8), (8, 11.2, 13.6), (11, 12.4, 14.9), (13.5, 9.5, 13.0)):
            vline(arr, x, "#2f261e", 0.75, y0, y1, thick=0.5)
        fill(arr, 0.0, 14.9, 16.0, 16.0, "#2f261e", 0.42)
        return arr

    def rag_side(arr, w, h, rng):
        side_draw(yoke=3.0, hem=False, seam_x=8.0)(arr, w, h, rng)
        vline(arr, 5.2, "#2f261e", 0.7, 10.5, 14.4, thick=0.5)
        vline(arr, 10.3, "#2f261e", 0.65, 11.6, 15.0, thick=0.45)
        fill(arr, 0.0, 14.9, 16.0, 16.0, "#2f261e", 0.4)
        return arr

    outer = {"front": make(jk_base, jacket_draw(inner="#b4b3a2", style="open", panel=4.9, lapel=True, pockets="slash",
                                               zipper=False, trim="#7c6a55", draw_inner=torn_tee, yoke=True, hem=False), key="luis_of"),
             "back": make(cloth(shade(jk_c, 0.95), key="luis_ob0"), rag_back, key="luis_ob"),
             "side": make(cloth(shade(jk_c, 0.9), key="luis_os0"), rag_side, key="luis_os"),
             "top": cloth(jk_c, key="luis_ot"), "pad": 0.36, "bottom": 14.4}
    trouser_c = "#3a3934"
    tr_base = cloth(trouser_c, amp=3.8, weave=0.025, key="luis_tr")

    def rag_leg(arr, w, h, rng):
        vline(arr, 5.0, "#1e1d1a", 0.72, 9.0, 13.5, thick=0.5)
        vline(arr, 10.6, "#1e1d1a", 0.6, 4.0, 7.5, thick=0.42)
        return arr

    tr_faces = {"front": make(tr_base, rag_leg, key="luis_trf"), "back": cloth(shade(trouser_c, 0.9), amp=3.4, key="luis_trb"),
                "outer": cloth(shade(trouser_c, 1.08), amp=3.4, key="luis_tro"),
                "inner": cloth(shade(trouser_c, 0.78), amp=3.2, key="luis_tri"),
                "up": cloth(trouser_c, key="luis_tru")}
    outfit = {"inner": inner, "outer": outer, "pelvis": pelvis_faces(trouser_c, "cloth", key="luis_pelvis", weave=0.025),
              "collar": {"type": "jacket", "color": jk_c, "paint": cloth(jk_c, amp=3.6, weave=0.03, key="luis_collar")}}
    arms = {"mode": "long",
            "upper": sleeve_sec(cloth(jk_c, amp=4.2, weave=0.03, key="luis_sl_u"),
                                outer=make(cloth(jk_c, key="luis_sl_uo0"), compose(rag_side), key="luis_sl_uo")),
            "lower": sleeve_sec(cloth(shade(jk_c, 0.95), amp=4.0, weave=0.03, key="luis_sl_l"),
                                outer=make(cloth(shade(jk_c, 0.94), key="luis_sl_lo0"),
                                           lambda a, w, h, r: (vline(a, 8.0, "#2f261e", 0.7, 4.0, 9.5, thick=0.5), a)[1],
                                           key="luis_sl_lo")),
            "hand": hand_sec(skin_c), "cuff": sleeve_sec(cloth(shade(jk_c, 0.84), amp=3.4, key="luis_cuff"))}
    legs = {"kind": "long", "upper": tr_faces, "lower": tr_faces, "cuff": True, "cuff_paint": cloth(shade(trouser_c, 1.14), key="luis_cuffp"),
            "boot_top": 5.3, "foot_top": 2.0, "shoes": shoe_colors("#3a342e", "#1c1916")}
    return build("CHR-017", "default", "Luis (Ghoul Costume)", b, look, outfit, arms, legs)


# ============================================================================ CHR-018
def the_demon() -> "Character":
    b = male_adult(chest_hw=4.2, chest_hd=2.24, waist_hw=3.9, waist_hd=2.08, shoulder_x=6.34, arm_w=3.94, arm_d=4.04,
                   leg_x=2.08, leg_w=3.92, leg_d=3.92, boot_top=5.3)
    skin_c = "#d8c8b6"
    socket = []
    for sx in (1, 6, 9, 14):
        socket.append((sx, 6, "#3c2a38", 0.55))
        socket.append((sx, 7, "#33222f", 0.62))
        socket.append((sx, 8, "#3a2836", 0.52))
    for sx in (2, 3, 4, 5, 10, 11, 12, 13):
        socket.append((sx, 5, "#4a3344", 0.42))
        socket.append((sx, 9, "#3d2b3b", 0.5))
        socket.append((sx, 10, "#4a3646", 0.24))
    socket += [(4, 11, "#4a3646", 0.35), (5, 12, "#4a3646", 0.35), (11, 11, "#4a3646", 0.35), (10, 12, "#4a3646", 0.35)]
    # faint forehead mark lines
    socket += [(6, 3, "#5a4454", 0.35), (8, 3, "#5a4454", 0.35), (7, 2, "#5a4454", 0.3)]
    look = {
        "skin": skin_c,
        "hair": {"base": "#241c18", "light": "#40332a", "dark": "#100c0a", "brow": "#1e1612", "style": "crop",
                 "vol": 0.72},
        "hairstyle": "short dark receding hair",
        "outfit": "charcoal-black leather jacket worn open over a black shirt, dark trousers, black dress shoes",
        "face": uniform_face(skin_hi="#e6d8c8", skin_shadow="#bfae9c", iris="#e8b21c", iris_hi="#f9dc4e",
                             brow="#1e1612", stubble=0.14, stubble_c="#6a625c", hollow=0.42, age=2, smile=-0.5,
                             mouth_w=3, lips="#a5857c", lip_hi="#bfa096", lash="#1a1210", lashes=0.2, blush=0.0,
                             sclera="#d8c88a", nose_w=0.76, nose_h=1.9, nose_d=0.6, marks=socket, catchlight=False),
    }
    shirt_c = "#232326"
    inner = plain_tee(shirt_c, "#d8c8b6", neck="crew", key="demon_shirt")
    jk_c = "#1b1b20"
    outer = simple_outer(leather(jk_c, amp=4.8, key="demon_jk0"),
                         front=jacket_draw(inner=shirt_c, style="open", panel=4.9, lapel=True, pockets="zip",
                                           zipper=True, trim="#55555e", draw_inner=folds(2, 0.10), yoke=True, hem=True),
                         back=back_draw(yoke=4.6, center_seam=True, hem=True, folds_n=3),
                         key="demon_outer", pad=0.38, bottom=14.05)
    trouser_c = "#1f2025"
    outfit = {"inner": inner, "outer": outer, "pelvis": pelvis_faces(trouser_c, "cloth", key="demon_pelvis", weave=0.02),
              "belt": {"color": "#0f0f11", "half_width": 0.9, "buckle_color": "#8a8a92"},
              "collar": {"type": "jacket", "color": jk_c, "paint": leather(jk_c, amp=4.4, key="demon_collar")}}
    arms = matching_arms(jk_c, "#d8c8b6", material="leather", key="demon_sleeve", mode="long", cuff=shade(jk_c, 0.8))
    legs = trouser_legs(b, trouser_c, dress_shoe_colors("#131316", "#08080a"), boot_top=5.3, key="demon_trousers", weave=0.02)
    return build("CHR-018", "default", "The Demon (Azazel, Human Host)", b, look, outfit, arms, legs)


BUILDERS = {
    "CHR-014:default": sheriff_pierce,
    "CHR-015:default": deputy_jaffe,
    "CHR-016:default": deputy_hein,
    "CHR-017:default": luis,
    "CHR-018:default": the_demon,
}
