"""The scene file for "In This Town, The Floor Is Lava Every Tuesday".
build() makes the cast and the sets once. Then one function per shot id (the ids in the .json),
called once per frame with t = seconds since the shot started and T = how long the shot lasts."""
import math
import rt_engine as E
from rt_engine import M, lerp, lerp3, ease, ease_out, ease_in, ramp, pop, wig, clamp

BR = (0, 300, 0)   # bedroom origin
LV = (0, 500, 0)   # living room origin
LAVA_Z = 0.42      # top of the street lava
ROOM_LAVA_Z = 0.22
CRATES = [(-1, -3.4), (2.5, 2.8), (6, -0.8), (9.5, 3.4), (12.5, -3.0), (16, 1.0)]
CRATE_TOP = 1.65
BLUE_CAR = (34, -4.2); CAR_TOP = 3.95
HERO_ST = (-12.0, 0.4)   # where the boy stands on the street in the last shots


class Ctx: pass


def B(x, y, z=0.0): return (BR[0] + x, BR[1] + y, BR[2] + z)
def V(x, y, z=0.0): return (LV[0] + x, LV[1] + y, LV[2] + z)
def yaw_to(dx, dy): return math.degrees(math.atan2(dx, -dy))


def build():
    C = Ctx()
    C.street = E.Street()
    C.bed = E.Room("bedroom", BR, wall=(120, 150, 176), floor=(150, 100, 62)); C.blanket = C.bed.bed(); C.bed.nightstand(); C.bed.bedroom_bits()
    C.liv = E.Room("living", LV, wall=(188, 170, 140), floor=(128, 86, 56), yard=False); C.liv.living_bits()
    Ch = E.Char
    C.hero = Ch("hero", (26, 28, 34), (58, 62, 78), scale=0.88).hair("spiky", (196, 30, 44)).jacket((196, 30, 44))
    C.hero.extra("hood", (20, 22, 28), (1.5, 0.5, 0.5), (0, 0.42, 1.85), bevel=0.16, tex="fabric")
    C.mom = Ch("mom", (150, 60, 90), (40, 44, 60), skin=(206, 160, 124)).hair("long", (44, 30, 36), seed=3).jacket((232, 226, 214))
    C.dad = Ch("dad", (70, 98, 150), (70, 98, 150), skin=(206, 160, 124), shoes=(120, 90, 70), sole=(70, 50, 40)).hair("nightcap", (60, 84, 160), (230, 230, 236)).stripes((212, 216, 228))
    C.mail = Ch("mailman", (66, 96, 168), (36, 40, 58), skin=(140, 96, 70), shoes=(20, 20, 24)).hair("copcap", (52, 80, 150), (230, 230, 236))
    C.mail.extra("bag", (150, 100, 56), (0.5, 1.4, 1.5), (-1.25, 0.1, 0.9), bevel=0.12, tex="fabric")
    C.mail.extra("strap", (120, 80, 44), (2.06, 1.06, 0.22), (0, 0, 1.6), bevel=0.02, rot=(0, 35, 0))
    looks = [((150, 40, 44), (40, 44, 60), "short", (36, 28, 24), (232, 190, 160)), ((60, 110, 80), (70, 60, 52), "bun", (196, 150, 70), (206, 160, 124)),
             ((210, 130, 50), (44, 50, 80), "long", (120, 44, 36), (232, 190, 160)), ((90, 70, 150), (28, 28, 34), "spiky", (24, 24, 30), (140, 96, 70)),
             ((220, 220, 224), (50, 80, 130), "bun", (60, 40, 30), (110, 74, 56)), ((60, 120, 170), (80, 80, 90), "long", (214, 190, 110), (232, 190, 160))]
    C.town = [Ch(f"t{i}", sh, pa, skin=sk, scale=0.96 + 0.05 * (i % 2)).hair(hs, hc, seed=i + 10) for i, (sh, pa, hs, hc, sk) in enumerate(looks)]
    C.town[0].jacket((230, 230, 230)); C.town[3].jacket((210, 190, 60))

    # lava: one glowing slab for the street, one per room (each in its own collection so a shot can switch it off)
    lava = M("lava", (255, 92, 18), rough=0.55, emit=(255, 104, 22), emit_k=1.5, tex="noise", ts=0.35, amt=0.55)
    crust = M("crust", (60, 34, 30), rough=0.9, tex="noise", ts=1.5)
    ls = E.coll("lava_st"); s = E.Static(ls); s.box(lava, (260, 34, 0.2), (-10, 0, LAVA_Z - 0.1), bevel=0)
    for i in range(40):   # dark crust islands so it reads as lava, not orange paint
        x = -60 + (i * 37) % 150; y = -15 + (i * 13) % 30; w = 0.5 + (i % 4) * 0.35
        s.box(crust, (w, w * 0.7, 0.08), (x, y, LAVA_Z + 0.01), rot=(0, 0, (i * 41) % 90), bevel=0.02)
    s.done("lava_street", shadow=False)
    for nm, P in (("lava_br", B), ("lava_lv", V)):
        s = E.Static(E.coll(nm)); s.box(lava, (16, 14, 0.1), P(0, 0, ROOM_LAVA_Z - 0.05), bevel=0)
        for i in range(7):
            x = -6 + (i * 5.3) % 12; y = -5.5 + (i * 3.7) % 11; w = 0.9 + (i % 3) * 0.5
            s.box(crust, (w, w * 0.7, 0.06), P(x, y, ROOM_LAVA_Z + 0.005), rot=(0, 0, (i * 37) % 90), bevel=0.02)
        s.done(nm + "_slab", shadow=False)
    # wooden crates on the pavement for people to stand on
    s = E.Static(E.coll("crates")); wd = M("crate", (150, 104, 60), rough=0.7, tex="planks", ts=0.4); wd2 = M("crate2", (110, 74, 42), rough=0.7)
    for x, y in CRATES:
        s.box(wd, (1.9, 1.9, 1.6), (x, y, 0.85), bevel=0.06)
        for dz in (0.5, 1.45): s.box(wd2, (1.96, 1.96, 0.14), (x, y, dz), bevel=0.03)
    s.done("crates")
    # dad's tall bookshelf in the bedroom (east wall)
    s = E.Static(E.coll("bigshelf"), BR); sw = M("shelfwood", (120, 80, 50), rough=0.5, tex="noise", ts=3.0, amt=0.25)
    for z in (0.3, 2.6, 4.9, 7.1): s.box(sw, (2.4, 5.6, 0.25), (6.6, -3.7, z), bevel=0.04)
    for dy in (-6.4, -1.0): s.box(sw, (2.4, 0.25, 7.2), (6.6, dy, 3.6), bevel=0.04)
    s.box(sw, (0.2, 5.6, 7.2), (7.75, -3.7, 3.6), bevel=0.02)
    cols = [(180, 60, 60), (60, 110, 180), (230, 190, 70), (80, 150, 90), (150, 90, 170), (230, 130, 60)]
    for row, z in enumerate((0.45, 2.75, 5.05)):
        y = -6.1
        for k in range(9):
            w = 0.38 + ((k + row) % 3) * 0.12; h = 1.3 + ((k * 2 + row) % 3) * 0.25
            s.box(M(f"bk{(k + row) % 6}", cols[(k + row) % 6], rough=0.6), (1.6, w, h), (6.7, y + w / 2, z + h / 2), bevel=0.03); y += w + 0.06
    s.done("bigshelf")

    fx = E.coll("fx"); C.props = []
    zin = M("z_in", (255, 255, 255), emit=(235, 242, 255), emit_k=1.0); zout = M("z_out", (20, 24, 40))
    C.zs = []
    for i in range(3):
        z = E.text3d(f"z{i}", "Z", zin, fx, size=1.0, depth=0.1); o = E.text3d(f"zo{i}", "Z", zout, fx, size=1.0, depth=0.06, parent=z)
        o.location = (0, 0, -0.07); o.data.offset = 0.07
        C.zs.append(z); C.props.append(z)
    C.letter = E.part("letter", M("letter", (250, 248, 236), rough=0.7), fx, (1.0, 0.08, 0.65), bevel=0.02); C.props.append(C.letter)
    L = E.coll("lights")
    C.L1 = E.point_light("L1", L, (0, 0, -100), (255, 255, 255), 0.0, radius=1.5, shadow=False)
    C.L2 = E.point_light("L2", L, (0, 0, -100), (255, 255, 255), 0.0, radius=1.5, shadow=False)
    C.always = ("fx", "lights")
    return C


