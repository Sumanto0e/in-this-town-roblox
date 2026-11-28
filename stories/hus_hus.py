"""The scene file for "In This Town, Nightbay... HUS HUS HUS".
New look: the Nightbay beach promenade at DAWN (pink horizon, soft blue sky, no sun disc): sea, sand, the curved
promenade with its lamps, a wooden NIGHTBAY BEACH sign, the city towers behind. Cast: Dex, a TV host (blue blazer,
red bow tie, microphone) and Bea, the shusher (mauve cardigan, glasses, auburn bob). Her HUS bursts pulse her body on
every syllable (onsets read from build/words.json); the last one ends with Dex's kick sending her up into the sky
until she is a twinkle. Voice: stories/hus_hus_voice.py. Textures: stories/hus_hus_tex.py."""
import math, json, os
import rt_engine as E
import rt_city as CT
from rt_engine import M, Mesher, Static, lerp, lerp3, ease, ease_out, ease_in, ramp, pop, wig
from rt_cast import person, glasses, scarf, suit

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E.MOODS["nb_dawn"] = ((255, 178, 160), (96, 140, 228), 1.0, (236, 210, 236), 0.62, 3.6, (255, 206, 178), (16, 330), 0.40, (214, 190, 240))
PX = 220.0
def bay_y(x): return -66.0 - 0.00042 * (x - 220.0) ** 2
PY = bay_y(PX) + 3.5      # promenade line the two stand on
PZ = 0.7                  # promenade top
DEX = (PX, PY); BEA = (PX - 2.4, PY)      # cameras on the land side (+y) look out to sea (-y)


class Ctx: pass


def yaw_to(dx, dy): return math.degrees(math.atan2(dx, -dy))


# timing from the voice build: absolute shot starts, HUS onsets, kick time
_W = json.load(open(os.path.join(HERE, "build", "words.json")))
_S = {s["id"]: s["t0"] for s in json.load(open(os.path.join(HERE, "build", "shots.json")))}
HUS = [w["t0"] for w in _W["words"] if w["word"].startswith("HU")]
KICK = _W["kick"]


def hus_pulse(ta):
    """1 right on each HUS onset, decaying fast."""
    p = 0.0
    for o in HUS:
        if ta >= o - 0.01: p = max(p, math.exp(-(ta - o) * 14.0))
    return p


# ------------------------------------------------------------------ set
def beach(coll):
    st = Static(coll)
    st.box(M("nb_sea", (40, 70, 130), rough=0.08, spec=1.0), (3000, 1400, 0.4), (400, -760, 0.1), bevel=0)
    sand = M("nb_sand", (226, 196, 160), rough=0.9, tex="noise", ts=0.5)
    prom = M("nb_prom", (176, 168, 176), rough=0.8, tex="tiles", ts=0.8)
    fill = M("nb_fill", (88, 84, 94), rough=0.8, tex="asphalt")
    curb = M("nb_curb", (236, 232, 226), rough=0.6)
    for x in range(40, 420, 10):
        y0 = bay_y(x); y1 = bay_y(x + 10); ang = math.degrees(math.atan2(y1 - y0, 10)); ym = (y0 + y1) / 2
        st.box(sand, (11.5, 14, 0.6), (x + 5, ym - 6, 0.3), rot=(0, 0, ang), bevel=0)
        st.box(prom, (11.5, 7, 0.7), (x + 5, ym + 3.5, 0.35), rot=(0, 0, ang), bevel=0)
        st.box(curb, (11.5, 0.5, 0.85), (x + 5, ym + 0.1, 0.42), rot=(0, 0, ang), bevel=0.04)
        st.box(fill, (11.5, abs(ym) - 49, 0.5), (x + 5, (ym - 50) / 2 + 4, 0.25), rot=(0, 0, ang), bevel=0)
    pole = M("nb_pole", (230, 232, 236), rough=0.4)
    lamp = M("nb_lamp", (255, 220, 170), emit=(255, 190, 120), emit_k=3.0)
    for x in range(46, 420, 14):
        y = bay_y(x) + 0.5; st.cyl(pole, 0.22, 8, (x, y, 4.0), n=8); st.ball(lamp, 0.8, (x, y, 8.4))
    # palm trees along the sand
    trunk = M("nb_palm", (150, 112, 78), rough=0.9, tex="noise"); leaf = M("nb_frond", (60, 150, 90), rough=0.8, tex="noise", ts=2.0)
    for x in range(60, 400, 22):
        if abs(x - PX) < 14: continue
        y = bay_y(x) - 5; st.box(trunk, (0.8, 0.8, 11), (x, y, 5.8), rot=(0, 6, 0), bevel=0.15)
        for k in range(6):
            a = k * 60; st.box(leaf, (5.0, 1.2, 0.25), (x + 0.6 + 2.2 * math.cos(math.radians(a)), y + 2.2 * math.sin(math.radians(a)), 11.0),
                               rot=(0, 18, a), bevel=0.08)
    mtn = [M("nb_mtn0", (150, 130, 190), rough=0.95), M("nb_mtn1", (120, 110, 170), rough=0.95)]
    for k in range(9):
        y = -520 + k * 120; hgt = 120 + (k * 53) % 140
        st.blob(mtn[k % 2], 1.0, (1060 + (k % 3) * 40, y, -20), (120, 90, hgt), sub=2)
    st.done("beach")


