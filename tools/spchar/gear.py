"""Cube-geometry accessories: necklace, caps, fire helmet, dive mask, SCUBA tank, duty pouches."""
from __future__ import annotations

import math

import numpy as np

from art import P, _c, cloth, gradient, leather, metal, shade, to_img
from base import Body, mr, sfx
from core import flat
from draw import circle, fill, make, nline, noise_region, poly, star, vline


# -------------------------------------------------------------------- necklace
def chain_draw(drop=4.6, chain="#cfc9bc", width_top=2.6, pendant_at=None):
    """Painted chain V over an inner shirt (normalized front coords)."""
    def draw(arr, w, h, rng):
        for s in (-1, 1):
            nline(arr, 8.0 + s * width_top, 0.2, 8.0 + s * 0.18, drop, "#000000", 0.4, 0.28)
            nline(arr, 8.0 + s * width_top, 0.2, 8.0 + s * 0.18, drop, chain, 0.95, 0.14)
        return arr
    return draw


def pendant_paint(pentagram=True, ring="#c8b06a", core="#b08a3e", key="pendant"):
    def fn(w, h, rng):
        arr = np.empty((h, w, 3), dtype=float)
        arr[:] = _c(ring) * 0.9
        arr += rng.normal(0, 6, (h, w, 1))
        ys, xs = np.mgrid[0:h, 0:w]
        nx = (xs + 0.5) / w * 16
        ny = (ys + 0.5) / h * 16
        rr = np.sqrt((nx - 8) ** 2 + (ny - 8) ** 2)
        arr[rr > 7.3] = _c(ring) * 0.55
        if pentagram:
            pts = [(8 + math.cos(-math.pi / 2 + i * 2 * math.pi / 5) * 5.6,
                    8 + math.sin(-math.pi / 2 + i * 2 * math.pi / 5) * 5.6) for i in range(5)]
            for i in (0, 2, 4, 1, 3, 0):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % 5]
                d = np.abs((x1 - x0) * (y0 - ny) - (x0 - nx) * (y1 - y0)) / max(1e-6, math.hypot(x1 - x0, y1 - y0))
                t = ((nx - x0) * (x1 - x0) + (ny - y0) * (y1 - y0)) / max(1e-6, (x1 - x0) ** 2 + (y1 - y0) ** 2)
                arr[(d < 0.75) & (t >= 0) & (t <= 1)] = _c("#2b2228")
        return to_img(arr)
    return P(fn, scale=2.0, key=key)


def add_pentagram_necklace(ch, b: Body, pad=0.0, metal_c="#c8b06a", drop_y=None, size=1.25):
    """Pendant geometry on the chest (body group). Chain is painted by chain_draw."""
    top = b.torso_top
    yc = top - (drop_y if drop_y is not None else 5.1)
    z = -(b.chest_hd + pad + 0.24)
    pp = pendant_paint(True, metal_c, shade(metal_c, 0.82), key="pendant")
    pchain = metal(metal_c, key="pend_ring")
    ch.cube("pendant", "body", (-size / 2, yc - size / 2, z - 0.22), (size / 2, yc + size / 2, z + 0.12),
            all=pchain, north=pp, south=flat(shade(metal_c, 0.7)), up=flat(metal_c), down=flat(shade(metal_c, 0.7)))
    # tiny bail above pendant
    ch.cube("pendant_bail", "body", (-0.22, yc + size / 2 - 0.05, z - 0.12), (0.22, yc + size / 2 + 0.42, z + 0.12),
            all=pchain)


# ------------------------------------------------------------------------ caps
def _cap_paint(color, band=False, key="cap"):
    return cloth(color, amp=3.0, weave=0.03, key=key)


