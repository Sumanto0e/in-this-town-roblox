"""The scene file for "In This Town, A Number Shows How Far Your Soulmate Is".
First story in the bright style (see README "Bright style"): the rt_skyline.py set (ultra-tall slim towers, green
park, fluffy clouds), bright noon -> pink twilight -> night, a moving camera in every shot (E.cam_path / E.orbit),
small characters in big places, glowing 3D distance numbers over every head that count live.
Extra places built here, away from the skyline: a brick SCHOOL, a beach with a parasol, a plane cabin, Nia's house,
a dark hallway and her bedroom with the monster.
Textures: stories/soulmate_distance_tex.py."""
import math, json, os, random
import bpy
from mathutils import Vector
import rt_engine as E
import rt_skyline as SK
from rt_engine import M, Mesher, Static, lerp, lerp3, ease, ease_out, ease_in, ramp, pop, wig
from rt_cast import person, glasses, scarf, backpack, hoodie, headphones, cap_front, heart

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WALK_Z = 0.2
SCHOOL = (-700.0, 0.0); BEACH = (-700.0, 260.0); CABIN = (-900.0, -300.0, 300.0); HOUSE = (-700.0, -260.0); HALL = (-1000.0, 120.0)
_W = json.load(open(os.path.join(HERE, "build", "words.json")))["words"]
_S = {s["id"]: s["t0"] for s in json.load(open(os.path.join(HERE, "build", "shots.json")))}


def word_t(shot_id, word):
    i = list(_S).index(shot_id)
    for w in _W:
        if w["shot"] == i and w["word"].strip(".?!,").lower() == word: return w["t0"] - _S[shot_id]
    return 0.0


class Ctx: pass


def yaw_to(dx, dy): return math.degrees(math.atan2(dx, -dy))


# ------------------------------------------------------------------ the floating numbers
FONT = None


def number(name, coll, rgb=(255, 70, 140)):
    global FONT
    if FONT is None:
        for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/opentype/inter/Inter-Black.otf"):
            if os.path.exists(f): FONT = bpy.data.fonts.load(f); break
    m = M(f"num_{rgb[0]}_{rgb[1]}", rgb, rough=0.3, emit=rgb, emit_k=3.2)
    ob = E.text3d(name, "5 m", m, coll, size=1.0, depth=0.12)
    if FONT: ob.data.font = FONT
    ob.data.bevel_depth = 0.03
    return ob


def show_num(ob, text, pos, cam_pos, size=1.0):
    ob.data.body = text; ob.location = pos; ob.scale = (size,) * 3
    d = Vector(cam_pos) - Vector(pos)
    ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()


def over(ch, z0=WALK_Z, extra=1.3):
    x, y, _ = ch.root.location
    return (x, y, z0 + (ch.LH + ch.TH + ch.HH) * ch.scale + extra * ch.scale)


def km(v): return f"{v:.1f} km" if v >= 1 else f"{int(round(v * 1000))} m"


# ------------------------------------------------------------------ extra places
def school(coll):
    st = Static(coll); x0, y0 = SCHOOL
    st.box(M("ss_lawn", (100, 180, 90), rough=0.95, tex="grass", ts=0.25), (140, 120, 0.4), (x0, y0, 0.2), bevel=0)
    st.box(M("ss_yard", (220, 214, 200), tex="tiles", ts=0.6), (40, 18, 0.45), (x0, y0 - 6, 0.22), bevel=0)
    brick = M("ss_brick", (190, 84, 64), rough=0.85, tex="brick", ts=0.6); trim = M("ss_trim", (240, 236, 226), rough=0.6)
    st.box(brick, (44, 12, 16), (x0, y0 + 10, 8), bevel=0.1); st.box(trim, (46, 13, 1.0), (x0, y0 + 10, 16.5), bevel=0.1)
    st.box(brick, (10, 12, 26), (x0, y0 + 10, 13), bevel=0.1); st.box(trim, (11, 13, 1.0), (x0, y0 + 10, 26.4), bevel=0.1)
    win = M("ss_win", (150, 200, 240), rough=0.1, spec=0.9, emit=(200, 230, 255), emit_k=0.3)
    for dx in (-18, -12, -6, 6, 12, 18):
        for z in (5, 11): st.box(win, (3.4, 0.3, 3.4), (x0 + dx, y0 + 3.9, z), bevel=0.05)
    st.box(M("ss_door", (90, 60, 40), tex="planks"), (4, 0.3, 5.5), (x0, y0 + 3.9, 2.9), bevel=0.05)
    st.cyl(M("ss_pole", (220, 220, 226), rough=0.3), 0.15, 18, (x0 - 16, y0 - 8, 9), n=8)
    st.done("school")
    E.picture("ss_sign", "school_sign", coll, 9.0, 2.7, (x0, y0 + 3.85, 9.0), emit=0.3, thick=0.2, back=(30, 70, 140))
    fl = [M(f"ss_flag{i}", c, rough=0.7, tex="fabric") for i, c in enumerate(((230, 60, 60), (250, 250, 250)))]
    Mesher().box((4.0, 0.1, 1.2), (x0 - 14, y0 - 8, 16.8), bevel=0.02).make("ss_flag_a", fl[0], coll, False)
    Mesher().box((4.0, 0.1, 1.2), (x0 - 14, y0 - 8, 15.6), bevel=0.02).make("ss_flag_b", fl[1], coll, False)


