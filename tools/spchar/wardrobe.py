"""Torso, arms, collars and garment-layer geometry built on the cube-only rig."""
from __future__ import annotations

from art import cloth, denim, gradient, leather, metal, shade
from base import Body, mr, sfx
from core import flat
from draw import make


def sec(all=None, front=None, back=None, outer=None, inner=None, top=None, bottom=None, key="sec"):
    """Arm/leg face section. Missing faces fall back to all (if None, outer)."""
    return {"all": all, "front": front, "back": back, "outer": outer, "inner": inner, "top": top, "bottom": bottom}


def plain_section(color, key="plain", **kw):
    p = cloth(color, key=key, **kw)
    return sec(all=p)


def _pick(section, key, default=None):
    v = section.get(key) if section else None
    return v if v is not None else default


def arm_faces(s, section):
    """Map a section dict to cube face kwargs for arm side s (+1 = character right / +X)."""
    allp = section.get("all")
    outer, inner = section.get("outer"), section.get("inner")
    out = {}
    if s > 0:
        sides = {"north": section.get("front"), "south": section.get("back"), "east": outer, "west": inner}
    else:
        sides = {"north": section.get("front"), "south": section.get("back"), "west": outer, "east": inner}
    for side, val in sides.items():
        v = val if val is not None else allp
        if v is not None:
            out[side] = v
    if section.get("top") is not None:
        out["up"] = section["top"]
    elif allp is not None:
        out["up"] = allp
    if section.get("bottom") is not None:
        out["down"] = section["bottom"]
    elif allp is not None:
        out["down"] = allp
    return out


