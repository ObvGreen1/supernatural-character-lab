"""Procedural pixel-art painters for character faces, hair, fabrics and leather."""
from __future__ import annotations

import math

import numpy as np
from PIL import Image

from core import Paint


def _c(color):
    if isinstance(color, str):
        color = color.lstrip("#")
        return np.array([int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)], dtype=float)
    return np.array([float(color[0]), float(color[1]), float(color[2])])


def mix(a, b, t):
    a, b = _c(a), _c(b)
    return a * (1 - t) + b * t


def shade(color, f):
    return np.clip(_c(color) * f, 0, 255)


def to_img(arr):
    a = np.clip(arr, 0, 255).astype(np.uint8)
    if a.ndim == 2:
        a = np.dstack([a, a, a])
    if a.shape[2] == 3:
        a = np.dstack([a, np.full(a.shape[:2], 255, dtype=np.uint8)])
    return a


def P(fn, scale=1.0, key=""):
    return Paint(fn=fn, scale=scale, key=key)


# ------------------------------------------------------------------ base paints
def gradient(top, bottom, amp=2.5, key="grad"):
    top, bottom = _c(top), _c(bottom)

    def fn(w, h, rng):
        t = np.linspace(0, 1, h)[:, None, None]
        arr = top[None, None, :] * (1 - t) + bottom[None, None, :] * t
        arr = np.broadcast_to(arr, (h, w, 3)).astype(float).copy()
        arr += rng.normal(0, amp, (h, w, 1))
        return to_img(arr)
    return P(fn, key=key)


def cloth(c, amp=3.2, weave=0.0, top=0.05, bottom=-0.05, key="cloth"):
    c = _c(c)

    def fn(w, h, rng):
        arr = np.empty((h, w, 3), dtype=float)
        arr[:] = c
        arr *= (1 + np.linspace(top, bottom, h))[:, None, None]
        if weave:
            yy, xx = np.mgrid[0:h, 0:w]
            wv = min(weave, 0.02)
            arr *= 1 + wv * np.where((xx + yy) % 2 == 0, 1.0, -1.0)[..., None]
        arr += rng.normal(0, amp, (h, w, 1))
        # low-frequency blotches for worn fabric
        if w > 2 and h > 2:
            lw, lh = max(1, w // 3), max(1, h // 3)
            small = rng.normal(0, amp * 1.2, (lh, lw))
            big = np.asarray(Image.fromarray(((small - small.min()) / max(1e-6, float(np.ptp(small))) * 255).astype(np.uint8))
                             .resize((w, h), Image.BILINEAR), dtype=float) / 255.0 - 0.5
            arr += big[..., None] * amp * 3.2
        return to_img(arr)
    return P(fn, key=key)


def leather(c, amp=4.5, hi=0.10, lo=-0.12, key="leather"):
    c = _c(c)

    def fn(w, h, rng):
        arr = np.empty((h, w, 3), dtype=float)
        arr[:] = c
        # mottled grain
        if w > 1 and h > 1:
            lw, lh = max(1, w // 2), max(1, h // 2)
            small = rng.random((lh, lw))
            big = np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR), dtype=float) / 255.0
            arr *= (1 + (big - 0.5) * 0.16)[..., None]
        arr *= (1 + np.linspace(hi, lo, h))[:, None, None]
        arr += rng.normal(0, amp, (h, w, 1))
        # occasional grain speckles
        speck = rng.random((h, w)) < 0.07
        arr[speck] *= 0.88
        return to_img(arr)
    return P(fn, key=key)


def denim(c, amp=4.0, key="denim"):
    c = _c(c)

    def fn(w, h, rng):
        arr = np.empty((h, w, 3), dtype=float)
        arr[:] = c
        yy, xx = np.mgrid[0:h, 0:w]
        arr *= 1 + 0.045 * np.where((xx + yy) % 3 == 0, 1.0, -0.4)[..., None]
        # vertical fading
        col = 1 + np.array([rng.normal(0, 0.035) for _ in range(w)])[None, :, None]
        arr *= col
        arr += rng.normal(0, amp, (h, w, 1))
        return to_img(arr)
    return P(fn, key=key)