def beach(coll):
    st = Static(coll); x0, y0 = BEACH
    st.box(M("bb_sand", (240, 214, 170), rough=0.95, tex="noise", ts=0.5), (160, 60, 0.6), (x0, y0, 0.3), bevel=0)
    st.box(M("bb_sea", (40, 170, 220), rough=0.05, spec=1.0), (1200, 800, 0.4), (x0, y0 + 430, 0.25), bevel=0)
    st.box(M("bb_foam", (250, 252, 255), rough=0.6), (160, 2.0, 0.42), (x0, y0 + 30, 0.42), bevel=0.1)
    st.cyl(M("bb_pole", (250, 250, 250)), 0.15, 7, (x0 + 1.5, y0 + 1.0, 3.5), n=8)
    Mesher().cyl(4.0, 1.6, (x0 + 1.5, y0 + 1.0, 7.2), n=16, r2=0.2).make("bb_parasol", M("bb_par", (240, 80, 90), rough=0.6, tex="fabric"), coll, True)
    trunk = M("bb_palm", (150, 112, 78), rough=0.9, tex="noise"); leaf = M("bb_frond", (70, 170, 90), rough=0.8, tex="noise", ts=2.0)
    for (dx, dy) in ((-14, 4), (16, -2), (30, 6), (-30, -4)):
        st.box(trunk, (0.8, 0.8, 12), (x0 + dx, y0 + dy, 6.3), rot=(0, 6, 0), bevel=0.15)
        for j in range(6):
            a = j * 60; st.box(leaf, (5.4, 1.3, 0.25), (x0 + dx + 0.6 + 2.4 * math.cos(math.radians(a)), y0 + dy + 2.4 * math.sin(math.radians(a)), 12.2), rot=(0, 18, a), bevel=0.08)
    st.done("beachset")
    E.picture("bb_towel", "towel", coll, 2.4, 4.8, (x0 - 0.8, y0 + 0.4, 0.62), tilt=-90, thick=0.0)


def cabin(coll):
    st = Static(coll); x0, y0, z0 = CABIN
    wall = M("cb_wall", (236, 236, 240), rough=0.5); floor = M("cb_floor", (60, 70, 100), rough=0.9, tex="fabric")
    st.box(floor, (40, 9, 0.3), (x0, y0, z0), bevel=0)
    st.box(wall, (40, 0.4, 9), (x0, y0 - 4.6, z0 + 4.5), bevel=0); st.box(wall, (40, 0.4, 9), (x0, y0 + 4.6, z0 + 4.5), bevel=0)
    st.box(wall, (40, 9.6, 0.4), (x0, y0, z0 + 9.0), bevel=0)
    st.box(M("cb_bin", (220, 222, 228), rough=0.4), (40, 2.4, 1.6), (x0, y0 - 3.4, z0 + 7.6), bevel=0.2)
    seat = M("cb_seat", (40, 90, 170), rough=0.8, tex="fabric"); hd = M("cb_head", (240, 240, 244), rough=0.7, tex="fabric")
    for k in range(9):
        x = x0 - 16 + k * 4.0
        for sy in (-2.9, -1.2, 1.6, 3.3):
            st.box(seat, (1.8, 1.5, 0.8), (x, y0 + sy, z0 + 1.6), bevel=0.15); st.box(seat, (0.5, 1.5, 3.4), (x - 0.9, y0 + sy, z0 + 3.0), bevel=0.15)
            st.box(hd, (0.6, 1.2, 0.8), (x - 0.9, y0 + sy, z0 + 4.4), bevel=0.15)
    st.done("cabin")
    for k in range(9):
        E.picture(f"cb_win{k}", "plane_window", coll, 1.3, 1.8, (x0 - 15 + k * 4.0, y0 - 4.38, z0 + 4.4), yaw=180, emit=1.4, thick=0.0)