def add_cap(ch, b: Body, color="#24344f", style="police", badge=True, band_color=None, badge_col="#d9b45a"):
    hw, hd, ht = b.head_hw, b.head_hd, b.ht
    band_color = band_color or shade(color, 0.72)
    crown = _cap_paint(color, key=f"cap_{style}")
    dark = cloth(band_color, amp=2.5, key="capband")
    brim_p = leather(shade(color, 0.82), key="brim")
    for s in (1, -1):
        pass
    if style == "police":
        # band + wide crown + stiff visor + gold badge
        ch.cube("cap_band", "head", (-hw - 0.28, ht - 0.15, -hd - 0.14), (hw + 0.28, ht + 0.85, hd + 0.14),
                all=dark, north=dark, south=dark)
        ch.cube("cap_crown", "head", (-hw - 0.72, ht + 0.7, -hd - 0.5), (hw + 0.72, ht + 1.65, hd + 0.5),
                all=crown, north=crown, south=crown, up=crown, down=dark)
        ch.cube("cap_top", "head", (-hw - 0.32, ht + 1.6, -hd - 0.1), (hw + 0.32, ht + 1.95, hd + 0.1),
                all=crown, up=crown, north=crown, south=crown, down=dark)
        ch.cube("cap_visor", "head", (-hw + 0.15, ht - 0.12, -hd - 2.55), (hw - 0.15, ht + 0.22, -hd - 0.05),
                all=brim_p, north=leather(shade(color, 1.05), key="visorfront"), up=leather(shade(color, 1.12), key="visortop"),
                down=flat((10, 10, 12)))
        if badge:
            def _cap_badge(arr, w, h, rng):
                star(arr, 8, 8, 6.4, 2.8, shade(badge_col, 0.7), 0.95)
                star(arr, 8, 8, 5.2, 2.3, badge_col, 0.95)
                circle(arr, 8, 8, 1.3, shade(badge_col, 0.6), 0.9)
                return arr
            star_p = make(metal(badge_col, key="capbadge"), _cap_badge, key="capbadge2")
            ch.cube("cap_badge", "head", (-0.85, ht + 0.95, -hd - 0.66), (0.85, ht + 2.05, -hd - 0.46),
                    all=metal(badge_col, key="capbadge_side"), north=star_p, up=flat(badge_col), down=flat(shade(badge_col, 0.7)))
    elif style == "baseball":
        ch.cube("cap_crown", "head", (-hw - 0.36, ht - 0.3, -hd - 0.22), (hw + 0.36, ht + 1.05, hd + 0.22),
                all=crown, north=crown, south=crown, up=crown, down=dark)
        ch.cube("cap_button", "head", (-0.4, ht + 1.0, -0.4), (0.4, ht + 1.28, 0.4), all=crown)
        ch.cube("cap_brim", "head", (-hw + 0.3, ht - 0.28, -hd - 2.3), (hw - 0.3, ht - 0.02, -hd - 0.1),
                all=brim_p, north=brim_p, up=leather(shade(color, 0.9), key="capbrimtop"), down=flat((12, 12, 14)))
    else:  # beanie / knit cap
        ch.cube("cap_knit", "head", (-hw - 0.34, ht - 0.7, -hd - 0.2), (hw + 0.34, ht + 0.95, hd + 0.2),
                all=cloth(color, amp=3.5, weave=0.05, key="knitcap"), up=cloth(shade(color, 1.08), amp=3.0, key="knitcaptop"))
        ch.cube("cap_fold", "head", (-hw - 0.42, ht - 0.95, -hd - 0.28), (hw + 0.42, ht - 0.25, hd + 0.28),
                all=cloth(shade(color, 0.82), amp=3.0, weave=0.04, key="knitfold"))


