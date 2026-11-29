"""The scene file for "In This Town, Every Lie Makes It Snow".
New look: the rt_suburb.py summer suburb at hot noon (pastel houses, picket fences, palms, pools, town hall) hit by
snow: a personal grey snow cloud over every liar's head, falling flakes, a blizzard on the mayor's crowd, Dad buried
into a snowman, and the whole town under a snow sheet with only roofs and palm tops showing. Bright style: a moving
camera in every shot. Textures: stories/lie_snow_tex.py."""
import math, random, json, os
import rt_engine as E
import rt_suburb as SB
from rt_engine import M, Mesher, Static, lerp, lerp3, ease, ease_out, ease_in, ramp, pop, wig
from rt_cast import person, glasses, scarf, cap_front, suit, heart, phone as hand_phone

PY = SB.PY; TX = SB.TOWN_X
_HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_W = json.load(open(os.path.join(_HERE, "build", "words.json")))["words"]
_S = {s["id"]: s["t0"] for s in json.load(open(os.path.join(_HERE, "build", "shots.json")))}


def word_t(shot_id, word):
    """Seconds into the shot at which a word is spoken (for syncing a beat to the voice)."""
    i = list(_S).index(shot_id)
    for w in _W:
        if w["shot"] == i and w["word"].strip(".?!,:").lower() == word: return w["t0"] - _S[shot_id]
    return 0.0


class Ctx: pass


def yaw_to(dx, dy): return math.degrees(math.atan2(dx, -dy))


# ------------------------------------------------------------------ props
def snow_cloud(name, coll, dark=False):
    root = E.empty(name, coll); rnd = random.Random(len(name))
    m = M("ls_cloud_dk" if dark else "ls_cloud", (120, 126, 140) if dark else (176, 182, 196), rough=0.95)
    ms = Mesher()
    for j in range(7): ms.blob(rnd.uniform(0.7, 1.1), (rnd.uniform(-1.4, 1.4), rnd.uniform(-0.5, 0.5), rnd.uniform(-0.2, 0.4)), (1.2, 1.0, 0.8), sub=1)
    ms.make(name + "_m", m, coll, True, root)
    return root


def big_sheet(coll):
    root = E.empty("snowsheet", coll)
    Mesher().box((520, 90, 20), (0, 0, -10), bevel=1.5).make("snowsheet_m", M("ls_snow", (250, 252, 255), rough=0.85, emit=(255, 255, 255), emit_k=0.2, tex="noise", ts=0.4), coll, True, root)
    return root


def drift(name, coll):
    root = E.empty(name, coll)
    Mesher().blob(1.0, (0, 0, 0), (1.4, 1.0, 0.6), sub=2).make(name + "_m", M("ls_snow", (250, 252, 255)), coll, True, root)
    return root


def shovel(coll):
    root = E.empty("shovel", coll)
    Mesher().box((0.14, 0.14, 3.0), (0, 0, 1.5), bevel=0.03).make("shovel_h", M("ls_wood", (170, 120, 70), tex="planks"), coll, True, root)
    Mesher().box((1.1, 0.12, 1.2), (0, 0, -0.5), bevel=0.06).make("shovel_b", M("ls_shovel", (230, 60, 60), rough=0.4, spec=0.7), coll, True, root)
    return root


def ice_truck(coll):
    root = E.empty("truck", coll)
    body = M("ls_truck", (250, 250, 250), rough=0.4, spec=0.6); pink = M("ls_truckp", (250, 160, 200), rough=0.5)
    Mesher().box((11, 4.2, 5.2), (0, 0, 3.2), bevel=0.4).make("truck_b", body, coll, True, root)
    Mesher().box((4.0, 4.0, 3.4), (7.2, 0, 2.3), bevel=0.4).make("truck_cab", pink, coll, True, root)
    Mesher().box((5.0, 0.2, 2.4), (0, 2.15, 3.6), bevel=0.05).make("truck_hatch", M("ls_hatch", (40, 44, 60), rough=0.2), coll, True, root)
    wh = Mesher()
    for x in (-3.6, 6.4):
        for y in (-2.0, 2.0): wh.cyl(1.0, 0.6, (x, y, 1.0), rot=(90, 0, 0), n=14)
    wh.make("truck_wh", M("ls_tyre", (30, 30, 34), rough=0.8), coll, True, root)
    E.picture("truck_sign", "icecream_sign", coll, 7.0, 1.95, (0, 2.2, 5.9), parent=root, yaw=180, emit=0.4, thick=0.1)
    Mesher().blob(0.8, (0, 0, 7.4), (1, 1, 1.3), sub=1).make("truck_cone", M("ls_cream", (255, 200, 220)), coll, True, root)
    return root