def mic(ch):
    g = ch.hand_pos("R")
    E.part(f"{ch.name}_mich", M("mic_handle", (30, 30, 36), rough=0.4), ch.c, (0.22, 0.22, 0.9), parent=g, inner=(0, -0.32, 0.25), bevel=0.05)
    E.part(f"{ch.name}_mic", M("mic_head", (190, 194, 204), rough=0.3, spec=0.9, tex="noise", ts=6.0), ch.c, ball=0.27, parent=g, inner=(0, -0.32, 0.78))


def sparkle(coll):
    root = E.empty("sparkle", coll); m = M("spark", (255, 255, 240), emit=(255, 250, 220), emit_k=8.0)
    s = Mesher(); s.box((3.0, 0.2, 0.42), (0, 0, 0), bevel=0.05); s.box((0.42, 0.2, 3.0), (0, 0, 0), bevel=0.05)
    s.box((1.4, 0.2, 0.3), (0, 0, 0), rot=(0, 45, 0), bevel=0.05); s.box((1.4, 0.2, 0.3), (0, 0, 0), rot=(0, -45, 0), bevel=0.05)
    s.make("sparkle_m", m, coll, True, root)
    return root


def build():
    C = Ctx()
    C.city = CT.City(seed=7, no_trees=(-200, 700))
    bc = E.coll("beach"); beach(bc)
    C.dex = person("dex", (40, 92, 170), (30, 30, 40), (120, 80, 58), "afro", (30, 22, 20), scale=1.0, h2=(240, 240, 240))
    suit(C.dex, jacket=(40, 92, 170), shirt=(250, 250, 250), tie=(230, 40, 60)); mic(C.dex)
    C.bea = person("bea", (150, 74, 118), (60, 50, 72), (240, 204, 176), "bob", (150, 80, 44), scale=0.97)
    glasses(C.bea); scarf(C.bea, (246, 226, 150))
    pc = E.coll("props")
    C.sign = E.picture("beachsign", "beach_sign", pc, 6.0, 2.1, (0, 0, 0), emit=0.3, thick=0.25, back=(90, 56, 34))
    C.post = E.part("signpost", M("nb_post", (110, 74, 48), tex="planks"), pc, (0.4, 0.4, 5.2), bevel=0.05, inner=(0, 0, 2.6))
    C.spark = sparkle(pc)
    C.props = [C.sign, C.post, C.spark]
    L = E.coll("lights")
    C.L1 = E.point_light("L1", L, (0, 0, -100), (255, 255, 255), 0.0, radius=2.0, shadow=False)
    C.always = ("beach", "lights", "props")
    return C