# -------------------------------------------------------------- firefighter helmet
def add_fire_helmet(ch, b: Body, color="#1d1c1a", shield_col="#d4b04a"):
    hw, hd, ht = b.head_hw, b.head_hd, b.ht
    shell = leather(color, amp=4.0, key="helmshell")
    edge = leather(shade(color, 0.75), key="helmedge")
    ch.cube("helmet_dome", "head", (-hw - 0.5, ht - 0.1, -hd - 0.45), (hw + 0.5, ht + 1.6, hd + 0.5),
            all=shell, north=shell, south=shell, up=shell, down=edge)
    ch.cube("helmet_top", "head", (-hw - 0.05, ht + 1.55, -hd + 0.1), (hw + 0.05, ht + 2.35, hd - 0.05),
            all=shell, up=leather(shade(color, 1.2), key="helmtop"), north=shell, south=shell, down=edge)
    ch.cube("helmet_ridge", "head", (-0.55, ht + 1.55, -hd - 0.2), (0.55, ht + 2.42, hd + 0.35),
            all=edge, up=leather(shade(color, 1.15), key="helmridge"), north=edge, south=edge, down=edge)
    # long rear brim (classic leather helmet) + front visor brim
    ch.cube("helmet_brim_back", "head", (-hw - 0.8, ht - 0.32, -hd - 0.1), (hw + 0.8, ht + 0.12, hd + 2.6),
            all=edge, up=leather(shade(color, 1.06), key="helmbrimback"), down=flat((8, 8, 9)),
            north=edge, south=leather(shade(color, 0.9), key="helmbris"))
    ch.cube("helmet_brim_front", "head", (-hw - 0.45, ht - 0.3, -hd - 1.65), (hw + 0.45, ht + 0.12, -hd + 0.2),
            all=edge, up=leather(shade(color, 1.06), key="helmbrimfront"), down=flat((8, 8, 9)),
            north=leather(shade(color, 0.9), key="helmbrimf"))
    # front shield with a painted gold maltese-style emblem
    def shield_draw(arr, w, h, rng):
        fill(arr, 0, 0, 16, 16, "#f0e6cf", 0.0)
        star(arr, 8, 8, 6.2, 3.0, shade(shield_col, 0.6), 0.95, 4, 0.0)
        star(arr, 8, 8, 4.8, 2.2, shield_col, 0.98, 4, 0.0)
        circle(arr, 8, 8, 1.25, "#2a2a2a", 0.92)
        fill(arr, 6.9, 7.4, 9.1, 8.6, "#e8dfc7", 0.9)
        return arr
    sp = make(cloth(shield_col, amp=3.5, key="shieldbase"), shield_draw, key="fire_shield")
    ch.cube("helmet_shield", "head", (-1.35, ht + 0.25, -hd - 0.92), (1.35, ht + 2.25, -hd - 0.42),
            all=leather(shade(shield_col, 0.7), key="shieldrim"), north=sp, up=sp, down=flat(shade(shield_col, 0.6)),
            east=flat(shade(shield_col, 0.72)), west=flat(shade(shield_col, 0.72)))