def cookie_jar(coll):
    root = E.empty("jar", coll)
    Mesher().cyl(0.7, 1.3, (0, 0, 0.65), n=16).make("jar_g", M("ls_jar", (200, 230, 245), rough=0.05, spec=1.0), coll, True, root)
    Mesher().cyl(0.74, 0.3, (0, 0, 1.45), n=16).make("jar_l", M("ls_jarlid", (230, 80, 80)), coll, True, root)
    ms = Mesher()
    for k in range(5): ms.cyl(0.35, 0.12, (0.15 * math.sin(k * 2.1), 0.15 * math.cos(k * 2.1), 0.3 + k * 0.18), n=10)
    ms.make("jar_c", M("ls_cookie", (180, 120, 60), tex="noise"), coll, True, root)
    return root


def banner(coll, tex, x, y, w=14.0, h=3.6, z=8.0):
    root = E.empty("ban_" + tex, coll)
    Mesher().cyl(0.2, z + 2, (-w / 2 - 0.4, 0, (z + 2) / 2), n=8).make(f"ban_{tex}_pl", M("ls_pole", (240, 240, 244)), coll, True, root)
    Mesher().cyl(0.2, z + 2, (w / 2 + 0.4, 0, (z + 2) / 2), n=8).make(f"ban_{tex}_pr", M("ls_pole", (240, 240, 244)), coll, True, root)
    E.picture(f"ban_{tex}_p", tex, coll, w, h, (0, 0, z), parent=root, emit=0.3, thick=0.1)
    root.location = (x, y, 0); return root


