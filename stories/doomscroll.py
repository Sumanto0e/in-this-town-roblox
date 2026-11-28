"""The scene file for "In This Town, Everyone Works. Except Me."
New look: a RAINY overcast morning (grey-blue sky, rain streaks in front of every outdoor camera, mirror puddles,
umbrellas, briefcases) and, for the narrator, a dark cosy room lit only by a lamp and his phone (couch, blanket,
rainy window, wall clock whose hands spin). Props built here: a construction crane with Grandma in the cab, a blocky
delivery dog with a pizza box, a baby lawyer with an OBJECTION! bubble, a boss with a megaphone, money raining down.
Textures: stories/doomscroll_tex.py."""
import math, random
import rt_engine as E
import rt_city as CT
from rt_engine import M, Mesher, Static, lerp, lerp3, ease, ease_out, ease_in, ramp, pop, wig
from rt_cast import person, glasses, scarf, backpack, cap_front, suit

PAVE = CT.PAVE_Z
E.MOODS["rainy"] = ((150, 160, 178), (88, 98, 118), 1.0, (176, 186, 206), 0.58, 1.3, (205, 214, 232), (55, 200), 0.36, (180, 190, 212))
E.MOODS["den"] = ((60, 64, 80), (30, 32, 44), 0.6, (120, 120, 150), 0.18, 0.2, (180, 190, 220), (40, 200), 0.10, (130, 130, 170))
ROOM = (-430.0, 0.0)          # the narrator's room, built away from the city
CRANE = (70.0, 17.0)
CAB_Z = 46.0


class Ctx: pass


def yaw_to(dx, dy): return math.degrees(math.atan2(dx, -dy))


def R(dx, dy, z=0.0): return (ROOM[0] + dx, ROOM[1] + dy, z)


# ------------------------------------------------------------------ sets
def room(coll):
    st = Static(coll)
    floor = M("dm_floor", (120, 86, 62), rough=0.7, tex="planks", ts=0.5)
    wall = M("dm_wall", (70, 76, 104), rough=0.9, tex="noise", ts=1.2)
    trim = M("dm_trim", (230, 226, 216), rough=0.6)
    st.box(floor, (16, 12, 0.3), R(0, 0, -0.15), bevel=0)
    st.box(M("dm_rug", (190, 90, 80), rough=0.95, tex="fabric", ts=0.6), (7, 4, 0.06), R(0, -0.5, 0.03), bevel=0.02)
    # back wall with a window hole (x -2.5..2.5, z 3.2..8.2)
    st.box(wall, (16, 0.5, 3.2), R(0, 5.2, 1.6), bevel=0); st.box(wall, (16, 0.5, 3.0), R(0, 5.2, 9.7), bevel=0)
    st.box(wall, (5.5, 0.5, 5.0), R(-5.25, 5.2, 5.7), bevel=0); st.box(wall, (5.5, 0.5, 5.0), R(5.25, 5.2, 5.7), bevel=0)
    for dx in (-2.6, 2.6): st.box(trim, (0.3, 0.7, 5.3), R(dx, 5.0, 5.7), bevel=0.04)
    for z in (3.1, 8.3): st.box(trim, (5.5, 0.7, 0.3), R(0, 5.0, z), bevel=0.04)
    st.box(trim, (0.15, 0.6, 5.0), R(0, 5.0, 5.7), bevel=0.02)
    st.box(wall, (0.5, 12, 11), R(-8.0, 0, 5.5), bevel=0); st.box(wall, (0.5, 12, 11), R(8.0, 0, 5.5), bevel=0)
    # couch under the window
    cz = M("dm_couch", (90, 140, 120), rough=0.85, tex="fabric", ts=0.8)
    st.box(cz, (7.4, 2.6, 1.3), R(0, 3.3, 0.85), bevel=0.25); st.box(cz, (7.4, 0.9, 2.8), R(0, 4.5, 1.9), bevel=0.25)
    for dx in (-3.9, 3.9): st.box(cz, (0.8, 3.4, 2.0), R(dx, 3.6, 1.2), bevel=0.2)
    st.box(M("dm_pillow", (240, 200, 120), rough=0.9, tex="fabric"), (1.5, 0.6, 1.3), R(-2.8, 3.5, 2.0), rot=(0, 0, 15), bevel=0.25)
    # side table, lamp, snack mess
    st.box(M("dm_table", (150, 104, 70), tex="planks"), (1.8, 1.8, 1.6), R(5.6, 3.4, 0.8), bevel=0.08)
    st.cyl(M("dm_lampb", (40, 40, 48)), 0.15, 2.0, R(5.6, 3.4, 2.6), n=8)
    st.cyl(M("dm_shade", (255, 220, 160), emit=(255, 200, 130), emit_k=2.0), 0.9, 1.0, R(5.6, 3.4, 3.9), n=16, r2=0.6)
    for k, (dx, dy, c) in enumerate(((-1.6, -2.2, (230, 60, 60)), (1.2, -2.6, (250, 200, 60)), (2.6, -1.4, (60, 140, 230)))):
        st.box(M(f"dm_can{k}", c, rough=0.3, spec=0.8), (0.5, 0.5, 0.8), R(dx, dy, 0.4), rot=(0, 90 if k == 1 else 0, 20 * k), bevel=0.05)
    st.box(M("dm_chips", (240, 170, 50), rough=0.6), (1.2, 0.3, 1.6), R(-3.2, -1.6, 0.2), rot=(80, 0, 30), bevel=0.05)
    st.done("room")
    E.picture("dm_window", "win_rain", coll, 5.0, 5.0, R(0, 5.35, 5.7), yaw=0, emit=0.9, thick=0.0)


