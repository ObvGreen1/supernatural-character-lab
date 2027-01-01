"""CHR-019..025: ghost children, firefighter, police officer, paramedic, civilians, divers, motel/hotel clerks."""
from __future__ import annotations

import numpy as np

from art import cloth, denim, gradient, hair as hair_paint, leather, metal, shade
from assemble import build
from base import Body, mr, sfx
from chars_c import apply_marks, a_px, uniform_face, uniform_inner
from common import (bare_legs, boot_colors, child_body, child_girl, denim_legs, dress_shoe_colors, fabric, female_adult,
                    female_curvy, hand_sec, male_adult, male_broad, male_slim, matching_arms, pelvis_faces, plain_tee,
                    shade_paint, shoe_colors, shorts_legs, sleeve_sec, sneaker_colors, trouser_legs)
from core import flat
from draw import (back_draw, circle, compose, draw_tee, fill, folds, hline, jacket_draw, logo_bands, make, nline,
                  noise_region, px, side_draw, star, vline)
from draw2 import (cardigan_draw, collar_wings, gown_draw, gown_skirt, hoodie_strings, pajama_draw, tank_draw,
                   turnout_draw, uniform_shirt, wetsuit_draw)
from gear import (add_belt_pouches_simple, add_cap, add_chest_radio, add_dive_mask, add_dive_weights, add_duty_pouches,
                  add_fire_helmet, add_scuba_tank)
from paints import layer, plain_faces, simple_outer, tee_inner
from wardrobe import add_extra, add_skirt, sec


# ============================================================================ CHR-019 child_a
def ghost_child_a() -> "Character":
    b = child_body(age=6, boot_top=2.0)
    skin_c = "#cfd8db"
    sink = []
    for sx in (1, 6, 9, 14):
        sink.append((sx, 7, "#3f444e", 0.5))
    for sx in (2, 3, 4, 5, 10, 11, 12, 13):
        sink.append((sx, 9, "#474c57", 0.45))
        sink.append((sx, 5, "#4a505b", 0.3))
    look = {
        "skin": skin_c,
        "hair": {"base": "#2c241f", "light": "#4c3f36", "dark": "#16110e", "brow": "#241c17", "style": "crop",
                 "vol": 0.8},
        "hairstyle": "short dark 1981-style boy's hair, side parted",
        "outfit": "pale button-front knee-length nightshirt (striped weave, chest pocket, small buttons) over dark "
                  "trousers, barefoot; pale ghost skin",
        "face": uniform_face(skin_hi="#dbe3e6", skin_shadow="#b6c0c4", iris="#3a4250", iris_hi="#5f6b7c",
                             brow="#241c17", stubble=0.0, hollow=0.42, age=0, smile=-0.35, mouth_w=2, lips="#8d98a0",
                             lip_hi="#a7b2b9", lash="#141216", lashes=0.15, blush=0.0, sclera="#cfd6da",
                             nose_w=0.5, nose_h=1.05, nose_d=0.32, marks=sink, catchlight=False),
    }
    pj_c = "#e6e2d6"
    base = cloth(pj_c, amp=3.0, weave=0.02, key="ca_pj")
    pj_front = compose(pajama_draw(base=pj_c, piping="#a9b4bd", pattern="stripes", buttons=3, collar=True),
                       lambda a, w, h, r: (vline(a, 13.4, "#e6e2d6", 0.25, 0.0, 6.0, thick=0.3), a)[1] if False else a)
    inner = {"front": make(base, pajama_draw(base=pj_c, piping="#a9b4bd", pattern="stripes", buttons=3, collar=True), key="ca_pjf"),
             "back": make(cloth(shade(pj_c, 0.96), key="ca_pjb0"), back_draw(yoke=4.4, center_seam=True, hem=False, folds_n=2), key="ca_pjb"),
             "side": make(cloth(shade(pj_c, 0.92), key="ca_pjs0"), side_draw(yoke=None, hem=False, seam_x=4.0), key="ca_pjs"),
             "top": cloth(pj_c, key="ca_pjt"),
             "front_lower": make(cloth(shade(pj_c, 0.97), key="ca_pjlf0"),
                                    compose(pajama_draw(base=pj_c, piping="#a9b4bd", pattern="stripes", buttons=1, collar=False), folds(2, 0.10)), key="ca_pjlf"),
             "back_lower": make(cloth(shade(pj_c, 0.93), key="ca_pjlb0"), back_draw(yoke=None, center_seam=False, hem=False, folds_n=2), key="ca_pjlb"),
             "side_lower": cloth(shade(pj_c, 0.89), key="ca_pjls")}
    trouser_c = "#3b3d46"
    outfit = {"inner": inner, "pelvis": pelvis_faces(trouser_c, "cloth", key="ca_pelvis", weave=0.02),
              "collar": {"type": "shirt", "color": pj_c, "paint": cloth(pj_c, amp=2.4, weave=0.02, key="ca_collar")}}
    arms = {"mode": "long", "upper": sleeve_sec(cloth(shade(pj_c, 0.99), amp=3.0, weave=0.02, key="ca_sl_u")),
            "lower": sleeve_sec(cloth(shade(pj_c, 0.96), amp=3.0, weave=0.02, key="ca_sl_l")),
            "hand": hand_sec(skin_c), "cuff": sleeve_sec(cloth(shade(pj_c, 0.88), amp=2.4, key="ca_cuff"))}
    no_shaft = {"kind": "barefoot", "foot": skin_c}
    legs = {"kind": "long", "upper": {"front": cloth(trouser_c, amp=3.0, key="ca_trf"), "back": cloth(shade(trouser_c, 0.9), key="ca_trb"),
                                      "outer": cloth(shade(trouser_c, 1.06), key="ca_tro"), "inner": cloth(shade(trouser_c, 0.8), key="ca_tri"),
                                      "up": cloth(trouser_c, key="ca_tru")},
            "lower": {"front": cloth(trouser_c, amp=3.0, key="ca_trf"), "back": cloth(shade(trouser_c, 0.9), key="ca_trb"),
                      "outer": cloth(shade(trouser_c, 1.06), key="ca_tro"), "inner": cloth(shade(trouser_c, 0.8), key="ca_tri"),
                      "up": cloth(trouser_c, key="ca_tru")},
            "cuff": True, "cuff_paint": cloth(shade(trouser_c, 1.12), key="ca_cuffp"), "boot_top": 2.0, "foot_top": 1.65,
            "shoes": no_shaft}
    sk_c = cloth(shade(pj_c, 0.99), amp=3.0, weave=0.02, key="ca_skirt")

    def skirt_front(arr, w, h, rng):
        for y in np.arange(0.6, 16.0, 1.9):
            fill(arr, 0.0, y, 16.0, y + 0.55, "#a9b4bd", 0.35)
        folds(3, 0.14)(arr, w, h, rng)
        fill(arr, 7.45, 0.0, 8.55, 15.6, "#000000", 0.10)
        nline(arr, 8.55, 0.0, 8.55, 15.8, "#000000", 0.4, 0.2)
        for y in (5.5, 11.2):
            circle(arr, 8.0, y, 0.42, "#000000", 0.45)
            circle(arr, 7.9, y, 0.25, "#a9b4bd", 0.95)
        fill(arr, 0.0, 15.2, 16.0, 16.0, "#000000", 30 / 100)
        return arr

    def after(ch, b, look):
        add_skirt(ch, b, "nightshirt_skirt", 4.55, b.hip_y + 1.42, b.waist_hw + 0.62, b.waist_hd + 0.66,
                  front=make(sk_c, skirt_front, key="ca_sf"),
                  back=make(cloth(shade(pj_c, 0.95), key="ca_sb0"), back_draw(yoke=None, center_seam=False, hem=True, folds_n=3), key="ca_sb"),
                  side=make(cloth(shade(pj_c, 0.91), key="ca_ss0"), folds(2, 0.12), key="ca_ss"),
                  bottom=cloth("#a9b2b8", key="ca_sbot"))

    return build("CHR-019", "child_a", "Ghost Child (Boy, 1981)", b, look, outfit, arms, legs, after)


