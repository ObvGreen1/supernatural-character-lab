"""Offline orthographic preview renderer that mirrors PreviewRenderer/Model semantics.

Used for fast design iteration and for generating the preview images shipped in each
asset folder. Not part of the mod.
"""
from __future__ import annotations

import io
import math
import os

import numpy as np
from PIL import Image, ImageDraw

from core import load_model


def _rot(rx, ry, rz):
    rx, ry, rz = math.radians(rx), math.radians(ry), math.radians(rz)
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx  # JOML rotateZYX: X applied first, then Y, then Z


def bone_matrix(bones, pose_fn=None, pose=None, age=0.0):
    M = np.eye(4)
    for role, origin, rot in bones:
        r = np.array(rot, dtype=float)
        if pose_fn is not None and pose is not None:
            r = r + np.array(pose_fn(role, pose, age), dtype=float)
        o = np.array(origin, dtype=float)
        A = np.eye(4)
        A[:3, :3] = _rot(r[0], r[1], r[2])
        A[:3, 3] = o - A[:3, :3] @ o
        M = M @ A
    return M


def pose_rotation(role, pose, age):
    """Mirror of PreviewRenderer.poseRotation."""
    side = 1 if role == "arm_right" else (-1 if role == "arm_left" else 0)
    if pose == "tpose":
        return (0, 0, side * 90)
    if side != 0:
        return (0, 0, side * (3 + 2 * math.sin(age * 0.08)))
    if role == "head":
        return (0, 6 * math.sin(age * 0.04), 0)
    return (0, 0, 0)


def demo_pose(role, pose, age):
    """Offline-only demonstration pose (not an in-game pose): a simple walking / waving stance."""
    return {
        "head": (0.0, 16.0, 0.0),
        "arm_right": (-26.0, 0.0, 14.0),
        "arm_left": (30.0, 0.0, -16.0),
        "leg_right": (22.0, 0.0, 0.0),
        "leg_left": (-18.0, 0.0, 0.0),
    }.get(role, (0.0, 0.0, 0.0))


