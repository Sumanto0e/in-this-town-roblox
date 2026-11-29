"""The scene file for "In This Town, Your Balloon Floats As High As You're Happy".
New look: the rt_carnival.py amusement park in warm golden-hour light (turning Ferris wheel and carousel, striped
tents, stalls, string lights). Everyone has a balloon on a string, as high as they are happy: kids' balloons in the
sky, Grandpa's in outer space (the camera follows his string up through 'stratos' into 'space' with stars), and
Theo's grey one dragging on the paving, until Mia shares his cotton candy. Bright style, moving camera every shot.
Textures: stories/balloon_happy_tex.py."""
import math, random, json, os
import bpy
from mathutils import Vector
import rt_engine as E
import rt_carnival as CV
from rt_engine import M, Mesher, lerp, lerp3, ease, ease_out, ease_in, ramp, pop, wig
from rt_cast import person, glasses, headphones, scarf, cap_front, heart

WZ = CV.WZ
STALL = (60.0, -11.5)


class Ctx: pass


def yaw_to(dx, dy): return math.degrees(math.atan2(dx, -dy))


# ------------------------------------------------------------------ balloons
class Balloon:
    def __init__(self, name, coll, rgb, r=0.8):
        self.m = M(f"bl_{name}", rgb, rough=0.25, spec=0.9, emit=rgb, emit_k=0.15)
        self.root = E.empty(name, coll)
        Mesher().blob(r, (0, 0, 0), (1, 1, 1.18), sub=2).make(name + "_b", self.m, coll, True, self.root)
        Mesher().box((0.22, 0.22, 0.25), (0, 0, -r * 1.18 - 0.08), bevel=0.05).make(name + "_k", self.m, coll, True, self.root)
        self.r = r
        self.string = E.part(name + "_s", M("bl_string", (250, 250, 250), rough=0.6), coll, (0.05, 0.05, 1.0), inner=(0, 0, -0.5), bevel=0.0)

    def tie(self, top, hand, size=1.0):
        """Balloon centre at top, string down to hand (world points)."""
        self.root.location = top; self.root.scale = (size,) * 3
        bot = Vector(top) - Vector((0, 0, self.r * 1.18 * size + 0.15)); d = bot - Vector(hand); L = max(0.05, d.length)
        self.string.location = bot; self.string.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); self.string.scale = (1, 1, L)

    def colour(self, rgb, k=0.15):
        E.set_emit(self.m, k, rgb, base=rgb)

    def hide(self): E.gone(self.root); E.gone(self.string)


def hand(ch):
    return ch.grip.matrix_world.translation.copy()


def sync(): bpy.context.view_layer.update()


