"""A bright 'skyline park' set for vertical shorts (the look of the bright rich-town shorts):
ultra-tall slim glass towers with gold rings, rooftop platforms and spires, pastel mid-rise blocks with balconies,
a wide pale walkway through green lawns with round trees and lamp posts, and big fluffy cloud clusters at every height.
Tall and thin on purpose: in a 9:16 frame a camera looking up the towers fills the whole screen with vertical lines.
Nothing here is story-specific.

    import rt_skyline as SK
    sky = SK.Skyline()          # builds into the collection "skyline"
    E.mood("bright")            # or E.mood("twilight") for the pink-purple evening, "sky_night" for night
    sky.night(k)                # windows + lamps up for evening/night

Layout: walkway along X (x -220..460) for |y| < 7, lawn elsewhere; mid-rises at |y| 14..26; tall towers at
|y| >= 32 and far beyond x 460. Keep cameras inside |y| < 12 when they are below 70 m, as with rt_city."""
import math, random
import bpy
import rt_engine as E
from rt_engine import M, Static, part
from rt_city import window_mat

E.MOODS["bright"] = ((206, 232, 255), (34, 118, 252), 1.15, (214, 226, 255), 0.62, 5.0, (255, 246, 230), (58, 214), 0.32, (200, 220, 255))
E.MOODS["twilight"] = ((255, 176, 196), (104, 86, 196), 1.0, (230, 196, 236), 0.52, 2.4, (255, 190, 170), (14, 250), 0.34, (200, 170, 240))
E.MOODS["sky_night"] = ((60, 50, 120), (10, 10, 36), 1.0, (120, 120, 200), 0.26, 0.5, (160, 170, 240), (40, 200), 0.18, (150, 140, 230))

GLASS = [((150, 196, 246), (232, 240, 250), (210, 236, 255)), ((120, 170, 236), (240, 244, 250), (200, 230, 255)),
         ((170, 210, 250), (220, 226, 240), (220, 240, 255))]
PASTEL = [(246, 196, 170), (240, 220, 190), (230, 186, 196), (214, 210, 236), (250, 232, 200)]