def house(coll):
    st = Static(coll); x0, y0 = HOUSE
    st.box(M("hs_lawn", (50, 80, 60), rough=0.95, tex="grass", ts=0.3), (80, 80, 0.4), (x0, y0, 0.2), bevel=0)
    st.box(M("hs_path", (170, 166, 160), tex="tiles"), (3, 22, 0.45), (x0, y0 - 8, 0.22), bevel=0)
    wall = M("hs_wall", (230, 214, 196), rough=0.8, tex="siding", ts=0.6); roof = M("hs_roof", (90, 60, 80), rough=0.8, tex="shingle", ts=0.6)
    st.box(wall, (16, 10, 9), (x0, y0 + 8, 4.5), bevel=0.1); st.prism(roof, 18, 12, 5, (x0, y0 + 8, 11.5), (0, 0, 0))
    st.box(M("hs_door", (120, 40, 50), tex="planks"), (2.6, 0.3, 5.0), (x0, y0 + 2.9, 2.5), bevel=0.05)
    lit = M("hs_win", (255, 220, 150), emit=(255, 200, 120), emit_k=1.5)
    for dx in (-5, 5): st.box(lit, (3, 0.3, 2.6), (x0 + dx, y0 + 2.9, 4.8), bevel=0.05)
    st.box(M("hs_winred", (255, 60, 60), emit=(255, 40, 40), emit_k=3.0), (2.4, 0.3, 2.0), (x0 + 5, y0 + 2.9, 10.5), bevel=0.05)  # her room upstairs
    st.done("house")


def hallway(coll):
    st = Static(coll); x0, y0 = HALL
    floor = M("hw_floor", (110, 80, 60), rough=0.7, tex="planks", ts=0.5); wall = M("hw_wall", (70, 74, 96), rough=0.9, tex="noise")
    st.box(floor, (6, 40, 0.3), (x0, y0, 0), bevel=0); st.box(wall, (6, 40, 0.3), (x0, y0, 8.0), bevel=0)
    for sx in (-1, 1): st.box(wall, (0.4, 40, 8), (x0 + sx * 3.2, y0, 4.0), bevel=0)
    st.box(M("hw_runner", (130, 40, 50), rough=0.95, tex="fabric"), (2.4, 34, 0.06), (x0, y0, 0.18), bevel=0.02)
    fr = M("hw_frame", (200, 170, 110), rough=0.4)
    for k in range(4): st.box(fr, (0.2, 2.2, 1.6), (x0 - 3.0, y0 - 12 + k * 7, 4.6), bevel=0.05)
    # end wall with the bedroom door frame (door itself is a prop)
    st.box(wall, (1.6, 0.4, 8), (x0 - 2.3, y0 + 14, 4.0), bevel=0); st.box(wall, (1.6, 0.4, 8), (x0 + 2.3, y0 + 14, 4.0), bevel=0)
    st.box(wall, (3.2, 0.4, 2.4), (x0, y0 + 14, 6.8), bevel=0)
    st.box(M("hw_doorframe", (230, 226, 216)), (3.4, 0.6, 0.3), (x0, y0 + 13.9, 5.65), bevel=0.04)
    # bedroom behind it: dark, red
    st.box(floor, (16, 14, 0.3), (x0, y0 + 21, 0), bevel=0); st.box(wall, (16, 0.4, 9), (x0, y0 + 28, 4.5), bevel=0)
    for sx in (-1, 1): st.box(wall, (0.4, 14, 9), (x0 + sx * 8, y0 + 21, 4.5), bevel=0)
    st.box(M("hw_bed", (90, 60, 110), rough=0.9, tex="fabric"), (6, 9, 1.6), (x0 + 4.5, y0 + 23, 0.8), bevel=0.2)
    st.done("hallway")


