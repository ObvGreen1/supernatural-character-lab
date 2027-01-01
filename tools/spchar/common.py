"""Shared body presets, reusable leg/arm builders and small painter helpers."""
from __future__ import annotations

import numpy as np

from art import P, _c, cloth, denim, gradient, leather, metal, shade, skin, stripes, to_img
from base import Body
from draw import make, nline, fill
from paints import tee_inner
from wardrobe import sec


def _with(b: Body, **kw) -> Body:
    d = dict(b.__dict__)
    d.update(kw)
    return Body(**d)


# --------------------------------------------------------------- body presets
def _preset(defaults: dict, kw: dict) -> Body:
    d = dict(defaults)
    d.update(kw)
    return Body(**d)


def male_adult(**kw) -> Body:
    return _preset(dict(hip_y=12.0, torso_top=24.0, chest_hw=4.15, chest_hd=2.2, waist_hw=3.85, waist_hd=2.05,
                        shoulder_x=6.3, arm_w=3.9, arm_d=4.0, arm_len=14.6, leg_x=2.08, leg_w=3.9, leg_d=3.9,
                        head_hw=4.0, head_h=8.0, head_hd=4.0, neck_hw=1.6, boot_top=5.3, female=False), kw)


def male_broad(**kw) -> Body:
    return male_adult(**{"chest_hw": 4.45, "chest_hd": 2.35, "waist_hw": 4.05, "waist_hd": 2.2,
                         "shoulder_x": 6.65, "arm_w": 4.15, "arm_d": 4.2, "leg_x": 2.15, "leg_w": 4.05,
                         "leg_d": 4.0, "head_hw": 4.1, "head_h": 8.0, "head_hd": 4.05, **kw})


def male_slim(**kw) -> Body:
    return male_adult(**{"chest_hw": 4.0, "chest_hd": 2.1, "waist_hw": 3.6, "waist_hd": 1.95, "shoulder_x": 6.1,
                         "arm_w": 3.65, "arm_d": 3.8, "leg_x": 1.98, "leg_w": 3.65, "leg_d": 3.75, **kw})


def male_tall(**kw) -> Body:
    return male_slim(**{"torso_top": 24.75, "head_h": 8.15, "head_hd": 3.95, "hip_y": 12.35, "neck_hw": 1.62,
                        "arm_len": 15.15, "boot_top": 5.4, **kw})


def male_older(**kw) -> Body:
    return male_adult(**{"waist_hw": 4.0, "waist_hd": 2.2, "chest_hw": 4.1, "chest_hd": 2.25, **kw})


def female_adult(**kw) -> Body:
    return _preset(dict(hip_y=12.3, torso_top=23.8, chest_hw=3.78, chest_hd=2.08, waist_hw=3.22, waist_hd=1.88,
                        shoulder_x=5.8, arm_w=3.35, arm_d=3.5, arm_len=14.25, leg_x=1.86, leg_w=3.55, leg_d=3.72,
                        head_hw=3.72, head_h=7.75, head_hd=3.9, neck_hw=1.32, boot_top=5.0, female=True), kw)


def female_curvy(**kw) -> Body:
    return female_adult(**{"waist_hw": 3.42, "waist_hd": 2.0, "hip_y": 12.35, "leg_x": 1.92, "leg_w": 3.7, **kw})


def female_petite(**kw) -> Body:
    return female_adult(**{"torso_top": 23.3, "head_h": 7.5, "hip_y": 11.9, "arm_len": 13.8, "shoulder_x": 5.55,
                           "chest_hw": 3.6, "waist_hw": 3.1, **kw})


