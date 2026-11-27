"""The scene file for "In This Town, Everyone Is Gay. Except Me."
City set at sunset (rt_city.py), our faces (rt_faces_city.py) and cast kit (rt_cast.py).
New props here: rainbow crosswalk, rainbow flags on the lamp poles, a three-tier wedding cake with two
tiny grooms on top, rainbow confetti, a pride billboard (texture "pride_sign" in rt_faces_city.py)."""
import math
import rt_engine as E
import rt_city as CT
from rt_engine import M, Mesher, lerp, lerp3, ease, ease_out, ramp, pop, wig
from rt_cast import person, glasses, hoodie, scarf, backpack, headphones, party_hat, suit, heart

PAVE = CT.PAVE_Z
RAINBOW = [(228, 40, 50), (255, 140, 20), (255, 222, 40), (30, 170, 70), (40, 90, 230), (130, 40, 170)]
COUPLES = [(-9.0, 15.8), (3.0, 16.2), (11.0, 15.6), (25.0, 16.0)]
XW = -30.0                       # the crosswalk we paint rainbow
STAGE = (-14.0, 16.6)            # where Rafi stands to come out
FLAG_X = [x for x in range(-150, 600, 24) if -80 < x < 120]


class Ctx: pass


def yaw_to(dx, dy): return math.degrees(math.atan2(dx, -dy))


def rmats(tag):
    return [M(f"rb_{tag}{k}", c, rough=0.7, tex="fabric", ts=0.6) for k, c in enumerate(RAINBOW)]


# ------------------------------------------------------------------ props (static town dressing)
def rainbow_crosswalk(coll):
    ms = [Mesher() for _ in RAINBOW]
    for k in range(10): ms[k % 6].box((6.0, 1.2, 0.06), (XW, -11 + k * 2.45, 0.11), bevel=0)
    for i, m in enumerate(ms): m.make(f"xw{i}", M(f"xw_paint{i}", RAINBOW[i], rough=0.6), coll, False)


def flags(coll):
    """A rainbow banner hanging off every lamp pole near the action, both sides of the avenue."""
    ms = [Mesher() for _ in RAINBOW]
    for x in FLAG_X:
        for sy in (-1, 1):
            for k in range(6): ms[k].box((2.2, 0.08, 0.5), (x + 1.3, sy * 13.2, 8.4 - k * 0.5), bevel=0.01)
    for i, (m, mat) in enumerate(zip(ms, rmats("flag"))): m.make(f"flag{i}", mat, coll, False)
    pole = Mesher()
    for x in FLAG_X:
        for sy in (-1, 1): pole.box((2.6, 0.1, 0.1), (x + 1.3, sy * 13.2, 8.7), bevel=0.02)
    pole.make("flag_rods", M("flag_rod", (40, 42, 50)), coll, False)


def tiny_groom(ms_suit, ms_skin, ms_shirt, x):
    ms_suit.box((0.36, 0.26, 0.42), (x, 0, 0.21), bevel=0.03)
    ms_suit.box((0.4, 0.28, 0.48), (x, 0, 0.66), bevel=0.04)
    ms_shirt.box((0.12, 0.04, 0.4), (x, -0.13, 0.68), bevel=0.01)
    ms_skin.box((0.3, 0.28, 0.3), (x, 0, 1.06), bevel=0.05)
    ms_suit.box((0.32, 0.3, 0.1), (x, 0, 1.24), bevel=0.03)


