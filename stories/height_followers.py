"""The scene file for "In This Town, Your Height Depends On Your Followers" (town: Nightbay).
New look for this video (nothing reused from earlier shorts' styling): the rt_city.py avenue at bright NOON
(blue sky, no sun disc, lamps off), a cloud layer at z ~92 with a second layer at ~126, blocky airliners,
a city bus, follower-count badges floating over every head, +1K / -1K pop-ups, three phone screens,
a WELCOME TO NIGHTBAY road sign, and characters whose size changes live (root scale) from knee-high to
taller than the clouds. Textures: stories/height_followers_tex.py."""
import math, random
import rt_engine as E
import rt_city as CT
from rt_engine import M, Mesher, Static, lerp, lerp3, ease, ease_out, ease_in, ramp, pop, wig
from rt_cast import person, glasses, hoodie, scarf, backpack, headphones, cap_front, pigeon

PAVE = CT.PAVE_Z
E.MOODS["fl_noon"] = ((196, 228, 255), (38, 112, 236), 1.0, (190, 212, 255), 0.46, 5.4, (255, 246, 228), (58, 200), 0.26, (200, 220, 255))
E.MOODS["fl_high"] = ((170, 214, 255), (14, 46, 160), 1.0, (190, 212, 255), 0.46, 5.8, (255, 248, 236), (40, 200), 0.26, (200, 220, 255))
HERO = (0.0, 15.2)          # where the narrator stands on the north pavement
GIANT = (132.0, 2.0)        # the 3M neighbour stands on the avenue median
GS = 22.0                   # his scale; head centre about z 103, clouds at his collar
HS = 34.0                   # the narrator at full viral size
GROW = (20.0, 0.0)          # where the narrator shoots up (on the median)
CLOUD_Z = 92.0
BENCH = (-14.0, 18.6); SEAT = 1.53


class Ctx: pass


def yaw_to(dx, dy): return math.degrees(math.atan2(dx, -dy))


def head_z(ch, s=None, z0=PAVE):
    s = ch.scale if s is None else s
    return z0 + (ch.LH + ch.TH + ch.HH * 0.5) * s


def size(ch, s):
    ch.scale = s; ch.root.scale = (s,) * 3


# ------------------------------------------------------------------ props
def clouds(coll):
    st = Static(coll); rnd = random.Random(5)
    cm = [M("fl_cloud", (250, 252, 255), rough=0.95, emit=(255, 255, 255), emit_k=0.35),
          M("fl_cloud2", (232, 238, 250), rough=0.95, emit=(240, 246, 255), emit_k=0.25)]
    for layer, (z0, n, spread) in enumerate(((CLOUD_Z, 70, 1.0), (126.0, 26, 1.4))):
        for k in range(n):
            x = rnd.uniform(-160, 300) * spread; y = rnd.uniform(-150, 170) * spread; z = z0 + rnd.uniform(-2, 3)
            if layer == 1 and abs(x - GROW[0]) < 30 and abs(y - GROW[1]) < 30: continue
            for j in range(rnd.randint(4, 7)):
                r = rnd.uniform(5, 11) * (1.4 if layer else 1.0)
                st.blob(cm[j % 2], r, (x + rnd.uniform(-12, 12), y + rnd.uniform(-8, 8), z + rnd.uniform(-1, 2.5)), (1.25, 1.0, 0.55), sub=1)
    st.done("clouds")


