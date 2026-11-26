"""The scene file for "In This Town, Everyone Falls In Love. Except Me."
City set (rt_city.py, sunset + midnight), our faces (rt_faces_city.py) and cast kit (rt_cast.py)."""
import math
import rt_engine as E
import rt_city as CT
from rt_engine import M, Mesher, lerp, lerp3, ease, ease_out, ease_in, ramp, pop, wig, clamp
from rt_cast import person, glasses, hoodie, scarf, backpack, cap_front, chef_hat, party_hat, suit, heart

PAVE = CT.PAVE_Z
BENCH = (-14.0, 18.6)          # north-side bench, seat z 1.53, people sit facing -Y
SEAT = 1.53
COUPLES = [(-9.0, 15.8), (3.0, 16.2), (11.0, 15.6), (25.0, 16.0)]


class Ctx: pass


def yaw_to(dx, dy): return math.degrees(math.atan2(dx, -dy))


# ------------------------------------------------------------------ props
def bread(coll):
    root = E.empty("bread", coll); crust = M("bread", (196, 126, 58), rough=0.7, tex="noise", ts=3.0)
    ms = Mesher(); ms.blob(0.5, (0, 0, 0), (2.0, 0.95, 0.85), sub=2); ms.make("bread_m", crust, coll, True, root)
    cuts = Mesher()
    for k in (-0.5, 0, 0.5): cuts.box((0.12, 0.6, 0.06), (k, 0, 0.42), rot=(0, 0, 30), bevel=0.02)
    cuts.make("bread_cuts", M("bread_cut", (238, 200, 140)), coll, False, root)
    veil = Mesher(); veil.box((1.3, 1.0, 0.08), (0.1, 0.1, 0.5), rot=(0, -10, 0), bevel=0.04); veil.box((0.9, 0.08, 0.9), (0.2, 0.5, 0.1), rot=(0, -10, 0), bevel=0.03)
    veil.make("bread_veil", M("veil", (250, 250, 255), rough=0.6, emit=(255, 255, 255), emit_k=0.2), coll, True, root)
    return root


def mailbox(coll):
    root = E.empty("mailbox", coll); bl = M("mbox", (54, 98, 200), rough=0.4, spec=0.7); dk = M("mbox_dk", (28, 30, 40))
    ms = Mesher(); ms.box((1.6, 1.4, 2.0), (0, 0, 2.2), bevel=0.25); ms.make("mbox_b", bl, coll, True, root)
    d = Mesher(); d.box((0.24, 0.24, 1.3), (0, 0, 0.65), bevel=0.03); d.box((1.0, 0.06, 0.16), (0, -0.72, 2.7), bevel=0.02); d.make("mbox_d", dk, coll, True, root)
    return root