def wedding_cake(coll):
    root = E.empty("wcake", coll)
    t = Mesher(); t.box((3.4, 2.2, 0.2), (0, 0, 2.0), bevel=0.04)
    for dx in (-1.5, 1.5):
        for dy in (-0.9, 0.9): t.box((0.16, 0.16, 1.9), (dx, dy, 0.95), bevel=0.02)
    t.make("wc_table", M("wc_table", (190, 136, 90), tex="planks", ts=0.3), coll, True, root)
    Mesher().box((3.6, 2.4, 0.06), (0, 0, 2.13), bevel=0.02).make("wc_cloth", M("wc_cloth", (250, 248, 244), rough=0.8, tex="fabric"), coll, True, root)
    c = Mesher(); c.cyl(0.95, 0.7, (0, 0, 2.5), n=24); c.cyl(0.7, 0.6, (0, 0, 3.15), n=24); c.cyl(0.46, 0.5, (0, 0, 3.7), n=24)
    c.make("wc_tiers", M("wc_icing", (252, 246, 240), rough=0.55), coll, True, root)
    rings = [Mesher() for _ in RAINBOW]
    for k in range(6): rings[k].cyl(0.97 - 0.0 * k, 0.1, (0, 0, 2.2 + k * 0.1), n=24)
    for i, r in enumerate(rings): r.make(f"wc_ring{i}", M(f"wc_ring{i}", RAINBOW[i], rough=0.5), coll, True, root)
    su, sk, sh = Mesher(), Mesher(), Mesher()
    for x in (-0.2, 0.2): tiny_groom(su, sk, sh, x)
    top = E.empty("wc_top", coll, root, (0, 0, 3.95))
    su.make("wc_suits", M("wc_suit", (26, 26, 32)), coll, True, top); sk.make("wc_skin", M("wc_skin", (226, 186, 150)), coll, True, top)
    sh.make("wc_shirt", M("wc_shirtm", (250, 250, 250)), coll, True, top)
    return root


def confetti(coll, n=36):
    out = []
    for i in range(n):
        out.append(E.part(f"conf{i}", M(f"conf_m{i % 6}", RAINBOW[i % 6], rough=0.5, emit=RAINBOW[i % 6], emit_k=0.4), coll, (0.28, 0.06, 0.2), bevel=0.01))
    return out


def stage_box(coll):
    root = E.empty("stage", coll)
    Mesher().box((2.6, 2.0, 0.8), (0, 0, 0.4), bevel=0.06).make("stage_b", M("stage_wood", (150, 100, 70), tex="planks", ts=0.4), coll, True, root)
    return root


# ------------------------------------------------------------------ build
def add_hat(ch, rgb):
    before = set(ch.c.objects); party_hat(ch, rgb)
    return [o for o in ch.c.objects if o not in before]


def build():
    C = Ctx()
    C.city = CT.City()
    sc = E.coll("townstatic"); rainbow_crosswalk(sc); flags(sc)
    # Rafi: brick-red hoodie, curtain hair, headphones round the neck
    C.hero = person("rafi", (178, 58, 50), (32, 32, 40), (200, 150, 116), "curtain", (34, 26, 24), scale=0.92, h2=(240, 230, 210))
    hoodie(C.hero, string=(250, 236, 200)); headphones(C.hero, (240, 240, 244))
    C.hero_hat = add_hat(C.hero, (90, 200, 255))
    # Leo, the best friend: teal shirt, afro, round glasses
    C.leo = person("leo", (36, 110, 120), (40, 40, 50), (236, 198, 170), "afro", (66, 40, 26), scale=0.96, h2=(240, 230, 220))
    glasses(C.leo)
    # four same-gender couples
    looks = [((40, 40, 52), (64, 60, 76), (172, 118, 86), "buzz", (24, 22, 24), "shades"),
             ((214, 160, 60), (44, 44, 54), (240, 204, 176), "curtain", (226, 190, 110), None),
             ((150, 60, 120), (36, 36, 44), (226, 182, 150), "bob", (236, 120, 160), "glasses"),
             ((60, 70, 120), (50, 50, 62), (120, 80, 58), "pony", (30, 24, 24), "scarf"),
             ((70, 120, 80), (30, 30, 36), (246, 210, 186), "beanie", (200, 64, 54), "backpack"),
             ((236, 236, 236), (52, 60, 90), (200, 150, 116), "capback", (40, 30, 26), None),
             ((236, 120, 80), (40, 40, 48), (214, 168, 132), "bob", (28, 24, 28), None),
             ((120, 100, 180), (34, 34, 40), (96, 64, 48), "afro", (26, 22, 20), "hoodie")]
    C.crowd = []
    for i, (sh, pa, sk, hs, hc, ex) in enumerate(looks):
        p = person(f"c{i}", sh, pa, sk, hs, hc, scale=0.94 + 0.05 * (i % 3), h2=[(240, 230, 220), (236, 236, 236), (200, 64, 54), (236, 120, 56)][i % 4])
        if ex == "glasses": glasses(p)
        if ex == "shades": glasses(p, shades=True)
        if ex == "backpack": backpack(p, (230, 170, 60))
        if ex == "scarf": scarf(p, (255, 222, 40))
        if ex == "hoodie": hoodie(p)
        C.crowd.append(p)
    C.crowd_hats = []
    for i, rgb in zip((0, 2, 5, 6, 7), ((255, 110, 170), (255, 222, 40), (120, 230, 140), (255, 140, 60), (170, 120, 255))):
        C.crowd_hats += add_hat(C.crowd[i], rgb)
    # two grooms for the wedding
    C.g1 = person("groom1", (26, 26, 32), (26, 26, 32), (172, 118, 86), "buzz", (24, 22, 24), scale=0.98); suit(C.g1)
    C.g2 = person("groom2", (40, 44, 70), (40, 44, 70), (240, 204, 176), "curtain", (150, 90, 50), scale=0.94); suit(C.g2, jacket=(40, 44, 70))
    pc = E.coll("props")
    C.cake = wedding_cake(pc); C.stage = stage_box(pc); C.conf = confetti(pc)
    C.hearts = [heart(f"h{i}", pc, rgb=[(255, 92, 150), (255, 130, 170), (255, 70, 110)][i % 3], size=0.8 + 0.15 * (i % 3)) for i in range(12)]
    C.bigheart = heart("bigheart", pc, rgb=(255, 60, 110), emit=2.2, size=1.6)
    C.props = [C.cake, C.stage, C.bigheart] + C.conf + C.hearts
    bc = E.coll("billboard")
    C.sign = E.picture("pridesign", "pride_sign", bc, 10.0, 4.0, (40, -20.6, 15), yaw=180, emit=2.4, thick=0.3, back=(20, 20, 26))
    L = E.coll("lights")
    C.L1 = E.point_light("L1", L, (0, 0, -100), (255, 255, 255), 0.0, radius=2.0, shadow=False)
    C.always = ("lights", "props", "townstatic")
    return C