# ------------------------------------------------------------------------- torso
def add_torso(ch, b: Body, outfit: dict):
    """Adds pelvis, two-part torso, optional outer jacket, belt, collar and extras (all in group body)."""
    inner = outfit["inner"]
    outer = outfit.get("outer")
    pelvis = outfit.get("pelvis") or inner

    # pelvis / hips (trousers, skirt base or dress)
    pw, pd = b.waist_hw + 0.06, b.waist_hd + 0.06
    py0, py1 = b.hip_y - 0.65, b.hip_y + 1.35
    pfront = _pick(pelvis, "front", _pick(pelvis, "all"))
    pback = _pick(pelvis, "back", _pick(pelvis, "all"))
    pside = _pick(pelvis, "side", _pick(pelvis, "all"))
    ptop = _pick(pelvis, "top", pside)
    pd0 = make(pside, None, key="pelvis_down") if pside is not None else None
    ch.cube("pelvis", "body", (-pw, py0, -pd), (pw, py1, pd), north=pfront, south=pback, east=pside, west=pside,
            up=ptop, down=pside)

    # torso lower (waist) + upper (chest). base = inner shirt / dress
    lw, ld = b.waist_hw, b.waist_hd
    cw, cd = b.chest_hw, b.chest_hd
    span = b.torso_top - b.hip_y
    ly0 = b.hip_y + (1.05 if span >= 10 else 0.9)
    lower_h = span * (0.34 if span >= 10 else 0.36)
    crop_y = outfit.get("crop_y")
    ly1 = crop_y if crop_y else ly0 + lower_h + 0.3
    uy0 = ly0 + lower_h - 0.05
    ifront = _pick(inner, "front", _pick(inner, "all"))
    iback = _pick(inner, "back", _pick(inner, "all"))
    iside = _pick(inner, "side", _pick(inner, "all"))
    itop = _pick(inner, "top", iside)
    lfront = _pick(inner, "front_lower", iside)
    lback = _pick(inner, "back_lower", iside)
    lside = _pick(inner, "side_lower", iside)
    ch.cube("torso_lower", "body", (-lw, ly0, -ld), (lw, ly1, ld), north=lfront, south=lback, east=lside, west=lside,
            up=itop, down=iside)
    if crop_y:
        mid_top = outfit.get("midriff_top", crop_y + 1.85)
        mid = outfit.get("midriff") or {}
        mfront = _pick(mid, "front", _pick(mid, "all", iside))
        mback = _pick(mid, "back", _pick(mid, "all", iside))
        mside = _pick(mid, "side", _pick(mid, "all", iside))
        ch.cube("torso_midriff", "body", (-lw, crop_y, -ld), (lw, mid_top, ld), north=mfront, south=mback, east=mside,
                west=mside, up=mside, down=iside)
        ch.cube("torso_upper", "body", (-cw, mid_top, -cd), (cw, b.torso_top, cd), north=ifront, south=iback,
                east=iside, west=iside, up=itop, down=iside)
    else:
        ch.cube("torso_upper", "body", (-cw, uy0, -cd), (cw, b.torso_top, cd), north=ifront, south=iback, east=iside,
                west=iside, up=itop, down=iside)

    if outer is not None:
        pad = outer.get("pad", 0.34)
        ow, od = cw + pad, cd + pad
        oy0 = outer.get("bottom", 14.15)
        oy1 = outer.get("top_y", b.torso_top + 0.18)
        ofront = _pick(outer, "front", _pick(outer, "all"))
        oback = _pick(outer, "back", _pick(outer, "all"))
        oside = _pick(outer, "side", _pick(outer, "all"))
        otop = _pick(outer, "top", oside)
        ch.cube("outer_layer", "body", (-ow, oy0, -od), (ow, oy1, od), north=ofront, south=oback, east=oside,
                west=oside, up=otop, down=oside)

    belt = outfit.get("belt", False)
    if belt:
        bspec = belt if isinstance(belt, dict) else {}
        bc = bspec.get("color", "#2a1f18")
        bh = bspec.get("half_width", 0.85)
        by0, by1 = b.hip_y + 1.28, b.hip_y + 2.08
        bp = cloth(bc, amp=2.5, weave=0.02, key="belt")
        ch.cube("belt", "body", (-lw - 0.16, by0, -ld - 0.16), (lw + 0.16, by1, ld + 0.16), all=bp)
        if bspec.get("buckle", True):
            bcol = bspec.get("buckle_color", "#b9a26a" if bspec.get("metal", True) else "#3a2c1f")
            mp = metal(bcol, key="buckle")
            ch.cube("buckle", "body", (-bh, by0 - 0.08, -ld - 0.32), (bh, by1 + 0.08, -ld - 0.12), all=mp,
                    north=metal(shade(bcol, 1.1), key="bucklefront"))

    collar = outfit.get("collar")
    if collar:
        add_collar(ch, b, collar, outer_pad=(outer or {}).get("pad", 0.0) if outer else 0.0)

    for ex in outfit.get("extras", []):
        add_extra(ch, ex, default_group="body")


def add_extra(ch, ex: dict, default_group="body"):
    ch.cube(ex["name"], ex.get("group", default_group), ex["frm"], ex["to"], origin=ex.get("origin", (0, 0, 0)),
            rotation=ex.get("rotation", (0, 0, 0)), inflate=ex.get("inflate", 0.0), **ex["faces"])