def reset(C):
    for p in C.props: E.gone(p)
    for l in (C.L1, C.L2): l.data.energy = 0.0
    C.bed.show(); C.liv.show(); C.bed.lamp_on(0.0); C.street.day(); C.street.clock_time(11.75)
    C.blanket.location = C.bed.P(0, 0.95, 2.8); C.blanket.rotation_euler = (0, 0, 0)


def light(l, pos, rgb, watts):
    l.location = pos; l.data.color = E.lin(rgb)[:3]; l.data.energy = watts


def glow(C, *spots):
    """Orange light rising off the lava, so the people standing above it get warm undersides."""
    for l, p in zip((C.L1, C.L2), spots): light(l, p, (255, 120, 40), 2600)


def zzz(C, t, base, drift=(1.6, 0.0, 2.4), yaw=0.0, size=1.0, period=1.1):
    for i, z in enumerate(C.zs):
        u = ((t / period) + i / 3.0) % 1.0
        E.put(z, (base[0] + drift[0] * u + 0.25 * math.sin(u * 7 + i), base[1] + drift[1] * u, base[2] + drift[2] * u), size * (0.45 + 0.9 * u) * min(1.0, u * 8, (1 - u) * 6), (90, 12 * math.sin(u * 5), yaw))


def jump(p, x, y, base, t, ph=0.0, hz=1.6, h=1.6, yaw=0.0, face="wired", arms_up=True):
    """Little hops on the spot: knees tuck in the air, arms fly up."""
    u = (t * hz + ph) % 1.0; air = math.sin(u * math.pi)
    p.at(x, y, base + h * air, yaw=yaw); p.face(face, t + ph)
    a = 150 * air if arms_up else 30 * air
    p.pose(aL=(10, a), aR=(10, a), lL=40 * air, lR=40 * air, bob=-0.25 * air, head=(-8 * air, 0, 0))


