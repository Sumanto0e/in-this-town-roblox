"""The scene file for "In This Town, The Sun Only Sets If Everyone Is Watching".
City set from rt_city.py, our own faces from rt_faces_city.py, and a new cast with our own hair styles."""
import math
import rt_engine as E
import rt_city as CT
from rt_engine import M, Mesher, lerp, lerp3, ease, ease_out, ease_in, ramp, pop, wig, clamp

HERO = (-6.0, 4.0)
SUN_UP, SUN_HALF = 0.6, 0.364
PAVE = CT.PAVE_Z


class Ctx: pass


def yaw_to(dx, dy): return math.degrees(math.atan2(dx, -dy))


# ------------------------------------------------------------------ our own hair styles and accessories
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
    ms.make(f"{ch.name}_hairc", m, ch.c, False, ch.head)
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


# ------------------------------------------------------------------ build
def build():
    C = Ctx()
    C.city = CT.City()
    # the hero: charcoal hoodie, teal curtain hair, headphones round the neck
    C.hero = person("nova", (36, 36, 46), (52, 58, 84), (238, 196, 168), "curtain", (40, 170, 160), scale=0.9)
    hoodie(C.hero, string=(160, 240, 220)); headphones(C.hero)
    looks = [  # shirt, pants, skin, hair, hair colour, extras
        ((30, 30, 36), (60, 56, 70), (246, 210, 186), "bob", (236, 120, 160), "glasses"),
        ((222, 170, 64), (60, 90, 140), (120, 80, 58), "afro", (40, 28, 24), "backpack"),
        ((58, 92, 74), (34, 34, 40), (214, 168, 132), "beanie", (200, 64, 54), "scarf"),
        ((232, 122, 56), (90, 90, 100), (172, 118, 86), "capback", (36, 44, 80), "hoodie"),
        ((188, 158, 118), (40, 40, 48), (96, 64, 48), "buzz", (26, 26, 30), "shades"),
        ((72, 102, 152), (30, 30, 36), (240, 204, 176), "pony", (120, 64, 172), None),
        ((168, 140, 204), (48, 52, 70), (226, 182, 150), "curtain", (232, 200, 120), "glasses"),
        ((170, 42, 52), (26, 26, 30), (200, 150, 116), "bob", (28, 24, 28), "scarf"),
    ]
    C.crowd = []
    for i, (sh, pa, sk, hs, hc, ex) in enumerate(looks):
        p = person(f"c{i}", sh, pa, sk, hs, hc, scale=0.95 + 0.06 * (i % 3), h2=[(240, 230, 220), (236, 236, 236), (200, 64, 54), (236, 120, 56)][i % 4])
        if ex == "glasses": glasses(p)
        if ex == "shades": glasses(p, shades=True)
        if ex == "backpack": backpack(p, (60, 110, 160))
        if ex == "scarf": scarf(p, (236, 200, 120) if i == 2 else (240, 236, 226))
        if ex == "hoodie": hoodie(p)
        C.crowd.append(p)
    phone(C.crowd[0], 1); phone(C.crowd[6], 1); phone(C.hero, 1)
    # cars stopped in the middle of the road
    cc = E.coll("cars"); C.cars = []
    for i, (x, y, yaw) in enumerate(((24, -8.5, 8), (33, -2.5, -14), (44, 7.0, 172), (30, 8.5, 196))):
        r = CT.car(f"car{i}", cc, CT.CAR_COLS[i]); r.location = (x, y, 0.05); r.rotation_euler = (0, 0, math.radians(yaw)); C.cars.append(r)
    # pigeons
    pc = E.coll("pigeons"); C.pigeons = [pigeon(f"pg{i}", pc) for i in range(5)]
    # signs on the facades
    sc = E.coll("citysigns")
    C.clk559 = E.picture("clk559", "clock_559", sc, 9.0, 3.6, (40, -20.6, 15), yaw=180, emit=3.0, thick=0.3, back=(20, 20, 26))
    C.clk600 = E.picture("clk600", "clock_600", sc, 9.0, 3.6, (40, -20.6, 15), yaw=180, emit=3.0, thick=0.3, back=(20, 20, 26))
    C.day = E.picture("daybanner", "day_counter", sc, 9.0, 2.7, (-14, -20.6, 12.6), yaw=180, emit=2.2, thick=0.3, back=(20, 20, 26))
    L = E.coll("lights")
    C.L1 = E.point_light("L1", L, (0, 0, -100), (255, 255, 255), 0.0, radius=2.0, shadow=False)
    C.L2 = E.point_light("L2", L, (0, 0, -100), (255, 255, 255), 0.0, radius=2.0, shadow=False)
    C.always = ("lights", "citysigns")
    return C