def reset(C):
    import bpy
    for p in C.props: E.gone(p)
    for ob in ("c_sun", "c_halo"): bpy.data.objects[ob].hide_render = True
    C.L1.data.energy = 0.0
    C.city.lamps(0.25); C.city.windows(0.7)
    E.put(C.sign, (PX + 4.6, PY - 2.4, PZ + 4.6), 1.0, (0, 0, 172)); E.put(C.post, (PX + 4.6, PY - 2.5, PZ), 1.0, (0, 0, 0))


def dawn(C, cam_pos, target):
    E.mood("nb_dawn")
    C.L1.location = (cam_pos[0] * 0.6 + target[0] * 0.4, cam_pos[1] * 0.6 + target[1] * 0.4, cam_pos[2] + 2)
    C.L1.data.color = E.lin((255, 214, 200))[:3]; C.L1.data.energy = 1600


def cam(C, pos, target, fov, roll=0.0):
    dawn(C, pos, target); E.cam(pos, target, fov, roll=roll); return pos


# ------------------------------------------------------------------ the two of them
def dex(C, t, face, cam_pos, aR=(64, 10), head=(0, 0, 0), lean=(0, 0, 0), turn=-0.0, aL=(6, 8)):
    d = C.dex; d.at(*DEX, PZ, yaw=yaw_to(cam_pos[0] - DEX[0], cam_pos[1] - DEX[1]) + turn); d.face(face, t)
    d.pose(head=head, lean=lean, aR=aR, aL=aL); return d


def bea(C, t, ta, face, cam_pos, x=None, lean_in=0.0, turn=35.0):
    """Bea shushing: hand at her mouth, the whole body snapping toward Dex on every HUS."""
    p = hus_pulse(ta); b = C.bea; bx = BEA[0] if x is None else x
    b.at(bx, BEA[1], PZ + 0.18 * p, yaw=yaw_to(cam_pos[0] - bx, cam_pos[1] - BEA[1]) + turn); b.face(face, ta)
    b.pose(head=(-6 - 10 * p, 12, -10 * p), lean=(8 + 10 * p + lean_in, 0, 6 + 8 * p + lean_in * 0.4), aR=(96 + 10 * p, -12), aL=(10, 18 + 30 * p),
           bob=0.1 * p, squash=1.0 + 0.06 * p)
    return b


def ab(sid, t): return _S[sid] + t


# ------------------------------------------------------------------ the shots
def intro(C, t, T):
    """In this town, Nightbay—  -- Dex the host, mic up, the beach at dawn behind him; slow push-in."""
    E.use("city", "dex", *C.always)
    k = ease_out(ramp(t, 0, T))
    c = cam(C, (PX - 0.8, PY + lerp(8.0, 7.0, k), 3.9), (PX - 0.3, PY, 4.0), 50)
    dex(C, t, "happy", c, aL=(20, 30 + 10 * math.sin(t * 6)), head=(-4, 0, wig(t, 3, 2)))


def hus1(C, t, T):
    """HUS! HUS! HUS!  -- Bea slides in from the right edge, finger to lips, snapping at him; Dex freezes."""
    E.use("city", "dex", "bea", *C.always)
    c = cam(C, (PX - 1.3, PY + 7.8, 3.9), (PX - 1.3, PY, 4.0), 54)
    dex(C, t, "shock", c, turn=20, head=(4, 10, -6))
    bea(C, t, ab("hus1", t), "stern", c, x=lerp(PX - 7.0, BEA[0], ease_out(ramp(t, 0, 0.14))))


def try2(C, t, T):
    """In this—  -- close on Dex, trying again, already annoyed; Bea's shoulder at the edge."""
    E.use("city", "dex", "bea", *C.always)
    c = cam(C, (PX - 0.2, PY + 5.6, 5.1), (PX - 0.1, PY, 5.0), 40)
    dex(C, t, "stern", c, head=(-2, 0, 0))
    bea(C, t, ab("try2", t), "stern", c)


