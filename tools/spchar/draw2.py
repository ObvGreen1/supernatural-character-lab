"""Advanced garment drawing: uniforms, coats, nightgowns, dresses, wetsuits and protective gear."""
from __future__ import annotations

import math

import numpy as np

from art import _c, shade
from draw import (circle, compose, fabric_col, fill, folds, hline, jacket_draw, make, nline, noise_region, poly,
                  px, reflective_bands, star, vline)


def collar_wings(arr, shirt_col, wing_col=None, inner="#e8e4dc"):
    """Dress-shirt collar: an open V with two folded collar points."""
    if wing_col is None:
        wing_col = shade(shirt_col, 0.86)
    poly(arr, [(6.0, 0.0), (10.0, 0.0), (8.0, 2.2)], "#000000", 0.35)
    poly(arr, [(6.25, 0.0), (9.75, 0.0), (8.0, 1.85)], inner, 0.95)
    poly(arr, [(4.6, 0.0), (6.25, 0.0), (8.0, 2.2), (6.75, 3.2), (4.4, 1.6)], wing_col, 0.97)
    poly(arr, [(11.4, 0.0), (9.75, 0.0), (8.0, 2.2), (9.25, 3.2), (11.6, 1.6)], wing_col, 0.97)
    for pts in (((4.6, 0.0), (4.4, 1.6), (6.75, 3.2), (8.0, 2.2)),
                ((11.4, 0.0), (11.6, 1.6), (9.25, 3.2), (8.0, 2.2))):
        nline(arr, *pts[0], *pts[1], "#000000", 0.4, 0.24)
        nline(arr, *pts[1], *pts[2], "#000000", 0.45, 0.26)
        nline(arr, *pts[2], *pts[3], "#000000", 0.35, 0.22)
    return arr


def uniform_shirt(shirt_col, badge=True, pockets=True, tie=None, tie_col="#1c2740", nameplate=True,
                  epaulets=True, star_badge=True, badge_col="#d9b45a", sleeve_patch=False, button_col="#c9c9c9"):
    """Button-front uniform / dress shirt with collar, pockets, badge, nameplate and optional tie."""
    def draw(arr, w, h, rng):
        folds(2, 0.10)(arr, w, h, rng)
        if epaulets:
            fill(arr, 0.0, 0.0, 2.7, 0.85, shade(shirt_col, 0.74), 0.85)
            fill(arr, 13.3, 0.0, 16.0, 0.85, shade(shirt_col, 0.74), 0.85)
            hline(arr, 0.9, "#000000", 0.35, 0.0, 2.7, thick=0.16)
            hline(arr, 0.9, "#000000", 0.35, 13.3, 16.0, thick=0.16)
        collar_wings(arr, shirt_col, inner="#f0ede6")
        if tie is not None:
            poly(arr, [(7.1, 1.7), (8.9, 1.7), (8.45, 3.1), (7.55, 3.1)], tie_col, 0.98, 3, rng)
            poly(arr, [(7.55, 3.1), (8.45, 3.1), (8.95, 11.8), (8.0, 13.1), (7.05, 11.8)], tie_col, 0.98, 4, rng)
            nline(arr, 7.7, 3.4, 7.35, 11.6, "#ffffff", 0.14, 0.2)
            nline(arr, 8.3, 3.4, 8.65, 11.6, "#000000", 0.28, 0.2)
        else:
            fill(arr, 7.4, 2.5, 8.6, 16.0, shade(shirt_col, 1.08), 0.55)
            nline(arr, 8.6, 2.8, 8.6, 15.9, "#000000", 0.38, 0.2)
            nline(arr, 7.4, 2.8, 7.4, 15.9, "#ffffff", 0.10, 0.18)
            for y in np.arange(3.6, 15.5, 2.35):
                circle(arr, 8.0, y, 0.38, "#000000", 0.45)
                circle(arr, 7.92, y, 0.21, button_col, 0.95)
        if pockets:
            for (xa, xb) in ((1.3, 5.1), (10.9, 14.7)):
                fill(arr, xa, 5.6, xb, 8.3, "#000000", 0.10)
                fill(arr, xa, 5.6, xb, 6.15, "#000000", 0.26)
                nline(arr, xa, 6.2, xb, 6.2, "#000000", 0.45, 0.22)
                nline(arr, xa, 8.3, xb, 8.3, "#000000", 0.38, 0.2)
                nline(arr, xa, 5.6, xa, 8.3, "#000000", 0.34, 0.2)
                nline(arr, xb, 5.6, xb, 8.3, "#000000", 0.34, 0.2)
                circle(arr, (xa + xb) / 2, 6.45, 0.30, "#000000", 0.4)
                circle(arr, (xa + xb) / 2 - 0.05, 6.4, 0.17, "#e0d8c0", 0.9)
        if badge:
            if star_badge:
                star(arr, 11.9, 4.15, 1.15, 0.48, shade(badge_col, 0.62), 0.95)
                star(arr, 11.85, 4.1, 0.95, 0.4, badge_col, 0.98)
                circle(arr, 11.85, 4.1, 0.22, shade(badge_col, 1.3), 0.9)
            else:
                fill(arr, 11.2, 3.3, 12.5, 5.0, shade(badge_col, 0.6), 0.95)
                fill(arr, 11.35, 3.5, 12.35, 4.8, badge_col, 0.95)
                star(arr, 11.85, 4.15, 0.55, 0.25, shade(badge_col, 0.7), 0.9)
        if nameplate:
            fill(arr, 2.9, 3.6, 5.3, 4.35, "#3a3a3a", 0.6)
            fill(arr, 3.0, 3.7, 5.2, 4.2, "#c8ccd0", 0.92, rng, 5)
            fill(arr, 3.5, 3.9, 4.7, 4.02, "#222222", 0.6)
        hline(arr, 15.15, "#000000", 0.25, thick=0.3)
        return arr
    return draw