def crane(coll):
    st = Static(coll); y = M("dm_crane", (250, 190, 30), rough=0.5, tex="noise", ts=2.0); dk = M("dm_crane_dk", (40, 40, 48), rough=0.5)
    x0, y0 = CRANE
    st.box(dk, (5, 5, 1.0), (x0, y0, PAVE + 0.5), bevel=0.1)
    for dx in (-1.0, 1.0):
        for dy in (-1.0, 1.0): st.box(y, (0.35, 0.35, CAB_Z), (x0 + dx, y0 + dy, CAB_Z / 2), bevel=0.04)
    for z in range(2, int(CAB_Z), 4):
        for (a, b, rot) in (((0, -1.0), (2.3, 0.2, 0.25), (0, 40, 0)), ((0, 1.0), (2.3, 0.2, 0.25), (0, -40, 0)),
                            ((-1.0, 0), (0.2, 2.3, 0.25), (40, 0, 0)), ((1.0, 0), (0.2, 2.3, 0.25), (-40, 0, 0))):
            st.box(y, b, (x0 + a[0], y0 + a[1], z + 2), rot=rot, bevel=0.02)
    st.box(y, (44, 1.6, 1.6), (x0 + 12, y0, CAB_Z + 4.6), bevel=0.1)          # jib along +x, counter-jib -x
    st.box(dk, (4.0, 3.0, 2.4), (x0 - 8.5, y0, CAB_Z + 3.2), bevel=0.1)        # counterweight
    st.box(y, (1.2, 1.2, 8), (x0, y0, CAB_Z + 8.6), bevel=0.05)
    # the cab: open at the front (-y) so we can see Grandma
    cab = M("dm_cab", (240, 240, 236), rough=0.5)
    st.box(cab, (4.2, 0.3, 3.6), (x0, y0 + 1.6, CAB_Z + 1.4), bevel=0.05); st.box(cab, (4.2, 3.4, 0.3), (x0, y0, CAB_Z + 3.1), bevel=0.05)
    st.box(cab, (4.2, 3.4, 0.3), (x0, y0, CAB_Z - 0.35), bevel=0.05)
    for dx in (-2.0, 2.0): st.box(cab, (0.3, 3.4, 3.6), (x0 + dx, y0, CAB_Z + 1.4), bevel=0.05)
    st.box(dk, (1.6, 0.6, 1.0), (x0 + 0.9, y0 - 0.6, CAB_Z + 0.5), bevel=0.05)    # control desk
    st.done("crane")
    E.picture("dm_cbanner", "crane_banner", coll, 8.0, 2.0, (x0, y0 - 1.3, 16.0), yaw=0, emit=0.2, thick=0.2, back=(40, 40, 48))


def puddles(coll):
    st = Static(coll); m = M("dm_puddle", (50, 58, 76), rough=0.03, spec=1.0); rnd = random.Random(3)
    for k in range(40):
        x = rnd.uniform(-60, 140); side = rnd.choice((-1, 1)); y = rnd.choice((side * rnd.uniform(13, 19), rnd.uniform(-11, 11)))
        z = PAVE + 0.012 if abs(y) > 12 else 0.08
        st.blob(m, 1.0, (x, y, z), (rnd.uniform(1.0, 2.6), rnd.uniform(0.7, 1.6), 0.02), sub=1)
    st.done("puddles")