# ============================================================================ CHR-019 child_b
def ghost_child_b() -> "Character":
    b = child_girl(boot_top=2.0)
    skin_c = "#cfd8dc"
    sink = []
    for sx in (1, 6, 9, 14):
        sink.append((sx, 7, "#3f444f", 0.5))
    for sx in (2, 3, 4, 5, 10, 11, 12, 13):
        sink.append((sx, 9, "#474d59", 0.45))
        sink.append((sx, 5, "#4c525e", 0.28))
    look = {
        "skin": skin_c,
        "hair": {"base": "#231c1b", "light": "#463936", "dark": "#100c0c", "brow": "#1e1716", "style": "long",
                 "length": 8.2, "fringe": "curtain", "wave": 0.5, "front_locks": True, "siderow": True},
        "hairstyle": "very long dark hair, centre-parted, tied at the sides with pale pink ribbons",
        "outfit": "pale-blue and white high-neck lace nightgown with ruffle collar, empire ribbon sash and floor-length "
                  "gathered skirt, barefoot; pale ghost skin",
        "face": uniform_face(skin_hi="#dbe3e7", skin_shadow="#b7c1c6", iris="#2f3a48", iris_hi="#51627a",
                             brow="#1e1716", stubble=0.0, hollow=0.4, age=0, smile=-0.3, mouth_w=2, lips="#8d99a2",
                             lip_hi="#a8b4bc", lash="#121014", lashes=0.3, blush=0.0, sclera="#cfd6da",
                             nose_w=0.42, nose_h=0.9, nose_d=0.28, marks=sink, catchlight=False),
    }
    g_c = "#d7e1ea"
    base = cloth(g_c, amp=3.0, weave=0.02, key="cb_gown")

    def high_neck(arr, w, h, rng):
        # ruffle collar band across the top (high neck)
        fill(arr, 3.6, 0.0, 12.4, 1.35, "#eef3f7", 0.85)
        for x in np.arange(4.0, 12.5, 0.8):
            circle(arr, x, 1.45, 0.34, "#eef3f7", 0.85)
            circle(arr, x, 1.45, 0.18, "#a9bdd0", 0.5)
        for x in np.arange(4.0, 12.5, 1.1):
            circle(arr, x + 0.3, 2.6, 0.26, "#eef3f7", 0.7)
        return arr

    def gown_front(extra_tear=0.0):
        g = gown_draw(style="pale_blue", neck="high", ribbon="#93aecd", lace=False, tear=extra_tear, fold_n=3,
                      skin_hex=skin_c)
        return compose(g, high_neck)

    lower_g = gown_draw(style="pale_blue", neck="high", ribbon=None, lace=False, tear=0.0, fold_n=3, skin_hex=skin_c)
    inner = {"front": make(base, gown_front(), key="cb_gf"),
             "back": make(cloth(shade(g_c, 0.96), key="cb_gb0"), back_draw(yoke=None, center_seam=False, hem=False, folds_n=3), key="cb_gb"),
             "side": make(cloth(shade(g_c, 0.92), key="cb_gs0"), side_draw(yoke=None, hem=False, seam_x=4.0), key="cb_gs"),
             "top": cloth("#e3eaf1", key="cb_gt"),
             "front_lower": make(cloth(shade(g_c, 0.97), key="cb_glf0"), lower_g, key="cb_glf"),
             "back_lower": make(cloth(shade(g_c, 0.93), key="cb_glb0"), back_draw(yoke=None, center_seam=False, hem=False, folds_n=3), key="cb_glb"),
             "side_lower": make(cloth(shade(g_c, 0.89), key="cb_gls0"), folds(1, 0.12), key="cb_gls")}
    outfit = {"inner": inner, "pelvis": {"front": base, "back": cloth(shade(g_c, 0.95), key="cb_pb"),
                                          "side": cloth(shade(g_c, 0.91), key="cb_ps"), "top": cloth(g_c, key="cb_pt")}}
    arm_c = cloth(g_c, amp=3.0, weave=0.02, key="cb_sleeve")
    arms = {"mode": "puff", "upper": sleeve_sec(arm_c),
            "lower": sleeve_sec(cloth(shade(g_c, 0.96), amp=3.0, key="cb_sleeve_l")), "hand": hand_sec(skin_c),
            "cuff": sleeve_sec(make(cloth("#eef3f7", amp=2.2, key="cb_cuffb"), folds(3, 0.10)), top=cloth("#eef3f7"))}
    legs = bare_legs(b, skin_c)
    sk1 = cloth(shade(g_c, 0.99), amp=3.0, weave=0.02, key="cb_sk1")
    sk2 = cloth(shade(g_c, 0.96), amp=3.0, weave=0.02, key="cb_sk2")

    def after(ch, b, look):
        hw1, hd1 = b.waist_hw + 0.7, b.waist_hd + 0.72
        add_skirt(ch, b, "gown_skirt_upper", 6.9, b.hip_y + 1.42, hw1, hd1,
                  front=make(sk1, gown_skirt(style="pale_blue", tiered=True, tear=0.0, lace_edge=True, fold_n=4), key="cb_s1f"),
                  back=make(sk1, compose(folds(3, 0.14)), key="cb_s1b"),
                  side=make(sk1, folds(2, 0.12), key="cb_s1s"),
                  bottom=cloth("#9fb2c4", key="cb_s1bot"))
        hw2, hd2 = b.waist_hw + 1.3, b.waist_hd + 1.3
        add_skirt(ch, b, "gown_skirt_lower", 0.45, 7.35, hw2, hd2,
                  front=make(sk2, gown_skirt(style="pale_blue", tiered=True, tear=0.0, lace_edge=True, fold_n=5), key="cb_s2f"),
                  back=make(sk2, compose(folds(4, 0.14)), key="cb_s2b"),
                  side=make(sk2, compose(folds(3, 0.14), gown_skirt(style="pale_blue", tiered=True, tear=0.0, lace_edge=True, fold_n=2)), key="cb_s2s"),
                  bottom=cloth("#93a7ba", key="cb_s2bot"))
        # side ribbons and short pigtail locks
        hw, hd, hb, ht = b.head_hw, b.head_hd, b.hb, b.ht
        rb = cloth("#d9a3ad", amp=2.6, weave=0.05, key="cb_ribbon")
        rb_d = cloth(shade("#d9a3ad", 0.8), amp=2.4, key="cb_ribbon_d")
        hair_p = hair_paint("#231c1b", "#463936", "#100c0c", flow="v")
        hair_top = hair_paint("#231c1b", "#463936", "#100c0c", flow="diag")
        for s in (1, -1):
            g = sfx(s)
            lo, hi = mr(s, hw + 0.5, hw + 1.3)
            ch.cube(f"pigtail{g}", "head", (lo, hb - 4.9, -1.25), (hi, ht - 3.4, 1.15),
                    all=hair_p, south=hair_p, north=hair_p, up=hair_top, down=flat(shade("#231c1b", 0.7)))
            lo, hi = mr(s, hw + 0.42, hw + 1.42)
            ch.cube(f"hair_ribbon{g}", "head", (lo, ht - 4.15, -1.5), (hi, ht - 3.0, 1.4),
                    all=rb, south=rb, north=rb, up=rb, down=rb_d)
            lo, hi = mr(s, hw + 1.05, hw + 1.95)
            ch.cube(f"hair_ribbon_tail{g}", "head", (lo, ht - 4.9, -0.9), (hi, ht - 3.4, 0.7),
                    all=rb, south=rb, north=rb, up=rb, down=rb_d)

    return build("CHR-019", "child_b", "Ghost Child (Girl, 1981)", b, look, outfit, arms, legs, after)