def coat_skirt(style="button", inner="#5f5b54", button_col="#2b2118", buttons=3, hem_band=True,
               slit_back=0.0, bands=None, key="skirt"):
    """Lower part of a coat / long jacket, painted on the body-attached skirt panel."""
    def draw(arr, w, h, rng):
        folds(3, 0.14)(arr, w, h, rng)
        if style == "open":
            panel = 5.2
            xl, xr = panel, 16.0 - panel
            noise_region(arr, xl, 0.0, xr, 16.0, inner, 4.0, rng, grad=0.08)
            fill(arr, xl - 0.15, 0.0, xl + 0.5, 16.0, "#000000", 0.45)
            fill(arr, xr - 0.5, 0.0, xr + 0.15, 16.0, "#000000", 0.45)
            nline(arr, xl - 0.7, 0.0, xl - 0.7, 15.4, "#000000", 0.4, 0.24)
            nline(arr, xr + 0.7, 0.0, xr + 0.7, 15.4, "#000000", 0.4, 0.24)
        elif style in ("button", "zip"):
            fill(arr, 7.35, 0.0, 8.65, 16.0, "#000000", 0.14)
            nline(arr, 8.65, 0.0, 8.65, 15.8, "#000000", 0.42, 0.22)
            nline(arr, 7.35, 0.0, 7.35, 15.8, "#ffffff", 0.08, 0.2)
            ys = np.linspace(2.6, 12.6, buttons) if buttons else []
            for y in ys:
                circle(arr, 8.0, y, 0.46, "#000000", 0.55)
                circle(arr, 7.9, y, 0.3, button_col, 0.95)
                px(arr, 7.72, y - 0.15, "#ffffff", 0.3)
        if bands is not None:
            for y in bands:
                fill(arr, 0.0, y - 0.8, 16.0, y + 0.8, "#c2c5ca", 0.9, rng, 6)
                fill(arr, 0.0, y - 0.4, 16.0, y + 0.4, "#e5d148", 0.95, rng, 5)
        if hem_band:
            fill(arr, 0.0, 15.1, 16.0, 16.0, "#000000", 0.28)
            hline(arr, 15.0, "#ffffff", 0.08, thick=0.16)
        if slit_back > 0:
            fill(arr, 8.0 - 0.15, 16.0 - slit_back, 8.0 + 0.15, 16.0, "#000000", 0.6)
        return arr
    return draw