def reset(C):
    for p in C.props: E.gone(p)
    C.L1.data.energy = 0.0
    C.city.set_sun(0.6); C.city.lamps(0.5); C.city.windows(1.0)
    for o in C.hero_hat + C.crowd_hats: o.hide_render = True


def fill(C, pos, watts=2400, rgb=(255, 180, 170)):
    C.L1.location = pos; C.L1.data.color = E.lin(rgb)[:3]; C.L1.data.energy = watts


def day(k=1.0): E.mood("sunset", k)


def hearts(C, t, centre, n=4, start=0, spread=1.6, rise=1.4, size=1.0):
    for j in range(n):
        h = C.hearts[(start + j) % len(C.hearts)]
        u = (t * 0.9 + j / n) % 1.0
        s = size * min(1.0, u * 6, (1 - u) * 5)
        E.put(h, (centre[0] + math.sin(j * 2.1) * spread * 0.6 + 0.3 * math.sin(u * 6 + j), centre[1] - 0.3, centre[2] + rise * 2.2 * u), s,
              (0, 10 * math.sin(u * 5 + j), 0))


def rain_confetti(C, t, cx, cy, w=8.0, top=10.0):
    for j, c in enumerate(C.conf):
        u = (t * 0.7 + j * 0.137) % 1.0
        E.put(c, (cx - w / 2 + (j * 2.37) % w, cy - 1.5 + (j % 5) * 0.7, top - (top - 1.0) * u), 1.0, (j * 37 + 400 * u, j * 53 + 300 * u, j * 11))


def couple(a, b, x, y, t, face_a="wired", face_b="wired", ph=0.0):
    sw = wig(t, 0.8, 3, ph)
    a.at(x - 1.25, y, PAVE, yaw=35); b.at(x + 1.25, y, PAVE, yaw=-35)
    a.face(face_a, t + ph); b.face(face_b, t + ph + 1)
    a.pose(head=(4, 0, -10 + sw), lean=(0, 0, -4), aL=(10, 42), aR=(4, 6))
    b.pose(head=(4, 0, 10 - sw), lean=(0, 0, 4), aR=(10, 42), aL=(4, 6))


def all_couples(C, t, which=(0, 1, 2, 3), hearts_on=True):
    for k in which:
        x, y = COUPLES[k]; couple(C.crowd[2 * k], C.crowd[2 * k + 1], x, y, t, ph=k)
        if hearts_on: hearts(C, t + k * 0.3, (x, y, 5.6), n=2, start=k * 3, spread=1.0, size=0.8)


