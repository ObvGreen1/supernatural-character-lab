"""Normalized-coordinate clothing detail drawing on top of a base fabric painter.

All coordinates are in a 16 x 16 "front panel" space (x: 0 = viewer left / character right,
16 = viewer right / character left, y: 0 = top, 16 = bottom), scaled onto any texel size.
"""
from __future__ import annotations

import math

import numpy as np

from art import P, _c, cloth, gradient, shade, to_img


def make(base, draw=None, key="panel", scale=2.0):
    """Compose a base Paint (or colour) with a normalized-coordinate draw callback."""
    def fn(w, h, rng):
        if hasattr(base, "fn"):
            arr = base.fn(w, h, rng).astype(float)[..., :3]
        else:
            arr = np.empty((h, w, 3), dtype=float)
            arr[:] = _c(base)
            arr += rng.normal(0, 2.5, (h, w, 1))
        if draw is not None:
            arr = draw(arr, w, h, rng)
        return to_img(arr)
    return P(fn, scale=scale, key=key)


# ------------------------------------------------------------------ primitives
def _span(v0, v1, n):
    a = int(math.floor(v0 / 16.0 * n + 1e-6))
    b = int(math.ceil(v1 / 16.0 * n - 1e-6)) - 1
    a = max(0, min(n - 1, a))
    b = max(0, min(n - 1, b))
    if b < a:
        b = a
    return a, b


def fill(arr, x0, y0, x1, y1, col, a=1.0, rng=None, noise=0.0):
    h, w = arr.shape[:2]
    ix0, ix1 = _span(x0, x1, w)
    iy0, iy1 = _span(y0, y1, h)
    c = _c(col)
    region = arr[iy0:iy1 + 1, ix0:ix1 + 1]
    if a >= 1.0:
        region[:] = c
    else:
        region[:] = region * (1 - a) + c * a
    if noise > 0 and rng is not None:
        region += rng.normal(0, noise, region.shape[:2] + (1,))
    return arr


def px(arr, x, y, col, a=1.0):
    h, w = arr.shape[:2]
    ix = int(x / 16.0 * w)
    iy = int(y / 16.0 * h)
    if 0 <= ix < w and 0 <= iy < h:
        c = _c(col)
        arr[iy, ix] = arr[iy, ix] * (1 - a) + c * a
    return arr


def nline(arr, x0, y0, x1, y1, col, a=1.0, thick=0.45):
    """Line in normalized space. thick is half-width in normalized units."""
    h, w = arr.shape[:2]
    dist = max(abs(x1 - x0), abs(y1 - y0))
    steps = max(2, int(dist * max(w, h) / 16.0 * 1.6))
    for k in range(steps + 1):
        t = k / steps
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        fill(arr, x - thick, y - thick, x + thick, y + thick, col, a)
    return arr


def circle(arr, cx, cy, r, col, a=1.0):
    h, w = arr.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    nxc = (xs + 0.5) / w * 16.0
    nyc = (ys + 0.5) / h * 16.0
    mask = (nxc - cx) ** 2 + (nyc - cy) ** 2 <= r * r
    c = _c(col)
    arr[mask] = arr[mask] * (1 - a) + c * a
    return arr


def poly(arr, pts, col, a=1.0, noise=0.0, rng=None):
    h, w = arr.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    x = (xs + 0.5) / w * 16.0
    y = (ys + 0.5) / h * 16.0
    inside = np.zeros((h, w), dtype=bool)
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        cond = ((y0 > y) != (y1 > y))
        with np.errstate(divide="ignore", invalid="ignore"):
            xint = (x1 - x0) * (y - y0) / (y1 - y0 + 1e-12) + x0
        inside ^= cond & (x < xint)
    c = _c(col)
    arr[inside] = arr[inside] * (1 - a) + c * a
    if noise > 0 and rng is not None:
        arr[inside] += rng.normal(0, noise, (int(inside.sum()), 1))
    return arr