def airliner(name, coll, livery=(40, 110, 220)):
    """A chunky blocky airliner pointing +X."""
    root = E.empty(name, coll)
    w = M("fl_plane_w", (246, 246, 250), rough=0.35, spec=0.7); g = M("fl_plane_g", (170, 176, 190), rough=0.4)
    b = M(f"fl_plane_l{livery[0]}", livery, rough=0.4); dk = M("fl_plane_win", (40, 48, 70), rough=0.1, spec=0.9)
    ms = Mesher(); ms.box((18, 2.8, 2.8), (0, 0, 0), bevel=0.9); ms.blob(1.5, (9.2, 0, -0.1), (1.5, 0.95, 0.9)); ms.box((3, 0.4, 4.4), (-8.0, 0, 2.6), rot=(0, -20, 0), bevel=0.2)
    ms.make(name + "_body", w, coll, True, root)
    wg = Mesher(); wg.box((4.2, 22, 0.4), (0.5, 0, -0.7), rot=(0, 0, 0), bevel=0.15); wg.box((2.2, 8, 0.3), (-8.4, 0, 0.6), bevel=0.1)
    wg.cyl(0.9, 3.0, (1.6, 5.0, -1.6), rot=(0, 90, 0), n=12); wg.cyl(0.9, 3.0, (1.6, -5.0, -1.6), rot=(0, 90, 0), n=12)
    wg.make(name + "_wings", g, coll, True, root)
    st = Mesher(); st.box((17.4, 2.86, 0.5), (0, 0, -0.4), bevel=0.1); st.box((3.2, 0.5, 2.0), (-8.4, 0, 3.6), rot=(0, -20, 0), bevel=0.1)
    st.make(name + "_stripe", b, coll, True, root)
    wn = Mesher()
    for k in range(9): wn.box((0.6, 2.9, 0.5), (-5.5 + k * 1.4, 0, 0.55), bevel=0.05)
    wn.box((1.2, 2.2, 0.6), (9.6, 0, 0.6), bevel=0.1)
    wn.make(name + "_win", dk, coll, True, root)
    return root


def bus(coll):
    root = E.empty("bus", coll)
    body = M("fl_bus", (242, 184, 48), rough=0.5, tex="noise", ts=2.0); dk = M("fl_bus_win", (36, 44, 60), rough=0.1, spec=0.9)
    ms = Mesher(); ms.box((15, 3.4, 3.8), (0, 0, 2.6), bevel=0.35); ms.make("bus_b", body, coll, True, root)
    wn = Mesher(); wn.box((13.6, 3.5, 1.3), (0.3, 0, 3.4), bevel=0.1); wn.box((0.2, 2.8, 1.8), (7.5, 0, 3.0), bevel=0.05); wn.make("bus_w", dk, coll, True, root)
    st = Mesher(); st.box((15.1, 3.5, 0.35), (0, 0, 1.6), bevel=0.05); st.make("bus_s", M("fl_bus_stripe", (40, 120, 200)), coll, True, root)
    wh = Mesher()
    for x in (-4.8, 4.8):
        for y in (-1.6, 1.6): wh.cyl(0.85, 0.5, (x, y, 0.85), rot=(90, 0, 0), n=14)
    wh.make("bus_wh", M("fl_tyre", (30, 30, 34), rough=0.8), coll, True, root)
    return root


def big_phone(coll):
    root = E.empty("phone", coll)
    Mesher().box((1.3, 0.18, 2.4), (0, 0, 0), bevel=0.14).make("ph_body", M("ph_body", (28, 28, 34), rough=0.3), coll, True, root)
    scr = {k: E.picture("p_" + k, k, coll, 1.13, 2.1, (0, -0.1, 0), parent=root, emit=1.4, thick=0.0) for k in ("ph_upload", "ph_viral", "ph_unfollow")}
    return root, scr


def town_sign(coll):
    root = E.empty("tsign", coll)
    p = Mesher()
    for dx in (-3.6, 3.6): p.box((0.35, 0.35, 8.0), (dx, 0.3, 4.0), bevel=0.05)
    p.make("tsign_posts", M("fl_post", (150, 156, 166), rough=0.4, spec=0.7), coll, True, root)
    E.picture("tsign_board", "sign_nightbay", coll, 9.6, 4.48, (0, 0, 7.4), parent=root, emit=0.6, thick=0.25, back=(150, 156, 166))
    return root