def hus2(C, t, T):
    """HUS! HUS! HUS!  -- low angle on Bea, closer now, leaning right into him."""
    E.use("city", "dex", "bea", *C.always)
    c = cam(C, (PX - 4.2, PY + 6.4, 3.4), (PX - 1.6, PY, 4.5), 44)
    dex(C, t, "shock", c, turn=30)
    bea(C, t, ab("hus2", t), "stern", c, x=BEA[0] + 0.3, lean_in=6)


def try3(C, t, T):
    """In this—  -- extreme close on Dex, eyes dead."""
    E.use("city", "dex", "bea", *C.always)
    c = cam(C, (PX - 0.1, PY + 4.0, 5.3), (PX, PY, 5.2), 34)
    dex(C, t, "c_tired", c)
    bea(C, t, ab("try3", t), "stern", c, x=BEA[0] + 0.3)


def hus3(C, t, T):
    """HUS! HUS! HUS! HUS!  -- extreme close on Bea, every HUS a jolt of the camera."""
    E.use("city", "dex", "bea", *C.always)
    p = hus_pulse(ab("hus3", t))
    c = cam(C, (BEA[0] + 0.3 + 0.08 * p, PY + 4.4, 5.1 + 0.06 * p), (BEA[0] + 0.4, PY, 5.1), 34 - 2 * p)
    dex(C, t, "shock", c, turn=30)
    bea(C, t, ab("hus3", t), "shock", c, x=BEA[0] + 0.5, lean_in=8, turn=25)


def try4(C, t, T):
    """In—  -- a flash of Dex's open mouth."""
    E.use("city", "dex", "bea", *C.always)
    c = cam(C, (PX + 0.2, PY + 4.6, 5.0), (PX, PY, 5.1), 36, roll=-6)
    dex(C, t, "yawn", c)
    bea(C, t, ab("try4", t), "stern", c, x=BEA[0] + 0.6)


def hus4(C, t, T):
    """HUS! HUS!  -- side view: nose to nose."""
    E.use("city", "dex", "bea", *C.always)
    c = (PX - 1.1, PY + 7.4, 4.3); cam(C, c, (PX - 1.1, PY, 4.4), 38)
    dex(C, t, "stern", c, turn=-55, head=(0, 0, 0))
    bea(C, t, ab("hus4", t), "stern", c, x=PX - 1.9, lean_in=12, turn=60)


def try5(C, t, T):
    """In this town—  -- Dex turns back to the camera with a forced smile; she is still there."""
    E.use("city", "dex", "bea", *C.always)
    c = cam(C, (PX - 1.2, PY + 7.6, 4.0), (PX - 1.0, PY, 4.2), 48)
    dex(C, t, "c_grin", c, aL=(20, 30), head=(-4, 0, 6))
    bea(C, t, ab("try5", t), "stern", c, x=BEA[0] + 0.4)


def hus5(C, t, T):
    """HUS! HUS! HUS!  -- Bea hops on every HUS; the camera shakes with her."""
    E.use("city", "dex", "bea", *C.always)
    p = hus_pulse(ab("hus5", t))
    c = cam(C, (PX - 2.0 + 0.12 * p, PY + 7.0, 3.6), (PX - 1.6, PY, 4.3 + 0.1 * p), 46, roll=3 * p)
    dex(C, t, "c_tired", c, turn=25)
    b = bea(C, t, ab("hus5", t), "shock", c, x=BEA[0] + 0.4, lean_in=8)
    b.at(BEA[0] + 0.4, BEA[1], PZ + 0.6 * p, yaw=yaw_to(c[0] - BEA[0], c[1] - BEA[1]) + 35)


def try6(C, t, T):
    """In th—  -- extreme close, Dex has had enough. Dutch angle."""
    E.use("city", "dex", "bea", *C.always)
    c = cam(C, (PX - 0.1, PY + 3.8, 5.4), (PX, PY, 5.3), 32, roll=8)
    dex(C, t, "stern", c, head=(6, 0, 0))
    bea(C, t, ab("try6", t), "stern", c, x=BEA[0] + 0.4)