def star(arr, cx, cy, r_out, r_in, col, a=1.0, points=5, rot=-math.pi / 2):
    pts = []
    for i in range(points * 2):
        ang = rot + i * math.pi / points
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    return poly(arr, pts, col, a)


def hline(arr, y, col, a=0.5, x0=0.0, x1=16.0, thick=0.3):
    return fill(arr, x0, y - thick, x1, y + thick, col, a)


def vline(arr, x, col, a=0.5, y0=0.0, y1=16.0, thick=0.3):
    return fill(arr, x - thick, y0, x + thick, y1, col, a)


def noise_region(arr, x0, y0, x1, y1, col, amp, rng, grad=0.0):
    """Overwrite a region with a noisy colour, optionally darker toward the bottom."""
    h, w = arr.shape[:2]
    ix0, ix1 = _span(x0, x1, w)
    iy0, iy1 = _span(y0, y1, h)
    c = _c(col)
    n = iy1 - iy0 + 1
    t = np.linspace(0, 1, n)[:, None, None]
    reg = np.broadcast_to(c[None, None, :], (n, ix1 - ix0 + 1, 3)).astype(float).copy()
    reg *= (1 + grad * (0.5 - t))
    reg += rng.normal(0, amp, (n, ix1 - ix0 + 1, 1))
    arr[iy0:iy1 + 1, ix0:ix1 + 1] = reg
    return arr


def fabric_col(c, amp=4.0):
    """A small helper for flat fills with fabric noise when a full cloth Paint is overkill."""
    def fn(w, h, rng):
        arr = np.empty((h, w, 3), dtype=float)
        arr[:] = _c(c)
        arr += rng.normal(0, amp, (h, w, 1))
        arr *= (1 + np.linspace(0.04, -0.05, h))[:, None, None]
        return to_img(arr)
    return P(fn, key="fabric")


def compose(*fns):
    def draw(arr, w, h, rng):
        for fn in fns:
            if fn is not None:
                arr = fn(arr, w, h, rng)
        return arr
    return draw


def folds(n=3, strength=0.16, seed=0):
    """Vertical cloth folds (dark + light pairs), irregular across the panel."""
    def draw(arr, w, h, rng):
        r2 = np.random.default_rng(seed + w * 131 + h * 17)
        xs = r2.uniform(0.08, 0.92, n)
        for fx in xs:
            x0 = fx * 16.0
            wd = r2.uniform(0.5, 1.1)
            # dark valley fold + adjacent light ridge (blended, never overwriting the fabric)
            fill(arr, x0 - wd / 2, 0.6, x0 + wd / 2, 15.8, (0.0, 0.0, 0.0), strength * 0.55)
            fill(arr, x0 - wd * 1.7, 0.5, x0 - wd * 0.6, 15.6, (255, 255, 255), strength * 0.16)
            fill(arr, x0 - wd * 0.6, 0.5, x0 - wd * 0.1, 15.6, (0.0, 0.0, 0.0), strength * 0.22)
        return arr
    return draw