def add_collar(ch, b: Body, collar: dict, outer_pad: float = 0.0):
    """3D collar flaps at the neck. type: jacket / shirt / coat / polo / hood."""
    kind = collar.get("type", "shirt")
    color = collar.get("color", "#555555")
    paint = collar.get("paint") or cloth(color, amp=3.0, weave=0.02, key=f"collar_{kind}")
    dark = collar.get("dark") or cloth(shade(color, 0.78), amp=2.5, key="collardark")
    top = b.torso_top
    zpad = max(0.0, outer_pad - 0.2)
    zf = -(b.chest_hd + outer_pad + 0.12)
    if kind == "jacket":
        # two wide popped collar wings folded outward + back band
        for s in (1, -1):
            g = sfx(s)
            x0, x1 = mr(s, 2.0, 5.1)
            ch.cube(f"collar{g}", "body", (x0, top - 0.25, zf - 0.38), (x1, top + 0.95, zf + 0.45),
                    all=paint, north=paint, up=dark, down=dark, origin=(s * 2.1, top + 0.1, zf - 0.1),
                    rotation=(0, 0, s * 20))
        ch.cube("collar_back", "body", (-4.6, top + 0.0, b.chest_hd + outer_pad - 0.1),
                (4.6, top + 1.05, b.chest_hd + outer_pad + 0.48), all=paint, south=paint, up=dark, down=dark)
    elif kind == "coat":
        for s in (1, -1):
            g = sfx(s)
            x0, x1 = mr(s, 1.7, 5.3)
            ch.cube(f"collar{g}", "body", (x0, top - 0.35, zf - 0.34), (x1, top + 1.15, zf + 0.45),
                    all=paint, north=paint, up=dark, down=dark, origin=(s * 1.9, top + 0.1, zf - 0.1),
                    rotation=(0, 0, s * 14))
        ch.cube("collar_back", "body", (-4.9, top + 0.0, b.chest_hd + outer_pad - 0.1),
                (4.9, top + 1.35, b.chest_hd + outer_pad + 0.5), all=paint, south=paint, up=dark, down=dark)
    elif kind == "shirt":
        for s in (1, -1):
            g = sfx(s)
            x0, x1 = mr(s, 0.85, 3.4)
            ch.cube(f"collar{g}", "body", (x0, top - 0.1, zf - 0.22), (x1, top + 0.68, zf + 0.4),
                    all=paint, north=paint, up=dark, down=dark, origin=(s * 0.95, top, zf - 0.05),
                    rotation=(0, 0, s * 26))
        ch.cube("collar_back", "body", (-3.2, top + 0.0, b.chest_hd + outer_pad - 0.08),
                (3.2, top + 0.78, b.chest_hd + outer_pad + 0.36), all=paint, south=paint, up=dark, down=dark)
    elif kind == "polo":
        for s in (1, -1):
            g = sfx(s)
            x0, x1 = mr(s, 1.15, 3.0)
            ch.cube(f"collar{g}", "body", (x0, top - 0.05, zf - 0.18), (x1, top + 0.5, zf + 0.38),
                    all=paint, north=paint, up=dark, down=dark, origin=(s * 1.2, top, zf), rotation=(0, 0, s * 24))
    elif kind == "hood":
        # bunched hood resting on the shoulders/back of the neck
        ch.cube("hood_back", "body", (-4.2, top - 0.35, b.chest_hd + outer_pad - 0.1),
                (4.2, top + 1.55, b.chest_hd + outer_pad + 0.85), all=paint, south=paint, up=paint, down=dark)
        for s in (1, -1):
            g = sfx(s)
            x0, x1 = mr(s, 2.5, 4.5)
            ch.cube(f"hood_side{g}", "body", (x0, top - 0.15, zf - 0.15), (x1, top + 1.15, zf + 1.2),
                    all=paint, north=paint, up=paint, down=dark)