def on_crates(C, t, faces=("happy", "smug", "wired", "happy", "smug", "wired"), turn_to=None, turn_k=0.0):
    """The six townspeople standing on their crates, swaying, keeping their balance."""
    for i, (x, y) in enumerate(CRATES):
        p = C.town[i]; yaw0 = -90 + (i * 23) % 40 - 20 if turn_to is None else 90
        yaw = yaw0
        if turn_to is not None:
            tgt = yaw_to(turn_to[0] - x, turn_to[1] - y)
            d = ((tgt - yaw0 + 180) % 360) - 180; yaw = yaw0 + d * turn_k
        p.at(x, y, CRATE_TOP, yaw=yaw); p.face(faces[i % len(faces)], t + i)
        sw = wig(t, 0.9, 5, i)
        p.pose(lean=(0, 0, sw), aL=(6, 40 + sw * 3), aR=(6, 40 - sw * 3), head=(0, 0, -sw))


# ------------------------------------------------------------------ the shots
def hook(C, t, T):
    """In this town,  -- tight on the boy's face, whip back to show a normal sunny street."""
    E.mood("day"); E.use("street", "hero", "t0", "t1", "t2", "t3", *C.always)
    h = C.hero; h.at(-10, 0, 0, yaw=-90); h.face("wired")
    a = pop(t, 0.06, 0.25)
    h.pose(head=(0, 0, wig(t, 7, 2.5)), aL=(0, 62 * a), aR=(0, 62 * a), bob=0.1 * abs(wig(t, 5)))
    for i, (x0, y, d) in enumerate(((6, 8.2, 1), (26, -8.0, -1), (44, 8.0, -1), (-4, -8.3, 1))):
        p = C.town[i]; x = x0 + d * 4.5 * t; p.at(x, y, 0.25, yaw=90 * d); p.walk(x * 1.3); p.face("happy", t + i)
    k = ease_out(ramp(t, 0.14, 0.82))
    E.cam(lerp3((-15.4, 0.1, 4.3), (-47, -2.5, 19), k), lerp3((-10, 0, 3.75), (22, 0, 7.5), k), lerp(31, 58, k))