def draw_tee(inner="#7d7d7d", neck="crew", draw_logo=None, pocket=False, hem=True, undershirt=None, key="tee"):
    """T-shirt front: crew/v-neck, folds, optional localized logo callback."""
    def draw(arr, w, h, rng):
        skin = undershirt or "#c9946c"
        if neck == "crew":
            poly(arr, [(5.0, 0.0), (11.0, 0.0), (9.6, 1.6), (8.0, 2.0), (6.4, 1.6)], "#000000", 0.25)
            poly(arr, [(5.2, 0.0), (10.8, 0.0), (9.4, 1.25), (8.0, 1.6), (6.6, 1.25)], skin, 0.92)
            nline(arr, 5.3, 0.1, 6.6, 1.3, "#000000", 0.30, 0.35)
            nline(arr, 10.7, 0.1, 9.4, 1.3, "#000000", 0.30, 0.35)
        elif neck == "v":
            poly(arr, [(5.4, 0.0), (10.6, 0.0), (8.0, 4.0)], skin, 0.95)
            nline(arr, 5.4, 0.1, 8.0, 4.0, "#000000", 0.35, 0.3)
            nline(arr, 10.6, 0.1, 8.0, 4.0, "#000000", 0.35, 0.3)
        elif neck == "scoop":
            poly(arr, [(4.6, 0.0), (11.4, 0.0), (10.1, 2.1), (8.0, 2.8), (5.9, 2.1)], skin, 0.95)
            nline(arr, 5.0, 0.1, 6.0, 2.0, "#000000", 0.3, 0.3)
            nline(arr, 11.0, 0.1, 10.0, 2.0, "#000000", 0.3, 0.3)
        folds(2, 0.12)(arr, w, h, rng)
        if pocket:
            fill(arr, 2.0, 4.3, 5.2, 4.7, "#000000", 0.35)
            fill(arr, 2.0, 4.5, 5.2, 7.6, "#000000", 0.10)
            fill(arr, 5.0, 4.5, 5.2, 7.6, "#000000", 0.25)
        if draw_logo is not None:
            arr = draw_logo(arr, w, h, rng)
        if hem:
            hline(arr, 15.1, "#000000", 0.35, thick=0.35)
            hline(arr, 14.6, "#ffffff", 0.12, thick=0.25)
        return arr
    return draw


def logo_smurfs(arr, w, h, rng):
    # white cloud + three small blue cap-wearing figures
    for (cx, cy, r) in ((7.2, 6.4, 0.8), (8.4, 6.2, 0.9), (9.6, 6.5, 0.7), (8.3, 7.0, 0.8)):
        circle(arr, cx, cy, r, "#f2f3f0", 0.95)
    for i, cx in enumerate((6.3, 8.0, 9.7)):
        circle(arr, cx, 8.0 + (0.2 if i == 1 else 0), 0.55, "#2f62b8", 0.95)
        fill(arr, cx - 0.55, 7.2 + (0.2 if i == 1 else 0) - 0.35, cx + 0.55, 7.2 + (0.2 if i == 1 else 0) + 0.25, "#f6d98a", 0.95)
        fill(arr, cx - 0.5, 8.45, cx + 0.5, 9.25, "#f1ece2", 0.95)
    fill(arr, 6.0, 9.5, 10.3, 9.9, "#1e3f7a", 0.8)
    return arr


def logo_star(arr, w, h, rng):
    star(arr, 8.0, 7.6, 2.2, 0.95, "#d7b46a", 0.95)
    star(arr, 8.0, 7.6, 1.2, 0.5, "#7a1f1f", 0.85)
    return arr


def logo_bands(arr, w, h, rng):
    for i, c in enumerate(("#8b3a2e", "#d4c9a8", "#31465f")):
        fill(arr, 3.2, 5.6 + i * 1.1, 12.8, 6.35 + i * 1.1, c, 0.85, rng, 4)
    return arr


def logo_pentagram(arr, w, h, rng):
    pts = [(8 + math.cos(-math.pi / 2 + i * 2 * math.pi / 5) * 2.2,
            7.4 + math.sin(-math.pi / 2 + i * 2 * math.pi / 5) * 2.2) for i in range(5)]
    for i in (0, 2, 4, 1, 3, 0):
        nline(arr, pts[i][0], pts[i][1], pts[(i + 1) % 5][0], pts[(i + 1) % 5][1], "#2b1f2e", 0.9, 0.25)
    circle(arr, 8.0, 7.4, 2.5, "#2b1f2e", 0.0)
    return arr


