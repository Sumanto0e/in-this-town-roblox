"""Key art for the Roblox game "Rio Nights" (game icon 1:1 and thumbnail 16:9), made with the In This Town engine.
A jungle cliff at night looks down on the city: the avenue of lit towers from rt_city.py, a curved bay with an
orange line of beach lamps, little houses with lights on a hillside, dark mountains and a full moon.
No real landmarks.

    python stories/rio_nights_art.py [--scale 100] [--samples 16] [--only icon,banner]
writes build/art/<view>.png (raw render). The title is added by stories/rio_nights_title.py."""
import sys, os, math, random
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); os.chdir(HERE)
import bpy
import rt_engine as E
import rt_city as CT
from rt_engine import M, Static, part
from rt_cast import person, hoodie, headphones, backpack, glasses

argv = sys.argv[1:]
def opt(n, d): return argv[argv.index(n) + 1] if n in argv else d
SCALE = int(opt("--scale", 100)); SAMPLES = int(opt("--samples", 16)); ONLY = opt("--only", "icon,banner").split(",")
OUT = os.path.join(HERE, "build", "art"); os.makedirs(OUT, exist_ok=True)

E.MOODS["rio_night"] = ((86, 54, 128), (8, 8, 30), 1.0, (120, 110, 190), 0.30, 0.9, (170, 180, 255), (32, 210), 0.20, (150, 130, 230))

ROCK_TOP = 150.0         # the cliff ledge the avatars sit on (a rocky headland at the end of the beach)
LEDGE = (-300.0, -175.0)
LOOK = (260.0, 10.0, 26.0)  # where the city view is centred


def yaw_to(dx, dy): return math.degrees(math.atan2(dx, -dy))


def bay_y(x):
    """The shoreline: a long curve that swings out to sea at both ends, like a beach bay."""
    return -66.0 - 0.00042 * (x - 220.0) ** 2


