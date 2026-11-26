"""Our own cast kit (story-free): hair styles, accessories and small creatures that are NOT in the original
kit, so the videos don't look like everyone else's. Use with rt_engine.Char:
    ch = person("name", shirt, pants, skin, "bob", hair_rgb)   # bob, curtain, afro, beanie, capback, buzz, pony (or "none")
    glasses(ch); hoodie(ch); headphones(ch); scarf(ch, rgb); backpack(ch, rgb); phone(ch); suit(ch); party_hat(ch, rgb)
    heart("h0", coll)  -> a pink glowing heart prop;  pigeon("p0", coll) -> (root, head pivot)"""
import math
import rt_engine as E
from rt_engine import M, Mesher


def hair(ch, style, rgb, rgb2=None):
    W, Dp, H = ch.HW, ch.HD, ch.HH
    m = M(f"{ch.name}_hairc", rgb, rough=0.55, tex="noise", ts=4.0, amt=0.25); ms = Mesher(); m2 = None; ms2 = Mesher()
    if style == "bob":
        ms.box((W * 1.14, Dp * 1.12, 0.5), (0, 0.04, H / 2 + 0.12), bevel=0.2)
        ms.box((W * 1.14, 0.36, H * 0.98), (0, Dp / 2 + 0.12, -0.02), bevel=0.12)
        for sx in (-1, 1): ms.box((0.32, Dp * 1.08, H * 0.9), (sx * (W / 2 + 0.13), 0.06, -0.02), bevel=0.12)
        ms.box((W * 1.1, 0.3, 0.42), (0, -Dp / 2 - 0.1, H / 2 - 0.1), bevel=0.1)
    elif style == "curtain":
        ms.box((W * 1.1, Dp * 1.1, 0.44), (0, 0.06, H / 2 + 0.12), bevel=0.2)
        ms.box((W * 1.1, 0.34, H * 0.6), (0, Dp / 2 + 0.1, H * 0.16), bevel=0.12)
        for sx in (-1, 1):
            ms.box((W * 0.5, 0.3, 0.62), (sx * W * 0.29, -Dp / 2 - 0.08, H / 2 - 0.12), rot=(0, sx * 16, 0), bevel=0.1)
            ms.box((0.3, Dp * 0.9, H * 0.55), (sx * (W / 2 + 0.1), 0.1, H * 0.12), bevel=0.1)
    elif style == "afro":
        for i in range(22):
            a = i * 2.4; el = 0.15 + (i % 5) * 0.3
            x, y, z = math.cos(a) * 0.82 * math.cos(el), math.sin(a) * 0.78 * math.cos(el) + 0.12, 0.42 + math.sin(el) * 0.62
            if y < -0.35 and z < 0.75: continue
            ms.ball(0.46, (x, y, z))
    elif style == "beanie":
        ms.box((W * 1.14, Dp * 1.14, 0.8), (0, 0.04, H / 2 + 0.22), bevel=0.32)
        m2 = M(f"{ch.name}_band", rgb2 or rgb, rough=0.9, tex="fabric", ts=2.0); ms2.box((W * 1.2, Dp * 1.2, 0.32), (0, 0.04, H / 2 - 0.06), bevel=0.1)
    elif style == "capback":
        ms.box((W * 1.1, Dp * 1.1, 0.52), (0, 0.03, H / 2 + 0.16), bevel=0.24)
        m2 = M(f"{ch.name}_brim", rgb2 or rgb, rough=0.6); ms2.box((W * 0.84, 0.9, 0.1), (0, Dp / 2 + 0.44, H / 2 - 0.02), rot=(8, 0, 0), bevel=0.04)
    elif style == "buzz":
        ms.box((W * 1.04, Dp * 1.04, 0.2), (0, 0.02, H / 2 + 0.06), bevel=0.08)
        ms.box((W * 1.04, 0.14, H * 0.55), (0, Dp / 2 + 0.04, H * 0.2), bevel=0.06)
    elif style == "pony":
        ms.box((W * 1.1, Dp * 1.1, 0.42), (0, 0.05, H / 2 + 0.1), bevel=0.2)
        ms.box((W * 1.1, 0.3, H * 0.7), (0, Dp / 2 + 0.08, H * 0.12), bevel=0.1)
        ms.box((W * 1.08, 0.28, 0.32), (0, -Dp / 2 - 0.08, H / 2 - 0.06), bevel=0.1)
        ms.box((0.52, 0.52, 1.7), (0, Dp / 2 + 0.42, -0.25), rot=(-18, 0, 0), bevel=0.22)
        m2 = M(f"{ch.name}_tie", rgb2 or (240, 240, 240), rough=0.5); ms2.box((0.62, 0.62, 0.22), (0, Dp / 2 + 0.32, H * 0.3), bevel=0.08)
    if ms.v: ms.make(f"{ch.name}_hairc", m, ch.c, False, ch.head)
    if m2 and ms2.v: ms2.make(f"{ch.name}_hair2c", m2, ch.c, False, ch.head)
    return ch