def reset(C):
    for l in (C.L1, C.L2): l.data.energy = 0.0
    C.city.set_sun(SUN_UP); C.city.lamps(0.5)
    C.clk559.hide_render = False; C.clk600.hide_render = True
    for p, hp in C.pigeons: p.location = (0, 0, -300)


def light(l, pos, rgb, watts):
    l.location = pos; l.data.color = E.lin(rgb)[:3]; l.data.energy = watts


def fill(C, pos, watts=2200):
    """A soft warm-pink fill from the camera side, so faces in the backlight still read."""
    light(C.L1, pos, (255, 180, 170), watts)


def sunset(k=1.0):
    E.mood("sunset", k)


# where the crowd stands to watch the sun (on the road, facing +X)
SPOTS = [(2, -6.5), (6, 4.5), (10, -2.0), (14, 7.5), (17, -8.0), (21, 2.5), (25, -4.5), (28, 6.0)]


def crowd(C, t, face="wired", yaw_extra=0.0, turn=0.0, idle=True):
    for i, (x, y) in enumerate(SPOTS):
        p = C.crowd[i]
        yaw = 90 + yaw_extra
        if turn:
            back = yaw_to(HERO[0] - x, HERO[1] - y); d = ((back - yaw + 180) % 360) - 180; yaw = yaw + d * clamp(turn * 1.25 - 0.06 * i)
        p.at(x, y, 0.05, yaw=yaw); p.face(face, t + i)
        sw = wig(t, 0.5, 2, i) if idle else 0
        p.pose(head=(-10, 0, sw), aL=(4, 6), aR=(30, 8) if i in (0, 6) else (4, 6))


def place_hero(C, face="wired", head=(-10, 0, 0)):
    h = C.hero; h.at(HERO[0], HERO[1], 0.05, yaw=90); h.face(face); h.pose(head=head, aL=(4, 6), aR=(4, 6)); return h


# ------------------------------------------------------------------ the shots
def hook(C, t, T):
    """In this town,  -- tight on Nova's face, lit gold, then whip back over the crowd to the sun."""
    sunset(); E.use("city", "nova", *[f"c{i}" for i in range(8)], "cars", *C.always)
    h = place_hero(C, "wired", head=(-6, 0, wig(t, 2, 3)))
    crowd(C, t)
    k = ease_out(ramp(t, 0.16, 0.86))
    E.cam(lerp3((HERO[0] + 5.0, HERO[1] - 0.3, 4.2), (HERO[0] - 26, HERO[1] - 4, 15), k),
          lerp3((HERO[0], HERO[1], 4.0), (HERO[0] + 80, 0, 14), k), lerp(32, 44, k))
    fill(C, (HERO[0] + 6, HERO[1] - 2, 6))


def rule(C, t, T):
    """the sun only sets if everyone is watching.  -- from behind: the crowd on the avenue, all facing the sun."""
    sunset(); E.use("city", "nova", *[f"c{i}" for i in range(8)], *C.always)
    place_hero(C); crowd(C, t)
    C.city.set_sun(SUN_UP - 0.04 * t / T)
    k = ease(ramp(t, 0, T))
    E.cam((lerp(-24, -19, k), -1.0, lerp(3.6, 4.0, k)), (200, 0, lerp(16, 18, k)), lerp(40, 37, k))