# ============================================================================ CHR-020
def firefighter() -> "Character":
    b = male_adult(chest_hw=4.36, chest_hd=2.3, waist_hw=4.02, waist_hd=2.16, shoulder_x=6.56, arm_w=4.1, arm_d=4.16,
                   leg_x=2.14, leg_w=4.04, leg_d=4.02, boot_top=5.6)
    skin_c = "#d3a07e"
    tan = "#b58a4c"
    trim = "#2a2724"
    soot = [(2, 10, "#4a4640", 0.32), (3, 9, "#4a4640", 0.28), (12, 11, "#4a4640", 0.3), (13, 8, "#4a4640", 0.22),
            (9, 4, "#4a4640", 0.2), (7, 13, "#4a4640", 0.25)]
    look = {
        "skin": skin_c,
        "hair": {"base": "#3f3024", "light": "#5e4a38", "dark": "#241a12", "brow": "#33261c", "style": "crop",
                 "vol": 0.5},
        "hairstyle": "short dark hair tucked under the helmet",
        "outfit": "tan/ochre firefighter turnout coat and trousers with yellow/silver triple reflective bands, black "
                  "leather-style helmet with long rear brim and gold shield, dark gloves, heavy black boots, chest radio",
        "face": uniform_face(iris="#5c6f80", iris_hi="#8699ab", brow="#33261c", stubble=0.3, stubble_c="#5a4a3c",
                             hollow=0.24, age=1, smile=0.0, lips="#a87460", lip_hi="#bd8773", marks=soot,
                             nose_w=0.8, nose_h=1.95, nose_d=0.6),
    }
    base = cloth(tan, amp=4.0, weave=0.03, key="ff_coat")
    outer = {
        "front": make(base, turnout_draw(base=tan, trim=trim, bands=(4.4, 9.4, 14.0)), key="ff_front"),
        "back": make(cloth(shade(tan, 0.95), amp=3.6, weave=0.03, key="ff_back0"),
                     turnout_draw(base=tan, trim=trim, bands=(4.4, 9.4, 14.0), back=True), key="ff_back"),
        "side": make(cloth(shade(tan, 0.9), amp=3.4, weave=0.03, key="ff_side0"),
                     compose(side_draw(yoke=4.4, hem=True, seam_x=8.0), lambda a, w, h, r: (fill(a, 0.0, 3.6, 16.0, 5.2, "#c2c5ca", 0.9), fill(a, 0.0, 4.0, 16.0, 4.8, "#e5d148", 0.95), a)[2]), key="ff_side"),
        "top": cloth(shade(tan, 1.04), key="ff_top"), "pad": 0.38, "bottom": 13.9,
    }
    inner = plain_tee("#2a3038", skin_c, neck="crew", key="ff_tee")
    coat_faces = {"front": base, "back": cloth(shade(tan, 0.95), key="ff_cb"), "outer": cloth(shade(tan, 1.05), key="ff_co"),
                  "inner": cloth(shade(tan, 0.8), key="ff_ci"), "up": cloth(tan, key="ff_cu")}
    leg_base = cloth(tan, amp=4.0, weave=0.03, key="ff_leg")
    leg_front = make(leg_base, lambda a, w, h, r: (folds(2, 0.12)(a, w, h, r), fill(a, 0.0, 9.4, 16.0, 10.9, "#c2c5ca", 0.92),
                                                    fill(a, 0.0, 9.8, 16.0, 10.5, "#e5d148", 0.95), a)[3], key="ff_legf")
    leg_back = make(cloth(shade(tan, 0.93), amp=3.6, key="ff_legb0"),
                    lambda a, w, h, r: (fill(a, 0.0, 9.4, 16.0, 10.9, "#c2c5ca", 0.92),
                                        fill(a, 0.0, 9.8, 16.0, 10.5, "#e5d148", 0.95), a)[2], key="ff_legb")
    leg_outer = make(cloth(shade(tan, 1.05), amp=3.6, key="ff_lego0"),
                     lambda a, w, h, r: (fill(a, 0.0, 9.4, 16.0, 10.9, "#c2c5ca", 0.92),
                                         fill(a, 0.0, 9.8, 16.0, 10.5, "#e5d148", 0.95), a)[2], key="ff_lego")
    leg_inner = cloth(shade(tan, 0.8), amp=3.4, key="ff_legi")
    legs = {"kind": "turnout", "upper": {"front": leg_front, "back": leg_back, "outer": leg_outer, "inner": leg_inner, "up": cloth(tan, key="ff_lu")},
            "lower": {"front": leg_front, "back": leg_back, "outer": leg_outer, "inner": leg_inner},
            "cuff": False, "boot_top": 5.6, "foot_top": 2.4,
            "shoes": {"kind": "boots", "boot": "#161616", "sole": "#0a0a0a", "trim": "#161616"}}
    outfit = {"inner": inner, "outer": outer, "pelvis": pelvis_faces(tan, "cloth", key="ff_pelvis", weave=0.03),
              "collar": {"type": "coat", "color": trim, "paint": cloth(trim, amp=3.0, weave=0.03, key="ff_collar")}}
    sl = cloth(tan, amp=4.0, weave=0.03, key="ff_sleeve")
    band = sleeve_sec(make(cloth("#c2c5ca", amp=2.0, key="ff_bandb"), lambda a, w, h, r: (fill(a, 0.0, 5.6, 16.0, 10.4, "#e5d148", 0.95), a)[1], key="ff_band"))
    arms = {"mode": "long", "upper": sleeve_sec(sl, outer=make(cloth(shade(tan, 1.04), key="ff_so"),
                                                             lambda a, w, h, r: (fill(a, 0.0, 5.4, 16.0, 10.6, "#c2c5ca", 0.9),
                                                                                 fill(a, 0.0, 6.0, 16.0, 10.0, "#e5d148", 0.95), a)[2], key="ff_so2")),
            "lower": sleeve_sec(cloth(shade(tan, 0.96), amp=3.8, weave=0.03, key="ff_sl_l")),
            "hand": hand_sec(skin_c, glove="#232323"), "cuff": sleeve_sec(cloth(trim, amp=3.0, weave=0.03, key="ff_cuff")),
            "glove_cuff": sleeve_sec(leather("#232323", amp=3.0, key="ff_glovecuff")),
            "band": band, "band_y": 0.25}

    def after(ch, b, look):
        add_fire_helmet(ch, b, color="#1d1c1a", shield_col="#d4b04a")
        add_chest_radio(ch, b, pad=0.38, top_drop=5.4)
        sk = cloth(shade(tan, 0.98), amp=4.0, weave=0.03, key="ff_skirt")
        add_skirt(ch, b, "turnout_coat_tail", 7.45, 14.28, b.chest_hw + 0.4, b.chest_hd + 0.4,
                  front=make(sk, lambda a, w, h, r: (folds(3, 0.14)(a, w, h, r), fill(a, 6.8, 0.0, 9.2, 16.0, "#000000", 0.16),
                                                     nline(a, 9.2, 0.0, 9.2, 16.0, "#000000", 0.5, 0.24),
                                                     fill(a, 0.0, 6.2, 16.0, 7.9, "#c2c5ca", 0.92),
                                                     fill(a, 0.0, 6.66, 16.0, 7.44, "#e5d148", 0.95),
                                                     fill(a, 0.0, 15.1, 16.0, 16.0, "#000000", 0.3), a)[6], key="ff_tailf"),
                  back=make(sk, lambda a, w, h, r: (folds(3, 0.14)(a, w, h, r), vline(a, 8.0, "#000000", 0.42, 0.0, 16.0, 0.24),
                                                    fill(a, 0.0, 6.2, 16.0, 7.9, "#c2c5ca", 0.92),
                                                    fill(a, 0.0, 6.66, 16.0, 7.44, "#e5d148", 0.95),
                                                    fill(a, 7.8, 11.0, 8.2, 16.0, "#000000", 0.6),
                                                    fill(a, 0.0, 15.1, 16.0, 16.0, "#000000", 0.3), a)[5], key="ff_tailb"),
                  side=make(cloth(shade(tan, 0.92), amp=3.6, weave=0.03, key="ff_tails0"),
                            lambda a, w, h, r: (folds(2, 0.12)(a, w, h, r), fill(a, 0.0, 6.2, 16.0, 7.9, "#c2c5ca", 0.92),
                                                fill(a, 0.0, 6.66, 16.0, 7.44, "#e5d148", 0.95),
                                                fill(a, 0.0, 15.1, 16.0, 16.0, "#000000", 0.3), a)[4], key="ff_tails"),
                  top=cloth(tan, key="ff_tailt"), bottom=cloth("#6a5a3e", key="ff_tailbot"))

    return build("CHR-020", "default", "Firefighter", b, look, outfit, arms, legs, after)


# ============================================================================ CHR-021
def police_officer() -> "Character":
    b = male_adult(chest_hw=4.18, chest_hd=2.24, waist_hw=3.86, waist_hd=2.08, shoulder_x=6.36, arm_w=3.94, arm_d=4.04,
                   leg_x=2.08, leg_w=3.92, leg_d=3.92, boot_top=5.4)
    skin_c = "#d8a986"
    shirt_c = "#9db6d0"
    navy = "#1f2c47"
    look = {
        "skin": skin_c,
        "hair": {"base": "#33271f", "light": "#544236", "dark": "#1c1410", "brow": "#2a2019", "style": "crop",
                 "vol": 0.55},
        "hairstyle": "short dark brown hair under the peaked cap",
        "outfit": "generic police officer: light-blue uniform shirt with navy epaulets, silver shield badge and "
                  "nameplate, navy tie area, navy trousers, navy peaked cap with gold badge, black duty belt with "
                  "holster/radio/cuffs, black boots",
        "face": uniform_face(iris="#4f6780", iris_hi="#7c96ae", brow="#2a2019", stubble=0.18, stubble_c="#6a5a4c",
                             hollow=0.24, age=1, smile=0.1, lips="#b07a68", lip_hi="#c68f7c",
                             nose_w=0.76, nose_h=1.85, nose_d=0.58),
    }
    plain_front = uniform_shirt(shirt_c, badge=True, pockets=True, nameplate=True, star_badge=False, badge_col="#cdd2d9")

    def police_front(arr, w, h, rng):
        plain_front(arr, w, h, rng)
        # navy epaulets
        fill(arr, 0.0, 0.0, 2.8, 0.9, navy, 0.88)
        fill(arr, 13.2, 0.0, 16.0, 0.9, navy, 0.88)
        px(arr, 1.3, 0.4, "#c9ccd2", 0.9)
        px(arr, 14.6, 0.4, "#c9ccd2", 0.9)
        return arr

    inner = uniform_inner(shirt_c, police_front, "pol_shirt")
    outfit = {"inner": inner, "pelvis": pelvis_faces(navy, "cloth", key="pol_pelvis", weave=0.02),
              "collar": {"type": "shirt", "color": shirt_c, "paint": cloth(shirt_c, amp=2.6, weave=0.025, key="pol_collar")}}
    arms = matching_arms(shirt_c, skin_c, key="pol_sleeve", mode="long", weave=0.025, cuff=navy)
    legs = trouser_legs(b, navy, boot_colors("#141414", "#0a0a0a"), boot_top=5.4, key="pol_trousers", weave=0.02)

    def after(ch, b, look):
        add_cap(ch, b, color=navy, style="police", badge=True, badge_col="#d9b45a")
        add_duty_pouches(ch, b, color="#121212", side="both", radio=True, holster=True, cuffs=True, buckle_col="#c9ccd2")

    return build("CHR-021", "default", "Police Officer", b, look, outfit, arms, legs, after)