# ------------------------------------------------------------------ build
def build():
    C = Ctx()
    C.park = CV.Carnival(seed=4)
    pc = E.coll("props")
    C.theo = person("theo", (230, 180, 60), (110, 80, 60), (240, 204, 176), "afro", (220, 110, 50), scale=1.0, h2=(250, 240, 230)); glasses(C.theo)
    C.mia = person("mia", (250, 140, 180), (240, 240, 244), (172, 118, 86), "pony", (30, 24, 28), scale=0.97, h2=(255, 240, 240)); headphones(C.mia, (255, 255, 255))
    C.gramps = person("gramps", (90, 140, 100), (90, 84, 100), (226, 182, 150), "buzz", (220, 220, 226), scale=0.95); glasses(C.gramps)
    kid_looks = [((250, 90, 90), (60, 90, 160), "pony", (40, 30, 26)), ((90, 200, 230), (250, 200, 80), "curtain", (120, 80, 40)), ((250, 210, 80), (200, 80, 140), "bob", (30, 24, 24))]
    C.kids = [person(f"kid{i}", sh, pa, (240, 204, 176) if i != 1 else (120, 80, 58), hs, hc, scale=0.6, h2=(250, 240, 230)) for i, (sh, pa, hs, hc) in enumerate(kid_looks)]
    adult_looks = [((240, 240, 244), (60, 90, 150), (246, 210, 186), "bob", (200, 70, 50)), ((120, 200, 150), (50, 50, 70), (120, 80, 58), "afro", (26, 22, 20)),
                   ((180, 150, 240), (240, 220, 180), (214, 168, 132), "capback", (60, 40, 30)), ((250, 160, 100), (70, 70, 90), (240, 204, 176), "curtain", (240, 210, 120))]
    C.crowd = [person(f"a{i}", sh, pa, sk, hs, hc, scale=0.96 + 0.03 * (i % 3), h2=(250, 245, 235)) for i, (sh, pa, sk, hs, hc) in enumerate(adult_looks)]
    for ch in [C.theo, C.mia, C.gramps] + C.kids + C.crowd: ch.grip = ch.hand_pos("R")
    cols = [(255, 80, 100), (80, 170, 255), (255, 200, 60), (120, 220, 130), (200, 120, 255), (255, 140, 60), (255, 120, 200), (90, 230, 220)]
    C.bal = {"theo": Balloon("bal_theo", pc, (150, 156, 172)), "mia": Balloon("bal_mia", pc, (255, 70, 120)), "gramps": Balloon("bal_gramps", pc, (255, 210, 60))}
    for i, ch in enumerate(C.kids + C.crowd): C.bal[ch.name] = Balloon(f"bal_{ch.name}", pc, cols[i % len(cols)])
    C.card = E.picture("bingo", "bingo_card", pc, 1.2, 1.2, emit=0.4, thick=0.05)
    C.candy = E.empty("candy", pc)
    Mesher().blob(0.7, (0, 0, 1.0), (1, 1, 1.1), sub=2).make("candy_f", M("bl_candy", (255, 170, 210), rough=0.9, emit=(255, 190, 220), emit_k=0.3), pc, True, C.candy)
    Mesher().cyl(0.06, 1.4, (0, 0, 0.1), n=6).make("candy_s", M("bl_stick", (250, 240, 220)), pc, True, C.candy)
    C.sign = E.picture("candysign", "candy_sign", pc, 6.4, 1.8, (STALL[0], STALL[1] + 2.3, 7.2), emit=0.3, thick=0.15, back=(255, 170, 210))
    C.hearts = [heart(f"h{i}", pc, rgb=[(255, 92, 150), (255, 130, 170)][i % 2], size=0.7) for i in range(6)]
    sc = E.coll("stars"); C.stars = sc; rnd = random.Random(3)
    sm = M("bl_star", (255, 255, 240), emit=(255, 255, 240), emit_k=6.0)
    ms = Mesher()
    for k in range(260):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(120, 400); ms.box((0.6, 0.6, 0.6), (C_GX + r * math.cos(a), C_GY + r * math.sin(a), rnd.uniform(330, 900)), bevel=0)
    ms.make("stars_m", sm, sc, False)
    Mesher().blob(1.0, (C_GX + 160, C_GY + 260, 560), (60, 60, 60), sub=3).make("moon", M("bl_moon", (240, 236, 220), emit=(250, 246, 230), emit_k=2.5), sc, False)
    C.props = [C.card, C.candy] + C.hearts
    L = E.coll("lights")
    C.L1 = E.point_light("L1", L, (0, 0, -100), (255, 255, 255), 0.0, radius=2.0, shadow=False)
    C.always = ("lights", "props", "carnival", "carnival_rides")
    return C


C_GX, C_GY = 10.0, -2.0    # Grandpa's spot on the walkway


def reset(C):
    for p in C.props: E.gone(p)
    for b in C.bal.values(): b.hide()
    E.put(C.sign, (STALL[0], STALL[1] + 2.3, 7.2), 1.0, (0, 0, 0))
    C.L1.data.energy = 0.0
    C.bal["theo"].colour((150, 156, 172)); C.bal["theo"].r = 0.8


def fill(C, pos, w=1500, rgb=(255, 228, 200)): C.L1.location = pos; C.L1.data.color = E.lin(rgb)[:3]; C.L1.data.energy = w


def golden(C, t, k=1.0): E.mood("golden", k); C.park.spin(t + 3.0)


def walkers(C, t, specs):
    for i, (ch, x0, y, v, face, h) in enumerate(specs):
        x = x0 + v * t; ch.at(x, y, WZ, yaw=90 if v > 0 else -90)
        if abs(v) > 0.01: ch.walk(t * 8 + i, amp=24, arm=10)
        ch.face(face, t + i)
        a = ch.arm["R"]; ch.pose(aL=(4, 6), aR=(20, 40)) if abs(v) < 0.01 else None