# ------------------------------------------------------------------ build
def build():
    C = Ctx()
    C.city = CT.City(seed=9, no_trees=(-70, 150))
    cl = E.coll("clouds"); clouds(cl)
    # the narrator: yellow hoodie, blue beanie, red backpack (size changes every shot)
    C.hero = person("kip", (244, 196, 48), (40, 44, 70), (172, 118, 86), "beanie", (50, 110, 210), scale=0.55, h2=(240, 240, 240))
    hoodie(C.hero, string=(255, 255, 255)); backpack(C.hero, (220, 70, 70))
    # the 3M neighbour: black tee, gold scarf, shades, blond curtain hair
    C.giant = person("rex", (28, 28, 34), (60, 64, 90), (240, 204, 176), "curtain", (236, 200, 110), scale=GS, h2=(255, 255, 255))
    glasses(C.giant, shades=True); scarf(C.giant, (240, 190, 60))
    looks = [("p10",  (70, 170, 110), (40, 40, 50), (226, 182, 150), "pony", (40, 28, 24), 0.35, None),
             ("p150", (200, 90, 150), (44, 44, 56), (120, 80, 58), "bob", (24, 20, 22), 0.75, "glasses"),
             ("p1k",  (60, 120, 200), (30, 30, 36), (246, 210, 186), "capback", (220, 80, 60), 1.35, None),
             ("p40k", (236, 120, 60), (40, 48, 70), (200, 150, 116), "afro", (30, 22, 20), 1.9, "headphones"),
             ("p800", (150, 110, 220), (30, 30, 40), (214, 168, 132), "curtain", (36, 30, 30), 2.8, "shades")]
    C.people = {}
    for nm, sh, pa, sk, hs, hc, s, ex in looks:
        p = person(nm, sh, pa, sk, hs, hc, scale=s, h2=(240, 230, 220))
        if ex == "glasses": glasses(p)
        if ex == "shades": glasses(p, shades=True)
        if ex == "headphones": headphones(p, (240, 240, 244))
        p.base = s; C.people[nm] = p
    C.walker = person("walker", (60, 64, 78), (36, 36, 44), (200, 150, 116), "buzz", (26, 22, 20), scale=1.0)
    C.mom = person("mom", (230, 110, 120), (50, 50, 64), (172, 118, 86), "bob", (40, 30, 26), scale=0.95); scarf(C.mom, (255, 230, 120))
    C.gran = person("gran", (120, 170, 160), (80, 76, 96), (172, 118, 86), "bob", (214, 214, 222), scale=0.85); glasses(C.gran)
    pc = E.coll("props")
    C.plane = airliner("plane", pc); C.plane2 = airliner("plane2", pc, (230, 70, 80))
    C.bus = bus(pc); C.phone, C.scr = big_phone(pc); C.sign = town_sign(pc)
    C.pig, C.pig_head = pigeon("pigeon", pc)
    C.badge = {k: E.picture("bd_" + k, "b_" + k, pc, 2.4, 0.9, emit=0.9, thick=0.08, back=(30, 24, 34))
               for k in ("3", "10", "150", "1k", "40k", "800k", "3m", "24m")}
    C.plus = [E.picture(f"pp{i}", "pop_plus", pc, 1.6, 0.76, emit=1.0, thick=0.05, back=(40, 190, 110)) for i in range(10)]
    C.minus = [E.picture(f"pm{i}", "pop_minus", pc, 1.6, 0.76, emit=1.0, thick=0.05, back=(230, 60, 70)) for i in range(10)]
    C.props = [C.plane, C.plane2, C.bus, C.phone, C.sign, C.pig] + list(C.badge.values()) + C.plus + C.minus
    L = E.coll("lights")
    C.L1 = E.point_light("L1", L, (0, 0, -100), (255, 255, 255), 0.0, radius=2.0, shadow=False)
    C.always = ("lights", "props", "clouds")
    return C