def gown_draw(style="white", neck="round", ribbon=None, lace=True, tear=0.0, fitted=False, fold_n=4, key="gown",
              skin_hex="#b79c82"):
    """Nightgown or ghost dress front. style: white/cream/rose/pale_blue."""
    pal = {
        "white": ("#e9e6df", "#cfcdc8", "#f7f5ef"),
        "cream": ("#e6ddc9", "#c9c0ab", "#f4eedf"),
        "ghost_white": ("#dfe6e8", "#aebbc2", "#f6fbfb"),
        "rose": ("#d8b7b4", "#b39391", "#ecd3d0"),
        "pale_blue": ("#b9cadb", "#94a8bd", "#d7e4f0"),
    }[style]
    main, dark, light = pal

    def draw(arr, w, h, rng):
        # soft cloth folds
        for i in range(fold_n):
            fx = (i + 0.75) / fold_n * 16.0 + rng.uniform(-0.6, 0.6)
            nline(arr, fx, 2.2, fx + rng.uniform(-1.0, 1.0), 15.8, dark, 0.36, 0.42)
            nline(arr, fx - 0.55, 2.6, fx - 0.55 + rng.uniform(-0.8, 0.8), 15.6, light, 0.30, 0.25)
        if neck == "round":
            poly(arr, [(5.4, 0.0), (10.6, 0.0), (9.7, 2.0), (8.0, 2.7), (6.3, 2.0)], skin_hex, 0.95)
            nline(arr, 5.5, 0.0, 6.3, 2.0, dark, 0.55, 0.3)
            nline(arr, 10.5, 0.0, 9.7, 2.0, dark, 0.55, 0.3)
            if lace:
                nline(arr, 5.2, 0.2, 6.1, 2.25, light, 0.75, 0.45)
                nline(arr, 10.8, 0.2, 9.9, 2.25, light, 0.75, 0.45)
                for x in np.arange(5.4, 10.7, 0.7):
                    dy = 2.6 - abs(x - 8.0) * 0.55
                    circle(arr, x, dy, 0.22, light, 0.75)
        elif neck == "v":
            poly(arr, [(5.8, 0.0), (10.2, 0.0), (8.0, 4.2)], skin_hex, 0.96)
            nline(arr, 5.8, 0.1, 8.0, 4.2, dark, 0.55, 0.32)
            nline(arr, 10.2, 0.1, 8.0, 4.2, dark, 0.55, 0.32)
            if lace:
                nline(arr, 5.4, 0.2, 7.9, 4.5, light, 0.7, 0.42)
                nline(arr, 10.6, 0.2, 8.1, 4.5, light, 0.7, 0.42)
                for x in np.arange(5.9, 10.1, 0.65):
                    yy = 4.4 - abs(x - 8.0) * 1.02
                    if yy > 0.6:
                        circle(arr, x, yy, 0.2, light, 0.7)
        elif neck == "scoop":
            poly(arr, [(4.4, 0.0), (11.6, 0.0), (10.1, 2.7), (8.0, 3.4), (5.9, 2.7)], skin_hex, 0.96)
            nline(arr, 4.4, 0.1, 5.9, 2.7, dark, 0.55, 0.3)
            nline(arr, 11.6, 0.1, 10.1, 2.7, dark, 0.55, 0.3)
        if ribbon is not None:
            # empire waist ribbon under the bust
            y = 5.6
            fill(arr, 3.4, y, 12.6, y + 1.0, ribbon, 0.95, rng, 5)
            hline(arr, y, "#000000", 0.35, 3.4, 12.6, thick=0.18)
            hline(arr, y + 1.0, "#000000", 0.35, 3.4, 12.6, thick=0.18)
            # bow
            poly(arr, [(8.0, y + 0.5), (6.2, y - 0.6), (6.2, y + 1.5)], shade(ribbon, 0.86), 0.97)
            poly(arr, [(8.0, y + 0.5), (9.8, y - 0.6), (9.8, y + 1.5)], shade(ribbon, 0.86), 0.97)
            circle(arr, 8.0, y + 0.5, 0.42, shade(ribbon, 1.15), 0.95)
        if fitted:
            fill(arr, 0.0, 7.5, 16.0, 8.1, "#000000", 0.18)
            hline(arr, 8.1, "#000000", 0.3, thick=0.22)
        if tear > 0:
            # ragged hem / tears showing darker gaps (painted, still opaque)
            r2 = np.random.default_rng(77 + int(tear * 100))
            for i in range(int(3 + tear * 8)):
                tx = r2.uniform(0.8, 15.2)
                ty = r2.uniform(8.0, 15.6)
                ln = r2.uniform(1.0, 3.2)
                nline(arr, tx, ty, tx + r2.uniform(-0.8, 0.8), min(15.9, ty + ln), "#5d666c", 0.55, 0.26)
                if r2.random() < 0.5:
                    nline(arr, tx + 0.3, ty + 0.3, tx + r2.uniform(0.5, 1.4), ty + 0.9, "#7b868c", 0.4, 0.18)
        return arr
    return draw