def cn(*idx): return [f"c{i}" for i in idx]


# ------------------------------------------------------------------ the shots
def hook(C, t, T):
    """Everyone in my town is gay.  -- low on the avenue at sunset: couples all down the pavement, rainbow flags, hearts."""
    day(); E.use("city", *cn(*range(8)), *C.always)
    all_couples(C, t)
    fill(C, (-6, 8, 6), 2600)
    k = ease_out(ramp(t, 0, T))
    E.cam((lerp(-18, -15, k), 4.5, lerp(3.2, 3.8, k)), (10, 15.6, lerp(4.6, 4.2, k)), lerp(44, 40, k))


def except_(C, t, T):
    """Except me.  -- Rafi alone at the kerb, arms crossed, a couple glowing behind him."""
    day(); E.use("city", "rafi", *cn(0, 1, 2, 3), *C.always)
    all_couples(C, t, which=(0, 1))
    cam = (6.5, 4.8, 4.2); h = C.hero; h.at(1.0, 9.6, 0.05, yaw=yaw_to(cam[0] - 1.0, cam[1] - 9.6)); h.face("smug", t)
    h.pose(head=(-6, 0, wig(t, 0.6, 3)), lean=(-4, 0, 0), aL=(2, 4), aR=(2, 4))
    fill(C, (5, 6, 6), 2400)
    E.cam((cam[0] - 0.3 * t, cam[1], cam[2]), (1.0, 9.6, 4.0), 46)


def rule(C, t, T):
    """In this town, the crosswalks are rainbows.  -- high over the rainbow crosswalk; a couple strolls across hand in hand."""
    day(); E.use("city", "c4", "c5", *C.always)
    y = lerp(5.0, 0.5, t / T)
    for p, dx in ((C.crowd[4], -1.0), (C.crowd[5], 1.0)):
        p.at(XW + dx, y, 0.05, yaw=0); p.walk(t * 8 + (0 if dx < 0 else 1.6)); p.face("happy", t)
    fill(C, (XW + 4, -6, 8), 2600)
    k = ease(ramp(t, 0, T))
    E.cam((XW + lerp(4.0, 3.0, k), -15.0, lerp(13.0, 11.5, k)), (XW, 1.0, 0.0), lerp(50, 46, k))


def cake(C, t, T):
    """Every wedding cake has two grooms.  -- close on two tiny grooms on top, pull back to the real two grooms behind it."""
    day(); E.use("city", "groom1", "groom2", *C.always)
    x0, y0 = 30.0, 15.4
    E.put(C.cake, (x0, y0, PAVE), 1.0, (0, 0, 0))
    couple(C.g1, C.g2, x0, y0 + 2.2, t, face_a="mom", face_b="wired")
    if t > 0.5: hearts(C, t - 0.5, (x0, y0 + 2.0, 5.6), n=3, start=0, size=0.9)
    fill(C, (x0 + 1, y0 - 6, 6), 2800)
    k = ease(ramp(t, 0.15, T))
    E.cam(lerp3((x0 + 0.3, y0 - 5.0, 4.6), (x0 + 1.0, y0 - 9.0, 4.9), k), lerp3((x0, y0, 4.2), (x0, y0 + 1.4, 4.4), k), lerp(34, 46, k))


def pride(C, t, T):
    """Pride Month lasts all year.  -- the big billboard reads PRIDE MONTH: JAN - DEC; flags line the avenue."""
    day(); E.use("city", "billboard", *C.always)
    k = ease(ramp(t, 0, T))
    E.cam((lerp(39.0, 39.6, k), lerp(1.5, -1.0, k), lerp(11.5, 12.5, k)), (40, -20.6, 14.2), lerp(50, 46, k))


def _stage(C, t):
    E.put(C.stage, (STAGE[0], STAGE[1], PAVE), 1.0, (0, 0, 0))
    return C.hero.at(STAGE[0], STAGE[1], PAVE + 0.8, yaw=0)