def build():
    scn = E.new_scene(1920, 1080, 30, SAMPLES)
    city = CT.City(seed=7, no_trees=(-200, 700))
    c = E.coll("rio"); st = Static(c); rnd = random.Random(11)

    # ---- the sea and the curved beach with its orange lamps
    sea = M("rio_sea", (14, 22, 52), rough=0.06, spec=1.0)
    st.box(sea, (3000, 1400, 0.4), (400, -760, 0.1), bevel=0)
    sand = M("rio_sand", (150, 132, 116), rough=0.9, tex="noise", ts=0.5)
    prom = M("rio_prom", (120, 116, 124), rough=0.8, tex="tiles", ts=0.8)
    lamp = M("rio_beachlamp", (255, 190, 120), emit=(255, 150, 60), emit_k=14.0)
    xs = list(range(-160, 640, 10))
    for x in xs:
        y0 = bay_y(x); y1 = bay_y(x + 10); ang = math.degrees(math.atan2(y1 - y0, 10))
        st.box(sand, (11.5, 14, 0.6), (x + 5, (y0 + y1) / 2 - 6, 0.3), rot=(0, 0, ang), bevel=0)
        st.box(prom, (11.5, 6, 0.7), (x + 5, (y0 + y1) / 2 + 3, 0.35), rot=(0, 0, ang), bevel=0)
        # fill between the city blocks and the promenade
        st.box(M("rio_fill", (60, 56, 66), rough=0.8, tex="asphalt"), (11.5, abs(y0) - 50, 0.5), (x + 5, (y0 - 50) / 2 + 3, 0.25), rot=(0, 0, ang), bevel=0)
    for x in range(-150, 630, 14):
        y = bay_y(x) + 0.5
        st.cyl(M("c_pole", (40, 42, 50)), 0.25, 8, (x, y, 4.0), n=8)
        st.ball(lamp, 0.9, (x, y, 8.4))
    # a faint glow strip on the water under the lamps (reflections)
    refl = M("rio_refl", (40, 30, 30), emit=(255, 140, 70), emit_k=0.5)
    for x in range(-150, 630, 14):
        st.box(refl, (1.2, 26, 0.05), (x, bay_y(x) - 22, 0.32), bevel=0)

    # ---- a hillside across the avenue with little houses and their lights
    hill = M("rio_hill", (28, 40, 34), rough=0.95, tex="grass", ts=0.2)
    hc = (330.0, 190.0, -30.0); hr = (260.0, 120.0, 105.0)
    st.blob(hill, 1.0, hc, hr, sub=3)
    walls = [M(f"rio_house{i}", col, rough=0.8, tex="noise") for i, col in enumerate(((190, 160, 130), (150, 110, 96), (120, 130, 150), (200, 186, 160)))]
    win = M("rio_housewin", (255, 210, 140), emit=(255, 180, 90), emit_k=6.0)
    for k in range(380):
        x = rnd.uniform(110, 560); y = rnd.uniform(80, 260)
        q = ((x - hc[0]) / hr[0]) ** 2 + ((y - hc[1]) / hr[1]) ** 2
        if q > 0.9 or y < 76: continue
        z = hc[2] + hr[2] * math.sqrt(1 - q)
        if z < 4: continue
        w = rnd.uniform(3, 6); d = rnd.uniform(3, 5); h = rnd.uniform(2.5, 5)
        st.box(walls[k % 4], (w, d, h), (x, y, z + h / 2 - 0.6), rot=(0, 0, rnd.uniform(-20, 20)), bevel=0.1)
        if rnd.random() < 0.7:
            st.box(win, (0.9, 0.2, 0.9), (x + rnd.uniform(-1, 1), y - d / 2 - 0.05, z + h * 0.55), bevel=0)

    # ---- far mountains (dark, layered) and a second ridge on the right
    mtn = [M("rio_mtn0", (36, 30, 62), rough=0.95), M("rio_mtn1", (24, 22, 46), rough=0.95)]
    for k in range(9):
        y = -520 + k * 120; hgt = 120 + (k * 53) % 140
        st.blob(mtn[k % 2], 1.0, (1060 + (k % 3) * 40, y, -20), (120, 90, hgt), sub=2)
    st.blob(mtn[1], 1.0, (720, 360, -20), (170, 110, 150), sub=2)

    # ---- the jungle headland we stand on: a rock rising out of the sea at the end of the beach
    rock = M("rio_rock", (70, 66, 74), rough=0.9, tex="noise", ts=0.6)
    rock2 = M("rio_rock2", (52, 48, 58), rough=0.9, tex="noise", ts=0.8)
    jungle = M("rio_jungle", (22, 40, 30), rough=0.95, tex="grass", ts=0.3)
    lx, ly = LEDGE
    st.blob(jungle, 1.0, (lx - 40, ly - 20, -30), (120, 110, ROCK_TOP + 24), sub=3)
    st.blob(rock2, 1.0, (lx + 30, ly + 10, -20), (70, 60, ROCK_TOP - 20), sub=3)
    st.box(rock, (24, 30, 12), (lx, ly, ROCK_TOP - 6), rot=(0, 0, yaw_to(LOOK[0] - lx, LOOK[1] - ly) - 90), bevel=1.0)
    st.box(rock2, (20, 22, 18), (lx - 6, ly - 14, ROCK_TOP - 10), rot=(0, 0, -10), bevel=1.0)
    st.box(rock2, (18, 20, 18), (lx - 8, ly + 14, ROCK_TOP - 11), rot=(0, 0, 14), bevel=1.0)
    leaves = [M(f"rio_leaf{i}", col, rough=0.85, tex="noise", ts=2.5, amt=0.35) for i, col in enumerate(((28, 70, 46), (40, 86, 50), (22, 56, 44)))]
    trunk = M("rio_trunk", (70, 52, 42), rough=0.9, tex="noise")
    # trees that frame the view at the left and right (relative to the view direction)
    a = math.atan2(LOOK[1] - ly, LOOK[0] - lx); fx, fy = math.cos(a), math.sin(a); sx, sy = -fy, fx
    for (back, side, s) in ((4, -13, 0.8), (6, 14, 0.85), (10, -18, 0.9), (12, 19, 0.9), (-6, -24, 1.1), (-4, 26, 1.1)):
        x = lx - fx * back + sx * side; y = ly - fy * back + sy * side
        st.box(trunk, (1.2 * s, 1.2 * s, 26 * s), (x, y, ROCK_TOP - 4 + 13 * s), bevel=0.2)
        for j in range(4):
            q = j * 1.7
            st.blob(leaves[(j + int(side)) % 3], 5.5 * s, (x + math.cos(q) * 3 * s, y + math.sin(q) * 3 * s, ROCK_TOP + 22 * s + j * 2.0 * s), (1.2, 1.2, 0.7), sub=1)
    for (back, side) in ((2, -11), (3, 11), (-2, -14), (-1, 15), (6, -8), (7, 9)):
        st.blob(leaves[1], 3.0, (lx - fx * back + sx * side, ly - fy * back + sy * side, ROCK_TOP + 1.5), (1.4, 1.2, 0.8), sub=1)
    st.done("rio")

    # ---- the moon
    moon = M("rio_moon", (250, 244, 228), emit=(255, 246, 220), emit_k=6.0)
    part("rio_moon", moon, c, cyl=(34.0, 1.0), loc=(1150, 60, 230), rot=(0, 90, 0)).visible_shadow = False
    halo = M("rio_halo", (120, 110, 170), emit=(150, 140, 220), emit_k=0.35)
    part("rio_halo", halo, c, cyl=(80.0, 0.5), loc=(1180, 60, 230), rot=(0, 90, 0)).visible_shadow = False

    # ---- the avatars sitting on the ledge, looking at the city
    cast = []
    looks = [((34, 34, 44), (46, 52, 80), (238, 196, 168), "curtain", (40, 170, 160), "hood"),
             ((214, 92, 120), (36, 36, 46), (180, 124, 92), "pony", (30, 24, 28), None),
             ((236, 186, 70), (50, 70, 110), (120, 80, 58), "afro", (40, 28, 24), "pack"),
             ((60, 96, 150), (30, 30, 36), (226, 182, 150), "beanie", (200, 64, 54), "glasses")]
    for i, (sh, pa, sk, hs, hcol, ex) in enumerate(looks):
        p = person(f"av{i}", sh, pa, sk, hs, hcol, scale=0.95, h2=(240, 230, 220))
        if ex == "hood": hoodie(p, string=(160, 240, 220)); headphones(p)
        if ex == "pack": backpack(p, (60, 110, 160))
        if ex == "glasses": glasses(p)
        cast.append(p)
    L = E.coll("lights")
    rim = E.point_light("rim", L, (LEDGE[0] + 30, LEDGE[1] + 10, ROCK_TOP + 8), (255, 170, 120), 14000, radius=8.0, shadow=False)
    key = E.point_light("key", L, (LEDGE[0] - 18, LEDGE[1] - 8, ROCK_TOP + 14), (170, 170, 255), 5000, radius=6.0, shadow=False)
    city.night(1.1)
    # the sunset leftovers of the city set: the sun disc, its halo and the purple haze blocks
    for ob in bpy.data.objects:
        if ob.name in ("c_sun", "c_halo") or ob.name.startswith("city_c_haze"): ob.hide_render = True
    return scn, city, cast