# ------------------------------------------------------------------ build
def build():
    C = Ctx()
    C.sub = SB.Suburb(seed=8)
    C.rio = person("rio", (40, 170, 180), (200, 60, 60), (200, 150, 116), "buzz", (240, 210, 120), scale=1.0, h2=(250, 240, 220))
    glasses(C.rio, shades=True)
    for k, (dx, dz) in enumerate(((-0.5, 1.4), (0.4, 0.8), (0.6, 1.6), (-0.3, 0.6))):
        C.rio.extra(f"flower{k}", (255, 240, 120), (0.3, 0.06, 0.3), (dx, -0.53, dz), bevel=0.05)
    C.luna = person("luna", (250, 210, 80), (250, 210, 80), (240, 204, 176), "bob", (200, 70, 50), scale=0.97, h2=(255, 240, 230))
    C.luna.extra("skirt", (250, 196, 60), (2.3, 1.3, 0.9), (0, 0, 0.2), bevel=0.15, tex="fabric")
    C.mayor = person("mayor", (40, 50, 90), (40, 50, 90), (226, 182, 150), "buzz", (200, 200, 206), scale=1.08); suit(C.mayor, shirt=(250, 250, 250), tie=(200, 40, 50))
    C.mayor.extra("sash", (220, 50, 60), (0.45, 1.08, 2.5), (0.2, 0, 1.0), rot=(0, 35, 0), bevel=0.03)
    C.dad = person("dad", (120, 150, 200), (120, 110, 90), (172, 118, 86), "buzz", (40, 30, 26), scale=1.05); cap_front(C.dad, (240, 240, 240), (60, 90, 160)); hand_phone(C.dad, 0)
    C.kid = person("kid", (250, 120, 90), (60, 90, 160), (240, 204, 176), "curtain", (120, 80, 40), scale=0.6, h2=(250, 240, 230))
    for k in range(3): C.kid.extra(f"str{k}", (255, 255, 255), (2.04, 1.04, 0.25), (0, 0, 0.4 + k * 0.6), bevel=0.01)
    looks = [((250, 200, 90), (60, 90, 150), (246, 210, 186), "pony", (40, 30, 26)), ((90, 200, 160), (240, 240, 240), (120, 80, 58), "afro", (26, 22, 20)),
             ((240, 120, 160), (60, 60, 80), (226, 182, 150), "bob", (240, 220, 120)), ((120, 160, 240), (200, 190, 160), (214, 168, 132), "capback", (60, 40, 30)),
             ((250, 250, 250), (230, 100, 80), (172, 118, 86), "curtain", (30, 24, 24)), ((180, 230, 120), (70, 70, 90), (240, 204, 176), "beanie", (240, 120, 60))]
    C.crowd = [person(f"c{i}", sh, pa, sk, hs, hc, scale=0.95 + 0.04 * (i % 3), h2=(250, 245, 235)) for i, (sh, pa, sk, hs, hc) in enumerate(looks)]
    pc = E.coll("props")
    C.clouds = [snow_cloud(f"cl{i}", pc) for i in range(3)]; C.storm = snow_cloud("storm", pc, dark=True)
    fm = M("ls_flake", (255, 255, 255), rough=0.6, emit=(255, 255, 255), emit_k=0.8)
    C.flakes = [E.part(f"fl{i}", fm, pc, (0.16, 0.16, 0.16), bevel=0.04) for i in range(150)]
    C.sheet = big_sheet(pc); C.drifts = [drift(f"dr{i}", pc) for i in range(10)]
    C.shovel = shovel(pc); C.truck = ice_truck(pc); C.jar = cookie_jar(pc)
    C.icecream = E.part("cone", M("ls_cone", (220, 170, 100), tex="noise"), pc, cyl=(0.25, 0.9), bevel=0.0)
    C.scoop = E.part("scoop", M("ls_scoop", (255, 190, 210)), pc, ball=0.35)
    C.hearts = [heart(f"h{i}", pc, rgb=[(255, 92, 150), (255, 130, 170)][i % 2], size=0.8) for i in range(6)]
    bc = E.coll("banners")
    C.fest = banner(bc, "fest_banner", 60.0, 0.0, w=16.0, h=4.1, z=9.0)
    C.pizza = banner(bc, "pizza_banner", TX, 22.0, w=14.0, h=3.6, z=8.5)
    C.props = C.clouds + [C.storm, C.sheet, C.shovel, C.truck, C.jar, C.icecream, C.scoop] + C.flakes + C.drifts + C.hearts
    L = E.coll("lights")
    C.L1 = E.point_light("L1", L, (0, 0, -100), (255, 255, 255), 0.0, radius=2.0, shadow=False)
    C.always = ("lights", "props", "banners")
    return C


def reset(C):
    for p in C.props: E.gone(p)
    C.L1.data.energy = 0.0


def fill(C, pos, w=1500, rgb=(255, 240, 225)): C.L1.location = pos; C.L1.data.color = E.lin(rgb)[:3]; C.L1.data.energy = w


def snowfall(C, t, centre, w=6.0, top=8.0, bottom=0.3, n=60, speed=2.2, start=0, size=1.0):
    """Flakes drifting down in a box over a spot (a liar's head, or round the camera)."""
    rnd = random.Random(start + 11)
    for j in range(n):
        f = C.flakes[(start + j) % len(C.flakes)]
        u = (t * speed / max(0.1, top - bottom) + rnd.random()) % 1.0
        x = centre[0] + rnd.uniform(-w / 2, w / 2) + 0.3 * math.sin(t * 2 + j); y = centre[1] + rnd.uniform(-w / 2, w / 2) + 0.3 * math.cos(t * 1.7 + j)
        E.put(f, (x, y, top - (top - bottom) * u), size, (j * 17 + t * 90, j * 29, 0))