# ------------------------------------------------------------------ props
def umbrella(name, coll, rgb):
    root = E.empty(name, coll)
    Mesher().cyl(1.9, 0.9, (0, 0, 0.45), n=10, r2=0.12).make(name + "_c", M(f"dm_umb{rgb[0]}_{rgb[1]}", rgb, rough=0.5, tex="fabric", ts=1.5), coll, True, root)
    Mesher().cyl(0.06, 2.2, (0, 0, -0.9), n=6).make(name + "_p", M("dm_umbpole", (40, 40, 46)), coll, True, root)
    return root


def briefcase(ch, rgb=(110, 70, 40)):
    g = ch.hand_pos("R")
    E.part(f"{ch.name}_case", M(f"dm_case{rgb[0]}", rgb, rough=0.5, tex="noise", ts=3.0), ch.c, (1.1, 0.35, 0.85), parent=g, inner=(0, 0, -0.55), bevel=0.08)


class Dog:
    def __init__(self, coll):
        fur = M("dm_dog", (214, 160, 96), rough=0.8, tex="noise", ts=2.5); dk = M("dm_dog_dk", (120, 80, 50), rough=0.8)
        self.root = E.empty("dog", coll)
        self.body = E.part("dog_body", fur, coll, (2.6, 1.2, 1.2), parent=self.root, loc=(0, 0, 1.6), bevel=0.15)
        self.head = E.part("dog_head", fur, coll, (1.2, 1.2, 1.1), parent=self.body, loc=(1.6, 0, 0.6), bevel=0.15)
        E.part("dog_snout", M("dm_snout", (240, 220, 190), rough=0.8), coll, (0.6, 0.7, 0.5), parent=self.head, inner=(0.8, 0, -0.2), bevel=0.1)
        E.part("dog_nose", M("dm_nose", (30, 26, 30)), coll, (0.2, 0.3, 0.2), parent=self.head, inner=(1.12, 0, -0.05), bevel=0.05)
        for s in (-1, 1):
            E.part(f"dog_ear{s}", dk, coll, (0.35, 0.25, 0.7), parent=self.head, inner=(-0.1, s * 0.55, 0.2), rot=(s * 15, 0, 0), bevel=0.06)
            E.part(f"dog_eye{s}", M("dm_dogeye", (20, 20, 24)), coll, (0.08, 0.16, 0.22), parent=self.head, inner=(0.61, s * 0.28, 0.2), bevel=0.03)
        E.part("dog_cap", M("dm_dogcap", (220, 40, 50), tex="fabric"), coll, (0.9, 1.0, 0.3), parent=self.head, inner=(0.05, 0, 0.65), bevel=0.08)
        E.part("dog_brim", M("dm_dogcap", (220, 40, 50)), coll, (0.6, 0.9, 0.08), parent=self.head, inner=(0.75, 0, 0.55), bevel=0.03)
        self.tail = E.part("dog_tail", fur, coll, (0.25, 0.25, 0.9), parent=self.body, loc=(-1.3, 0, 0.4), inner=(0, 0, 0.4), rot=(0, -30, 0), bevel=0.06)
        Mesher().box((1.9, 1.9, 0.35), (0, 0, 0), bevel=0.04).make("dog_box", M("dm_pizzabox", (236, 222, 196), rough=0.8), coll, True, self.body).location = (-0.1, 0, 0.8)
        E.picture("dog_lid", "pizza_lid", coll, 1.8, 1.8, (-0.1, 0, 0.98), parent=self.body, thick=0.0, tilt=-90)
        self.legs = []
        for dx in (-0.9, 0.9):
            for dy in (-0.4, 0.4):
                self.legs.append(E.part(f"dog_leg{dx}{dy}", fur, coll, (0.4, 0.4, 1.1), parent=self.root, loc=(dx, dy, 1.1), inner=(0, 0, -0.55), bevel=0.06))

    def trot(self, x, y, yaw, ph):
        self.root.location = (x, y, PAVE); self.root.rotation_euler = (0, 0, math.radians(yaw))
        for k, l in enumerate(self.legs): l.rotation_euler = (0, math.radians(30 * math.sin(ph + (k % 2) * math.pi + (k // 2) * math.pi)), 0)
        self.body.location.z = 1.6 + 0.08 * abs(math.sin(ph)); self.tail.rotation_euler = (math.radians(25 * math.sin(ph * 2)), math.radians(-30), 0)


def big_phone(coll):
    root = E.empty("phone", coll)
    Mesher().box((1.3, 0.18, 2.4), (0, 0, 0), bevel=0.14).make("ph_body", M("ph_body2", (24, 24, 30), rough=0.3), coll, True, root)
    scr = {k: E.picture("p_" + k, k, coll, 1.13, 2.1, (0, -0.1, 0), parent=root, emit=1.5, thick=0.0) for k in ("feed1", "feed2", "feed3", "ph_offer", "ph_pay", "ph_boss")}
    return root, scr


def megaphone(coll):
    root = E.empty("mega", coll)
    Mesher().cyl(0.25, 1.6, (0, 0, 0), rot=(0, 90, 0), n=14, r2=0.85).make("mega_c", M("dm_mega", (240, 240, 236), rough=0.4), coll, True, root)
    Mesher().cyl(0.86, 0.15, (0.8, 0, 0), rot=(0, 90, 0), n=14).make("mega_r", M("dm_mega_r", (230, 60, 60)), coll, True, root)
    return root


# ------------------------------------------------------------------ build
def build():
    C = Ctx()
    C.city = CT.City(seed=12, no_trees=(-70, 160))
    room(E.coll("room")); crane(E.coll("crane")); puddles(E.coll("puddles"))
    # Zed: mint pyjamas, messy pink hair, fluffy socks
    C.zed = person("zed", (150, 210, 190), (150, 210, 190), (226, 182, 150), "curtain", (232, 120, 170), scale=1.0, h2=(250, 240, 240), shoes=(250, 250, 250))
    for k in range(4): C.zed.extra(f"stripe{k}", (110, 180, 160), (2.04, 1.04, 0.14), (0, 0, 0.35 + k * 0.45), bevel=0.01)
    C.boss = person("boss", (80, 84, 96), (60, 62, 72), (200, 150, 116), "buzz", (30, 26, 24), scale=1.25); suit(C.boss, shirt=(240, 240, 240), tie=(200, 30, 40))
    C.baby = person("baby", (40, 50, 90), (40, 50, 90), (240, 204, 176), "none", (0, 0, 0), scale=0.45); suit(C.baby, shirt=(250, 250, 250), tie=(200, 40, 50)); glasses(C.baby); briefcase(C.baby)
    C.gran = person("gran", (255, 140, 40), (60, 60, 80), (172, 118, 86), "bob", (220, 220, 228), scale=0.9); glasses(C.gran); cap_front(C.gran, (255, 210, 40), (230, 180, 30))
    looks = [((40, 44, 58), (34, 34, 42), (246, 210, 186), "bob", (40, 30, 26), (230, 60, 70)),
             ((70, 80, 110), (40, 40, 50), (120, 80, 58), "buzz", (24, 20, 20), (250, 200, 50)),
             ((120, 60, 60), (40, 40, 48), (214, 168, 132), "pony", (60, 40, 30), (60, 140, 230)),
             ((50, 90, 80), (30, 30, 36), (200, 150, 116), "curtain", (36, 30, 30), (240, 240, 240)),
             ((90, 70, 120), (36, 36, 44), (172, 118, 86), "afro", (26, 22, 20), (120, 200, 120)),
             ((60, 60, 66), (30, 30, 36), (240, 204, 176), "capback", (200, 64, 54), (250, 140, 60))]
    C.walkers = []; pc = E.coll("props")
    for i, (sh, pa, sk, hs, hc, ub) in enumerate(looks):
        p = person(f"w{i}", sh, pa, sk, hs, hc, scale=0.95 + 0.05 * (i % 3)); suit(p, shirt=(240, 240, 240), tie=(30, 30, 40)); briefcase(p, ((110, 70, 40), (30, 30, 34))[i % 2])
        p.umb = umbrella(f"umb{i}", pc, ub); C.walkers.append(p)
    C.dog = Dog(E.coll("dogc"))
    C.phone, C.scr = big_phone(pc); C.mega = megaphone(pc)
    C.obj = E.picture("objection", "objection", pc, 3.6, 1.5, emit=0.6, thick=0.1, back=(28, 24, 34))
    C.papers = [E.part(f"paper{i}", M("dm_paper", (250, 250, 246), rough=0.7), pc, (0.7, 0.03, 0.9), bevel=0.01) for i in range(10)]
    C.money = [E.part(f"cash{i}", M("dm_cash", (90, 190, 110), rough=0.6, emit=(90, 190, 110), emit_k=0.3), pc, (1.0, 0.05, 0.5), bevel=0.01) for i in range(24)]
    C.beam = E.part("beam", M("dm_beam", (200, 70, 50), rough=0.5, tex="noise"), pc, (8, 0.7, 0.7), bevel=0.05)
    C.cable = E.part("cable", M("dm_cable", (30, 30, 34)), pc, (0.1, 0.1, 1.0), bevel=0.0, inner=(0, 0, -0.5))
    C.hands = [E.part("hand_h", M("dm_hand", (30, 30, 36)), pc, (0.22, 0.08, 1.0), inner=(0, 0, 0.45), bevel=0.02),
               E.part("hand_m", M("dm_hand", (30, 30, 36)), pc, (0.16, 0.08, 1.5), inner=(0, 0, 0.7), bevel=0.02)]
    C.clockf = E.picture("wclock", "wclock", pc, 2.6, 2.6, emit=0.3, thick=0.2, back=(60, 60, 70))
    C.blanket = E.part("blanket", M("dm_blanket", (240, 150, 90), rough=0.95, tex="fabric", ts=0.8), pc, (4.0, 1.6, 0.5), bevel=0.25)
    rm = M("dm_rain", (214, 226, 246), rough=0.3, emit=(214, 226, 246), emit_k=0.5)
    C.rain = [E.part(f"rain{i}", rm, pc, (0.035, 0.035, 1.3), bevel=0.0) for i in range(90)]
    C.props = [C.phone, C.mega, C.obj, C.beam, C.cable, C.clockf, C.blanket] + C.papers + C.money + C.rain + C.hands + [w.umb for w in C.walkers]
    L = E.coll("lights")
    C.L1 = E.point_light("L1", L, (0, 0, -100), (255, 255, 255), 0.0, radius=1.0, shadow=False)
    C.L2 = E.point_light("L2", L, (0, 0, -100), (255, 255, 255), 0.0, radius=2.0, shadow=True)
    C.always = ("lights", "props")
    return C


def reset(C):
    import bpy
    for p in C.props: E.gone(p)
    for l in (C.L1, C.L2): l.data.energy = 0.0
    for ob in ("c_sun", "c_halo"): bpy.data.objects[ob].hide_render = True
    C.city.lamps(0.7); C.city.windows(1.3)
    C.dog.root.location = (0, 0, -500)


def light(l, pos, rgb, w): l.location = pos; l.data.color = E.lin(rgb)[:3]; l.data.energy = w


def outside(C, cam_pos, target, fov, t, roll=0.0):
    E.mood("rainy"); E.cam(cam_pos, target, fov, roll=roll)
    light(C.L1, ((cam_pos[0] + target[0]) / 2, (cam_pos[1] + target[1]) / 2, cam_pos[2] + 3), (220, 228, 245), 2400)
    # rain: streaks falling through a box between the camera and what it looks at
    dx, dy, dz = target[0] - cam_pos[0], target[1] - cam_pos[1], target[2] - cam_pos[2]
    d = max(1.0, math.sqrt(dx * dx + dy * dy + dz * dz)); fx, fy = dx / d, dy / d; sx, sy = -fy, fx
    rnd = random.Random(7)
    for j, r in enumerate(C.rain):
        a = rnd.uniform(2.0, 14.0); b = rnd.uniform(-1, 1) * a * 0.45; h = rnd.uniform(-1, 1) * a * 0.9
        z = cam_pos[2] + h + 4.0 - ((t * 26 + rnd.uniform(0, 8)) % 8.0)
        E.put(r, (cam_pos[0] + fx * a + sx * b, cam_pos[1] + fy * a + sy * b, z), 1.0, (0, 8, 0))


def inside(C, cam_pos, target, fov, glow=1.0, roll=0.0, dim=0.0):
    E.mood("den", 1.0 - 0.5 * dim); E.cam(cam_pos, target, fov, roll=roll)
    light(C.L2, R(5.0, 2.6, 4.6), (255, 190, 120), 2600 * (1 - 0.3 * dim))


def walkers(C, t, which, ys, xs, speeds, cam_pos, face="stern", toward=None):
    for k, i in enumerate(which):
        p = C.walkers[i]; x = xs[k] + speeds[k] * t; y = ys[k]
        yaw = 90 if speeds[k] > 0 else -90
        if toward is not None: yaw = toward
        p.at(x, y, PAVE, yaw=yaw); p.walk(t * 11 + k * 1.3, amp=30, arm=8); p.face(face, t + k)
        p.pose(lean=(8, 0, 0), aL=(70, 4), aR=(-10 + 20 * math.sin(t * 11 + k), 6), lL=30 * math.sin(t * 11 + k * 1.3), lR=-30 * math.sin(t * 11 + k * 1.3))
        top = PAVE + (p.LH + p.TH + p.HH) * p.scale
        E.put(p.umb, (x + 0.1, y - 0.3, top + 1.0), 1.0, (8, 0, 0))


def zed_couch(C, t, face, lie=0.0, phone=True, glow_k=1.0, scr="feed1", jitter=0.0):
    z = C.zed; x, y = R(0.6, 3.0)[:2]
    if lie > 0.5:
        z.at(x + 2.4, y + 0.1, 2.3, yaw=0, pitch=0, roll=-82); z.face(face, t)
        z.pose(head=(-10, 0, 0), aL=(150, -10), aR=(120, 6), lL=0, lR=0)
        ph = (x - 2.6 + jitter * math.sin(t * 60), y - 1.2, 4.4)
        E.put(C.blanket, R(1.6, 2.6, 2.5), (1.0, 1.4, 1.0), (0, 0, 0))
    else:
        z.at(x, y + 0.2, 1.4 - 2.0 + 0.05, yaw=0); z.face(face, t)
        z.pose(lean=(-6, 0, 0), head=(16, 0, 0), aL=(70, 6), aR=(70, 6), lL=88, lR=88)
        ph = (x + jitter * math.sin(t * 60), y - 1.7, 2.6 + 0.04 * math.sin(t * 50) * jitter)
        E.put(C.blanket, R(0.6, 1.6, 1.7), (1.1, 2.0, 1.0), (0, 0, 0))
    if phone:
        E.put(C.phone, ph, 0.7, (-35 if lie < 0.5 else -60, 0, 0))
        for k, o in C.scr.items(): o.hide_render = k != scr
        light(C.L1, (ph[0], ph[1] - 1.4, ph[2] + 0.4), (150, 190, 255), 700 * glow_k)
    return ph


def feed_key(t, speed=3.0): return ("feed1", "feed2", "feed3")[int(t * speed) % 3]


# ------------------------------------------------------------------ the shots
def hook(C, t, T):
    """Everyone in my town works.  -- low on the wet pavement: umbrellas and briefcases rushing past, rain, the crane behind."""
    c = (8.0, 9.0, 1.4); tg = (18.0, 16.0, 4.2)
    outside(C, (c[0] + 0.6 * t, c[1], c[2]), (tg[0] + 0.6 * t, tg[1], tg[2]), 54, t)
    E.use("city", "puddles", "crane", *[f"w{i}" for i in range(6)], *C.always)
    walkers(C, t, range(6), [14.2, 16.4, 15.0, 17.8, 13.6, 18.6], [26, 20, 34, 12, 40, 28], [-7.5, -6.0, -8.0, -5.5, -7.0, -6.5], c)


def except_(C, t, T):
    """Except me.  -- in his dark room, under a blanket, lit by the phone."""
    c = R(1.8, -4.4, 5.0); inside(C, c, R(0.5, 3.0, 3.2), 46)
    E.use("room", "zed", *C.always)
    zed_couch(C, t, "c_tired", scr=feed_key(t))


def rule(C, t, T):
    """In this town, even babies have jobs.  -- a baby in a suit marches with the commuters, briefcase swinging."""
    bx = lerp(30.0, 25.0, t / T); by = 14.6
    c = (bx - 3.6, 7.6, 2.2); outside(C, c, (bx - 0.4, by, 1.6), 50, t)
    E.use("city", "puddles", "baby", "w0", "w1", "w2", *C.always)
    b = C.baby; b.at(bx, by, PAVE, yaw=-90 + 25); b.walk(t * 14, amp=34, arm=10); b.face("stern", t)
    walkers(C, t, (0, 1, 2), [16.4, 13.2, 17.6], [33, 31, 36], [-3.2, -3.0, -3.4], c)


def baby(C, t, T):
    """The baby is a lawyer.  -- on a crate he points: OBJECTION!; papers fly."""
    x, y = 40.0, 15.0
    c = (x + 0.4, y - 6.4, 2.8); outside(C, c, (x, y, 2.4), 44, t)
    E.use("city", "puddles", "baby", "w3", *C.always)
    b = C.baby; b.at(x, y, PAVE + 0.0, yaw=yaw_to(c[0] - x, c[1] - y) + 30); b.face("stern" if t < 0.25 else "shock", t)
    pt = ease_out(ramp(t, 0.15, 0.3)); b.pose(aL=(80 * pt, 30), aR=(10, 6), head=(-6, -20, 0), lean=(0, 0, -6 * pt))
    w = C.walkers[3]; w.at(x + 2.2, y + 1.0, PAVE, yaw=-60); w.face("scared" if t > 0.3 else "stern", t); w.pose(aL=(10, 30 * pt), aR=(-10, 6), lean=(-8 * pt, 0, 0))
    k = ease_out(ramp(t, 0.3, 0.45))
    if k > 0: E.put(C.obj, (x + 0.8, y - 0.4, 4.4 + 0.3 * k), k, (0, 0, yaw_to(c[0] - x, c[1] - y)))
    rnd = random.Random(2)
    for j, p in enumerate(C.papers):
        u = max(0.0, t - 0.3) * 1.4
        E.put(p, (x + rnd.uniform(-2, 3) * u, y - 1 + rnd.uniform(-1, 1), 1.6 + 4 * u - 3 * u * u + rnd.uniform(0, 1)), 1.0 if u > 0 else 0.001,
              (rnd.uniform(0, 360) * u, rnd.uniform(0, 360) * u, 0))


def dog(C, t, T):
    """My dog delivers pizza.  -- low tracking shot beside the trotting delivery dog."""
    x = lerp(60.0, 52.0, t / T); y = 15.0
    c = (x - 2.2, y - 8.6, 2.4); outside(C, c, (x - 1.0, y, 1.8), 46, t)
    E.use("city", "puddles", "dogc", *C.always)
    C.dog.trot(x, y, 180, t * 16)


def gran(C, t, T):
    """Grandma drives a crane.  -- tilt up the crane, then into the cab: Grandma in a hard hat on the levers; the beam swings."""
    E.use("city", "puddles", "crane", "gran", *C.always)
    g = C.gran; x0, y0 = CRANE
    g.at(x0 - 0.4, y0 + 0.4, CAB_Z - 0.2 - 2.0 * g.scale + 1.0, yaw=-10); g.face("smug" if t > 0.45 else "happy", t)
    g.pose(lean=(-4, 0, 0), aL=(60 + 20 * math.sin(t * 9), 10), aR=(60, 10), lL=88, lR=88, head=(0, -10, 0))
    sw = math.sin(t * 3) * 4
    hx = x0 + 22; E.put(C.cable, (hx, y0, CAB_Z + 3.8), (1, 1, 18), (sw, 0, 0)); E.put(C.beam, (hx, y0 + 18 * math.sin(math.radians(sw)), CAB_Z + 3.8 - 18), 1.0, (0, 0, 20 + 30 * t))
    if t < 0.45:
        k = ease(ramp(t, 0, 0.45)); outside(C, (x0 - 6, -4.0, 2.5), (x0, y0, lerp(10, CAB_Z, k)), 54, t)
    else:
        outside(C, (x0 - 0.6, y0 - 9.0, CAB_Z + 2.6), (x0 - 0.3, y0, CAB_Z + 1.6), 40, t)


def me(C, t, T):
    """Me? I'm doomscrolling.  -- lying across the couch, the phone over his face, thumb flicking."""
    c = R(-0.6, -3.2, 2.6); inside(C, c, R(0.6, 3.0, 3.6), 48)
    E.use("room", "zed", *C.always)
    zed_couch(C, t, "c_tired", scr=feed_key(t, 5))
    C.zed.pose(lean=(-22, 0, 8), head=(24, 0, 14), aL=(70, 6), aR=(70, 6), lL=88, lR=88)


def _clock(C, t, spin):
    E.put(C.clockf, R(4.4, 4.85, 8.6), 1.0, (0, 0, 0))
    for k, (h, rate) in enumerate(zip(C.hands, (1.0, 12.0))):
        E.put(h, R(4.4, 4.6 - 0.05 * k, 8.6), 1.0, (0, -(spin * rate * 360) % 360, 0))


def hours(C, t, T):
    """Nine hours. Same reel.  -- the wall clock's hands whirl, the window goes dark; he has not moved."""
    k = ease(ramp(t, 0, T)); c = R(1.6, -6.2, 5.6); inside(C, c, R(1.6, 3.4, 5.0), 56, dim=k)
    E.use("room", "zed", *C.always)
    _clock(C, t, t * 0.9)
    zed_couch(C, t, "c_tired", scr="feed2", glow_k=1.0 + k)
    C.zed.pose(lean=(-22, 0, -8), head=(24, 0, -14), aL=(70, 6), aR=(70, 6), lL=88, lR=88)


def buzz(C, t, T):
    """Then a job offer popped up.  -- the phone rattles; JOB OFFER; he sits bolt upright."""
    c = R(0.6, -4.6, 5.0); inside(C, c, R(0.6, 2.6, 3.3), 44, dim=1.0)
    E.use("room", "zed", *C.always)
    zed_couch(C, t, "shock" if t > 0.25 else "c_tired", scr="ph_offer", jitter=1.0 if t < 0.5 else 0.2, glow_k=1.6)


def job(C, t, T):
    """Professional doomscroller.  -- over the phone: the offer, his star eyes behind it."""
    c = R(0.7, -1.4, 4.4); inside(C, c, R(0.6, 2.6, 3.3), 46, dim=1.0)
    E.use("room", "zed", *C.always)
    zed_couch(C, t, "wired", scr="ph_offer", glow_k=1.8)


def pay(C, t, T):
    """A million a month.  -- the salary screen; cash rains through the room."""
    c = R(0.8, -5.2, 5.2); inside(C, c, R(0.6, 2.6, 3.4), 52, dim=1.0)
    E.use("room", "zed", *C.always)
    zed_couch(C, t, "c_grin", scr="ph_pay", glow_k=1.8)
    rnd = random.Random(9)
    for j, m in enumerate(C.money):
        u = (t * 0.9 + j * 0.041) % 1.0
        E.put(m, R(rnd.uniform(-4, 5), rnd.uniform(0, 3.5), 9.5 - 9 * u), 1.0, (rnd.uniform(0, 90) + 300 * u, 0, rnd.uniform(0, 360) + 200 * u))


def boss(C, t, T):
    """Now my boss yells: SCROLL FASTER!  -- the boss looms behind the couch with a megaphone; Zed scrolls in a panic."""
    c = R(-1.4, -5.8, 5.2); inside(C, c, R(0.8, 2.8, 4.4), 54, dim=1.0)
    E.use("room", "zed", "boss", *C.always)
    zed_couch(C, t, "scared", scr="ph_boss" if t < 0.5 else feed_key(t, 9), jitter=1.0, glow_k=1.8)
    b = C.boss; bx, by = R(2.6, 4.2)[:2]; b.at(bx, by, 0.0, yaw=yaw_to(-2.0, -3.0)); b.face("stern", t)
    yell = 1 if t > 0.75 else 0
    b.pose(lean=(10 + 10 * yell, 0, 0), aR=(85, 0), aL=(20, 20 + 40 * yell), head=(-8, 0, 0), bob=0.1 * yell * abs(math.sin(t * 20)))
    E.put(C.mega, (bx - 1.8, by - 1.2, 5.2 + 0.1 * yell * math.sin(t * 40)), 0.7, (0, 10, 215))


def loop(C, t, T):
    """So now...  -- pull back from the boss and the frantic scrolling, out to the rainy street."""
    k = ease_in(ramp(t, 0, T))
    c = R(-1.4, lerp(-5.8, -9.8, k), lerp(5.2, 6.4, k)); inside(C, c, R(0.8, 2.8, 4.4), lerp(54, 60, k), dim=1.0)
    E.use("room", "zed", "boss", *C.always)
    zed_couch(C, t, "scared", scr=feed_key(t, 10), jitter=1.0, glow_k=1.8)
    b = C.boss; bx, by = R(2.6, 4.2)[:2]; b.at(bx, by, 0.0, yaw=yaw_to(-2.0, -3.0)); b.face("stern", t)
    b.pose(lean=(18, 0, 0), aR=(85, 0), aL=(20, 60), head=(-8, 0, 0), bob=0.1 * abs(math.sin(t * 20)))
    E.put(C.mega, (bx - 1.8, by - 1.2, 5.2), 0.7, (0, 10, 215))


SHOTS = {"hook": hook, "except": except_, "rule": rule, "baby": baby, "dog": dog, "gran": gran, "me": me, "hours": hours,
         "buzz": buzz, "job": job, "pay": pay, "boss": boss, "loop": loop}