def render_model(path, yaw=0.0, pitch=0.0, width=420, height=560, scale=None, pose=None, age=0.0,
                 bg=((58, 66, 84), (132, 142, 160)), center=(0.0, 16.5, 0.0), margin=0.12, pose_fn=None):
    """yaw=0 looks at the model's front (camera north of model looking south).
    Positive yaw orbits the camera toward the model's right (+X) side."""
    m = load_model(path)
    texs = []
    for raw, (uw, uh) in zip(m["textures"], m["uv_sizes"]):
        im = Image.open(io.BytesIO(raw)).convert("RGBA")
        texs.append((np.asarray(im, dtype=np.uint8), uw, uh))

    yw, pt = math.radians(yaw), math.radians(pitch)
    f = np.array([math.sin(yw) * math.cos(pt), math.sin(pt), math.cos(yw) * math.cos(pt)])
    r = np.array([-math.cos(yw), 0.0, math.sin(yw)])
    u = np.cross(r, f)

    if scale is None:
        # fit a 36-unit tall character with margin
        scale = height * (1 - 2 * margin) / 36.0

    # background gradient
    top, bot = np.array(bg[0], dtype=float), np.array(bg[1], dtype=float)
    t = np.linspace(0, 1, height)[:, None, None]
    canvas = (top[None, None, :] * (1 - t) + bot[None, None, :] * t)
    canvas = np.broadcast_to(canvas, (height, width, 3)).astype(np.float32).copy()
    zbuf = np.full((height, width), 1e9, dtype=np.float32)

    light = -r * 0.38 + u * 0.72 - f * 0.58
    light = light / np.linalg.norm(light)
    fill = -r * 0.5 - u * 0.2 - f * 0.4
    fill = fill / np.linalg.norm(fill)

    C = np.array(center, dtype=float)
    for q in m["quads"]:
        M = bone_matrix(q["bones"], (pose_fn or pose_rotation) if pose else None, pose, age)
        P = np.c_[q["corners"], np.ones(4)] @ M.T
        P = P[:, :3]
        N = M[:3, :3] @ q["normal"]
        nrm = np.linalg.norm(N)
        if nrm < 1e-9:
            continue
        N = N / nrm
        rel = P - C
        sx = width / 2 + (rel @ r) * scale
        sy = height / 2 - (rel @ u) * scale
        dep = rel @ f
        tex, (uw, uh) = texs[q["texture"]], m["uv_sizes"][q["texture"]]
        img = tex[0]
        th, tw = img.shape[:2]
        ndl = max(0.0, float(N @ light))
        ndf = max(0.0, float(N @ fill))
        facing = float(N @ (-f))
        bright = 0.58 + 0.46 * ndl + 0.14 * ndf
        if facing < -0.05:
            bright *= 0.82  # back faces in this view are dimmer
        bright = min(1.25, bright)
        uv = q["uv"]
        for tri in ((0, 1, 2), (0, 2, 3)):
            x0, x1, x2 = sx[list(tri)]
            y0, y1, y2 = sy[list(tri)]
            d0, d1, d2 = dep[list(tri)]
            minx, maxx = int(max(0, math.floor(min(x0, x1, x2)))), int(min(width - 1, math.ceil(max(x0, x1, x2))))
            miny, maxy = int(max(0, math.floor(min(y0, y1, y2)))), int(min(height - 1, math.ceil(max(y0, y1, y2))))
            if maxx < minx or maxy < miny:
                continue
            den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(den) < 1e-9:
                continue
            xs = np.arange(minx, maxx + 1) + 0.5
            ys = np.arange(miny, maxy + 1) + 0.5
            X, Y = np.meshgrid(xs, ys)
            l0 = ((y1 - y2) * (X - x2) + (x2 - x1) * (Y - y2)) / den
            l1 = ((y2 - y0) * (X - x2) + (x0 - x2) * (Y - y2)) / den
            l2 = 1 - l0 - l1
            inside = (l0 >= -1e-4) & (l1 >= -1e-4) & (l2 >= -1e-4)
            if not inside.any():
                continue
            z = l0 * d0 + l1 * d1 + l2 * d2
            sub_z = zbuf[miny:maxy + 1, minx:maxx + 1]
            mask = inside & (z < sub_z)
            if not mask.any():
                continue
            uu = l0 * uv[tri[0], 0] + l1 * uv[tri[1], 0] + l2 * uv[tri[2], 0]
            vv = l0 * uv[tri[0], 1] + l1 * uv[tri[1], 1] + l2 * uv[tri[2], 1]
            tx = np.clip((uu * tw).astype(int), 0, tw - 1)
            ty = np.clip((vv * th).astype(int), 0, th - 1)
            col = img[ty, tx].astype(np.float32)
            opaque = (col[..., 3] > 127) & mask
            if not opaque.any():
                continue
            colrgb = col[..., :3] * bright
            sub = canvas[miny:maxy + 1, minx:maxx + 1]
            sub[opaque] = colrgb[opaque]
            sub_z[opaque] = z[opaque]
            zbuf[miny:maxy + 1, minx:maxx + 1] = sub_z
            canvas[miny:maxy + 1, minx:maxx + 1] = sub
    out = np.clip(canvas, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGB")


def label(im: Image.Image, text: str, sub: str = ""):
    d = ImageDraw.Draw(im)
    d.rectangle([0, im.height - 34, im.width, im.height], fill=(18, 18, 22))
    d.text((8, im.height - 30), text, fill=(255, 236, 150))
    if sub:
        d.text((8, im.height - 15), sub, fill=(190, 196, 210))
    return im


def sheet(items, out_path, views=(("front", 0, 0), ("q", 32, 10)), cell=(220, 300), height_scale=None):
    """items: list of (path, title, sub). views: (label, yaw, pitch)."""
    cols = len(items)
    W = cols * cell[0] * len(views)
    H = cell[1]
    canvas = Image.new("RGB", (W * 2, H * 2), (20, 20, 24))
    for i, (path, title, sub) in enumerate(items):
        for j, (vname, yaw, pitch) in enumerate(views):
            im = render_model(path, yaw=yaw, pitch=pitch, width=cell[0], height=cell[1],
                              scale=(cell[1] * 0.86 / 36.0) * (height_scale or 1.0))
            im = label(im, title, sub)
            canvas.paste(im, ((i * len(views) + j) * cell[0], 0))
    canvas = canvas.crop((0, 0, W, H))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    canvas.save(out_path)
    return canvas
