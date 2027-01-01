"""Production build for the 25 Supernatural character assets (CHR-001 .. CHR-025).

Generates, for every variant:
  * <models>/CHR-XXX/<variant>.bbmodel              (cube-only Blockbench 5.0 JSON, embedded PNG atlas)
  * <models>/CHR-XXX/textures/chr-xxx_<variant>.png (editable atlas, byte-identical to the embedded PNG)
  * <models>/CHR-XXX/previews/<variant>_turnaround.png and <variant>_posed.png
  * per-asset README.md, REFERENCES.md, VALIDATION.md
  * master ASSET_INVENTORY.md, STATUS_TRACKER.md, VALIDATION_SUMMARY.md,
    IN_GAME_VALIDATION.md, UNRESOLVED_ISSUES.md (in the models folder and deliverables/),
    plus copies of the reviewed in-game screenshots when tools/spchar/in_game_results.json exists.

The canonical models folder is the drop-in folder for the game. The client gametest (LabTest.java) copies
its .bbmodel files into the ephemeral Gradle gametest run directory at the start of every run.

The offline validator mirrors the accepted subset of Model.java and additionally checks the
Blockbench 5.0 / rig rules from ASSETS.md section 4, 7 and 11. It is NOT Blockbench desktop.
"""
from __future__ import annotations

import base64
import collections
import datetime
import hashlib
import importlib
import io
import json
import math
import os
import re
import shutil
import sys
import time
import traceback
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

from core import REQUIRED_GROUPS, SIDES, load_model  # noqa: E402
from docs_data import ASSETS, LICENSE_GENERAL, WIKI  # noqa: E402
import preview as preview_mod  # noqa: E402
from render import demo_pose, label, render_model  # noqa: E402

ROOT = HERE.parents[1]
LAB = ROOT / "supernatural-character-lab"
MODELS = LAB / "run" / "config" / "supernatural_character_lab" / "models"
GAMETEST_SHOTS = LAB / "build" / "run" / "clientGameTest" / "screenshots"
GAMETEST_LOG = LAB / "build" / "run" / "clientGameTest" / "logs" / "latest.log"
DELIVERABLES = ROOT / "deliverables"
IN_GAME_RESULTS = HERE / "in_game_results.json"
TODAY = datetime.date.today().isoformat()

MODULES = ("chars_a", "chars_b", "chars_c", "chars_d")
VARIANT_RE = re.compile(r"^[a-z0-9_]+$")
ASSET_BY_ID = {a["id"]: a for a in ASSETS}

TURN_VIEWS = (("front", 0, 0), ("three-quarter", 32, 8), ("side", 75, 0), ("back", 180, 5))
VIEW_W, VIEW_H = 320, 460
POSE_W = 560

# ----------------------------------------------------------------------------- validator data
ELEMENT_KEYS = {"name", "type", "uuid", "from", "to", "origin", "rotation", "inflate", "faces",
                "visibility", "export", "box_uv", "locked", "render_order", "allow_mirror_modeling", "color"}
TEXTURE_KEYS = {"name", "id", "uuid", "width", "height", "uv_width", "uv_height", "particle",
                "render_mode", "render_sides", "internal", "saved", "source"}
FACE_KEYS = {"uv", "texture", "rotation"}

HEAD_PREFIXES = ("head", "ear", "nose", "hair", "sideburn", "helmet", "mask_", "snorkel", "pigtail",
                 "wet_hair", "cap_")
ARM_PREFIXES = ("upper_arm", "lower_arm", "sleeve", "hand", "wrist_cuff", "rolled_cuff", "glove_cuff", "arm_band")
LEG_PREFIXES = ("thigh", "shin", "cuff", "foot", "sole", "toecap", "bootshaft", "bootcuff", "bareleg",
                "sleeper_leg", "sleeper_foot", "turnout_thigh", "turnout_shin", "suit_thigh", "suit_shin",
                "fin_", "laces", "shorts")
FOOT_PREFIXES = ("foot", "fin_pocket", "sleeper_foot")


def _is_num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(float(v))


def _is_intlike(v) -> bool:
    return _is_num(v) and abs(float(v) - round(float(v))) < 1e-9


def _reject_const(tok):
    raise ValueError(f"non-finite JSON constant {tok}")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def md_cell(s) -> str:
    return str(s).replace("|", "\\|").replace("\n", "<br>")