def _audience(C, t, face, cheer=0.0, hands_up=0.0, spots=None):
    spots = spots or [(-18.4, 13.2), (-16.4, 12.7), (-11.6, 12.7), (-9.6, 13.2), (-17.4, 10.4), (-10.6, 10.4)]
    for i, (x, y) in zip((0, 1, 2, 3, 6, 7), spots):
        p = C.crowd[i]; p.at(x, y, PAVE if y > 12.1 else 0.05, yaw=yaw_to(STAGE[0] - x, STAGE[1] - y)); p.face(face, t + i)
        cl = cheer * 30 * abs(math.sin(t * 14 + i))
        p.pose(aL=(20 + 50 * hands_up, 10 + 60 * hands_up + cl), aR=(20 + 50 * hands_up, 10 + 60 * hands_up + cl), head=(-8 * hands_up, 0, 0),
               bob=0.12 * cheer * abs(math.sin(t * 7 + i)))


def cameout(C, t, T):
    """So I came out.  -- Rafi climbs on a crate in front of the whole street; over the crowd's shoulders."""
    day(0.95); E.use("city", "rafi", *cn(0, 1, 2, 3, 6, 7), *C.always)
    _stage(C, t); h = C.hero; h.face("scared", t)
    h.pose(head=(4, 0, wig(t, 0.5, 4)), aL=(4, 6), aR=(70 + 30 * ease_out(ramp(t, 0.1, 0.4)), 30))
    _audience(C, t, "happy")
    fill(C, (STAGE[0] + 2, STAGE[1] - 6, 6), 2600)
    E.cam((STAGE[0] + 0.8, lerp(4.0, 4.8, t / T), 8.4), (STAGE[0], STAGE[1], 5.0), 48)


def straight(C, t, T):
    """As straight.  -- close on Rafi, arms wide, proud as anything."""
    day(0.95); E.use("city", "rafi", *C.always)
    _stage(C, t); h = C.hero; h.face("c_grin" if t > 0.1 else "scared", t)
    o = ease_out(ramp(t, 0, 0.2)); h.pose(head=(-8 * o, 0, 6 * o), aL=(20, 20 + 80 * o), aR=(20, 20 + 80 * o), lean=(-6 * o, 0, 0))
    fill(C, (STAGE[0] + 1, STAGE[1] - 5, 6), 2600)
    E.cam((STAGE[0] + 0.4, STAGE[1] - lerp(5.4, 4.8, t / T), 5.3), (STAGE[0], STAGE[1], 5.2), 36)


def gasp(C, t, T):
    """Everyone gasped.  -- reverse shot from behind Rafi: the whole crowd, hands on faces."""
    day(0.95); E.use("city", *cn(0, 1, 2, 3, 6, 7), *C.always)
    _audience(C, t, "shock", hands_up=ease_out(ramp(t, 0, 0.15)),
              spots=[(-15.4, 13.4), (-12.6, 13.4), (-16.8, 11.4), (-11.2, 11.4), (-14.0, 11.8), (-14.0, 9.6)])
    fill(C, (STAGE[0], STAGE[1] - 1, 7), 3000)
    E.cam((STAGE[0] + 0.3, 20.2, lerp(7.6, 7.2, t / T)), (STAGE[0], 11.6, 3.6), 56)


def party(C, t, T):
    """Then they threw me a party anyway.  -- party hats, a rainbow cake, confetti; Rafi grinning in the middle."""
    day(); E.use("city", "rafi", *cn(0, 2, 5, 6, 7), *C.always)
    for o in C.hero_hat + C.crowd_hats: o.hide_render = False
    hx, hy = STAGE[0], STAGE[1] + 0.4
    h = C.hero; h.at(hx, hy, PAVE, yaw=0); h.face("c_grin", t)
    h.pose(aL=(20, 60 + 20 * math.sin(t * 9)), aR=(20, 60 + 20 * math.sin(t * 9 + 1)), bob=0.15 * abs(math.sin(t * 7)))
    E.put(C.cake, (hx + 2.6, hy - 2.4, PAVE), 1.0, (0, 0, 0))
    for i, (dx, dy) in zip((0, 2, 5, 6, 7), ((-3.4, 0.4), (3.4, 0.4), (-2.2, 2.2), (2.2, 2.2), (0.0, 3.2))):
        p = C.crowd[i]; p.at(hx + dx, hy + dy, PAVE, yaw=-dx * 8); p.face("wired", t + i)
        cl = 30 * abs(math.sin(t * 14 + i)); p.pose(aL=(70, -10 + cl * 0.4), aR=(70, -10 + cl * 0.4), bob=0.1 * abs(math.sin(t * 7 + i)))
    rain_confetti(C, t, hx, hy - 1.0, w=9.0, top=11.0)
    fill(C, (hx, hy - 7, 6), 3000)
    E.cam((hx + 0.6, lerp(6.6, 7.2, t / T), 5.4), (hx + 0.4, hy, 4.6), 54)