# ============================================================================ CHR-022
def paramedic() -> "Character":
    b = male_adult(chest_hw=4.14, chest_hd=2.22, waist_hw=3.82, waist_hd=2.06, shoulder_x=6.32, arm_w=3.92, arm_d=4.02,
                   leg_x=2.06, leg_w=3.9, leg_d=3.9, boot_top=5.3)
    skin_c = "#d6a582"
    navy = "#1e3a70"
    silver = "#d9dde2"
    look = {
        "skin": skin_c,
        "hair": {"base": "#2c231d", "light": "#4a3b30", "dark": "#17110d", "brow": "#241c17", "style": "crop",
                 "vol": 0.85},
        "hairstyle": "short dark brown hair, neat",
        "outfit": "navy/royal-blue EMS jacket with white/silver reflective stripes and blue Star-of-Life patch on the "
                  "chest and back emblem, navy cargo trousers, black boots, utility belt with radio/pouches/flashlight, "
                  "dark gloves",
        "face": uniform_face(iris="#5c7a5a", iris_hi="#88a784", brow="#241c17", stubble=0.12, stubble_c="#6a5a4c",
                             hollow=0.18, age=1, smile=0.25, lips="#b47c6a", lip_hi="#ca927f",
                             nose_w=0.72, nose_h=1.8, nose_d=0.56),
    }
    base = cloth(navy, amp=3.8, weave=0.028, key="para_jk")

    def star_of_life(arr, cx, cy, r, col="#2f6fc4", bg="#e9eef3"):
        circle(arr, cx, cy, r * 1.22, bg, 0.95)
        circle(arr, cx, cy, r * 1.08, "#ffffff", 0.5)
        circle(arr, cx, cy, r * 0.98, bg, 0.75)
        star(arr, cx, cy, r, r * 0.46, col, 0.96, 6, 0.0)
        star(arr, cx, cy, r * 0.6, r * 0.28, shade(col, 1.28), 0.75, 6, 0.0)
        circle(arr, cx, cy, r * 0.2, "#f2f5f8", 0.9)
        return arr

    def ems_front(arr, w, h, rng):
        folds(2, 0.11)(arr, w, h, rng)
        # collar band
        fill(arr, 3.2, 0.0, 12.8, 1.5, shade(navy, 0.72), 0.9)
        hline(arr, 1.55, "#000000", 0.4, 3.2, 12.8, thick=0.22)
        # zip
        fill(arr, 7.5, 1.4, 8.5, 15.8, "#0d1119", 0.92)
        for y in np.arange(1.8, 15.5, 0.9):
            fill(arr, 7.76, y, 8.24, y + 0.4, "#9aa3ad", 0.8)
        fill(arr, 7.55, 1.0, 8.45, 2.0, "#c9ced4", 0.85)
        # reflective chest band (silver with thin white core)
        fill(arr, 0.0, 6.0, 16.0, 7.25, "#bfc4ca", 0.92, rng, 6)
        fill(arr, 0.0, 6.35, 16.0, 6.9, silver, 0.96, rng, 4)
        # hem band
        fill(arr, 0.0, 14.35, 16.0, 15.15, "#bfc4ca", 0.92, rng, 6)
        fill(arr, 0.0, 14.6, 16.0, 14.9, silver, 0.96)
        # Star of Life chest patch (character's left = viewer right)
        star_of_life(arr, 11.6, 4.25, 1.35)
        # shoulder radio straps / mic loop
        nline(arr, 2.4, 1.6, 2.4, 6.0, "#0c0f15", 0.75, 0.26)
        nline(arr, 2.4, 1.6, 4.4, 2.3, "#0c0f15", 0.75, 0.26)
        # lower pockets
        for (xa, xb) in ((1.2, 5.2), (10.8, 14.8)):
            nline(arr, xa, 10.0, xb, 10.0, "#000000", 0.45, 0.22)
            nline(arr, xa, 10.0, xa, 12.8, "#000000", 0.4, 0.2)
            nline(arr, xb, 10.0, xb, 12.8, "#000000", 0.4, 0.2)
        return arr

    def ems_back(arr, w, h, rng):
        folds(2, 0.12)(arr, w, h, rng)
        fill(arr, 3.2, 0.0, 12.8, 1.5, shade(navy, 0.72), 0.9)
        hline(arr, 1.55, "#000000", 0.4, 3.2, 12.8, thick=0.22)
        vline(arr, 8.0, "#000000", 0.25, 1.6, 15.5, 0.2)
        # reflective bands: shoulder yoke stripe + lower band
        fill(arr, 0.0, 3.9, 16.0, 5.0, "#bfc4ca", 0.92, rng, 6)
        fill(arr, 0.0, 4.2, 16.0, 4.7, silver, 0.96)
        fill(arr, 0.0, 12.0, 16.0, 13.1, "#bfc4ca", 0.92, rng, 6)
        fill(arr, 0.0, 12.3, 16.0, 12.8, silver, 0.96)
        # back emblem: large Star of Life in a round patch + PARAMEDIC text hint
        star_of_life(arr, 8.0, 8.3, 2.55, "#3d7fd0", "#eef2f6")
        for y in (11.25, 11.55):
            for x in np.arange(4.6, 11.6, 0.62):
                fill(arr, x, y, x + 0.4, y + 0.2, "#e9eef3", 0.85)
        fill(arr, 0.0, 15.1, 16.0, 16.0, "#000000", 0.26)
        return arr

    def ems_side(arr, w, h, rng):
        side_draw(yoke=4.4, hem=True, seam_x=8.0)(arr, w, h, rng)
        fill(arr, 0.0, 6.0, 16.0, 7.25, "#bfc4ca", 0.92, rng, 6)
        fill(arr, 0.0, 6.35, 16.0, 6.9, silver, 0.96)
        fill(arr, 0.0, 14.35, 16.0, 15.15, "#bfc4ca", 0.92)
        fill(arr, 0.0, 14.6, 16.0, 14.9, silver, 0.96)
        return arr

    def ems_front_lower(arr, w, h, rng):
        folds(2, 0.11)(arr, w, h, rng)
        fill(arr, 7.5, 0.0, 8.5, 16.0, "#0d1119", 0.92)
        for y in np.arange(0.3, 15.6, 0.9):
            fill(arr, 7.76, y, 8.24, y + 0.4, "#9aa3ad", 0.8)
        fill(arr, 0.0, 13.2, 16.0, 14.6, "#bfc4ca", 0.92, rng, 6)
        fill(arr, 0.0, 13.6, 16.0, 14.2, silver, 0.96)
        fill(arr, 0.0, 15.3, 16.0, 16.0, "#000000", 0.26)
        return arr

    inner = {"front": make(base, ems_front, key="para_f"),
             "back": make(cloth(shade(navy, 0.95), key="para_b0"), ems_back, key="para_b"),
             "side": make(cloth(shade(navy, 0.9), key="para_s0"), ems_side, key="para_s"),
             "top": cloth(shade(navy, 1.05), key="para_t"),
             "front_lower": make(cloth(shade(navy, 0.97), key="para_lf0"), ems_front_lower, key="para_lf"),
             "back_lower": make(cloth(shade(navy, 0.93), key="para_lb0"), compose(back_draw(yoke=None, center_seam=False, hem=False, folds_n=2),
                                                                                  lambda a, w, h, r: (fill(a, 0.0, 12.8, 16.0, 14.1, "#bfc4ca", 0.92),
                                                                                                      fill(a, 0.0, 13.1, 16.0, 13.8, silver, 0.96), a)[2]), key="para_lb"),
             "side_lower": make(cloth(shade(navy, 0.89), key="para_ls0"),
                                lambda a, w, h, r: (folds(1, 0.12)(a, w, h, r), fill(a, 0.0, 12.8, 16.0, 14.1, "#bfc4ca", 0.92),
                                                    fill(a, 0.0, 13.1, 16.0, 13.8, silver, 0.96), a)[3], key="para_ls")}
    trouser_c = "#1f2a44"

    def cargo_outer(seed):
        def d(arr, w, h, rng):
            folds(2, 0.10)(arr, w, h, rng)
            fill(arr, 2.2, 7.2, 13.8, 11.4, "#000000", 0.10)
            nline(arr, 2.2, 7.2, 13.8, 7.2, "#000000", 0.45, 0.26)
            nline(arr, 2.2, 7.2, 2.2, 11.4, "#000000", 0.4, 0.22)
            nline(arr, 13.8, 7.2, 13.8, 11.4, "#000000", 0.4, 0.22)
            nline(arr, 2.2, 11.4, 13.8, 11.4, "#000000", 0.4, 0.22)
            fill(arr, 3.4, 8.1, 12.6, 9.1, "#000000", 0.16)
            return arr
        return d

    tr_faces = {"front": cloth(trouser_c, amp=3.4, weave=0.025, key="para_trf"),
                "back": cloth(shade(trouser_c, 0.9), amp=3.2, key="para_trb"),
                "outer": make(cloth(shade(trouser_c, 1.06), amp=3.2, key="para_tro0"), cargo_outer("a"), key="para_tro"),
                "inner": cloth(shade(trouser_c, 0.78), amp=3.2, key="para_tri"),
                "up": cloth(trouser_c, key="para_tru")}
    outfit = {"inner": inner, "pelvis": pelvis_faces(trouser_c, "cloth", key="para_pelvis", weave=0.025),
              "belt": {"color": "#15181d", "half_width": 0.9, "buckle_color": "#b9bec4"},
              "collar": {"type": "polo", "color": shade(navy, 0.72), "paint": cloth(shade(navy, 0.72), amp=3.0, weave=0.028, key="para_collar")}}
    arms = {"mode": "long", "upper": sleeve_sec(cloth(navy, amp=3.8, weave=0.028, key="para_sl_u"),
                                                outer=make(cloth(shade(navy, 1.04), key="para_sl_uo0"),
                                                           lambda a, w, h, r: (fill(a, 0.0, 11.2, 16.0, 13.2, "#bfc4ca", 0.92),
                                                                               fill(a, 0.0, 11.55, 16.0, 12.85, silver, 0.96), a)[2], key="para_sl_uo")),
            "lower": sleeve_sec(cloth(shade(navy, 0.96), amp=3.8, weave=0.028, key="para_sl_l")),
            "hand": hand_sec(skin_c, glove="#22262c"), "cuff": sleeve_sec(cloth(shade(navy, 0.8), amp=3.0, key="para_cuff")),
            "glove_cuff": sleeve_sec(leather("#22262c", amp=3.0, key="para_gcuff"))}
    legs = {"kind": "long", "upper": tr_faces, "lower": tr_faces, "cuff": True,
            "cuff_paint": cloth(shade(trouser_c, 1.14), key="para_cuffp"), "boot_top": 5.3, "foot_top": 2.1,
            "shoes": boot_colors("#161616", "#0a0a0a")}

    def after(ch, b, look):
        add_belt_pouches_simple(ch, b, color="#15181d", radio=True, pouch=True, flash=True)

    return build("CHR-022", "default", "Paramedic", b, look, outfit, arms, legs, after)