def tie_all(C, specs, t):
    sync()
    for ch, h, sway in specs:
        p = hand(ch); top = (p.x + 0.6 * math.sin(t * 1.3 + p.x) * sway, p.y + 0.4 * math.cos(t * 1.1) * sway, p.z + h)
        C.bal[ch.name].tie(top, p)


# ------------------------------------------------------------------ the shots
def hook(C, t, T):
    """My balloon used to drag on the ground.  -- low behind Theo: his grey balloon bumping along the paving."""
    golden(C, t); E.use("theo", "a0", "a1", *C.always)
    x = 40.0 - 2.4 * t; y = -2.0
    th = C.theo; th.at(x, y, WZ, yaw=-90); th.walk(t * 7, amp=22, arm=8, head=(16, 0, 0)); th.face("c_tired", t)
    th.pose(head=(16, 0, 0), lean=(6, 0, 0), aR=(-20, 10), aL=(4, 6), lL=22 * math.sin(t * 7), lR=-22 * math.sin(t * 7))
    for ch, xx, yy in ((C.crowd[0], 30.0, 3.0), (C.crowd[1], 24.0, -4.5)):
        ch.at(xx, yy, WZ, yaw=90); ch.face("happy", t); ch.pose(aR=(20, 40), aL=(4, 6))
    c = E.cam_path(t, T, [(0.0, (x - 6.5, y - 4.0, 1.4), (x + 1.0, y, 2.4), 52), (1.0, (x - 6.0, y - 5.0, 2.4), (x + 1.0, y, 3.2), 50)])
    sync(); p = hand(th)
    C.bal["theo"].tie((p.x + 2.2, p.y + 0.2, WZ + 0.8 + 0.25 * abs(math.sin(t * 6))), p)
    tie_all(C, [(C.crowd[0], 6.0, 1), (C.crowd[1], 9.0, 1)], t)
    fill(C, (x + 4, y - 3, 3), 1200)


def rule(C, t, T):
    """In this town, your balloon floats as high as you're happy.  -- crane up the strings: the happier, the higher; the wheel turns."""
    golden(C, t); E.use(*[f"a{i}" for i in range(4)], *C.always)
    faces = ["c_tired", "happy", "wired", "c_grin"]; hs = [2.0, 6.0, 12.0, 20.0]
    for i, ch in enumerate(C.crowd):
        x = 22.0 + i * 3.4; y = 2.5 * (-1) ** i; ch.at(x, y, WZ, yaw=yaw_to(-1, -3)); ch.face(faces[i], t); ch.pose(aR=(20, 40), aL=(4, 6))
    c = E.cam_path(t, T, [(0.0, (24.0, -12.0, 3.4), (27.0, 0.0, 4.4), 54), (1.0, (22.0, -12.0, 9.0), (28.0, 6.0, 18.0), 60)])
    tie_all(C, [(ch, hs[i], 1) for i, ch in enumerate(C.crowd)], t)


def kids(C, t, T):
    """Kids? Sky high.  -- three kids running; the camera tilts up their strings to balloons way up in the sky."""
    golden(C, t); E.use(*[f"kid{i}" for i in range(3)], *C.always)
    for i, k in enumerate(C.kids):
        x = 0.0 - 4.0 * t + i * 1.8; y = -1.5 + i * 1.5; k.at(x, y, WZ, yaw=-90); k.run(t * 12 + i); k.face("wired", t + i)
        k.pose(aR=(10, 160), aL=(-30, 10), lL=40 * math.sin(t * 12 + i), lR=-40 * math.sin(t * 12 + i))
    k = ease(ramp(t, 0.1, T))
    c = E.cam_path(t, T, [(0.0, (-6.0, -8.0, 1.6), (0.0, 0.0, 2.0), 54), (1.0, (-8.0 - 4.0 * T, -10.0, 2.0), (-4.0 * T, 0.0, 34.0), 66)])
    tie_all(C, [(kd, 30.0 + 6 * i, 2) for i, kd in enumerate(C.kids)], t)