def six(C, t, T):
    """At six, the whole city stops.  -- the LED sign flips 5:59 -> 6:00, then walkers freeze mid-step."""
    sunset(); cut = 0.85
    if t < cut:
        E.use("city", *C.always)
        flip = t > 0.42; C.clk559.hide_render = flip; C.clk600.hide_render = not flip
        sh = 0.25 * math.exp(-max(0, t - 0.42) * 8) * math.sin(t * 60) if flip else 0
        E.cam((36.5, -7.0, 12.0 + sh), (40, -20.6, 14.8 + sh), 40)
        return
    u = t - cut; E.use("city", "c1", "c2", "c4", *C.always); C.clk559.hide_render = True; C.clk600.hide_render = False
    stop = ease(ramp(u, 0.0, 0.18))
    for j, (i, x0, y0, d) in enumerate(((1, -4, 15.0, 1), (2, 6, 17.4, -1), (4, 0, 13.6, -1))):
        p = C.crowd[i]; x = x0 + d * 3.5 * min(u, 0.12)
        p.at(x, y0, PAVE, yaw=lerp(90 * d, 90, stop)); p.face("shock" if u < 0.35 else "wired", u + j)
        ph = 1.1 + j; s = math.sin(ph)
        p.pose(lean=(5, 0, 0), aL=(-30 * s, 6), aR=(30 * s, 6), lL=34 * s, lR=-34 * s, head=(-8 * stop, 0, 0))
    fill(C, (6, 9, 6))
    E.cam((10.0, 8.0, 3.6), (0.5, 15.2, 3.4), 44)


def cars(C, t, T):
    """Cars park in the middle of the road.  -- cars left at angles across the lanes, drivers out, watching."""
    sunset(); E.use("city", "cars", "c3", "c5", "c7", *C.always)
    for j, (i, x, y) in enumerate(((3, 27.0, -5.0), (5, 36.5, 0.2), (7, 40.5, 4.0))):
        p = C.crowd[i]; p.at(x, y, 0.05, yaw=90 - 10 + 10 * j); p.face("wired", t + j); p.pose(head=(-12, 0, 0), aL=(4, 6), aR=(4, 6))
    fill(C, (52, -6, 5), 3000)
    k = ease(ramp(t, 0, T))
    E.cam((lerp(58, 55, k), lerp(-10.5, -9.5, k), 2.3), (32, 1.0, lerp(3.4, 3.0, k)), lerp(48, 44, k))


def phones(C, t, T):
    """Phones go down.  -- two people lower their glowing phones together."""
    sunset(); E.use("city", "c0", "c6", *C.always)
    dn = ease(ramp(t, 0.1, 0.45))
    for j, (i, x, y) in enumerate(((0, 8.0, 14.6), (6, 10.4, 16.8))):
        p = C.crowd[i]; p.at(x, y, PAVE, yaw=90); p.face("wired" if dn > 0.6 else "stern", t + j)
        p.pose(head=(lerp(18, -12, dn), 0, 0), aR=(lerp(92, 8, dn), 8), aL=(4, 6))
    fill(C, (15, 13, 5.5), 2600)
    E.cam((16.0, 12.4, 4.8), (9.2, 15.7, lerp(4.4, 4.0, dn)), 48)


def pigeons(C, t, T):
    """Even the pigeons look up.  -- a row of pigeons on a bench tilt their heads to the sky, one by one."""
    sunset(); E.use("city", "pigeons", *C.always)
    bx, by = 34, 18.6
    for i, (p, hp) in enumerate(C.pigeons):
        p.location = (bx - 2.0 + i * 1.0, by - 0.1 + (0.12 if i % 2 else 0), 1.53); p.rotation_euler = (0, 0, math.radians(-6 + i * 3))
        up = pop(t, 0.12 + 0.08 * i, 0.16); hp.rotation_euler = (0, math.radians(-38 * up), math.radians(wig(t, 3, 4, i) * (1 - up)))
    fill(C, (39, 15.5, 3.5), 1600)
    E.cam((38.6, 15.4, 2.3), (34, 18.6, 2.1), 36)


def me(C, t, T):
    """But today, I looked away for one second.  -- Nova in the crowd glances off at the boba sign."""
    sunset(); E.use("city", "nova", "c2", "c4", "c6", *C.always)
    away = ease(ramp(t, 0.55, 0.75)) * (1 - ease(ramp(t, 1.45, 1.6)))
    h = C.hero; h.at(HERO[0], HERO[1], 0.05, yaw=90); h.face("happy" if away > 0.5 else "wired", t)
    h.pose(head=(-8 + 4 * away, 70 * away, 0), aL=(4, 6), aR=(4, 6))
    for j, (i, dx, dy) in enumerate(((2, 3.0, 3.8), (4, -2.0, -3.6), (6, -4.0, 2.6))):
        p = C.crowd[i]; p.at(HERO[0] + dx, HERO[1] + dy, 0.05, yaw=90); p.face("wired", t + j); p.pose(head=(-10, 0, 0))
    fill(C, (HERO[0] + 7, HERO[1] - 2, 6), 2600)
    k = ease(ramp(t, 0, T))
    E.cam((HERO[0] + lerp(7.6, 6.6, k), HERO[1] - lerp(2.2, 1.6, k), 4.7), (HERO[0], HERO[1], 4.0), 40)