# ------------------------------------------------------------------- dive gear
def add_dive_mask(ch, b: Body, frame="#20262d", strap="#14181c", glass="#5f97ad", style="single",
                  snorkel=True, snorkel_col="#e0c24a", mouthpiece=True):
    """Diving mask (cube frame + tinted lens + head strap), snorkel and mouthpiece, in group head."""
    hw, hd, hb, ht = b.head_hw, b.head_hd, b.hb, b.ht
    # eye band roughly at 60% of head height
    y1 = hb + b.head_h * 0.68
    y0 = hb + b.head_h * 0.46
    z = -hd
    fr = leather(frame, amp=2.5, key="maskframe")
    gl = gradient(shade(glass, 1.25), shade(glass, 0.72), amp=2.0, key="maskglass")

    def glass_draw(arr, w, h, rng):
        # diagonal reflection streak
        nline(arr, 2.0, 2.0, 9.0, 14.0, "#ffffff", 0.35, 0.7)
        nline(arr, 5.0, 1.0, 12.0, 13.0, "#bfe6f2", 0.25, 0.45)
        return arr
    glass_p = make(gradient(shade(glass, 1.05), shade(glass, 0.7), amp=2.0, key="maskglass"), glass_draw, key="maskglass2")

    # frame: top bar, bottom bar, side posts
    ch.cube("mask_top", "head", (-hw - 0.42, y1 - 0.05, z - 0.62), (hw + 0.42, y1 + 0.42, z + 0.25),
            all=fr, north=fr, up=fr, down=flat(shade(frame, 0.7)))
    ch.cube("mask_bottom", "head", (-hw - 0.42, y0 - 0.34, z - 0.62), (hw + 0.42, y0 + 0.05, z + 0.25),
            all=fr, north=fr, up=fr, down=flat(shade(frame, 0.7)))
    for s in (1, -1):
        g = sfx(s)
        lo, hi = mr(s, hw - 0.1, hw + 0.42)
        ch.cube(f"mask_post{g}", "head", (lo, y0, z - 0.62), (hi, y1, z + 0.25), all=fr, north=fr)
    # lens(es), slightly recessed
    if style == "single":
        ch.cube("mask_lens", "head", (-hw + 0.12, y0 + 0.05, z - 0.56), (hw - 0.12, y1 - 0.05, z - 0.36),
                all=glass_p, north=glass_p, up=flat(shade(glass, 0.8)), down=flat(shade(glass, 0.7)))
    else:
        for s in (1, -1):
            g = sfx(s)
            lo, hi = mr(s, 0.35, hw - 0.12)
            ch.cube(f"mask_lens{g}", "head", (lo, y0 + 0.05, z - 0.56), (hi, y1 - 0.05, z - 0.36),
                    all=glass_p, north=glass_p, up=flat(shade(glass, 0.8)), down=flat(shade(glass, 0.7)))
    # strap wrapping the sides and back
    strap_z = (y0 + y1) / 2
    for s in (1, -1):
        g = sfx(s)
        lo, hi = mr(s, hw + 0.05, hw + 0.36)
        ch.cube(f"mask_strap_side{g}", "head", (lo, strap_z - 0.38, -hd * 0.6), (hi, strap_z + 0.38, hd + 0.2),
                all=cloth(strap, amp=2.0, key="maskstrap"))
    ch.cube("mask_strap_back", "head", (-hw - 0.3, strap_z - 0.38, hd + 0.1), (hw + 0.3, strap_z + 0.38, hd + 0.44),
            all=cloth(strap, amp=2.0, key="maskstrapb"))
    # nose pocket
    ch.cube("mask_nose", "head", (-1.05, y0 - 0.65, z - 0.78), (1.05, y0 + 0.05, z + 0.1),
            all=fr, north=fr, up=fr, down=flat(shade(frame, 0.7)))
    if mouthpiece:
        my = hb + b.head_h * 0.30
        ch.cube("mask_mouthpiece", "head", (-1.25, my - 0.55, z - 0.62), (1.25, my + 0.35, z - 0.15),
                all=leather("#2c3138", amp=2.5, key="mouthpiece"), north=flat("#13161a"))
    if snorkel:
        s = 1
        g = sfx(s)
        xa, xb = hw + 0.35, hw + 1.05
        sp = leather(snorkel_col, amp=3.0, key="snorkel")
        ch.cube(f"snorkel_tube{g}", "head", (xa, hb + b.head_h * 0.02, -hd - 0.35), (xb, ht + 1.65, -hd + 0.28),
                all=sp, north=sp, south=sp, up=sp, down=flat(shade(snorkel_col, 0.7)))
        ch.cube(f"snorkel_top{g}", "head", (xa - 0.3, ht + 1.55, -hd - 0.85), (xb + 0.3, ht + 2.35, -hd + 0.2),
                all=sp, north=sp, up=sp, down=flat(shade(snorkel_col, 0.7)))
        ch.cube(f"snorkel_bend{g}", "head", (xa + 0.05, ht - 0.4, -hd - 0.8), (xb - 0.05, ht + 1.7, -hd - 0.3),
                all=sp)
        ch.cube(f"snorkel_clip{g}", "head", (hw + 0.2, (y0 + y1) / 2 - 0.35, -hd - 0.42), (xb + 0.1, (y0 + y1) / 2 + 0.35, -hd + 0.1),
                all=leather("#1c2228", amp=2.0, key="snorkelclip"))