def gramps(C, t, T):
    """Grandpa won bingo. Outer space.  -- Grandpa jumps with his card; the camera rides his string up into the stars."""
    E.use("gramps", "stars", *C.always)
    g = C.gramps; jump = abs(math.sin(t * 9)) * (1 - ramp(t, 0.8, 1.0))
    g.at(C_GX, C_GY, WZ + 0.6 * jump, yaw=yaw_to(-1, -3)); g.face("wired", t); g.pose(aL=(150, 30), aR=(10, 170), head=(-10, 0, 0))
    sync(); p = hand(g)
    E.put(C.card, (C_GX - 1.4, C_GY - 0.8, 5.6 + 0.6 * jump), 1.0, (0, 0, 20))
    space = word_t("gramps", "outer") - 0.1
    k = ease_in(ramp(t, space - 0.3, T))
    top_z = 520.0
    hold = max(0.05, (space - 0.25) / T)
    c = E.cam_path(t, T, [(0.0, (C_GX + 2.0, C_GY - 9.0, 3.2), (C_GX, C_GY, 4.6), 50), (hold, (C_GX + 1.6, C_GY - 8.0, 3.8), (C_GX, C_GY, 5.4), 48), (min(0.95, hold + 0.12), (C_GX + 2.0, C_GY - 8.0, 6.0), (C_GX, C_GY, 40.0), 60),
                          (1.0, (C_GX + 14.0, C_GY - 30.0, top_z - 6.0), (C_GX, C_GY, top_z + 2.0), 56)])
    E.mood("golden" if c[2] < 60 else ("stratos" if c[2] < 260 else "space")); C.park.spin(t + 3.0)
    C.bal["gramps"].tie((p.x, p.y, top_z), p, size=1.6)


def mine(C, t, T):
    """Mine? Dragging behind me.  -- side tracking shot: Theo trudges, the grey balloon scraping the ground behind him."""
    golden(C, t); E.use("theo", *C.always)
    x = 70.0 - 2.0 * t; y = 1.0; th = C.theo; th.at(x, y, WZ, yaw=-90); th.walk(t * 6, amp=20, arm=6, head=(20, 0, 0)); th.face("c_tired", t)
    th.pose(head=(20, 0, 0), lean=(8, 0, 0), aR=(-25, 8), aL=(4, 6), lL=20 * math.sin(t * 6), lR=-20 * math.sin(t * 6))
    c = E.cam_path(t, T, [(0.0, (x - 1.0, -7.5, 2.2), (x + 0.6, y, 2.6), 46), (1.0, (x - 3.0 - 2.0 * T, -7.5, 1.6), (x - 2.0 * T + 1.0, y, 2.0), 44)])
    sync(); p = hand(th)
    C.bal["theo"].tie((p.x + 2.6, p.y + 0.2, WZ + 0.8 + 0.2 * abs(math.sin(t * 5))), p)
    fill(C, (x, -4, 4), 1200)


def _pair(C, t, x, y, theo_face, mia_face, mia_reach=0.0):
    th = C.theo; th.at(x - 1.2, y, WZ, yaw=150); th.face(theo_face, t)
    th.pose(aL=(60, 6), aR=(-10, 10), head=(0, 10, 0))
    mi = C.mia; mi.at(x + 1.2, y, WZ, yaw=210); mi.face(mia_face, t)
    mi.pose(aL=(10 + 50 * mia_reach, 20 + 20 * mia_reach), aR=(20, 40), head=(0, -10, 6))
    E.put(C.candy, (x - 1.6, y - 1.6, 2.6), 1.0, (0, 0, 0))


def ask(C, t, T):
    """Then she asked to share my cotton candy.  -- at the COTTON CANDY stall; Mia leans in, pointing at his candy; slow orbit."""
    golden(C, t); E.use("theo", "mia", *C.always)
    x, y = STALL[0], -6.0
    _pair(C, t, x, y, "c_tired" if t < 0.6 else "shock", "happy", mia_reach=ease(ramp(t, 0.3, 0.8)))
    c = E.orbit(t, T, (x, y, 4.2), 9.0, 3.6, 165, 195, fov=48, look_z=4.6)
    tie_all(C, [(C.mia, 7.0, 1)], t)
    sync(); p = hand(C.theo); C.bal["theo"].tie((p.x + 2.4, p.y + 0.4, WZ + 0.8), p)
    fill(C, (x, y + 5, 6), 1500)