# -------------------------------------------------------------------------- arms
def add_arms(ch, b: Body, arms: dict):
    """Arms with upper/lower/hand sections, optional short sleeves, cuffs, gloves and pads."""
    top = b.torso_top
    bottom = b.torso_top - b.arm_len
    f = max(0.62, min(1.08, b.arm_len / 14.6))
    hand_h = 1.9 * f
    hand_top = bottom + hand_h
    elbow = top - b.arm_len * 0.42
    for s in (1, -1):
        grp = "arm_right" if s > 0 else "arm_left"
        g = sfx(s)
        tag = "right" if s > 0 else "left"
        cx = s * b.shoulder_x

        upper = arms.get(f"upper_{tag}", arms["upper"])
        lower = arms.get(f"lower_{tag}", arms.get("lower", upper))
        hand = arms.get(f"hand_{tag}", arms.get("hand", lower))

        uw, ud = b.arm_w - 0.1, b.arm_d - 0.1
        lw, ld = b.arm_w - 0.46, b.arm_d - 0.46
        hw, hd = max(1.5, b.arm_w - 0.86), max(1.5, b.arm_d - 0.84)
        ux0, ux1 = cx - uw / 2, cx + uw / 2
        lx0, lx1 = cx - lw / 2, cx + lw / 2
        hx0, hx1 = cx - hw / 2, cx + hw / 2

        mode = arms.get("mode", "long")
        if mode == "short":
            s_bot = top - b.arm_len * 0.30
            skin = arms.get("upper_skin", lower)
            # bare upper arm under the sleeve + bare forearm (skin section in `lower`)
            ch.cube(f"upper_arm{g}", grp, (lx0, elbow - 0.15, -ld / 2), (lx1, s_bot + 0.25, ld / 2),
                    **arm_faces(s, skin))
            ch.cube(f"lower_arm{g}", grp, (lx0, hand_top - 0.08, -ld / 2), (lx1, elbow + 0.22, ld / 2),
                    **arm_faces(s, lower))
            ch.cube(f"sleeve{g}", grp, (ux0, s_bot, -ud / 2), (ux1, top + 0.08, ud / 2), inflate=0.10,
                    **arm_faces(s, upper))
        else:
            infl_u = 0.22 if mode == "puff" else 0.0
            infl_l = 0.15 if mode == "puff" else 0.0
            ch.cube(f"upper_arm{g}", grp, (ux0, elbow - 0.15, -ud / 2), (ux1, top, ud / 2), inflate=infl_u,
                    **arm_faces(s, upper))
            ch.cube(f"lower_arm{g}", grp, (lx0, hand_top - 0.08, -ld / 2), (lx1, elbow + 0.22, ld / 2),
                    inflate=infl_l, **arm_faces(s, lower))

        ch.cube(f"hand{g}", grp, (hx0, bottom, -hd / 2), (hx1, hand_top + 0.16, hd / 2), **arm_faces(s, hand))

        if mode == "rolled" and arms.get("cuff"):
            ch.cube(f"rolled_cuff{g}", grp, (lx0 - 0.16, elbow - 0.55, -ld / 2 - 0.16),
                    (lx1 + 0.16, elbow + 0.5, ld / 2 + 0.16), **arm_faces(s, arms["cuff"]))
        elif arms.get("cuff"):
            cy = hand_top + 0.15
            ch.cube(f"wrist_cuff{g}", grp, (lx0 - 0.14, cy, -ld / 2 - 0.14), (lx1 + 0.14, cy + 1.05, ld / 2 + 0.14),
                    **arm_faces(s, arms["cuff"]))
        if arms.get("glove_cuff"):
            ch.cube(f"glove_cuff{g}", grp, (hx0 - 0.16, hand_top - 0.2, -hd / 2 - 0.16),
                    (hx1 + 0.16, hand_top + 0.75, hd / 2 + 0.16), **arm_faces(s, arms["glove_cuff"]))
        if arms.get("pad"):
            ch.cube(f"shoulder_pad{g}", grp, (ux0 - 0.3, top - 1.3, -ud / 2 - 0.3), (ux1 + 0.3, top + 0.32, ud / 2 + 0.3),
                    **arm_faces(s, arms["pad"]))
        if arms.get("band"):
            by = top - b.arm_len * arms.get("band_y", 0.24)
            ch.cube(f"arm_band{g}", grp, (ux0 - 0.12, by, -ud / 2 - 0.12), (ux1 + 0.12, by + 0.9, ud / 2 + 0.12),
                    **arm_faces(s, arms["band"]))


# ------------------------------------------------------------------------ skirts
def add_skirt(ch, b: Body, name: str, y0: float, y1: float, hw: float, hd: float, front, back, side,
              top=None, bottom=None, group="body"):
    """A body-attached skirt/coat-tail tier (hangs from the hips)."""
    top = top if top is not None else side
    bottom = bottom if bottom is not None else side
    ch.cube(name, group, (-hw, y0, -hd), (hw, y1, hd), north=front, south=back, east=side, west=side,
            up=top, down=bottom)