def load_in_game():
    if IN_GAME_RESULTS.exists():
        try:
            return json.loads(IN_GAME_RESULTS.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            print("WARN could not read in_game_results.json:", exc)
    return None


def framing(ch):
    top = ch.meta["body"]["head_top"]
    if top >= 29.0:
        return 11.0, 16.5
    sc = 11.0 * (36.0 / (top + 3.6))
    return sc, (top + 3.6) / 2.0


# ============================================================================ validation
def validate_model(asset: str, variant: str, path: Path, png_path: Path, body: dict) -> dict:
    """Offline validation against ASSETS.md rules + the accepted subset of Model.java. NOT Blockbench."""
    checks = []

    def add(area, name, ok, detail=""):
        checks.append({"area": area, "name": name, "ok": bool(ok), "detail": str(detail)})

    stats = {}
    text = path.read_text(encoding="utf-8")
    try:
        root = json.loads(text, parse_constant=_reject_const)
        add("JSON", "Valid strict JSON (no comments, trailing commas or non-finite numbers)", True, f"{len(text)} chars")
    except Exception as exc:  # noqa: BLE001
        add("JSON", "Valid strict JSON (no comments, trailing commas or non-finite numbers)", False, str(exc))
        return {"ok": False, "checks": checks, "stats": stats}
    if not isinstance(root, dict):
        add("JSON", "Root is a JSON object", False, type(root).__name__)
        return {"ok": False, "checks": checks, "stats": stats}

    # --- root / meta / resolution -------------------------------------------------------
    req = ["meta", "name", "resolution", "textures", "elements", "groups", "outliner"]
    missing = [k for k in req if k not in root]
    add("JSON", "Required root properties present", not missing,
        "missing " + ", ".join(missing) if missing else ", ".join(req))
    meta = root.get("meta")
    meta_ok = (isinstance(meta, dict) and meta.get("format_version") == "5.0"
               and meta.get("model_format") == "free" and meta.get("box_uv") is True)
    add("JSON", "meta = {format_version: 5.0, model_format: free, box_uv: true}", meta_ok,
        json.dumps(meta, sort_keys=True) if isinstance(meta, dict) else repr(meta))
    add("JSON", "Non-empty model name", isinstance(root.get("name"), str) and bool(root.get("name")), str(root.get("name")))
    add("JSON", "Variant / asset naming matches [a-z0-9_]+ and slot rules",
        bool(VARIANT_RE.match(variant)) and path.name == variant + ".bbmodel",
        f"{asset}/{path.name}")

    res = root.get("resolution") if isinstance(root.get("resolution"), dict) else {}
    rw, rh = res.get("width"), res.get("height")
    res_ok = _is_intlike(rw) and _is_intlike(rh) and int(rw) == int(rh) and int(rw) >= 16
    add("JSON", "Resolution is a positive square Blockbench texture size (256x256 used for detail)",
        res_ok, f"{rw} x {rh}")

    # --- textures -----------------------------------------------------------------------
    textures = root.get("textures") if isinstance(root.get("textures"), list) else []
    add("Texture", "At least one embedded texture entry", len(textures) >= 1, f"{len(textures)} texture(s)")

    raw_list, dims_list, uv_sizes_all = [], [], []
    emb_ok = b64_ok = png_ok = opaque_ok = tkeys_ok = tmeta_ok = True
    img_w = img_h = 0
    tex_problems = []
    for i, t in enumerate(textures):
        if not isinstance(t, dict):
            tkeys_ok = emb_ok = b64_ok = png_ok = False
            tex_problems.append(f"textures[{i}] is not an object")
            raw_list.append(None)
            dims_list.append(None)
            uv_sizes_all.append((rw, rh))
            continue
        if set(t) - TEXTURE_KEYS:
            tkeys_ok = False
            tex_problems.append(f"extra keys {sorted(set(t) - TEXTURE_KEYS)}")
        src = t.get("source", "")
        if not (isinstance(src, str) and src.startswith("data:image/png;base64,")):
            emb_ok = False
            tex_problems.append("source is not a PNG data URI")
            raw_list.append(None)
        else:
            try:
                raw = base64.b64decode(src.split(",", 1)[1], validate=True)
                raw_list.append(raw)
                if raw[:8] != b"\x89PNG\r\n\x1a\n":
                    png_ok = False
                    tex_problems.append("decoded bytes lack PNG signature")
                else:
                    im = Image.open(io.BytesIO(raw))
                    im.verify()
                    im2 = Image.open(io.BytesIO(raw))
                    im2.load()
                    rgba = im2.convert("RGBA")
                    w, h = rgba.size
                    dims_list.append((w, h))
                    if i == 0:
                        img_w, img_h = w, h
                    extrema = rgba.getchannel("A").getextrema()
                    if extrema != (255, 255):
                        opaque_ok = False
                        tex_problems.append(f"non-opaque alpha range {extrema}")
            except Exception as exc:  # noqa: BLE001
                b64_ok = False
                png_ok = False
                raw_list.append(None)
                dims_list.append(None)
                tex_problems.append(f"base64/PNG error: {exc}")
        uw = float(t.get("uv_width", rw)) if _is_num(t.get("uv_width", rw)) else None
        uh = float(t.get("uv_height", rh)) if _is_num(t.get("uv_height", rh)) else None
        uv_sizes_all.append((uw, uh))
        if not (_is_num(t.get("width")) and _is_num(t.get("height")) and _is_num(uw) and _is_num(uh)
                and int(t["width"]) == int(uw) and int(t["height"]) == int(uh)):
            tmeta_ok = False
            tex_problems.append("texture width/height/uv_width/uv_height mismatch")
        if t.get("internal") is not True or t.get("saved") is not True:
            tmeta_ok = False
            tex_problems.append("texture not marked internal/saved")

    add("Texture", "All texture entries are embedded PNG data URIs (no external paths)", emb_ok and len(textures) > 0,
        "; ".join(tex_problems) if tex_problems else f"{len(textures)} embedded URI(s)")
    add("Texture", "Base64 decodes and every embedded payload is a real PNG", b64_ok and png_ok,
        f"{img_w}x{img_h} PNG" if png_ok else "; ".join(tex_problems))
    dims_match = bool(dims_list) and all(d is not None and _is_intlike(rw) and _is_intlike(rh)
                                         and d == (int(rw), int(rh)) for d in dims_list) \
        and all(u is not None and int(u[0]) == img_w and int(u[1]) == img_h for u in uv_sizes_all)
    add("Texture", "PNG pixel size matches resolution and uv_width/uv_height", dims_match,
        f"PNG {img_w}x{img_h}, resolution {rw}x{rh}, uv {uv_sizes_all[0] if uv_sizes_all else None}")
    add("Texture", "Embedded atlas is fully opaque (entityCutout-safe, no transparent holes)", opaque_ok and png_ok,
        "alpha range 255-255" if opaque_ok else "; ".join(tex_problems))
    editable_ok = (png_path.exists() and raw_list and raw_list[0] is not None
                   and png_path.read_bytes() == raw_list[0])
    add("Texture", "Editable PNG source exists and is byte-identical to the embedded texture", editable_ok,
        f"{png_path.name} ({png_path.stat().st_size if png_path.exists() else 0} bytes)")

    if uv_sizes_all and uv_sizes_all[0][0] is not None:
        uw0, uh0 = uv_sizes_all[0]
        uv_tex0 = uv_sizes_all[0]
    else:
        uw0, uh0 = float(rw or 0), float(rh or 0)
        uv_tex0 = (uw0, uh0)

    # --- elements / geometry ------------------------------------------------------------
    elements = root.get("elements") if isinstance(root.get("elements"), list) else []
    add("Geometry", "At least one element", len(elements) > 0, f"{len(elements)} element(s)")
    is_cube = [isinstance(e, dict) and e.get("type") == "cube" for e in elements]
    add("Geometry", "Cube elements only (no mesh, no per-vertex geometry, no external references)",
        all(is_cube) and len(elements) > 0, f"{sum(is_cube)}/{len(elements)} cubes")
    bad_keys = sorted({k for e in elements if isinstance(e, dict) for k in set(e) - ELEMENT_KEYS})
    add("Geometry", "Element fields restricted to supported cube properties (type/from/to/uuid/faces/origin/rotation/inflate + Blockbench flags)",
        not bad_keys, "extra keys: " + ", ".join(bad_keys) if bad_keys else "no unsupported fields")

    els = [e for e in elements if isinstance(e, dict)]
    uuids = [e.get("uuid") for e in els]
    uuid_parse_ok = all(isinstance(u, str) and _uuid_ok(u) for u in uuids)
    uuid_unique = len(uuids) == len(set(uuids)) and len(uuids) == len(els)
    names = [e.get("name") for e in els]
    names_unique = all(isinstance(n, str) and n for n in names) and len(names) == len(set(names))
    add("Geometry", "Every element has a unique, valid UUID", uuid_parse_ok and uuid_unique,
        f"{len(set(uuids))} unique of {len(els)}")
    add("Geometry", "Unique, non-empty cube names", names_unique, f"{len(set(names))} names")

    coords_ok = True
    order_ok = True
    rot_ok = True
    inflate_ok = True
    vis_ok = True
    geom_bad = []
    for e in els:
        nm = e.get("name", "?")
        for key, default in (("from", [0, 0, 0]), ("to", [0, 0, 0]), ("origin", [0, 0, 0]), ("rotation", [0, 0, 0])):
            v = e.get(key, default)
            if not (isinstance(v, list) and len(v) == 3 and all(_is_num(x) for x in v)):
                coords_ok = False
                geom_bad.append(f"{nm}.{key}")
        frm, to = e.get("from"), e.get("to")
        if isinstance(frm, list) and isinstance(to, list) and len(frm) == 3 and len(to) == 3 \
                and all(_is_num(x) for x in frm + to):
            if not all(float(to[d]) > float(frm[d]) for d in range(3)):
                order_ok = False
                geom_bad.append(f"{nm} from>=to")
        rot = e.get("rotation", [0, 0, 0])
        if not (isinstance(rot, list) and len(rot) == 3 and all(_is_num(x) for x in rot)):
            rot_ok = False
        inf = e.get("inflate", 0)
        if not (_is_num(inf) and float(inf) >= 0):
            inflate_ok = False
            geom_bad.append(f"{nm}.inflate")
        if e.get("visibility", True) is not True or e.get("export", True) is not True:
            vis_ok = False
            geom_bad.append(f"{nm} hidden/unexported")
    add("Geometry", "Valid finite coordinates; from < to on all three axes", coords_ok and order_ok,
        "all cubes positive-volume" if coords_ok and order_ok else "; ".join(geom_bad[:6]))
    add("Geometry", "Valid origin/rotation vectors and non-negative finite inflate", rot_ok and inflate_ok,
        "origin [0,0,0] except rotated collars; rotation 0 on cubes; inflate >= 0")
    add("Geometry", "All cubes visible and exported", vis_ok, f"{len(els)} visible/exported")

    # faces
    face_count = 0
    side_ok = face_tex_ok = uv_ok = uv_vertex_ok = face_keys_ok = True
    face_bad = []
    for e in els:
        nm = e.get("name", "?")
        faces = e.get("faces")
        if not isinstance(faces, dict):
            side_ok = False
            face_bad.append(f"{nm}: no faces")
            continue
        if set(faces) != set(SIDES):
            side_ok = False
            face_bad.append(f"{nm}: sides {sorted(faces)}")
        for side, f in faces.items():
            face_count += 1
            if not isinstance(f, dict) or side not in SIDES:
                side_ok = False
                continue
            if set(f) - FACE_KEYS:
                face_keys_ok = False
                face_bad.append(f"{nm}.{side}: extra keys {sorted(set(f) - FACE_KEYS)}")
            tex = f.get("texture")
            if not (isinstance(tex, int) and not isinstance(tex, bool) and 0 <= tex < len(textures)):
                face_tex_ok = False
                face_bad.append(f"{nm}.{side}: texture {tex!r}")
                continue
            uw, uh = uv_sizes_all[tex] if tex < len(uv_sizes_all) and uv_sizes_all[tex][0] is not None else (uw0, uh0)
            uv = f.get("uv")
            if isinstance(uv, list) and any(isinstance(x, (list, dict)) for x in uv):
                uv_vertex_ok = False
                face_bad.append(f"{nm}.{side}: per-vertex UV")
                continue
            if not (isinstance(uv, list) and len(uv) == 4 and all(_is_intlike(x) for x in uv)):
                uv_ok = False
                face_bad.append(f"{nm}.{side}: uv not 4 integer pixels")
                continue
            u1, v1, u2, v2 = (float(x) for x in uv)
            if not (0 <= u1 < u2 <= uw and 0 <= v1 < v2 <= uh):
                uv_ok = False
                face_bad.append(f"{nm}.{side}: uv {uv} outside {uw}x{uh}")
            fr = f.get("rotation", 0)
            if not (isinstance(fr, int) and not isinstance(fr, bool) and fr % 90 == 0):
                uv_ok = False
                face_bad.append(f"{nm}.{side}: bad face rotation {fr!r}")
    add("Geometry", "Every cube has all six faces (north, south, east, west, up, down)", side_ok,
        f"{len(els)} cubes x 6 sides = {face_count} faces" if side_ok else "; ".join(face_bad[:6]))
    add("Geometry", "Every face references a valid texture index (0 = embedded atlas)", face_tex_ok,
        f"{face_count} faces -> texture 0" if face_tex_ok else "; ".join(face_bad[:6]))
    add("Texture", "All UVs are pixel-rectangle [u1,v1,u2,v2] within the texture and non-degenerate", uv_ok,
        f"{face_count} UV rects within {int(uw0)}x{int(uh0)}" if uv_ok else "; ".join(face_bad[:6]))
    add("Geometry", "No per-vertex UV objects; face fields limited to uv/texture/rotation", uv_vertex_ok and face_keys_ok,
        "rect UVs only" if uv_vertex_ok and face_keys_ok else "; ".join(face_bad[:6]))

    # --- groups / outliner --------------------------------------------------------------
    groups = root.get("groups") if isinstance(root.get("groups"), list) else []
    grp_objs = [g for g in groups if isinstance(g, dict)]
    gnames = [g.get("name") for g in grp_objs]
    guuids = [g.get("uuid") for g in grp_objs]
    group_uuid_ok = (len(guuids) == len(set(guuids)) and all(isinstance(u, str) and _uuid_ok(u) for u in guuids)
                     and not (set(guuids) & set(uuids)))
    add("Rig", "groups[] has the six required group names, no duplicates, unique valid UUIDs",
        set(REQUIRED_GROUPS) <= set(gnames) and len(gnames) == len(set(gnames)) and group_uuid_ok,
        f"{len(gnames)} groups: {', '.join(str(n) for n in gnames)}")
    extra_groups = sorted(set(gnames) - set(REQUIRED_GROUPS))
    add("Rig", "Only the six canonical groups are used (no unrecognised/misleading group names, no extra static groups)",
        not extra_groups and set(gnames) == set(REQUIRED_GROUPS), "extra: " + ", ".join(extra_groups) if extra_groups else "exactly 6")

    el_by_uuid = {e.get("uuid"): e for e in els}
    grp_by_uuid = {g.get("uuid"): g for g in grp_objs}

    referenced = []
    out_names = []
    out_errors = []
    group_cube_ids = {n: [] for n in gnames}

    def walk(node, parent=None):
        if isinstance(node, str):
            referenced.append(node)
            if parent is not None:
                group_cube_ids.setdefault(parent, []).append(node)
            return
        if not isinstance(node, dict):
            out_errors.append("non-object outliner node")
            return
        gu = node.get("uuid")
        g = grp_by_uuid.get(gu)
        nm = node.get("name")
        if g is None:
            out_errors.append(f"outliner group {nm!r} not in groups[]")
        else:
            if g.get("name") != nm:
                out_errors.append(f"outliner name {nm!r} != groups[] name {g.get('name')!r}")
            if g.get("origin") != node.get("origin"):
                out_errors.append(f"outliner origin mismatch for {nm!r}")
        if parent is not None:
            out_errors.append(f"nested group {nm!r} under {parent!r}")
        out_names.append(nm)
        for ch in (node.get("children") or []):
            walk(ch, nm)

    outliner = root.get("outliner") if isinstance(root.get("outliner"), list) else []
    for node in outliner:
        walk(node, None)
    add("Rig", "Outliner lists each group once, matching groups[] by UUID, name and origin",
        not out_errors and len(out_names) == len(gnames) and set(out_names) == set(gnames),
        "; ".join(out_errors[:4]) if out_errors else f"{len(out_names)} groups in outliner")

    ref_counter = collections.Counter(referenced)
    elem_ids = set(el_by_uuid)
    unknown_refs = sorted(set(referenced) - elem_ids)
    missing_refs = sorted(elem_ids - set(referenced))
    multi_refs = sorted(k for k, v in ref_counter.items() if v != 1)
    add("Rig", "Every cube is referenced in the outliner exactly once; no dangling or duplicate references",
        not unknown_refs and not missing_refs and not multi_refs,
        f"{len(elem_ids)} cubes, {len(referenced)} outliner refs" if not (unknown_refs or missing_refs or multi_refs)
        else f"unknown={len(unknown_refs)} missing={len(missing_refs)} multi={len(multi_refs)}")

    group_list_ok = True
    gl_bad = []
    for g in grp_objs:
        nm = g.get("name")
        declared = list(g.get("children") or [])
        actual = group_cube_ids.get(nm, [])
        if len(declared) != len(actual) or set(declared) != set(actual):
            group_list_ok = False
            gl_bad.append(f"{nm}: groups[] children differ from outliner")
    add("Rig", "groups[].children matches outliner membership for every group", group_list_ok,
        "; ".join(gl_bad) if gl_bad else "consistent")

    elem_group = {}
    for gname, ids in group_cube_ids.items():
        for cid in ids:
            elem_group.setdefault(cid, []).append(gname)
    single_group = all(len(v) == 1 for v in elem_group.values()) and len(elem_group) == len(el_by_uuid)
    add("Rig", "Each cube belongs to exactly one group (clothing/gear follows one body part)",
        single_group, f"{sum(1 for v in elem_group.values() if len(v) == 1)}/{len(el_by_uuid)} cubes assigned")
    group_counts = {g: len(group_cube_ids.get(g, [])) for g in REQUIRED_GROUPS}

    # --- pivots -------------------------------------------------------------------------
    hip = float(body["hip_y"])
    ttop = float(body["torso_top"])
    shx = float(body["shoulder_x"])
    legx = float(body["leg_x"])
    sy = round(ttop - 0.7, 4)
    expected = {
        "body": [0.0, round(hip, 4), 0.0],
        "head": [0.0, round(ttop, 4), 0.0],
        "arm_right": [round(shx, 4), sy, 0.0],
        "arm_left": [round(-shx, 4), sy, 0.0],
        "leg_right": [round(legx, 4), round(hip, 4), 0.0],
        "leg_left": [round(-legx, 4), round(hip, 4), 0.0],
    }
    pivot_labels = {
        "body": "body pivot = torso/hip pivot (0, hip_y, 0)",
        "head": "head pivot = neck (0, torso_top, 0)",
        "arm_right": "arm_right pivot = right shoulder (+shoulder_x, torso_top-0.7, 0)",
        "arm_left": "arm_left pivot = left shoulder (-shoulder_x, torso_top-0.7, 0)",
        "leg_right": "leg_right pivot = right hip (+leg_x, hip_y, 0)",
        "leg_left": "leg_left pivot = left hip (-leg_x, hip_y, 0)",
    }
    gmap = {g.get("name"): g for g in grp_objs}
    pivot_stats = {}
    for gname in REQUIRED_GROUPS:
        got = gmap.get(gname, {}).get("origin")
        exp = expected[gname]
        ok = (isinstance(got, list) and len(got) == 3 and all(_is_num(x) for x in got)
              and all(abs(float(got[i]) - exp[i]) <= 0.01 for i in range(3)))
        add("Rig", pivot_labels[gname], ok, f"origin {got}, expected {exp}")
        pivot_stats[gname] = got

    # --- group attachment rules (clothing / gear follows its body part) ------------------
    def gnames_for(gname):
        return [el_by_uuid[cid].get("name", "") for cid in group_cube_ids.get(gname, []) if cid in el_by_uuid]

    def all_names():
        return [(el_by_uuid[cid].get("name", ""), g) for g, ids in group_cube_ids.items() for cid in ids if cid in el_by_uuid]

    nmap = all_names()
    head_names = gnames_for("head")
    arm_r, arm_l = gnames_for("arm_right"), gnames_for("arm_left")
    leg_r, leg_l = gnames_for("leg_right"), gnames_for("leg_left")
    body_names = gnames_for("body")

    head_ok = all(n.startswith(HEAD_PREFIXES) for n in head_names) and \
        all(g == "head" for n, g in nmap if n.startswith(HEAD_PREFIXES))
    add("Rig", "Hair, headwear, masks and other head gear follow the head group", head_ok,
        f"head group: {len(head_names)} cubes ({sum(1 for n in head_names if n.startswith('hair'))} hair cubes)")
    arm_ok = all(n.startswith(ARM_PREFIXES) for n in arm_r + arm_l) and \
        all(g in ("arm_right", "arm_left") for n, g in nmap if n.startswith(ARM_PREFIXES)) and \
        all(n.endswith("_r") for n in arm_r) and all(n.endswith("_l") for n in arm_l)
    add("Rig", "Sleeves, cuffs, gloves and hands follow their arm group (right = _r, left = _l)", arm_ok,
        f"arm_right {len(arm_r)} cubes, arm_left {len(arm_l)} cubes")
    leg_ok = all(n.startswith(LEG_PREFIXES) for n in leg_r + leg_l) and \
        all(g in ("leg_right", "leg_left") for n, g in nmap if n.startswith(LEG_PREFIXES)) and \
        all(n.endswith("_r") for n in leg_r) and all(n.endswith("_l") for n in leg_l)
    add("Rig", "Trousers, boots, bare legs and fins follow their leg group (right = _r, left = _l)", leg_ok,
        f"leg_right {len(leg_r)} cubes, leg_left {len(leg_l)} cubes")
    body_ok = not any(n.startswith(HEAD_PREFIXES + ARM_PREFIXES + LEG_PREFIXES) for n in body_names)
    add("Rig", "Jackets, shirts, belts, skirts, packs and torso gear follow the body group", body_ok,
        f"body group: {len(body_names)} cubes")

    content_ok = (all(g > 0 for g in group_counts.values())
                  and "head" in head_names and any(n.startswith("hair") for n in head_names)
                  and any(n.startswith("upper_arm") for n in arm_r)
                  and any(n.startswith("upper_arm") for n in arm_l)
                  and any(n.startswith("hand") for n in arm_r) and any(n.startswith("hand") for n in arm_l)
                  and any(n.startswith(FOOT_PREFIXES) for n in leg_r) and any(n.startswith(FOOT_PREFIXES) for n in leg_l)
                  and "pelvis" in body_names and "torso_upper" in body_names)
    add("Rig", "Required content: head+hair, upper arm+hand, foot/fin and pelvis+torso cubes exist in their groups",
        content_ok, "groups: " + ", ".join(f"{k}={v}" for k, v in group_counts.items()))

    side_ok2 = True
    for gname, sign in (("arm_right", 1), ("leg_right", 1), ("arm_left", -1), ("leg_left", -1)):
        for cid in group_cube_ids.get(gname, []):
            e = el_by_uuid.get(cid)
            if e is None:
                continue
            frm, to = e.get("from"), e.get("to")
            if isinstance(frm, list) and isinstance(to, list) and len(frm) == 3 and len(to) == 3:
                cx = (float(frm[0]) + float(to[0])) / 2.0
                if cx * sign <= 0.0:
                    side_ok2 = False
    add("Rig", "Right arm/leg cubes sit on +X (character right); left arm/leg cubes sit on -X", side_ok2,
        "+X = character right, -X = character left")

    # --- stats / bounds -----------------------------------------------------------------
    mins, maxs = [1e9] * 3, [-1e9] * 3
    for e in els:
        try:
            inf = float(e.get("inflate", 0) or 0)
            for d in range(3):
                mins[d] = min(mins[d], float(e["from"][d]) - inf)
                maxs[d] = max(maxs[d], float(e["to"][d]) + inf)
        except Exception:  # noqa: BLE001
            pass
    raw0 = raw_list[0] if raw_list else None
    stats.update({
        "cubes": len(els), "faces": face_count, "elements": len(elements), "uuid_count": len(set(uuids)),
        "groups": group_counts, "pivots": pivot_stats, "expected_pivots": expected,
        "bounds": [round(v, 3) for v in mins + maxs],
        "width_px": round(maxs[0] - mins[0], 2), "height_px": round(maxs[1] - mins[1], 2),
        "depth_px": round(maxs[2] - mins[2], 2),
        "png_bytes": len(raw0) if raw0 else 0, "png_sha256": sha256_hex(raw0) if raw0 else "",
        "image_px": [img_w, img_h], "resolution": [rw, rh], "uv_pixels": int(sum(
            (int(f["uv"][2]) - int(f["uv"][0])) * (int(f["uv"][3]) - int(f["uv"][1]))
            for e in els for f in (e.get("faces") or {}).values()
            if isinstance(f, dict) and isinstance(f.get("uv"), list) and len(f["uv"]) == 4
            and all(_is_intlike(x) for x in f["uv"]))),
        "file_bytes": path.stat().st_size, "texture_entries": len(textures),
        "head_top": round(float(body.get("head_top", 0.0)), 3),
    })

    # --- loader mirror (Model.java accepted subset) -------------------------------------
    try:
        m = load_model(str(path))
        exp_quads = face_count
        stats.update({"quads": len(m["quads"]), "skipped": m["skipped"], "roles": list(m["roles"]),
                      "mirror_textures": len(m["textures"])})
        add("Loader mirror", "core.load_model (mirror of Model.java) parses the file", True,
            f"{len(m['quads'])} quads, {len(m['textures'])} embedded texture(s)")
        add("Loader mirror", "Zero unsupported/skipped elements", m["skipped"] == 0, f"skipped={m['skipped']}")
        add("Loader mirror", "Every cube face produced a render quad", len(m["quads"]) == exp_quads and exp_quads > 0,
            f"{len(m['quads'])}/{exp_quads} quads")
        add("Loader mirror", "All five poseable roles detected (head, arm_right, arm_left, leg_right, leg_left)",
            {"head", "arm_right", "arm_left", "leg_right", "leg_left"} <= set(m["roles"]), ", ".join(m["roles"]))
    except Exception as exc:  # noqa: BLE001
        stats.update({"quads": 0, "skipped": None, "roles": [], "mirror_textures": 0})
        add("Loader mirror", "core.load_model (mirror of Model.java) parses the file", False, f"{type(exc).__name__}: {exc}")

    passed = sum(1 for c in checks if c["ok"])
    return {"ok": passed == len(checks), "checks": checks, "stats": stats}


def _uuid_ok(s: str) -> bool:
    try:
        uuid.UUID(s)
        return True
    except Exception:  # noqa: BLE001
        return False


# ============================================================================ generation
def all_builders():
    out = {}
    for modname in MODULES:
        mod = importlib.import_module(modname)
        out.update(getattr(mod, "BUILDERS", {}))
    return out


def build_variant(asset_id: str, variant: str, fn, folder: Path):
    ch = fn()
    if ch.asset != asset_id or ch.variant != variant:
        raise RuntimeError(f"builder mismatch {asset_id}:{variant} produced {ch.asset}:{ch.variant}")
    bb = ch.to_bbmodel()
    text = json.dumps(bb, ensure_ascii=False)
    bb_path = folder / f"{variant}.bbmodel"
    bb_path.write_text(text, encoding="utf-8", newline="\n")
    # write the exact same PNG bytes that are embedded in the .bbmodel
    src = bb["textures"][0]["source"]
    raw = base64.b64decode(src.split(",", 1)[1])
    tex_dir = folder / "textures"
    tex_dir.mkdir(parents=True, exist_ok=True)
    png_path = tex_dir / f"{asset_id.lower()}_{variant}.png"
    png_path.write_bytes(raw)

    # previews
    prev_dir = folder / "previews"
    prev_dir.mkdir(parents=True, exist_ok=True)
    sc, cy = framing(ch)
    turn_items = []
    for vname, yaw, pitch in TURN_VIEWS:
        im = render_model(str(bb_path), yaw=yaw, pitch=pitch, width=VIEW_W, height=VIEW_H, scale=sc, center=(0, cy, 0))
        im = label(im, f"{asset_id} {ch.title}", f"{variant} - {vname} (neutral)")
        turn_items.append(im)
    turnaround = Image.new("RGB", (VIEW_W * len(turn_items), VIEW_H))
    for i, im in enumerate(turn_items):
        turnaround.paste(im, (i * VIEW_W, 0))
    turnaround_path = prev_dir / f"{variant}_turnaround.png"
    turnaround.save(turnaround_path, optimize=True)

    tp = render_model(str(bb_path), yaw=0, pitch=0, width=POSE_W, height=VIEW_H, scale=sc, pose="tpose",
                      center=(0, cy, 0))
    tp = label(tp, f"{asset_id} {ch.title}", f"{variant} - T-pose (in-game 'tpose' pose)")
    dp = render_model(str(bb_path), yaw=28, pitch=6, width=POSE_W, height=VIEW_H, scale=sc, pose="demo",
                      pose_fn=demo_pose, center=(0, cy, 0))
    dp = label(dp, f"{asset_id} {ch.title}", f"{variant} - demo stride pose (offline rig check)")
    posed = Image.new("RGB", (POSE_W * 2, VIEW_H))
    posed.paste(tp, (0, 0))
    posed.paste(dp, (POSE_W, 0))
    posed_path = prev_dir / f"{variant}_posed.png"
    posed.save(posed_path, optimize=True)

    return {
        "ch": ch, "bb_path": bb_path, "png_path": png_path, "raw": raw,
        "turnaround": turnaround_path, "posed": posed_path,
        "atlas_top": ch.atlas.top, "atlas_used": ch.atlas.used, "atlas_size": ch.atlas.size,
        "outfit": ch.meta.get("outfit", ""), "hairstyle": ch.meta.get("hairstyle", ""),
        "skin": ch.meta.get("skin", ""), "body": ch.meta["body"],
    }


# ============================================================================ docs: per asset
def write_asset_readme(asset, built, valids, in_game):
    aid = asset["id"]
    lines = [f"# {aid} - {asset['title']}", ""]
    if asset.get("provisional"):
        lines += ["> **PROVISIONAL ELEMENTS:** this asset contains clearly labelled provisional design choices "
                  "where Pilot references could not verify the details. See [REFERENCES.md](REFERENCES.md).", ""]
    in_all = bool(in_game) and all(
        in_game.get("variants", {}).get(f"{aid}:{v}", {}).get("loaded") and
        in_game.get("variants", {}).get(f"{aid}:{v}", {}).get("posed") for v in asset["variants"])
    in_game_ok = bool(in_game and in_game.get("status") == "Passed")
    status = "Awaiting review" if (in_all and in_game_ok) else "In progress"
    lines += [
        f"**Current status:** {status} &nbsp;|&nbsp; **Priority:** {asset['priority']} &nbsp;|&nbsp; "
        f"**Role:** {asset['role']} &nbsp;|&nbsp; **Research:** {asset['research']}",
        "",
        f"**Variants:** {', '.join('`' + v + '.bbmodel`' for v in asset['variants'])}",
        "",
    ]
    lines += [
        "Part of the 25-asset Supernatural character collection (31 variants total). "
        "Cube-only Blockbench 5.0 (`free`, `box_uv: true`) models with real embedded 256x256 PNG atlases, "
        "built for the fixed `supernatural-character-lab` loader (Minecraft Java 26.3 / Fabric).",
        "",
        "## Design summary",
        "",
    ]
    for v in asset["variants"]:
        b = built[v]
        lines += [
            f"### `{v}` - {b['ch'].title}",
            "",
            f"![{aid} {v} turnaround](previews/{v}_turnaround.png)",
            "",
            f"![{aid} {v} posed preview](previews/{v}_posed.png)",
            "",
            f"- **Hairstyle / head:** {b['hairstyle']}",
            f"- **Outfit:** {b['outfit']}",
            f"- **Skin tone:** `{b['skin']}`",
            f"- **Geometry:** {len(b['ch'].cubes)} cube elements; exactly six pose groups "
            "(`head`, `arm_right`, `arm_left`, `leg_right`, `leg_left`, `body`); shared rig convention across the collection.",
            "",
        ]
    lines += [
        "## Files in this folder",
        "",
        "| File | Purpose |",
        "| --- | --- |",
    ]
    for v in asset["variants"]:
        b = built[v]
        lines += [
            f"| `{v}.bbmodel` | Loadable model; embedded 256x256 PNG atlas (`data:image/png;base64,...`) |",
            f"| `textures/{b['png_path'].name}` | Editable PNG atlas, byte-identical to the embedded texture |",
            f"| `previews/{v}_turnaround.png` | Front / three-quarter / side / back neutral preview |",
            f"| `previews/{v}_posed.png` | T-pose (in-game pose) and offline demo stride pose |",
        ]
    lines += [
        "| `README.md` | This file |",
        "| `REFERENCES.md` | Reference basis, verified elements, uncertainties, licensing notes |",
        "| `VALIDATION.md` | Full automated check results and validation limitations |",
        "",
        "## Quality and validation summary",
        "",
        "| Variant | Cubes | Quads (loader) | Height | Atlas | JSON/geometry/rig checks | In-game |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for v in asset["variants"]:
        b, vr = built[v], valids[v]
        st = vr["stats"]
        ig = in_game.get("variants", {}).get(f"{aid}:{v}") if in_game else None
        if ig and ig.get("loaded") and ig.get("posed"):
            igs = "Passed - loaded + posed; evidence: " + ", ".join(ig.get("screenshots", []))
        elif ig and ig.get("loaded"):
            igs = "Loaded; pose pending"
        else:
            igs = "Pending / not yet run"
        checks = sum(1 for c in vr["checks"] if c["ok"])
        total = len(vr["checks"])
        lines.append(
            f"| `{v}` | {st.get('cubes', 0)} | {st.get('quads', 0)} | {st.get('height_px', 0):.2f} px "
            f"({st.get('height_px', 0) / 16.0:.2f} blocks) | {b['atlas_size']}x{b['atlas_size']} embedded PNG, "
            f"editable copy | {'PASS' if vr['ok'] else 'FAIL'} - {checks}/{total} | {igs} |")
    lines += [
        "",
        "## Read next",
        "",
        "- [REFERENCES.md](REFERENCES.md) - reference sources, what is verified, what is interpretive or provisional.",
        "- [VALIDATION.md](VALIDATION.md) - every automated check, pivots, texture hashes, and what was **not** run.",
        "- Collection documents at the models root: `../ASSET_INVENTORY.md`, `../STATUS_TRACKER.md`, "
        "`../VALIDATION_SUMMARY.md`, `../IN_GAME_VALIDATION.md`, `../UNRESOLVED_ISSUES.md`.",
        "",
        "## Important validation note",
        "",
        "Blockbench desktop is not installed in the build environment and was **not** run on these files. "
        "Validation covers strict JSON, Blockbench 5.0 root/schema rules, geometry, embedded PNG integrity, "
        "UV bounds, rig groups/pivots, the loader mirror (`Model.java` subset), offline rendered previews and "
        "the in-game showcase run recorded in `../IN_GAME_VALIDATION.md`. Open the model in Blockbench desktop "
        "for final editor validation before marking it Approved.",
        "",
        f"## Licensing",
        "",
        LICENSE_GENERAL + ((" " + asset.get("licensing", "")) if asset.get("licensing") else ""),
        "",
    ]
    (built["_folder"] / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


def write_asset_references(asset, built):
    aid = asset["id"]
    lines = [f"# References and Uncertainty - {aid}: {asset['title']}", ""]
    lines += [
        f"**Research status:** {asset['research']}  ",
        f"**Provisional design elements:** {'YES - clearly labelled below' if asset.get('provisional') else 'No (stylistic interpretation only)'}  ",
        f"**Documentation date:** {TODAY}",
        "",
    ]
    if asset.get("provisional"):
        lines += ["> **PROVISIONAL:** parts of this asset could not be verified against reliable Pilot references. "
                  "They are shipped as a clearly labelled provisional design so the collection is complete and "
                  "usable, and should be re-checked against high-resolution episode frames before final approval.", ""]
    lines += [
        "## Reference basis",
        "",
        "Research for this collection used the ASSETS.md brief, Supernatural Wiki (Fandom) page text, the Pilot "
        "transcript and wiki-hosted Pilot image references (reviewed as contact sheets during research). "
        "The research artefacts live outside the asset folders and are not redistributed. "
        "No third-party images or frames are stored in this folder.",
        "",
        "## Sources consulted (internal development only)",
        "",
    ]
    for key in asset["sources"]:
        label_, url = WIKI[key]
        lines.append(f"- [{label_}]({url})")
    lines += ["", "## Reference-grounded / verified elements", ""]
    lines += [f"- {x}" for x in asset["verified"]]
    lines += ["", "## Uncertainty, interpretation and provisional elements", ""]
    lines += [f"- {x}" for x in asset["uncertainties"]]
    if not asset["uncertainties"]:
        lines.append("- None flagged; remaining differences are normal cube-art stylisation.")
    lines += ["", "## Technical limitations affecting visual fidelity", ""]
    lines += [f"- {x}" for x in asset["limitations"]]
    lines += [
        "",
        "## What was not verified",
        "",
        "- No frame-by-frame high-definition episode capture was performed for this build; references were wiki text "
        "and wiki-hosted stills. Small costume details (stitching, logos, exact colour grading) are therefore stylised.",
        "- Actor likeness is not claimed; faces are original painted cube textures that aim for recognisable character "
        "silhouette, hair, age, build and palette.",
        "- These files were not opened in Blockbench desktop in this environment.",
        "",
        "## Licensing notes",
        "",
        LICENSE_GENERAL,
        "",
    ]
    if asset.get("licensing"):
        lines += [asset["licensing"], ""]
    (built["_folder"] / "REFERENCES.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


def write_asset_validation(asset, built, valids, in_game):
    aid = asset["id"]
    n_pass = sum(1 for v in asset["variants"] if valids[v]["ok"])
    total_checks = sum(len(valids[v]["checks"]) for v in asset["variants"])
    passed_checks = sum(sum(1 for c in valids[v]["checks"] if c["ok"]) for v in asset["variants"])
    overall = "PASS" if n_pass == len(asset["variants"]) else "FAIL"
    lines = [
        f"# Validation Report - {aid}: {asset['title']}",
        "",
        f"**Generated:** {TODAY}  ",
        f"**Overall offline result:** **{overall}** - {n_pass}/{len(asset['variants'])} variants passed; "
        f"{passed_checks}/{total_checks} individual checks passed.  ",
        "**Validator:** `tools/spchar/build.py::validate_model` - strict JSON parser, Blockbench 5.0 root/schema "
        "checks, geometry/texture/rig checks from ASSETS.md sections 4, 7 and 11, and `core.load_model`, which "
        "mirrors the accepted subset of `Model.java`.  ",
        "**Blockbench desktop:** **NOT RUN** (application unavailable in this environment; not claimed as passed).  ",
        "",
    ]
    for v in asset["variants"]:
        b, vr = built[v], valids[v]
        st = vr["stats"]
        okc = sum(1 for c in vr["checks"] if c["ok"])
        lines += [
            f"## Variant `{v}` - {v}.bbmodel",
            "",
            f"**Result: {'PASS' if vr['ok'] else 'FAIL'}** ({okc}/{len(vr['checks'])} checks)",
            "",
            "### File and texture facts",
            "",
            "| Property | Value |",
            "| --- | --- |",
            f"| Model file | `{v}.bbmodel` ({st.get('file_bytes', 0):,} bytes) |",
            f"| Editable atlas | `textures/{b['png_path'].name}` ({st.get('png_bytes', 0):,} bytes) |",
            f"| Embedded PNG | data URI, {st.get('png_bytes', 0):,} bytes, {st.get('image_px', [0, 0])[0]}x{st.get('image_px', [0, 0])[1]} px, fully opaque |",
            f"| PNG SHA-256 (embedded = editable) | `{st.get('png_sha256', '')}` |",
            f"| Resolution / UV size | {st.get('resolution', ['?', '?'])[0]} x {st.get('resolution', ['?', '?'])[1]} |",
            f"| Texture entries | {st.get('texture_entries', 0)} (all faces use index 0) |",
            f"| Cubes / cube faces | {st.get('cubes', 0)} cubes, {st.get('faces', 0)} faces |",
            f"| UUIDs | {st.get('uuid_count', 0)} unique element UUIDs + 6 unique group UUIDs, no overlap |",
            f"| Bounds (model px) | X {st.get('bounds', [0]*6)[0]:.2f}..{st.get('bounds', [0]*6)[3]:.2f}, "
            f"Y {st.get('bounds', [0]*6)[1]:.2f}..{st.get('bounds', [0]*6)[4]:.2f}, "
            f"Z {st.get('bounds', [0]*6)[2]:.2f}..{st.get('bounds', [0]*6)[5]:.2f} |",
            f"| Size | {st.get('width_px', 0):.2f} W x {st.get('depth_px', 0):.2f} D x {st.get('height_px', 0):.2f} H px "
            f"({st.get('height_px', 0) / 16.0:.2f} blocks tall); head_top {st.get('head_top', 0):.2f} px |",
            f"| Atlas usage | top {b['atlas_top']} px used of {b['atlas_size']} px; UV area sum {st.get('uv_pixels', 0):,} px^2 |",
            f"| Loader mirror | {st.get('quads', 0)} quads, skipped {st.get('skipped', 'n/a')}, textures {st.get('mirror_textures', 0)}, roles: {', '.join(st.get('roles') or [])} |",
            "",
            "### Groups and pivots",
            "",
            "| Group | Cubes | Actual origin | Expected pivot | Pivot check |",
            "| --- | --- | --- | --- | --- |",
        ]
        exp = st.get("expected_pivots", {})
        piv = st.get("pivots", {})
        for g in REQUIRED_GROUPS:
            got = piv.get(g)
            ex = exp.get(g)
            pivot_ok = (isinstance(got, list) and isinstance(ex, list)
                        and all(abs(float(got[i]) - ex[i]) <= 0.01 for i in range(3)))
            lines.append(f"| `{g}` | {st.get('groups', {}).get(g, 0)} | {got} | {ex} | {'PASS' if pivot_ok else 'FAIL'} |")
        lines += [
            "",
            "### Automated checks",
            "",
            "| # | Area | Check | Result | Detail |",
            "| --- | --- | --- | --- | --- |",
        ]
        for i, c in enumerate(vr["checks"], 1):
            lines.append(f"| {i} | {c['area']} | {md_cell(c['name'])} | {'PASS' if c['ok'] else 'FAIL'} | {md_cell(c['detail'])} |")
        ig = in_game.get("variants", {}).get(f"{aid}:{v}") if in_game else None
        lines += ["", "### Visual and in-game validation", ""]
        lines.append(f"- Offline previews generated: `previews/{v}_turnaround.png` (front, three-quarter, side, back) and "
                     f"`previews/{v}_posed.png` (T-pose + demo stride pose). Reviewed during generation for silhouette, "
                     "face, hair, clothing layers, orientation and obvious clipping.")
        if ig and ig.get("loaded") and ig.get("posed"):
            lines.append(f"- In-game: **PASSED** - loaded through the Character Lab showcase and posed via `/spchar pose`; "
                         f"see `../IN_GAME_VALIDATION.md` (evidence: {', '.join(ig.get('screenshots', []))}).")
        else:
            lines.append("- In-game: pending / not recorded for this variant. See `../IN_GAME_VALIDATION.md`.")
        lines += [""]

    lines += [
        "## Not performed / limitations of this report",
        "",
        "- **Blockbench desktop was not run.** No model in this folder is claimed to have passed Blockbench validation. "
        "The files follow the Blockbench 5.0 `free` JSON layout (meta, resolution, textures, elements, groups, outliner) "
        "and should open in Blockbench desktop, but that remains to be confirmed manually.",
        "- Visual review is an agent self-review of offline renders and in-game screenshots, not a human art-director "
        "sign-off. Actor likeness and frame-exact costume details are not verified.",
        "- The validator cannot execute Blockbench's own importer, so Blockbench-specific quirks (beyond the documented "
        "format) are not exercised here.",
        "- Z-fighting / clipping is checked by visual inspection of neutral, posed and in-game views only; no automated "
        "triangle-level clipping test exists for cubes.",
        "",
    ]
    (built["_folder"] / "VALIDATION.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


# ============================================================================ docs: master
def in_game_variant_rows(in_game, in_all):
    rows = []
    for v in in_all:
        ig = (in_game or {}).get("variants", {}).get(v)
        if ig and ig.get("loaded") and ig.get("posed"):
            rows.append("Passed")
        elif ig and ig.get("loaded"):
            rows.append("Loaded; pose pending")
        else:
            rows.append("Pending")
    return rows


def write_master_docs(all_built, all_valids, in_game):
    n_assets = len(ASSETS)
    n_variants = sum(len(a["variants"]) for a in ASSETS)
    total_checks = sum(len(v["checks"]) for byv in all_valids.values() for v in byv.values())
    passed_checks = sum(sum(1 for c in v["checks"] if c["ok"]) for byv in all_valids.values() for v in byv.values())
    all_ok = all(v["ok"] for byv in all_valids.values() for v in byv.values())
    total_cubes = sum(v["stats"].get("cubes", 0) for byv in all_valids.values() for v in byv.values())
    total_quads = sum(v["stats"].get("quads", 0) for byv in all_valids.values() for v in byv.values())
    total_tex = sum(v["stats"].get("png_bytes", 0) for byv in all_valids.values() for v in byv.values())
    in_game_passed = bool(in_game and in_game.get("status") == "Passed")
    all_in = in_game_passed and all(
        in_game.get("variants", {}).get(f"{a['id']}:{v}", {}).get("loaded") and
        in_game.get("variants", {}).get(f"{a['id']}:{v}", {}).get("posed")
        for a in ASSETS for v in a["variants"])
    status_now = "Awaiting review" if all_in else "In progress"

    assets_dir = MODELS
    # ------------------------------------------------------------------ ASSET_INVENTORY.md
    L = [
        "# Asset Inventory - Supernatural Character Collection (CHR-001 .. CHR-025)",
        "",
        f"**Generated:** {TODAY}  ",
        f"**Drop-in models folder:** `supernatural-character-lab/run/config/supernatural_character_lab/models/` "
        "(copy its contents, or this whole folder, into `<game folder>/config/supernatural_character_lab/models/`)  ",
        f"**Totals:** {n_assets} assets, **{n_variants} variants** (all independently loadable `.bbmodel` files), "
        f"{total_cubes:,} cube elements, {total_quads:,} render quads, {total_tex / 1024:.1f} KiB of embedded PNG atlas data.  ",
        f"**Offline validation:** {'ALL PASS' if all_ok else 'FAILURES PRESENT'} - {passed_checks}/{total_checks} checks.  ",
        f"**In-game validation:** {'PASSED for all variants' if all_in else ('partial / see IN_GAME_VALIDATION.md' if in_game else 'not recorded')}.  ",
        "**Blockbench desktop validation:** not run (application unavailable) - see `UNRESOLVED_ISSUES.md`.",
        "",
        "## Variant inventory",
        "",
        "| ID | Character | Variant | Model file | Cubes | Quads | Height px | Head top px | Atlas | Embedded PNG bytes | Editable PNG | JSON/rig validation | In-game |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for a in ASSETS:
        aid = a["id"]
        for v in a["variants"]:
            b = all_built[aid][v]
            st = all_valids[aid][v]["stats"]
            vr = all_valids[aid][v]
            ig = (in_game or {}).get("variants", {}).get(f"{aid}:{v}")
            ig_txt = ("Passed" if ig and ig.get("loaded") and ig.get("posed") else
                      ("Loaded" if ig and ig.get("loaded") else "Pending"))
            checks_ok = sum(1 for c in vr["checks"] if c["ok"])
            L.append(
                f"| {aid} | {md_cell(a['title'])} | `{v}` | `{aid}/{v}.bbmodel` | {st.get('cubes', 0)} | {st.get('quads', 0)} | "
                f"{st.get('height_px', 0):.2f} | {st.get('head_top', 0):.2f} | {b['atlas_size']}x{b['atlas_size']} | "
                f"{st.get('png_bytes', 0):,} | `textures/{b['png_path'].name}` | "
                f"{'PASS' if vr['ok'] else 'FAIL'} ({checks_ok}/{len(vr['checks'])}) | {ig_txt} |")
    L += [
        "",
        "## Per-asset folder contents",
        "",
        "Every `CHR-XXX/` folder contains:",
        "",
        "- `<variant>.bbmodel` for each required variant (embedded 256x256 PNG atlas, cube-only elements, six pose groups). "
        "Single-variant assets use `default.bbmodel`; multi-variant assets use the exact variant names required by ASSETS.md.",
        "- `textures/chr-xxx_<variant>.png` - editable PNG atlas, byte-identical to the embedded texture.",
        "- `previews/<variant>_turnaround.png` - front, three-quarter, side and back neutral views.",
        "- `previews/<variant>_posed.png` - T-pose (the in-game `tpose` pose) and an offline demo stride pose.",
        "- `README.md` (short asset guide), `REFERENCES.md` (reference basis, uncertainty/provisional labels, licensing), "
        "`VALIDATION.md` (full validation report for every variant).",
        "",
        "## Collection documents",
        "",
        "| Document | Contents |",
        "| --- | --- |",
        "| `STATUS_TRACKER.md` | 25-asset tracker with research, model, texture, rig, JSON, Blockbench and in-game columns |",
        "| `VALIDATION_SUMMARY.md` | Aggregate validation results, Blockbench limitation, in-game summary |",
        "| `IN_GAME_VALIDATION.md` | Character Lab gametest evidence, screenshots list, per-variant load/pose results |",
        "| `UNRESOLVED_ISSUES.md` | Known limitations, provisional designs and actions required before final approval |",
        "",
        "A copy of the four master documents, this inventory and the in-game screenshots is kept in "
        "`E:/The Supernatural Project/deliverables/`.",
        "",
    ]
    inv_text = "\n".join(L)

    # ------------------------------------------------------------------ STATUS_TRACKER.md
    T = [
        "# Character Status Tracker - CHR-001 .. CHR-025",
        "",
        f"**Last updated:** {TODAY}",
        "",
        "**Allowed statuses (ASSETS.md section 12):** Not started | Researching | In progress | Awaiting review | "
        "Approved | Blocked | Deferred",
        "",
        "- **Approved** is only used after an asset has been created, reviewed and passed **all applicable tests**. "
        "Blockbench desktop validation was not available in this environment, so no asset is marked Approved; "
        "all assets that passed creation, offline validation, preview review and in-game load/pose checks are "
        "**Awaiting review**.",
        "- In-game validation was performed with the existing Character Lab mod via `./gradlew.bat runClientGameTest` "
        "(see `IN_GAME_VALIDATION.md`). No loader files were modified.",
        "- Blockbench validation column: **Not run** for every asset (desktop application unavailable; offline schema "
        "checks passed but are not a substitute).",
        "",
        "| ID | Name | Variants | Research status | Model status | Texture status | Rig status | JSON validation | Blockbench validation | In-game validation | Known issues | Completion criteria | Current status |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for a in ASSETS:
        aid = a["id"]
        variants = a["variants"]
        cubes = [all_valids[aid][v]["stats"].get("cubes", 0) for v in variants]
        all_v_ok = all(all_valids[aid][v]["ok"] for v in variants)
        checks_ok = sum(sum(1 for c in all_valids[aid][v]["checks"] if c["ok"]) for v in variants)
        checks_tot = sum(len(all_valids[aid][v]["checks"]) for v in variants)
        ig_rows = in_game_variant_rows(in_game, [f"{aid}:{v}" for v in variants])
        ig_all_ok = all(r == "Passed" for r in ig_rows)
        ig_txt = ("Passed - loaded and posed in Character Lab" if ig_all_ok else
                  ("Partial - " + ", ".join(f"{v}: {r}" for v, r in zip(variants, ig_rows)) if any(r != "Pending" for r in ig_rows) else "Pending"))
        known = []
        if a.get("provisional"):
            known.append("Provisional design element(s) - see REFERENCES.md")
        else:
            known.append("Interpretive cube-art / likeness stylisation - see REFERENCES.md")
        known.append("Blockbench desktop not run")
        if any(x for x in a["limitations"]):
            known.append("Cube-only / loader rendering limits (see VALIDATION.md)")
        crit = ("Created + offline schema/loader checks + preview review + in-game load/pose passed; "
                "manual art review and Blockbench desktop open still required for Approved")
        cstatus = "Awaiting review" if (all_v_ok and ig_all_ok) else "In progress"
        T.append(
            f"| {aid} | {md_cell(a['title'])} | {', '.join('`' + v + '`' for v in variants)} | {md_cell(a['research'])} | "
            f"Complete - {len(variants)} variant(s), cubes {'/'.join(str(c) for c in cubes)} | "
            f"Complete - {len(variants)} embedded 256x256 PNG + editable PNG copy | "
            f"Complete - 6 groups, pivots and attachment checks passed | "
            f"{'PASS' if all_v_ok else 'FAIL'} - {checks_ok}/{checks_tot} checks | "
            f"Not run - desktop app unavailable; offline format checks passed | {ig_txt} | "
            f"{md_cell('; '.join(known))} | {md_cell(crit)} | **{cstatus}** |")
    T += [
        "",
        "## Tracker notes",
        "",
        "- `Research status` reflects what was verified from the internal research notes; where a clothing or costume "
        "detail could not be verified, the asset is labelled provisional in its `REFERENCES.md` / `README.md`.",
        "- `Model status`, `Texture status` and `Rig status` are 'Complete' for all 25 assets in the sense that all "
        "required variants exist and pass the offline checks. This is not the same as art-direction approval.",
        "- `Known issues` lists only headline items; exact limitations and uncertainties are in each asset's "
        "`REFERENCES.md` and `VALIDATION.md` and in `UNRESOLVED_ISSUES.md`.",
        "- Current status changes from `In progress` to `Awaiting review` only when every variant passed in-game load "
        "and pose checks. `Approved` is intentionally not used.",
        "",
    ]
    tracker_text = "\n".join(T)

    # ------------------------------------------------------------------ VALIDATION_SUMMARY.md
    ig_text = ("**PASSED** - all 31 variants loaded through the Character Lab and responded to `/spchar pose` "
               "(see `IN_GAME_VALIDATION.md`)." if all_in else
               ("Recorded, but not all variants are marked loaded+posed - see `IN_GAME_VALIDATION.md`." if in_game
                else "Not yet recorded. Run the Character Lab gametest and update `tools/spchar/in_game_results.json`."))
    V = [
        "# Validation Summary - Supernatural Character Collection",
        "",
        f"**Generated:** {TODAY}  ",
        f"**Scope:** {n_assets} assets, {n_variants} variants  ",
        f"**Offline automated validation:** **{'PASS' if all_ok else 'FAIL'}** - {passed_checks}/{total_checks} checks "
        f"across {n_variants} models  ",
        f"**In-game validation:** {ig_text}  ",
        "**Blockbench desktop validation:** **NOT RUN** - 0 of 31 variants have been opened in Blockbench desktop. "
        "Offline Blockbench 5.0 schema/format checks passed for all 31, but this is not the same as Blockbench validation.",
        "",
        "## 1. Automated offline validation (31 variants)",
        "",
        "| Area | What was checked | Result |",
        "| --- | --- | --- |",
        f"| JSON / root | Strict JSON, required root properties (`meta`, `name`, `resolution`, `textures`, `elements`, `groups`, `outliner`), exact meta block, square resolution, variant naming | PASS - {n_variants}/{n_variants} |",
        f"| Geometry | Cube-only elements, supported fields, unique valid UUIDs, finite positive-volume coordinates, rotation/inflate, all six faces per cube, no per-vertex UVs | PASS - {n_variants}/{n_variants} |",
        f"| Texture | Embedded PNG data URIs only, valid base64, real decodable PNGs, 256x256 opaque atlases, pixels match resolution/UV size, editable PNG byte-identical, all UV rectangles in bounds | PASS - {n_variants}/{n_variants} |",
        f"| Rig | Exactly the six required groups, unique group UUIDs, outliner matches groups, every cube referenced once, each cube in one group, pivots equal neck/shoulder/hip/torso joints | PASS - {n_variants}/{n_variants} |",
        f"| Attachment | Hair/headwear/masks follow `head`; sleeves/cuffs/gloves/hands follow arms; trousers/boots/fins follow legs; jackets/belts/skirts/packs follow `body`; right = +X/_r, left = -X/_l | PASS - {n_variants}/{n_variants} |",
        f"| Loader mirror | `core.load_model` (mirror of `Model.java`): parses, zero skipped elements, all cube faces become quads, all five poseable roles detected | PASS - {n_variants}/{n_variants} |",
        f"| File / editable sources | 31 `.bbmodel` files, 31 editable PNG atlases, byte-identical embedded PNG, deterministic or seeded generation | PASS - {n_variants}/{n_variants} |",
        "",
        f"Totals: {total_cubes:,} cube elements, {total_quads:,} render quads, {total_tex / 1024:.1f} KiB embedded PNG data. "
        f"Per-check tables are in each asset's `VALIDATION.md`; the per-variant check count and result are in `ASSET_INVENTORY.md`.",
        "",
        "## 2. Blockbench validation summary",
        "",
        "| Item | Result |",
        "| --- | --- |",
        "| Models opened and validated in Blockbench desktop | **0 of 31 variants validated - NOT RUN** |",
        "| Reason | Blockbench desktop is not installed in this environment and no supported headless/CLI Blockbench validator was available. |",
        "| Offline Blockbench-format conformance (not a substitute) | PASS - 31/31: `meta` = `{format_version: 5.0, model_format: free, box_uv: true}`; valid root properties; groups with origins; outliner embedding cube UUIDs; embedded base64 PNG textures; cube elements with per-face pixel UVs. |",
        "| Required follow-up | Open each `CHR-XXX/<variant>.bbmodel` in Blockbench desktop, confirm it loads without repair dialogs, groups/pivots are intact, texture is visible, and optionally re-save. Only then record Blockbench validation as passed. |",
        "",
        "No claim is made that any file was opened in Blockbench desktop.",
        "",
        "## 3. In-game validation summary (Character Lab, Minecraft Java 26.3 / Fabric)",
        "",
        "| Item | Result |",
        "| --- | --- |",
        f"| Mod used | Existing `supernatural-character-lab` Fabric mod (`build/libs`), loader files `Model.java`, `Slots.java`, `PreviewRenderer.java` untouched |",
        f"| Variants loaded in showcase | {'31 / 31' if all_in else 'see IN_GAME_VALIDATION.md'} |",
        f"| Variants posed with `/spchar pose <id> tpose` | {'31 / 31' if all_in else 'see IN_GAME_VALIDATION.md'} |",
        f"| Texture display, orientation, missing faces, obvious clipping | {'Checked in showcase, overview, per-row idle and per-row T-pose screenshots - no loader errors' if all_in else 'see IN_GAME_VALIDATION.md'} |",
        f"| Details and evidence screenshots | `IN_GAME_VALIDATION.md`, `deliverables/in_game/screenshots/` |",
        "",
        "## 4. Visual validation summary",
        "",
        "- 31/31 variants have a four-view neutral turnaround and a two-panel posed preview in their `previews/` folder.",
        "- Offline previews were reviewed during generation for silhouette, face detail, hairstyle, clothing layers, "
        "palette and obvious clipping.",
        "- In-game screenshots were reviewed for load, texture correctness, orientation, posing and obvious visual defects.",
        "- Human art-direction review and actor-likeness sign-off remain open (all assets are `Awaiting review`).",
        "",
        "## 5. Per-asset validation reports",
        "",
        "| ID | Asset | Variants | Offline checks | Result | Report |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for a in ASSETS:
        aid = a["id"]
        co = sum(sum(1 for c in all_valids[aid][v]["checks"] if c["ok"]) for v in a["variants"])
        ct = sum(len(all_valids[aid][v]["checks"]) for v in a["variants"])
        ok = all(all_valids[aid][v]["ok"] for v in a["variants"])
        V.append(f"| {aid} | {md_cell(a['title'])} | {', '.join('`' + v + '`' for v in a['variants'])} | {co}/{ct} | "
                 f"{'PASS' if ok else 'FAIL'} | `{aid}/VALIDATION.md` |")
    V += [
        "",
        "## 6. Note on validation honesty",
        "",
        "Offline validation is strong evidence of structural and loader correctness, and the in-game run proves the "
        "models load, texture, orient and pose in the actual Character Lab. It does not replace opening the files in "
        "Blockbench desktop, nor human art review. Those two items are deliberately left open in the tracker.",
        "",
    ]
    val_summary_text = "\n".join(V)

    # ------------------------------------------------------------------ IN_GAME_VALIDATION.md
    if in_game:
        G = [
            "# In-Game Validation - Character Lab Showcase Run",
            "",
            f"**Status:** **{in_game.get('status', 'Unknown')}**  ",
            f"**Run date:** {in_game.get('run_date', TODAY)}  ",
            f"**Mod:** existing `supernatural-character-lab` Fabric mod, Minecraft Java 26.3; "
            "`Model.java`, `Slots.java` and `PreviewRenderer.java` were not modified.  ",
            f"**Command:** `{in_game.get('command', '.\\\\gradlew.bat runClientGameTest --console=plain')}` "
            "(from `supernatural-character-lab/`)  ",
            "**Models under test:** `supernatural-character-lab/run/config/supernatural_character_lab/models/CHR-001..025/` "
            "(the canonical drop-in folder). Gradle recreates the gametest run directory on every run, so "
            "`LabTest.copyCollection` copies these 31 `.bbmodel` files into "
            "`build/run/clientGameTest/config/supernatural_character_lab/models/` at the start of the test, "
            "where the unmodified mod reads them through `Slots.ROOT`.",
            "",
            "## Summary",
            "",
            in_game.get("summary", ""),
            "",
            "## Log check",
            "",
            in_game.get("log_check", ""),
            "",
            "## Evidence screenshots",
            "",
            "| Screenshot | What it shows |",
            "| --- | --- |",
        ]
        for s in in_game.get("screenshots", []):
            G.append(f"| `in_game/screenshots/{s['file']}` | {md_cell(s['note'])} |")
        G += [
            "",
            "The raw screenshots are in `deliverables/in_game/screenshots/` and in "
            "`supernatural-character-lab/build/run/clientGameTest/screenshots/`. The gametest is "
            "`supernatural-character-lab/src/gametest/java/dev/supernatural/lab/test/LabTest.java`.",
            "",
            "## Per-variant results",
            "",
            "| ID | Variant | Loaded | Posed (`tpose`) | Evidence rows | Notes |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        for a in ASSETS:
            for v in a["variants"]:
                key = f"{a['id']}:{v}"
                ig = in_game.get("variants", {}).get(key, {})
                G.append(f"| {a['id']} | `{v}` | {'PASS' if ig.get('loaded') else 'FAIL/PENDING'} | "
                         f"{'PASS' if ig.get('posed') else 'FAIL/PENDING'} | {md_cell(', '.join(ig.get('screenshots', [])))} | "
                         f"{md_cell(ig.get('notes', ''))} |")
        G += [
            "",
            "## What was exercised in-game",
            "",
            "- The real mod loaded each file from its normal config folder via the client renderer (not a separate viewer). "
            "`LabTest.java` (gametest source only) copies the canonical `.bbmodel` files into the ephemeral gametest "
            "config at test start; `Model.java`, `Slots.java`, `Lab.java` and `PreviewRenderer.java` are unchanged.",
            "- Probe checker cube: a single 16x16 checker-textured cube (`test_cube`, written by the test) was rendered "
            "through the same loader first to confirm embedded PNG + UV + rotation handling. The probe entity and its "
            "file are then deleted and `/spchar reload` is run, so the probe is not counted as an asset variant and "
            "does not appear in the showcase.",
            "- `/spchar list` and `/spchar info <ID>` for all 25 IDs: every one of the 31 real variants reported "
            "`unsupported elements: 0`, `embedded textures: 1`, `posable parts: arm_left, arm_right, head, leg_left, "
            "leg_right` and `status: loads, awaiting your review`.",
            "- `/spchar showcase`: spawned all 31 real variants in the four-row showcase grid (9 + 9 + 9 + 4). The "
            "`showcase` screenshot captures the grid from the default ground vantage (pitch 15) and "
            "`showcase_overview` captures the whole grid from a raised, backed-off viewpoint (+4 up, -4 back, pitch 22).",
            "- Close-up idle screenshots (`row1_idle` .. `row6_idle`): every variant spawned at 4.6 blocks from the "
            "camera, facing it, in six rows ordered like the collection (6 / 6 / 6 / 5 / 6 / 2 variants). Models appear "
            "left to right in the same order as the `Evidence rows` column.",
            "- Close-up T-pose screenshots (`rowN_tpose...`): after `/spchar pose <ID> tpose`, every variant is re-posed "
            "through the existing command and photographed in batches of at most three at wider spacing, so horizontal "
            "arms never overlap between characters. This checks that the six groups pivot in-game (arms horizontal, "
            "clothing and gear following their body part).",
            "- Note: the loader supports only `idle` and `tpose` poses; no extra joints or poses were added or claimed.",
            "",
            "## Notes and remaining in-game limitations",
            "",
            "- Screenshots are rendered at the default gametest window size (854x480) with the HUD visible. Idle rows "
            "use 1.6-block spacing (2.2 for the two-model row) at a 4.6-block viewing distance; T-pose batches use "
            "2.2-block spacing. Camera pitch is 5 degrees for the close-ups.",
            "- The close-ups show the front of each model. Back and side details were reviewed in the offline "
            "turnarounds and, where visible, in the showcase grid; no dedicated in-game back-view screenshots were taken.",
            "- \"No clipping\" is judged by eye from idle and T-pose views; extreme custom poses are not possible with the "
            "existing loader (only `idle` and `tpose`).",
            "- Blockbench desktop validation is still not run; in-game validation does not replace it.",
            "",
        ]
        if in_game.get("unresolved"):
            G += ["## In-game observations carried to unresolved issues", ""] + [f"- {x}" for x in in_game["unresolved"]] + [""]
        ingame_text = "\n".join(G)
    else:
        ingame_text = "\n".join([
            "# In-Game Validation - Character Lab Showcase Run",
            "",
            "**Status:** PENDING - no Character Lab gametest result has been recorded yet.",
            "",
            "Run `./gradlew.bat runClientGameTest --console=plain` in `supernatural-character-lab/` with the models in "
            "the canonical drop-in folder and `LabTest.java` in place; review screenshots and `latest.log`; then write "
            "`tools/spchar/in_game_results.json` and rebuild the documentation.",
            "",
        ])

    # ------------------------------------------------------------------ UNRESOLVED_ISSUES.md
    provisional = [a for a in ASSETS if a.get("provisional")]
    U = [
        "# Unresolved Issues and Follow-up Actions",
        "",
        f"**Generated:** {TODAY}  ",
        "**Collection state:** all 25 assets (31 variants) exist, pass the offline validator and were exercised in the "
        "in-game Character Lab run where recorded below. They are **not** marked Approved; the items below are the "
        "reasons and the follow-up required before final sign-off.",
        "",
        "## 1. Blockbench desktop validation has not been run (blocking for 'Approved')",
        "",
        "- **Issue:** ASSETS.md requires the model to open in Blockbench and asks for a Blockbench validation summary. "
        "Blockbench desktop is not installed in this environment and no supported headless validator was available.",
        "- **Current mitigation:** strict JSON parsing, Blockbench 5.0 `free` format root/schema checks, full geometry / "
        "texture / rig validation and the `Model.java` loader mirror all pass (see `VALIDATION_SUMMARY.md`).",
        "- **Action required:** open each `CHR-XXX/<variant>.bbmodel` in Blockbench desktop. Confirm no import errors, "
        "six groups with pivots, visible embedded texture, and a correct front view. Record results in "
        "`STATUS_TRACKER.md`; only then may an asset move from `Awaiting review` to `Approved`.",
        "- **Affected:** all 25 assets / 31 variants. **Claim status:** Blockbench validation is NOT claimed.",
        "",
        "## 2. Provisional designs awaiting reference confirmation",
        "",
    ]
    for a in provisional:
        U.append(f"- **{a['id']} {a['title']}:** " + next((x for x in a["uncertainties"] if "PROVISIONAL" in x), a["uncertainties"][0]))
    U += [
        "",
        "These are labelled PROVISIONAL in the model metadata (`outfit`), README, REFERENCES and tracker. Replace with "
        "reference-verified designs once reliable Pilot frames are available; the rest of the technical pipeline can stay unchanged.",
        "",
        "## 3. Interpretive designs that are not flagged provisional but are not frame-exact",
        "",
        "- **CHR-003 John Winchester:** duster coat + henley are an interpretive practical-hunter outfit; John is only briefly seen in the Pilot flashback.",
        "- **CHR-018 The Demon:** human-host representation and yellow eyes are reference-grounded, but the black jacket/shirt wardrobe is interpretive.",
        "- **CHR-020 / 021 / 022 emergency personnel:** generic background roles; faces, badge shapes and exact equipment layouts are original designs without real-world department insignia.",
        "- **CHR-023 civilians:** original background residents, not named Pilot characters.",
        "- **CHR-024 divers:** 'two male sheriff's divers' is verified; wetsuit stripe colours, mask styles, snorkels, fin and tank colours are interpretive but intentionally distinct.",
        "- **CHR-025 clerk variants:** the motel clerk is the Pilot character; the hotel clerk is an original design required by the brief. The cardigan outfit and the hotel clerk's shirt/tie are interpretive.",
        "- **CHR-005 / 006 child and infant clothing:** colours, stripe/duck motifs and onesie print are stylised readings of brief Pilot flashback visibility.",
    ]
    U += [
        "",
        "## 4. Actor likeness and art-direction review",
        "",
        "- Faces are original painted cube textures with small 3D nose/ear geometry; they convey age, build, hair, palette and expression but are not portraits.",
        "- Human art-direction review is still pending; all assets are therefore `Awaiting review` even where every automated and in-game check passed.",
        "",
        "## 5. Fixed-loader rendering limitations (no loader changes made)",
        "",
        "- **Ghost translucency / glow (CHR-009, CHR-019):** the loader renders with `entityCutout` and opaque atlases; alpha-blended translucency, ghost glow or wet highlights are unavailable. Ghostliness is represented only by pale desaturated palettes, dark sockets, wet hair strands and ragged dress geometry/texture. Adding effects would require loader changes, which are out of scope.",
        "- **Emissive / metallic / transparent materials:** not supported. Yellow demon eyes, badges, reflective stripes, radio LEDs and dive-mask lenses are painted values, not emissive or transparent surfaces.",
        "- **Pose set:** the loader exposes only `idle` and `tpose` and poses only the six canonical groups. The offline 'demo stride' preview uses an offline-only pose function and is not claimable in-game. Extra joints (fingers, elbows, knees, jaw, cloth, tank hoses) are not independently poseable.",
        "- **Cloth and equipment are rigid cubes:** skirts, coat tails, cardigan fronts, tank and hoses are attached to their body group and do not simulate secondary motion; extreme poses can produce intersections (e.g. long skirts vs. legs, pendant vs. head pitch).",
        "",
        "## 6. Texture atlas resolution (256x256 vs. 64x64 default)",
        "",
        "- ASSETS.md uses 64x64 as the default and allows larger resolutions when the loader supports them and extra detail is justified. The loader reads `resolution` and `uv_width`/`uv_height`; all 31 atlases are 256x256 opaque PNGs with per-face painted patches (faces, hair, fabric, leather, stitching, badges, prints).",
        "- If a strict 64x64 maximum is required later, the generator must be re-tuned (texture scale 1.0 -> 0.25 or fewer patches); detail will drop. This is a conscious, documented trade-off, not an oversight.",
        "",
        "## 7. Minor visual notes from review (non-blocking)",
        "",
        "- **CHR-022 Paramedic:** the chest Star-of-Life patch is small and reads blocky at 256 px; the back emblem is clearer.",
        "- **CHR-020 Firefighter:** cube-built helmet dome reads slightly shallow from some angles (rear brim and gold shield still make it recognisable).",
        "- **CHR-023 female_01:** the beige cardigan back is visible beneath the auburn bob from the rear, as designed for an open cardigan.",
        "- **CHR-024 divers:** masks cover the eye region, reducing face visibility compared with other assets.",
        "- **CHR-012 Amy Hein:** the pentagram pendant follows the torso group, not the head/neck; head pitch can visually overlap it.",
        "- **CHR-019 child_b:** floor-length skirt hides the legs in normal views and may intersect them in extreme leg poses.",
        "",
        "## 8. Licensing and public distribution",
        "",
        "- Supernatural characters and the Pilot are third-party intellectual property (Warner Bros. Television and related rights holders). These fan-made original assets are suitable for the private/internal project; public distribution needs a rights review.",
        "- **CHR-007 Jessica Moore:** the cropped tee has a simplified original block-art motif referencing The Smurfs (trademark of IMPS / Peyo). Review before public distribution.",
        "- **CHR-002 Sam Winchester / other tees:** any chest graphics are original abstract patterns; no third-party artwork is copied.",
        "- No third-party reference images, episode frames, models or textures are bundled in the asset folders; all cube geometry and textures were generated procedurally for this project.",
        "",
        "## 9. In-game validation scope",
        "",
    ]
    if in_game and in_game.get("status") == "Passed":
        U += [
            "- Verified in the actual mod: all 31 variants load, texture, render with correct orientation, and respond to `tpose`; no 'Could not load' errors were logged.",
            "- Not verified in-game: custom poses beyond `idle`/`tpose`, dynamic motion (walk/run/attack animations do not exist in the Character Lab), extreme-angle clipping, and performance with large numbers of entities spawned at once.",
            "- Scope of the evidence: 20 screenshots (probe, default showcase, raised overview, six idle close-up rows and eleven T-pose close-up batches) at 854x480 with HUD visible. The specific observations below are carried over from the screenshot review:",
        ]
        if in_game.get("unresolved"):
            U += [f"  - {x}" for x in in_game["unresolved"]]
    else:
        U += ["- In-game gametest results have not yet been recorded; see `IN_GAME_VALIDATION.md`."]
    U += [
        "",
        "## 10. Summary of follow-up actions",
        "",
        "1. Open all 31 `.bbmodel` files in Blockbench desktop and record pass/fail (blocks `Approved`).",
        "2. Confirm or replace provisional designs for CHR-008, CHR-013, CHR-017 against high-resolution Pilot frames.",
        "3. Human art review of all 25 assets (likeness, costume accuracy, palette) and any requested polish.",
        "4. Decide whether 256x256 atlases are acceptable or a strict 64x64 budget is needed.",
        "5. Legal/trademark review before any public distribution (Supernatural IP, Smurfs motif).",
        "6. Re-run `tools/spchar/build.py`, sync into the game folder and re-run the gametest after any change.",
        "",
    ]
    unresolved_text = "\n".join(U)

    # ------------------------------------------------------------------ deliverables/README.md
    R = [
        "# Supernatural Character Collection - Deliverables",
        "",
        f"**Generated:** {TODAY}  ",
        f"**Scope:** 25 character assets (CHR-001 .. CHR-025), **{n_variants} variants**, cube-only Blockbench `.bbmodel` "
        "files with real embedded PNG atlases for Minecraft Java 26.3 / Fabric (`supernatural-character-lab`).",
        "",
        "## Where the drop-in models are",
        "",
        "The ready-to-use models folder is:",
        "",
        "```",
        "supernatural-character-lab/run/config/supernatural_character_lab/models/",
        "```",
        "",
        "Copy `CHR-001` .. `CHR-025` from there into `<game folder>/config/supernatural_character_lab/models/` "
        "(overwrite the empty slot folders). The Character Lab gametest copied exactly these `.bbmodel` files into "
        "its run folder and loaded them through the unmodified mod.",
        "",
        "## Deliverables checklist (ASSETS.md section 14)",
        "",
        "| # | Requirement | Where |",
        "| --- | --- | --- |",
        f"| 1 | All 25 character folders | `supernatural-character-lab/run/config/supernatural_character_lab/models/CHR-001..025/` |",
        f"| 2 | All required `.bbmodel` files | 31 files, one per variant, in the same folders |",
        "| 3 | All required variants | CHR-019 `child_a`/`child_b`; CHR-023 `male_01`/`female_01`/`male_02`/`female_02`; CHR-024 `diver_a`/`diver_b`; CHR-025 `motel_clerk`/`hotel_clerk`; all others `default` |",
        "| 4 | Real embedded PNG texture data | `textures[0].source = data:image/png;base64,...` in every `.bbmodel` (256x256 opaque PNG) |",
        "| 5 | Editable PNG source textures | `CHR-XXX/textures/chr-xxx_<variant>.png`, byte-identical to the embedded PNG |",
        "| 6 | Consistent poseable group structure | `head`, `arm_right`, `arm_left`, `leg_right`, `leg_left`, `body` in every variant; pivots validated |",
        "| 7 | Preview images | `CHR-XXX/previews/<variant>_turnaround.png` and `<variant>_posed.png` |",
        "| 8 | Complete asset inventory | `ASSET_INVENTORY.md` |",
        "| 9 | Validation report for every model | `CHR-XXX/VALIDATION.md` (one per asset, covering all 31 variants) + `VALIDATION_SUMMARY.md` + `deliverables/` copies |",
        "| 10 | List of unresolved issues | `UNRESOLVED_ISSUES.md` |",
        "| 11 | Blockbench validation summary | `VALIDATION_SUMMARY.md` section 2 - **not run; 0/31 validated in Blockbench desktop (not claimed)** |",
        "| 12 | In-game validation summary | `IN_GAME_VALIDATION.md` + `in_game/screenshots/` |",
        "",
        "## Status at a glance",
        "",
        f"- Offline automated validation: **{'PASS' if all_ok else 'FAIL'}** - {passed_checks}/{total_checks} checks across 31 variants.",
        f"- In-game Character Lab validation: **{'PASSED - 31/31 loaded and posed' if all_in else 'see IN_GAME_VALIDATION.md'}**.",
        "- Blockbench desktop validation: **NOT RUN** (not installed / no supported headless validator) - offline format checks pass, but this is not a Blockbench pass.",
        "- Tracker status: **Awaiting review** for assets that passed everything available; none are marked **Approved** until manual review and Blockbench desktop opening are recorded.",
        "",
        "## Documents in this folder",
        "",
        "| File | Contents |",
        "| --- | --- |",
        "| `ASSET_INVENTORY.md` | Every asset/variant, cube and quad counts, sizes, atlases, validation and in-game status |",
        "| `STATUS_TRACKER.md` | 25-asset tracker with all required columns and allowed statuses |",
        "| `VALIDATION_SUMMARY.md` | Aggregate offline, Blockbench (not run) and in-game summaries, per-asset links |",
        "| `IN_GAME_VALIDATION.md` | Character Lab gametest evidence and per-variant load/pose results |",
        "| `UNRESOLVED_ISSUES.md` | Open items, provisional designs and follow-up actions |",
        "| `in_game/screenshots/` | Copies of the gametest screenshots (showcase, overview, close-up idle and T-pose rows) |",
        "",
        "## How the assets were produced",
        "",
        "- Original procedural generator under `tools/spchar/` (Python + numpy + Pillow): `build.py` exports models, "
        "atlases, previews, validation and documentation; `render.py` produces offline previews that mirror the mod's "
        "camera/UV/pose semantics; `in_game_results.json` records the reviewed gametest run.",
        "- Rebuild everything with `python tools/spchar/build.py` from the project root.",
        "- The existing loader files (`Model.java`, `Slots.java`, `PreviewRenderer.java`) were inspected and left unmodified.",
        "",
    ]
    readme_text = "\n".join(R)

    docs = {
        "ASSET_INVENTORY.md": inv_text,
        "STATUS_TRACKER.md": tracker_text,
        "VALIDATION_SUMMARY.md": val_summary_text,
        "IN_GAME_VALIDATION.md": ingame_text,
        "UNRESOLVED_ISSUES.md": unresolved_text,
    }
    for name, text in docs.items():
        (assets_dir / name).write_text(text, encoding="utf-8", newline="\n")
        (DELIVERABLES / name).write_text(text, encoding="utf-8", newline="\n")
    (DELIVERABLES / "README.md").write_text(readme_text, encoding="utf-8", newline="\n")
    return {"status": status_now, "checks_passed": passed_checks, "checks_total": total_checks,
            "variants": n_variants, "all_ok": all_ok, "all_in_game": all_in}


# ============================================================================ cleanup + main
def cleanup_canonical():
    """Drop stale .bbmodel files (for example an old probe) so each CHR folder holds only its required variants."""
    removed = []
    for a in ASSETS:
        files = {f"{v}.bbmodel" for v in a["variants"]}
        for p in (MODELS / a["id"]).glob("*.bbmodel"):
            if p.name not in files:
                p.unlink()
                removed.append(f"{a['id']}/{p.name}")
    return removed


def copy_in_game_shots(in_game):
    shot_dir = DELIVERABLES / "in_game" / "screenshots"
    shot_dir.mkdir(parents=True, exist_ok=True)
    copied = []
    if not in_game:
        return copied
    for s in in_game.get("screenshots", []):
        src = GAMETEST_SHOTS / s["file"]
        if src.exists():
            shutil.copyfile(src, shot_dir / s["file"])
            copied.append(s["file"])
        else:
            print("WARN missing in-game screenshot:", src)
    return copied


def main():
    t0 = time.time()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    builders = all_builders()
    # sanity: ASSETS and builders describe the same variants
    want = {f"{a['id']}:{v}" for a in ASSETS for v in a["variants"]}
    if set(builders) != want:
        raise SystemExit(f"builder/assets mismatch: missing {sorted(want - set(builders))}, extra {sorted(set(builders) - want)}")

    in_game = load_in_game()
    MODELS.mkdir(parents=True, exist_ok=True)
    DELIVERABLES.mkdir(parents=True, exist_ok=True)

    all_built, all_valids = {}, {}
    failures = []
    for a in ASSETS:
        aid = a["id"]
        folder = MODELS / aid
        folder.mkdir(parents=True, exist_ok=True)
        built, valids = {"_folder": folder}, {}
        # remove stale generated previews so the folder reflects only this build
        prev_dir = folder / "previews"
        prev_dir.mkdir(parents=True, exist_ok=True)
        for old in prev_dir.glob("*.png"):
            old.unlink()
        for v in a["variants"]:
            key = f"{aid}:{v}"
            try:
                b = build_variant(aid, v, builders[key], folder)
                vr = validate_model(aid, v, b["bb_path"], b["png_path"], b["body"])
                built[v] = b
                valids[v] = vr
                st = vr["stats"]
                okc = sum(1 for c in vr["checks"] if c["ok"])
                print(f"{key:<22} {'PASS' if vr['ok'] else 'FAIL'} checks={okc}/{len(vr['checks'])} "
                      f"cubes={st.get('cubes')} quads={st.get('quads')} height={st.get('height_px')}px "
                      f"atlas_top={b['atlas_top']} used={b['atlas_used']} png={st.get('png_bytes')}B")
                if not vr["ok"]:
                    failures.append(key)
                    for c in vr["checks"]:
                        if not c["ok"]:
                            print("   FAILED CHECK:", c["area"], "-", c["name"], "|", c["detail"])
            except Exception as exc:  # noqa: BLE001
                failures.append(key)
                print(f"{key:<22} ERROR {type(exc).__name__}: {exc}")
                traceback.print_exc(limit=8)
        if len(built) - 1 == len(a["variants"]) and len(valids) == len(a["variants"]):
            write_asset_readme(a, built, valids, in_game)
            write_asset_references(a, built)
            write_asset_validation(a, built, valids, in_game)
            all_built[aid] = {k: v for k, v in built.items() if k != "_folder"}
            all_valids[aid] = valids

    if failures or len(all_built) != len(ASSETS):
        print("\nBUILD FAILED for:", failures)
        raise SystemExit(1)

    summary = write_master_docs(all_built, all_valids, in_game)
    removed = cleanup_canonical()
    shots = copy_in_game_shots(in_game)
    if removed:
        print("\nRemoved stale files:", ", ".join(removed))
    print("Copied in-game screenshots to deliverables:", len(shots))
    print(f"SUMMARY: assets={len(ASSETS)} variants={summary['variants']} checks={summary['checks_passed']}/{summary['checks_total']} "
          f"offline={'PASS' if summary['all_ok'] else 'FAIL'} in_game={'PASS' if summary['all_in_game'] else 'PENDING/see docs'} "
          f"status={summary['status']} time={time.time() - t0:.1f}s")
    print("Drop-in models folder:", MODELS)
    print("Deliverables folder:", DELIVERABLES)


if __name__ == "__main__":
    main()