class Monster:
    def __init__(self, coll):
        fur = M("mo_fur", (24, 18, 30), rough=0.95, tex="fabric", ts=1.5); claw = M("mo_claw", (240, 236, 220), rough=0.4)
        self.root = E.empty("monster", coll)
        self.body = E.part("mo_body", fur, coll, (2.6, 1.6, 4.2), parent=self.root, loc=(0, 0, 4.6), inner=(0, 0, 2.1), bevel=0.3)
        self.head = E.part("mo_head", fur, coll, (3.0, 2.4, 2.6), parent=self.body, loc=(0, 0, 4.2), inner=(0, 0, 1.3), bevel=0.4)
        E.picture("mo_face", "monster_face", coll, 2.7, 2.4, (0, -1.22, 1.25), parent=self.head, emit=1.6, thick=0.0)
        for s in (-1, 1):
            E.part(f"mo_horn{s}", claw, coll, (0.35, 0.35, 1.2), parent=self.head, inner=(s * 1.1, 0, 2.9), rot=(0, s * -20, 0), bevel=0.08)
        self.arm = {}
        for s, sx in (("L", 1), ("R", -1)):
            a = E.part(f"mo_arm{s}", fur, coll, (0.7, 0.7, 5.2), parent=self.body, loc=(sx * 1.7, 0, 3.8), inner=(0, 0, -2.4), bevel=0.15)
            for k in (-0.2, 0, 0.2): E.part(f"mo_claw{s}{k}", claw, coll, (0.12, 0.12, 0.7), parent=a, inner=(k, -0.2, -5.2), bevel=0.03)
            self.arm[s] = a
        for sx in (-0.7, 0.7): E.part(f"mo_leg{sx}", fur, coll, (0.9, 0.9, 4.6), parent=self.root, loc=(sx, 0, 4.6), inner=(0, 0, -2.3), bevel=0.15)

    def pose(self, x, y, z, yaw, lunge=0.0, arms=0.0, t=0.0):
        self.root.location = (x, y, z); self.root.rotation_euler = (0, 0, math.radians(yaw)); self.root.scale = (0.55,) * 3
        self.body.rotation_euler = (math.radians(-28 * lunge), 0, math.radians(3 * math.sin(t * 30) * lunge))
        self.head.rotation_euler = (math.radians(10 * lunge), 0, math.radians(6 * math.sin(t * 9)))
        for s, sx in (("L", 1), ("R", -1)):
            self.arm[s].rotation_euler = (math.radians(-150 * arms), math.radians(sx * 25 * arms), 0)


# ------------------------------------------------------------------ build
def build():
    C = Ctx()
    C.sky = SK.Skyline(seed=5)
    school(E.coll("school")); beach(E.coll("beachset")); cabin(E.coll("cabin")); house(E.coll("house")); hallway(E.coll("hallway"))
    C.nia = person("nia", (190, 170, 232), (70, 100, 150), (200, 150, 116), "pony", (30, 24, 28), scale=1.0, h2=(250, 240, 240))
    hoodie(C.nia, string=(255, 255, 255)); backpack(C.nia, (60, 170, 170))
    looks = [((240, 240, 244), (60, 90, 150), (246, 210, 186), "curtain", (110, 70, 40)),
             ((250, 190, 90), (50, 60, 90), (120, 80, 58), "afro", (26, 22, 20)),
             ((120, 200, 150), (40, 44, 60), (226, 182, 150), "bob", (60, 40, 30)),
             ((250, 150, 160), (70, 70, 90), (214, 168, 132), "pony", (150, 80, 44)),
             ((140, 180, 240), (40, 40, 50), (172, 118, 86), "buzz", (24, 20, 20)),
             ((240, 120, 90), (60, 60, 70), (240, 204, 176), "capback", (40, 30, 26)),
             ((200, 160, 230), (50, 56, 80), (200, 150, 116), "curtain", (30, 24, 24)),
             ((250, 230, 120), (40, 60, 100), (246, 210, 186), "bob", (230, 190, 110))]
    C.crowd = [person(f"p{i}", sh, pa, sk, hs, hc, scale=0.96 + 0.04 * (i % 3), h2=(245, 240, 235)) for i, (sh, pa, sk, hs, hc) in enumerate(looks)]
    pc = E.coll("props")
    C.nums = [number(f"num{i}", pc) for i in range(10)]
    C.hearts = [heart(f"h{i}", pc, rgb=[(255, 92, 150), (255, 130, 170)][i % 2], size=0.9) for i in range(8)]
    C.mon = Monster(E.coll("monster"))
    C.door = E.part("bdoor", M("hw_door", (150, 110, 80), rough=0.7, tex="planks"), pc, (3.0, 0.25, 5.6), inner=(1.5, 0, 2.8), bevel=0.05)
    C.dsign = E.picture("dsign", "door_sign", pc, 1.8, 0.8, (1.5, -0.15, 4.0), parent=C.door, emit=0.2, thick=0.05)
    C.knob = E.part("knob", M("hw_knob", (230, 190, 80), rough=0.2, spec=1.0), pc, ball=0.16, parent=C.door, inner=(2.6, -0.25, 2.6))
    C.props = [C.door] + C.nums + C.hearts
    L = E.coll("lights")
    C.L1 = E.point_light("L1", L, (0, 0, -100), (255, 255, 255), 0.0, radius=2.0, shadow=False)
    C.L2 = E.point_light("L2", L, (0, 0, -100), (255, 40, 40), 0.0, radius=1.0, shadow=True)
    C.always = ("lights", "props")
    return C