# ============================================================================ CHR-023 civilians
def civil_male_01() -> "Character":
    b = male_adult(chest_hw=4.2, chest_hd=2.26, waist_hw=3.98, waist_hd=2.14, shoulder_x=6.36, arm_w=3.94, arm_d=4.04,
                   leg_x=2.08, leg_w=3.94, leg_d=3.94, boot_top=5.0, head_hw=4.02, head_h=7.95)
    skin_c = "#d5a583"
    stache = [(4, 11, "#5a4636", 0.85), (5, 11, "#5a4636", 0.95), (6, 11, "#5a4636", 0.95), (7, 11, "#5a4636", 0.95),
              (8, 11, "#5a4636", 0.95), (9, 11, "#5a4636", 0.95), (10, 11, "#5a4636", 0.95), (11, 11, "#5a4636", 0.85),
              (4, 10, "#5a4636", 0.5), (11, 10, "#5a4636", 0.5)]
    look = {
        "skin": skin_c,
        "hair": {"base": "#5c4b3a", "light": "#84705a", "dark": "#3a2e22", "brow": "#4c3d2f", "style": "crop",
                 "vol": 0.8},
        "hairstyle": "short brown-grey hair, side combed",
        "outfit": "beige-brown zip-up casual jacket over a green tee, khaki trousers, brown shoes, brown mustache",
        "face": uniform_face(iris="#6a5a44", iris_hi="#94805f", brow="#4c3d2f", stubble=0.3, stubble_c="#8c7f72",
                             hollow=0.34, age=2, smile=-0.15, lips="#a87a68", lip_hi="#bd8f7b",
                             nose_w=0.8, nose_h=1.9, nose_d=0.6, marks=stache),
    }
    tee_c = "#4f7a4a"
    inner = plain_tee(tee_c, skin_c, neck="crew", key="cm1_tee")
    jk_c = "#a08a6c"
    jk_base = cloth(jk_c, amp=3.8, weave=0.03, key="cm1_jk")

    def zip_front(arr, w, h, rng):
        jacket_draw(inner=tee_c, style="zip", panel=4.6, lapel=False, pockets="slash", zipper=True, trim="#6a5a46",
                    draw_inner=folds(2, 0.10), yoke=True, hem=True, v_depth=3.4)(arr, w, h, rng)
        return arr

    outer = simple_outer(jk_base, front=zip_front, key="cm1_outer", pad=0.36, bottom=14.1)
    khaki = "#9a8a68"
    outfit = {"inner": inner, "outer": outer, "pelvis": pelvis_faces(khaki, "cloth", key="cm1_pelvis", weave=0.02),
              "belt": {"color": "#3a2c20", "half_width": 0.85, "buckle_color": "#b9a878"},
              "collar": {"type": "polo", "color": jk_c, "paint": cloth(jk_c, amp=3.2, weave=0.03, key="cm1_collar")}}
    arms = matching_arms(jk_c, skin_c, key="cm1_sleeve", weave=0.03, cuff=shade(jk_c, 0.84))
    legs = trouser_legs(b, khaki, shoe_colors("#5a3e2a", "#231710"), boot_top=5.0, key="cm1_khaki", weave=0.02)
    return build("CHR-023", "male_01", "Civilian Man (Mustache)", b, look, outfit, arms, legs)


def civil_female_01() -> "Character":
    b = female_curvy(chest_hw=3.82, chest_hd=2.12, waist_hw=3.38, waist_hd=1.98, hip_y=12.35, shoulder_x=5.86,
                     arm_w=3.4, arm_d=3.54, leg_x=1.9, leg_w=3.6, boot_top=4.4)
    skin_c = "#e0b092"
    look = {
        "skin": skin_c,
        "hair": {"base": "#8a4a2a", "light": "#b86c42", "dark": "#5a2c16", "brow": "#6e3a20", "style": "bob",
                 "length": 3.6, "curl": 0.35},
        "hairstyle": "auburn bob, softly curled under at the jaw",
        "outfit": "cream knit cardigan worn open over a rose-pink blouse, navy trousers, dark flats",
        "face": uniform_face(iris="#6a7d52", iris_hi="#93a676", brow="#6e3a20", stubble=0.0, hollow=0.2, age=1,
                             smile=0.35, lips="#b76e72", lip_hi="#cf878a", lash="#4a2a1c", lashes=0.55, blush=0.24,
                             blush_c="#dd9384", nose_w=0.5, nose_h=1.2, nose_d=0.34, mouth_w=3),
    }
    rose = "#c9858f"
    blouse_base = cloth(rose, amp=3.0, weave=0.02, key="cf1_blouse")

    def blouse_front(arr, w, h, rng):
        folds(2, 0.10)(arr, w, h, rng)
        fill(arr, 7.4, 2.6, 8.6, 16.0, "#000000", 0.10)
        for y in (4.2, 6.8, 9.4, 12.0, 14.6):
            circle(arr, 8.0, y, 0.34, "#000000", 0.42)
            circle(arr, 7.92, y, 0.19, "#f0e0e2", 0.9)
        collar_wings(arr, rose, wing_col=shade(rose, 0.86), inner="#d9b09a")
        return arr

    inner = {"front": make(blouse_base, blouse_front, key="cf1_bf"),
             "back": make(cloth(shade(rose, 0.96), key="cf1_bb0"), back_draw(yoke=None, center_seam=False, hem=False, folds_n=2), key="cf1_bb"),
             "side": make(cloth(shade(rose, 0.92), key="cf1_bs0"), side_draw(yoke=None, hem=False, seam_x=4.0), key="cf1_bs"),
             "top": cloth(rose, key="cf1_bt"),
             "front_lower": make(cloth(shade(rose, 0.95), key="cf1_blf0"), folds(2, 0.10), key="cf1_blf"),
             "back_lower": cloth(shade(rose, 0.93), key="cf1_blb"), "side_lower": cloth(shade(rose, 0.88), key="cf1_bls")}
    card_c = "#e3d7bf"
    card_base = cloth(card_c, amp=3.4, weave=0.03, key="cf1_card")

    def card_back(arr, w, h, rng):
        folds(2, 0.12)(arr, w, h, rng)
        for x in np.arange(1.0, 16.0, 1.15):
            vline(arr, x, "#000000", 0.15, 1.0, 15.2, thick=0.26)
            vline(arr, x + 0.55, "#ffffff", 0.06, 1.2, 15.0, thick=0.16)
        fill(arr, 0.0, 14.2, 16.0, 16.0, "#000000", 0.22)
        return arr

    def card_side(arr, w, h, rng):
        side_draw(yoke=3.0, hem=True, seam_x=8.0)(arr, w, h, rng)
        for x in np.arange(2.0, 15.0, 1.6):
            vline(arr, x, "#000000", 0.15, 0.0, 15.0, thick=0.24)
        return arr

    outer = {"front": make(card_base, cardigan_draw(inner=rose, panel=4.5, buttons=4, button_col="#8a6a4a",
                                                   draw_inner=blouse_front, knit="#6a5a44"), key="cf1_cf"),
             "back": make(cloth(shade(card_c, 0.95), key="cf1_cb0"), card_back, key="cf1_cb"),
             "side": make(cloth(shade(card_c, 0.9), key="cf1_cs0"), card_side, key="cf1_cs"),
             "top": cloth(card_c, key="cf1_ct"), "pad": 0.36, "bottom": 13.95}
    navy = "#26324a"
    outfit = {"inner": inner, "outer": outer, "pelvis": pelvis_faces(navy, "cloth", key="cf1_pelvis", weave=0.02),
              "collar": {"type": "shirt", "color": rose, "paint": cloth(rose, amp=2.6, weave=0.02, key="cf1_collar")}}
    arms = matching_arms(card_c, skin_c, key="cf1_sleeve", weave=0.03, cuff=shade(card_c, 0.84))
    legs = trouser_legs(b, navy, {"kind": "dress", "boot": "#4a2a28", "sole": "#1c100e"}, boot_top=4.4,
                        key="cf1_trousers", weave=0.02)
    legs["foot_top"] = 1.9
    return build("CHR-023", "female_01", "Civilian Woman (Auburn Bob)", b, look, outfit, arms, legs)