def jump(C, t, T):
    """My balloon jumped.  -- Theo's grey balloon pops up to head height and turns bright yellow; star eyes."""
    golden(C, t); E.use("theo", "mia", *C.always)
    x, y = STALL[0], -6.0
    _pair(C, t, x, y, "wired", "happy", 1.0)
    up = ease_out(ramp(t, 0.0, 0.35)); b = C.bal["theo"]
    b.colour(tuple(int(lerp(a, c, up)) for a, c in zip((150, 156, 172), (255, 210, 50))), 0.15 + 0.6 * up)
    c = E.cam_path(t, T, [(0.0, (x - 1.0, y + 7.0, 2.6), (x - 1.0, y, 3.4), 46), (1.0, (x - 1.0, y + 8.0, 4.0), (x - 1.0, y, 6.0), 50)])
    sync(); p = hand(C.theo); b.tie((p.x + lerp(2.4, 0.4, up), p.y + 0.3, lerp(WZ + 0.8, p.z + 5.0, up) + 0.3 * math.sin(t * 8) * up), p)
    tie_all(C, [(C.mia, 7.0, 1)], t)


def hand_shot(C, t, T):
    """She held my hand.  -- close: her hand finds his; his balloon climbs; a heart pops."""
    golden(C, t); E.use("theo", "mia", *C.always)
    x, y = STALL[0], -6.0
    th = C.theo; th.at(x - 0.9, y, WZ, yaw=160); th.face("wired", t); th.pose(aL=(40, 30), aR=(20, 40), head=(0, 10, 4))
    mi = C.mia; mi.at(x + 0.9, y, WZ, yaw=200); mi.face("mom", t); mi.pose(aR=(40, 30), aL=(20, 40), head=(0, -10, -4))
    c = E.cam_path(t, T, [(0.0, (x + 0.4, y + 6.4, 3.0), (x, y, 3.2), 44), (1.0, (x + 0.2, y + 5.4, 3.6), (x, y, 4.6), 44)])
    sync(); p = hand(th); C.bal["theo"].colour((255, 210, 50), 0.75); C.bal["theo"].tie((p.x + 0.3, p.y + 0.2, p.z + 5.0 + 2.0 * t), p)
    q = hand(mi); C.bal["mia"].tie((q.x - 0.2, q.y, q.z + 7.0), q)
    for j, h in enumerate(C.hearts[:3]):
        u = (t * 1.2 + j / 3) % 1.0; E.put(h, (x + math.sin(j * 2) * 0.8, y + 0.6, 4.4 + 3 * u), min(1, u * 6, (1 - u) * 5) * 0.7, (0, 0, 0))


def off(C, t, T):
    """It took off. With me.  -- from below: the balloon swells and lifts Theo off the ground, legs kicking."""
    golden(C, t); E.use("theo", "mia", *C.always)
    x, y = STALL[0], -6.0; lift = ease_in(ramp(t, 0.15, T)) * 6.0
    th = C.theo; th.at(x - 0.9, y, WZ + lift, yaw=160); th.face("shock", t); th.pose(aR=(10, 170), aL=(20, 60), lL=30 * math.sin(t * 14), lR=-30 * math.sin(t * 14), head=(-10, 0, 0))
    mi = C.mia; mi.at(x + 1.0, y, WZ, yaw=220); mi.face("shock", t); mi.pose(aL=(120, 20), aR=(20, 40), head=(-20, 0, 0))
    c = E.cam_path(t, T, [(0.0, (x + 1.0, y + 6.0, 1.0), (x - 0.9, y, 6.0), 58), (1.0, (x + 1.4, y + 6.4, 1.2), (x - 0.9, y, 10.0), 62)])
    sync(); p = hand(th); C.bal["theo"].colour((255, 210, 50), 0.75)
    C.bal["theo"].tie((p.x, p.y, p.z + 4.5), p, size=lerp(1.0, 2.6, ease(ramp(t, 0, T))))
    q = hand(mi); C.bal["mia"].tie((q.x - 0.2, q.y, q.z + 7.0), q)