def reset(C):
    for p in C.props: E.gone(p)
    for l in (C.L1, C.L2): l.data.energy = 0.0
    C.sky.night(0.0)
    C.mon.root.location = (0, 0, -600)


def light(l, pos, rgb, w): l.location = pos; l.data.color = E.lin(rgb)[:3]; l.data.energy = w


def walkers(C, t, specs, cam_pos, nums=True):
    """specs: (index, x0, y, speed, number_text_or_fn)."""
    for k, (i, x0, y, v, txt) in enumerate(specs):
        p = C.crowd[i]; x = x0 + v * t
        p.at(x, y, WALK_Z, yaw=90 if v > 0 else -90); p.walk(t * 9 + k * 1.7, amp=26, arm=24); p.face(["happy", "wired", "mom", "happy"][k % 4], t + k)
        if nums: show_num(C.nums[k], txt(t) if callable(txt) else txt, over(p), cam_pos, 0.9)


# ------------------------------------------------------------------ the shots
def hook(C, t, T):
    """In this town, a number floats over your head.  -- worm's-eye up the towers, then a sweep down to people with glowing numbers."""
    E.mood("bright"); E.use("skyline", "sk_clouds", "p0", "p1", "p2", "p3", *C.always)
    c = E.cam_path(t, T, [(0.0, (0.0, -3.0, 1.5), (40.0, 60.0, 260.0), 74), (0.45, (2.0, -4.0, 2.5), (30.0, 10.0, 80.0), 64),
                          (1.0, (4.0, -5.5, 3.4), (16.0, 1.0, 4.4), 46)])
    walkers(C, t, [(0, 14, 2.5, -1.6, "1.2 km"), (1, 19, -2.0, -1.4, "300 m"), (2, 24, 1.0, -1.5, "4.8 km"), (3, 30, -3.0, -1.3, "75 m")], c)


def rule(C, t, T):
    """It's how far away your soulmate is.  -- orbit round one woman and the pink number over her head."""
    E.mood("bright"); E.use("skyline", "sk_clouds", "p3", *C.always)
    p = C.crowd[3]; x, y = 40.0, 0.0
    p.at(x, y, WALK_Z, yaw=-30); p.face("wired", t); p.pose(head=(-18, 0, 0), aL=(20, 20), aR=(4, 6))
    c = E.orbit(t, T, (x, y, 5.6), 9.0, 3.2, -50, 30, fov=50, look_z=5.0, lift=2.5)
    show_num(C.nums[0], "1.2 km", over(p), c, 1.1)
    light(C.L1, (x - 3, y - 5, 6), (255, 220, 230), 1600)


def walk(C, t, T):
    """Every evening, everyone walks home to theirs.  -- pink twilight, drone straight down on the walkway, everyone heading home."""
    E.mood("twilight"); C.sky.night(0.4); E.use("skyline", "sk_clouds", *[f"p{i}" for i in range(8)], *C.always)
    k = ease(ramp(t, 0, T)); c = (60.0 + 6 * k, -1.0, lerp(34.0, 26.0, k))
    E.cam(c, (60.0 + 6 * k, 0.0, 0.0), 58, roll=lerp(-20, -5, k))
    specs = [(i, 46 + i * 4.5, [-4.5, -1.5, 1.5, 4.5][i % 4], [-2.2, 2.0, -1.8, 2.4][i % 4], ["2 km", "900 m", "40 m", "3.1 km", "12 m", "600 m", "1.5 km", "80 m"][i]) for i in range(8)]
    walkers(C, t, specs, c)