def rule(C, t, T):
    """every Tuesday, the floor is lava.  -- low over the glowing street, everybody balancing on crates."""
    E.mood("day", 0.85); E.use("street", "lava_st", "crates", "t0", "t1", "t2", "t3", "t4", "t5", *C.always)
    on_crates(C, t)
    glow(C, (2, 0, 2.0), (14, 0, 2.0))
    k = ease(ramp(t, 0, T))
    E.cam((lerp(-21, -18, k), -1.0, lerp(3.0, 3.4, k)), (8, 0.0, lerp(3.6, 3.4, k)), lerp(46, 43, k))


def noon(C, t, T):
    """At noon, the whole town jumps.  -- the clock snaps to twelve, then from above everyone leaps for a crate."""
    cut = 0.5
    if t < cut:
        E.mood("day"); E.use("street", *C.always)
        snap = pop(t, 0.2, 0.18); C.street.clock_time(11.0 + (57 + 3 * snap) / 60.0 if snap < 1 else 12.0)
        sh = 0.35 * math.exp(-max(0, t - 0.25) * 7) * math.sin(t * 60) if t > 0.25 else 0
        E.cam((lerp(48, 53, t / cut), 9.0, 2.4 + sh), (86.1, 0.0 + sh, 26), 46)
        return
    u = t - cut
    E.mood("day", 0.9); C.street.clock_time(12.0); E.use("street", "lava_st", "crates", "t0", "t1", "t2", "t3", "t4", "t5", *C.always)
    for i, (cx, cy) in enumerate(CRATES):
        p = C.town[i]; sx, sy = cx + (2.6 if i % 2 else -2.6), cy + (-2.2 if cy > 0 else 2.2)
        d = 0.04 * i; g = ease(clamp((u - d) / 0.34))
        x, y = lerp(sx, cx, g), lerp(sy, cy, g); z = lerp(0.25, CRATE_TOP, g) + 2.6 * math.sin(g * math.pi)
        p.at(x, y, z, yaw=yaw_to(cx - sx, cy - sy) if g < 1 else -90)
        air = math.sin(g * math.pi)
        p.face("scared" if g < 1 else "happy", u + i); p.pose(aL=(20, 140 * air + 20), aR=(20, 140 * air + 20), lL=50 * air, lR=40 * air, bob=-0.2 * air)
    glow(C, (5, 0, 2.5), (16, 0, 2.5))
    E.cam((lerp(-13, -11, u), 0.3, lerp(25, 23, u)), (7.5, 0, 0), 54)