def foot(C, t, T):
    """She grabbed my foot and laughed.  -- Mia jumps and catches his foot, laughing; both start to rise."""
    golden(C, t); E.use("theo", "mia", *C.always)
    x, y = STALL[0], -6.0; rise = 6.0 + 1.6 * t
    th = C.theo; th.at(x - 0.9, y, WZ + rise, yaw=160); th.face("shock" if t < 0.4 else "c_grin", t); th.pose(aR=(10, 170), aL=(20, 60), lL=10, lR=-30)
    mi = C.mia; grab = ease_out(ramp(t, 0.0, 0.3)); mz = WZ + lerp(0.0, rise - 5.6, grab)
    mi.at(x - 0.6, y + 0.4, mz, yaw=190); mi.face("c_grin", t); mi.pose(aL=(170, 10), aR=(170, -10), head=(-25, 0, 0), lL=10, lR=-10)
    c = E.orbit(t, T, (x - 0.8, y, rise + 2.0), 11.0, rise - 1.0, 160, 200, fov=56, look_z=rise + 1.0)
    sync(); p = hand(th); C.bal["theo"].colour((255, 210, 50), 0.75); C.bal["theo"].tie((p.x, p.y, p.z + 6.0), p, size=2.6)


def both(C, t, T):
    """Her balloon pulled us both up.  -- her pink balloon swells too; drone shot as they rise over the stalls and tents."""
    golden(C, t); E.use("theo", "mia", *C.always)
    x, y = STALL[0], -6.0; rise = 7.6 + 5.0 * t
    th = C.theo; th.at(x - 0.9, y, WZ + rise, yaw=160); th.face("c_grin", t); th.pose(aR=(10, 170), aL=(20, 60), lL=10, lR=-30)
    mi = C.mia; mi.at(x - 0.6, y + 0.4, WZ + rise - 5.6, yaw=190); mi.face("c_grin", t); mi.pose(aL=(170, 10), aR=(10, 160), head=(-20, 0, 0))
    c = E.cam_path(t, T, [(0.0, (x + 8.0, y + 10.0, rise + 2.0), (x - 0.8, y, rise), 54), (1.0, (x + 16.0, y + 16.0, rise + 10.0), (x - 0.8, y, rise - 2.0), 58)])
    sync(); p = hand(th); C.bal["theo"].colour((255, 210, 50), 0.75); C.bal["theo"].tie((p.x, p.y, p.z + 6.0), p, size=2.6)
    q = hand(mi); C.bal["mia"].tie((q.x + 1.6, q.y, q.z + 6.5), q, size=lerp(1.0, 2.6, ease(ramp(t, 0, 0.6))))


def loop(C, t, T):
    """Now my balloon never touches the ground.  -- the two float up beside the turning Ferris wheel at golden hour; slow orbit out."""
    golden(C, t); E.use("theo", "mia", *C.always)
    wx, wy, wz = CV.WHEEL; x, y, z = wx - 2.0, wy - 22.0, wz + 4.0 + 1.0 * t
    th = C.theo; th.at(x, y, z, yaw=0); th.face("c_grin", t); th.pose(aR=(10, 170), aL=(30, 40), lL=20, lR=-10)
    mi = C.mia; mi.at(x + 1.6, y, z, yaw=0); mi.face("mom", t); mi.pose(aL=(10, 160), aR=(30, 40), lL=-10, lR=20, head=(0, 0, 10))
    c = E.orbit(t, T, (x + 0.8, y, z + 3.0), 18.0, z + 2.0, -15, 20, fov=60, look_z=z + 4.0, lift=3.0)
    sync(); p = hand(th); C.bal["theo"].colour((255, 210, 50), 0.75); C.bal["theo"].tie((p.x - 0.6, p.y, p.z + 6.0), p, size=2.6)
    q = hand(mi); C.bal["mia"].tie((q.x + 0.6, q.y, q.z + 6.0), q, size=2.6)
    for j, h in enumerate(C.hearts):
        u = (t * 0.8 + j / 6) % 1.0; E.put(h, (x + 0.8 + math.sin(j * 2.3) * 2.0, y, z + 6 + 6 * u), min(1, u * 6, (1 - u) * 5) * 0.8, (0, 0, 0))


_HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_W = json.load(open(os.path.join(_HERE, "build", "words.json")))["words"]
_S = {s["id"]: s["t0"] for s in json.load(open(os.path.join(_HERE, "build", "shots.json")))}


def word_t(shot_id, word):
    i = list(_S).index(shot_id)
    for w in _W:
        if w["shot"] == i and w["word"].strip(".?!,:").lower() == word: return w["t0"] - _S[shot_id]
    return 0.0


SHOTS = {"hook": hook, "rule": rule, "kids": kids, "gramps": gramps, "mine": mine, "ask": ask, "jump": jump, "hand": hand_shot,
         "off": off, "foot": foot, "both": both, "loop": loop}