def two(C, t, T):
    """Two kilometers.  -- low tracking shot beside a man walking home, his number ticking down."""
    E.mood("twilight"); C.sky.night(0.5); E.use("skyline", "sk_clouds", "p1", *C.always)
    x0 = 90.0
    p = C.crowd[1]; x = x0 - 3.0 * t; p.at(x, -1.5, WALK_Z, yaw=-90); p.walk(t * 9, amp=28, arm=26); p.face("happy", t)
    c = E.cam_path(t, T, [(0.0, (x0 - 9.0, -4.5, 2.2), (x0, -1.5, 4.4), 46), (1.0, (x0 - 8.5 - 3.0 * T, -5.5, 2.8), (x0 - 3.0 * T, -1.5, 4.8), 44)])
    show_num(C.nums[0], km(2.0 - 0.12 * t / T), over(p), c, 1.1)


def fifty(C, t, T):
    """Fifty meters.  -- behind a running girl; her boyfriend waves at the end of the walkway."""
    E.mood("twilight"); C.sky.night(0.5); E.use("skyline", "sk_clouds", "p2", "p4", *C.always)
    x0 = 130.0; p = C.crowd[2]; x = x0 + 9.0 * t; p.at(x, 0.5, WALK_Z, yaw=90); p.run(t * 14); p.face("wired", t)
    q = C.crowd[4]; q.at(x0 + 22, 0.5, WALK_Z, yaw=-90); q.face("mom", t); q.pose(aR=(20, 130 + 20 * math.sin(t * 12)), aL=(4, 6))
    c = E.cam_path(t, T, [(0.0, (x0 - 7.0, 3.0, 4.6), (x0 + 8, 0.5, 4.0), 50), (1.0, (x + 1.0 - 8.0, 3.0, 4.2), (x0 + 20, 0.5, 4.2), 46)])
    show_num(C.nums[0], f"{int(50 - 30 * t / T)} m", over(p), c, 1.1)
    show_num(C.nums[1], f"{int(50 - 30 * t / T)} m", over(q), c, 1.1)


def zero(C, t, T):
    """Zero.  -- they hug; both numbers read 0 m; hearts; a quick orbit with the sunset towers behind."""
    E.mood("twilight"); C.sky.night(0.5); E.use("skyline", "sk_clouds", "p2", "p4", *C.always)
    x, y = 150.0, 0.5; a = C.crowd[2]; b = C.crowd[4]
    a.at(x - 0.9, y, WALK_Z, yaw=90); b.at(x + 0.9, y, WALK_Z, yaw=-90); a.face("mom", t); b.face("mom", t)
    a.pose(aL=(80, -30), aR=(80, -30), head=(0, 0, 8)); b.pose(aL=(80, -30), aR=(80, -30), head=(0, 0, -8))
    c = E.orbit(t, T, (x, y, 4.4), 8.0, 3.0, 20, 70, fov=48, look_z=5.0)
    show_num(C.nums[0], "0 m", over(a), c, 1.1); show_num(C.nums[1], "0 m", over(b), c, 1.1)
    for j, h in enumerate(C.hearts[:5]):
        u = (t * 1.4 + j / 5) % 1.0; E.put(h, (x + math.sin(j * 2.3) * 1.6, y - 0.6, 6.0 + 4 * u), min(1, u * 6, (1 - u) * 5) * 0.8, (0, 0, 0))


def mine(C, t, T):
    """But mine always says five meters.  -- Nia alone on the walkway at dusk; crane up from her face to her 5 m and the towers."""
    E.mood("twilight", 0.9); C.sky.night(0.7); E.use("skyline", "sk_clouds", "nia", *C.always)
    x, y = 200.0, 0.0; n = C.nia; n.at(x, y, WALK_Z, yaw=0); n.face("c_tired", t); n.pose(head=(-14, 0, 0), aL=(4, 6), aR=(4, 6))
    c = E.cam_path(t, T, [(0.0, (x + 0.4, y - 4.6, 4.4), (x, y, 4.4), 44), (1.0, (x + 1.0, y - 9.0, 3.0), (x, y, 9.0), 56)])
    show_num(C.nums[0], "5 m", over(n), c, 1.2)
    light(C.L1, (x, y - 4, 6), (255, 210, 230), 1500)


