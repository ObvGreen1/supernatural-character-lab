"""Fast offline preview harness: build selected characters, render 4-view sheets into the temp preview dir.

Usage: python preview.py [KEY ...]   (keys like CHR-007:default; no args = every registered builder)
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from PIL import Image  # noqa: E402

from core import load_model  # noqa: E402
from render import label, render_model  # noqa: E402

OUT_DIR = os.path.join(os.environ.get("TEMP", "."), "opencode", "spchar_preview")
MODULES = ("chars_a", "chars_b", "chars_c", "chars_d")


def all_builders():
    out = {}
    for m in MODULES:
        try:
            mod = importlib.import_module(m)
        except ModuleNotFoundError:
            continue
        out.update(getattr(mod, "BUILDERS", {}))
    return out


def framing(ch, key):
    """(scale, center_y) for child / infant rigs so they fill the frame like adults."""
    top = ch.meta["body"]["head_top"]
    if top >= 29.0:
        return 11.0, 16.5
    # fit the character: 36-unit tall frame scaled to the actual height
    sc = 11.0 * (36.0 / (top + 3.6))
    return sc, (top + 3.6) / 2.0


def preview(key, fn, views=(("front", 0, 0), ("threeq", 32, 8), ("side", 75, 0), ("back", 180, 5)), w=300, h=440):
    t0 = time.time()
    os.makedirs(OUT_DIR, exist_ok=True)
    ch = fn()
    p = os.path.join(OUT_DIR, key.replace(":", "_") + ".bbmodel")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(ch.to_bbmodel(), f, ensure_ascii=False)
    m = load_model(p)
    sc, cy = framing(ch, key)
    ims = [label(render_model(p, yaw=y, pitch=pt, width=w, height=h, scale=sc, center=(0, cy, 0)), n)
           for n, y, pt in views]
    sheet_im = Image.new("RGB", (w * len(views), h))
    for i, im in enumerate(ims):
        sheet_im.paste(im, (i * w, 0))
    sheet_im.save(os.path.join(OUT_DIR, key.replace(":", "_") + "_sheet.png"))
    ch.atlas_image().save(os.path.join(OUT_DIR, key.replace(":", "_") + "_atlas.png"))
    print(f"{key} OK cubes={len(ch.cubes)} atlas_top={ch.atlas.top} used={ch.atlas.used} roles={sorted(m['roles'])} "
          f"head_top={ch.meta['body']['head_top']:.2f} t={time.time() - t0:.1f}s")
    return True


def main():
    builders = all_builders()
    keys = sys.argv[1:] or list(builders.keys())
    failed = []
    for key in keys:
        fn = builders.get(key)
        if fn is None:
            print(key, "NOT REGISTERED")
            failed.append(key)
            continue
        try:
            preview(key, fn)
        except Exception as e:  # noqa: BLE001
            failed.append(key)
            print(key, "FAILED", type(e).__name__, e)
            traceback.print_exc(limit=6)
    print("FAILED:", failed if failed else "none")


if __name__ == "__main__":
    main()