class Skyline:
    def __init__(self, seed=5):
        rnd = random.Random(seed); c = E.coll("skyline"); self.c = c; st = Static(c)
        lawn = M("sk_lawn", (92, 176, 86), rough=0.95, tex="grass", ts=0.25)
        walk = M("sk_walk", (232, 230, 226), rough=0.7, tex="tiles", ts=0.5)
        edge = M("sk_edge", (200, 198, 194), rough=0.6)
        st.box(lawn, (3000, 1600, 1), (300, 0, -0.5), bevel=0)
        st.box(walk, (700, 14, 0.2), (120, 0, 0.1), bevel=0)
        for sy in (-1, 1): st.box(edge, (700, 0.5, 0.35), (120, sy * 7.2, 0.17), bevel=0.04)
        for x in range(-200, 460, 60): st.box(walk, (8, 60, 0.18), (x, 0, 0.09), bevel=0)   # cross paths
        # lamps along the walkway
        pole = M("sk_pole", (60, 62, 72), rough=0.35); self.lamp_m = M("sk_lamp", (255, 240, 210), emit=(255, 220, 160), emit_k=0.0)
        for x in range(-200, 460, 22):
            for sy in (-1, 1):
                st.cyl(pole, 0.16, 7.5, (x, sy * 7.8, 3.75), n=8); st.ball(self.lamp_m, 0.55, (x, sy * 7.8, 7.7))
        # round trees on the lawn
        leaf = [M(f"sk_leaf{i}", col, rough=0.85, tex="noise", ts=2.0, amt=0.3) for i, col in enumerate(((70, 160, 70), (110, 180, 70), (60, 140, 80)))]
        trunk = M("sk_trunk", (120, 84, 60), rough=0.9, tex="noise")
        for k in range(90):
            x = rnd.uniform(-220, 460); y = rnd.choice((-1, 1)) * rnd.uniform(9, 13.5); s = rnd.uniform(0.8, 1.2)
            if rnd.random() < 0.5: continue
            st.box(trunk, (0.5, 0.5, 3.0 * s), (x, y, 1.5 * s), bevel=0.06); st.blob(leaf[k % 3], 1.8 * s, (x, y, 3.6 * s), (1, 1, 0.95), sub=1)
        # pastel mid-rise blocks with balconies
        self.windows = []
        for sy in (-1, 1):
            x = -220 + (0 if sy > 0 else 11)
            while x < 460:
                w = rnd.choice((14, 16, 18)); d = rnd.uniform(9, 12); h = rnd.uniform(26, 62)
                col = PASTEL[int(abs(x) + (sy > 0) * 3) % len(PASTEL)]
                wm = window_mat(f"sk_mid{col[0]}_{col[1]}", col, col, (255, 220, 160), lit_share=0.12, cell=(2.6, 3.2), emit_k=0.9)
                yc = sy * (15 + d / 2); st.box(wm, (w, d, h), (x + w / 2, yc, h / 2), bevel=0.15)
                bal = M("sk_bal", (90, 96, 110), rough=0.4)
                for z in range(6, int(h) - 2, 6):
                    for bx in (x + w * 0.3, x + w * 0.7):
                        if rnd.random() < 0.6: st.box(bal, (2.6, 0.9, 0.25), (bx, yc - sy * (d / 2 + 0.45), z), bevel=0.04)
                st.box(M("sk_roof", (130, 120, 126)), (w + 0.4, d + 0.4, 0.6), (x + w / 2, yc, h + 0.3), bevel=0.05)
                x += w + rnd.choice((4, 6, 10, 16))
        # ultra-tall slim towers
        gold = M("sk_gold", (236, 190, 60), rough=0.25, spec=1.0)
        plat = M("sk_plat", (236, 242, 248), rough=0.4); light = M("sk_light", (255, 255, 240), emit=(255, 255, 236), emit_k=3.0)
        spire = M("sk_spire", (236, 238, 244), rough=0.35, spec=0.8)
        self.towers = []
        for k in range(70):
            x = rnd.uniform(-260, 760); y = rnd.choice((-1, 1)) * rnd.uniform(34, 220)
            if x > 470: y = rnd.uniform(-220, 220)
            if any((x - a) ** 2 + (y - b) ** 2 < 22 ** 2 for a, b, _ in self.towers): continue
            w = rnd.uniform(8, 12); h = rnd.uniform(130, 280); g, f, l = GLASS[k % 3]
            wm = window_mat(f"sk_tw{k % 3}", g, f, l, lit_share=0.18, cell=(1.6, 2.4), emit_k=1.0)
            if k % 3 == 0: st.cyl(wm, w / 2, h, (x, y, h / 2), n=20)
            else: st.box(wm, (w, w, h), (x, y, h / 2), bevel=0.2)
            for z in range(30, int(h), 34): st.cyl(gold, w * 0.56, 0.9, (x, y, z), n=20)
            if rnd.random() < 0.6:   # rooftop platform with lights
                pw = w * rnd.uniform(1.8, 2.4); st.box(plat, (pw, pw, 1.6), (x, y, h + 0.8), bevel=0.2)
                for a in range(4):
                    st.ball(light, 0.7, (x + math.cos(a * 1.57 + 0.78) * pw * 0.32, y + math.sin(a * 1.57 + 0.78) * pw * 0.32, h + 1.75))
                if rnd.random() < 0.5: st.blob(leaf[1], 1.6, (x, y, h + 2.6), (1, 1, 0.8), sub=1)
            else:
                st.cyl(spire, w * 0.18, h * 0.35, (x, y, h + h * 0.175), n=10, r2=0.1)
            self.towers.append((x, y, h))
        st.done("skyline")
        # clouds at every height
        cl = E.coll("sk_clouds"); cs = Static(cl)
        cm = [M("sk_cloud", (255, 255, 255), rough=0.95, emit=(255, 255, 255), emit_k=0.45), M("sk_cloud2", (236, 242, 252), rough=0.95, emit=(240, 246, 255), emit_k=0.3)]
        for k in range(55):
            x = rnd.uniform(-300, 800); y = rnd.choice((-1, 1)) * rnd.uniform(20, 260); z = rnd.choice((rnd.uniform(40, 90), rnd.uniform(90, 200), rnd.uniform(200, 320)))
            for j in range(rnd.randint(5, 9)):
                r = rnd.uniform(6, 14)
                cs.blob(cm[j % 2], r, (x + rnd.uniform(-14, 14), y + rnd.uniform(-10, 10), z + rnd.uniform(-4, 6)), (1.15, 1.0, 0.9), sub=2)
        cs.done("sk_clouds")
        self.c_clouds = cl

    def night(self, k=1.0):
        """Evening/night: lamps on, lit windows brighter (k 0 = day, 1 = night)."""
        E.set_emit(self.lamp_m, 5.0 * k)
        for m in bpy.data.materials:
            if m.name.startswith("sk_") and "emk_node" in m: m.node_tree.nodes[m["emk_node"]].inputs[1].default_value = m["emk"] * (1.0 + 2.2 * k)