def mail(C, t, T):
    """The mailman delivers from his car roof.  -- he stands on the car and flicks a letter at a front door."""
    E.mood("day", 0.9); E.use("street", "lava_st", "mailman", *C.always)
    m = C.mail; m.at(BLUE_CAR[0] - 0.4, BLUE_CAR[1], CAR_TOP, yaw=-35); m.face("smug", t)
    th = pop(t, 0.45, 0.16)
    m.pose(head=(0, -10, 4), lean=(-6 + 14 * th, 0, 0), aL=(10, 30), aR=(150 - 120 * th, 10), bob=0.04 * wig(t, 3))
    if t >= 0.45:
        u = (t - 0.45) / 0.8
        st = (BLUE_CAR[0] - 1.6, BLUE_CAR[1] - 1.2, CAR_TOP + 4.6); en = (BLUE_CAR[0] - 9, -16.0, 3.0)
        p = lerp3(st, en, clamp(u)); p = (p[0], p[1], p[2] + 3.0 * math.sin(clamp(u) * math.pi))
        E.put(C.letter, p, 1.0, (0, 0, u * 900))
    else:
        E.put(C.letter, (BLUE_CAR[0] - 1.0, BLUE_CAR[1] - 0.6, CAR_TOP + 6.0), 1.0, (90, 0, 20))
    glow(C, (BLUE_CAR[0] - 2, BLUE_CAR[1] - 4, 1.5), (BLUE_CAR[0] + 3, BLUE_CAR[1] + 3, 1.5))
    k = ease(ramp(t, 0, T))
    E.cam((lerp(27.0, 27.8, k), lerp(-14.0, -13.2, k), 3.4), (BLUE_CAR[0] - 0.6, BLUE_CAR[1], lerp(6.4, 6.2, k)), lerp(52, 48, k))


def mom(C, t, T):
    """Mom lives on the couch now.  -- she is camped on the sofa with a blanket and snacks; the floor glows."""
    E.mood("room", 0.9); C.liv.show(hide=("s",)); E.use("living", "lava_lv", "mom", *C.always)
    m = C.mom; m.at(*V(-0.8, 4.9, 0.25), yaw=-8); m.face("smug", t)
    w = pop(t, 0.2, 0.2)
    m.pose(head=(0, 0, 6 * wig(t, 1.5)), lean=(-8, 0, 0), aL=(40, 14), aR=(40 + 60 * w, 10 + 30 * w + 12 * wig(t, 4) * w), lL=88, lR=88)
    glow(C, V(-2, -2, 1.2), V(3, -3, 1.2))
    k = ease(ramp(t, 0, T))
    E.cam(V(lerp(5.2, 4.6, k), -4.8, 4.0), V(-1.0, 3.8, lerp(3.0, 2.8, k)), lerp(50, 46, k))


def dad(C, t, T):
    """My dad sleeps on the bookshelf.  -- he lies on top of the tall shelf, snoring, high above the lava."""
    E.mood("room", 0.85); C.bed.show(hide=("ceil",)); E.use("bedroom", "lava_br", "bigshelf", "dad", *C.always)
    d = C.dad; d.at(*B(6.5, -1.2, 7.25 + 0.5), pitch=-90, yaw=180); d.face("dad_asleep")
    br = wig(t, 0.8, 1.0)
    d.pose(head=(0, 0, 18), aL=(0, 8), aR=(0, 30 + 4 * br), lL=0, lR=6, bob=0.04 * br)
    zzz(C, t, B(7.4, -6.6, 8.8), drift=(0.4, -0.6, 2.2), yaw=150, size=1.0, period=1.0)
    glow(C, B(2, -3, 1.2), B(-3, 2, 1.2))
    k = ease(ramp(t, 0, T))
    E.cam(B(lerp(2.6, 3.0, k), lerp(3.4, 2.8, k), 13.0), B(6.4, -3.8, 7.6), lerp(48, 44, k))