def school_shot(C, t, T):
    """At school? Five.  -- in front of the brick SCHOOL, backpack on, a dolly round her."""
    E.mood("bright"); E.use("school", "nia", *C.always)
    x, y = SCHOOL[0] + 1.0, SCHOOL[1] - 6.0; n = C.nia; n.at(x, y, 0.45, yaw=-15); n.face("smug", t); n.pose(aL=(4, 6), aR=(4, 6), head=(-8, 0, 0))
    c = E.cam_path(t, T, [(0.0, (x - 7.0, y - 13.0, 3.0), (x, y + 6, 8.0), 54), (1.0, (x + 3.0, y - 10.0, 3.4), (x, y + 4, 6.0), 50)])
    show_num(C.nums[0], "5 m", over(n, 0.45), c, 1.2)


def beach_shot(C, t, T):
    """At the beach? Five.  -- on a towel under the parasol; the drone pulls up and back over the sea."""
    E.mood("bright"); E.use("beachset", "nia", *C.always)
    x, y = BEACH[0] - 0.8, BEACH[1] + 0.4; n = C.nia; n.at(x, y - 0.4, 0.62 - 1.95 + 0.2, yaw=180); n.face("mom", t)
    n.pose(lean=(-30, 0, 0), aL=(160, 30), aR=(160, 30), lL=88, lR=88)
    c = E.cam_path(t, T, [(0.0, (x + 2.0, y + 8.0, 5.0), (x, y, 2.0), 50), (1.0, (x + 4.0, y + 22.0, 20.0), (x, y, 1.0), 50)])
    show_num(C.nums[0], "5 m", (x, y - 0.4, 6.0), c, 1.3)


def plane_shot(C, t, T):
    """On a plane? Still five.  -- down the cabin aisle to Nia in a window seat; her number squashed against the ceiling."""
    E.mood("bright"); E.use("cabin", "nia", *C.always)
    x0, y0, z0 = CABIN; x = x0 + 4.0; y = y0 - 2.9
    n = C.nia; n.at(x + 0.3, y, z0 + 1.95 - 2.0, yaw=90); n.face("c_tired", t); n.pose(lean=(-6, 0, 0), aL=(40, 6), aR=(40, 6), lL=88, lR=88, head=(0, -30, 0))
    c = E.cam_path(t, T, [(0.0, (x + 12.0, y0 + 0.2, z0 + 5.4), (x, y, z0 + 4.4), 52), (1.0, (x + 5.0, y0 + 0.4, z0 + 5.2), (x, y, z0 + 5.4), 54)])
    show_num(C.nums[0], "5 m", (x + 0.6, y + 0.4, z0 + 6.3), c, 0.7)
    light(C.L1, (x + 3, y0, z0 + 7), (255, 250, 240), 2200)


def home(C, t, T):
    """Tonight, I finally walked home.  -- night: she walks up the path; the red window upstairs; 5 m flicks to 4 m."""
    E.mood("sky_night"); E.use("house", "nia", *C.always)
    x = HOUSE[0]; y = HOUSE[1] - 16 + 6.0 * t / T; n = C.nia; n.at(x, y, 0.45, yaw=180); n.walk(t * 8, amp=24, arm=20); n.face("happy", t)
    c = E.cam_path(t, T, [(0.0, (x + 3.0, y - 6.0, 3.0), (x, y + 8, 6.0), 56), (1.0, (x + 4.0, HOUSE[1] - 22, 8.0), (x, HOUSE[1] + 4, 8.0), 52)])
    show_num(C.nums[0], "5 m" if t < T - 0.25 else "4 m", over(n, 0.45), c, 1.2)
    light(C.L1, (x, y - 2, 6), (180, 190, 255), 900)


def count(C, t, T):
    """Four. Three. Two.  -- the dark hallway; the camera backs away as she walks; the number counts down on the words."""
    E.mood("sky_night", 0.6); E.use("hallway", "nia", *C.always)
    x0, y0 = HALL; y = y0 - 8 + 5.0 * t / T; n = C.nia; n.at(x0, y, 0.15, yaw=180); n.walk(t * 6, amp=16, arm=10); n.face("scared", t)
    c = E.cam_path(t, T, [(0.0, (x0 + 1.6, y0 - 13.0, 6.8), (x0, y0 + 14, 2.8), 56), (1.0, (x0 + 1.2, y0 - 10.0, 6.6), (x0, y0 + 14, 2.8), 52)])
    tw, tt = word_t("count", "three"), word_t("count", "two")
    show_num(C.nums[0], "4 m" if t < tw else ("3 m" if t < tt else "2 m"), over(n, 0.15), c, 1.0)
    E.put(C.door, (x0 - 1.5, y0 + 13.9, 0.15), 1.0, (0, 0, 0))
    light(C.L1, (x0, y - 3, 6.5), (150, 160, 230), 500); light(C.L2, (x0, y0 + 12.6, 2.0), (255, 30, 30), 700)


