"""The scene file for "Stop the Wedding (versi Bahasa Indonesia)": the owner's own sung cover + guitar.
Shot plan follows the reference meme short (scream close-up on the AAAA, twirl, pier, chorus close-ups, the run,
the groom carrying the bride off), but the look is our own:
  NEW LOOK: a lakeside wedding at LILAC DUSK. Low peach sun disc over a calm lilac lake, a long wooden pier with warm
  lanterns on posts, a lawn with a white flower arch (pink + white blooms), rows of white chairs, string lights,
  a LAVENDER field and a TULIP field (pink / red / white), pink blossom trees, floating firefly sparkles,
  a wooden WELCOME REX & MIRA sign.
  Hero: Lulu, the runaway bride: lilac bob, pink flower crown, a long see-through veil that flows when she moves,
  white gown with a lilac sash and a flared skirt (shins and shoes show, so the run reads clearly).
  Rex (navy suit, buzz cut, pink boutonniere), Mira (ivory gown, black ponytail, gold tiara), a guest crowd.
Mouth sync: build/mouth.json (voice loudness per 1/30 s) swaps rest / sing / shout faces live.
Voice: stories/stop_the_wedding_voice.py. Textures: stories/stop_the_wedding_tex.py."""
import math, json, os, random
import bpy
import rt_engine as E
from rt_engine import M, Mesher, Static, lerp, lerp3, ease, ease_out, ease_in, ramp, pop, wig
from rt_cast import person, suit

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
#                 horizon            zenith          sky  | ambient            k   | sun k, colour,      (el, az)  | fill k, colour
E.MOODS["lilac_dusk"] = ((255, 176, 150), (118, 104, 196), 1.0, (226, 196, 236), 0.55, 3.4, (255, 176, 120), (9, 180), 0.34, (196, 170, 240))
E.MOODS["lilac_close"] = ((255, 176, 150), (118, 104, 196), 1.0, (240, 214, 236), 0.62, 3.0, (255, 186, 140), (16, 200), 0.45, (210, 186, 240))

REST, SING, SHOUT, AAAA = "c_tired", "c_yawn", "c_asleep", "dad_asleep"
HEADZ = 4.67          # head centre of a standing default-size Char
DECK = 0.9            # pier deck top

_S = {s["id"]: s["t0"] for s in json.load(open(os.path.join(HERE, "build", "shots.json")))}
_MO = json.load(open(os.path.join(HERE, "build", "mouth.json")))["open"]


def loud(ta):
    i = int(ta * 30); return _MO[i] if 0 <= i < len(_MO) else 0.0


def sing_face(ta, chorus=False):
    v = loud(ta)
    if v < 0.32: return REST
    if chorus or v > 0.8: return SHOUT
    return SING


class Ctx: pass


def yaw_to(dx, dy): return math.degrees(math.atan2(dx, -dy))


