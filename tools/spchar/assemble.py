"""Character assembly helper: rig groups -> legs -> torso -> head/hair -> arms -> accessories."""
from __future__ import annotations

from base import (Body, add_head, add_legs, add_neck, hair_bob, hair_bun, hair_long, hair_ponytail, hair_short,
                  register_groups)
from core import Character
from wardrobe import add_arms, add_torso

SOURCE_LINES = []


def apply_hair(ch: Character, b: Body, look: dict):
    h = look["hair"]
    style = h.get("style", "crop")
    base, light, dark = h["base"], h.get("light"), h.get("dark")
    if style == "long":
        hair_long(ch, b, base, length=h.get("length", 7.0), style=h.get("sub", "straight"),
                  fringe=h.get("fringe", "parted"), light=light, dark=dark,
                  front_locks=h.get("front_locks", True), siderow=h.get("siderow", True), wave=h.get("wave", 0.0))
    elif style == "ponytail":
        hair_ponytail(ch, b, base, length=h.get("length", 6.0), light=light, dark=dark, high=h.get("high", True),
                      tail_w=h.get("tail_w", 1.9))
    elif style == "bun":
        hair_bun(ch, b, base, light=light, dark=dark, bun_size=h.get("bun_size", 2.3))
    elif style == "bob":
        hair_bob(ch, b, base, length=h.get("length", 3.2), light=light, dark=dark, curl=h.get("curl", 0.0))
    else:
        hair_short(ch, b, base, style=style, light=light, dark=dark, vol=h.get("vol", 1.0))


def build(asset, variant, title, b: Body, look: dict, outfit: dict, arms: dict, legs: dict, after=None,
          atlas_size=256) -> Character:
    ch = Character(asset, variant, title, atlas_size=atlas_size)
    register_groups(ch, b)
    add_legs(ch, b, legs)
    add_torso(ch, b, outfit)
    add_neck(ch, b, look["skin"])
    add_head(ch, b, look)
    apply_hair(ch, b, look)
    add_arms(ch, b, arms)
    if after is not None:
        after(ch, b, look)
    ch.meta.update({
        "body": {
            "hip_y": b.hip_y, "torso_top": b.torso_top, "head_top": b.ht, "female": b.female,
            "chest_hw": b.chest_hw, "shoulder_x": b.shoulder_x, "leg_x": b.leg_x, "leg_w": b.leg_w,
        },
        "outfit": look.get("outfit", ""),
        "hairstyle": look.get("hairstyle", look["hair"].get("style", "")),
        "face": {k: (list(v) if isinstance(v, tuple) else v) for k, v in look.get("face", {}).items() if k != "marks"},
        "skin": look["skin"],
    })
    return ch
