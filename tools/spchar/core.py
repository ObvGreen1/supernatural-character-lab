"""Core framework: texture atlas, cube-based Blockbench builder, export, validation.

Geometry is authored in Blockbench "free" pixel units (16 px = 1 block), feet at Y=0,
front facing north (-Z), character right = +X, matching Model.java / PreviewRenderer.java.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import math
import random
import uuid
from dataclasses import dataclass, field

import numpy as np
from PIL import Image

SIDES = ("north", "south", "east", "west", "up", "down")
REQUIRED_GROUPS = ("head", "arm_right", "arm_left", "leg_right", "leg_left", "body")

NS = uuid.UUID("6f1c2a52-6c1e-4f3e-9d0a-5e0b1c7a9d11")


def det_uuid(*parts: str) -> str:
    return str(uuid.uuid5(NS, "|".join(str(p) for p in parts)))


@dataclass
class Flat:
    """Marker painter: a flat colour stored once in a shared 2x2 atlas swatch."""
    color: tuple


@dataclass
class Paint:
    """A real per-face painter. fn(w, h, rng) -> uint8 RGBA array of shape (h, w, 4)."""
    fn: object
    scale: float = 1.0
    key: str = ""

    def paint(self, w: int, h: int, rng: random.Random) -> np.ndarray:
        return self.fn(w, h, rng)


def rgba(c, a=255):
    if isinstance(c, str):
        c = c.lstrip("#")
        return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), a)
    if len(c) == 3:
        return (int(c[0]), int(c[1]), int(c[2]), a)
    return (int(c[0]), int(c[1]), int(c[2]), int(c[3]))


def flat(color) -> Flat:
    return Flat(rgba(color))


class Atlas:
    """Skyline bottom-left packer over an opaque RGBA canvas."""

    def __init__(self, size: int, bg=(46, 44, 42)):
        self.size = size
        self.img = np.zeros((size, size, 4), dtype=np.uint8)
        self.img[:, :] = rgba(bg)
        self.shelves = []  # each: [y, height, x_cursor]
        self.top = 0
        self.swatches: dict = {}
        self.used = 0
        self.rects = []

    def alloc(self, w: int, h: int, tag: str = ""):
        if w > self.size or h > self.size:
            raise RuntimeError(f"atlas full while allocating {w}x{h} ({tag})")
        # best-fit shelf: least leftover width among shelves tall enough
        best = None
        for sh in self.shelves:
            if sh[1] >= h and sh[2] + w <= self.size:
                rem = self.size - (sh[2] + w)
                if best is None or rem < best[0]:
                    best = (rem, sh)
        if best is not None:
            sh = best[1]
            x, y = sh[2], sh[0]
            sh[2] += w
            # allow tighter shelves to reuse this row's spare height next time
            self.used += w * h
            self.rects.append((tag, x, y, w, h))
            return x, y
        # new shelf
        if self.top + h > self.size:
            raise RuntimeError(f"atlas full while allocating {w}x{h} ({tag})")
        sh = [self.top, h, w]
        self.shelves.append(sh)
        x, y = 0, self.top
        self.top += h
        self.used += w * h
        self.rects.append((tag, x, y, w, h))
        return x, y

    def swatch(self, color) -> tuple:
        c = rgba(color)
        if c not in self.swatches:
            x, y = self.alloc(2, 2, "swatch")
            self.img[y:y + 2, x:x + 2] = c
            self.swatches[c] = (x, y)
        return self.swatches[c]

    def paste(self, x, y, patch: np.ndarray):
        h, w = patch.shape[:2]
        if patch.shape[2] == 3:
            patch = np.dstack([patch, np.full((h, w), 255, dtype=np.uint8)])
        self.img[y:y + h, x:x + w] = patch


class RNG:
    """Small adapter exposing both numpy Generator and random.Random conveniences to painters."""

    def __init__(self, seed: int):
        self.g = np.random.default_rng(seed)
        self.r = random.Random(seed)

    def normal(self, *a, **k):
        return self.g.normal(*a, **k)

    def random(self, *a, **k):
        return self.g.random(*a, **k)

    def choice(self, *a, **k):
        return self.r.choice(*a, **k)

    def uniform(self, *a, **k):
        return self.r.uniform(*a, **k)

    def randrange(self, *a, **k):
        return self.r.randrange(*a, **k)

    def randint(self, *a, **k):
        return self.r.randint(*a, **k)


@dataclass
class Cube:
    name: str
    group: str
    frm: tuple
    to: tuple
    origin: tuple
    rotation: tuple
    inflate: float
    faces: dict  # side -> {"uv": [x1,y1,x2,y2], "texture": 0}
    painted: list  # sides with real painters
    swatch_sides: list
    uv_tags: list


class Character:
    def __init__(self, asset: str, variant: str, title: str, atlas_size: int = 128):
        self.asset = asset
        self.variant = variant
        self.title = title
        self.atlas = Atlas(atlas_size)
        self.groups: dict[str, dict] = {}
        self.group_order: list[str] = []
        self.cubes: list[Cube] = []
        self.meta = {"pivots": {}, "hair": "", "outfit": "", "notes": []}
        self._names = set()

    # ------------------------------------------------------------------ groups
    def group(self, name: str, origin, rotation=(0, 0, 0), color: int = 0):
        if name in self.groups:
            raise ValueError(f"duplicate group {name}")
        self.groups[name] = {
            "name": name,
            "uuid": det_uuid(self.asset, self.variant, "group", name),
            "origin": [round(float(v), 4) for v in origin],
            "rotation": [round(float(v), 4) for v in rotation],
            "color": color,
        }
        self.group_order.append(name)
        self.meta["pivots"][name] = [round(float(v), 4) for v in origin]

    # ------------------------------------------------------------------- cubes
    def cube(self, name: str, group: str, frm, to, all=None, origin=None, rotation=(0, 0, 0),
             inflate: float = 0.0, scale: float = 1.0, **faces):
        if group not in self.groups:
            raise ValueError(f"unknown group {group}")
        if all is None:
            all = flat((255, 0, 255))
        if not isinstance(all, (Flat, Paint)):
            all = flat(all)
        x1, y1, z1 = (round(float(v), 4) for v in frm)
        x2, y2, z2 = (round(float(v), 4) for v in to)
        if x2 < x1:
            x1, x2 = x2, x1
        if y2 < y1:
            y1, y2 = y2, y1
        if z2 < z1:
            z1, z2 = z2, z1
        if x2 - x1 < 1e-6 or y2 - y1 < 1e-6 or z2 - z1 < 1e-6:
            raise ValueError(f"degenerate cube {name}: {frm} -> {to}")
        if origin is None:
            origin = (0, 0, 0)
        key = f"{self.asset}/{self.variant}/{name}"
        if key in self._names:
            raise ValueError(f"duplicate cube name {name}")
        self._names.add(key)

        # texel dimensions per side (model px * scale), independent of rotation
        dims = {
            "north": (x2 - x1, y2 - y1), "south": (x2 - x1, y2 - y1),
            "east": (z2 - z1, y2 - y1), "west": (z2 - z1, y2 - y1),
            "up": (x2 - x1, z2 - z1), "down": (x2 - x1, z2 - z1),
        }
        face_out = {}
        painted, swatched, tags = [], [], []
        for side in SIDES:
            spec = faces.get(side, all)
            if not isinstance(spec, (Flat, Paint)):
                spec = flat(spec)
            if isinstance(spec, Flat):
                sx, sy = self.atlas.swatch(spec.color)
                uv = [sx, sy, sx + 2, sy + 2]
                swatched.append(side)
                tags.append((side, "swatch", spec.color))
            else:
                fw, fh = dims[side]
                tw = max(1, int(round(fw * spec.scale * scale)))
                th = max(1, int(round(fh * spec.scale * scale)))
                rng = RNG(int(hashlib.sha1(f"{key}/{side}/{spec.key}".encode()).hexdigest()[:12], 16))
                patch = spec.paint(tw, th, rng)
                if patch.shape[:2] != (th, tw):
                    raise ValueError(f"painter {spec.key} on {name}.{side} returned {patch.shape[:2]}, expected {(th, tw)}")
                patch = patch.astype(np.uint8)
                if patch.shape[2] == 3:
                    patch = np.dstack([patch, np.full((th, tw), 255, dtype=np.uint8)])
                ax, ay = self.atlas.alloc(tw, th, f"{name}.{side}")
                self.atlas.paste(ax, ay, patch)
                uv = [ax, ay, ax + tw, ay + th]
                painted.append(side)
                tags.append((side, "paint", spec.key))
            face_out[side] = {"uv": uv, "texture": 0}
        cube = Cube(name=name, group=group, frm=(x1, y1, z1), to=(x2, y2, z2),
                    origin=tuple(float(v) for v in origin),
                    rotation=tuple(round(float(v), 4) for v in rotation),
                    inflate=round(float(inflate), 4), faces=face_out,
                    painted=painted, swatch_sides=swatched, uv_tags=tags)
        self.cubes.append(cube)
        return cube

    # ------------------------------------------------------------------ export
    def to_bbmodel(self) -> dict:
        elements = []
        for c in self.cubes:
            elements.append({
                "name": c.name,
                "type": "cube",
                "uuid": det_uuid(self.asset, self.variant, "cube", c.name),
                "from": list(c.frm),
                "to": list(c.to),
                "origin": list(c.origin),
                "rotation": list(c.rotation),
                "inflate": c.inflate,
                "faces": c.faces,
                "visibility": True,
                "export": True,
                "box_uv": False,
                "locked": False,
                "render_order": "default",
                "allow_mirror_modeling": True,
                "color": 0,
            })
        groups = []
        outliner = []
        for gname in self.group_order:
            g = self.groups[gname]
            children = [det_uuid(self.asset, self.variant, "cube", c.name) for c in self.cubes if c.group == gname]
            g_entry = {
                "name": g["name"], "uuid": g["uuid"], "origin": g["origin"], "rotation": g["rotation"],
                "color": g["color"], "export": True, "locked": False, "visibility": True,
                "autouv": 0, "shading": False, "light_emission": 0, "light_opacity": 50,
                "isOpen": True, "children": list(children),
            }
            groups.append(g_entry)
            outliner.append({
                "name": g["name"], "uuid": g["uuid"], "origin": g["origin"], "color": g["color"],
                "export": True, "isOpen": True, "locked": False, "visibility": True, "autouv": 0,
                "shading": False, "light_emission": 0, "light_opacity": 50, "children": list(children),
            })
        return {
            "meta": {"format_version": "5.0", "model_format": "free", "box_uv": True},
            "name": self.title,
            "model_identifier": self.variant,
            "visible_box": [1, 1, 1],
            "resolution": {"width": self.atlas.size, "height": self.atlas.size},
            "elements": elements,
            "groups": groups,
            "outliner": outliner,
            "textures": [{
                "name": f"{self.asset.lower()}_{self.variant}.png",
                "id": "0",
                "uuid": det_uuid(self.asset, self.variant, "texture", "0"),
                "width": self.atlas.size, "height": self.atlas.size,
                "uv_width": self.atlas.size, "uv_height": self.atlas.size,
                "particle": True, "render_mode": "default", "render_sides": "auto",
                "internal": True, "saved": True,
                "source": "data:image/png;base64," + self.png_base64(),
            }],
        }

    def atlas_image(self) -> Image.Image:
        return Image.fromarray(self.atlas.img, "RGBA")

    def png_bytes(self) -> bytes:
        buf = io.BytesIO()
        self.atlas_image().save(buf, format="PNG", optimize=True)
        return buf.getvalue()

    def png_base64(self) -> str:
        return base64.b64encode(self.png_bytes()).decode("ascii")


# ---------------------------------------------------------------------- loader mirror
def load_model(path):
    """Exactly mirrors the accepted subset of Model.java so validation matches the mod."""
    root = json.loads(open(path, encoding="utf-8").read())
    quads = []
    textures = []
    res = root.get("resolution", {"width": 16, "height": 16})
    res_w, res_h = float(res["width"]), float(res["height"])
    uv_sizes = []
    for t in root.get("textures", []):
        src = t.get("source", "")
        if not src.startswith("data:image/png;base64,"):
            raise ValueError("texture is not embedded PNG")
        raw = base64.b64decode(src.split(",", 1)[1], validate=True)
        Image.open(io.BytesIO(raw)).verify()
        textures.append(raw)
        uv_sizes.append((float(t.get("uv_width", res_w)), float(t.get("uv_height", res_h))))
    els = {e["uuid"]: e for e in root.get("elements", [])}
    grps = {g["uuid"]: g for g in root.get("groups", [])}
    skipped = 0

    def vec(o, key):
        a = o.get(key, [0, 0, 0])
        return np.array([float(a[0]), float(a[1]), float(a[2])])

    def role(name):
        s = "".join(ch for ch in name.lower() if "a" <= ch <= "z")
        return {
            "head": "head",
            "rightarm": "arm_right", "armright": "arm_right", "rightupperarm": "arm_right", "upperarmright": "arm_right",
            "leftarm": "arm_left", "armleft": "arm_left", "leftupperarm": "arm_left", "upperarmleft": "arm_left",
            "rightleg": "leg_right", "legright": "leg_right", "rightupperleg": "leg_right", "upperlegright": "leg_right",
            "leftleg": "leg_left", "legleft": "leg_left", "leftupperleg": "leg_left", "upperlegleft": "leg_left",
        }.get(s, "")

    def face(side, a, b, uv, texture, bones):
        x1, y1, z1 = a
        x2, y2, z2 = b
        if side == "north":
            p = [[x2, y2, z1], [x2, y1, z1], [x1, y1, z1], [x1, y2, z1]]; n = (0, 0, -1)
        elif side == "south":
            p = [[x1, y2, z2], [x1, y1, z2], [x2, y1, z2], [x2, y2, z2]]; n = (0, 0, 1)
        elif side == "east":
            p = [[x2, y2, z2], [x2, y1, z2], [x2, y1, z1], [x2, y2, z1]]; n = (1, 0, 0)
        elif side == "west":
            p = [[x1, y2, z1], [x1, y1, z1], [x1, y1, z2], [x1, y2, z2]]; n = (-1, 0, 0)
        elif side == "up":
            p = [[x1, y2, z1], [x1, y2, z2], [x2, y2, z2], [x2, y2, z1]]; n = (0, 1, 0)
        else:
            p = [[x1, y1, z2], [x1, y1, z1], [x2, y1, z1], [x2, y1, z2]]; n = (0, -1, 0)
        quads.append({"corners": np.array(p, dtype=float), "uv": np.array(uv, dtype=float),
                      "normal": np.array(n, dtype=float), "texture": texture, "bones": list(bones)})

    def cube(c, bones):
        nonlocal skipped
        if c.get("visibility") is False or c.get("export") is False:
            return
        if "from" not in c or "to" not in c:
            skipped += 1
            return
        inflate = float(c.get("inflate", 0))
        a = vec(c, "from") - inflate
        b = vec(c, "to") + inflate
        chain = list(bones) + [("", vec(c, "origin"), vec(c, "rotation"))]
        for side, f in c.get("faces", {}).items():
            if f.get("texture") is None:
                continue
            texture = int(f["texture"])
            if texture < 0 or texture >= len(textures):
                continue
            r = f["uv"]
            w, h = uv_sizes[texture]
            u1, v1, u2, v2 = r[0] / w, r[1] / h, r[2] / w, r[3] / h
            uv = [(u1, v1), (u1, v2), (u2, v2), (u2, v1)]
            turns = ((int(f.get("rotation", 0)) // 90) % 4)
            turned = [uv[(i + turns) % 4] for i in range(4)]
            face(side, a, b, turned, texture, chain)

    def walk(node, parents):
        nonlocal skipped
        if isinstance(node, str):
            el = els.get(node)
            if el is not None:
                cube(el, parents)
            return
        inline = node
        group = grps.get(inline.get("uuid")) if inline.get("uuid") in grps else inline
        r = role(group.get("name", ""))
        chain = list(parents) + [(r, vec(group, "origin"), vec(group, "rotation"))]
        for child in inline.get("children", []):
            walk(child, chain)

    for node in root.get("outliner", []):
        walk(node, [])
    return {"quads": quads, "textures": textures, "skipped": skipped,
            "roles": sorted({b[0] for q in quads for b in q["bones"] if b[0]}),
            "uv_sizes": uv_sizes, "root": root}