def over(C, t, T):
    """But this Tuesday, I overslept.  -- he snores in bed; the alarm clock reads late; he snaps awake."""
    E.mood("room", 1.0); C.bed.show(hide=("ceil",)); E.use("bedroom", "lava_br", "hero", *C.always)
    h = C.hero; h.at(*B(-0.8, 1.2, 2.62), pitch=-90)
    wake = t > T * 0.55
    h.face("shock" if wake else "asleep"); h.pose(head=(0, 0, 0 if wake else 10), aL=(0, 20 * pop(t, T * 0.55, 0.15)) if wake else (0, 0), aR=(0, 20 * pop(t, T * 0.55, 0.15)) if wake else (0, 0))
    C.blanket.location = B(-0.2, 0.95 + (0.5 * pop(t, T * 0.55, 0.2) if wake else 0), 2.8)
    if not wake: zzz(C, t, B(-0.6, 5.6, 3.6), drift=(1.0, 0, 2.0), size=0.7, period=0.9)
    glow(C, B(-4.5, 0, 1.0), B(4.0, -3, 1.0))
    k = ease(ramp(t, 0, T))
    E.cam(B(lerp(4.6, 3.8, k), lerp(-1.4, -0.4, k), lerp(9.4, 8.6, k)), B(0.4, 3.2, 2.4), 50, roll=lerp(-4, 3, k))


STEP = (-4.6, -1.0)


def step(C, t, T):
    """I stepped right onto the floor.  -- low by the bed: one sock comes down into the lava."""
    E.mood("room", 1.0); C.bed.show(hide=("ceil", "s")); E.use("bedroom", "lava_br", "hero", *C.always)
    h = C.hero; down = ease_in(ramp(t, 0.15, 0.6))
    h.at(*B(STEP[0], STEP[1], lerp(1.2, ROOM_LAVA_Z, down)), yaw=-20); h.face("sleepy")
    h.pose(lean=(-4, 0, 0), aL=(8, 24), aR=(8, 24), lL=lerp(55, 0, down), lR=lerp(-10, 0, down), head=(14, 0, 0))
    glow(C, B(STEP[0] - 1, STEP[1] - 2.5, 0.8), B(STEP[0] + 2, STEP[1] - 1, 0.8))
    sh = 0.12 * math.exp(-max(0, t - 0.6) * 10) * math.sin(t * 70) if t > 0.6 else 0
    E.cam(B(STEP[0] + 1.2, STEP[1] - 4.6, 1.1 + sh), B(STEP[0], STEP[1], 1.2 + sh), 50)


def nothing(C, t, T):
    """Nothing happened.  -- the lava is gone: plain planks. He stands frozen, waiting to burn."""
    E.mood("room", 1.0); C.bed.show(hide=("ceil", "s")); E.use("bedroom", "hero", *C.always)
    h = C.hero; h.at(*B(STEP[0], STEP[1], 0.0), yaw=-20); h.face("scared" if t < T * 0.6 else "blink")
    h.pose(aL=(0, 70), aR=(0, 70), lean=(-4, 0, 0), head=(4, 0, wig(t, 3, 2)))
    E.cam(B(STEP[0] + 1.4, STEP[1] - 7.6, 3.4), B(STEP[0] - 0.2, STEP[1], 3.0), 48)


def floor(C, t, T):
    """It was just floor.  -- from above: he stares down at his feet, deadpan."""
    E.mood("room", 1.0); C.bed.show(hide=("ceil", "s")); E.use("bedroom", "hero", *C.always)
    h = C.hero; h.at(*B(STEP[0], STEP[1], 0.0), yaw=-20); h.face("stern")
    n = ease(ramp(t, 0.0, 0.3))
    h.pose(head=(18 * n, 0, 0), aL=(0, 8), aR=(0, 8), lL=14 * pop(t, 0.35, 0.12) * (1 - ramp(t, 0.5, 0.65)))
    k = ease(ramp(t, 0, T))
    E.cam(B(STEP[0] + 0.9, STEP[1] - 3.4, lerp(8.6, 8.0, k)), B(STEP[0], STEP[1] + 0.2, 2.6), 42)