def jacket_draw(inner="#6c6c6c", style="open", panel=5.2, lapel=True, pockets="zip", zipper=True,
                buttons=0, button_color="#2a2018", v_depth=3.2, trim=None, yoke=True, hem=True,
                draw_inner=None, draw_extra=None, collar_line=True, stitch="#000000", inner_amp=3.5):
    """Front of a jacket/coat/cardigan.

    style: 'open' (two front panels with a visible inner strip), 'zip' (closed with centre zip and
    V neckline), 'button' (closed buttoned front with optional V), 'cardigan' (same as button, softer).
    """
    trim = trim or button_color

    def draw(arr, w, h, rng):
        if style == "open":
            xl, xr = panel, 16.0 - panel
            noise_region(arr, xl, 0.0, xr, 16.0, inner, inner_amp, rng, grad=0.10)
            if draw_inner is not None:
                # draw inner details (tee folds etc.) on a copy and clip to the strip
                inner_arr = np.empty_like(arr)
                inner_arr[:] = _c(inner) * 0.82
                inner_arr = draw_inner(inner_arr, w, h, rng)
                ix0 = max(0, int(math.floor(xl / 16.0 * w)))
                ix1 = min(w, int(math.ceil(xr / 16.0 * w)))
                arr[:, ix0:ix1] = inner_arr[:, ix0:ix1]
            # inner edges and shadows along the opening
            fill(arr, xl - 0.1, 0.0, xl + 0.55, 16.0, "#000000", 0.40)
            fill(arr, xr - 0.55, 0.0, xr + 0.1, 16.0, "#000000", 0.40)
            fill(arr, xl + 0.55, 0.0, xl + 1.1, 16.0, "#ffffff", 0.05)
            if zipper:
                for y in np.arange(0.5, 15.7, 1.05):
                    fill(arr, xl - 0.7, y, xl - 0.3, y + 0.42, trim, 0.88)
                    fill(arr, xr + 0.3, y, xr + 0.7, y + 0.42, trim, 0.88)
            if lapel:
                # folded-back lapels widening from the neck, with seam and highlight
                for side in (0, 1):
                    sgn = -1 if side == 0 else 1
                    edge = xl if side == 0 else xr
                    ex = edge + sgn * 0.45
                    out = edge + sgn * 2.25
                    nline(arr, ex, 0.15, out, 3.6, "#000000", 0.5, 0.32)
                    nline(arr, out, 3.6, out, 6.7, "#000000", 0.5, 0.32)
                    nline(arr, ex, 0.2, out, 3.7, "#ffffff", 0.14, 0.24)
                    nline(arr, ex + sgn * 0.55, 0.3, out - sgn * 0.4, 3.6, trim, 0.25, 0.2)
                    nline(arr, edge + sgn * 0.5, 6.9, edge + sgn * 0.5, 9.0, "#000000", 0.35, 0.24)
            # pockets
            if pockets == "zip":
                for (xa, xb) in ((1.2, max(2.0, panel - 1.2)), (min(14.8, 16.0 - panel + 1.2), 14.8)):
                    nline(arr, xa, 9.9, xb, 9.55, "#000000", 0.6, 0.4)
                    nline(arr, xa, 10.4, xb, 10.05, trim, 0.85, 0.22)
                    fill(arr, xb - 0.45, 9.45, xb - 0.05, 10.3, trim, 0.9)
            elif pockets == "patch":
                for (xa, xb) in ((1.1, max(2.0, panel - 1.0)), (min(14.9, 16.0 - panel + 1.0), 14.9)):
                    fill(arr, xa, 8.7, xb, 11.5, "#000000", 0.09)
                    fill(arr, xa, 8.7, xb, 9.15, "#000000", 0.18)
                    nline(arr, xa, 11.5, xb, 11.5, "#000000", 0.5, 0.25)
                    nline(arr, xa, 8.7, xa, 11.5, "#000000", 0.4, 0.22)
                    nline(arr, xb, 8.7, xb, 11.5, "#000000", 0.4, 0.22)
                    fill(arr, xa + (xb - xa) / 2 - 0.25, 9.3, xa + (xb - xa) / 2 + 0.25, 9.8, trim, 0.8)
            elif pockets == "slash":
                for (xa, xb) in ((1.2, max(2.4, panel - 1.0)), (min(14.8, 16.0 - panel + 1.0), 14.8)):
                    nline(arr, xa, 11.2, xb, 9.4, "#000000", 0.5, 0.32)
                    nline(arr, xa, 11.5, xb, 9.7, trim, 0.3, 0.16)
            # waist seam / hem band
            if yoke:
                hline(arr, 4.7, "#000000", 0.30, 0.0, max(0.0, xl - 2.25), thick=0.22)
                hline(arr, 4.7, "#000000", 0.30, min(16.0, xr + 2.25), 16.0, thick=0.22)
                hline(arr, 4.95, "#ffffff", 0.07, 0.0, max(0.0, xl - 2.25), thick=0.16)
            if hem:
                fill(arr, 0.0, 15.05, xl, 16.0, "#000000", 0.30)
                fill(arr, xr, 15.05, 16.0, 16.0, "#000000", 0.30)
                hline(arr, 14.95, "#ffffff", 0.08, 0.0, xl, thick=0.14)
                hline(arr, 14.95, "#ffffff", 0.08, xr, 16.0, thick=0.14)
        else:
            # zip / button / cardigan: closed front with a V or crew opening
            vw = panel * 0.46 if style == "zip" else panel * 0.40
            if v_depth > 0:
                poly(arr, [(8.0 - vw, 0.0), (8.0 + vw, 0.0), (8.0, v_depth)], "#000000", 0.3)
                poly(arr, [(8.0 - vw + 0.45, 0.0), (8.0 + vw - 0.45, 0.0), (8.0, v_depth - 0.7)], inner, 0.97)
                if draw_inner is not None:
                    pass
                nline(arr, 8.0 - vw, 0.1, 8.0, v_depth, trim, 0.5, 0.25)
                nline(arr, 8.0 + vw, 0.1, 8.0, v_depth, trim, 0.5, 0.25)
                # lapel fold wedges
                nline(arr, 8.0 - vw - 1.0, 0.2, 7.35, v_depth + 1.2, "#000000", 0.4, 0.26)
                nline(arr, 8.0 + vw + 1.0, 0.2, 8.65, v_depth + 1.2, "#000000", 0.4, 0.26)
                fill(arr, 4.2, v_depth + 0.2, 11.8, v_depth + 0.55, "#000000", 0.22)
            if style == "zip":
                fill(arr, 7.65, max(0.0, v_depth - 0.1), 8.35, 16.0, "#000000", 0.28)
                for y in np.arange(v_depth + 0.6, 15.7, 0.85):
                    fill(arr, 7.78, y, 8.22, y + 0.4, trim, 0.9)
                fill(arr, 7.82, v_depth - 0.15, 8.18, v_depth + 0.75, "#c8c8c8", 0.9)
            else:
                fill(arr, 7.25, max(0.0, v_depth - 0.2), 8.75, 16.0, "#000000", 0.13)
                nline(arr, 8.75, v_depth, 8.75, 15.8, "#000000", 0.42, 0.2)
                nline(arr, 7.3, v_depth, 7.3, 15.8, "#ffffff", 0.08, 0.18)
                ys = np.linspace(max(2.2, v_depth + 1.6), 14.2, buttons) if buttons else []
                for y in ys:
                    circle(arr, 8.0, y, 0.42, "#000000", 0.55)
                    circle(arr, 7.9, y, 0.28, button_color, 0.95)
                    px(arr, 7.75, y - 0.15, "#ffffff", 0.35)
            # pockets
            if pockets == "zip":
                for (xa, xb) in ((1.2, 4.3), (11.7, 14.8)):
                    nline(arr, xa, 9.7, xb, 9.4, "#000000", 0.55, 0.35)
                    nline(arr, xa, 10.05, xb, 9.75, trim, 0.85, 0.16)
            elif pockets == "slash":
                for (xa, xb) in ((1.2, 4.2), (11.8, 14.8)):
                    nline(arr, xa, 11.4, xb, 9.5, "#000000", 0.5, 0.30)
                    nline(arr, xa, 11.7, xb, 9.8, trim, 0.3, 0.15)
            elif pockets == "patch":
                for (xa, xb) in ((1.2, 4.8), (11.2, 14.8)):
                    fill(arr, xa, 8.8, xb, 11.6, "#000000", 0.16)
                    fill(arr, xa, 8.8, xb, 9.2, "#000000", 0.34)
                    nline(arr, xa, 11.6, xb, 11.6, "#000000", 0.45, 0.22)
            if yoke:
                hline(arr, 4.0, "#000000", 0.28, 0.0, 4.6, thick=0.22)
                hline(arr, 4.0, "#000000", 0.28, 11.4, 16.0, thick=0.22)
            if hem:
                fill(arr, 0.0, 15.0, 16.0, 16.0, "#000000", 0.26)
                hline(arr, 14.92, "#ffffff", 0.08, thick=0.15)
        if draw_extra is not None:
            arr = draw_extra(arr, w, h, rng)
        return arr
    return draw