# ------------------------------------------------------------------ set
def world(coll):
    st = Static(coll); rnd = random.Random(11)
    grass = M("w_grass", (120, 158, 96), rough=0.9, tex="grass", ts=0.6)
    st.box(grass, (900, 560, 1.0), (0, -254, -0.5), bevel=0)                      # lawn, ends at y = 26
    st.box(M("w_bank", (150, 120, 96), rough=0.9, tex="noise"), (900, 3, 1.4), (0, 25.5, -0.6), bevel=0.3)
    st.box(M("w_lake", (124, 104, 168), rough=0.05, spec=1.0), (3000, 1600, 0.4), (0, 820, -0.8), bevel=0)
    # far shore hills, misty lilac
    hills = [M("w_hill0", (170, 136, 190), rough=0.95), M("w_hill1", (150, 124, 182), rough=0.95), M("w_hill2", (190, 150, 196), rough=0.95)]
    for k in range(14):
        x = -700 + k * 110 + rnd.uniform(-30, 30); st.blob(hills[k % 3], 1.0, (x, 700 + (k % 3) * 60, -10), (130, 70, 25 + (k * 37) % 40), sub=2)
    # pier
    plank = M("w_plank", (176, 128, 92), rough=0.8, tex="planks", ts=0.6); post = M("w_post", (120, 84, 60), rough=0.85, tex="noise")
    rail = M("w_rail", (204, 164, 124), rough=0.7, tex="noise")
    st.box(plank, (7.0, 112, 0.5), (0, 72, DECK - 0.25), bevel=0.05)
    for y in range(18, 128, 6):
        for sx in (-1, 1):
            st.box(post, (0.5, 0.5, 3.6), (sx * 3.2, y, DECK - 1.6), bevel=0.06)
            st.box(post, (0.34, 0.34, 1.9), (sx * 3.2, y, DECK + 0.95), bevel=0.05)
    for sx in (-1, 1):
        st.box(rail, (0.3, 110, 0.26), (sx * 3.2, 72, DECK + 1.9), bevel=0.06)
        st.box(rail, (0.2, 110, 0.18), (sx * 3.2, 72, DECK + 1.1), bevel=0.04)
    lamp = M("w_lantern", (255, 214, 150), emit=(255, 176, 96), emit_k=5.0); cap = M("w_cap", (60, 44, 40), rough=0.5)
    for y in range(22, 128, 12):
        for sx in (-1, 1):
            st.box(post, (0.22, 0.22, 2.4), (sx * 3.2, y, DECK + 3.1), bevel=0.03)
            st.box(lamp, (0.6, 0.6, 0.8), (sx * 3.2, y, DECK + 4.6), bevel=0.12); st.box(cap, (0.8, 0.8, 0.16), (sx * 3.2, y, DECK + 5.08), bevel=0.04)
    # lawn path to the pier
    st.box(M("w_path", (226, 208, 184), rough=0.85, tex="tiles", ts=0.6), (6, 70, 0.08), (0, -14, 0.04), bevel=0)
    # blossom + green trees, kept off the camera lines (x = -8..8 and the two fields)
    trunk = M("w_trunk", (110, 80, 70), rough=0.85, tex="noise")
    leaves = [M("w_bl0", (255, 176, 206), rough=0.8, tex="noise", ts=2.0, amt=0.25), M("w_bl1", (246, 150, 190), rough=0.8, tex="noise", ts=2.0, amt=0.25),
              M("w_gr0", (96, 140, 90), rough=0.85, tex="noise", ts=2.0, amt=0.3)]
    spots = [(-20, 14), (-34, 8), (22, 16), (36, 20), (96, 18), (110, -6), (-90, 10), (-100, -30), (-26, -96), (24, -100), (60, -96), (-60, -92),
             (14, -30), (-16, -24), (120, -50), (-110, -60)]
    for i, (x, y) in enumerate(spots):
        s = 0.9 + 0.3 * (i % 3)
        st.box(trunk, (0.7, 0.7, 5.0 * s), (x, y, 2.5 * s), bevel=0.12)
        st.blob(leaves[i % 3], 3.0 * s, (x, y, 6.4 * s), (1.1, 1.1, 0.85), sub=2)
        st.blob(leaves[(i + 1) % 3], 2.0 * s, (x + 1.4 * s, y - 0.8, 7.6 * s), sub=1)
    st.done("world")


def fields(coll):
    """Lavender rows (x -70..-34) and a tulip field (x 34..84), both y -60..12."""
    st = Static(coll); rnd = random.Random(5)
    stem = M("f_stem", (70, 130, 70), rough=0.8)
    lav = [M("f_lav0", (150, 110, 220), rough=0.7, tex="noise", ts=4.0), M("f_lav1", (176, 140, 236), rough=0.7, tex="noise", ts=4.0)]
    bush = M("f_bush", (96, 130, 100), rough=0.9, tex="noise", ts=3.0)
    for row in range(10):
        x = -68 + row * 3.8
        for k in range(20):
            y = -60 + k * 3.6 + rnd.uniform(-0.5, 0.5)
            st.blob(bush, 1.0, (x, y, 0.5), (1.3, 1.3, 0.8), sub=1)
            for j in range(5):
                a = j * 1.26 + rnd.uniform(0, 0.5); st.box(lav[(j + k) % 2], (0.3, 0.3, 1.1), (x + math.cos(a) * 0.8, y + math.sin(a) * 0.8, 1.6 + rnd.uniform(-0.2, 0.3)),
                                                           rot=(rnd.uniform(-12, 12), rnd.uniform(-12, 12), 0), bevel=0.1)
    tul = [M("f_tul0", (255, 110, 160), rough=0.45, tex="noise", ts=3.0), M("f_tul1", (236, 60, 80), rough=0.45, tex="noise", ts=3.0),
           M("f_tul2", (255, 244, 240), rough=0.45, tex="noise", ts=3.0), M("f_tul3", (255, 170, 200), rough=0.45, tex="noise", ts=3.0)]
    leaf = M("f_leaf", (84, 150, 80), rough=0.8, tex="noise", ts=3.0)
    for row in range(17):
        x = 34 + row * 3.0
        for k in range(28):
            y = -62 + k * 2.6 + rnd.uniform(-0.4, 0.4); xx = x + rnd.uniform(-0.4, 0.4); h = rnd.uniform(1.4, 2.1)
            st.box(stem, (0.14, 0.14, h), (xx, y, h / 2), bevel=0.02)
            st.box(leaf, (0.5, 0.12, 1.0), (xx + 0.2, y, 0.6), rot=(0, 24, rnd.uniform(0, 180)), bevel=0.04)
            st.blob(tul[(row * 3 + k) % 4 if rnd.random() < 0.8 else rnd.randrange(4)], 0.42, (xx, y, h + 0.3), (1.0, 1.0, 1.35), sub=1)
    st.done("fields")