def child_body(age=6, **kw) -> Body:
    """Age roughly 4-6. Bigger head, short limbs, narrower shoulders."""
    if age <= 4:
        d = dict(hip_y=7.5, torso_top=14.5, chest_hw=3.3, chest_hd=1.9, waist_hw=3.05, waist_hd=1.8,
                 shoulder_x=4.8, arm_w=2.65, arm_d=2.8, arm_len=8.8, leg_x=1.62, leg_w=2.95, leg_d=3.05,
                 head_hw=4.15, head_h=7.15, head_hd=4.15, neck_hw=1.35, boot_top=3.3, female=False)
    else:
        d = dict(hip_y=8.15, torso_top=15.55, chest_hw=3.35, chest_hd=1.95, waist_hw=3.05, waist_hd=1.82,
                 shoulder_x=4.85, arm_w=2.7, arm_d=2.85, arm_len=9.6, leg_x=1.62, leg_w=2.95, leg_d=3.05,
                 head_hw=4.1, head_h=7.05, head_hd=4.1, neck_hw=1.35, boot_top=3.9, female=False)
    d.update(kw)
    return Body(**d)


def child_girl(**kw) -> Body:
    """Age roughly 5, slightly smaller and narrower than the boy variant."""
    d = dict(hip_y=7.45, torso_top=14.35, chest_hw=3.12, chest_hd=1.85, waist_hw=2.85, waist_hd=1.72,
             shoulder_x=4.45, arm_w=2.4, arm_d=2.55, arm_len=8.7, leg_x=1.5, leg_w=2.7, leg_d=2.85,
             head_hw=4.05, head_h=6.95, head_hd=4.05, neck_hw=1.25, boot_top=3.2, female=True)
    d.update(kw)
    return Body(**d)


def infant_body(**kw) -> Body:
    d = dict(hip_y=4.35, torso_top=8.75, chest_hw=2.95, chest_hd=1.95, waist_hw=2.8, waist_hd=1.85,
             shoulder_x=3.95, arm_w=2.15, arm_d=2.3, arm_len=5.6, leg_x=1.45, leg_w=2.35, leg_d=2.45,
             head_hw=4.15, head_h=6.3, head_hd=4.1, neck_hw=1.2, boot_top=1.8, female=False)
    d.update(kw)
    return Body(**d)


# ------------------------------------------------------------- fabric helpers
def fabric(c, key="cloth", amp=3.4, weave=0.0):
    return cloth(c, amp=amp, weave=weave, key=key)


def denim_p(c, key="denim", amp=4.0):
    return denim(c, amp=amp, key=key)


def boot_colors(main="#2b1d15", sole="#15110e", trim=None):
    return {"kind": "boots", "boot": main, "sole": sole, "trim": trim or main}


def sneaker_colors(main="#e4e1d8", sole="#c9c5ba", accent=None):
    d = {"kind": "sneakers", "boot": main, "sole": sole, "lace": "#f0ede6"}
    if accent:
        d["trim"] = accent
    return d


def shoe_colors(main="#2a211c", sole="#161310"):
    return {"kind": "shoes", "boot": main, "sole": sole}


def dress_shoe_colors(main="#181614", sole="#0e0d0c"):
    return {"kind": "dress", "boot": main, "sole": sole}


def leg_face_set(upper_paint, back=None, outer=None, inner=None, all_paint=None):
    return {"front": upper_paint, "back": back or upper_paint, "outer": outer or upper_paint,
            "inner": inner or upper_paint, "up": upper_paint}


def denim_legs(b: Body, color="#3d5678", shoes=None, boot_top=None, fashion="straight", key="jeans"):
    base = denim(color, key=key + "_f")
    back = denim(shade(color, 0.90), key=key + "_b")
    outer = denim(shade(color, 1.06), key=key + "_o")
    inner = denim(shade(color, 0.78), key=key + "_i")
    cuff = denim(shade(color, 1.16), key=key + "_c")
    faces = leg_face_set(base, back, outer, inner)
    return {"kind": "long", "upper": faces, "lower": faces, "cuff": True, "cuff_paint": cuff,
            "boot_top": boot_top if boot_top is not None else b.boot_top,
            "foot_top": 2.0 if b.hip_y >= 10 else 1.6,
            "shoes": shoes or boot_colors()}