def add_scuba_tank(ch, b: Body, tank_col="#8d99a6", band_col="#2d333b", valve_col="#d3b24a", hose_col="#14171b",
                   pad=0.0, height=8.2, offset_x=0.0, accent=None):
    """Cylinder-like stacked-cube tank on the back with boot, bands, valve and a simple hose run."""
    top = b.torso_top
    zf = b.chest_hd + pad + 0.12
    zb = zf + 2.35
    tp = metal(tank_col, key="tank")
    td = metal(shade(tank_col, 0.78), key="tankdark")
    band = leather(band_col, amp=2.5, key="tankband")
    y_top = top - 1.1
    y_bot = y_top - height
    x0, x1 = -1.85 + offset_x, 1.85 + offset_x
    # main body in three segments with slightly narrower caps to fake a cylinder
    ch.cube("tank_body", "body", (x0, y_bot, zf), (x1, y_top, zb), all=tp, north=tp, south=tp, east=tp, west=tp,
            up=td, down=td)
    ch.cube("tank_bottom", "body", (x0 + 0.4, y_bot - 0.55, zf + 0.4), (x1 - 0.4, y_bot + 0.15, zb - 0.4),
            all=td, up=td, down=flat(shade(tank_col, 0.55)))
    ch.cube("tank_shoulder", "body", (x0 + 0.35, y_top - 0.1, zf + 0.35), (x1 - 0.35, y_top + 0.8, zb - 0.35),
            all=tp, north=tp, south=tp, up=metal(shade(tank_col, 1.12), key="tankshoulder"), down=td)
    ch.cube("tank_neck", "body", (offset_x - 0.55, y_top + 0.75, zf + 0.8), (offset_x + 0.55, y_top + 1.25, zb - 0.8),
            all=metal(shade(tank_col, 0.7), key="tankneck"))
    ch.cube("tank_valve", "body", (offset_x - 0.85, y_top + 1.2, zf + 0.55), (offset_x + 0.85, y_top + 1.95, zb - 0.55),
            all=metal(valve_col, key="tankvalve"), up=metal(shade(valve_col, 1.1), key="tankvalvetop"))
    ch.cube("tank_knob", "body", (offset_x - 1.45, y_top + 1.3, zf + 0.9), (offset_x - 0.85, y_top + 1.85, zb - 0.9),
            all=leather("#1c1c1c", key="tankknob"))
    # tank bands
    for i, yy in enumerate((y_bot + 1.4, y_top - 1.3)):
        ch.cube(f"tank_band_{i}", "body", (x0 - 0.12, yy, zf - 0.12), (x1 + 0.12, yy + 0.7, zb + 0.12),
                all=band, south=band, up=band, north=band, down=band)
    if accent is not None:
        ap = cloth(accent, amp=3.0, key="tankaccent")
        ch.cube("tank_accent", "body", (x0 - 0.05, y_bot + 2.6, zf - 0.06), (x1 + 0.05, y_bot + 4.0, zb + 0.06),
                all=ap, south=ap, up=ap, down=ap, north=ap)
    # hose: valve -> right shoulder -> down chest side
    hp = cloth(hose_col, amp=1.8, key="hose")
    hx = offset_x + 0.55
    ch.cube("hose_a", "body", (hx - 0.22, y_top + 1.2, zf - 0.75), (hx + 0.22, y_top + 1.95, zf + 0.3), all=hp)
    ch.cube("hose_b", "body", (hx - 0.2, y_top - 0.1, zf - 0.9), (hx + 0.24, y_top + 1.5, zf - 0.5), all=hp)
    ch.cube("hose_c", "body", (hx - 0.1, top - 1.8, -b.chest_hd - 0.35 + pad), (hx + 0.34, y_top + 0.2, -b.chest_hd + 0.5 - pad * 0),
            all=hp)