def cloud_over(C, k, ch, t, scale=1.0, z0=PY):
    x, y, _ = ch.root.location; top = z0 + (ch.LH + ch.TH + ch.HH) * ch.scale
    E.put(C.clouds[k], (x, y, top + 1.6 * scale + 0.1 * math.sin(t * 3)), scale, (0, 0, t * 10))
    return (x, y, top + 1.2 * scale)


def person_at(ch, x, y, z, cam, face, t, **pose):
    ch.at(x, y, z, yaw=yaw_to(cam[0] - x, cam[1] - y)); ch.face(face, t); ch.pose(**pose)


# ------------------------------------------------------------------ the shots
def hook(C, t, T):
    """It's snowing in July. Someone lied.  -- crane down out of a hot blue sky full of flakes onto the summer street."""
    E.mood("summer"); E.use("suburb", *[f"c{i}" for i in range(4)], *C.always)
    c = E.cam_path(t, T, [(0.0, (46.0, -2.0, 22.0), (70.0, 4.0, 14.0), 64), (1.0, (50.0, -3.5, 3.0), (64.0, 1.0, 4.6), 52)])
    for i, (x, y) in enumerate(((58, 7.4), (61, -7.6), (64, 7.0), (67, -7.2))):
        p = C.crowd[i]; p.at(x, y, PY, yaw=yaw_to(c[0] - x, c[1] - y) + 30 * (-1) ** i); p.face("shock" if i % 2 else "wired", t)
        p.pose(head=(-30, 0, 0), aL=(20, 60), aR=(20, 60))
    snowfall(C, t, (c[0] + 8, c[1] + 2), w=18, top=c[2] + 10, bottom=0.2, n=150, speed=3.0, size=1.3)


def rule(C, t, T):
    """In this town, every lie makes it snow.  -- orbit round a smug guy with his own little snow cloud."""
    E.mood("summer"); E.use("suburb", "c4", *C.always)
    x, y = 90.0, -7.4
    c = E.orbit(t, T, (x, y, 5.0), 9.0, 3.4, 140, 220, fov=48, look_z=5.2, lift=1.5)
    person_at(C.crowd[4], x, y, PY, c, "smug", t, aL=(4, 6), aR=(60, 20), head=(-6, 0, 0))
    centre = cloud_over(C, 0, C.crowd[4], t, 1.4)
    snowfall(C, t, centre, w=2.6, top=centre[2], bottom=PY + 0.2, n=50, speed=2.0)
    fill(C, (x - 3, y + 5, 7))


def small(C, t, T):
    """Small lies? A few flakes.  -- a kid hiding the cookie jar behind his back; a tiny cloud, three flakes."""
    E.mood("summer"); E.use("suburb", "kid", *C.always)
    x, y = 112.0, 7.6
    c = E.cam_path(t, T, [(0.0, (x + 3.0, y - 6.0, 1.6), (x, y, 2.0), 46), (1.0, (x + 1.2, y - 4.6, 1.8), (x, y, 2.2), 44)])
    person_at(C.kid, x, y, PY, c, "smug", t, aL=(-30, 10), aR=(-30, 10), head=(0, 20 * math.sin(t * 3), 0))
    E.put(C.jar, (x, y + 0.9, PY), 0.6, (0, 0, 0))
    centre = cloud_over(C, 1, C.kid, t, 0.45)
    snowfall(C, t, centre, w=0.8, top=centre[2], bottom=PY + 0.2, n=4, speed=1.0, start=60, size=0.8)
    fill(C, (x + 2, y - 4, 3))