def _pair(C, t, x, y):
    h, l = C.hero, C.leo
    h.at(x - 1.2, y, PAVE, yaw=25); l.at(x + 1.2, y, PAVE, yaw=-25)
    return h, l


def hold(C, t, T):
    """Then my best friend held my hand.  -- Leo reaches over and takes Rafi's hand; Rafi freezes."""
    day(0.9); E.use("city", "rafi", "leo", *C.always)
    x, y = 3.0, 16.2; h, l = _pair(C, t, x, y)
    g = ease_out(ramp(t, 0.2, 0.55))
    l.face("happy", t); l.pose(head=(4, 0, 8 * g), aR=(4, 6), aL=(4 + 8 * g, 6 + 36 * g), lean=(0, 0, 3 * g))
    h.face("shock" if t > 0.55 else "happy", t); h.pose(head=(-4, -10 * g, 0), aR=(4 + 8 * g, 6 + 36 * g), aL=(4, 6))
    if t > 0.6: E.put(C.hearts[0], (x, y - 1.3, 2.6 + 0.4 * (t - 0.6)), min(1.0, (t - 0.6) * 5) * 0.7, (0, 0, 0))
    fill(C, (x, y - 6, 5), 2600)
    k = ease(ramp(t, 0, T))
    E.cam((x + lerp(1.0, 0.4, k), y - lerp(9.0, 8.0, k), lerp(4.0, 4.4, k)), (x, y, lerp(3.6, 4.2, k)), 46)


def backflip(C, t, T):
    """And my heart did a backflip.  -- a big heart pops out of Rafi's chest and flips; star eyes."""
    day(0.9); E.use("city", "rafi", "leo", *C.always)
    x, y = 3.0, 16.2; h, l = _pair(C, t, x, y)
    l.face("happy", t); l.pose(aL=(12, 42), aR=(4, 6), head=(4, 0, 8))
    h.face("wired", t); h.pose(head=(-6, -14, -6), aR=(12, 42), aL=(4, 6), lean=(-3, 0, 0), bob=0.08 * abs(math.sin(t * 9)))
    hx, hy = x - 1.2, y
    up = ease_out(ramp(t, 0, 0.25)); spin = 360 * ease(ramp(t, 0.2, 0.75))
    E.put(C.bigheart, (hx + 0.1, hy - 1.9, 2.3 + 0.6 * up + 0.5 * math.sin(math.radians(spin) / 2)), 0.2 + 0.35 * up, (spin, 0, 0))
    fill(C, (hx, hy - 5, 5), 2600, rgb=(255, 160, 190))
    E.cam((hx + 0.2, hy - 6.6, 4.6), (hx - 0.6, hy, 4.2), 46)


def loop(C, t, T):
    """So now I keep telling myself...  -- Rafi turns to camera, nervous; push into his face; Leo smiles behind."""
    day(0.9); E.use("city", "rafi", "leo", *C.always)
    x, y = 3.0, 16.2; h, l = _pair(C, t, x, y)
    h.at(x - 1.2, y, PAVE, yaw=lerp(25, 0, ease_out(ramp(t, 0, 0.3))))
    l.face("mom", t); l.pose(aL=(12, 42), aR=(4, 6), head=(4, 0, 10))
    h.face("scared" if t < 0.5 else "smug", t); h.pose(head=(4, 0, wig(t, 4, 6)), aR=(12, 42), aL=(20, 8))
    k = ease_out(ramp(t, 0, T * 0.85)); hx = x - 1.2
    fill(C, (hx, y - 5, 5), 2600)
    E.cam(lerp3((hx + 0.8, y - 7.0, 4.4), (hx + 0.1, y - 4.2, 4.5), k), lerp3((x - 0.4, y, 4.0), (hx, y, 4.4), k), lerp(44, 30, k))


SHOTS = {"hook": hook, "except": except_, "rule": rule, "cake": cake, "pride": pride, "cameout": cameout,
         "straight": straight, "gasp": gasp, "party": party, "hold": hold, "backflip": backflip, "loop": loop}