def add_dive_weights(ch, b: Body, color="#2a2c2f", buckle="#c9b46a", front_pouch=True):
    bp = leather(color, amp=3.0, key="weightbelt")
    w = b.waist_hw + 0.25
    d = b.waist_hd + 0.25
    ch.cube("weight_belt", "body", (-w, 13.15, -d), (w, 14.05, d), all=bp)
    ch.cube("weight_buckle", "body", (-1.1, 13.05, -d - 0.28), (1.1, 14.15, -d - 0.1), all=metal(buckle, key="wbuckle"))
    if front_pouch:
        for s in (1, -1):
            g = sfx(s)
            lo, hi = mr(s, 2.0, 3.7)
            ch.cube(f"weight_pouch{g}", "body", (lo, 12.75, -d - 0.42), (hi, 14.35, -d + 0.1), all=leather(shade(color, 1.25), key="wpouch"),
                    north=leather(shade(color, 1.1), key="wpouchf"), up=leather(shade(color, 1.3), key="wpouchtop"))


# ------------------------------------------------------- duty belt / pouches
def add_duty_pouches(ch, b: Body, color="#141414", side="both", radio=True, holster=True, cuffs=True,
                     buckle_col="#b9b9b9"):
    """Pouches attached around the duty belt (body group)."""
    lw, ld = b.waist_hw + 0.2, b.waist_hd + 0.2
    y0, y1 = 12.95, 14.25
    lp = leather(color, amp=3.5, key="dutypouch")
    lpl = leather(shade(color, 1.25), key="dutypouchlight")
    if side in ("both", "right"):
        # holster on character right hip / front-right
        if holster:
            ch.cube("pouch_holster", "body", (lw - 0.6, y0 - 0.5, -1.7), (lw + 0.65, y1 + 0.5, 0.9),
                    all=lp, north=lp, east=lpl, up=lpl)
            ch.cube("pouch_holster_grip", "body", (lw - 0.1, y1 + 0.45, -1.25), (lw + 0.55, y1 + 1.75, 0.15),
                    all=leather("#2a2a2c", amp=2.5, key="grip"), north=leather("#33343a", amp=2.0, key="grip2"),
                    up=leather("#3a3b40", amp=2.0, key="grip3"))
    if side in ("both", "left"):
        if radio:
            ch.cube("pouch_radio", "body", (-lw - 0.6, y0 + 0.0, -1.6), (-lw + 0.35, y1 + 0.45, -0.1),
                    all=lp, north=lpl, west=lpl, up=lp)
            ch.cube("pouch_radio_antenna", "body", (-lw - 0.35, y1 + 0.4, -1.1), (-lw + 0.05, y1 + 2.2, -0.75),
                    all=flat("#111214"), north=flat("#18191c"))
        if cuffs:
            ch.cube("pouch_cuffs", "body", (-lw - 0.55, y0 - 0.05, 0.45), (-lw + 0.3, y1 + 0.15, 2.2),
                    all=lp, north=lpl, west=lpl, up=lpl)
    # keepers (thin vertical straps)
    for s in (1, -1):
        g = sfx(s)
        lo, hi = mr(s, 1.5, 2.15)
        ch.cube(f"belt_keeper{g}", "body", (lo, 13.12, -ld - 0.1), (hi, 14.18, -ld + 0.1), all=leather(shade(color, 1.3), key="keeper"))
    # front buckle
    ch.cube("duty_buckle", "body", (-0.95, 13.15, -ld - 0.22), (0.95, 14.12, -ld - 0.06),
            all=metal(buckle_col, key="dutybuckle"))