def traffic_light(coll):
    root = E.empty("tlight", coll); pole = M("tl_pole", (44, 46, 54), rough=0.4)
    ms = Mesher(); ms.cyl(0.2, 6.4, (0, 0, 3.2), n=10); ms.box((1.2, 1.0, 3.0), (0, 0, 7.6), bevel=0.15); ms.make("tl_body", pole, coll, True, root)
    lights = []
    for k, (rgb, z) in enumerate((((255, 60, 70), 8.6), ((255, 190, 60), 7.6), ((60, 230, 120), 6.6))):
        m = M(f"tl_lamp{k}", tuple(v // 3 for v in rgb), rough=0.2, emit=rgb, emit_k=0.0)
        Mesher().cyl(0.36, 0.2, (0, -0.55, z), rot=(90, 0, 0), n=14).make(f"tl_l{k}", m, coll, True, root); lights.append(m)
    return root, lights


def cake_table(coll):
    root = E.empty("cake", coll); wood = M("c_bench", (190, 136, 90))
    t = Mesher(); t.box((3.4, 2.0, 0.2), (0, 0, 2.0), bevel=0.04)
    for dx in (-1.5, 1.5):
        for dy in (-0.8, 0.8): t.box((0.16, 0.16, 1.9), (dx, dy, 0.95), bevel=0.02)
    t.make("cake_table", wood, coll, True, root)
    c = Mesher(); c.cyl(0.9, 0.7, (0, 0, 2.45), n=20); c.make("cake_b", M("cake", (250, 226, 236), rough=0.6), coll, True, root)
    f = Mesher(); f.cyl(0.95, 0.16, (0, 0, 2.82), n=20); f.make("cake_f", M("frost", (255, 120, 170), rough=0.5), coll, True, root)
    k = Mesher()
    for dx in (-0.25, 0.25): k.cyl(0.07, 0.5, (dx, 0, 3.15), n=8)
    k.make("cake_c", M("candle", (120, 200, 255)), coll, True, root)
    fl = Mesher()
    for dx in (-0.25, 0.25): fl.blob(0.1, (dx, 0, 3.5), (1, 1, 1.6))
    fl.make("cake_fl", M("flame", (255, 200, 90), emit=(255, 180, 70), emit_k=4.0), coll, True, root)
    return root


def cupcake(coll):
    root = E.empty("cupcake", coll)
    Mesher().cyl(0.32, 0.4, (0, 0, 0.2), n=12, r2=0.4).make("cup_b", M("cupcake_b", (120, 200, 230)), coll, True, root)
    Mesher().blob(0.4, (0, 0, 0.5), (1, 1, 0.7)).make("cup_t", M("cupcake_t", (255, 160, 200)), coll, True, root)
    Mesher().cyl(0.05, 0.4, (0, 0, 0.9), n=6).make("cup_c", M("candle", (120, 200, 255)), coll, True, root)
    return root


def big_phone(coll):
    """A phone prop with three swappable screens (love face, message, 2% battery), a tiny veil and a charger plug."""
    root = E.empty("bphone", coll)
    Mesher().box((1.3, 0.18, 2.4), (0, 0, 0), bevel=0.14).make("bphone_b", M("bphone_body", (28, 28, 34), rough=0.3), coll, True, root)
    scr = {}
    for k in ("phone_love", "phone_msg", "phone_battery"):
        scr[k] = E.picture("bp_" + k, k, coll, 1.13, 2.1, (0, -0.1, 0), parent=root, emit=1.6, thick=0.0)
    v = Mesher(); v.box((1.0, 0.5, 0.1), (0.1, 0.05, 1.3), rot=(0, -12, 0), bevel=0.04); v.box((0.8, 0.08, 1.0), (0.2, 0.25, 0.85), rot=(0, -12, 0), bevel=0.03)
    veil = v.make("bphone_veil", M("veil", (250, 250, 255)), coll, True, root)
    return root, scr, veil


# ------------------------------------------------------------------ build
def build():
    C = Ctx()
    C.city = CT.City()
    C.hero = person("milo", (40, 44, 64), (30, 30, 36), (226, 186, 150), "beanie", (226, 170, 60), scale=0.92, h2=(240, 230, 210))
    hoodie(C.hero, string=(240, 220, 160))
    C.hat = party_hat(C.hero, (255, 110, 170)); C.hatpom = [o for o in C.hero.c.objects if o.name.endswith("_pom")][0]
    C.groom = person("milo2", (26, 26, 32), (26, 26, 32), (226, 186, 150), "beanie", (226, 170, 60), scale=0.92, h2=(240, 230, 210)); suit(C.groom)
    C.baker = person("baker", (240, 238, 232), (60, 60, 70), (180, 124, 90), "none", (0, 0, 0)); chef_hat(C.baker)
    C.baker.extra("apron", (250, 250, 250), (1.7, 0.06, 2.6), (0, -0.53, 0.9), bevel=0.02, tex="fabric")
    C.mail = person("mailman", (70, 100, 170), (36, 40, 58), (120, 80, 58), "buzz", (26, 22, 20)); cap_front(C.mail, (52, 80, 150), (40, 60, 120))
    C.mail.extra("bag", (150, 100, 56), (0.5, 1.4, 1.5), (-1.25, 0.1, 0.9), bevel=0.12, tex="fabric")
    C.gran = person("grandma", (150, 110, 170), (90, 80, 96), (236, 200, 176), "bob", (214, 214, 222), scale=0.9); glasses(C.gran); scarf(C.gran, (240, 200, 210))
    C.teen = person("teen", (240, 120, 90), (50, 56, 80), (200, 150, 116), "afro", (40, 28, 24), scale=0.95); party_hat(C.teen, (90, 200, 255))
    looks = [((30, 30, 36), (60, 56, 70), (246, 210, 186), "bob", (236, 120, 160), "glasses"),
             ((58, 92, 74), (34, 34, 40), (214, 168, 132), "capback", (200, 64, 54), "hoodie"),
             ((168, 140, 204), (48, 52, 70), (226, 182, 150), "pony", (60, 40, 30), None),
             ((232, 122, 56), (90, 90, 100), (172, 118, 86), "curtain", (36, 30, 30), "scarf"),
             ((188, 158, 118), (40, 40, 48), (96, 64, 48), "buzz", (26, 26, 30), "shades"),
             ((240, 200, 210), (60, 60, 80), (240, 204, 176), "curtain", (232, 200, 120), "glasses"),
             ((72, 102, 152), (30, 30, 36), (200, 150, 116), "beanie", (90, 60, 140), "backpack"),
             ((170, 42, 52), (26, 26, 30), (226, 186, 150), "bob", (28, 24, 28), "scarf")]
    C.crowd = []
    for i, (sh, pa, sk, hs, hc, ex) in enumerate(looks):
        p = person(f"c{i}", sh, pa, sk, hs, hc, scale=0.95 + 0.05 * (i % 3), h2=[(240, 230, 220), (236, 236, 236), (200, 64, 54), (236, 120, 56)][i % 4])
        if ex == "glasses": glasses(p)
        if ex == "shades": glasses(p, shades=True)
        if ex == "backpack": backpack(p, (60, 110, 160))
        if ex == "scarf": scarf(p, (240, 236, 226))
        if ex == "hoodie": hoodie(p)
        C.crowd.append(p)
    pc = E.coll("props")
    C.bread = bread(pc); C.mbox = mailbox(pc); C.tl, C.tl_l = traffic_light(pc); C.cake = cake_table(pc); C.cup = cupcake(pc)
    C.phone, C.scr, C.veil = big_phone(pc)
    C.plug = E.part("plug", M("plug", (240, 240, 244), rough=0.5), pc, (0.4, 0.3, 0.7), bevel=0.08)
    C.hearts = [heart(f"h{i}", pc, rgb=[(255, 92, 150), (255, 130, 170), (255, 70, 110)][i % 3], size=0.8 + 0.15 * (i % 3)) for i in range(14)]
    C.props = [C.bread, C.mbox, C.tl, C.cake, C.cup, C.phone, C.plug] + C.hearts
    sc = E.coll("citysigns")
    C.clk = E.picture("clk1200", "clock_1200", sc, 9.0, 3.6, (40, -20.6, 15), yaw=180, emit=3.0, thick=0.3, back=(20, 20, 26))
    L = E.coll("lights")
    C.L1 = E.point_light("L1", L, (0, 0, -100), (255, 255, 255), 0.0, radius=2.0, shadow=False)
    C.L2 = E.point_light("L2", L, (0, 0, -100), (255, 255, 255), 0.0, radius=2.0, shadow=False)
    C.always = ("lights", "props")
    return C


def reset(C):
    for p in C.props: E.gone(p)
    for l in (C.L1, C.L2): l.data.energy = 0.0
    C.city.set_sun(0.6); C.city.lamps(0.5); C.city.windows(1.0)
    for k, o in C.scr.items(): o.hide_render = k != "phone_love"
    C.veil.hide_render = True; C.hat.hide_render = True; C.hatpom.hide_render = True
    for m in C.tl_l: E.set_emit(m, 0.0)
    E.set_emit(C.tl_l[2], 3.0)


def light(l, pos, rgb, watts):
    l.location = pos; l.data.color = E.lin(rgb)[:3]; l.data.energy = watts


def fill(C, pos, watts=2400, rgb=(255, 180, 170)): light(C.L1, pos, rgb, watts)


def day(k=1.0): E.mood("sunset", k)


def night(C):
    E.mood("city_night"); C.city.night()


def hearts(C, t, centre, n=4, start=0, spread=1.6, rise=1.4, size=1.0, delay=0.0):
    """Little hearts floating up and fading in and out above a spot."""
    for j in range(n):
        h = C.hearts[(start + j) % len(C.hearts)]
        u = ((t - delay) * 0.9 + j / n) % 1.0
        if t < delay: continue
        s = size * min(1.0, u * 6, (1 - u) * 5)
        E.put(h, (centre[0] + math.sin(j * 2.1) * spread * 0.6 + 0.3 * math.sin(u * 6 + j), centre[1] - 0.3, centre[2] + rise * 2.2 * u), s,
              (0, 10 * math.sin(u * 5 + j), 0))


def couple(a, b, x, y, t, face_a="wired", face_b="wired", ph=0.0):
    """Two people side by side, holding hands, leaning in a little."""
    sw = wig(t, 0.8, 3, ph)
    a.at(x - 1.25, y, PAVE, yaw=35); b.at(x + 1.25, y, PAVE, yaw=-35)
    a.face(face_a, t + ph); b.face(face_b, t + ph + 1)
    a.pose(head=(4, 0, -10 + sw), lean=(0, 0, -4), aL=(10, 42), aR=(4, 6))
    b.pose(head=(4, 0, 10 - sw), lean=(0, 0, 4), aR=(10, 42), aL=(4, 6))


def all_couples(C, t, which=(0, 1, 2, 3), hearts_on=True):
    for k in which:
        x, y = COUPLES[k]; couple(C.crowd[2 * k], C.crowd[2 * k + 1], x, y, t, ph=k)
        if hearts_on: hearts(C, t + k * 0.3, (x, y, 5.6), n=2, start=k * 3, spread=1.0, size=0.8)


def crowd_names(*idx): return [f"c{i}" for i in idx]


# ------------------------------------------------------------------ the shots
def hook(C, t, T):
    """Everyone in my town is in love.  -- low on the avenue at sunset: couples all down the pavement, hearts rising."""
    day(); E.use("city", *crowd_names(*range(8)), *C.always)
    all_couples(C, t)
    fill(C, (-6, 8, 6), 2600)
    k = ease_out(ramp(t, 0, T))
    E.cam((lerp(-18, -15, k), 4.5, lerp(3.2, 3.8, k)), (10, 15.6, lerp(4.6, 4.2, k)), lerp(44, 40, k))


def hero_alone(C, t, x, y, cam, face="c_tired"):
    h = C.hero; h.at(x, y, 0.05, yaw=yaw_to(cam[0] - x, cam[1] - y)); h.face(face, t)
    h.pose(head=(10, 0, wig(t, 0.6, 3)), lean=(6, 0, 0), aL=(2, 4), aR=(2, 4))
    return h


def except_(C, t, T):
    """Except me.  -- Milo alone at the kerb, slumped, couples glowing behind him."""
    day(); E.use("city", "milo", *crowd_names(0, 1, 2, 3), *C.always)
    all_couples(C, t, which=(0, 1))
    cam = (6.5, 4.8, 4.2); hero_alone(C, t, 1.0, 9.6, cam)
    fill(C, (5, 6, 6), 2400)
    E.cam((cam[0] - 0.3 * t, cam[1], cam[2]), (1.0, 9.6, 4.0), 38)


def rule(C, t, T):
    """you fall in love the second you turn eighteen.  -- a teen blows out the candles; a passer-by locks eyes; hearts burst."""
    day(); E.use("city", "teen", "c5", *C.always)
    x0, y0 = 30.0, 16.4
    E.put(C.cake, (x0, y0, PAVE), 1.0, (0, 0, 0))
    tn = C.teen; tn.at(x0, y0 + 1.6, PAVE, yaw=0)
    zap = 0.95
    blow = ramp(t, 0.35, 0.6) * (1 - ramp(t, 0.7, 0.8))
    tn.face("wired" if t > zap else ("yawn" if blow > 0.2 else "happy"), t)
    tn.pose(head=(14 * blow - 8 * pop(t, zap, 0.2), 30 * pop(t, zap, 0.2), 0), lean=(10 * blow, 0, 0), aL=(20, 20 + 40 * pop(t, zap, 0.2)), aR=(20, 20 + 40 * pop(t, zap, 0.2)))
    p = C.crowd[5]; px = lerp(x0 + 6.5, x0 + 3.6, ease_out(ramp(t, 0.0, 0.9)))
    p.at(px, y0 - 0.6, PAVE, yaw=-90 if t < zap else lerp(-90, -50, pop(t, zap, 0.2))); p.face("wired" if t > zap else "happy", t)
    if t < zap: p.walk(t * 9)
    else: p.pose(aL=(20, 50), aR=(20, 50), head=(-6, -20, 0))
    if t > zap: hearts(C, (t - zap) * 2.0, (x0 + 1.8, y0, 4.6), n=6, start=0, spread=4.0, rise=1.2, size=1.1)
    fill(C, (x0 + 1, y0 - 6, 6), 2600)
    k = ease(ramp(t, 0, T))
    E.cam((x0 + lerp(1.0, 1.8, k), 8.6, 4.6), (x0 + 1.4, y0 + 0.4, 3.9), lerp(48, 44, k))


def baker(C, t, T):
    """The baker married his bread.  -- he cradles a loaf wearing a tiny veil and kisses it."""
    day(); E.use("city", "baker", *C.always)
    b = C.baker; bx, by = 52.0, 16.0; b.at(bx, by, PAVE, yaw=0); kiss = pop(t, 0.45, 0.18) * (1 - ramp(t, 0.8, 0.9))
    b.face("mom" if kiss > 0.3 else "wired", t)
    b.pose(head=(18 * kiss, 0, 8 * kiss), lean=(6 * kiss, 0, 0), aL=(70, -6), aR=(70, -6))
    E.put(C.bread, (bx, by - 1.6, 3.1 + 0.2 * kiss), 1.0, (0, 0, 8))
    hearts(C, t, (bx, by - 1, 5.8), n=3, start=2, size=0.9)
    fill(C, (bx + 2, by - 6, 6))
    k = ease(ramp(t, 0, T))
    E.cam((bx + lerp(3.4, 2.8, k), by - 6.4, 4.3), (bx, by - 0.6, 3.8), lerp(42, 38, k))


def mail(C, t, T):
    """The mailman married the mailbox.  -- he hugs a blue mailbox, eyes closed, very much in love."""
    day(); E.use("city", "mailman", *C.always)
    mx, my = 62.0, 15.4
    E.put(C.mbox, (mx, my, PAVE), 1.0, (0, 0, 0))
    m = C.mail; m.at(mx + 1.55, my - 0.1, PAVE, yaw=-100); m.face("mom", t)
    sq = 0.5 + 0.5 * math.sin(t * 7)
    m.pose(head=(10, 0, -16), lean=(14, 0, -6), aL=(80, -10 - 8 * sq), aR=(80, -10 - 8 * sq))
    hearts(C, t, (mx + 0.7, my - 0.5, 5.4), n=3, start=5, size=0.9)
    fill(C, (mx - 1, my - 6, 5))
    k = ease(ramp(t, 0, T))
    E.cam((mx + lerp(-3.4, -2.8, k), my - 9.0, lerp(4.4, 4.6, k)), (mx + 0.8, my, 3.8), lerp(48, 45, k))


def grandma(C, t, T):
    """Grandma fell for a traffic light.  -- she bats her eyes at it; it blushes red."""
    day(); E.use("city", "grandma", *C.always)
    lx, ly = -27.0, 13.0
    E.put(C.tl, (lx, ly, PAVE), 1.0, (0, 0, 0))
    blush = t > 0.45
    for m in C.tl_l: E.set_emit(m, 0.0)
    E.set_emit(C.tl_l[0 if blush else 2], 4.0 + (2.0 * math.sin(t * 20) if blush else 0))
    g = C.gran; gx, gy = lx - 1.9, ly + 0.9; g.at(gx, gy, PAVE, yaw=yaw_to(lx - 4.0 - gx, ly - 6.8 - gy) + 20); g.face("smug" if not blush else "mom", t)
    g.pose(head=(-12, -22, 8), aL=(8, 10), aR=(60 + 10 * math.sin(t * 9), 20), lean=(0, 0, 6))
    if blush: hearts(C, t - 0.45, (lx - 0.6, ly, 7.5), n=3, start=8, size=0.9)
    fill(C, (lx - 3, ly - 6, 6))
    k = ease(ramp(t, 0, T))
    E.cam((lx - lerp(4.4, 3.8, k), ly - 6.8, 4.8), (lx - 1.2, ly + 0.4, 5.4), lerp(54, 50, k))


def happy(C, t, T):
    """They're very happy.  -- the three couples in a row: baker + bread, mailman + mailbox, grandma + traffic light."""
    day(); E.use("city", "baker", "mailman", "grandma", *C.always)
    b = C.baker; b.at(-2.2, 14.2, PAVE, yaw=10); b.face("mom", t); b.pose(aL=(70, -6), aR=(70, -6), head=(10, 0, 8))
    E.put(C.bread, (-2.2, 12.7, 3.1), 1.0, (0, 0, 8))
    E.put(C.mbox, (1.0, 16.4, PAVE), 1.0, (0, 0, 0))
    m = C.mail; m.at(2.5, 16.2, PAVE, yaw=-60); m.face("mom", t); m.pose(head=(6, 0, -14), aL=(70, -12), aR=(70, -12), lean=(8, 0, 0))
    E.put(C.tl, (0.6, 19.4, PAVE), 1.0, (0, 0, 0))
    for mm in C.tl_l: E.set_emit(mm, 0.0)
    E.set_emit(C.tl_l[0], 4.0)
    g = C.gran; g.at(-1.4, 18.8, PAVE, yaw=20); g.face("mom", t); g.pose(head=(-8, 16, 10), aR=(40, 20))
    hearts(C, t, (0.2, 15.4, 6.4), n=6, start=0, spread=4.0, size=1.0)
    fill(C, (0.5, 6, 6), 3000)
    E.cam((0.6, lerp(3.4, 3.9, t / T), 6.0), (0.2, 16.2, 4.4), 52)


def _bench_sit(ch, t, face, x=None, slump=0.0, head=None):
    x = BENCH[0] if x is None else x
    ch.at(x, BENCH[1] - 0.2, SEAT - 2.0 * ch.scale + 0.05, yaw=0); ch.face(face, t)
    ch.pose(lean=(-4 + 14 * slump, 0, 0), head=head or (8 + 14 * slump, 0, -6), aL=(28, 12), aR=(28, 12), lL=88, lR=88)


def wait(C, t, T):
    """On my birthday, I waited all day.  -- Milo in a party hat on a bench; the sun slides down as he waits."""
    day(lerp(1.0, 0.85, t / T)); E.use("city", "milo", *C.always)
    C.hat.hide_render = False; C.hatpom.hide_render = False
    C.city.set_sun(lerp(0.62, 0.42, ease(t / T)))
    _bench_sit(C.hero, t, "happy" if t < 0.5 else "sleepy", slump=ease(ramp(t, 0.5, T)))
    E.put(C.cup, (BENCH[0] + 1.6, BENCH[1] - 0.2, SEAT), 1.0, (0, 0, 0))
    fill(C, (BENCH[0] + 2, BENCH[1] - 7, 5))
    k = ease(ramp(t, 0, T))
    E.cam((BENCH[0] + lerp(3.4, 2.6, k), BENCH[1] - 8.2, 3.9), (BENCH[0] + 0.5, BENCH[1], 3.0), lerp(44, 40, k))


def nothing(C, t, T):
    """Nothing.  -- close on his face; the party hat droops."""
    day(0.85); C.city.set_sun(0.42); E.use("city", "milo", *C.always)
    C.hat.hide_render = False; C.hatpom.hide_render = False
    C.hat.rotation_euler = (0, math.radians(-40 * ease(ramp(t, 0, 0.3))), 0)
    _bench_sit(C.hero, t, "c_tired", slump=1.0)
    E.put(C.cup, (BENCH[0] + 1.6, BENCH[1] - 0.2, SEAT), 1.0, (0, 0, 0))
    fill(C, (BENCH[0] + 1, BENCH[1] - 5, 4.5))
    E.cam((BENCH[0] + 0.4, BENCH[1] - 4.6, 3.5), (BENCH[0], BENCH[1], 3.3), 34)


def faces(C, t, T):
    """I checked every face in the city.  -- he leans right into one stranger's face after another."""
    day(0.85); C.city.set_sun(0.42); E.use("city", "milo", *crowd_names(2, 3, 4, 5), *C.always)
    all_couples(C, t, which=(1, 2), hearts_on=False)
    for i in (2, 3, 4, 5): C.crowd[i].face("stern", t)
    tgt = [(COUPLES[1][0] - 1.25, COUPLES[1][1]), (COUPLES[1][0] + 1.25, COUPLES[1][1]), (COUPLES[2][0] - 1.25, COUPLES[2][1])]
    seg = min(2, int(t / (T / 3))); u = (t % (T / 3)) / (T / 3)
    tx, ty = tgt[seg]; hx = tx + lerp(-0.6, 0.0, ease(ramp(u, 0, 0.3))); hy = ty - 1.8
    h = C.hero; h.at(hx, hy, PAVE, yaw=180); h.face("scared", t)
    h.pose(lean=(24 * ease(ramp(u, 0.1, 0.4)), 0, 0), head=(14, 0, 0), aL=(2, 6), aR=(2, 6))
    fill(C, (hx + 2, hy - 6, 6))
    E.cam((tx + 3.8, ty - 5.4, 4.6), (tx + 0.2, ty - 1.0, 4.3), 42)


def nothing2(C, t, T):
    """Nothing.  -- from high up: Milo alone on the median, couples everywhere around him."""
    day(0.85); C.city.set_sun(0.42); E.use("city", "milo", *crowd_names(*range(8)), *C.always)
    all_couples(C, t)
    h = C.hero; h.at(2.0, 0.0, 0.6, yaw=-90); h.face("c_tired"); h.pose(head=(20, 0, 0), lean=(6, 0, 0))
    E.cam((-9, -7, lerp(18, 19, t / T)), (3, 9, 0), 54)


def buzz(C, t, T):
    """Then, at midnight, my phone buzzed.  -- the street clock hits 12:00; his phone rattles on the bench."""
    night(C); cut = 0.4
    if t < cut:
        E.use("city", "citysigns", *C.always)
        E.cam((36.5, -7.0, 12.0), (40, -20.6, 14.8), 40); return
    u = t - cut; E.use("city", "milo", *C.always)
    _bench_sit(C.hero, u, "asleep", x=BENCH[0] - 1.2, slump=1.0)
    jit = 0.06 * math.sin(u * 90)
    E.put(C.phone, (BENCH[0] + 1.8 + jit, BENCH[1] - 0.3, SEAT + 0.12), 0.6, (-90, 0, 20 + 40 * jit))
    light(C.L1, (BENCH[0] + 1.8, BENCH[1] - 1.0, SEAT + 1.0), (255, 150, 190), 900)
    light(C.L2, (BENCH[0] - 2, BENCH[1] - 6, 6), (150, 160, 255), 1800)
    E.cam((BENCH[0] + 3.6, BENCH[1] - 2.4, 5.6), (BENCH[0] + 1.6, BENCH[1] - 0.3, 1.8), 42)


def phone(C, t, T):
    """It was my phone.  -- he holds it up; the screen has a shy little face and a heart."""
    night(C); E.use("city", "milo", *C.always)
    h = C.hero; hx, hy = BENCH[0], BENCH[1] - 3.0; h.at(hx, hy, PAVE, yaw=0); h.face("shock", t)
    h.pose(head=(4, 0, 0), aL=(70, 6), aR=(70, 6), lean=(-4, 0, 0))
    up = ease_out(ramp(t, 0, 0.25))
    E.put(C.phone, (hx - 1.1, hy - 1.4, lerp(2.8, 3.6, up)), 0.9, (0, 0, 14))
    light(C.L1, (hx, hy - 2.4, 4.2), (255, 160, 200), 700); light(C.L2, (hx + 3, hy - 6, 6), (150, 160, 255), 2000)
    E.cam((hx - 0.2, hy - 6.0, 4.4), (hx - 0.6, hy, 4.0), 44)


def said(C, t, T):
    """It said, I've loved you for years.  -- the message pops up; Milo melts; hearts fill the air."""
    night(C); E.use("city", "milo", *C.always)
    C.scr["phone_love"].hide_render = t > 0.35; C.scr["phone_msg"].hide_render = t <= 0.35
    h = C.hero; hx, hy = BENCH[0], BENCH[1] - 3.0; h.at(hx, hy, PAVE, yaw=10); melt = ease(ramp(t, 0.7, 1.1))
    h.face("shock" if t < 0.7 else "mom", t)
    h.pose(head=(-6 + 10 * melt, 0, 14 * melt), lean=(0, 0, 6 * melt), aL=(70, 6), aR=(70, 6), bob=-0.15 * melt)
    E.put(C.phone, (hx - 1.2, hy - 1.4, 3.6), 0.9, (0, 0, 18))
    if t > 0.9: hearts(C, t - 0.9, (hx, hy - 0.6, 3.6), n=8, start=0, spread=5.0, rise=1.6, size=0.9)
    light(C.L1, (hx - 0.4, hy - 2.4, 4.2), (255, 160, 200), 800); light(C.L2, (hx + 3, hy - 6, 6), (190, 150, 255), 2200)
    k = ease(ramp(t, 0, T))
    E.cam((hx + lerp(-1.6, -1.0, k), hy - lerp(5.8, 5.0, k), 4.6), (hx - 0.2, hy, 4.2), lerp(42, 38, k))


def married(C, t, T):
    """Now we're married.  -- sunset wedding on the avenue: Milo in a suit, the phone in a tiny veil, couples cheering."""
    day(); E.use("city", "milo2", *crowd_names(*range(8)), *C.always)
    C.veil.hide_render = False
    g = C.groom; g.at(0, 15.0, PAVE, yaw=0); g.face("mom", t); g.pose(aL=(70, 6), aR=(70, 6), head=(-4, 0, 8), bob=0.1 * abs(math.sin(t * 6)))
    E.put(C.phone, (-1.1, 13.6, 3.5), 0.9, (0, 0, 10))
    for k in range(4):
        side = -1 if k % 2 == 0 else 1; row = k // 2
        for j in (0, 1):
            p = C.crowd[2 * k + j]; x = side * (3.6 + 2.4 * j + row * 0.6); y = 15.6 + row * 2.4
            p.at(x, y, PAVE, yaw=side * -40); p.face("wired", t + k + j)
            cl = 30 * abs(math.sin(t * 14 + k + j))
            p.pose(aL=(70, -10 + cl * 0.4), aR=(70, -10 + cl * 0.4), bob=0.1 * abs(math.sin(t * 7 + k)))
    for j, hh in enumerate(C.hearts):
        u = (t * 0.8 + j * 0.13) % 1.0
        E.put(hh, (-7 + (j * 37) % 14, 12.5 + (j % 3), 12 - 11 * u), 0.8, (0, 40 * u + j * 20, 0))
    fill(C, (0, 8, 6), 3000)
    E.cam((0.4, 6.8, 2.6), (0, 15.4, 4.8), 54)


def battery(C, t, T):
    """She's at two percent.  -- the screen flips to 2%; Milo panics with the charger."""
    day(0.9); E.use("city", "milo2", *C.always)
    C.veil.hide_render = False
    C.scr["phone_love"].hide_render = True; C.scr["phone_battery"].hide_render = False
    g = C.groom; g.at(0, 15.0, PAVE, yaw=0); g.face("shock", t); g.pose(aL=(18, 8), aR=(84, 20), head=(0, wig(t, 6, 8), 0))
    E.put(C.phone, (-1.5, 13.4, 3.7), 0.9, (0, 0, 10 + wig(t, 9, 6)))
    E.put(C.plug, (0.6 + 0.2 * math.sin(t * 30), 13.4, 3.0), 1.0, (0, 0, 0))
    fill(C, (0.5, 9, 5), 2600)
    E.cam((-0.6, lerp(9.4, 9.8, t / T), 4.2), (-0.7, 14.2, 3.9), 46)


def loop(C, t, T):
    """Because...  -- whip into his panicked face: back to a town full of love."""
    day(0.9); E.use("city", "milo2", *C.always)
    C.veil.hide_render = False; C.scr["phone_love"].hide_render = True; C.scr["phone_battery"].hide_render = False
    g = C.groom; g.at(0, 15.0, PAVE, yaw=0); g.face("scared", t); g.pose(aL=(18, 8), aR=(84, 20))
    E.put(C.phone, (-1.5, 13.4, 3.7), 0.9, (0, 0, 10))
    k = ease_out(ramp(t, 0, T * 0.8))
    E.cam(lerp3((-0.4, 10.0, 4.2), (0.1, 11.0, 4.7), k), lerp3((-0.5, 14.2, 3.9), (0.0, 15.0, 4.6), k), lerp(44, 26, k))


SHOTS = {"hook": hook, "except": except_, "rule": rule, "baker": baker, "mail": mail, "grandma": grandma, "happy": happy,
         "wait": wait, "nothing": nothing, "faces": faces, "nothing2": nothing2, "buzz": buzz, "phone": phone,
         "said": said, "married": married, "battery": battery, "loop": loop}