def ledge_spot(fwd, side):
    lx, ly = LEDGE; a = math.atan2(LOOK[1] - ly, LOOK[0] - lx)
    return lx + math.cos(a) * fwd - math.sin(a) * side, ly + math.sin(a) * fwd + math.cos(a) * side


def view_cam(back, side, up):
    x, y = ledge_spot(-back, side); return (x, y, ROCK_TOP + up)


def sit(p, x, y, yaw=90, head=(-6, 0, 0), arm=(30, 14)):
    s = p.scale
    p.at(x, y, ROCK_TOP - 2.0 * s + 0.1, yaw=yaw)
    p.face("wired"); p.pose(lean=(-6, 0, 0), head=head, aL=arm, aR=arm, lL=88, lR=88)


def render(scn, name, w, h, cam_pos, target, fov):
    scn.render.resolution_x, scn.render.resolution_y = w, h; scn.render.resolution_percentage = SCALE
    scn.render.image_settings.file_format = "PNG"
    E.cam(cam_pos, target, fov)
    scn.render.filepath = os.path.join(OUT, name + ".png"); bpy.ops.render.render(write_still=True)
    print("[art] wrote", scn.render.filepath, flush=True)


scn, city, cast = build()
for cc in E.G.colls.values(): cc.hide_render = False
E.mood("rio_night")
# warm up the shaders (the first EEVEE render after start comes out blank)
scn.render.resolution_percentage = 10; E.cam((-320, -190, 160), (260, 10, 26), 40)
scn.render.filepath = os.path.join(OUT, "_warm.png"); bpy.ops.render.render(write_still=True); bpy.ops.render.render(write_still=True)

FACE = yaw_to(LOOK[0] - LEDGE[0], LOOK[1] - LEDGE[1])
if "banner" in ONLY:
    E.use("city", "rio", "lights", "av0", "av1", "av2", "av3")
    for k, (side, dyaw, hd) in enumerate(((-6.5, 6, (-8, -6, 0)), (-2.5, 0, (-6, 10, 4)), (1.5, -6, (-4, -8, 0)), (5.5, -10, (-8, 4, -3)))):
        x, y = ledge_spot(7, side); sit(cast[k], x, y, yaw=FACE + dyaw, head=hd)
    render(scn, "banner", 1920, 1080, view_cam(15, -1, 11.5), (LOOK[0], LOOK[1] - 20, LOOK[2] + 6), 38)

if "icon" in ONLY:
    E.use("city", "rio", "lights", "av0")
    x, y = ledge_spot(7, -1.0); sit(cast[0], x, y, yaw=FACE - 2, head=(-8, 0, 0), arm=(24, 18))
    render(scn, "icon", 1024, 1024, view_cam(5.5, -3.2, 5.2), (LOOK[0] + 40, LOOK[1] + 60, LOOK[2] + 40), 52)