def glasses(ch, rgb=(30, 30, 36), shades=False):
    D = ch.HD
    for sx in (-1, 1): ch.extra(f"lens{sx}", rgb if shades else (210, 230, 240), (0.48, 0.06, 0.36), (sx * 0.33, -D / 2 - 0.06, 0.12), on="head", bevel=0.05)
    if not shades:
        for sx in (-1, 1):
            for dz in (-0.2, 0.2): ch.extra(f"rim{sx}{dz}", rgb, (0.52, 0.07, 0.06), (sx * 0.33, -D / 2 - 0.08, 0.12 + dz * 0.9), on="head", bevel=0.01)
    ch.extra("bridge", rgb, (0.2, 0.06, 0.06), (0, -D / 2 - 0.07, 0.16), on="head", bevel=0.01)


def hoodie(ch, string=(240, 240, 240), pocket=None):
    T = ch.TH; Dp = ch.TD; Wd = ch.TW
    pc = pocket or tuple(max(0, v - 14) for v in ch.shirt)
    ch.extra("pocket", pc, (Wd * 0.6, 0.06, T * 0.26), (0, -Dp / 2 - 0.02, T * 0.24), bevel=0.03, tex="fabric")
    for sx in (-1, 1): ch.extra(f"str{sx}", string, (0.07, 0.05, 0.55), (sx * 0.22, -Dp / 2 - 0.03, T * 0.72), bevel=0.01)
    ch.extra("hood", pc, (Wd * 0.82, 0.42, 0.55), (0, Dp / 2 + 0.16, T - 0.15), bevel=0.15, tex="fabric")


def headphones(ch, rgb=(210, 240, 232)):
    T = ch.TH; Dp = ch.TD
    ch.extra("hp_band", rgb, (ch.TW * 0.66, 0.24, 0.18), (0, -Dp * 0.3, T + 0.04), bevel=0.06)
    for sx in (-1, 1): ch.extra(f"hp{sx}", rgb, (0.36, 0.56, 0.56), (sx * 0.62, -Dp * 0.32, T - 0.12), bevel=0.14)


def scarf(ch, rgb):
    T = ch.TH
    ch.extra("scarf", rgb, (ch.TW * 1.06, ch.TD * 1.1, 0.36), (0, 0, T - 0.14), bevel=0.1, tex="fabric")
    ch.extra("scarf2", rgb, (0.4, 0.12, 0.9), (0.42, -ch.TD / 2 - 0.06, T - 0.7), bevel=0.06, tex="fabric")


def backpack(ch, rgb):
    ch.extra("pack", rgb, (ch.TW * 0.72, 0.6, ch.TH * 0.72), (0, ch.TD / 2 + 0.3, ch.TH * 0.48), bevel=0.14, tex="fabric")


def phone(ch, k):
    grip = ch.hand_pos("R")
    E.part(f"{ch.name}_phone", M("phone_body", (24, 24, 30), rough=0.3), ch.c, (0.5, 0.12, 0.9), parent=grip, inner=(0, -0.3, -0.1), bevel=0.05)
    E.part(f"{ch.name}_screen", M("phone_screen", (170, 210, 255), emit=(170, 210, 255), emit_k=2.5), ch.c, (0.42, 0.04, 0.78), parent=grip, inner=(0, -0.38, -0.1), bevel=0.02)


def person(name, shirt, pants, skin, style, hrgb, scale=1.0, **kw):
    ch = E.Char(name, shirt, pants, skin=skin, scale=scale, shoes=kw.get("shoes", (236, 236, 240)), sole=kw.get("sole", (60, 60, 66)))
    ch.shirt = shirt
    return hair(ch, style, hrgb, kw.get("h2"))