def reset(C):
    import bpy
    for p in C.props: E.gone(p)
    for ob in ("c_sun", "c_halo"): bpy.data.objects[ob].hide_render = True
    C.L1.data.energy = 0.0
    C.city.lamps(0.0); C.city.windows(0.35)
    size(C.hero, 0.55)
    for p in C.people.values(): size(p, p.base)


def fill(C, pos, watts=2400, rgb=(255, 240, 220)):
    C.L1.location = pos; C.L1.data.color = E.lin(rgb)[:3]; C.L1.data.energy = watts


def noon(): E.mood("fl_noon")


def badge(C, key, ch, x, y, cam, z0=PAVE, k=1.0, bob_t=0.0):
    """Float a follower badge above a character, turned to face the camera."""
    s = max(0.55, ch.scale); z = z0 + (ch.LH + ch.TH + ch.HH) * ch.scale + 0.9 * s + 0.12 * math.sin(bob_t * 5)
    E.put(C.badge[key], (x, y, z), 0.8 * s * k, (0, 0, yaw_to(cam[0] - x, cam[1] - y)))


def pops(C, t, items, centre, cam, n=6, spread=3.0, rise=4.0, size_k=1.0, down=False, axis="x"):
    for j in range(n):
        u = (t * 1.3 + j / n) % 1.0
        s = size_k * min(1.0, u * 6, (1 - u) * 5)
        a = math.sin(j * 2.4) * spread; b = math.cos(j * 1.7) * 0.6
        x, y = (centre[0] + a, centre[1] - 0.5 + b) if axis == "x" else (centre[0] - 0.5 + b, centre[1] + a)
        z = centre[2] + (rise * u if not down else -rise * u)
        E.put(items[j % len(items)], (x, y, z), s, (0, 0, yaw_to(cam[0] - x, cam[1] - y)))


def cam(pos, target, fov):
    E.cam(pos, target, fov); return pos


# ------------------------------------------------------------------ the shots
def hook(C, t, T):
    """I'm the shortest person in my town.  -- low between two tall strangers' legs: tiny Kip, badge 3."""
    noon(); E.use("city", "kip", "p1k", "p40k", *C.always)
    k = ease_out(ramp(t, 0, T))
    c = cam((HERO[0] + lerp(1.2, 0.6, k), HERO[1] - lerp(7.4, 6.2, k), lerp(2.4, 2.2, k)), (HERO[0], HERO[1], 2.6), 52)
    h = C.hero; h.at(*HERO, PAVE, yaw=yaw_to(c[0] - HERO[0], c[1] - HERO[1])); h.face("c_tired", t)
    h.pose(head=(-14, 0, wig(t, 0.5, 3)), aL=(2, 6), aR=(2, 6))
    a = C.people["p1k"]; a.at(HERO[0] - 2.6, HERO[1] + 1.2, PAVE, yaw=20); a.face("happy", t); a.pose(aL=(4, 6), aR=(4, 6))
    b = C.people["p40k"]; b.at(HERO[0] + 3.2, HERO[1] + 1.8, PAVE, yaw=-20); b.face("smug", t); b.pose(aL=(4, 6), aR=(4, 6))
    badge(C, "3", h, *HERO, c, bob_t=t)
    fill(C, (HERO[0], HERO[1] - 5, 3), 1500)