def gown_skirt(style="white", tiered=True, tear=0.0, lace_edge=True, fold_n=5):
    pal = {
        "white": ("#e9e6df", "#c5c3be", "#f8f6f0"),
        "cream": ("#e6ddc9", "#c2b8a2", "#f4eedf"),
        "ghost_white": ("#dde5e8", "#a3b0b8", "#f4f9fa"),
        "rose": ("#d8b7b4", "#ad8c8a", "#ecd3d0"),
        "pale_blue": ("#b9cadb", "#8fa2b7", "#d7e4f0"),
    }[style]
    main, dark, light = pal

    def draw(arr, w, h, rng):
        for i in range(fold_n):
            fx = (i + 0.5) / fold_n * 16.0 + rng.uniform(-0.5, 0.5)
            nline(arr, fx, 0.2, fx + rng.uniform(-1.2, 1.2), 15.6, dark, 0.45, 0.5)
            nline(arr, fx - 0.7, 0.5, fx - 0.7 + rng.uniform(-1.0, 1.0), 15.4, light, 0.32, 0.3)
        if tiered:
            # horizontal gathered tiers
            for y in (5.0, 10.2):
                hline(arr, y, dark, 0.55, thick=0.34)
                hline(arr, y + 0.45, light, 0.35, thick=0.24)
                fill(arr, 0.0, y + 0.3, 16.0, y + 0.9, "#000000", 0.10)
        if tear > 0:
            r2 = np.random.default_rng(173 + int(tear * 100))
            for i in range(int(4 + tear * 10)):
                tx = r2.uniform(0.6, 15.4)
                ty = r2.uniform(3.0, 15.5)
                nline(arr, tx, ty, tx + r2.uniform(-0.9, 0.9), min(15.8, ty + r2.uniform(0.8, 3.4)), "#4f5a62", 0.6, 0.3)
            # dirty water streaks at the hem
            for i in range(10):
                tx = r2.uniform(0.2, 15.8)
                nline(arr, tx, 16.0 - r2.uniform(0.8, 2.8), tx + r2.uniform(-0.3, 0.3), 16.0, "#55616a", 0.45, 0.35)
        if lace_edge:
            for x in np.arange(0.6, 16.0, 0.9):
                circle(arr, x, 15.35, 0.34, light, 0.7)
            hline(arr, 14.9, dark, 0.4, thick=0.22)
        return arr
    return draw


def wetsuit_draw(main="#1b1e23", accent="#2a3139", stripe=None, zipper=True, collar=True, short=False,
                 female=False, chest_panel=None):
    """Neoprene wetsuit front/back: panel seams, optional colour stripe/chest panel and zip."""
    def draw(arr, w, h, rng):
        # neoprene sheen: fine diagonal weave highlight
        yy, xx = np.mgrid[0:h, 0:w]
        arr *= (1.0 + 0.035 * np.sin((xx + yy * 0.6) * 1.7))[..., None]
        # side panels
        for xa, xb in ((0.0, 1.5), (14.5, 16.0)):
            fill(arr, xa, 0.0, xb, 16.0, accent, 0.55)
        # seam lines
        nline(arr, 1.7, 0.0, 2.4, 16.0, "#000000", 0.55, 0.24)
        nline(arr, 14.3, 0.0, 13.6, 16.0, "#000000", 0.55, 0.24)
        nline(arr, 1.95, 0.0, 2.65, 16.0, "#5a6672", 0.25, 0.14)
        nline(arr, 14.05, 0.0, 13.35, 16.0, "#5a6672", 0.25, 0.14)
        if collar:
            fill(arr, 4.2, 0.0, 11.8, 1.3, accent, 0.85)
            hline(arr, 1.35, "#000000", 0.5, 4.2, 11.8, thick=0.22)
        if zipper:
            fill(arr, 7.55, 1.3, 8.45, 15.7, "#0c0d0f", 0.9)
            for y in np.arange(1.7, 15.4, 0.8):
                fill(arr, 7.78, y, 8.22, y + 0.35, "#8d949c", 0.8)
            fill(arr, 7.6, 1.0, 8.4, 1.9, "#b9bfc6", 0.8)
        if stripe is not None:
            sy = 3.2
            fill(arr, 0.0, sy, 16.0, sy + 1.05, stripe, 0.92, rng, 4)
            fill(arr, 0.0, sy + 1.25, 16.0, sy + 1.55, "#d8dde2", 0.8)
        if chest_panel is not None:
            fill(arr, 4.3, 3.2, 11.7, 6.3, chest_panel, 0.6, rng, 4)
            hline(arr, 6.45, "#000000", 0.45, 4.3, 11.7, thick=0.22)
        if female:
            # contoured side seams
            nline(arr, 3.4, 5.0, 5.0, 9.5, "#000000", 0.3, 0.2)
            nline(arr, 12.6, 5.0, 11.0, 9.5, "#000000", 0.3, 0.2)
        # knee/waist flex lines
        hline(arr, 8.4, "#000000", 0.3, thick=0.25)
        hline(arr, 8.75, "#6a7682", 0.15, thick=0.16)
        return arr
    return draw