def reflective_bands(y_positions=(3.8, 9.0, 13.8), hi="#e7d24a", lo="#b9bcc2"):
    """NFPA-style yellow/silver reflective bands for turnout gear."""
    def draw(arr, w, h, rng):
        for y in y_positions:
            fill(arr, 0.0, y - 0.75, 16.0, y + 0.75, lo, 0.92, rng, 7)
            fill(arr, 0.0, y - 0.36, 16.0, y + 0.36, hi, 0.95, rng, 5)
        return arr
    return draw


def back_draw(yoke=4.3, center_seam=True, hem=True, bands=None, folds_n=2, draw_extra=None, collar_band=None,
              vent=0.0):
    """Generic jacket / shirt back: yoke seam, centre seam, hem, optional reflective bands."""
    def draw(arr, w, h, rng):
        if folds_n:
            folds(folds_n, 0.12)(arr, w, h, rng)
        if yoke is not None:
            hline(arr, yoke, "#000000", 0.34, thick=0.24)
            hline(arr, yoke + 0.3, "#ffffff", 0.08, thick=0.16)
        if center_seam:
            vline(arr, 8.0, "#000000", 0.28, yoke, 15.8, thick=0.22)
        if collar_band is not None:
            fill(arr, 3.4, 0.0, 12.6, 1.3, collar_band, 0.85)
            hline(arr, 1.35, "#000000", 0.35, 3.4, 12.6, thick=0.2)
        if bands is not None:
            for y in bands:
                fill(arr, 0.0, y - 0.8, 16.0, y + 0.8, "#c2c5ca", 0.92, rng, 7)
                fill(arr, 0.0, y - 0.4, 16.0, y + 0.4, "#e5d148", 0.95, rng, 5)
        if vent > 0:
            fill(arr, 8.0 - 0.2, 16.0 - vent, 8.0 + 0.2, 16.0, "#000000", 0.65)
        if hem:
            fill(arr, 0.0, 15.1, 16.0, 16.0, "#000000", 0.26)
            hline(arr, 15.0, "#ffffff", 0.08, thick=0.16)
        if draw_extra is not None:
            arr = draw_extra(arr, w, h, rng)
        return arr
    return draw


def side_draw(yoke=4.4, hem=True, stripe=None, seam_x=8.0, draw_extra=None):
    """Narrow side panel (torso or sleeve): underarm seam, optional stripe, hem."""
    def draw(arr, w, h, rng):
        vline(arr, seam_x, "#000000", 0.28, 0.0, 16.0, thick=0.3)
        vline(arr, seam_x + 0.4, "#ffffff", 0.06, 0.0, 16.0, thick=0.18)
        if yoke is not None:
            hline(arr, yoke, "#000000", 0.25, thick=0.24)
        if stripe is not None:
            fill(arr, 0.0, 7.2, 16.0, 8.8, stripe, 0.9, rng, 4)
            hline(arr, 7.1, "#000000", 0.3, thick=0.16)
            hline(arr, 8.9, "#000000", 0.3, thick=0.16)
        if hem:
            fill(arr, 0.0, 15.0, 16.0, 16.0, "#000000", 0.25)
            hline(arr, 14.9, "#ffffff", 0.07, thick=0.14)
        if draw_extra is not None:
            arr = draw_extra(arr, w, h, rng)
        return arr
    return draw