def rule(C, t, T):
    """In this town, Nightbay, your height depends on your followers.  -- the town sign, then a street of heights with badges."""
    noon(); cut = 1.05
    if t < cut:
        E.use("city", *C.always); sx, sy = -40.0, 16.0
        E.put(C.sign, (sx, sy, PAVE), 1.0, (0, 0, 0))
        k = ease(ramp(t, 0, cut))
        cam((sx + lerp(-2.0, 0.0, k), sy - 13.0, lerp(5.0, 6.6, k)), (sx, sy, 7.0), 46); return
    u = t - cut
    E.use("city", *C.people.keys(), *C.always)
    c = cam((5.0, lerp(-6.0, -5.0, u / (T - cut)), 7.0), (6.0, 15.0, 6.6), 56)
    row = [("p10", -4.0, "10"), ("p150", -1.0, "150"), ("p1k", 2.6, "1k"), ("p40k", 7.4, "40k"), ("p800", 14.0, "800k")]
    for j, (nm, x, key) in enumerate(row):
        p = C.people[nm]; y = 15.0 + (j % 2) * 1.6
        p.at(x, y, PAVE, yaw=yaw_to(c[0] - x, c[1] - y)); p.walk(u * 7 + j, amp=14, arm=12); p.face(["happy", "smug", "happy", "wired", "smug"][j], u + j)
        badge(C, key, p, x, y, c, bob_t=u + j)
    fill(C, (5, 4, 10), 3000)


def ten(C, t, T):
    """Ten followers? You're knee-high.  -- a knee-high girl waves next to a normal guy's knee."""
    noon(); E.use("city", "p10", "walker", *C.always)
    x, y = 30.0, 15.2
    c = cam((x + 0.8, y - 4.6, 1.5), (x + 0.4, y, 1.4), 48)
    p = C.people["p10"]; p.at(x, y, PAVE, yaw=yaw_to(c[0] - x, c[1] - y)); p.face("happy", t)
    p.pose(aR=(20, 120 + 25 * math.sin(t * 14)), aL=(4, 6), head=(-10, 0, 8))
    w = C.walker; w.at(x + 2.0, y + 0.6, PAVE, yaw=-10); w.face("stern", t); w.pose(aL=(4, 6), aR=(4, 6))
    badge(C, "10", p, x, y, c, bob_t=t)
    fill(C, (x, y - 4, 3), 1200)


def thousand(C, t, T):
    """A thousand? You can see over the bus.  -- a yellow bus rolls by; a 1K guy's head pops over its roof."""
    noon(); E.use("city", "p1k", *C.always)
    bx = lerp(46.0, 40.0, t / T); by = 9.0
    E.put(C.bus, (bx, by, 0.05), 1.0, (0, 0, 0))
    px, py = 41.0, 13.8
    c = cam((41.5, -2.0, 3.4), (41.0, 12.0, 4.6), 50)
    p = C.people["p1k"]; p.at(px, py, PAVE, yaw=yaw_to(c[0] - px, c[1] - py)); p.face("smug", t)
    p.pose(aR=(20, 130 + 20 * math.sin(t * 12)), aL=(4, 6), head=(-6, 0, -6))
    badge(C, "1k", p, px, py, c, bob_t=t)
    fill(C, (41, 2, 7), 2600)


def _giant(C, t, face, cx):
    g = C.giant; size(g, GS); g.at(*GIANT, 0.6, yaw=yaw_to(cx - GIANT[0], 0 - GIANT[1])); g.face(face, t)
    return g, head_z(g, z0=0.6)


def million(C, t, T):
    """My neighbor has three million.  -- from his giant sneakers the camera tilts up his body into the sky."""
    noon(); E.use("city", "rex", *C.always)
    g, hz = _giant(C, t, "smug", 60.0); g.pose(aL=(4, 6), aR=(4, 6))
    k = ease_in(ramp(t, 0.05, T))
    c = cam((GIANT[0] - 115.0, -6.0, 3.0), (GIANT[0], GIANT[1], lerp(6.0, hz * 0.8, k)), lerp(40, 62, k))
    badge(C, "3m", g, *GIANT, c, z0=0.6, k=0.5)


def clouds_shot(C, t, T):
    """His head is above the clouds.  -- level with the cloud layer: his head and shoulders stick out of it."""
    noon(); E.use("city", "rex", *C.always)
    g, hz = _giant(C, t, "smug", GIANT[0] - 60); g.pose(head=(-4, 8, wig(t, 4, 3)), aL=(4, 6), aR=(4, 6))
    c = (GIANT[0] - 5.0 * GS + 3 * t, -8.0, hz + 0.25 * GS)
    cam(c, (GIANT[0], GIANT[1], hz - 0.45 * GS), 50)
    badge(C, "3m", g, *GIANT, c, z0=0.6, k=0.5, bob_t=t)