def mayor(C, t, T):
    """The mayor promised free pizza. Blizzard.  -- the town hall, FREE PIZZA banner; on Blizzard a giant cloud buries the crowd."""
    bl = ramp(t, word_t("mayor", "blizzard") - 0.05, T)
    E.mood("summer" if bl < 0.3 else "summer_storm"); E.use("suburb", "mayor", *[f"c{i}" for i in range(6)], *C.always)
    m = C.mayor; m.at(TX, 15.2, PY, yaw=0); m.face("happy" if bl <= 0 else "shock", t)
    m.pose(aL=(20, 40 + 30 * math.sin(t * 6)) if bl <= 0 else (150, 40), aR=(80, 10) if bl <= 0 else (150, 40), head=(-6, 0, 0))
    for i in range(6):
        p = C.crowd[i]; x = TX - 7.5 + i * 3.0; y = 8.0 + (i % 2) * 1.6
        p.at(x, y, PY, yaw=180 + (x - TX) * 2); p.face("wired" if bl <= 0 else "scared", t + i); p.pose(aL=(20, 60 + 40 * bl), aR=(20, 60 + 40 * bl))
    c = E.cam_path(t, T, [(0.0, (TX + 4.0, -2.0, 4.0), (TX, 15.0, 7.0), 54), (0.6, (TX + 2.0, -4.0, 6.0), (TX, 15.0, 9.0), 56), (1.0, (TX + 1.0, -8.0, 9.0), (TX, 12.0, 8.0), 62)])
    if bl > 0:
        E.put(C.storm, (TX, 11.0, 10.0 + 2 * bl), 6.0 * ease_out(min(1, bl * 3)), (0, 0, t * 5))
        snowfall(C, t, (TX, 10.0), w=26, top=14, bottom=0.3, n=150, speed=9.0, size=1.6)
        for k in range(6): E.put(C.drifts[k], (TX - 9 + k * 3.6, 8.6, PY), (2.2 * bl, 2.2 * bl, 2.6 * bl), (0, 0, k * 30))
    fill(C, (TX, 4, 8), 2000)


def dad(C, t, T):
    """Dad said: five minutes away. He's a snowman now.  -- Dad on the lawn with his phone; the snow piles up to his chin."""
    E.mood("summer"); E.use("suburb", "dad", *C.always)
    x, y = 136.0, -13.2
    k = ease(ramp(t, T * 0.35, T * 0.95))
    c = E.cam_path(t, T, [(0.0, (x + 2.0, -2.0, 3.6), (x, y, 4.6), 46), (1.0, (x + 1.0, -6.0, 4.6), (x, y, 4.0), 40)])
    d = C.dad; d.at(x, y, 0.0, yaw=yaw_to(c[0] - x, c[1] - y)); d.face("happy" if k < 0.3 else ("shock" if k < 0.8 else "c_tired"), t)
    d.pose(aR=(150, -10), aL=(4, 6), head=(0, -20, 0))
    centre = cloud_over(C, 2, d, t, 1.6, z0=0.0)
    snowfall(C, t, centre, w=3.0, top=centre[2], bottom=0.4, n=70, speed=4.0, start=20)
    E.put(C.drifts[0], (x, y, 0.0), (2.2, 2.2, 3.8 * k), (0, 0, 0)); E.put(C.drifts[1], (x, y - 0.2, 3.6 * k), (1.5 * k, 1.5 * k, 1.4 * k), (0, 0, 20))
    fill(C, (x + 2, -4, 6))


def me(C, t, T):
    """Me? I never lie. Always sunny.  -- Rio strolls in sunshine, shades on, not a flake near him; a sweeping orbit."""
    E.mood("summer", 1.1); E.use("suburb", "rio", *C.always)
    x = 160.0 + 1.5 * t; y = 7.4
    c = E.orbit(t, T, (x, y, 4.6), 8.5, 3.0, 50, -20, fov=50, look_z=4.6)
    r = C.rio; r.at(x, y, PY, yaw=90); r.walk(t * 8, amp=26, arm=24, head=(0, -30, 0)); r.face("smug", t)
    fill(C, (x, y - 5, 7), 1800, (255, 240, 200))