def wedding(coll):
    """Flower arch at (0, -40) facing -y, chairs from y -50 to -68, string lights, the welcome sign."""
    st = Static(coll)
    white = M("wd_white", (246, 244, 240), rough=0.5, tex="noise", ts=2.0)
    bl = [M("wd_pink", (255, 150, 190), rough=0.6, tex="noise", ts=3.0), M("wd_ivory", (255, 246, 236), rough=0.6, tex="noise", ts=3.0),
          M("wd_lilac", (200, 160, 236), rough=0.6, tex="noise", ts=3.0)]
    green = M("wd_green", (90, 140, 90), rough=0.85, tex="noise", ts=3.0)
    for sx in (-1, 1): st.box(white, (0.6, 0.6, 7.6), (sx * 4.0, -40, 3.8), bevel=0.1)
    for k in range(13):
        a = math.pi * k / 12; x = -4.0 * math.cos(a); z = 7.6 + 2.4 * math.sin(a)
        st.box(white, (1.0, 0.6, 0.6), (x, -40, z), rot=(0, -math.degrees(a) + 90, 0), bevel=0.1)
    rnd = random.Random(3)
    for k in range(64):
        u = k / 63
        if u < 0.3: x, z = -4.0, 1.0 + u / 0.3 * 6.6
        elif u > 0.7: x, z = 4.0, 1.0 + (1 - u) / 0.3 * 6.6
        else: a = math.pi * (u - 0.3) / 0.4; x = -4.0 * math.cos(a); z = 7.6 + 2.4 * math.sin(a)
        st.blob(green, 0.5, (x + rnd.uniform(-0.3, 0.3), -40.4, z + rnd.uniform(-0.3, 0.3)), sub=1)
        st.blob(bl[k % 3], 0.42, (x + rnd.uniform(-0.45, 0.45), -40.8, z + rnd.uniform(-0.45, 0.45)), sub=1)
    st.box(M("wd_aisle", (255, 236, 244), rough=0.9, tex="fabric", ts=0.4), (3.2, 30, 0.06), (0, -57, 0.05), bevel=0)
    for row in range(5):
        y = -50 - row * 4.2
        for sx in (-1, 1):
            for k in range(3):
                x = sx * (3.4 + k * 2.4)
                st.box(white, (1.6, 1.6, 0.3), (x, y, 1.4), bevel=0.06)
                st.box(white, (1.6, 0.26, 2.2), (x, y + 0.75, 2.6), bevel=0.06)
                for lx in (-0.65, 0.65):
                    for ly in (-0.65, 0.65): st.box(white, (0.2, 0.2, 1.3), (x + lx, y + ly, 0.65), bevel=0.03)
            st.blob(bl[row % 3], 0.5, (sx * 2.0, y + 0.5, 3.0), sub=1)
            st.box(white, (0.2, 0.2, 3.0), (sx * 2.0, y + 0.5, 1.5), bevel=0.03)
    # string lights over the aisle, poles on both sides
    bulb = M("wd_bulb", (255, 230, 170), emit=(255, 200, 120), emit_k=6.0); pole = M("wd_pole", (90, 70, 60), rough=0.8)
    for sx in (-1, 1):
        for y in (-44, -58, -72): st.box(pole, (0.3, 0.3, 11), (sx * 12, y, 5.5), bevel=0.04)
    for y in (-44, -58, -72):
        for k in range(17):
            u = k / 16; x = -12 + 24 * u; z = 10.6 - 2.2 * math.sin(math.pi * u); st.ball(bulb, 0.11, (x, y, z))
    st.done("wedding")


def sparkles(coll, n=70):
    """Firefly sparkles; one object each so they can drift."""
    rnd = random.Random(9); m = M("spk", (255, 240, 200), emit=(255, 226, 160), emit_k=7.0); out = []
    for i in range(n):
        ob = Mesher().ball(0.05, (0, 0, 0)).make(f"spk{i}", m, coll, True)
        ob.visible_shadow = False; out.append((ob, rnd.uniform(0, 6.28), rnd.uniform(0.6, 1.4)))
    return out


def place_sparkles(C, centre, t, spread=(18, 18, 7)):
    rnd = random.Random(4)
    for ob, ph, sp in C.spk:
        x = centre[0] + rnd.uniform(-spread[0], spread[0]); y = centre[1] + rnd.uniform(-spread[1], spread[1]); z = centre[2] + rnd.uniform(0.5, spread[2])
        p = (x + wig(t, 0.17 * sp, 0.8, ph), y + wig(t, 0.13 * sp, 0.8, ph + 1), z + wig(t, 0.21 * sp, 0.6, ph + 2))
        cp = E.G.cam.location; ob.location = p if (cp - __import__("mathutils").Vector(p)).length > 6.0 else (0, 0, -500)