def plane(C, t, T):
    """He high-fives airplanes.  -- a jet crosses right in front of him; his raised hand slaps its wing."""
    noon(); E.use("city", "rex", *C.always)
    g, hz = _giant(C, t, "wired" if t > 0.35 else "happy", GIANT[0] - 60)
    slap = pop(t, 0.35, 0.12)
    g.pose(aR=(10 + 10 * slap, 150), aL=(4, 6), head=(-10, -16, 0))
    py = lerp(-40, 40, t / T)
    E.put(C.plane, (GIANT[0] - 0.5 * GS, py, hz + 0.75 * GS + 2 * slap), 1.0, (8 * slap, 0, 90))
    cam((GIANT[0] - 5.2 * GS, -10.0, hz + 0.35 * GS), (GIANT[0], GIANT[1], hz + 0.1 * GS), 54)


def me(C, t, T):
    """Me? Three followers.  -- from above: tiny Kip alone on the paving, badge 3."""
    noon(); E.use("city", "kip", *C.always)
    k = ease(ramp(t, 0, T))
    c = cam((HERO[0] + 1.4, HERO[1] - 6.0, lerp(7.4, 6.6, k)), (HERO[0], HERO[1], 1.0), 40)
    h = C.hero; h.at(*HERO, PAVE, yaw=yaw_to(c[0] - HERO[0], c[1] - HERO[1])); h.face("c_tired" if t < 0.4 else "smug", t)
    h.pose(head=(-16, 0, 0), aL=(4, 6), aR=(4, 6))
    badge(C, "3", h, *HERO, c, bob_t=t)


def mom(C, t, T):
    """My mom, my grandma, and a pigeon.  -- mom and grandma wave behind him; a pigeon lands on his head."""
    noon(); E.use("city", "kip", "mom", "gran", *C.always)
    c = cam((HERO[0] + 0.6, HERO[1] - 9.0, 3.8), (HERO[0], HERO[1] + 1.0, 3.4), 46)
    h = C.hero; h.at(*HERO, PAVE, yaw=yaw_to(c[0] - HERO[0], c[1] - HERO[1])); h.face("smug", t); h.pose(aL=(4, 6), aR=(4, 6))
    m = C.mom; m.at(HERO[0] - 2.2, HERO[1] + 1.6, PAVE, yaw=15); m.face("mom", t); m.pose(aR=(20, 120 + 25 * math.sin(t * 12)), aL=(4, 6))
    g = C.gran; g.at(HERO[0] + 2.2, HERO[1] + 1.4, PAVE, yaw=-15); g.face("happy", t); g.pose(aL=(20, 120 + 25 * math.sin(t * 12 + 1)), aR=(4, 6))
    land = ease_out(ramp(t, 0.6, 1.1)); top = PAVE + (h.LH + h.TH + h.HH) * h.scale + 0.25
    E.put(C.pig, (HERO[0] + lerp(4.0, 0.0, land), HERO[1] - 0.1, top + lerp(3.0, 0.0, land)), 0.55, (0, 0, -90))
    badge(C, "3", h, *HERO, c, bob_t=t, k=1.0)
    fill(C, (HERO[0], HERO[1] - 5, 4), 1500)


def _bench(C, t, face, phone_key):
    h = C.hero; h.at(BENCH[0], BENCH[1] - 0.2, SEAT - 2.0 * h.scale + 0.05, yaw=0); h.face(face, t)
    h.pose(lean=(-4, 0, 0), head=(10, 0, 0), aL=(60, 4), aR=(60, 4), lL=88, lR=88)
    for k, o in C.scr.items(): o.hide_render = k != phone_key