def crush(C, t, T):
    """Then my crush asked: do you like me?  -- at the ice cream truck Luna turns to him with a cone; slow push in."""
    E.mood("summer"); E.use("suburb", "rio", "luna", *C.always)
    x0, y0 = 200.0, -7.2
    E.put(C.truck, (x0 + 9.0, -2.6, 0.05), 1.0, (0, 0, 0))
    c = E.cam_path(t, T, [(0.0, (x0 - 2.0, y0 + 11.0, 3.8), (x0 + 3.0, y0, 4.6), 52), (1.0, (x0 - 0.5, y0 + 8.5, 4.4), (x0 + 1.0, y0, 4.8), 46)])
    l = C.luna; l.at(x0 + 2.3, y0, PY, yaw=yaw_to(-1, 1) + 15); l.face("happy" if t < T * 0.5 else "blink", t); l.pose(aR=(70, 6), aL=(4, 6), head=(-6, 0, 10))
    r = C.rio; r.at(x0 - 0.3, y0 - 0.2, PY, yaw=yaw_to(1, 1) - 10); r.face("happy" if t < T * 0.6 else "scared", t); r.pose(aL=(4, 6), aR=(4, 6))
    E.put(C.icecream, (x0 + 2.0, y0 + 1.4, 3.3), 1.0, (180, 0, 0)); E.put(C.scoop, (x0 + 2.0, y0 + 1.4, 3.9), 1.0)
    fill(C, (x0, y0 + 6, 6), 1600)


def no(C, t, T):
    """I said: No.  -- close on Rio being cool; the camera tilts up to a monster storm cloud swallowing the sky."""
    E.mood("summer" if t < 0.3 else "summer_storm"); E.use("suburb", "rio", *C.always)
    x0, y0 = 200.0, -7.4
    k = ease(ramp(t, 0.25, T))
    c = E.cam_path(t, T, [(0.0, (x0 - 0.2, y0 + 4.6, 4.6), (x0 - 0.3, y0, 4.6), 40), (1.0, (x0 + 0.8, y0 + 6.0, 2.0), (x0, y0 - 4, 26.0), 66)])
    r = C.rio; r.at(x0 - 0.3, y0 - 0.2, PY, yaw=yaw_to(c[0] - x0, c[1] - y0)); r.face("smug" if t < 0.4 else "shock", t); r.pose(aL=(4, 6), aR=(30, 30), head=(-10 * k, 0, 0))
    E.put(C.storm, (x0, y0 - 14, 34), 2.0 + 16.0 * k, (0, 0, t * 8))
    snowfall(C, t, (x0, y0), w=14, top=14, bottom=0.3, n=int(30 + 100 * k), speed=6.0)


def buried(C, t, T):
    """The whole town vanished under snow.  -- drone pulls up and back: one white sheet, only roofs and palm tops poke out."""
    E.mood("summer_storm"); E.use("suburb", *C.always)
    k = ease_out(ramp(t, 0, T * 0.6))
    E.put(C.sheet, (120.0, 0.0, lerp(3.0, 8.4, k)), 1.0, (0, 0, 0))
    c = E.cam_path(t, T, [(0.0, (150.0, -2.0, 14.0), (170.0, 4.0, 4.0), 56), (1.0, (130.0, -8.0, 70.0), (170.0, 6.0, 0.0), 58)])
    snowfall(C, t, (c[0] + 6, c[1] + 6), w=30, top=c[2] + 6, bottom=c[2] - 25, n=150, speed=7.0, size=1.6)


def dig(C, t, T):
    """She dug me out.  -- snow everywhere; Luna's shovel flicks snow; Rio's head pops out."""
    E.mood("summer_storm", 1.1); E.use("suburb", "rio", "luna", *C.always)
    x0, y0 = 200.0, -7.4; up = ease_out(ramp(t, 0.25, 0.6))
    E.put(C.sheet, (120.0, 0.0, 5.2), 1.0, (0, 0, 0))
    r = C.rio; r.at(x0 - 0.3, y0, 5.2 - 4.4 + 2.4 * up, yaw=0); r.face("asleep" if up < 0.5 else "shock", t); r.pose(head=(10 * (1 - up), 0, 0))
    l = C.luna; l.at(x0 + 2.4, y0 + 0.6, 5.2 - 0.2, yaw=-60); l.face("stern", t)
    dg = math.sin(t * 12); l.pose(lean=(20 + 10 * dg, 0, 0), aL=(70 + 20 * dg, 10), aR=(70 + 20 * dg, -10))
    E.put(C.shovel, (x0 + 1.2, y0 + 0.2, 5.4 + 0.4 * dg), 1.0, (40 + 20 * dg, 0, 60))
    c = E.cam_path(t, T, [(0.0, (x0 + 1.0, y0 + 9.5, 9.0), (x0 + 1.0, y0, 6.4), 46), (1.0, (x0 + 0.8, y0 + 8.0, 8.4), (x0 + 0.8, y0, 6.6), 44)])
    rnd = random.Random(4)
    for j in range(30):
        u = ((t * 2.2) + j / 30) % 1.0
        E.put(C.flakes[j], (x0 + 0.6 + rnd.uniform(-1, 1) * u * 3, y0 + rnd.uniform(-1, 1), 5.4 + 3.2 * u - 3.6 * u * u), 2.0, (0, 0, 0))
    fill(C, (x0, y0 + 5, 9), 1800)