def add_belt_pouches_simple(ch, b: Body, color="#3b2c21", radio=False, pouch=True, flash=False):
    """Everyday belt: one or two small pouches / phone clip."""
    lw, ld = b.waist_hw + 0.2, b.waist_hd + 0.2
    lp = leather(color, amp=3.0, key="smallpouch")
    lpl = leather(shade(color, 1.25), key="smallpouchl")
    if pouch:
        ch.cube("belt_pouch_r", "body", (lw - 0.2, 12.9, -0.9), (lw + 0.5, 14.2, 1.1), all=lp, east=lpl, north=lpl)
    if radio:
        ch.cube("belt_radio", "body", (-lw - 0.5, 12.95, -1.0), (-lw + 0.2, 14.4, 0.7), all=lp, west=lpl, north=lpl)
        ch.cube("belt_radio_ant", "body", (-lw - 0.4, 14.3, -0.6), (-lw - 0.05, 15.9, -0.25), all=flat("#16181b"))
    if flash:
        ch.cube("belt_flash", "body", (-lw - 0.45, 12.85, 0.8), (-lw + 0.15, 14.1, 2.0), all=metal("#c9ccd0", key="flashlight"))


def add_chest_radio(ch, b: Body, pad=0.34, color="#1a1c1f", accent="#b23a32", top_drop=5.2):
    """Shoulder microphone clipped to the chest of a turnout coat."""
    y = b.torso_top - top_drop
    z = -(b.chest_hd + pad + 0.32)
    ch.cube("chest_radio", "body", (1.5, y, z - 0.25), (2.9, y + 2.0, z + 0.1),
            all=leather(color, amp=2.5, key="chestradio"), north=leather("#24272c", amp=2.5, key="chestradiof"),
            up=leather(shade(color, 1.3), key="chestradiotop"))
    ch.cube("chest_radio_led", "body", (1.85, y + 1.55, z - 0.31), (2.55, y + 1.8, z - 0.24), all=flat(accent))
    ch.cube("chest_radio_clip", "body", (1.55, y + 0.4, z - 0.05), (2.85, y + 0.95, z + 0.22), all=metal("#4a4e55", key="radioclip"))


def add_ankle_holster(ch, b: Body, color="#151515", s=1):
    g = sfx(s)
    grp = "leg_right" if s > 0 else "leg_left"
    x = b.leg_x
    lo, hi = mr(s, x + b.leg_w / 2 - 0.2, x + b.leg_w / 2 + 0.55)
    ch.cube(f"ankle_holster{g}", grp, (lo, 3.6, -1.0), (hi, 5.4, 1.0), all=leather(color, amp=3.0, key="ankleholster"))


def add_shoulder_bag_strap(ch, b: Body, color="#2a221c", pad=0.34, y0=16.0, side=1):
    """Diagonal strap across the chest and back (body group, painted-look geometry strips)."""
    sp = leather(color, amp=3.0, key="bagstrap")
    zf, zb = -(b.chest_hd + pad + 0.16), b.chest_hd + pad + 0.16
    # three cubes approximating a diagonal strap from left shoulder (viewer right = character left, -X) down to right hip (+X)
    ch.cube("bag_strap_top", "body", (-b.chest_hw * 0.55, b.torso_top - 1.4, zf - 0.12), (-b.chest_hw * 0.05, b.torso_top - 0.3, zf + 0.12),
            all=sp, north=sp)
    ch.cube("bag_strap_mid", "body", (-1.2, b.torso_top - 5.4, zf - 0.12), (1.5, b.torso_top - 1.3, zf + 0.12), all=sp, north=sp)
    ch.cube("bag_strap_low", "body", (0.6, b.torso_top - 9.2, zf - 0.12), (b.chest_hw * 0.72, b.torso_top - 5.2, zf + 0.12), all=sp, north=sp)
    ch.cube("bag_strap_back", "body", (-b.chest_hw * 0.55, b.torso_top - 1.4, zb - 0.12), (-b.chest_hw * 0.05, b.torso_top - 0.3, zb + 0.12), all=sp, south=sp)
    ch.cube("bag_strap_back_mid", "body", (-1.2, b.torso_top - 5.4, zb - 0.12), (1.5, b.torso_top - 1.3, zb + 0.12), all=sp, south=sp)
    ch.cube("bag_strap_back_low", "body", (0.6, b.torso_top - 9.2, zb - 0.12), (b.chest_hw * 0.72, b.torso_top - 5.2, zb + 0.12), all=sp, south=sp)