def trouser_legs(b: Body, color="#2e2c2e", shoes=None, boot_top=None, key="trousers", weave=0.02, cuff=False):
    base = cloth(color, amp=3.5, weave=weave, key=key + "_f")
    back = cloth(shade(color, 0.90), amp=3.2, key=key + "_b")
    outer = cloth(shade(color, 1.07), amp=3.2, key=key + "_o")
    inner = cloth(shade(color, 0.78), amp=3.2, key=key + "_i")
    faces = leg_face_set(base, back, outer, inner)
    return {"kind": "long", "upper": faces, "lower": faces, "cuff": cuff,
            "cuff_paint": cloth(shade(color, 1.15), amp=3.0, key=key + "_c"),
            "boot_top": boot_top if boot_top is not None else b.boot_top,
            "foot_top": 2.0 if b.hip_y >= 10 else 1.6,
            "shoes": shoes or shoe_colors()}


def skin_faces(skin_c, key="skinleg"):
    p = gradient(shade(skin_c, 1.02), shade(skin_c, 0.88), amp=1.8, key=key)
    return {"front": p, "back": p, "outer": p, "inner": shade_paint(skin_c, 0.82), "up": p}


def shade_paint(c, f, key="shadep"):
    return gradient(shade(c, f * 1.03), shade(c, f * 0.9), amp=2.0, key=key)


def bare_legs(b: Body, skin_c, shoes=None, kind="bare"):
    faces = skin_faces(skin_c)
    return {"kind": kind, "leg": faces, "foot_top": 1.65, "shoes": shoes or {"kind": "barefoot", "foot": skin_c}}


def shorts_legs(b: Body, color="#e6e2d8", skin_c="#d9a883", short_len=2.4, shoes=None, material="denim", key="shorts"):
    p = denim(color, key=key) if material == "denim" else cloth(color, amp=3.2, weave=0.02, key=key)
    faces = leg_face_set(p, denim(shade(color, 0.9), key=key + "b") if material == "denim" else cloth(shade(color, 0.9), key=key + "b"),
                         p, cloth(shade(color, 0.82), key=key + "i"))
    return {"kind": "shorts", "upper": faces, "leg": skin_faces(skin_c), "short_len": short_len,
            "foot_top": 1.65, "shoes": shoes or {"kind": "barefoot", "foot": skin_c}}


# -------------------------------------------------------------- arm helpers
def sleeve_sec(paint, outer=None, front=None, back=None, inner=None, top=None):
    return sec(all=paint, outer=outer, front=front, back=back, inner=inner, top=top)


def hand_paint(skin_c, glove=None, key="hand"):
    if glove is not None:
        def draw(arr, w, h, rng):
            nline(arr, 0.5, 6.6, 15.5, 6.6, "#000000", 0.45, 0.6)
            nline(arr, 4.6, 9.0, 4.2, 15.5, "#000000", 0.35, 0.6)
            nline(arr, 8.0, 9.0, 8.0, 15.5, "#000000", 0.35, 0.6)
            nline(arr, 11.4, 9.0, 11.8, 15.5, "#000000", 0.35, 0.6)
            return arr
        return make(leather(glove, amp=3.2, key=key + "_glove"), draw, key=key)
    base = gradient(shade(skin_c, 1.0), shade(skin_c, 0.86), amp=1.8, key=key + "_skin")

    def draw(arr, w, h, rng):
        nline(arr, 4.8, 9.0, 4.5, 15.6, "#3a2018", 0.35, 0.6)
        nline(arr, 8.0, 9.0, 8.0, 15.6, "#3a2018", 0.38, 0.6)
        nline(arr, 11.2, 9.0, 11.5, 15.6, "#3a2018", 0.35, 0.6)
        fill(arr, 0.0, 0.0, 16.0, 1.2, "#000000", 0.16)
        return arr
    return make(base, draw, key=key)