def knew(C, t, T):
    """She smiled. She already knew.  -- the two in the snow, she smiles, he blushes; hearts; a slow orbit."""
    E.mood("summer_storm", 1.15); E.use("suburb", "rio", "luna", *C.always)
    x0, y0 = 200.0, -7.4; z = 5.2
    E.put(C.sheet, (120.0, 0.0, z), 1.0, (0, 0, 0))
    c = E.orbit(t, T, (x0 + 1.0, y0, z + 4.0), 8.0, z + 3.0, -30, 30, fov=46, look_z=z + 3.6)
    r = C.rio; r.at(x0 - 0.3, y0, z - 1.6, yaw=yaw_to(c[0] - x0, c[1] - y0) + 30); r.face("shock" if t < 0.6 else "wired", t); r.pose()
    l = C.luna; l.at(x0 + 2.2, y0 + 0.2, z - 0.2, yaw=yaw_to(c[0] - x0 - 2, c[1] - y0) - 30); l.face("happy" if t < 0.6 else "mom", t); l.pose(aR=(20, 20), aL=(4, 6), head=(0, 0, 10))
    for j, h in enumerate(C.hearts):
        u = (t * 1.1 + j / 6) % 1.0; E.put(h, (x0 + 1 + math.sin(j * 2.3) * 1.6, y0, z + 4.4 + 4 * u), min(1, u * 6, (1 - u) * 5) * 0.8, (0, 0, 0))
    snowfall(C, t, (x0 + 1, y0), w=12, top=z + 12, bottom=z, n=50, speed=1.4, start=40)
    fill(C, (x0 + 1, y0 + 5, z + 6), 1600)


def loop(C, t, T):
    """That's why it's snowing in July.  -- crane up and away over the snowy summer street, back to where we started."""
    E.mood("summer", 1.0); E.use("suburb", "rio", "luna", *C.always)
    x0, y0 = 200.0, -7.4; z = 5.2 * (1 - ease(ramp(t, 0, T * 0.5)))
    E.put(C.sheet, (120.0, 0.0, z), 1.0, (0, 0, 0))
    r = C.rio; r.at(x0 - 0.3, y0, max(PY, z - 1.6), yaw=60); r.face("wired", t); l = C.luna; l.at(x0 + 1.4, y0, max(PY, z - 0.2), yaw=-60); l.face("mom", t)
    r.pose(aR=(30, 40)); l.pose(aL=(30, 40))
    c = E.cam_path(t, T, [(0.0, (x0 + 1.0, y0 + 9.0, 6.0), (x0 + 1.0, y0, 5.0), 48), (1.0, (x0 - 12.0, -1.0, 24.0), (x0 - 40.0, 2.0, 18.0), 64)])
    snowfall(C, t, (c[0] - 6, c[1]), w=22, top=c[2] + 10, bottom=0.3, n=150, speed=3.0, size=1.3)


SHOTS = {"hook": hook, "rule": rule, "small": small, "mayor": mayor, "dad": dad, "me": me, "crush": crush, "no": no,
         "buried": buried, "dig": dig, "knew": knew, "loop": loop}