def stare(C, t, T):
    """Then the whole street slowly turned to me,  -- over his shoulder: everyone on their crates turns round."""
    E.mood("day", 0.9); E.use("street", "lava_st", "crates", "hero", "t0", "t1", "t2", "t3", "t4", "t5", *C.always)
    h = C.hero; h.at(HERO_ST[0], HERO_ST[1], LAVA_Z, yaw=90); h.face("scared"); h.pose(aL=(0, 8), aR=(0, 8))
    on_crates(C, t, faces=("stern",), turn_to=HERO_ST, turn_k=ease(ramp(t, 0.15, T * 0.85)))
    glow(C, (2, 0, 2.0), (12, 0, 2.0))
    k = ease(ramp(t, 0, T))
    E.cam((HERO_ST[0] - lerp(5.5, 4.6, k), HERO_ST[1] - 1.8, 6.0), (7, 0, 3.8), lerp(50, 46, k))


def whisper(C, t, T):
    """and whispered,  -- close on one of them, hand at the mouth, leaning in."""
    E.mood("day", 0.9); E.use("street", "lava_st", "crates", "t3", "t1", *C.always)
    x, y = CRATES[3]; p = C.town[3]; yaw = yaw_to(HERO_ST[0] - x, HERO_ST[1] - y)
    p.at(x, y, CRATE_TOP, yaw=yaw); p.face("stern")
    l = ease(ramp(t, 0, 0.3))
    p.pose(lean=(14 * l, 0, 0), head=(8 * l, 0, -6), aR=(110 * l, 40 * l), aL=(6, 20))
    q = C.town[1]; q.at(*CRATES[1], CRATE_TOP, yaw=yaw_to(HERO_ST[0] - CRATES[1][0], HERO_ST[1] - CRATES[1][1])); q.face("stern"); q.pose(aL=(6, 30), aR=(6, 30))
    glow(C, (x - 2, y + 3, 1.5), (x - 4, y, 1.5))
    fx, fy = math.sin(math.radians(yaw)), -math.cos(math.radians(yaw))
    E.cam((x + fx * 5.6 - 0.8, y + fy * 5.6, CRATE_TOP + 4.6), (x, y, CRATE_TOP + 4.5), 38)


def keep(C, t, T):
    """Keep jumping.  -- the whole street hops on their crates, pointing at him."""
    E.mood("day", 0.95); E.use("street", "lava_st", "crates", "t0", "t1", "t2", "t3", "t4", "t5", *C.always)
    for i, (x, y) in enumerate(CRATES):
        yaw = yaw_to(HERO_ST[0] - x, HERO_ST[1] - y)
        jump(C.town[i], x, y, CRATE_TOP, t, ph=0.13 * i, hz=2.2, h=1.3, yaw=yaw, face="smug" if i % 2 else "wired")
    glow(C, (2, 0, 2.0), (12, 0, 2.0))
    k = ease_out(ramp(t, 0, T))
    E.cam((HERO_ST[0] + lerp(4, 6, k), HERO_ST[1] - 0.6, lerp(3.2, 3.8, k)), (8, 0, 4.0), lerp(56, 50, k))


def loop(C, t, T):
    """Because...  -- he starts hopping too; push into his face, which is where the video starts again."""
    E.mood("day", 0.95); E.use("street", "lava_st", "crates", "hero", *C.always)
    jump(C.hero, -10, 0, LAVA_Z, t, ph=0.1, hz=2.2, h=0.9, yaw=-90, face="wired")
    glow(C, (-13, 0, 1.6), (-8, 3, 1.6))
    k = ease_out(ramp(t, 0.0, T * 0.9))
    E.cam(lerp3((-21, 2.5, 6.5), (-15.4, 0.1, 4.6), k), lerp3((-10, 0, 4.0), (-10, 0, 4.1), k), lerp(46, 31, k))


SHOTS = {f.__name__: f for f in (hook, rule, noon, mail, mom, dad, over, step, nothing, floor, stare, whisper, keep, loop)}