def post(C, t, T):
    """Then I posted one video.  -- over Kip's shoulder on a bench: the phone, a thumb, POST."""
    noon(); E.use("city", "kip", *C.always)
    _bench(C, t, "happy", "ph_upload")
    E.put(C.phone, (BENCH[0], BENCH[1] - 1.5, 2.9), 0.75, (-12, 0, 0))
    k = ease(ramp(t, 0, T))
    cam((BENCH[0] + 0.5, BENCH[1] - lerp(5.2, 4.4, k), 4.0), (BENCH[0], BENCH[1] - 1.5, 2.7), 40)
    fill(C, (BENCH[0], BENCH[1] - 4, 4), 1200)


def viral(C, t, T):
    """It went viral.  -- the screen flips to VIRAL! and +1K bubbles burst out of the phone."""
    noon(); E.use("city", "kip", *C.always)
    _bench(C, t, "shock", "ph_viral")
    E.put(C.phone, (BENCH[0] + 0.6, BENCH[1] - 1.5, 2.6 + 0.04 * math.sin(t * 60)), 0.75, (-12, 0, 6 * math.sin(t * 40)))
    c = cam((BENCH[0] + 0.3, BENCH[1] - 5.0, 3.6), (BENCH[0], BENCH[1] - 1.5, 3.2), 44)
    pops(C, t, C.plus, (BENCH[0], BENCH[1] - 2.2, 3.0), c, n=8, spread=2.2, rise=3.4, size_k=0.8)
    fill(C, (BENCH[0], BENCH[1] - 4, 4), 1400)


def grow(C, t, T):
    """I shot past the rooftops.  -- standing on the avenue Kip balloons up past the towers, +1K bubbles everywhere."""
    noon(); E.use("city", "kip", *C.always)
    k = ease_in(ramp(t, 0, T)); s = lerp(0.9, 20.0, k)
    h = C.hero; size(h, s); c = (GROW[0] - 64.0, -4.0, 6.0)
    h.at(*GROW, 0.6, yaw=yaw_to(c[0] - GROW[0], c[1] - GROW[1])); h.face("shock", t); h.pose(aL=(10, 40), aR=(10, 40), head=(-8, 0, 0))
    hz = head_z(h, z0=0.6)
    cam(c, (GROW[0], GROW[1], max(6.0, hz * 0.75)), 62)
    pops(C, t, C.plus, (GROW[0] - 2 - 0.6 * s, GROW[1], hz * 0.6), c, n=10, spread=3 + s * 0.6, rise=6 + s, size_k=1.2 + s * 0.15, axis="y")
    badge(C, "24m", h, *GROW, c, z0=0.6, k=0.6)


def past(C, t, T):
    """Past the clouds. Past the planes.  -- the camera rides up with his head through the clouds; a jet passes under his chin."""
    noon(); E.use("city", "kip", *C.always)
    s = lerp(19.0, HS, ease_out(ramp(t, 0, T)))
    h = C.hero; size(h, s); hz = head_z(h, z0=0.6)
    c = (GROW[0] - 4.6 * s, -10.0, max(hz + 0.25 * s, CLOUD_Z + 16.0))
    h.at(*GROW, 0.6, yaw=yaw_to(c[0] - GROW[0], c[1] - GROW[1])); h.face("shock" if t < 0.7 else "scared", t); h.pose(aL=(6, 20), aR=(6, 20), head=(-4, 0, 0))
    E.put(C.plane2, (GROW[0] - 1.2 * s, lerp(45, -45, t / T), hz - 1.3 * s), 1.0, (0, 0, -90))
    cam(c, (GROW[0], GROW[1], hz - 0.5 * s), 56)


