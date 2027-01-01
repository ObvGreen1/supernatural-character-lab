"""Shared rig geometry: body metrics, legs/boots, head, nose, ears and hairstyles."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from art import (P, cloth, denim, gradient, hair, leather, metal, mix, paint_face, paint_head_side,
                 plain_hair, shade, skin, stripes, to_img, _c)
from core import Character, flat


@dataclass
class Body:
    hip_y: float = 12.0
    torso_top: float = 24.0
    chest_hw: float = 4.15
    chest_hd: float = 2.2
    waist_hw: float = 3.85
    waist_hd: float = 2.05
    shoulder_x: float = 6.3
    arm_w: float = 3.9
    arm_d: float = 4.0
    arm_bottom: float = 9.4
    arm_len: float = 14.6
    leg_x: float = 2.08
    leg_w: float = 3.9
    leg_d: float = 3.9
    head_hw: float = 4.0
    head_h: float = 8.0
    head_hd: float = 4.0
    neck_hw: float = 1.6
    female: bool = False
    boot_top: float = 5.3

    @property
    def hb(self):
        return self.torso_top

    @property
    def ht(self):
        return self.torso_top + self.head_h

    @property
    def shoulder_y(self):
        return self.torso_top - 0.7

    @property
    def arm_in(self):
        return self.shoulder_x - self.arm_w / 2

    @property
    def arm_out(self):
        return self.shoulder_x + self.arm_w / 2

    @property
    def arm_z0(self):
        return -self.arm_d / 2

    @property
    def arm_z1(self):
        return self.arm_d / 2

    @property
    def leg_x0(self):
        return self.leg_x - self.leg_w / 2

    @property
    def leg_x1(self):
        return self.leg_x + self.leg_w / 2

    @property
    def waist_y(self):
        return self.hip_y + 1.35 if self.hip_y >= 11 else self.hip_y + 0.9


def rgb(hexstr):
    return _c(hexstr)


def mr(s, a, b):
    x0, x1 = s * a, s * b
    return (min(x0, x1), max(x0, x1))


def sfx(s):
    return "_r" if s > 0 else "_l"


def leg_faces(s, outer=None, inner=None, front=None, back=None, up=None, down=None, all=None):
    f = {}
    if all is not None:
        f["all"] = all
    if front is not None:
        f["north"] = front
    if back is not None:
        f["south"] = back
    if s > 0:
        if outer is not None:
            f["east"] = outer
        if inner is not None:
            f["west"] = inner
    else:
        if outer is not None:
            f["west"] = outer
        if inner is not None:
            f["east"] = inner
    if up is not None:
        f["up"] = up
    if down is not None:
        f["down"] = down
    return f


def register_groups(ch: Character, b: Body):
    ch.group("body", (0, b.hip_y, 0), color=1)
    ch.group("head", (0, b.torso_top, 0), color=2)
    ch.group("arm_right", (b.shoulder_x, b.shoulder_y, 0), color=3)
    ch.group("arm_left", (-b.shoulder_x, b.shoulder_y, 0), color=4)
    ch.group("leg_right", (b.leg_x, b.hip_y, 0), color=5)
    ch.group("leg_left", (-b.leg_x, b.hip_y, 0), color=6)


# ------------------------------------------------------------------- legs & feet
def add_foot(ch: Character, b: Body, s: int, kind: str, colors: dict, top: float, leg_w=None, leg_d=None,
             shaft_top=None):
    grp = "leg_right" if s > 0 else "leg_left"
    lw = leg_w if leg_w is not None else b.leg_w
    ld = leg_d if leg_d is not None else b.leg_d
    cx = b.leg_x
    x0, x1 = cx - lw / 2 + 0.08, cx + lw / 2 - 0.08
    zf = -(ld / 2 + 1.45)
    zb = ld / 2 + 0.2
    main = colors.get("boot", "#2b1d15")
    sole_c = colors.get("sole", "#15110e")
    trim = colors.get("trim", main)
    g = sfx(s)

    if kind == "fins":
        blade = colors.get("fin", "#2f6f9e")
        edge = colors.get("fin_edge", "#1a222c")
        fp = cloth(colors.get("boot", "#1d2228"), amp=2.5, weave=0.02, key="finboot")
        ch.cube(f"fin_pocket{g}", grp, (mr(s, x0, x1)[0], 0.0, -(ld / 2 + 1.7)), (mr(s, x0, x1)[1], 1.9, zb),
                all=fp, north=cloth(edge, amp=2.5, key="finedge"), up=fp,
                north_=None) if False else None
        ch.cube(f"fin_pocket{g}", grp, (mr(s, x0, x1)[0], 0.0, -(ld / 2 + 1.7)), (mr(s, x0, x1)[1], 1.9, zb),
                all=fp, north=cloth(edge, amp=2.5, key="finedge"), up=fp)
        # blade: two flat plates fanning out in front of the foot
        b0, b1 = mr(s, cx - 1.85, cx + 1.85)
        ch.cube(f"fin_blade{g}", grp, (b0, 0.04, -8.6), (b1, 0.78, -(ld / 2 + 1.2)),
                all=cloth(blade, amp=3.0, weave=0.03, key="finblade"),
                up=gradient(shade(blade, 1.08), shade(blade, 0.9), key="finblade_top"),
                north=cloth(edge, amp=2.0, key="fin_edge"))
        c0, c1 = mr(s, cx - 1.4, cx + 1.4)
        ch.cube(f"fin_tip{g}", grp, (c0, 0.04, -12.6), (c1, 0.62, -8.5),
                all=cloth(blade, amp=3.0, weave=0.03, key="finblade"),
                up=gradient(shade(blade, 1.04), shade(blade, 0.88), key="finblade_top"),
                north=cloth(edge, amp=2.0, key="fin_edge"),
                east=flat(edge), west=flat(edge))
        return

    if kind == "barefoot":
        sp = skin(colors.get("foot", colors.get("skin", "#d9a883")))
        toe = P(lambda w, h, rng: _toe_painter(w, h, rng, colors.get("foot", colors.get("skin", "#d9a883"))), key="toes")
        ch.cube(f"foot{g}", grp, (mr(s, x0 + 0.1, x1 - 0.1)[0], 0.0, zf + 0.3), (mr(s, x0 + 0.1, x1 - 0.1)[1], 1.65, zb),
                all=sp, north=toe, up=sp,
                down=flat(shade(colors.get("foot", "#d9a883"), 0.78)))
        return

    leather_p = leather(main, key="bootleather")
    sole_p = cloth(sole_c, amp=2.0, top=0.0, bottom=0.0, key="sole")
    toe_hi = leather(shade(main, 1.12), key="boottoe")
    foot_top = top
    # main foot
    fx0, fx1 = mr(s, x0, x1)
    ch.cube(f"foot{g}", grp, (fx0, 0.32, zf), (fx1, foot_top, zb),
            all=leather_p, north=toe_hi, up=P(lambda w, h, rng: _foot_top(w, h, rng, main, trim), key="foottop"))
    # sole (slightly proud of the upper)
    ch.cube(f"sole{g}", grp, (fx0 - 0.06, 0.0, zf - 0.08), (fx1 + 0.06, 0.36, zb + 0.06), all=sole_p,
            north=cloth(shade(sole_c, 1.1), amp=1.5, key="sole"), up=flat(sole_c))
    # toe cap
    ch.cube(f"toecap{g}", grp, (mr(s, x0 + 0.12, x1 - 0.12)[0], 0.36, zf - 0.1), (mr(s, x0 + 0.12, x1 - 0.12)[1], foot_top - 0.3, zf + 1.05),
            all=toe_hi, up=leather(shade(main, 1.18), key="boottoe"))
    if kind in ("shoes", "sneakers", "dress"):
        # laces / tongue detail painted as a small raised cube
        if kind == "sneakers":
            lace = cloth(colors.get("lace", "#e6e2da"), amp=1.5, key="lace")
            ch.cube(f"laces{g}", grp, (mr(s, cx - 1.0, cx + 1.0)[0], foot_top - 0.08, zf + 1.3), (mr(s, cx - 1.0, cx + 1.0)[1], foot_top + 0.1, zf + 3.2),
                    all=lace, up=stripes(colors.get("lace", "#e6e2da"), shade(main, 0.8), period=1, horizontal=True, key="lace_top"))
        return
    # boots: shaft + cuff
    st = shaft_top if shaft_top is not None else (b.boot_top if top < b.boot_top else top)
    if st > foot_top + 0.2:
        sx0, sx1 = mr(s, x0 + 0.14, x1 - 0.14)
        ch.cube(f"bootshaft{g}", grp, (sx0, foot_top - 0.15, -(ld / 2 - 0.02)), (sx1, st, ld / 2 - 0.02),
                all=leather_p, north=P(lambda w, h, rng: _boot_front(w, h, rng, main), key="bootfront"),
                up=flat(shade(main, 0.9)))
        ch.cube(f"bootcuff{g}", grp, (sx0 - 0.08, st - 0.75, -(ld / 2 + 0.02)), (sx1 + 0.08, st - 0.35, ld / 2 + 0.02),
                all=leather(shade(main, 0.86), key="bootcuff"), up=flat(shade(main, 0.8)))


def _foot_top(w, h, rng, c, trim):
    arr = np.empty((h, w, 3), dtype=float)
    arr[:] = _c(c)
    arr *= (1 + np.linspace(0.10, -0.04, h))[:, None, None]
    arr += rng.normal(0, 4, (h, w, 1))
    # crease lines near the ankle end (bottom rows = towards heel)
    for y in range(max(0, h - 3), h):
        arr[y] *= 0.88
    return to_img(arr)


def _boot_front(w, h, rng, c):
    arr = np.empty((h, w, 3), dtype=float)
    arr[:] = _c(c) * 0.9
    arr += rng.normal(0, 3, (h, w, 1))
    # lace lines
    for y in range(1, h - 1, 2):
        x0, x1 = max(0, w // 2 - 1), min(w - 1, w // 2 + 1)
        arr[y, x0:x1 + 1] = _c(c) * 1.45 + 12
        arr[y + 1 if y + 1 < h else y, x0:x1 + 1] = _c(c) * 0.62
    return to_img(arr)


def _toe_painter(w, h, rng, c):
    arr = np.empty((h, w, 3), dtype=float)
    base = _c(c)
    arr[:] = base * 1.02
    # toe separation lines
    if w >= 4:
        for x in range(1, w - 1, max(1, w // 4)):
            arr[h - max(2, h // 2):, x] *= 0.78
    arr[: max(1, h // 3)] *= 0.86
    arr += rng.normal(0, 2, (h, w, 1))
    return to_img(arr)


def add_legs(ch: Character, b: Body, legs: dict):
    """legs = {kind, upper{front,back,outer,inner,top}, lower{...}, cuff, pants, shoes{...}}"""
    kind = legs.get("kind", "long")
    boot_top = legs.get("boot_top", b.boot_top)
    shoes = legs.get("shoes", {})
    shoe_kind = shoes.get("kind", "boots")
    foot_top = legs.get("foot_top", 2.1)
    for s in (1, -1):
        grp = "leg_right" if s > 0 else "leg_left"
        g = sfx(s)
        lw, ld = b.leg_w, b.leg_d
        cx = b.leg_x
        x0, x1 = cx - lw / 2, cx + lw / 2
        z0, z1 = -ld / 2, ld / 2

        def side_cube(name, ax0, ax1, y0, y1, az0, az1, d, inflate=0.0):
            lo, hi = mr(s, ax0, ax1)
            dd = dict(d)
            if dd.get("down") is None:
                dd["down"] = dd.get("inner") or dd.get("outer") or dd.get("back") or dd.get("front") or dd.get("up")
            return ch.cube(name + g, grp, (lo, y0, az0), (hi, y1, az1), inflate=inflate,
                           **leg_faces(s, **{k: v for k, v in dd.items() if v is not None}))

        if kind == "long":
            no_shaft = shoe_kind in ("shoes", "sneakers", "dress")
            low_y = (foot_top - 0.15) if no_shaft else (boot_top - 0.45)
            knee_y = boot_top + 1.25
            up = legs["upper"]
            lo = legs.get("lower", up)
            side_cube("thigh", x0, x1, knee_y, b.hip_y + 0.35, z0, z1, up)
            side_cube("shin", x0 + 0.11, x1 - 0.11, low_y, knee_y + 0.3, z0 + 0.09, z1 - 0.09, lo)
            if legs.get("cuff", True):
                cf = legs.get("cuff_paint", lo.get("outer"))
                cy0 = (foot_top - 0.22) if no_shaft else (boot_top - 0.62)
                side_cube("cuff", x0 + 0.02, x1 - 0.02, cy0, cy0 + 1.04, z0 + 0.01, z1 - 0.01,
                          {"front": cf, "back": cf, "outer": cf, "inner": cf, "up": cf, "all": cf}, inflate=0.05)
            add_foot(ch, b, s, shoe_kind, shoes, top=foot_top, leg_w=lw, leg_d=ld, shaft_top=boot_top)
        elif kind == "shorts":
            sh_len = legs.get("short_len", 2.6)
            up = legs["upper"]
            side_cube("shorts", x0 - 0.05, x1 + 0.05, b.hip_y - sh_len, b.hip_y + 0.35, z0 - 0.05, z1 + 0.05, up)
            legp = legs["leg"]
            side_cube("bareleg", x0 + 0.42, x1 - 0.42, 1.3, b.hip_y - sh_len + 0.35, z0 + 0.42, z1 - 0.42, legp)
            add_foot(ch, b, s, shoe_kind, shoes, top=foot_top if foot_top != 2.1 else 1.65, leg_w=lw, leg_d=ld)
        elif kind == "bare":
            legp = legs["leg"]
            side_cube("bareleg", x0 + 0.38, x1 - 0.38, 1.1, b.hip_y + 0.2, z0 + 0.38, z1 - 0.38, legp)
            add_foot(ch, b, s, shoe_kind, shoes, top=foot_top if foot_top != 2.1 else 1.65, leg_w=lw, leg_d=ld)
        elif kind == "turnout":
            knee_y = boot_top + 1.4
            up, lo = legs["upper"], legs.get("lower", legs["upper"])
            side_cube("turnout_thigh", x0 - 0.25, x1 + 0.25, knee_y - 0.2, b.hip_y + 0.35, z0 - 0.25, z1 + 0.25, up)
            side_cube("turnout_shin", x0 - 0.12, x1 + 0.12, boot_top - 0.3, knee_y + 0.45, z0 - 0.1, z1 + 0.1, lo)
            add_foot(ch, b, s, shoe_kind, shoes, top=foot_top if foot_top != 2.1 else 2.3, leg_w=lw, leg_d=ld, shaft_top=boot_top)
        elif kind == "wetsuit":
            knee_y = boot_top + 1.2
            up, lo = legs["upper"], legs.get("lower", legs["upper"])
            side_cube("suit_thigh", x0 + 0.16, x1 - 0.16, knee_y, b.hip_y + 0.35, z0 + 0.16, z1 - 0.16, up)
            side_cube("suit_shin", x0 + 0.2, x1 - 0.2, 1.4, knee_y + 0.3, z0 + 0.2, z1 - 0.2, lo)
            add_foot(ch, b, s, shoe_kind, shoes, top=foot_top if foot_top != 2.1 else 1.9, leg_w=lw, leg_d=ld)
        elif kind == "sleeper":
            # footed baby sleeper: one soft leg cube + a rounded foot cube pointing forward
            sp = legs["suit"]
            fp = legs.get("foot", sp)
            lo, hi = mr(s, x0 + 0.03, x1 - 0.03)
            ch.cube(f"sleeper_leg{g}", grp, (lo, 0.9, z0 + 0.1), (hi, b.hip_y + 0.35, z1 - 0.08),
                    all=sp, north=sp, up=sp, down=flat(shade(legs.get("sole", "#9fb0c2"), 0.9)))
            lo, hi = mr(s, x0 - 0.12, x1 + 0.12)
            ch.cube(f"sleeper_foot{g}", grp, (lo, 0.0, -(ld / 2 + 1.15)), (hi, 1.4, ld / 2 + 0.06),
                    all=fp, north=fp, up=fp, down=flat(shade(legs.get("sole", "#9fb0c2"), 0.85)))
        else:
            raise ValueError(f"unknown legs kind {kind}")


# ------------------------------------------------------------------------ head
def add_neck(ch: Character, b: Body, skin_c):
    hw = b.neck_hw
    ch.cube("neck", "body", (-hw, b.torso_top - 1.2, -(hw - 0.15)), (hw, b.torso_top + 0.9, hw - 0.15),
            all=gradient(shade(skin_c, 0.86), shade(skin_c, 0.97), amp=1.5, key="neck"))


def face_spec(look, b: Body | None = None):
    f = dict(look.get("face", {}))
    f.setdefault("skin", look.get("skin", "#d69c79"))
    hc = look.get("hair", {})
    f.setdefault("brow", hc.get("brow", shade(hc.get("base", "#3a2a1e"), 0.8)))
    f.setdefault("hair_front", hc.get("base", "#4a3626"))
    return f


def add_head(ch: Character, b: Body, look: dict):
    """Base head cube, nose, ears, painted face. Hair is added separately."""
    fs = face_spec(look, b)
    fspec = fs
    ch.meta["face"] = fspec
    skin_c = fs["skin"]
    hw, hd, hb, ht = b.head_hw, b.head_hd, b.hb, b.ht
    sc = fs.get("scale", 2.0)
    back_p = P(lambda w, h, rng: _head_back(w, h, rng, fs), scale=sc, key="headback")
    top_p = skin(shade(skin_c, 0.94), key="headtop")
    down_p = skin(shade(skin_c, 0.8), key="headdown")
    ch.cube("head", "head", (-hw, hb, -hd), (hw, ht, hd),
            north=paint_face(fs), south=back_p,
            east=paint_head_side(fs, "east"), west=paint_head_side(fs, "west"),
            up=top_p, down=down_p, origin=(0, b.torso_top, 0))
    # ears (small geometry boxes)
    ear_y0, ear_y1 = hb + b.head_h * 0.43, hb + b.head_h * 0.72
    for s in (1, -1):
        g = sfx(s)
        lo, hi = mr(s, hw - 0.05, hw + 0.42)
        ch.cube(f"ear{g}", "head", (lo, ear_y0, -0.55), (hi, ear_y1, 0.85),
                all=skin(shade(skin_c, 0.98), key="ear"),
                north=skin(shade(skin_c, 1.02), key="ear"),
                up=skin(shade(skin_c, 1.06), key="ear"),
                down=flat(shade(skin_c, 0.78)))
    # nose (geometry gives a real profile)
    nw = fs.get("nose_w", 0.62 if b.female else 0.72)
    nh = fs.get("nose_h", 1.35 if b.female else 1.75)
    ny1 = hb + b.head_h * fs.get("nose_y", 0.51)
    ny0 = ny1 - nh
    nz = fs.get("nose_d", 0.42 if b.female else 0.58)
    ch.cube("nose", "head", (-nw, ny0, -hd - nz), (nw, ny1, -hd + 0.15),
            all=skin(shade(skin_c, 0.95), key="nose"),
            north=gradient(shade(skin_c, 1.08), shade(skin_c, 0.95), amp=1.5, key="nosetip"),
            up=skin(shade(skin_c, 1.04), key="nosebridge"),
            down=skin(shade(skin_c, 0.72), key="nosebase"),
            east=skin(shade(skin_c, 0.88), key="noseside"),
            west=skin(shade(skin_c, 0.88), key="noseside"))


def _head_back(w, h, rng, fs):
    skin_c = _c(fs["skin"])
    hair_c = _c(fs.get("hair_back", fs.get("hair_front", "#4a3626")))
    arr = np.empty((h, w, 3), dtype=float)
    for y in range(h):
        t = y / max(1, h - 1)
        arr[y, :] = skin_c * (0.93 - 0.10 * t)
    arr += rng.normal(0, 2.0, (h, w, 1))
    # hair fringe at the top rows
    top_rows = int(round(h * 0.14))
    for y in range(top_rows):
        v = 1.0 if y < top_rows - 1 else 0.6
        for x in range(w):
            arr[y, x] = arr[y, x] * (1 - v) + hair_c * rng.uniform(0.82, 1.12) * v
    return to_img(arr)


# ------------------------------------------------------------------------ hair
def _hp(color, flow="v", light=None, dark=None):
    c = rgb(color)
    lt = rgb(light) if light is not None else np.clip(c * 1.42 + 20, 0, 255)
    dk = rgb(dark) if dark is not None else c * 0.62
    return hair(color, lt, dk, flow=flow)


def hair_short(ch: Character, b: Body, color, style="quiff", light=None, dark=None, vol=1.0):
    """Short hairstyles: quiff, crop, fringe, shaved, spiky."""
    hw, hd, hb, ht = b.head_hw, b.head_hd, b.hb, b.ht
    top_p, side_p = _hp(color, "diag", light, dark), _hp(color, "v", light, dark)
    short = style in ("shaved", "buzz")
    cap_h = 0.42 if short else 0.78 * vol
    cap_x = hw + (0.12 if short else 0.24)
    cap_zf, cap_zb = -(hd + (0.0 if short else 0.1)), hd + (0.12 if short else 0.24)
    ch.cube("hair_cap", "head", (-cap_x, ht - (0.22 if short else 0.5), cap_zf), (cap_x, ht + cap_h, cap_zb),
            all=side_p, up=top_p, north=side_p, south=side_p, down=flat(shade(color, 0.7)))
    if style == "shaved":
        # subtle darker stubble sides painted as very thin panels at the temples/back
        return
    side_top = ht - (2.6 if short else 3.2)
    for s in (1, -1):
        lo, hi = mr(s, hw - 0.1, hw + 0.34)
        ch.cube(f"hair_side{sfx(s)}", "head", (lo, side_top, -2.9 if style != "buzz" else -2.2), (hi, ht + 0.25, hd + 0.16),
                all=side_p, north=side_p, south=side_p, down=flat(shade(color, 0.75)))
    # back + nape
    ch.cube("hair_back", "head", (-hw - 0.22, ht - (3.4 if not short else 2.6), hd - 0.05), (hw + 0.22, ht + 0.3, hd + 0.36),
            all=side_p, south=side_p, down=flat(shade(color, 0.72)))
    ch.cube("hair_nape", "head", (-hw + 0.7, ht - (4.6 if not short else 3.2), hd + 0.02), (hw - 0.7, ht - 2.6, hd + 0.3),
            all=side_p, south=side_p, down=flat(shade(color, 0.72)))
    if short:
        return
    if style == "quiff":
        # swept-up front: three stepped fringe blocks, middle raised into a quiff
        pieces = [
            ("hair_fringe_r", 0.9, hw + 0.27, ht - 1.35, ht + 0.42, hd + 0.42, 0.5),
            ("hair_fringe_m", -1.5, 1.15, ht - 0.95, ht + 0.98 * vol, hd + 0.56, 0.72),
            ("hair_fringe_l", -hw - 0.27, -1.2, ht - 1.55, ht + 0.3, hd + 0.36, 0.42),
        ]
        for name, x0, x1, y0, y1, zz, rot in pieces:
            ch.cube(name, "head", (x0, y0, -hd - zz), (x1, y1, -hd + 0.15), all=side_p, north=side_p, up=top_p,
                    down=flat(shade(color, 0.7)))
        # sideburn wisps
        for s in (1, -1):
            lo, hi = mr(s, hw - 0.05, hw + 0.2)
            ch.cube(f"sideburn{sfx(s)}", "head", (lo, ht - 4.9, -hd + 0.05), (hi, ht - 2.9, -hd + 1.05), all=side_p)
    elif style == "fringe":
        # side-swept fringe falling across the forehead
        ch.cube("hair_fringe_main", "head", (-hw - 0.25, ht - 1.95, -hd - 0.42), (hw * 0.45, ht + 0.45, -hd + 0.2),
                all=side_p, north=side_p, up=top_p, down=flat(shade(color, 0.7)))
        ch.cube("hair_fringe_side", "head", (hw * 0.3, ht - 1.2, -hd - 0.36), (hw + 0.25, ht + 0.42, -hd + 2.2),
                all=side_p, north=side_p, up=top_p, down=flat(shade(color, 0.7)))
        for s in (1, -1):
            lo, hi = mr(s, hw - 0.05, hw + 0.22)
            ch.cube(f"sideburn{sfx(s)}", "head", (lo, ht - 4.4, -hd + 0.05), (hi, ht - 2.8, -hd + 0.9), all=side_p)
    elif style == "crop":
        # short, slightly receding: small textured top front & temple fade
        ch.cube("hair_front_l", "head", (-hw - 0.22, ht - 0.85, -hd - 0.2), (-hw * 0.35, ht + 0.34, -hd + 0.2),
                all=side_p, north=side_p, up=top_p, down=flat(shade(color, 0.7)))
        ch.cube("hair_front_r", "head", (hw * 0.35, ht - 0.85, -hd - 0.2), (hw + 0.22, ht + 0.34, -hd + 0.2),
                all=side_p, north=side_p, up=top_p, down=flat(shade(color, 0.7)))
        ch.cube("hair_tuft", "head", (-1.9, ht + 0.3, -hd - 0.1), (1.6, ht + 0.72 * vol, -hd + 1.9),
                all=side_p, north=side_p, up=top_p, down=flat(shade(color, 0.7)))
    elif style == "spiky":
        for i, (x0, x1) in enumerate(((-hw - 0.2, -1.6), (-1.8, 0.4), (0.2, hw + 0.2))):
            ch.cube(f"hair_spike_{i}", "head", (x0, ht - 1.1, -hd - 0.35), (x1, ht + 0.75 + 0.25 * (i == 1), -hd + 0.25),
                    all=side_p, north=side_p, up=top_p, down=flat(shade(color, 0.7)))


def hair_long(ch: Character, b: Body, color, length=7.0, style="straight", fringe="parted", light=None,
              dark=None, front_locks=True, siderow=True, wave=0.0):
    """Long hair: cap + fringe + side curtains + back sheet reaching shoulder/mid-back."""
    hw, hd, hb, ht = b.head_hw, b.head_hd, b.hb, b.ht
    top_p, side_p = _hp(color, "diag", light, dark), _hp(color, "v", light, dark)
    ch.cube("hair_cap", "head", (-hw - 0.3, ht - 0.55, -hd - 0.14), (hw + 0.3, ht + 0.8, hd + 0.28),
            all=side_p, up=top_p, north=side_p, south=side_p, down=flat(shade(color, 0.7)))
    # crown volume for wavy hair
    if wave > 0:
        ch.cube("hair_crown", "head", (-hw + 0.3, ht + 0.5, -hd + 0.5), (hw - 0.3, ht + 1.0 + 0.25 * wave, hd - 0.2),
                all=top_p, up=top_p, down=flat(shade(color, 0.7)))
    if fringe == "parted":
        # two sweeping fringe blocks leaving a centre/side part
        ch.cube("hair_fringe_l", "head", (-hw - 0.28, ht - 2.5, -hd - 0.42), (-0.15, ht + 0.5, -hd + 0.25),
                all=side_p, north=side_p, up=top_p, down=flat(shade(color, 0.7)))
        ch.cube("hair_fringe_r", "head", (0.05, ht - 2.15, -hd - 0.4), (hw + 0.28, ht + 0.5, -hd + 0.25),
                all=side_p, north=side_p, up=top_p, down=flat(shade(color, 0.7)))
    elif fringe == "swept":
        ch.cube("hair_fringe_main", "head", (-hw - 0.28, ht - 2.45, -hd - 0.45), (hw * 0.5, ht + 0.5, -hd + 0.25),
                all=side_p, north=side_p, up=top_p, down=flat(shade(color, 0.7)))
        ch.cube("hair_fringe_side", "head", (hw * 0.2, ht - 1.5, -hd - 0.36), (hw + 0.3, ht + 0.46, -hd + 2.4),
                all=side_p, north=side_p, up=top_p, down=flat(shade(color, 0.7)))
    elif fringe == "curtain":
        # centre part: two short curtains framing the forehead
        ch.cube("hair_fringe_l", "head", (-hw - 0.3, ht - 2.9, -hd - 0.4), (-hw * 0.28, ht + 0.5, -hd + 0.25),
                all=side_p, north=side_p, up=top_p, down=flat(shade(color, 0.7)))
        ch.cube("hair_fringe_r", "head", (hw * 0.28, ht - 2.9, -hd - 0.4), (hw + 0.3, ht + 0.5, -hd + 0.25),
                all=side_p, north=side_p, up=top_p, down=flat(shade(color, 0.7)))
    # side curtains from the temples down (below the chin for long hair)
    side_bottom = hb - length * 0.42
    for s in (1, -1):
        lo, hi = mr(s, hw - 0.25, hw + 0.48)
        ch.cube(f"hair_side{sfx(s)}", "head", (lo, side_bottom, -hd + 0.15), (hi, ht + 0.45, hd + 0.12),
                all=side_p, north=side_p, south=side_p, down=flat(shade(color, 0.74)))
        if siderow:
            # a second thinner lock swept outward at cheek height for wavy styles
            lo, hi = mr(s, hw + 0.38, hw + 0.72 + 0.12 * wave)
            ch.cube(f"hair_wave_a{sfx(s)}", "head", (lo, hb - length * 0.25, -1.9), (hi, hb + 2.5, 2.4),
                    all=side_p, south=side_p, north=side_p, down=flat(shade(color, 0.74)))
    # back sheet
    ch.cube("hair_back_top", "head", (-hw - 0.32, ht - 3.3, hd - 0.1), (hw + 0.32, ht + 0.45, hd + 0.42),
            all=side_p, south=side_p, down=flat(shade(color, 0.74)))
    ch.cube("hair_back", "head", (-hw - 0.3, hb - length, hd - 0.08), (hw + 0.3, ht - 2.9, hd + 0.5 + 0.1 * wave),
            all=side_p, south=side_p, down=flat(shade(color, 0.72)))
    # tapered/wavy bottom layer
    ch.cube("hair_back_tail", "head", (-hw + 0.25, hb - length - 1.1, hd + 0.0), (hw - 0.25, hb - length + 1.3, hd + 0.42),
            all=side_p, south=side_p, down=flat(shade(color, 0.72)))
    if wave > 0:
        ch.cube("hair_back_wave", "head", (-hw + 0.6, hb - length * 0.62, hd + 0.45), (hw - 0.6, hb - length * 0.3, hd + 0.72),
                all=side_p, south=side_p, down=flat(shade(color, 0.72)))
    # front locks falling over the shoulders / collarbone
    if front_locks:
        lock_bottom = hb - length * 0.62
        for s in (1, -1):
            lo, hi = mr(s, hw - 1.15, hw - 0.05)
            ch.cube(f"hair_lock{sfx(s)}", "head", (lo, lock_bottom, -hd - 0.12), (hi, hb + 1.4, -hd + 0.62),
                    all=side_p, north=side_p, south=side_p, down=flat(shade(color, 0.74)))


def hair_ponytail(ch: Character, b: Body, color, length=6.0, light=None, dark=None, high=True, tail_w=1.9):
    hw, hd, hb, ht = b.head_hw, b.head_hd, b.hb, b.ht
    top_p, side_p = _hp(color, "diag", light, dark), _hp(color, "v", light, dark)
    ch.cube("hair_cap", "head", (-hw - 0.26, ht - 0.55, -hd - 0.1), (hw + 0.26, ht + 0.72, hd + 0.2),
            all=side_p, up=top_p, north=side_p, south=side_p, down=flat(shade(color, 0.7)))
    # centre-parted fringe swept back toward the tie
    ch.cube("hair_sweep_l", "head", (-hw - 0.25, ht - 1.9, -hd - 0.34), (-0.1, ht + 0.5, -hd + 0.2),
            all=side_p, north=side_p, up=top_p, down=flat(shade(color, 0.7)))
    ch.cube("hair_sweep_r", "head", (0.1, ht - 1.9, -hd - 0.34), (hw + 0.25, ht + 0.5, -hd + 0.2),
            all=side_p, north=side_p, up=top_p, down=flat(shade(color, 0.7)))
    for s in (1, -1):
        lo, hi = mr(s, hw - 0.18, hw + 0.34)
        ch.cube(f"hair_side{sfx(s)}", "head", (lo, ht - 3.0, -2.4), (hi, ht + 0.3, hd + 0.1),
                all=side_p, south=side_p, north=side_p, down=flat(shade(color, 0.74)))
    ch.cube("hair_back", "head", (-hw - 0.2, ht - 3.9, hd - 0.08), (hw + 0.2, ht + 0.3, hd + 0.34),
            all=side_p, south=side_p, down=flat(shade(color, 0.74)))
    # tie + tail
    ty = ht - 1.3 if high else ht - 2.6
    ch.cube("hair_tie", "head", (-1.1, ty - 0.5, hd + 0.3), (1.1, ty + 0.5, hd + 1.0),
            all=cloth("#2a2420", amp=2.0, key="hairtie"))
    ch.cube("hair_tail_a", "head", (-tail_w / 2, ty - 1.0, hd + 0.8), (tail_w / 2, ty + 0.9, hd + 2.3),
            all=side_p, south=side_p, up=top_p, down=flat(shade(color, 0.74)))
    ch.cube("hair_tail_b", "head", (-tail_w / 2 + 0.25, ty - length * 0.62, hd + 1.2), (tail_w / 2 - 0.25, ty - 0.4, hd + 2.5),
            all=side_p, south=side_p, down=flat(shade(color, 0.74)))
    ch.cube("hair_tail_c", "head", (-tail_w / 2 + 0.5, ty - length, hd + 1.05), (tail_w / 2 - 0.5, ty - length * 0.58, hd + 2.2),
            all=side_p, south=side_p, down=flat(shade(color, 0.74)))


def hair_bob(ch: Character, b: Body, color, length=3.2, light=None, dark=None, curl=0.0):
    hw, hd, hb, ht = b.head_hw, b.head_hd, b.hb, b.ht
    top_p, side_p = _hp(color, "diag", light, dark), _hp(color, "v", light, dark)
    ch.cube("hair_cap", "head", (-hw - 0.3, ht - 0.55, -hd - 0.12), (hw + 0.3, ht + 0.85, hd + 0.26),
            all=side_p, up=top_p, north=side_p, south=side_p, down=flat(shade(color, 0.7)))
    ch.cube("hair_fringe", "head", (-hw - 0.3, ht - 2.3, -hd - 0.4), (hw + 0.3, ht + 0.5, -hd + 0.25),
            all=side_p, north=side_p, up=top_p, down=flat(shade(color, 0.7)))
    for s in (1, -1):
        lo, hi = mr(s, hw - 0.2, hw + 0.44)
        ch.cube(f"hair_side{sfx(s)}", "head", (lo, hb - length * 0.35, -hd + 0.2), (hi, ht + 0.45, hd + 0.14),
                all=side_p, south=side_p, north=side_p, down=flat(shade(color, 0.74)))
        lo, hi = mr(s, hw - 0.3, hw + 0.56)
        ch.cube(f"hair_bob_curl{sfx(s)}", "head", (lo, hb - length, -hd - 0.1), (hi, hb - length * 0.15, hd + 0.2),
                all=side_p, south=side_p, north=side_p, down=flat(shade(color, 0.74)))
    ch.cube("hair_back", "head", (-hw - 0.28, hb - length, hd - 0.08), (hw + 0.28, ht - 2.8, hd + 0.46),
            all=side_p, south=side_p, down=flat(shade(color, 0.74)))


def hair_bun(ch: Character, b: Body, color, light=None, dark=None, bun_size=2.3):
    hw, hd, hb, ht = b.head_hw, b.head_hd, b.hb, b.ht
    top_p, side_p = _hp(color, "diag", light, dark), _hp(color, "v", light, dark)
    ch.cube("hair_cap", "head", (-hw - 0.26, ht - 0.55, -hd - 0.1), (hw + 0.26, ht + 0.72, hd + 0.22),
            all=side_p, up=top_p, north=side_p, south=side_p, down=flat(shade(color, 0.7)))
    ch.cube("hair_sweep_l", "head", (-hw - 0.26, ht - 1.7, -hd - 0.34), (-0.08, ht + 0.45, -hd + 0.22),
            all=side_p, north=side_p, up=top_p, down=flat(shade(color, 0.7)))
    ch.cube("hair_sweep_r", "head", (0.08, ht - 1.7, -hd - 0.34), (hw + 0.26, ht + 0.45, -hd + 0.22),
            all=side_p, north=side_p, up=top_p, down=flat(shade(color, 0.7)))
    for s in (1, -1):
        lo, hi = mr(s, hw - 0.18, hw + 0.3)
        ch.cube(f"hair_side{sfx(s)}", "head", (lo, ht - 3.1, -2.2), (hi, ht + 0.3, hd + 0.1),
                all=side_p, south=side_p, north=side_p, down=flat(shade(color, 0.74)))
    ch.cube("hair_back", "head", (-hw - 0.2, ht - 3.7, hd - 0.08), (hw + 0.2, ht + 0.3, hd + 0.34),
            all=side_p, south=side_p, down=flat(shade(color, 0.74)))
    # bun at the back of the crown, plus a small wrap
    ch.cube("hair_bun", "head", (-bun_size / 2, ht - bun_size - 0.4, hd + 0.2), (bun_size / 2, ht + 0.1, hd + bun_size * 0.8),
            all=side_p, south=top_p, up=top_p, down=flat(shade(color, 0.72)))
    ch.cube("hair_bun_wrap", "head", (-bun_size / 2 - 0.25, ht - bun_size * 0.55, hd + 0.1), (bun_size / 2 + 0.25, ht - bun_size * 0.2, hd + bun_size * 0.55),
            all=cloth(shade(color, 0.7), amp=2.0, key="bunwrap"))