def hair(base, light=None, dark=None, flow="v", amp=3.0, key="hair"):
    base = _c(base)
    light = _c(light) if light is not None else np.clip(base * 1.34 + 14, 0, 255)
    dark = _c(dark) if dark is not None else base * 0.66

    def fn(w, h, rng):
        arr = np.empty((h, w, 3), dtype=float)
        arr[:] = base
        if flow == "v":
            for x in range(w):
                col = base * (1 + rng.uniform(-0.10, 0.10))
                arr[:, x] = col
                # streaks
                for _ in range(max(1, h // 2)):
                    y0 = rng.randrange(h)
                    ln = rng.randint(1, max(2, h // 2))
                    t = rng.choice([0.0, 0.35, 0.7, 1.0, 1.0])
                    col_t = base * (1 - t) + light * t if rng.random() < 0.62 else base * (1 - t * 0.8) + dark * t * 0.8
                    arr[y0:y0 + ln, x] = arr[y0:y0 + ln, x] * 0.35 + col_t * 0.65
        elif flow == "h":
            for y in range(h):
                arr[y] = base * (1 + rng.uniform(-0.10, 0.10))
                for _ in range(max(1, w // 2)):
                    x0 = rng.randrange(w)
                    ln = rng.randint(1, max(2, w // 2))
                    t = rng.choice([0.0, 0.4, 0.75, 1.0])
                    col_t = base * (1 - t) + light * t if rng.random() < 0.6 else base * (1 - t) + dark * t
                    arr[y, x0:x0 + ln] = arr[y, x0:x0 + ln] * 0.35 + col_t * 0.65
        else:  # diagonal quiff
            for y in range(h):
                arr[y] = base * (1 + rng.uniform(-0.08, 0.08))
            for _ in range(max(2, (w * h) // 5)):
                x0, y0 = rng.randrange(w), rng.randrange(h)
                ln = rng.randint(1, max(2, w // 2))
                t = rng.choice([0.5, 0.8, 1.0]) if rng.random() < 0.65 else rng.choice([0.4, 0.7])
                col_t = base * (1 - t) + (light if rng.random() < 0.65 else dark) * t
                for k in range(ln):
                    x, y = (x0 + k) % w, (y0 + k // 2) % h
                    arr[y, x] = arr[y, x] * 0.3 + col_t * 0.7
        # rounded top light / bottom dark
        arr *= (1 + np.linspace(0.06, -0.08, h))[:, None, None]
        arr += rng.normal(0, amp, (h, w, 1))
        return to_img(arr)
    return P(fn, key=key)


def plain_hair(base, amp=3.5):
    return cloth(base, amp=amp, top=0.08, bottom=-0.08, weave=0.025, key="plainhair")


def metal(c, key="metal"):
    c = _c(c)

    def fn(w, h, rng):
        arr = np.empty((h, w, 3), dtype=float)
        arr[:] = c
        arr *= (1 + np.linspace(0.14, -0.16, h))[:, None, None]
        arr += rng.normal(0, 3.0, (h, w, 1))
        return to_img(arr)
    return P(fn, key=key)


def skin(c, amp=2.0, key="skin"):
    return gradient(shade(c, 1.04), shade(c, 0.93), amp=amp, key=key)


def stripes(c1, c2, period=2, horizontal=False, amp=2.0, key="stripes"):
    c1, c2 = _c(c1), _c(c2)

    def fn(w, h, rng):
        arr = np.empty((h, w, 3), dtype=float)
        for y in range(h):
            for x in range(w):
                idx = (y if horizontal else x) // max(1, period)
                arr[y, x] = c1 if idx % 2 == 0 else c2
        arr += rng.normal(0, amp, (h, w, 1))
        return to_img(arr)
    return P(fn, key=key)


def plaid(c1, c2, c3=None, cell=3, amp=2.5, key="plaid"):
    c1, c2 = _c(c1), _c(c2)
    c3 = _c(c3) if c3 is not None else np.clip(c1 * 1.35 + 30, 0, 255)
    base = c1.copy()

    def fn(w, h, rng):
        arr = np.empty((h, w, 3), dtype=float)
        arr[:] = base
        for y in range(h):
            for x in range(w):
                bx, by = (x // max(1, cell)) % 2, (y // max(1, cell)) % 2
                if bx and by:
                    col = mix(c1, c2, 0.85)
                elif bx or by:
                    col = mix(c1, c2, 0.42)
                else:
                    col = base
                # thin accent lines
                if (x % max(2, cell * 2)) == 0 or (y % max(2, cell * 2)) == 0:
                    col = mix(col, c3, 0.45)
                arr[y, x] = col
        arr *= (1 + np.linspace(0.04, -0.05, h))[:, None, None]
        arr += rng.normal(0, amp, (h, w, 1))
        return to_img(arr)
    return P(fn, key=key)


def noise_fill(c, amp=3.0, key="noise"):
    return cloth(c, amp=amp, top=0.0, bottom=0.0, key=key)


# ----------------------------------------------------------------------- faces
SKIN = {
    "pale": "#e9c8b2", "fair": "#e2b596", "light": "#d9a883", "tan": "#c9946c",
    "olive": "#c39a72", "medium": "#a9754f", "brown": "#8a5a3c", "dark": "#6b452e",
    "deeper": "#553524", "ghost": "#c9d2d6", "ghost_pale": "#d7dfe2", "ghoul": "#95a48c",
}


def paint_face(spec):
    """Paint an 8x8-px face at 16x16 texels as seen from the front (viewer left = x 0)."""
    skin_c = _c(spec.get("skin", "#d9a883"))
    skin_top = _c(spec.get("skin_hi", np.clip(skin_c * 1.05 + 4, 0, 255)))
    skin_bot = _c(spec.get("skin_shadow", skin_c * 0.9))
    brow_c = _c(spec.get("brow", "#3a2a1e"))
    iris_c = _c(spec.get("iris", "#5a4630"))
    iris_hi = _c(spec.get("iris_hi", np.clip(iris_c * 1.45 + 18, 0, 255)))
    lip_c = _c(spec.get("lips", skin_c * 0.78 + np.array([24, 0, 2])))
    lash_c = _c(spec.get("lash", "#231a16"))
    stubble = spec.get("stubble", 0.0)
    stubble_c = _c(spec.get("stubble_c", "#3b3029"))

    def fn(w, h, rng):
        arr = np.empty((h, w, 3), dtype=float)
        for y in range(h):
            t = y / max(1, h - 1)
            arr[y, :] = skin_top * (1 - t) + skin_bot * t
        arr += rng.normal(0, 1.6, (h, w, 1))

        def px(x, y, col, mixv=1.0):
            if 0 <= x < w and 0 <= y < h:
                arr[y, x] = arr[y, x] * (1 - mixv) + _c(col) * mixv

        def rect(x0, y0, x1, y1, col, mixv=1.0):
            for yy in range(y0, y1 + 1):
                for xx in range(x0, x1 + 1):
                    px(xx, yy, col, mixv)

        k = w / 16.0  # allow other sizes by scaling coords
        def X(v):
            return int(round(v * k))
        def Y(v):
            return int(round(v * h / 16.0))

        # side shadow and temples
        for yy in range(Y(4), h):
            px(0, yy, shade(skin_c, 0.80), 0.65)
            px(w - 1, yy, shade(skin_c, 0.80), 0.65)
        # forehead light
        rect(X(4), Y(2), X(11), Y(3), shade(skin_c, 1.08), 0.35)
        # cheeks
        if spec.get("blush", 0) > 0:
            b = spec["blush"]
            rect(X(1), Y(9), X(3), Y(10), spec.get("blush_c", "#d98a7a"), b)
            rect(X(12), Y(9), X(14), Y(10), spec.get("blush_c", "#d98a7a"), b)
        # cheekbone contour
        if spec.get("hollow", 0) > 0:
            hc = spec["hollow"]
            for yy in range(Y(10), Y(13)):
                px(X(2), yy, shade(skin_c, 0.78), hc)
                px(X(13), yy, shade(skin_c, 0.78), hc)
            for yy in range(Y(8), Y(11)):
                px(X(1), yy, shade(skin_c, 0.85), hc * 0.7)
                px(X(14), yy, shade(skin_c, 0.85), hc * 0.7)

        # stubble / beard shadow
        if stubble > 0:
            for yy in range(Y(10), h):
                for xx in range(w):
                    edge = min(xx, w - 1 - xx) / max(1, w / 2)
                    v = stubble * (0.55 + 0.45 * (yy - Y(10)) / max(1, h - Y(10)))
                    if yy < Y(11) and xx > X(4) and xx < X(11):
                        v *= 0.35
                    px(xx, yy, stubble_c, min(0.8, v * (0.65 + 0.35 * (1 - edge))))

        # eyebrows
        bt = max(1, Y(spec.get("brow_thick", 1)))
        by = Y(spec.get("brow_row", 5))
        slant = spec.get("brow_slant", 0)  # + raises inner end (stern), - raises outer (worried/soft)
        for side in (0, 1):
            for i in range(4):
                xx = X(2 + i) if side == 0 else X(10 + i)
                dy = 0
                if slant > 0:
                    dy = (1 if (i == 3 if side == 0 else i == 0) else 0)
                elif slant < 0:
                    dy = (1 if (i == 0 if side == 0 else i == 3) else 0)
                for t in range(bt):
                    px(xx, by + dy + t, brow_c, 0.92)
            # brow tail taper
            tx = X(1) if side == 0 else X(14)
            px(tx, by + (1 if slant <= 0 else 0), brow_c, 0.7)

        # eyes: 4 wide, 2 tall
        ey = Y(spec.get("eye_row", 6))
        eh = spec.get("eye_h", 2)
        lash_t = _c(spec.get("lash", "#231a16"))
        sclera = _c(spec.get("sclera", "#e8e2da"))
        for side in (0, 1):
            xs = [X(2), X(3), X(4), X(5)] if side == 0 else [X(10), X(11), X(12), X(13)]
            # top lash line
            for i, xx in enumerate(xs):
                px(xx, ey, lash_t, 0.86 if i in (1, 2) else 0.95)
            # sclera row
            for i, xx in enumerate(xs):
                if i in (0, 3):
                    px(xx, ey + 1, sclera * 0.86, 0.95)
                else:
                    px(xx, ey + 1, iris_hi if i == (1 if side == 0 else 2) else iris_c, 1.0)
            # bottom row (for 2+ tall eyes)
            if eh >= 2:
                for i, xx in enumerate(xs):
                    if i in (0, 3):
                        px(xx, ey + 2, sclera * 0.76, 0.9)
                    elif i == (1 if side == 0 else 2):
                        px(xx, ey + 2, iris_hi * 0.9, 1.0)
                    else:
                        px(xx, ey + 2, iris_c * 0.72, 1.0)
            # pupil / dark core + catchlight
            px(xs[1 if side == 0 else 2], ey + 1, lash_t, 0.62)
            if spec.get("catchlight", True) and h >= 16:
                px(xs[1 if side == 0 else 2], ey + 1, (250, 248, 240), 0.55)
            if spec.get("lashes", 0) > 0:
                px(xs[0] - 1 if side == 0 else xs[3] + 1, ey, lash_t, spec["lashes"])
                px(xs[0] if side == 0 else xs[3], ey + 3, lash_t, spec["lashes"] * 0.6)
            # lower lid soft shadow
            for xx in xs:
                px(xx, ey + 3, shade(skin_c, 0.82), 0.35)

        # nose shading (geometry nose sits in front; keep shadow under it)
        ny = Y(spec.get("nose_row", 10))
        rect(X(7), ny, X(8), ny, shade(skin_c, 0.74), 0.75)
        rect(X(6), ny - 1, X(6), ny, shade(skin_c, 0.84), 0.55)
        px(X(9), ny - 1, shade(skin_c, 0.84), 0.55)
        rect(X(7), Y(8), X(7), ny - 2, shade(skin_c, 0.86), 0.45)
        # nasolabial folds for mature faces
        if spec.get("age", 0) >= 2:
            for i in range(3):
                px(X(5) - (1 if i == 1 else 0), Y(10) + i, shade(skin_c, 0.78), 0.42)
                px(X(10) + (1 if i == 1 else 0), Y(10) + i, shade(skin_c, 0.78), 0.42)
        # forehead lines
        if spec.get("age", 0) >= 2:
            for row in (Y(3), Y(4)):
                for xx in range(X(4), X(12), 2):
                    px(xx, row, shade(skin_c, 0.80), 0.30)
        if spec.get("age", 0) >= 3:
            for row in (Y(2), Y(3), Y(4)):
                for xx in range(X(3), X(13), 2):
                    px(xx, row, shade(skin_c, 0.78), 0.28)

        # mouth
        my = Y(spec.get("mouth_row", 12))
        smile = spec.get("smile", 0.0)  # + up at corners (smile), - down (frown)
        mw = spec.get("mouth_w", 3)     # half-width in 16-grid steps around center 8
        lip_upper = lip_c * 0.82
        lip_lower = _c(spec.get("lip_hi", np.clip(lip_c * 1.18 + 6, 0, 255)))
        for xx in range(X(8 - mw), X(8 + mw)):
            px(xx, my, lip_upper, 0.95)
        for xx in range(X(8 - mw + 1), X(8 + mw - 1)):
            px(xx, my + 1, lip_lower, 0.92)
        # centre line
        for xx in range(X(8 - mw), X(8 + mw)):
            px(xx, my, shade(lip_c, 0.62), 0.5)
        # corners
        cx0, cx1 = X(8 - mw) - 1, X(8 + mw)
        if smile > 0:
            px(cx0, my - 1, shade(lip_c, 0.75), 0.8)
            px(cx1, my - 1, shade(lip_c, 0.75), 0.8)
            px(cx0, my, shade(lip_c, 0.7), 0.55)
            px(cx1, my, shade(lip_c, 0.7), 0.55)
        elif smile < 0:
            px(cx0, my + 1, shade(lip_c, 0.7), 0.75)
            px(cx1, my + 1, shade(lip_c, 0.7), 0.75)
        else:
            px(cx0, my, shade(lip_c, 0.6), 0.6)
            px(cx1, my, shade(lip_c, 0.6), 0.6)
        if spec.get("teeth", False):
            for xx in range(X(8 - mw + 1), X(8 + mw - 1)):
                px(xx, my, (232, 226, 214), 0.85)

        # chin shading + optional cleft/dimple
        rect(X(6), Y(14), X(9), Y(14), shade(skin_c, 0.88), 0.45)
        px(X(7), Y(15), shade(skin_c, 0.80), 0.5)
        px(X(8), Y(15), shade(skin_c, 0.80), 0.5)
        if spec.get("cleft", False):
            px(X(7), Y(14), shade(skin_c, 0.72), 0.6)
            px(X(8), Y(14), shade(skin_c, 0.72), 0.6)
        # jaw edges
        for yy in range(Y(11), h):
            px(0, yy, shade(skin_c, 0.74), 0.55)
            px(w - 1, yy, shade(skin_c, 0.74), 0.55)

        # forehead/eyebrow scar etc.
        for (sx, sy, col, a) in spec.get("marks", []):
            px(X(sx), Y(sy), col, a)
        return to_img(arr)
    return P(fn, scale=spec.get("scale", 2.0), key="face")


def paint_head_side(spec, side="east"):
    """Side of head (east/west): ear + hair fade at the back; painted at 8x8*scale."""
    skin_c = _c(spec.get("skin", "#d9a883"))
    hair_c = _c(spec.get("hair_front", "#4a3626"))
    scale = spec.get("scale", 2.0)
    ear_side = spec.get("ear_side", 0.0)  # 0 = both ears; +1 ear on east, -1 on west
    ear_y = spec.get("ear_row", 6.4)

    def fn(w, h, rng):
        arr = np.empty((h, w, 3), dtype=float)
        k = h / 16.0
        for y in range(h):
            t = y / max(1, h - 1)
            arr[y, :] = skin_c * (1.05 - 0.14 * t)
        arr += rng.normal(0, 1.8, (h, w, 1))
        # sideburn / hair fade at the top & back
        # For east face: image x=0 is south/back, x=w-1 is north/front.
        # For west face: image x=0 is north/front, x=w-1 is south/back.
        back0, back1 = (0, int(w * 0.42)) if side == "east" else (int(w * 0.58), w)
        for y in range(h):
            for x in range(w):
                # hair covers top rows, wrapping down at the back
                hair_v = 0.0
                if y <= Y(2.2, h):
                    hair_v = 1.0
                elif y <= Y(5.0, h) and (back0 <= x < back1):
                    hair_v = 0.95
                elif y <= Y(6.4, h) and (back0 <= x < back1):
                    hair_v = 0.55
                # sideburn in front
                front_x = (w - int(w * 0.28), w) if side == "east" else (0, int(w * 0.28))
                if Y(2.0, h) < y <= Y(5.2, h) and front_x[0] <= x < front_x[1]:
                    hair_v = max(hair_v, 0.9 - 0.22 * (y - Y(2.0, h)))
                if hair_v > 0:
                    arr[y, x] = arr[y, x] * (1 - hair_v) + (hair_c * rng.uniform(0.86, 1.16)) * hair_v
        # ear
        ex0, ex1 = int(w * 0.36), int(w * 0.64)
        ey0, ey1 = Y(ear_y, h), Y(ear_y + 2.4, h)
        for y in range(ey0, ey1 + 1):
            for x in range(ex0, ex1 + 1):
                ear_col = skin_c * (1.04 if (y < ey1) else 0.86)
                arr[y, x] = ear_col
        # inner ear
        if ex1 - ex0 >= 2:
            for y in range(ey0 + 1, ey1):
                arr[y, ex0 + 1] = skin_c * 0.74
        arr *= (1 + np.linspace(0.03, -0.06, h))[:, None, None]
        return to_img(arr)
    return P(fn, scale=scale, key=f"headside_{side}")


def Y(v, h):
    return int(round(v * h / 16.0))