def door(C, t, T):
    """It was coming from my room.  -- close on NIA'S ROOM; red light under the door; her hand reaches for the knob."""
    E.mood("sky_night", 0.5); E.use("hallway", "nia", *C.always)
    x0, y0 = HALL; n = C.nia; n.at(x0 + 1.3, y0 + 11.4, 0.15, yaw=200); n.face("scared", t)
    n.pose(aL=(4, 6), aR=(lerp(10, 70, ease(ramp(t, 0.3, T))), 10), head=(6, 0, 0))
    E.put(C.door, (x0 - 1.5, y0 + 13.9, 0.15), 1.0, (0, 0, 0))
    c = E.cam_path(t, T, [(0.0, (x0 - 2.4, y0 + 9.0, 4.6), (x0 + 0.2, y0 + 13.9, 3.6), 48), (1.0, (x0 - 2.2, y0 + 10.6, 4.0), (x0 + 0.6, y0 + 13.9, 3.2), 42)])
    show_num(C.nums[0], "2 m", over(n, 0.15), c, 0.8)
    light(C.L2, (x0, y0 + 14.4, 0.3), (255, 30, 30), 600 + 200 * math.sin(t * 20)); light(C.L1, (x0 - 2, y0 + 9, 6), (150, 160, 230), 300)


def one(C, t, T):
    """One.  -- over her shoulder the door creaks open into red darkness; two eyes."""
    E.mood("sky_night", 0.4); E.use("hallway", "nia", "monster", *C.always)
    x0, y0 = HALL; n = C.nia; n.at(x0 + 1.5, y0 + 11.6, 0.15, yaw=190); n.face("scared", t); n.pose(aR=(70, 10), aL=(4, 6))
    E.put(C.door, (x0 - 1.5, y0 + 13.9, 0.15), 1.0, (0, 0, lerp(0, 80, ease(ramp(t, 0, T)))))
    C.mon.pose(x0 + 0.3, y0 + 17.5, 0.15, 0, t=t)
    c = E.cam_path(t, T, [(0.0, (x0 - 1.8, y0 + 8.6, 4.8), (x0 + 0.3, y0 + 18, 4.6), 46), (1.0, (x0 - 1.4, y0 + 10.0, 4.6), (x0 + 0.3, y0 + 18, 5.0), 38)])
    show_num(C.nums[0], "1 m", over(n, 0.15), c, 0.8)
    light(C.L2, (x0 + 1, y0 + 17, 3.0), (255, 20, 30), 900)


def scare(C, t, T):
    """Zero. AAAAH!  -- the monster lunges into the lens; red; shake; then it grins with 0 m over its head."""
    E.mood("sky_night", 0.4); E.use("hallway", "monster", *C.always)
    x0, y0 = HALL; lun = ease_out(ramp(t, 0.15, 0.45))
    my = lerp(y0 + 17.5, y0 + 11.8, lun); C.mon.pose(x0 + 0.3, my, 0.15, 0, lunge=lun, arms=lun, t=t)
    E.put(C.door, (x0 - 1.5, y0 + 13.9, 0.15), 1.0, (0, 0, 80))
    sh = 0.25 * lun * (1 - ramp(t, 0.9, 1.4))
    c = (x0 + 0.2 + sh * math.sin(t * 70), y0 + 8.2 + sh * math.cos(t * 63), 4.4 + sh * math.sin(t * 57))
    E.cam(c, (x0 + 0.3, my, lerp(4.2, 4.8, lun)), lerp(44, 60, lun), roll=6 * sh * math.sin(t * 40))
    show_num(C.nums[0], "0 m", (x0 + 0.3, my - 0.4, 6.3), c, 0.55)
    light(C.L2, (x0, my - 2.5, 3.0), (255, 40, 50), 900 + 700 * lun); light(C.L1, (x0 + 1, my - 3.0, 6.5), (200, 200, 255), 300)


SHOTS = {"hook": hook, "rule": rule, "walk": walk, "two": two, "fifty": fifty, "zero": zero, "mine": mine, "school": school_shot,
         "beach": beach_shot, "plane": plane_shot, "home": home, "count": count, "door": door, "one": one, "scare": scare}