def stuck(C, t, T):
    """Nobody can hear me up here.  -- alone in deep blue sky, clouds far below; Kip shouts down."""
    E.mood("fl_high"); E.use("city", "kip", *C.always)
    h = C.hero; size(h, HS); hz = head_z(h, z0=0.6)
    c = (GROW[0] - 3.6 * HS, -10.0, hz + 0.45 * HS)
    h.at(*GROW, 0.6, yaw=yaw_to(c[0] - GROW[0], c[1] - GROW[1])); h.face("shock", t)
    h.pose(head=(20, 0, wig(t, 3, 5)), aL=(60, 30), aR=(60, 30), lean=(8, 0, 0))
    k = ease(ramp(t, 0, T))
    cam((c[0] - 0.3 * HS * k, c[1], c[2] + 0.2 * HS * k), (GROW[0], GROW[1], hz - 0.5 * HS), lerp(56, 64, k))


def unfollow(C, t, T):
    """So I begged everyone to unfollow me.  -- he holds up PLEASE UNFOLLOW ME; -1K bubbles rain down; his badge counts down."""
    E.mood("fl_high"); E.use("city", "kip", *C.always)
    h = C.hero; size(h, HS); hz = head_z(h, z0=0.6)
    c = (GROW[0] - 3.8 * HS, -6.0, hz - 0.3 * HS)
    h.at(*GROW, 0.6, yaw=yaw_to(c[0] - GROW[0], c[1] - GROW[1])); h.face("scared", t)
    h.pose(aL=(70, 4), aR=(70, 4), head=(6, 0, wig(t, 4, 6)))
    for k, o in C.scr.items(): o.hide_render = k != "ph_unfollow"
    px, pz = GROW[0] - 1.1 * HS, hz - 1.0 * HS
    E.put(C.phone, (px, GROW[1], pz + 0.02 * HS * math.sin(t * 9)), 0.42 * HS, (0, 0, yaw_to(c[0] - px, c[1] - GROW[1])))
    pops(C, t, C.minus, (GROW[0] - 1.4 * HS, GROW[1], hz + 0.6 * HS), c, n=8, spread=0.55 * HS, rise=1.2 * HS, size_k=0.2 * HS, down=True, axis="y")
    key = "24m" if t < T * 0.4 else ("800k" if t < T * 0.75 else "40k")
    badge(C, key, h, *GROW, c, z0=0.6, k=0.5)
    cam(c, (GROW[0], GROW[1], hz - 0.65 * HS), 58)


def loop(C, t, T):
    """And now...  -- back on the paving, knee-height again; push into his face."""
    noon(); E.use("city", "kip", "p1k", "p40k", *C.always)
    k = ease_out(ramp(t, 0, T * 0.85))
    c = cam(lerp3((HERO[0] + 1.0, HERO[1] - 6.6, 2.4), (HERO[0] + 0.3, HERO[1] - 3.0, 2.2), k), (HERO[0], HERO[1], lerp(2.4, 2.3, k)), lerp(50, 40, k))
    h = C.hero; h.at(*HERO, PAVE, yaw=yaw_to(c[0] - HERO[0], c[1] - HERO[1])); h.face("c_tired", t)
    h.pose(head=(-14, 0, 0), aL=(2, 6), aR=(2, 6))
    a = C.people["p1k"]; a.at(HERO[0] - 2.6, HERO[1] + 1.2, PAVE, yaw=20); a.face("happy", t); a.pose(aL=(4, 6), aR=(4, 6))
    b = C.people["p40k"]; b.at(HERO[0] + 3.2, HERO[1] + 1.8, PAVE, yaw=-20); b.face("smug", t); b.pose(aL=(4, 6), aR=(4, 6))
    badge(C, "3", h, *HERO, c, bob_t=t)


SHOTS = {"hook": hook, "rule": rule, "ten": ten, "thousand": thousand, "million": million, "clouds": clouds_shot,
         "plane": plane, "me": me, "mom": mom, "post": post, "viral": viral, "grow": grow, "past": past,
         "stuck": stuck, "unfollow": unfollow, "loop": loop}