def turnout_draw(base="#b58a4c", trim="#2a2724", bands=(4.4, 9.4, 14.0), storm_flap=True, collar=True,
                 back=False):
    """Firefighter turnout coat front/back with reflective triple trim."""
    def draw(arr, w, h, rng):
        folds(2, 0.12)(arr, w, h, rng)
        if not back:
            if collar:
                fill(arr, 3.2, 0.0, 12.8, 1.6, trim, 0.9)
                hline(arr, 1.65, "#000000", 0.4, 3.2, 12.8, thick=0.22)
            if storm_flap:
                fill(arr, 6.7, 1.5, 9.3, 15.9, "#000000", 0.18)
                nline(arr, 9.3, 1.6, 9.3, 15.9, "#000000", 0.5, 0.24)
                nline(arr, 6.7, 1.6, 6.7, 15.9, "#ffffff", 0.08, 0.2)
                for y in (3.0, 5.8, 8.6, 11.4, 14.2):
                    circle(arr, 8.75, y, 0.36, "#000000", 0.5)
                    circle(arr, 8.68, y - 0.05, 0.2, "#c8c3b5", 0.9)
            # hand-warmer pockets
            for (xa, xb) in ((1.1, 4.2), (11.8, 14.9)):
                nline(arr, xa, 11.0, xb, 9.4, "#000000", 0.55, 0.32)
                nline(arr, xa, 11.35, xb, 9.72, trim, 0.4, 0.16)
        else:
            fill(arr, 3.0, 0.0, 13.0, 1.6, trim, 0.9)
            hline(arr, 1.65, "#000000", 0.45, 3.0, 13.0, thick=0.22)
            vline(arr, 8.0, "#000000", 0.4, 1.7, 15.8, thick=0.24)
            hline(arr, 7.8, "#000000", 0.3, thick=0.25)
            # SCBA harness straps
            for x in (3.4, 12.6):
                fill(arr, x - 0.8, 1.8, x + 0.8, 15.2, trim, 0.85)
                nline(arr, x - 0.8, 1.8, x - 0.8, 15.2, "#000000", 0.5, 0.2)
        for y in bands:
            fill(arr, 0.0, y - 0.8, 16.0, y + 0.8, "#c3c7cc", 0.92, rng, 8)
            fill(arr, 0.0, y - 0.4, 16.0, y + 0.4, "#e6d043", 0.96, rng, 5)
        fill(arr, 0.0, 15.2, 16.0, 15.65, "#000000", 0.32)
        return arr
    return draw


def tank_draw(neck_depth=3.6, bare_shoulders=True):
    """Tank top / camisole over bare shoulders and neckline (localized)."""
    def draw(arr, w, h, rng):
        skin = "#c9946c"
        if bare_shoulders:
            fill(arr, 0.0, 0.0, 1.9, 4.6, "#000000", 0.0)  # no-op keeps API flexible
        poly(arr, [(3.9, 0.0), (12.1, 0.0), (10.6, neck_depth * 0.72), (8.0, neck_depth), (5.4, neck_depth * 0.72)],
             skin, 0.95)
        nline(arr, 3.9, 0.1, 5.4, neck_depth * 0.72, "#000000", 0.35, 0.28)
        nline(arr, 12.1, 0.1, 10.6, neck_depth * 0.72, "#000000", 0.35, 0.28)
        folds(2, 0.12)(arr, w, h, rng)
        return arr
    return draw


