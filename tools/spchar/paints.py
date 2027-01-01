"""Reusable layer builders: tees, shirts, jackets, outerwear and plain inner faces."""
from __future__ import annotations

from art import cloth, denim, leather, shade, skin
from draw import back_draw, draw_tee, folds, jacket_draw, make, side_draw


def layer(base, front=None, back=None, side=None, top=None, key="layer", pad=0.34, bottom=14.15, top_y=None,
          bbox=None):
    """Build an outer-layer face dict from a base Paint and draw callbacks."""
    base_top = top if top is not None else None
    out = {
        "front": make(base, front, key=key + "_f"),
        "back": make(base, back, key=key + "_b"),
        "side": make(base, side, key=key + "_s"),
        "top": make(base, top, key=key + "_t"),
        "pad": pad,
        "bottom": bottom,
    }
    if top_y is not None:
        out["top_y"] = top_y
    return out


def tee_inner(color, neck="crew", logo=None, undershirt="#c9946c", key="tee", back_fn=None, side_fn=None,
              pocket=False, hem=True, scale=1.0):
    base = cloth(color, amp=3.6, weave=0.015, key=key + "_base")
    front = make(base, draw_tee(neck=neck, draw_logo=logo, undershirt=undershirt, pocket=pocket, hem=hem, key=key),
                 key=key + "_front")
    back = make(base, back_fn or back_draw(yoke=None, center_seam=False, hem=hem, folds_n=2), key=key + "_back")
    side = make(base, side_fn or side_draw(yoke=None, hem=hem, seam_x=4.0), key=key + "_side")
    top = cloth(shade(color, 1.05), amp=2.5, key=key + "_top")
    return {"front": front, "back": back, "side": side, "top": top}


def plain_faces(color, key="plain", material="cloth", **kw):
    """Plain fabric faces for pelvis / torso_lower / side fills."""
    if material == "denim":
        p = denim(color, key=key)
    elif material == "leather":
        p = leather(color, key=key)
    else:
        p = cloth(color, amp=3.2, weave=0.02, key=key, **kw)
    return {"front": p, "back": p, "side": p, "top": p, "all": p}


def simple_outer(base, front, back=None, side=None, key="outer", pad=0.34, bottom=14.15, top_y=None,
                 hem=True, yoke=4.4, side_kw=None, back_kw=None):
    """Convenience outer layer with standard back/side seams."""
    side_d = side if side is not None else side_draw(yoke=yoke, hem=hem, **(side_kw or {}))
    back_d = back if back is not None else back_draw(yoke=yoke, hem=hem, **(back_kw or {}))
    out = layer(base, front=front, back=back_d, side=side_d, key=key, pad=pad, bottom=bottom, top_y=top_y)
    return out


def inner_paint(c=None, p=None, key="ip"):
    return p if p is not None else cloth(c, amp=3.4, weave=0.015, key=key)


def skin_plain(color, key="skinp"):
    return gradient_skin(color, key)


def gradient_skin(color, key="skinp"):
    from art import gradient
    return gradient(shade(color, 1.03), shade(color, 0.90), amp=1.8, key=key)