def civil_male_02() -> "Character":
    b = male_adult(chest_hw=4.04, chest_hd=2.14, waist_hw=3.68, waist_hd=2.0, shoulder_x=6.16, arm_w=3.74, arm_d=3.86,
                   leg_x=2.0, leg_w=3.72, leg_d=3.78, boot_top=5.2)
    skin_c = "#dcab88"
    look = {
        "skin": skin_c,
        "hair": {"base": "#15161a", "light": "#2e3038", "dark": "#08090b", "brow": "#111216", "style": "spiky",
                 "vol": 0.95},
        "hairstyle": "short black hair styled up in soft spikes",
        "outfit": "blue zip hoodie worn open over a white tee, dark jeans, grey/white sneakers",
        "face": uniform_face(iris="#4f5a3a", iris_hi="#7a875c", brow="#111216", stubble=0.08, stubble_c="#6a5a4c",
                             hollow=0.14, age=0, smile=0.45, lips="#bd7f6e", lip_hi="#d49583",
                             nose_w=0.7, nose_h=1.7, nose_d=0.52),
    }
    inner = plain_tee("#ecebe5", skin_c, neck="crew", key="cm2_tee")
    hood_c = "#2f5f9e"
    hood_base = cloth(hood_c, amp=3.8, weave=0.035, key="cm2_hood")

    def hood_front(arr, w, h, rng):
        jacket_draw(inner="#ecebe5", style="open", panel=4.7, lapel=False, pockets="slash", zipper=True, trim="#c9d2dc",
                    draw_inner=compose(folds(2, 0.10), hoodie_strings(y_end=6.4)), yoke=False, hem=True)(arr, w, h, rng)
        return arr

    outer = simple_outer(hood_base, front=hood_front, key="cm2_outer", pad=0.38, bottom=14.2,
                         back=back_draw(yoke=None, center_seam=False, hem=True, folds_n=2))
    jeans_c = "#2b3a52"
    outfit = {"inner": inner, "outer": outer, "pelvis": pelvis_faces(jeans_c, "denim", key="cm2_pelvis"),
              "collar": {"type": "hood", "color": hood_c, "paint": cloth(hood_c, amp=3.2, weave=0.035, key="cm2_collar")}}
    arms = matching_arms(hood_c, skin_c, key="cm2_sleeve", weave=0.035, cuff=shade(hood_c, 0.82))
    legs = denim_legs(b, jeans_c, sneaker_colors("#e4e1d9", "#c6c2b7", accent="#2f5f9e"), boot_top=5.2, key="cm2_jeans")
    return build("CHR-023", "male_02", "Civilian Young Man (Hoodie)", b, look, outfit, arms, legs)


def civil_female_02() -> "Character":
    b = female_adult(chest_hw=3.76, chest_hd=2.08, waist_hw=3.22, waist_hd=1.88, hip_y=12.3, shoulder_x=5.78,
                     arm_w=3.34, arm_d=3.48, leg_x=1.86, leg_w=3.54, boot_top=5.2)
    skin_c = "#e2b697"
    look = {
        "skin": skin_c,
        "hair": {"base": "#d6ad5e", "light": "#f0d48c", "dark": "#a07836", "brow": "#9a7a42", "style": "ponytail",
                 "length": 7.0, "high": True, "tail_w": 1.9},
        "hairstyle": "blonde hair pulled back into a high ponytail",
        "outfit": "denim jacket worn open over a lavender top, dark jeans, brown ankle boots",
        "face": uniform_face(iris="#5c7fa6", iris_hi="#8cb0d4", brow="#9a7a42", stubble=0.0, hollow=0.12, age=0,
                             smile=0.5, lips="#c9807a", lip_hi="#df9b93", lash="#5a4024", lashes=0.6, blush=0.24,
                             blush_c="#e09a8a", nose_w=0.5, nose_h=1.2, nose_d=0.34, mouth_w=3),
    }
    inner = plain_tee("#b9a0d0", skin_c, neck="scoop", key="cf2_top")
    denim_c = "#6f8fb5"
    dbase = denim(denim_c, key="cf2_dj")
    outer = simple_outer(dbase,
                         front=jacket_draw(inner="#b9a0d0", style="open", panel=4.8, lapel=True, pockets="patch",
                                           zipper=False, trim="#d9b98a", draw_inner=folds(2, 0.10), yoke=True, hem=True),
                         back=back_draw(yoke=4.6, center_seam=True, hem=True, bands=None, folds_n=2),
                         key="cf2_outer", pad=0.36, bottom=14.15)
    jeans_c = "#2f3d56"
    outfit = {"inner": inner, "outer": outer, "pelvis": pelvis_faces(jeans_c, "denim", key="cf2_pelvis"),
              "belt": {"color": "#2a2018", "half_width": 0.78, "buckle_color": "#c9b27a"},
              "collar": {"type": "jacket", "color": denim_c, "paint": denim(denim_c, key="cf2_collar")}}
    arms = matching_arms(denim_c, skin_c, material="denim", key="cf2_sleeve", cuff=shade(denim_c, 0.84))
    legs = denim_legs(b, jeans_c, boot_colors("#5a3a26", "#1f140d"), boot_top=5.2, key="cf2_jeans")
    return build("CHR-023", "female_02", "Civilian Young Woman (Denim Jacket)", b, look, outfit, arms, legs)