def tank_arms(shoulder_skin=True):
    return None


def hoodie_strings(y_end=4.6, color="#e6e2d8", x_left=6.4, x_right=9.6, aglet=None):
    aglet = aglet or color

    def draw(arr, w, h, rng):
        for i, x in enumerate((x_left, x_right)):
            nline(arr, x, 0.4, x + (0.15 if i else -0.15), y_end, "#000000", 0.4, 0.32)
            nline(arr, x, 0.45, x + (0.15 if i else -0.15), y_end - 0.1, color, 0.95, 0.22)
            fill(arr, x + (0.05 if i else -0.05) - 0.3, y_end - 0.2, x + (0.05 if i else -0.05) + 0.3, y_end + 0.5, aglet, 0.95)
        return arr
    return draw


def pajama_draw(base="#8fa6bd", piping="#e8e2d2", pattern="stars", buttons=3, collar=True, back=False):
    """Button-front pyjama top / nightshirt."""
    def draw(arr, w, h, rng):
        if pattern == "stripes":
            for y in np.arange(0.5, 16.0, 1.7):
                fill(arr, 0.0, y, 16.0, y + 0.55, piping, 0.55)
        elif pattern == "stars":
            r2 = np.random.default_rng(55 + w * 3 + h)
            for _ in range(16):
                star(arr, r2.uniform(0.6, 15.4), r2.uniform(1.8, 15.2), r2.uniform(0.3, 0.55), 0.2, piping, 0.6)
        elif pattern == "dots":
            for yy in np.arange(1.6, 16.0, 2.2):
                for xx in np.arange(1.0 + (1.1 if int(yy / 2.2) % 2 else 0.0), 16.0, 2.2):
                    circle(arr, xx, yy, 0.3, piping, 0.55)
        folds(2, 0.10)(arr, w, h, rng)
        if not back and collar:
            collar_wings(arr, base, inner="#c9b7a3" if pattern != "girl" else "#f0e8ea")
            fill(arr, 7.45, 2.4, 8.55, 16.0, "#000000", 0.12)
            nline(arr, 8.55, 2.6, 8.55, 15.9, "#000000", 0.36, 0.2)
            for y in np.linspace(3.8, 14.0, buttons):
                circle(arr, 8.0, y, 0.36, "#000000", 0.45)
                circle(arr, 7.92, y, 0.21, piping, 0.95)
            # chest pocket
            fill(arr, 10.5, 5.4, 13.0, 7.6, "#000000", 0.12)
            nline(arr, 10.5, 5.4, 13.0, 5.4, "#000000", 0.4, 0.2)
            nline(arr, 10.5, 5.4, 10.5, 7.6, "#000000", 0.35, 0.18)
            nline(arr, 13.0, 5.4, 13.0, 7.6, "#000000", 0.35, 0.18)
        hline(arr, 15.1, "#000000", 0.3, thick=0.28)
        return arr
    return draw