def hand_sec(skin_c, glove=None):
    p = hand_paint(skin_c, glove)
    return sec(all=p, outer=p, front=p, back=p, inner=p, top=p, bottom=shade_paint(skin_c if glove is None else glove, 0.8))


def neck_paint(skin_c):
    return gradient(shade(skin_c, 0.86), shade(skin_c, 0.97), amp=1.5, key="neck")


def pelvis_faces(color, material="cloth", key="pelvis", weave=0.02):
    if material == "denim":
        f = denim(color, key=key + "f")
        b = denim(shade(color, 0.9), key=key + "b")
        s = denim(shade(color, 1.05), key=key + "s")
    elif material == "leather":
        f = leather(color, key=key + "f")
        b = leather(shade(color, 0.88), key=key + "b")
        s = leather(shade(color, 1.06), key=key + "s")
    else:
        f = cloth(color, amp=3.2, weave=weave, key=key + "f")
        b = cloth(shade(color, 0.9), amp=3.0, weave=weave, key=key + "b")
        s = cloth(shade(color, 1.05), amp=3.0, weave=weave, key=key + "s")
    return {"front": f, "back": b, "side": s, "top": f}


def matching_arms(color, skin_c=None, glove=None, material="cloth", key="arm", cuff=None, mode="long", weave=0.02,
                  amp=3.6, **extra):
    """Standard long/short/rolled arm sections painted in one material colour."""
    def mk(k):
        if material == "leather":
            return leather(color, amp=4.5, key=key + k)
        if material == "denim":
            return denim(color, amp=4.0, key=key + k)
        return cloth(color, amp=amp, weave=weave, key=key + k)

    d = {"mode": mode, "upper": sec(all=mk("u")), "lower": sec(all=mk("l"))}
    if skin_c is not None or glove is not None:
        d["hand"] = hand_sec(skin_c or "#c9946c", glove)
    if cuff is not None:
        d["cuff"] = sec(all=cloth(cuff, amp=3.2, weave=weave, key=key + "c"))
    d.update(extra)
    return d


def plain_tee(color, skin_c, neck="crew", key="tee", logo=None, bend=True, **kw):
    """T-shirt inner layer with matching lower panels so two-part torsos stay seamless."""
    d = tee_inner(color, neck=neck, undershirt=skin_c, key=key, logo=logo, **kw)
    lc = shade(color, 0.94)
    d.setdefault("front_lower", cloth(lc, amp=3.2, weave=0.015, key=key + "lf"))
    d.setdefault("back_lower", make(cloth(lc, amp=3.0, weave=0.015, key=key + "lb"),
                                   lambda arr, w, h, rng: (nline(arr, 8.0, 1.0, 8.0, 15.5, "#000000", 0.16, 0.2), arr)[1],
                                   key=key + "lb2"))
    d.setdefault("side_lower", cloth(shade(color, 0.9), amp=3.0, weave=0.015, key=key + "ls"))
    return d


def open_outer(base, inner_hex, key="outer", style="open", panel=5.0, lapel=True, pockets="patch", zipper=False,
               trim="#000000", draw_inner=None, yoke=True, hem=True, pad=0.34, bottom=14.15, top_y=None,
               back_fn=None, side_fn=None, buttons=0, button_color="#2a2018", v_depth=3.2, draw_extra=None):
    """Open / buttoned outer garment layer with standard back and side panels."""
    front = jacket_draw(inner=inner_hex, style=style, panel=panel, lapel=lapel, pockets=pockets, zipper=zipper,
                        trim=trim, draw_inner=draw_inner, yoke=yoke, hem=hem, buttons=buttons,
                        button_color=button_color, v_depth=v_depth, draw_extra=draw_extra)
    return simple_outer(base, front=front, key=key, pad=pad, bottom=bottom, top_y=top_y,
                        back=back_fn, side=side_fn)



