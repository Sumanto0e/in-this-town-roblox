"""A modern city set for the kit: a wide avenue along +X running into the horizon (where the sun sits),
glass towers with lit window grids, storefronts with neon signs and awnings, a planted median,
modern street lamps, crosswalks and low-poly hatchback cars. Nothing here is story-specific.

Layout (1 = one stud): road y -12..12 (4 lanes + median -1.4..1.4), pavements y 12..20 on both sides,
building fronts from |y| = 21. Pavement top z = 0.3. The sun is a big glowing disc far down the avenue (+X)."""
import math, random
import bpy
from mathutils import Vector
import rt_engine as E
from rt_engine import M, Static, Mesher, part, coll, lin, D

PAVE_Z = 0.3
SUN_X = 900.0

E.MOODS["sunset"] = ((255, 150, 112), (84, 66, 150), 1.0, (255, 176, 150), 0.42, 4.2, (255, 150, 86), (7, 90), 0.30, (190, 150, 230))
E.MOODS["city_night"] = ((70, 50, 120), (10, 10, 34), 1.0, (130, 120, 200), 0.30, 0.6, (160, 170, 240), (40, 200), 0.18, (150, 130, 230))
E.MOODS["sunset_room"] = ((255, 150, 112), (84, 66, 150), 1.0, (255, 196, 170), 0.40, 2.6, (255, 150, 86), (12, 90), 0.42, (210, 170, 240))