def _bea_fly(C, ta, cam_pos):
    """Bea after the kick: straight up, spinning, smaller and smaller."""
    u = max(0.0, ta - KICK); b = C.bea
    z = PZ + 18 * u + 14 * u * u; x = BEA[0] - 2.0 * u
    b.at(x, BEA[1] - 22.0 * u, z, yaw=yaw_to(cam_pos[0] - x, cam_pos[1] - BEA[1]) + 520 * u, pitch=-380 * u)
    b.face("scared", ta); b.pose(aL=(160, 40), aR=(160, 40), lL=30, lR=-20, head=(-20, 0, 0))
    return x, BEA[1] - 22.0 * u, z


def kick(C, t, T):
    """HUS! HU—  -- wide side shot: mid-HUS, Dex's leg snaps up and launches her into the sky."""
    E.use("city", "dex", "bea", *C.always)
    ta = ab("kick", t); c = (PX - 1.2, PY + 8.0, 3.8)
    cam(C, c, (PX - 1.2, PY, 4.6 + max(0, ta - KICK) * 14), 58)
    wind = ease(ramp(ta, KICK - 0.12, KICK)); snap = ease_out(ramp(ta, KICK - 0.03, KICK + 0.05)) * (1 - ramp(ta, KICK + 0.3, KICK + 0.5))
    d = C.dex; d.at(*DEX, PZ, yaw=-95); d.face("stern" if ta < KICK else "smug", t)
    d.pose(lean=(-14 * snap, 0, 4 * snap), lR=-30 * wind * (1 - snap) + 120 * snap, lL=-6 * snap, aR=(40, 30 + 30 * snap), aL=(-30 * snap, 40))
    if ta < KICK:
        bea(C, t, ta, "stern", c, x=PX - 2.0, lean_in=10, turn=70)
    else:
        _bea_fly(C, ta, c)


def fly(C, t, T):
    """AAAAAAAAAH!  -- from the sand looking up: she spins up into the dawn sky and becomes a twinkle."""
    E.use("city", "dex", "bea", *C.always)
    ta = ab("fly", t); c = (PX + 1.0, PY + 6.0, 1.4)
    x, y, z = _bea_fly(C, ta, c)
    k = ease(ramp(t, 0, T * 0.7))
    cam(C, c, (lerp(PX - 1.0, x, 0.6), lerp(PY, y, 0.6), lerp(10.0, min(z, 140.0), k)), 52)
    d = C.dex; d.at(*DEX, PZ, yaw=-10); d.face("smug", t); d.pose(head=(-30, 0, 0), aR=(64, 10), aL=(6, 8))
    tw = ramp(t, T - 0.75, T - 0.55) * (1 - ramp(t, T - 0.25, T))
    if tw > 0:
        E.put(C.spark, (x, y, min(z, 160.0)), (6.0 + 3.0 * math.sin(t * 30)) * tw * max(1.0, z / 50), (0, 0, t * 200))
        C.bea.at(x, y, -300)


def win(C, t, T):
    """In this town, Nightbay.  -- Dex straightens his bow tie and finally says it; quiet beach, push in."""
    E.use("city", "dex", *C.always)
    k = ease_out(ramp(t, 0, T))
    c = cam(C, (PX - 0.8, PY + lerp(8.0, 6.4, k), 3.9), (PX - 0.3, PY, 4.1), 48)
    dex(C, t, "mom" if t < 0.3 else "happy", c, aL=(20, 30 + 10 * math.sin(t * 6)), head=(-4, 0, wig(t, 3, 2)))


SHOTS = {"intro": intro, "hus1": hus1, "try2": try2, "hus2": hus2, "try3": try3, "hus3": hus3, "try4": try4, "hus4": hus4,
         "try5": try5, "hus5": hus5, "try6": try6, "kick": kick, "fly": fly, "win": win}