# ============================================================================ CHR-024 divers
def _diver(asset_variant, title, b, skin_c, hair_spec, main, accent, stripe, tank_col, band_col, valve_col, hose_col,
           tank_accent, fin_col, fin_edge, glass, frame, strap, snorkel_col, mask_style, weight_col):
    look = {
        "skin": skin_c,
        "hair": hair_spec,
        "hairstyle": hair_spec.get("desc", "short hair under the mask strap"),
        "outfit": (f"diving wetsuit ({main}) with {stripe} stripe, hooded dive mask with tinted lens and strap, snorkel, "
                   f"mouthpiece, gloves, {fin_col} fins, scuba tank on the back with valve and hose, weight belt"),
        "face": uniform_face(skin_hi=shade(skin_c, 1.1), skin_shadow=shade(skin_c, 0.86), iris="#4f6b82", iris_hi="#7c9ab0",
                             brow=hair_spec["brow"], stubble=0.2, stubble_c=shade(skin_c, 0.6), hollow=0.2, age=1,
                             smile=0.15, lips=shade(skin_c, 0.8), lip_hi=shade(skin_c, 0.92),
                             nose_w=0.76, nose_h=1.85, nose_d=0.58),
    }
    ws_base = cloth(main, amp=3.4, weave=0.03, key="dv_suit")

    def ws_front(arr, w, h, rng):
        wetsuit_draw(main=main, accent=accent, stripe=stripe, zipper=True, collar=True)(arr, w, h, rng)
        return arr

    def ws_back(arr, w, h, rng):
        wetsuit_draw(main=shade(main, 0.94), accent=accent, stripe=stripe, zipper=False, collar=True)(arr, w, h, rng)
        vline(arr, 8.0, "#000000", 0.4, 1.6, 15.6, 0.22)
        return arr

    def ws_side(arr, w, h, rng):
        side_draw(yoke=4.0, hem=True, seam_x=8.0)(arr, w, h, rng)
        fill(arr, 0.0, 3.2, 16.0, 4.25, stripe, 0.9)
        fill(arr, 0.0, 4.45, 16.0, 4.75, "#d8dde2", 0.75)
        return arr

    def ws_front_lower(arr, w, h, rng):
        folds(2, 0.10)(arr, w, h, rng)
        fill(arr, 7.55, 0.0, 8.45, 16.0, "#0c0d0f", 0.9)
        for y in np.arange(0.4, 15.5, 0.95):
            fill(arr, 7.78, y, 8.22, y + 0.38, "#8d949c", 0.8)
        for xa, xb in ((0.0, 1.5), (14.5, 16.0)):
            fill(arr, xa, 0.0, xb, 16.0, accent, 0.55)
        nline(arr, 1.7, 0.0, 2.4, 16.0, "#000000", 0.55, 0.24)
        nline(arr, 14.3, 0.0, 13.6, 16.0, "#000000", 0.55, 0.24)
        hline(arr, 15.2, "#000000", 0.3, thick=0.26)
        return arr

    inner = {"front": make(ws_base, ws_front, key="dv_f"),
             "back": make(cloth(shade(main, 0.95), amp=3.2, weave=0.03, key="dv_b0"), ws_back, key="dv_b"),
             "side": make(cloth(shade(main, 0.9), amp=3.2, weave=0.03, key="dv_s0"), ws_side, key="dv_s"),
             "top": cloth(shade(main, 1.05), key="dv_t"),
             "front_lower": make(cloth(shade(main, 0.97), amp=3.4, weave=0.03, key="dv_lf0"), ws_front_lower, key="dv_lf"),
             "back_lower": make(cloth(shade(main, 0.92), amp=3.2, weave=0.03, key="dv_lb0"),
                               lambda a, w, h, r: (folds(2, 0.10)(a, w, h, r), fill(a, 0.0, 3.3, 16.0, 4.4, stripe, 0.9),
                                                   fill(a, 0.0, 4.5, 16.0, 4.85, "#d8dde2", 0.75),
                                                   vline(a, 8.0, "#000000", 0.4, 0.0, 16.0, 0.22), a)[4], key="dv_lb"),
             "side_lower": make(cloth(shade(main, 0.88), amp=3.2, weave=0.03, key="dv_ls0"),
                                lambda a, w, h, r: (folds(1, 0.10)(a, w, h, r), fill(a, 0.0, 3.3, 16.0, 4.4, stripe, 0.9),
                                                    fill(a, 0.0, 4.5, 16.0, 4.85, "#d8dde2", 0.75), a)[3], key="dv_ls")}
    suit = {"front": make(cloth(main, amp=3.4, weave=0.03, key="dv_lg0"), folds(1, 0.10), key="dv_lgf"),
            "back": cloth(shade(main, 0.93), amp=3.2, weave=0.03, key="dv_lgb"),
            "outer": cloth(shade(main, 1.06), amp=3.2, weave=0.03, key="dv_lgo"),
            "inner": cloth(shade(main, 0.8), amp=3.2, weave=0.03, key="dv_lgi"),
            "up": cloth(main, amp=3.0, key="dv_lgu")}
    legs = {"kind": "wetsuit", "upper": suit, "lower": suit, "boot_top": b.boot_top,
            "shoes": {"kind": "fins", "boot": shade(main, 0.9), "fin": fin_col, "fin_edge": fin_edge}}
    outfit = {"inner": inner, "pelvis": pelvis_faces(main, "cloth", key="dv_pelvis", weave=0.03)}
    sl = sleeve_sec(cloth(main, amp=3.4, weave=0.03, key="dv_sl_u"),
                    outer=make(cloth(shade(main, 1.04), key="dv_sl_uo0"),
                               lambda a, w, h, r: (fill(a, 0.0, 3.0, 16.0, 4.6, stripe, 0.9),
                                                   fill(a, 0.0, 4.9, 16.0, 5.3, "#d8dde2", 0.7), a)[2], key="dv_sl_uo"))
    arms = {"mode": "long", "upper": sl, "lower": sleeve_sec(cloth(shade(main, 0.96), amp=3.4, weave=0.03, key="dv_sl_l")),
            "hand": hand_sec(skin_c, glove=shade(main, 0.85)), "cuff": sleeve_sec(cloth(shade(main, 0.78), amp=3.0, key="dv_cuff")),
            "glove_cuff": sleeve_sec(leather(shade(main, 0.85), amp=3.0, key="dv_gcuff"))}

    def after(ch, b, look):
        add_dive_weights(ch, b, color=weight_col, buckle="#c9b46a", front_pouch=True)
        add_scuba_tank(ch, b, tank_col=tank_col, band_col=band_col, valve_col=valve_col, hose_col=hose_col, pad=0.36,
                       accent=tank_accent)
        add_dive_mask(ch, b, frame=frame, strap=strap, glass=glass, style=mask_style, snorkel=True,
                      snorkel_col=snorkel_col, mouthpiece=True)

    return build(asset_variant[0], asset_variant[1], title, b, look, outfit, arms, legs, after)


def diver_a() -> "Character":
    b = male_broad(chest_hw=4.4, chest_hd=2.32, waist_hw=4.0, waist_hd=2.16, shoulder_x=6.6, arm_w=4.1, arm_d=4.18,
                   leg_x=2.14, leg_w=4.04, leg_d=4.0, boot_top=5.0)
    hair = {"base": "#2a221d", "light": "#4c3d32", "dark": "#17110d", "brow": "#241c17", "style": "crop", "vol": 0.8,
            "desc": "short dark hair under the mask strap"}
    return _diver(("CHR-024", "diver_a"), "Diver A (Wetsuit, Blue Fins)", b, "#d0a07d", hair,
                  main="#1c2025", accent="#2a3138", stripe="#e8862a", tank_col="#8d99a6", band_col="#2d333b",
                  valve_col="#d3b24a", hose_col="#14171b", tank_accent="#e8862a", fin_col="#2f6f9e", fin_edge="#1a222c",
                  glass="#5f97ad", frame="#20262d", strap="#14181c", snorkel_col="#e0c24a", mask_style="single",
                  weight_col="#2a2c2f")


def diver_b() -> "Character":
    b = male_slim(chest_hw=4.0, chest_hd=2.1, waist_hw=3.62, waist_hd=1.96, shoulder_x=6.12, arm_w=3.68, arm_d=3.8,
                  leg_x=1.99, leg_w=3.68, leg_d=3.76, boot_top=4.9, torso_top=23.55, head_h=7.8, head_hw=3.94)
    hair = {"base": "#c9a86a", "light": "#e6cd94", "dark": "#93763e", "brow": "#a88a52", "style": "shaved", "vol": 0.5,
            "desc": "short cropped blond hair under the mask strap"}
    return _diver(("CHR-024", "diver_b"), "Diver B (Wetsuit, Red Fins)", b, "#d8aa86", hair,
                  main="#1a1e23", accent="#20303c", stripe="#2fa3b8", tank_col="#d9a43a", band_col="#2a2d31",
                  valve_col="#d8dde2", hose_col="#14171b", tank_accent="#2fa3b8", fin_col="#b8322a", fin_edge="#1a222c",
                  glass="#6aa7b8", frame="#1c2228", strap="#12161a", snorkel_col="#d9dde2", mask_style="double",
                  weight_col="#2c2f33")