def onesie_draw(base="#dfe7ee", trim="#b9c9d8", motif=None, snap=True):
    """Infant onesie / sleeper body front."""
    def draw(arr, w, h, rng):
        folds(2, 0.10)(arr, w, h, rng)
        # round envelope neckline
        poly(arr, [(5.0, 0.0), (11.0, 0.0), (9.9, 2.2), (8.0, 2.9), (6.1, 2.2)], "#d8b59d", 0.95)
        nline(arr, 5.1, 0.1, 6.1, 2.2, trim, 0.9, 0.3)
        nline(arr, 10.9, 0.1, 9.9, 2.2, trim, 0.9, 0.3)
        # envelope shoulder overlap + snaps
        nline(arr, 5.0, 1.0, 3.0, 3.2, "#000000", 0.3, 0.2)
        nline(arr, 11.0, 1.0, 13.0, 3.2, "#000000", 0.3, 0.2)
        for x in (3.1, 12.9):
            circle(arr, x, 3.5, 0.35, "#ffffff", 0.75)
            circle(arr, x, 3.5, 0.2, trim, 0.9)
        if motif == "star":
            star(arr, 8.0, 7.2, 1.9, 0.8, "#e5c56d", 0.92)
            star(arr, 8.0, 7.2, 1.0, 0.42, "#d59a55", 0.9)
        elif motif == "clouds":
            for (cx, cy, r) in ((5.6, 6.4, 0.9), (7.4, 6.9, 0.8), (11.0, 9.0, 0.9), (9.2, 9.4, 0.75)):
                circle(arr, cx, cy, r, "#f7f8f5", 0.85)
        elif motif == "duck":
            circle(arr, 8.0, 7.6, 1.5, "#f0d172", 0.92)
            circle(arr, 8.8, 6.3, 0.9, "#f0d172", 0.95)
            fill(arr, 9.4, 6.2, 10.2, 6.7, "#d98c46", 0.95)
            px(arr, 8.9, 6.05, "#2a2a2a", 0.9)
            fill(arr, 6.6, 8.5, 9.4, 9.1, "#d9b557", 0.7)
        if snap:
            # crotch snap placket
            fill(arr, 6.9, 13.4, 9.1, 16.0, trim, 0.35)
            for x in (7.35, 8.65):
                for y in (14.2, 15.3):
                    circle(arr, x, y, 0.28, "#ffffff", 0.7)
                    circle(arr, x, y, 0.14, trim, 0.9)
        return arr
    return draw


def floral_dress(base="#b98a8f", flower="#e9dccf", leaf="#687a5f", wrap=False, tie=None):
    """Simple early-2000s floral summer dress."""
    def draw(arr, w, h, rng):
        r2 = np.random.default_rng(23 + w * 7 + h)
        for _ in range(14):
            cx, cy = r2.uniform(0.5, 15.5), r2.uniform(3.5, 15.5)
            for k in range(5):
                a = k * 2 * math.pi / 5 + r2.uniform(0, 1)
                circle(arr, cx + math.cos(a) * 0.45, cy + math.sin(a) * 0.45, 0.34, flower, 0.62)
            circle(arr, cx, cy, 0.28, "#d9b25c", 0.8)
            if r2.random() < 0.6:
                circle(arr, cx + r2.uniform(0.8, 1.5), cy + r2.uniform(-0.8, 0.8), 0.3, leaf, 0.55)
        folds(3, 0.14)(arr, w, h, rng)
        if wrap:
            nline(arr, 4.2, 0.0, 12.0, 7.0, "#000000", 0.35, 0.3)
            nline(arr, 11.8, 0.0, 12.0, 7.0, "#000000", 0.35, 0.3)
        else:
            poly(arr, [(5.6, 0.0), (10.4, 0.0), (9.4, 2.0), (8.0, 2.5), (6.6, 2.0)], "#c69a7e", 0.95)
            nline(arr, 5.6, 0.05, 6.6, 2.0, "#000000", 0.4, 0.28)
            nline(arr, 10.4, 0.05, 9.4, 2.0, "#000000", 0.4, 0.28)
        if tie is not None:
            fill(arr, 3.6, 6.2, 12.4, 6.9, tie, 0.9)
        return arr
    return draw


def cardigan_draw(inner, panel=4.6, buttons=5, button_col="#d9d2c4", draw_inner=None, knit="#000000"):
    """Open knit cardigan: ribbed hem/cuffs hint + buttons on the left front panel."""
    def draw(arr, w, h, rng):
        # vertical knit ribs on the panels
        for x in np.arange(0.4, 16.0, 0.9):
            if x < panel - 1.8 or x > 16.0 - panel + 1.8:
                vline(arr, x, knit, 0.14, 0.3, 15.6, thick=0.16)
        base = jacket_draw(inner=inner, style="open", panel=panel, lapel=False, pockets="patch", zipper=False,
                           trim="#000000", draw_inner=draw_inner, hem=True, yoke=False)
        arr = base(arr, w, h, rng)
        # ribbed bottom band
        for x in np.arange(0.5, 16.0, 0.7):
            if x < panel or x > 16.0 - panel:
                vline(arr, x, "#000000", 0.28, 15.0, 16.0, thick=0.14)
        for y in np.linspace(3.4, 13.8, buttons):
            circle(arr, 16.0 - panel - 0.95, y, 0.42, "#000000", 0.5)
            circle(arr, 16.0 - panel - 1.03, y, 0.25, button_col, 0.95)
        return arr
    return draw