def froze(C, t, T):
    """The sun froze.  -- telephoto on the sun sinking behind the skyline, then it jams with a jolt."""
    sunset(); E.use("city", *C.always)
    stop = 0.32; k = lerp(SUN_UP - 0.12, SUN_HALF, ease_out(ramp(t, 0, stop)))
    C.city.set_sun(k)
    sh = 0.6 * math.exp(-max(0, t - stop) * 9) * math.sin(t * 80) if t > stop else 0
    E.cam((-20, -7.0, 18.0 + sh), (CT.SUN_X, sh * 4, 10), 19)


def half(C, t, T):
    """Halfway down.  -- wide again: half a sun on the horizon, everyone frozen in shock."""
    sunset(0.9); C.city.set_sun(SUN_HALF); E.use("city", "nova", *[f"c{i}" for i in range(8)], *C.always)
    place_hero(C, "shock"); crowd(C, t, face="shock", idle=False)
    k = ease(ramp(t, 0, T))
    E.cam((lerp(-18, -16, k), 0.5, lerp(9, 8, k)), (200, 0, 6), 36)


def turn(C, t, T):
    """The whole city slowly turned to me.  -- over Nova's shoulder: the crowd turns round, one by one."""
    sunset(0.9); C.city.set_sun(SUN_HALF); E.use("city", "nova", *[f"c{i}" for i in range(8)], *C.always)
    place_hero(C, "scared", head=(0, 0, 0))
    crowd(C, t, face="stern", turn=ease(ramp(t, 0.1, T * 0.95)), idle=False)
    fill(C, (HERO[0] + 2, HERO[1] - 2, 8), 4200); light(C.L2, (18, 0, 7), (255, 170, 160), 3800)
    k = ease(ramp(t, 0, T))
    E.cam((HERO[0] - lerp(4.6, 3.8, k), HERO[1] - 1.8, 6.4), (16, 0, 4.0), lerp(46, 42, k))


BENCH = (-14, -18.6)


def _bench(C, t, face):
    h = C.hero; h.at(BENCH[0], BENCH[1] + 0.2, 1.53 - 0.9 * 2.0 + 0.05, yaw=180); h.face(face, t)
    h.pose(lean=(-6, 0, 0), head=(4, 0, -8), aL=(30, 14), aR=(30, 14), lL=88, lR=88)
    for i, (p, hp) in enumerate(C.pigeons[:3]):
        p.location = (BENCH[0] + 1.6 + i * 1.1, BENCH[1] + 2.6 + 0.5 * (i % 2), PAVE); p.rotation_euler = (0, 0, math.radians(110 + i * 30)); hp.rotation_euler = (0, math.radians(8 * math.sin(t * 6 + i)), 0)
    return h


def years(C, t, T):
    """It's been sunset for three years now.  -- Nova on a bench, worn out; behind him the DAY 1,095 board."""
    sunset(0.9); C.city.set_sun(SUN_HALF); E.use("city", "nova", "pigeons", *C.always)
    _bench(C, t, "c_tired")
    fill(C, (-11, -12, 5), 2400)
    k = ease(ramp(t, 0, T))
    E.cam((lerp(-9.0, -9.8, k), lerp(-5.0, -5.6, k), lerp(4.6, 5.0, k)), (-14, -19, lerp(7.4, 7.8, k)), 52)


def loop(C, t, T):
    """Because...  -- fast push into his face, which is where the video starts again."""
    sunset(0.9); C.city.set_sun(SUN_HALF); E.use("city", "nova", "pigeons", *C.always)
    _bench(C, t, "c_tired" if t < 0.3 else "wired")
    fill(C, (-12.5, -14, 5), 2400)
    k = ease_out(ramp(t, 0.0, T * 0.85))
    hx, hy = BENCH[0], BENCH[1] + 0.2
    E.cam(lerp3((-9.8, -5.6, 5.0), (hx + 0.4, hy + 4.8, 3.9), k), lerp3((-14, -19, 7.8), (hx, hy, 3.7), k), lerp(52, 32, k))


SHOTS = {f.__name__: f for f in (hook, rule, six, cars, phones, pigeons, me, froze, half, turn, years, loop)}