# ============================================================================ CHR-025 clerks
def motel_clerk() -> "Character":
    b = male_adult(chest_hw=4.12, chest_hd=2.24, waist_hw=3.98, waist_hd=2.16, shoulder_x=6.3, arm_w=3.9, arm_d=4.0,
                   leg_x=2.06, leg_w=3.9, leg_d=3.9, boot_top=4.8, head_hw=4.0, head_h=7.9)
    skin_c = "#d2a380"
    stache = [(4, 11, "#6a5c4c", 0.85), (5, 11, "#6a5c4c", 0.95), (6, 11, "#6a5c4c", 0.95), (7, 11, "#6a5c4c", 0.95),
              (8, 11, "#6a5c4c", 0.95), (9, 11, "#6a5c4c", 0.95), (10, 11, "#6a5c4c", 0.95), (11, 11, "#6a5c4c", 0.85)]
    look = {
        "skin": skin_c,
        "hair": {"base": "#6a5c4c", "light": "#928370", "dark": "#443a2e", "brow": "#574a3c", "style": "crop",
                 "vol": 0.78},
        "hairstyle": "short brown-grey hair, tired side part",
        "outfit": "olive-brown open knit cardigan over a pale-yellow shirt, dark trousers, brown shoes, grey-brown "
                  "mustache (tired night-shift motel clerk)",
        "face": uniform_face(iris="#6a5f4c", iris_hi="#92866e", brow="#574a3c", stubble=0.26, stubble_c="#8c8174",
                             hollow=0.4, age=3, smile=-0.35, lips="#a87a68", lip_hi="#bd8f7b",
                             nose_w=0.8, nose_h=1.95, nose_d=0.62, marks=stache + [(2, 9, "#4a3c30", 0.3), (3, 9, "#4a3c30", 0.3),
                                                                                      (12, 9, "#4a3c30", 0.3), (13, 9, "#4a3c30", 0.3)]),
    }
    shirt_c = "#e6dca6"
    shirt_base = cloth(shirt_c, amp=3.0, weave=0.02, key="mc_shirt")

    def shirt_detail(arr, w, h, rng):
        folds(2, 0.10)(arr, w, h, rng)
        fill(arr, 7.3, 3.0, 8.7, 16.0, "#000000", 0.10)
        nline(arr, 8.7, 3.2, 8.7, 15.9, "#000000", 0.36, 0.2)
        for y in (4.2, 6.6, 9.0, 11.4, 13.8):
            circle(arr, 8.0, y, 0.34, "#000000", 0.42)
            circle(arr, 7.92, y, 0.19, "#f5efd0", 0.9)
        collar_wings(arr, shirt_c, wing_col=shade(shirt_c, 0.88), inner="#c9a288")
        return arr

    inner = {"front": make(shirt_base, shirt_detail, key="mc_sf"),
             "back": make(cloth(shade(shirt_c, 0.96), key="mc_sb0"), back_draw(yoke=4.4, center_seam=True, hem=False, folds_n=2), key="mc_sb"),
             "side": make(cloth(shade(shirt_c, 0.92), key="mc_ss0"), side_draw(yoke=None, hem=False, seam_x=4.0), key="mc_ss"),
             "top": cloth(shirt_c, key="mc_st")}
    card_c = "#7a6a45"
    card_base = cloth(card_c, amp=3.8, weave=0.03, key="mc_card")

    def card_back(arr, w, h, rng):
        folds(2, 0.12)(arr, w, h, rng)
        for x in np.arange(1.0, 16.0, 1.15):
            vline(arr, x, "#000000", 0.16, 1.0, 15.2, thick=0.26)
            vline(arr, x + 0.55, "#ffffff", 0.05, 1.2, 15.0, thick=0.16)
        fill(arr, 0.0, 14.2, 16.0, 16.0, "#000000", 0.24)
        return arr

    def card_side(arr, w, h, rng):
        side_draw(yoke=3.0, hem=True, seam_x=8.0)(arr, w, h, rng)
        for x in np.arange(2.0, 15.0, 1.6):
            vline(arr, x, "#000000", 0.16, 0.0, 15.0, thick=0.24)
        return arr

    outer = {"front": make(card_base, cardigan_draw(inner=shirt_c, panel=4.4, buttons=4, button_col="#3a2e20",
                                                   draw_inner=shirt_detail, knit="#3a3220"), key="mc_cf"),
             "back": make(cloth(shade(card_c, 0.95), key="mc_cb0"), card_back, key="mc_cb"),
             "side": make(cloth(shade(card_c, 0.9), key="mc_cs0"), card_side, key="mc_cs"),
             "top": cloth(card_c, key="mc_ct"), "pad": 0.36, "bottom": 14.05}
    trouser_c = "#3a3632"
    outfit = {"inner": inner, "outer": outer, "pelvis": pelvis_faces(trouser_c, "cloth", key="mc_pelvis", weave=0.02),
              "belt": {"color": "#241c16", "half_width": 0.85, "buckle_color": "#9a8a6a"},
              "collar": {"type": "shirt", "color": shirt_c, "paint": cloth(shirt_c, amp=2.6, weave=0.02, key="mc_collar")}}
    arms = matching_arms(card_c, skin_c, key="mc_sleeve", weave=0.03, cuff=shade(card_c, 0.82))
    legs = trouser_legs(b, trouser_c, shoe_colors("#5a3e2a", "#231710"), boot_top=4.8, key="mc_trousers", weave=0.02)
    return build("CHR-025", "motel_clerk", "Motel Clerk (Tired Man)", b, look, outfit, arms, legs)


def hotel_clerk() -> "Character":
    b = female_adult(chest_hw=3.74, chest_hd=2.06, waist_hw=3.2, waist_hd=1.86, hip_y=12.3, shoulder_x=5.76,
                     arm_w=3.32, arm_d=3.46, leg_x=1.84, leg_w=3.5, boot_top=4.5)
    skin_c = "#dcae90"
    look = {
        "skin": skin_c,
        "hair": {"base": "#2a1e18", "light": "#48362c", "dark": "#140d0a", "brow": "#221812", "style": "bun",
                 "bun_size": 2.3},
        "hairstyle": "dark brown hair swept back into a neat bun",
        "outfit": "crisp white button-front shirt with a burgundy necktie, black trousers, black dress shoes, "
                  "engraved name badge (professional hotel front desk)",
        "face": uniform_face(iris="#5a4636", iris_hi="#86694e", brow="#221812", stubble=0.0, hollow=0.18, age=0,
                             smile=0.3, lips="#b56f6a", lip_hi="#cd8781", lash="#1c1310", lashes=0.55, blush=0.18,
                             blush_c="#dd9384", nose_w=0.5, nose_h=1.2, nose_d=0.34, mouth_w=3),
    }
    shirt_c = "#efeee8"
    blouse_front = uniform_shirt(shirt_c, badge=False, pockets=False, tie=True, tie_col="#6e1f2c", nameplate=True,
                                 epaulets=False, star_badge=False)
    inner = uniform_inner(shirt_c, blouse_front, "hc_shirt")
    black = "#1b1b1f"
    outfit = {"inner": inner, "pelvis": pelvis_faces(black, "cloth", key="hc_pelvis", weave=0.02),
              "belt": {"color": "#111114", "half_width": 0.7, "buckle_color": "#c9c9ce"},
              "collar": {"type": "shirt", "color": shirt_c, "paint": cloth(shirt_c, amp=2.4, weave=0.025, key="hc_collar")}}
    arms = matching_arms(shirt_c, skin_c, key="hc_sleeve", weave=0.025, cuff=shade(shirt_c, 0.88))
    legs = trouser_legs(b, black, dress_shoe_colors("#111114", "#08080a"), boot_top=4.5, key="hc_trousers", weave=0.02)
    legs["foot_top"] = 1.9

    def after(ch, b, look):
        # small rectangular name badge on the character's left chest (viewer right)
        z = -(b.chest_hd + 0.18)
        y1 = b.torso_top - 3.3
        badge_p = make(cloth("#e9e7e0", amp=1.5, key="hc_badge_b"),
                       lambda a, w, h, r: (fill(a, 0.0, 0.0, 16.0, 2.2, "#8a1c2a", 0.95),
                                           fill(a, 2.5, 4.6, 13.5, 6.4, "#3a3a3a", 0.75),
                                           fill(a, 2.5, 8.2, 11.0, 9.8, "#3a3a3a", 0.6),
                                           fill(a, 2.5, 11.6, 12.0, 13.0, "#3a3a3a", 0.45), a)[4], key="hc_badge")
        ch.cube("name_badge", "body", (-3.75, y1 - 1.05, z - 0.16), (-1.55, y1 + 1.05, z + 0.05),
                all=metal("#c9ccd2", key="hc_badge_rim"), north=badge_p, up=flat("#dfe2e6"), down=flat("#9a9da3"),
                east=flat("#b9bcc2"), west=flat("#b9bcc2"))

    return build("CHR-025", "hotel_clerk", "Hotel Clerk (Front Desk)", b, look, outfit, arms, legs, after)


BUILDERS = {
    "CHR-019:child_a": ghost_child_a,
    "CHR-019:child_b": ghost_child_b,
    "CHR-020:default": firefighter,
    "CHR-021:default": police_officer,
    "CHR-022:default": paramedic,
    "CHR-023:male_01": civil_male_01,
    "CHR-023:female_01": civil_female_01,
    "CHR-023:male_02": civil_male_02,
    "CHR-023:female_02": civil_female_02,
    "CHR-024:diver_a": diver_a,
    "CHR-024:diver_b": diver_b,
    "CHR-025:motel_clerk": motel_clerk,
    "CHR-025:hotel_clerk": hotel_clerk,
}