def window_mat(name, glass, frame, lit=(255, 196, 120), lit_share=0.35, cell=(2.4, 3.0), emit_k=2.2):
    """Curtain wall: a grid of glass panes in frames; some panes glow warm. Mapped on walls (x+y, z)."""
    if name in E.G.mats: return E.G.mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.18; b.inputs["Specular IOR Level"].default_value = 0.9
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; nt.links.new(sp.outputs["X"], ad.inputs[0]); nt.links.new(sp.outputs["Y"], ad.inputs[1])
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(ad.outputs[0], cb.inputs["X"]); nt.links.new(sp.outputs["Z"], cb.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick"); nt.links.new(cb.outputs[0], br.inputs["Vector"]); br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = cell[0]; br.inputs["Row Height"].default_value = cell[1]
    br.inputs["Mortar Size"].default_value = 0.22; br.inputs["Mortar Smooth"].default_value = 0.0
    br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (0, 0, 0, 1); br.inputs["Mortar"].default_value = (0, 0, 0, 1)
    # per-pane random value -> which panes are lit, and a little tint variation
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "GREATER_THAN"; lt.inputs[1].default_value = 1.0 - lit_share
    nt.links.new(br.outputs["Color"], lt.inputs[0])
    pane = nt.nodes.new("ShaderNodeMath"); pane.operation = "SUBTRACT"; pane.inputs[0].default_value = 1.0; nt.links.new(br.outputs["Fac"], pane.inputs[1])
    litm = nt.nodes.new("ShaderNodeMath"); litm.operation = "MULTIPLY"; nt.links.new(lt.outputs[0], litm.inputs[0]); nt.links.new(pane.outputs[0], litm.inputs[1])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(pane.outputs[0], mx.inputs[0])
    mx.inputs[6].default_value = lin(frame); mx.inputs[7].default_value = lin(glass)
    mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = "RGBA"; nt.links.new(litm.outputs[0], mx2.inputs[0])
    nt.links.new(mx.outputs[2], mx2.inputs[6]); mx2.inputs[7].default_value = lin(lit)
    nt.links.new(mx2.outputs[2], b.inputs["Base Color"])
    b.inputs["Emission Color"].default_value = lin(lit)
    em = nt.nodes.new("ShaderNodeMath"); em.operation = "MULTIPLY"; em.inputs[1].default_value = emit_k; nt.links.new(litm.outputs[0], em.inputs[0])
    m["emk_node"] = em.name; m["emk"] = emit_k
    nt.links.new(em.outputs[0], b.inputs["Emission Strength"])
    E.G.mats[name] = m
    return m


TOWERS = [  # glass, frame, lit
    ((70, 110, 150), (40, 44, 58), (255, 200, 130)), ((110, 150, 170), (226, 222, 214), (255, 210, 150)),
    ((60, 70, 110), (30, 32, 44), (255, 180, 110)), ((150, 120, 140), (240, 232, 222), (255, 214, 160)),
    ((90, 130, 120), (36, 40, 46), (255, 196, 120)), ((170, 150, 120), (60, 50, 44), (255, 200, 140)),
]
SIGNS = ["neon_boba", "neon_cafe", "neon_open", "neon_ramen", "neon_vinyl", "neon_flowers"]
CAR_COLS = [(120, 200, 180), (240, 120, 110), (246, 226, 190), (44, 60, 104), (250, 190, 90), (170, 150, 220)]


class City:
    def __init__(self, seed=3, no_trees=(-45, 45)):
        """no_trees = an x range of the median kept clear of trees, so cameras can look down the avenue."""
        rnd = random.Random(seed)
        c = coll("city"); self.c = c; st = Static(c)
        ground = M("c_ground", (70, 64, 70), rough=0.9, tex="asphalt", ts=0.6)
        road = M("c_road", (58, 56, 64), rough=0.75, tex="asphalt"); walk = M("c_walk", (196, 186, 176), rough=0.8, tex="tiles", ts=0.7)
        curb = M("c_curb", (226, 222, 214), rough=0.7); white = M("c_white", (240, 238, 232), rough=0.6)
        st.box(ground, (2400, 1200, 1), (300, 0, -0.5), bevel=0)
        st.box(road, (1400, 24, 0.2), (300, 0, -0.05), bevel=0)
        for sy in (-1, 1):
            st.box(walk, (1400, 8, PAVE_Z), (300, sy * 16, PAVE_Z / 2), bevel=0)
            st.box(curb, (1400, 0.5, PAVE_Z + 0.06), (300, sy * 12.1, (PAVE_Z + 0.06) / 2), bevel=0.04)
            for x in range(-160, 700, 9):   # lane dashes
                st.box(white, (3.6, 0.3, 0.05), (x, sy * 6.6, 0.07), bevel=0)
        # median with planters and round trees
        mm = M("c_median", (210, 200, 186), rough=0.7, tex="noise"); soil = M("c_soil", (70, 50, 40), rough=0.95)
        leaf = [M("c_leaf%d" % i, col, rough=0.85, tex="noise", ts=2.5, amt=0.3) for i, col in enumerate(((94, 150, 80), (130, 160, 70), (70, 128, 84)))]
        trunk = M("c_trunk", (110, 80, 60), rough=0.85, tex="noise")
        st.box(mm, (1400, 2.8, 0.6), (300, 0, 0.3), bevel=0.08)
        for x in range(-150, 700, 16):
            st.box(soil, (4.2, 2.0, 0.66), (x, 0, 0.32), bevel=0.04)
            if x < 340 and not (no_trees[0] <= x <= no_trees[1]):
                s = 0.9 + 0.25 * ((x // 16) % 3)
                st.box(trunk, (0.6, 0.6, 4.5 * s), (x, 0, 2.6 * s), bevel=0.1)
                st.blob(leaf[(x // 16) % 3], 2.4 * s, (x, 0, 6.2 * s), (1, 1, 0.95), sub=1)
                st.blob(leaf[(x // 16 + 1) % 3], 1.7 * s, (x + 1.0 * s, 0.4, 7.4 * s), sub=1)
        # crosswalks
        for xc in (-30, 60):
            for k in range(10):
                st.box(white, (6.0, 1.2, 0.05), (xc, -11 + k * 2.45, 0.08), bevel=0)
        # buildings, both sides
        self.signs = []; self.clock_spots = []
        for sy in (-1, 1):
            x = -170 + (0 if sy > 0 else 9)
            i = 0
            while x < 620:
                w = rnd.choice((16, 18, 22, 26)); dpt = rnd.uniform(22, 32)
                far = x > 260
                h = rnd.uniform(40, 110) if not far else rnd.uniform(30, 80)
                g, f, l = TOWERS[(i * 5 + (2 if sy > 0 else 0)) % len(TOWERS)]
                wm = window_mat(f"c_win{(i * 5 + (2 if sy > 0 else 0)) % len(TOWERS)}", g, f, l, lit_share=0.2, emit_k=1.3)
                yc = sy * (21 + dpt / 2)
                st.box(wm, (w - 0.8, dpt, h), (x + w / 2, yc, h / 2), bevel=0.08)
                # crown / setbacks so the skyline isn't flat
                if rnd.random() < 0.6:
                    h2 = rnd.uniform(6, 22); st.box(wm, (w * 0.6, dpt * 0.6, h2), (x + w / 2, yc, h + h2 / 2), bevel=0.08)
                    st.box(M("c_roof", (60, 58, 66), rough=0.6), (w * 0.64, dpt * 0.64, 0.6), (x + w / 2, yc, h + h2 + 0.3), bevel=0.05)
                st.box(M("c_roof", (60, 58, 66)), (w - 0.4, dpt + 0.4, 0.8), (x + w / 2, yc, h + 0.4), bevel=0.06)
                if not far:
                    # ground floor storefront: a dark glass band, a stone fascia, an awning and a neon sign
                    yf = sy * 21.0
                    st.box(M("c_shopglass", (40, 46, 58), rough=0.1, spec=0.9, emit=(255, 196, 140), emit_k=0.5), (w - 2.0, 0.4, 5.4), (x + w / 2, yf - sy * 0.05, 3.0), bevel=0.04)
                    st.box(M("c_fascia", (230, 222, 208), rough=0.6, tex="noise"), (w - 0.6, 0.8, 1.6), (x + w / 2, yf - sy * 0.2, 6.6), bevel=0.06)
                    aw = M("c_awning%d" % (i % 4), [(214, 92, 84), (50, 110, 100), (236, 190, 110), (60, 66, 110)][(i + (sy > 0)) % 4], rough=0.8, tex="fabric", ts=0.5)
                    st.prism(aw, w - 3.0, 2.6, 1.0, (x + w / 2, yf - sy * 1.4, 5.6), (0, 0, 0) if sy < 0 else (0, 0, 180))
                    if (i + (sy > 0)) % 2 == 0:
                        self.signs.append((SIGNS[(i + 3 * (sy > 0)) % len(SIGNS)], (x + w / 2, yf - sy * 0.7, 9.2), 180 if sy < 0 else 0))
                    self.clock_spots.append((x + w / 2, yf, sy))
                x += w; i += 1
        # far skyline blocks behind the sun, purple in the haze
        haze = M("c_haze", (150, 104, 150), rough=0.9)
        for k in range(26):
            yy = -260 + k * 21; hh = 20 + (k * 37) % 70
            if abs(yy) < 55: hh = min(hh, 14)
            st.box(haze, (30, 18, hh), (820, yy, hh / 2), bevel=0)
        # modern street lamps on both pavements
        pole = M("c_pole", (40, 42, 50), rough=0.35)
        self.lamp_mat = M("c_lamp", (255, 236, 200), emit=(255, 210, 150), emit_k=0.0)
        for sy in (-1, 1):
            for x in range(-150, 600, 24):
                st.cyl(pole, 0.18, 9.5, (x, sy * 13.2, 4.75 + PAVE_Z), n=10)
                st.box(pole, (0.3, 3.4, 0.3), (x, sy * 11.6, 9.6), bevel=0.06)
                part(f"c_led{x}_{sy}", self.lamp_mat, c, (0.5, 2.6, 0.14), (x, sy * 11.4, 9.42), bevel=0.04).visible_shadow = False
        # benches with planters on the pavement
        wood = M("c_bench", (190, 136, 90), rough=0.6, tex="planks", ts=0.3); metal = M("c_metal", (50, 52, 60), rough=0.4)
        self.benches = []
        for sy in (-1, 1):
            for x in (-14, 34, 82, 130):
                y = sy * 18.6
                st.box(wood, (4.4, 1.3, 0.25), (x, y, 1.4), bevel=0.05); st.box(wood, (4.4, 0.25, 1.1), (x, y + sy * 0.6, 2.1), bevel=0.05)
                for dx in (-1.9, 1.9): st.box(metal, (0.2, 1.2, 1.2), (x + dx, y, 0.85), bevel=0.04)
                st.box(M("c_planter", (226, 220, 208), rough=0.7, tex="noise"), (2.0, 2.0, 1.5), (x + 4.0, y, 1.05), bevel=0.1)
                st.blob(leaf[0], 1.3, (x + 4.0, y, 2.4), (1, 1, 0.9), sub=1)
                self.benches.append((x, y, sy))
        st.done("city")
        # neon signs (pictures drawn in the story's texture step)
        for k, (tex, loc, yaw) in enumerate(self.signs):
            E.picture(f"c_sign{k}", tex, c, 6.0, 2.0, loc, yaw=yaw, emit=3.0, thick=0.25, back=(30, 30, 36))
        # the sun: a glowing disc far down the avenue, facing back up it
        sunm = M("c_sun", (255, 190, 120), emit=(255, 150, 70), emit_k=3.2)
        self.sun = part("c_sun", sunm, c, cyl=(70.0, 2.0), loc=(SUN_X, 0, 60), rot=(0, 90, 0))
        self.sun.visible_shadow = False
        self.sun_halo_m = M("c_halo", (255, 170, 120), emit=(255, 140, 100), emit_k=0.5)
        self.halo = part("c_halo", self.sun_halo_m, c, cyl=(120.0, 1.0), loc=(SUN_X + 20, 0, 60), rot=(0, 90, 0))
        self.halo.visible_shadow = False
        self.set_sun(0.5)

    def set_sun(self, k):
        """k = 1 high above the skyline, 0.5 touching the horizon, 0 gone. Halfway = centre on the horizon."""
        z = lerp_sun(k)
        self.sun.location = (SUN_X, 0, z); self.halo.location = (SUN_X + 20, 0, z)

    def windows(self, k):
        """Scale how bright the lit windows are (1 = as built; about 2.5 at night)."""
        for m in bpy.data.materials:
            if "emk_node" in m: m.node_tree.nodes[m["emk_node"]].inputs[1].default_value = m["emk"] * k

    def night(self, k=1.0):
        """Midnight: sun gone, lamps and windows up. Use with E.mood("city_night")."""
        self.set_sun(0.0); self.lamps(1.4 * k); self.windows(1.0 + 1.6 * k)

    def lamps(self, k):
        E.set_emit(self.lamp_mat, 6.0 * k)


def lerp_sun(k): return -80 + 220 * k


def car(name, collection, rgb):
    """A rounded hatchback, built around its own origin (front = +X). Returns the root empty."""
    root = E.empty(name, collection)
    body = M(f"{name}_paint", rgb, rough=0.25, spec=0.8); gl = M("car_glass", (40, 50, 66), rough=0.05, spec=0.95)
    tyre = M("car_tyre", (24, 24, 28), rough=0.7); rim = M("car_rim", (200, 200, 206), rough=0.3)
    ms = Mesher(); ms.box((7.6, 3.6, 1.6), (0, 0, 1.45), bevel=0.55); ms.box((4.4, 3.3, 1.7), (-0.6, 0, 2.9), bevel=0.6)
    ms.make(f"{name}_body", body, collection, True, root)
    g = Mesher(); g.box((4.0, 3.36, 1.2), (-0.6, 0, 3.0), bevel=0.4); g.box((4.5, 2.8, 1.2), (-0.6, 0, 3.0), bevel=0.4)
    g.make(f"{name}_glass", gl, collection, True, root)
    w = Mesher(); r = Mesher()
    for dx in (-2.5, 2.5):
        for dy in (-1.75, 1.75):
            w.cyl(0.85, 0.6, (dx, dy, 0.85), (90, 0, 0), n=16, bevel=0.1); r.cyl(0.45, 0.66, (dx, dy, 0.85), (90, 0, 0), n=12)
    w.make(f"{name}_tyres", tyre, collection, True, root); r.make(f"{name}_rims", rim, collection, True, root)
    hl = Mesher(); tl = Mesher()
    for dy in (-1.2, 1.2):
        hl.box((0.2, 0.9, 0.35), (3.78, dy, 1.75), bevel=0.06); tl.box((0.2, 0.9, 0.3), (-3.78, dy, 1.8), bevel=0.06)
    hl.make(f"{name}_hl", M("car_head", (255, 244, 210), emit=(255, 236, 190), emit_k=2.0), collection, True, root)
    tl.make(f"{name}_tl", M("car_tail", (230, 40, 50), emit=(255, 40, 50), emit_k=2.0), collection, True, root)
    return root