def pigeon(name, coll):
    root = E.empty(name, coll)
    grey = M("pg_grey", (150, 150, 166), rough=0.8, tex="noise", ts=3.0); dark = M("pg_dark", (90, 92, 108), rough=0.8)
    neck = M("pg_neck", (90, 150, 140), rough=0.4, spec=0.8); beak = M("pg_beak", (230, 160, 70)); eye = M("pg_eye", (20, 20, 24))
    b = Mesher(); b.blob(0.5, (0, 0, 0.62), (1.35, 0.85, 0.85), sub=2); b.make(name + "_b", grey, coll, True, root)
    w = Mesher()
    for sy in (-1, 1): w.box((0.9, 0.12, 0.42), (-0.1, sy * 0.4, 0.66), rot=(0, -8, 0), bevel=0.08)
    w.box((0.6, 0.4, 0.14), (-0.85, 0, 0.6), rot=(0, 12, 0), bevel=0.05); w.make(name + "_w", dark, coll, True, root)
    l = Mesher()
    for sy in (-0.16, 0.16): l.box((0.08, 0.08, 0.3), (0.05, sy, 0.15), bevel=0.02)
    l.make(name + "_l", beak, coll, False, root)
    hp = E.empty(name + "_hp", coll, root, (0.42, 0, 0.82))
    h = Mesher(); h.ball(0.28, (0.1, 0, 0.24)); h.make(name + "_h", grey, coll, True, hp)
    n = Mesher(); n.blob(0.24, (0.0, 0, 0.02), (1, 1, 0.9)); n.make(name + "_n", neck, coll, True, hp)
    k = Mesher(); k.box((0.22, 0.1, 0.1), (0.42, 0, 0.2), bevel=0.03); k.make(name + "_k", beak, coll, False, hp)
    e = Mesher()
    for sy in (-1, 1): e.ball(0.055, (0.26, sy * 0.2, 0.3))
    e.make(name + "_e", eye, coll, True, hp)
    return root, hp




def cap_front(ch, rgb, brim=None):
    """A normal cap with the brim to the front."""
    W, Dp, H = ch.HW, ch.HD, ch.HH; ms = Mesher(); ms.box((W * 1.1, Dp * 1.1, 0.52), (0, 0.03, H / 2 + 0.16), bevel=0.24)
    ms.make(f"{ch.name}_cap", M(f"{ch.name}_capm", rgb, rough=0.6, tex="fabric", ts=2.0), ch.c, False, ch.head)
    b = Mesher(); b.box((W * 0.9, 0.9, 0.1), (0, -Dp / 2 - 0.4, H / 2 - 0.02), rot=(-8, 0, 0), bevel=0.04)
    b.make(f"{ch.name}_brim", M(f"{ch.name}_brimm", brim or rgb, rough=0.6), ch.c, False, ch.head)


def chef_hat(ch):
    W, Dp, H = ch.HW, ch.HD, ch.HH; wm = M("chefwhite", (246, 246, 242), rough=0.8, tex="fabric", ts=2.0)
    ms = Mesher(); ms.box((W * 1.04, Dp * 1.04, 0.5), (0, 0, H / 2 + 0.2), bevel=0.08)
    for dx, dy in ((-0.3, 0), (0.3, 0), (0, -0.25), (0, 0.25)): ms.ball(0.55, (dx, dy, H / 2 + 0.95))
    ms.make(f"{ch.name}_chef", wm, ch.c, True, ch.head)


def party_hat(ch, rgb=(255, 110, 170)):
    ms = Mesher(); ms.cyl(0.55, 1.3, (0.15, 0, ch.HH / 2 + 0.6), rot=(0, 12, 0), n=12, r2=0.04)
    p = ms.make(f"{ch.name}_party", M(f"{ch.name}_partym", rgb, rough=0.5, tex="noise"), ch.c, True, ch.head)
    Mesher().ball(0.18, (0.3, 0, ch.HH / 2 + 1.28)).make(f"{ch.name}_pom", M("pom_yellow", (255, 220, 80)), ch.c, True, ch.head)
    return p


def suit(ch, jacket=(26, 26, 32), shirt=(244, 244, 240), tie=(30, 30, 36)):
    T, Dp, Wd = ch.TH, ch.TD, ch.TW
    ch.extra("suit_shirt", shirt, (Wd * 0.34, 0.06, T * 0.99), (0, -Dp / 2 - 0.005, T / 2), bevel=0.01)
    ch.extra("bowtie", tie, (0.5, 0.1, 0.22), (0, -Dp / 2 - 0.06, T - 0.2), bevel=0.04)
    ch.extra("flower", (255, 120, 160), (0.24, 0.08, 0.24), (0.55, -Dp / 2 - 0.05, T * 0.78), bevel=0.06, emit=0.4)


def heart(name, coll, rgb=(255, 92, 150), emit=1.6, size=1.0):
    """A chunky heart (two balls on a diamond), standing up and facing -Y."""
    root = E.empty(name, coll)
    ms = Mesher(); s = size
    for sx in (-1, 1): ms.ball(0.42 * s, (sx * 0.3 * s, 0, 0.18 * s))
    ms.box((0.62 * s, 0.5 * s, 0.62 * s), (0, 0, -0.12 * s), rot=(0, 45, 0), bevel=0.06)
    ms.make(name + "_m", M(f"heart_{rgb[0]}_{rgb[1]}", rgb, rough=0.35, emit=rgb, emit_k=emit), coll, True, root)
    return root