def sun(coll):
    m = M("sun_disc", (255, 214, 170), emit=(255, 196, 140), emit_k=7.0); h = M("sun_halo", (255, 170, 150), emit=(255, 160, 140), emit_k=1.4)
    d = Mesher().cyl(70, 1, (0, 0, 0), (90, 0, 0), n=48).make("sun_disc", m, coll, True, loc=(30, 1500, 160))
    g = Mesher().cyl(150, 1, (0, 0, 0), (90, 0, 0), n=48).make("sun_halo", h, coll, True, loc=(30, 1510, 160))
    d.visible_shadow = g.visible_shadow = False
    return d, g


# ------------------------------------------------------------------ cast
def veil_mat():
    if "veil" in E.G.mats: return E.G.mats["veil"]
    m = bpy.data.materials.new("veil"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = E.lin((255, 255, 255)); b.inputs["Alpha"].default_value = 0.2; b.inputs["Roughness"].default_value = 0.4
    b.inputs["Emission Color"].default_value = E.lin((255, 240, 240)); b.inputs["Emission Strength"].default_value = 0.15
    try: m.surface_render_method = "BLENDED"
    except Exception: pass
    try: m.blend_method = "BLEND"
    except Exception: pass
    E.G.mats["veil"] = m; return m


def bride(name, gown, sash, skin, style, hair, crown, h2=None, veil=True, tiara=False):
    ch = person(name, gown, gown, skin, style, hair, shoes=(252, 250, 248), sole=(220, 200, 200), h2=h2)
    g = M(f"{name}_gown", gown, rough=0.6, tex="fabric", ts=0.8)
    # flared skirt from the waist to the knee, so the legs show when she runs
    ch.skirt = E.empty(f"{name}_skirtp", ch.c, ch.body, (0, 0, 0.25))
    Mesher().cyl(1.5, 1.5, (0, 0, -0.65), n=28, r2=1.1).make(f"{name}_skirt", g, ch.c, True, ch.skirt)
    Mesher().cyl(1.54, 0.16, (0, 0, -1.36), n=28).make(f"{name}_hem", M(f"{name}_hemm", sash, rough=0.6, tex="fabric"), ch.c, True, ch.skirt)
    ch.extra("sash", sash, (ch.TW + 0.06, ch.TD + 0.06, 0.34), (0, 0, 0.3), bevel=0.04, tex="fabric")
    ch.extra("neck", (255, 255, 255), (ch.TW * 0.5, 0.06, 0.5), (0, -ch.TD / 2 - 0.02, ch.TH - 0.3), bevel=0.03, tex="fabric")
    fl = M(f"{name}_crown", crown, rough=0.5, emit=crown, emit_k=0.2); lf = M("crown_leaf", (110, 170, 100), rough=0.7)
    ms = Mesher(); ml = Mesher()
    for k in range(11):
        a = math.pi * (0.05 + 0.9 * k / 10); x = -math.cos(a) * 0.78; y = -math.sin(a) * 0.12 + 0.05
        ms.blob(0.2 if k % 2 else 0.16, (x, y, ch.HH / 2 + 0.36), sub=1); ml.blob(0.12, (x + 0.12, y + 0.1, ch.HH / 2 + 0.3), sub=0)
    if not tiara:
        ms.make(f"{name}_crownm", fl, ch.c, True, ch.head); ml.make(f"{name}_crownl", lf, ch.c, False, ch.head)
    else:
        gold = M("tiara_gold", (255, 210, 110), rough=0.25, spec=1.0, emit=(255, 200, 120), emit_k=0.4)
        tm = Mesher()
        for k in range(7):
            x = -0.6 + k * 0.2; hgt = 0.34 - abs(k - 3) * 0.07; tm.box((0.12, 0.08, hgt), (x, -0.3, ch.HH / 2 + 0.3 + hgt / 2), bevel=0.02)
        tm.box((1.4, 0.1, 0.1), (0, -0.3, ch.HH / 2 + 0.3), bevel=0.02); tm.make(f"{name}_tiara", gold, ch.c, True, ch.head)
    if veil:
        ch.veil = E.empty(f"{name}_veilp", ch.c, ch.head, (0, 0.25, ch.HH / 2 + 0.25))
        vm = Mesher(); vm.box((1.15, 0.04, 2.7), (0, 0.66, -1.3), bevel=0.02)
        vm.make(f"{name}_veil", veil_mat(), ch.c, True, ch.veil).visible_shadow = False
    else: ch.veil = None
    return ch


def bride_pose(ch, flow=0.0, sway=0.0, skirt=0.0):
    """Veil streams back with `flow` (0..1), skirt swings with `sway` (deg) and flares with `skirt`."""
    if ch.veil is not None: ch.veil.rotation_euler = (E.D(4 + 34 * flow), E.D(wig(flow * 3, 0.7, 6 * flow)), 0)
    ch.skirt.rotation_euler = (E.D(sway * 0.4), E.D(sway), 0); s = 1.0 + skirt; ch.skirt.scale = (s, s, 1.0 - skirt * 0.3)


def guest(name, shirt, pants, skin, style, hair, h2=None):
    return person(name, shirt, pants, skin, style, hair, h2=h2)


def build():
    C = Ctx()
    w = E.coll("world"); world(w); fields(E.coll("fields")); wedding(E.coll("wedding"))
    C.sun, C.halo = sun(E.coll("sky"))
    C.lulu = bride("lulu", (252, 250, 246), (196, 160, 236), (242, 208, 182), "pony", (200, 166, 240), (255, 140, 180), h2=(255, 140, 180))
    C.mira = bride("mira", (250, 240, 222), (238, 210, 150), (210, 160, 120), "bob", (30, 26, 30), (255, 255, 255), veil=False, tiara=True)
    C.rex = person("rex", (36, 46, 86), (30, 36, 66), (226, 184, 150), "buzz", (60, 40, 30), shoes=(30, 26, 26), sole=(20, 20, 20))
    suit(C.rex, jacket=(36, 46, 86), shirt=(250, 250, 250), tie=(250, 250, 250))
    C.rex.extra("tie2", (230, 120, 170), (0.28, 0.08, 1.3), (0, -C.rex.TD / 2 - 0.05, C.rex.TH - 0.9), bevel=0.03)
    C.off = person("off", (96, 72, 120), (60, 50, 70), (180, 130, 100), "curtain", (230, 230, 236))
    gc = [((236, 160, 120), (70, 60, 90), (232, 190, 160), "curtain", (60, 40, 30)), ((120, 190, 180), (40, 50, 70), (150, 100, 76), "afro", (26, 20, 18)),
          ((250, 210, 120), (90, 70, 60), (240, 204, 176), "pony", (150, 80, 44)), ((170, 130, 220), (60, 60, 80), (200, 150, 116), "bob", (40, 30, 30)),
          ((240, 120, 140), (60, 50, 70), (232, 190, 160), "capback", (30, 30, 40)), ((130, 170, 230), (50, 50, 66), (120, 80, 58), "beanie", (240, 200, 90))]
    C.guests = [guest(f"g{i}", *g_) for i, g_ in enumerate(gc)]
    pc = E.coll("props")
    C.sign = E.picture("wedsign", "wed_sign", pc, 3.0, 4.0, (0, 0, 0), emit=0.25, thick=0.2, back=(120, 84, 60))
    C.easel = E.part("easel", M("easel", (120, 84, 60), tex="noise"), pc, (0.25, 0.25, 3.4), bevel=0.04, inner=(0, 0, 1.7))
    C.spk = sparkles(pc)
    L = E.coll("lights")
    C.L1 = E.point_light("L1", L, (0, 0, -100), (255, 214, 200), 0.0, radius=2.5, shadow=False)
    C.always = ("world", "sky", "lights", "props", "fields", "wedding")
    return C


def reset(C):
    C.L1.data.energy = 0.0
    E.put(C.sign, (-6.5, -78, 3.6), 1.0, (0, 0, 200)); E.put(C.easel, (-6.5, -77.7, 0), 1.0, (0, 0, 0))
    for ch in (C.lulu, C.mira, C.rex, C.off, *C.guests): ch.at(0, 0, -300)


def look(C, cam_pos, target, close=False, key=1500):
    E.mood("lilac_close" if close else "lilac_dusk")
    C.L1.location = (cam_pos[0] * 0.6 + target[0] * 0.4, cam_pos[1] * 0.6 + target[1] * 0.4, cam_pos[2] + 2.5)
    C.L1.data.energy = key


def cast(C, *names): E.use(*C.always, *names)


def path(C, t, T, keys, target_for_light=None, close=False, key=1500, shake=0.0):
    pos = E.cam_path(t, T, keys)
    if shake:
        c = E.G.cam; c.location = (pos[0] + wig(t, 7.3, shake), pos[1], pos[2] + wig(t, 6.1, shake, 1.3))
        c.rotation_euler.y += E.D(wig(t, 5.2, shake * 6))
    u = min(1, max(0, t / max(T, 1e-6))); tgt = keys[-1][2] if u > 0.5 else keys[0][2]
    look(C, pos, target_for_light or tgt, close, key); return pos


def lulu_stand(C, x, y, z, cam_pos, ta, t, face=None, turn=0.0, arms=None, chorus=False, flow=0.15):
    L = C.lulu; L.at(x, y, z, yaw=yaw_to(cam_pos[0] - x, cam_pos[1] - y) + turn)
    L.face(face or sing_face(ta, chorus))
    v = loud(ta); sway = wig(t, 0.5, 6)
    aL, aR = arms or ((14 + 10 * v, 10 + 6 * v), (14 + 10 * v, 10 + 6 * v))
    L.pose(head=(-4 - 8 * v, wig(t, 0.4, 6), wig(t, 0.45, 5)), lean=(2, 0, sway * 0.4), aL=aL, aR=aR)
    bride_pose(L, flow=flow + 0.08 * math.sin(t * 2.2), sway=sway * 0.6)
    return L


def ecu(C, t, T, ta, where, yaw_from=(0, -1), bg_turn=0.0):
    """Extreme close-up on Lulu's mouth for the scream / held notes: camera rushes in, shakes, mouth wide open."""
    x, y, z = where; L = C.lulu; dx, dy = yaw_from
    L.at(x, y, z, yaw=yaw_to(dx, dy)); v = loud(ta)
    L.face(AAAA if v > 0.22 else SHOUT); L.pose(head=(-6 - 6 * v, wig(t, 0.9, 4), wig(t, 0.7, 5)), lean=(4, 0, 0), aL=(20, 12), aR=(20, 12))
    bride_pose(L, flow=0.3 + 0.15 * math.sin(t * 3))
    hz = z + HEADZ - 0.1; k = ease_out(min(1, t / 0.35))
    d0, d1 = 7.5, 3.1 - 0.35 * min(1, t / max(T, 0.1))
    d = lerp(d0, d1, k); n = math.hypot(dx, dy); ux, uy = dx / n, dy / n
    pos = (x + ux * d + wig(t, 9, 0.03), y + uy * d, hz - 0.05 + wig(t, 8, 0.03, 1))
    E.cam(pos, (x, y, hz - 0.05), 44 - 6 * k, roll=wig(t, 3.0, 2.5)); look(C, pos, (x, y, hz), True, 900)
    return pos


# ------------------------------------------------------------------ shots
def s_intro(C, t, T):
    """Lavender field at dusk: wide, slow push in to a medium shot as she starts singing."""
    ta = _S["intro"] + t; cast(C, "lulu"); B = (-50, -22, 0)
    pos = path(C, t, T, [(0, (-50, -52, 3.2), (-50, -22, 4.0), 34), (0.2, (-50, -50, 3.4), (-50, -22, 4.2), 34), (1, (-50.6, -30.5, 4.6), (-50, -22, 4.5), 40)])
    lulu_stand(C, *B, pos, ta, t, flow=0.12)
    place_sparkles(C, (-50, -28, 0), t, (10, 10, 7))


def s_aaaa(C, t, T):
    ta = _S["aaaa"] + t; cast(C, "lulu"); ecu(C, t, T, ta, (-50, -22, 0)); place_sparkles(C, (-50, -26, 3), t, (4, 3, 3))


def s_spin(C, t, T):
    """Twirl on the pier: she spins, veil and skirt flare, camera orbits the other way."""
    ta = _S["spin"] + t; cast(C, "lulu"); B = (0, 36, DECK)
    pos = E.orbit(t, T, (0, 36, DECK + 3.0), 12.5, DECK + 4.4, -30, 40, fov=42, look_z=DECK + 2.9)
    look(C, pos, (0, 36, DECK + 3))
    L = C.lulu; spin = 360 * 1.6 * ease(t / T); L.at(*B, yaw=yaw_to(pos[0], pos[1] - 36) + spin)
    L.face(sing_face(ta)); v = loud(ta)
    L.pose(head=(-10, 0, 14), lean=(-4, 0, 6), aL=(10, 80 + 10 * v), aR=(150, 30), bob=0.08 * abs(math.sin(t * 6)))
    bride_pose(L, flow=0.55, sway=10 * math.sin(t * 7), skirt=0.18 * math.sin(math.pi * min(1, t / T)))
    place_sparkles(C, (0, 36, DECK), t, (8, 8, 6))


def s_walk(C, t, T):
    """She walks toward us along the pier, lanterns passing; camera backs away in front of her."""
    ta = _S["walk"] + t; cast(C, "lulu"); y = 62 - 4.6 * t
    pos = path(C, t, T, [(0, (1.4, y - 11, DECK + 3.6), (0, y, DECK + 3.8), 38), (1, (-1.2, y - 9.5, DECK + 4.4), (0, y, DECK + 3.9), 38)])
    pos = (pos[0], y - 11 + 1.5 * t / T, pos[2]); E.cam(pos, (0, y, DECK + 3.8), 38)
    L = C.lulu; L.at(0, y, DECK, yaw=0); L.face(sing_face(ta)); ph = t * 7.2
    L.walk(ph, amp=26, arm=24, head=(-4, wig(t, 0.5, 8), 0)); bride_pose(L, flow=0.3, sway=8 * math.sin(ph))
    place_sparkles(C, (0, y, DECK), t, (8, 10, 6))


def s_pierwide(C, t, T):
    """Big wide: the long pier at sunset, Lulu tiny walking off toward the sun."""
    ta = _S["pierwide"] + t; cast(C, "lulu"); y = 92 + 1.6 * t
    path(C, t, T, [(0, (0.8, 34, 7.2), (0, 95, 3.4), 30), (1, (0.3, 42, 7.8), (0, 97, 3.6), 28)], target_for_light=(0, 80, 2), key=0)
    L = C.lulu; L.at(0, y, DECK, yaw=180); L.face(REST); L.walk(t * 6.0, amp=24, arm=20); bride_pose(L, flow=0.35, sway=8 * math.sin(t * 6))
    place_sparkles(C, (2, 30, DECK), t, (10, 14, 6))


def s_stop1(C, t, T):
    """Chorus close-up on the lawn, the flower arch soft behind her: STOP NIKAHNYA!"""
    ta = _S["stop1"] + t; cast(C, "lulu", "rex", "mira", "off"); B = (0, -66, 0)
    stage_altar(C, t, ta, calm=True)
    pos = path(C, t, T, [(0, (1.2, -75.5, 4.3), (0, -66, 4.6), 36), (1, (0.4, -72.6, 4.6), (0, -66, 4.7), 34)], close=True, key=1100)
    lulu_stand(C, *B, pos, ta, t, chorus=True, arms=((40, 30), (40, 30)), flow=0.2)
    place_sparkles(C, (0, -64, 2), t, (6, 4, 6))


def s_hold1(C, t, T):
    ta = _S["hold1"] + t; cast(C, "lulu"); ecu(C, t, T, ta, (60, -28, 0), yaw_from=(-0.3, -1)); place_sparkles(C, (60, -31, 3), t, (4, 3, 3))


def stage_altar(C, t, ta, calm=False):
    R, Mi, O = C.rex, C.mira, C.off
    R.at(1.6, -40.5, 0, yaw=-90); R.face("happy", ta); R.pose(aL=(40, 4), aR=(40, 4), head=(0, wig(t, 0.3, 4), 0))
    Mi.at(-1.6, -40.5, 0, yaw=90); Mi.face("mom"); Mi.pose(aL=(40, 4), aR=(40, 4)); bride_pose(Mi)
    O.at(0, -37.5, 0, yaw=0); O.face("happy", ta); O.pose(aL=(50, 6), aR=(50, 6))
    for i, g in enumerate(C.guests):
        sx = -1 if i % 2 == 0 else 1; row = i // 2; x = sx * (5.8 + (i % 2) * 2.4); y = -50 - row * 4.2
        g.at(x, y + 0.2, -0.5, yaw=180); g.face("happy", ta); g.pose(lL=88, lR=88, aL=(30, 4), aR=(30, 4), head=(0, wig(t + i, 0.3, 10), 0))


def s_altar(C, t, T):
    """Over her shoulder down the aisle: Rex and Mira under the arch. She yells JANGAN KAWIN!! and everyone turns."""
    ta = _S["altar"] + t; cast(C, "lulu", "rex", "mira", "off", *[g.name for g in C.guests]); stage_altar(C, t, ta)
    k = pop(t, 0.35, 0.3)
    for i, g in enumerate(C.guests):
        g.face("shock" if k > 0.5 else "happy", ta); g.pose(lL=88, lR=88, aL=(30, 4), aR=(30, 4), head=(0, (130 if i % 2 else -130) * k, 0))
    C.rex.face("shock" if k > 0.5 else "happy", ta); C.rex.pose(aL=(40, 4), aR=(40, 4), head=(0, -60 * k, 0))
    C.mira.face("shock" if k > 0.5 else "mom"); C.mira.pose(aL=(40, 4), aR=(40, 4), head=(0, 60 * k, 0))
    C.off.face("shock" if k > 0.5 else "happy", ta)
    L = C.lulu; L.at(1.4, -74, 0, yaw=180); L.face(SHOUT); v = loud(ta)
    L.pose(head=(-14, 0, 0), lean=(-6, 0, 0), aL=(30 + 40 * v, 60), aR=(30 + 40 * v, 60), bob=0.06 * v); bride_pose(L, flow=0.25 + 0.2 * v)
    path(C, t, T, [(0, (0.4, -86.0, 9.5), (0, -40, 4.4), 26), (1, (0.2, -83.5, 9.0), (0, -40, 4.6), 23)], target_for_light=(0, -60, 3), key=900)
    place_sparkles(C, (0, -56, 2), t, (10, 14, 8))


def s_hold2(C, t, T):
    ta = _S["hold2"] + t; cast(C, "lulu"); ecu(C, t, T, ta, (0, 60, DECK), yaw_from=(0.25, -1)); place_sparkles(C, (0, 57, DECK + 3), t, (4, 3, 3))


def s_tulips(C, t, T):
    """Tulip field: starts close on her singing, crane up and back until she is small among the flowers."""
    ta = _S["tulips"] + t; cast(C, "lulu"); B = (58, -24, 0)
    pos = path(C, t, T, [(0, (58.8, -31, 4.6), (58, -24, 4.6), 38), (0.15, (58.8, -31.5, 4.7), (58, -24, 4.6), 38), (1, (62, -44, 12.5), (58, -20, 3.0), 40)])
    lulu_stand(C, *B, pos, ta, t, arms=((20, 50), (20, 50)), flow=0.2)
    place_sparkles(C, (58, -28, 0), t, (12, 12, 8))


def s_run(C, t, T):
    """MENDING LU KABUR: she runs flat out along the pier, hitching her skirt. The camera chases from behind, then
    swings round to her side so the legs, arms and the streaming veil read clearly."""
    ta = _S["run"] + t; cast(C, "lulu"); spd = 8.5; y = 24 + spd * t; L = C.lulu
    ph = t * 15.0
    L.at(0, y, DECK, yaw=180); L.face(sing_face(ta))
    s = math.sin(ph); L.pose(head=(-6, 0, 0), lean=(24, 0, 0), aL=(-80 * s, 14), aR=(80 * s, 14), lL=66 * s, lR=-66 * s, bob=abs(math.cos(ph)) * 0.42)
    bride_pose(L, flow=1.0, sway=10 * s, skirt=0.06)
    # swing round her at radius 12 (over the water, above the rail): behind -> side -> front-left, never through her
    k = ease(ramp(t / T, 0.35, 0.8)); a = math.radians(125 * k); R = 19.0
    pos = (-math.sin(a) * R + 1.2 * (1 - k), y + 2.0 - math.cos(a) * R, DECK + 6.0 - 1.4 * k)
    E.cam(pos, (0, y + 2.5 * (1 - k), DECK + 2.4), 36, roll=wig(t, 2.2, 1.2))
    look(C, pos, (0, y, DECK + 2), key=1400)
    place_sparkles(C, (0, y + 6, DECK), t, (6, 12, 6))


def s_stop2(C, t, T):
    """Second chorus close-up at the end of the pier, the sun right behind her."""
    ta = _S["stop2"] + t; cast(C, "lulu"); B = (0, 112, DECK)
    pos = path(C, t, T, [(0, (-1.6, 103, DECK + 4.0), (0, 112, DECK + 4.5), 36), (1, (-0.5, 105.6, DECK + 4.4), (0, 112, DECK + 4.6), 34)], close=True, key=1300)
    lulu_stand(C, *B, pos, ta, t, chorus=True, arms=((60, 40), (60, 40)), flow=0.5)
    place_sparkles(C, (0, 108, DECK + 1), t, (5, 4, 6))


def s_carry(C, t, T):
    """JANGAN KAWIN!!: Rex scoops her up and runs down the aisle toward us, Mira left shocked under the arch."""
    ta = _S["carry"] + t; cast(C, "lulu", "rex", "mira", "off", *[g.name for g in C.guests]); stage_altar(C, t, ta)
    for i, g in enumerate(C.guests):
        g.face("shock"); g.pose(aL=(60, 30), aR=(60, 30)); lx = g.root.location.x; g.at(lx + (5.5 if lx > 0 else -5.5), g.root.location.y, 0, yaw=0)
    C.mira.at(-1.6, -40.5, 0, yaw=0); C.mira.face("shock"); C.mira.pose(aL=(80, 40), aR=(80, 40)); C.off.face("shock")
    R = C.rex; y = -44 - 6.0 * t; ph = t * 13.0; s = math.sin(ph)
    R.at(0, y, 0, yaw=0); R.face("c_grin")
    R.pose(head=(4, 0, 0), lean=(10, 0, 0), aL=(80, 12), aR=(80, 12), lL=52 * s, lR=-52 * s, bob=abs(math.cos(ph)) * 0.3)
    L = C.lulu; bz = 0.3 + abs(math.cos(ph)) * 0.3
    L.at(-2.6, y - 1.9, 3.0 + bz, yaw=0, pitch=0, roll=90); L.face(sing_face(ta, chorus=True))
    v = loud(ta); L.pose(head=(-10, 0, -30), aL=(160, 20), aR=(120 + 30 * v, 40), lL=10, lR=40); bride_pose(L, flow=0.5, sway=6 * s, skirt=-0.35)
    path(C, t, T, [(0, (0.6, y - 20, 6.5), (0, y, 4.0), 36), (1, (0.3, y - 17, 5.6), (0, y, 3.8), 40)], key=1500)
    place_sparkles(C, (0, y - 4, 1), t, (8, 8, 7))


def s_hold3(C, t, T):
    ta = _S["hold3"] + t; cast(C, "lulu"); ecu(C, t, T, ta, (-52, -40, 0), yaw_from=(0.3, -1)); place_sparkles(C, (-52, -43, 3), t, (4, 3, 3))


SHOTS = {"intro": s_intro, "aaaa": s_aaaa, "spin": s_spin, "walk": s_walk, "pierwide": s_pierwide, "stop1": s_stop1, "hold1": s_hold1,
         "altar": s_altar, "hold2": s_hold2, "tulips": s_tulips, "run": s_run, "stop2": s_stop2, "carry": s_carry, "hold3": s_hold3}
