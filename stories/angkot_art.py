"""Key art for the Roblox horror game "Angkot Terakhir" (game icon 1:1 and thumbnail 16:9), made with the In This Town
engine. No text: the scary angkot is the whole picture.

A faded green Indonesian angkot (boxy public minibus) stops on a foggy mountain road at night: headlight beams cut
through the fog, a sickly yellow light inside, the sliding door open, a scared driver. A pocong waits on the ravine
side of the road in the beams (banner) and stands in the open doorway (icon). Broken guardrail, jungle hillside, far
mountains, a pale moon behind the fog.

    python rt_faces.py && python rt_faces_city.py
    python stories/angkot_art.py [--scale 100] [--samples 24] [--only icon,banner]
writes build/art/angkot_<view>.png. Quick check: --scale 30 --samples 4"""
import sys, os, math, random
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); os.chdir(HERE)
import bpy
import rt_engine as E
from rt_engine import M, Static, Mesher, part, D, lin
from rt_cast import person

argv = sys.argv[1:]
def opt(n, d): return argv[argv.index(n) + 1] if n in argv else d
SCALE = int(opt("--scale", 100)); SAMPLES = int(opt("--samples", 24)); ONLY = opt("--only", "icon,banner").split(",")
OUT = os.path.join(HERE, "build", "art"); os.makedirs(OUT, exist_ok=True)

#                      horizon        zenith      sky | ambient           k   | moon k, colour,    (elev, az) | fill
E.MOODS["angkot_fog"] = ((44, 58, 74), (6, 9, 20), 1.0, (90, 108, 150), 0.16, 0.9, (150, 172, 235), (24, 300), 0.10, (120, 140, 200))

RAIL_Y = 7.6       # the ravine edge (+Y side of the road)


def road_y(x):
    """The road centre line: straight at the angkot, winding into the hill behind it."""
    if x >= -18: return 0.0
    return -0.0045 * (x + 18) ** 2 + 7.0 * math.sin((x + 18) / 38.0) * min(1.0, (-18 - x) / 60.0)


def fog(density=0.010):
    w = bpy.context.scene.world; nt = w.node_tree
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = lin((150, 166, 196))
    vol.inputs["Density"].default_value = density
    vol.inputs["Anisotropy"].default_value = 0.45
    out = [n for n in nt.nodes if n.type == "OUTPUT_WORLD"][0]
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    ee = bpy.context.scene.eevee
    for k, v in (("volumetric_end", 170.0), ("volumetric_start", 0.5), ("volumetric_tile_size", "4"), ("volumetric_samples", 48), ("volumetric_light_clamp", 0.0)):
        try: setattr(ee, k, v)
        except Exception: pass


def spot(name, coll, loc, rot, rgb, watts, size=55, blend=0.45, radius=0.3):
    d = bpy.data.lights.new(name, "SPOT"); d.energy = watts; d.color = lin(rgb)[:3]
    d.spot_size = D(size); d.spot_blend = blend; d.shadow_soft_size = radius
    o = bpy.data.objects.new(name, d); coll.objects.link(o); o.location = loc; o.rotation_euler = tuple(D(a) for a in rot)
    return o


def glass_mat(name, rgb, alpha, emit=None, k=0.0):
    m = M(name, rgb, rough=0.08, spec=0.9, emit=emit, emit_k=k)
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Alpha"].default_value = alpha
    for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
        try: setattr(m, attr, val)
        except Exception: pass
    return m


# ---------------------------------------------------------------- the angkot (front faces +X, vehicle left = +Y)
def angkot(c):
    """A Suzuki Carry style angkot: cab-over flat face, raked windshield, square headlights with chrome rims, black
    slatted grille, black bumper with a yellow plate, route board on the roof, sliding door on the left (+Y), driver
    door + vent window on the right (-Y, right-hand drive), contrast stripe, dark skirt, rust and mud."""
    st = Static(c)
    paint = M("ak_paint", (96, 140, 100), rough=0.75, tex="noise", ts=0.7, amt=0.45)
    skirt = M("ak_skirt", (46, 78, 58), rough=0.85, tex="noise", ts=1.2, amt=0.45)
    stripe = M("ak_stripe", (226, 214, 170), rough=0.7, tex="noise", ts=1.5, amt=0.35)
    redline = M("ak_redline", (170, 40, 40), rough=0.6)
    roof = M("ak_roof", (200, 198, 182), rough=0.8, tex="noise", ts=0.9, amt=0.45)
    rust = M("ak_rust", (126, 74, 44), rough=0.95, tex="noise", ts=3.0, amt=0.55)
    mud = M("ak_mud", (82, 66, 50), rough=1.0, tex="noise", ts=2.0, amt=0.5)
    black = M("ak_black", (18, 18, 22), rough=0.7); trim = M("ak_trim", (34, 36, 40), rough=0.5)
    tyre = M("ak_tyre", (24, 24, 28), rough=0.9, tex="noise", ts=4); rim = M("ak_rim", (160, 160, 166), rough=0.35, spec=0.8)
    chrome = M("ak_chrome", (180, 182, 190), rough=0.22, spec=1.0)
    seat = M("ak_seat", (112, 34, 38), rough=0.6, tex="noise", ts=3.0); floor = M("ak_floor", (58, 56, 54), rough=0.9, tex="planks", ts=0.5)
    inner = M("ak_inner", (170, 164, 140), rough=0.8, tex="noise", ts=1.4)
    head = M("ak_headlight", (255, 250, 226), emit=(255, 238, 196), emit_k=26.0)
    amber = M("ak_amber", (230, 140, 40), emit=(255, 140, 30), emit_k=2.2)
    tail = M("ak_tail", (200, 20, 20), emit=(255, 30, 20), emit_k=9.0)
    plate = M("ak_plate", (226, 192, 40), rough=0.6); plate_rim = M("ak_plate_rim", (30, 30, 30), rough=0.6)
    tube = M("ak_tube", (220, 240, 180), emit=(214, 236, 150), emit_k=9.0)
    board = M("ak_board", (226, 226, 210), emit=(220, 230, 190), emit_k=1.1)
    dash = M("ak_dash", (28, 30, 28), emit=(80, 200, 120), emit_k=0.5)
    glass = glass_mat("ak_glass", (60, 80, 80), 0.2)
    wind = glass_mat("ak_wind", (70, 90, 96), 0.12)

    L, W, Z0, ZW, ZT = 6.0, 2.45, 1.3, 3.7, 6.5          # half length, half width, body bottom, window sill, roof
    # floor, roof, roof rack + route board
    st.box(floor, (2 * L - 0.4, 2 * W - 0.4, 0.4), (0, 0, Z0 + 0.2), bevel=0.02)
    st.box(roof, (2 * L + 0.1, 2 * W + 0.1, 0.4), (0, 0, ZT + 0.18), bevel=0.14)
    for y in (-W + 0.35, W - 0.35): st.box(trim, (2 * L - 2.2, 0.14, 0.14), (-0.8, y, ZT + 0.62), bevel=0.02)
    for x in (-4.8, -2.0, 0.8):
        st.box(trim, (0.14, 2 * W - 0.5, 0.14), (x, 0, ZT + 0.62), bevel=0.02)
        for y in (-W + 0.35, W - 0.35): st.box(trim, (0.14, 0.14, 0.42), (x, y, ZT + 0.45), bevel=0.02)
    st.box(trim, (0.34, 3.9, 0.95), (L - 0.55, 0, ZT + 0.85), bevel=0.06)
    st.box(board, (0.06, 3.6, 0.7), (L - 0.36, 0, ZT + 0.85), bevel=0.0)
    st.box(trim, (0.5, 0.6, 0.18), (-1.0, 0, ZT + 0.45), bevel=0.05)          # roof vent
    # ---- sides
    pane = [(-5.5, -3.5), (-3.2, -1.2), (-0.9, 1.1)]       # passenger windows (right side, -Y)
    for sy in (-1, 1):
        y = sy * (W - 0.12)
        if sy < 0:
            lows = [(-L, L)]
            wins = pane + [(1.4, 2.9)]                         # + window over the rear of the driver door gap
            posts = [(-L, -5.5), (-3.5, -3.2), (-1.2, -0.9), (1.1, 1.4), (2.9, 3.2), (5.0, L)]
            # driver door: hinged, its window open (dark), vent window at the front
            st.box(trim, (0.06, 0.08, ZT - Z0 - 0.4), (3.2, y - 0.14, (Z0 + ZT) / 2), bevel=0.0)
            st.box(trim, (0.06, 0.08, ZT - Z0 - 0.4), (5.0, y - 0.14, (Z0 + ZT) / 2), bevel=0.0)
            st.box(chrome, (0.4, 0.1, 0.1), (3.6, y - 0.16, ZW - 0.5), bevel=0.02)  # handle
            st.box(glass, (0.7, 0.06, ZT - ZW - 0.5), (4.6, y, (ZW + ZT) / 2 - 0.2), bevel=0.0)
            st.box(trim, (0.08, 0.1, ZT - ZW - 0.4), (4.2, y - 0.02, (ZW + ZT) / 2 - 0.2), bevel=0.0)
        else:
            door = (-0.6, 2.6)                                 # the open sliding door (left side)
            lows = [(-L, door[0]), (door[1], L)]
            wins = [(-5.5, -3.5), (-3.2, -0.9), (2.9, 4.9)]
            posts = [(-L, -5.5), (-3.5, -3.2), (-0.9, -0.6), (2.6, 2.9), (4.9, L)]
            st.box(paint, (door[1] - door[0], 0.2, ZT - Z0 - 0.2), (door[0] - 1.7, y + 0.28, (Z0 + ZT) / 2), bevel=0.06)  # slid back
            st.box(trim, (door[1] - door[0], 0.3, 0.2), ((door[0] + door[1]) / 2, y, Z0 - 0.15), bevel=0.04)          # step
            st.box(trim, (door[1] - door[0] + 2.0, 0.08, 0.1), ((door[0] + door[1]) / 2 - 1.0, y + 0.18, ZT - 0.25), bevel=0.0)  # rail
        for a, b in lows:
            st.box(paint, (b - a, 0.24, ZW - Z0), ((a + b) / 2, y, (Z0 + ZW) / 2), bevel=0.06)
            st.box(stripe, (b - a, 0.3, 0.42), ((a + b) / 2, y, ZW - 0.75), bevel=0.04)
            st.box(redline, (b - a, 0.31, 0.1), ((a + b) / 2, y, ZW - 1.06), bevel=0.0)
            st.box(skirt, (b - a, 0.3, 0.75), ((a + b) / 2, y, Z0 + 0.36), bevel=0.04)
            st.box(trim, (b - a, 0.32, 0.12), ((a + b) / 2, y, ZW - 0.02), bevel=0.02)
        for a, b in posts: st.box(paint, (b - a, 0.24, ZT - ZW), ((a + b) / 2, y, (ZW + ZT) / 2), bevel=0.04)
        st.box(paint, (2 * L, 0.24, 0.28), (0, y, ZT - 0.12), bevel=0.04)
        for a, b in wins:
            st.box(glass, (b - a, 0.06, ZT - ZW - 0.32), ((a + b) / 2, y, (ZW + ZT) / 2 - 0.16), bevel=0.0)
            st.box(trim, (0.06, 0.1, ZT - ZW - 0.32), ((a + b) / 2, y, (ZW + ZT) / 2 - 0.16), bevel=0.0)   # slider frame
        for (x, z, w, h) in ((-4.6, Z0 + 0.9, 1.0, 0.55), (1.6, Z0 + 0.8, 0.8, 0.5), (-1.8, ZW - 0.3, 0.6, 0.3), (5.3, Z0 + 1.2, 0.5, 0.6)):
            st.box(rust, (w, 0.33, h), (x, y, z), bevel=0.12)
        for x in (-4.5, 3.4):
            st.box(mud, (2.6, 0.33, 0.5), (x + 0.2, y, Z0 + 0.25), bevel=0.15)
            st.box(black, (0.12, 0.6, 0.8), (x - 1.5, y * 0.96, Z0 - 0.15), bevel=0.04)        # mud flap
    # ---- rear: back door with a window, vertical tail lights, bumper
    st.box(paint, (0.3, 2 * W, ZT - Z0), (-L + 0.15, 0, (Z0 + ZT) / 2), bevel=0.08)
    st.box(glass, (0.06, 2 * W - 1.2, 1.6), (-L - 0.02, 0, ZT - 1.4), bevel=0.0)
    for y in (-W + 0.35, W - 0.35): st.box(tail, (0.12, 0.42, 1.1), (-L - 0.04, y, Z0 + 1.5), bevel=0.04)
    st.box(black, (0.45, 2 * W + 0.2, 0.42), (-L - 0.12, 0, Z0 + 0.2), bevel=0.1)
    # ---- front: flat cab-over face, raked windshield, square headlights, slatted grille, bumper + plate
    st.box(paint, (0.6, 2 * W, ZW + 0.2 - Z0), (L - 0.3, 0, (Z0 + ZW + 0.2) / 2), bevel=0.22)
    st.box(stripe, (0.66, 2 * W + 0.04, 0.42), (L - 0.3, 0, ZW - 0.75), bevel=0.04)
    st.box(redline, (0.67, 2 * W + 0.05, 0.1), (L - 0.3, 0, ZW - 1.06), bevel=0.0)
    st.box(black, (0.12, 1.9, 0.62), (L + 0.02, 0, 2.5), bevel=0.04)
    for z in (2.32, 2.5, 2.68): st.box(chrome, (0.06, 1.8, 0.07), (L + 0.08, 0, z), bevel=0.0)
    st.box(chrome, (0.07, 0.5, 0.2), (L + 0.1, 0, 2.95), bevel=0.02)      # badge (blank)
    for sy in (-1, 1):
        st.box(chrome, (0.12, 1.08, 0.68), (L + 0.02, sy * 1.6, 2.55), bevel=0.06)
        st.box(head, (0.1, 0.9, 0.52), (L + 0.08, sy * 1.6, 2.55), bevel=0.04)
        st.box(amber, (0.1, 0.36, 0.3), (L + 0.04, sy * 2.28, 2.55), bevel=0.04)
    st.box(black, (0.48, 2 * W + 0.3, 0.48), (L + 0.12, 0, Z0 + 0.25), bevel=0.12)
    st.box(plate_rim, (0.06, 1.62, 0.5), (L + 0.38, 0, Z0 + 0.27), bevel=0.02)
    st.box(plate, (0.06, 1.5, 0.4), (L + 0.41, 0, Z0 + 0.27), bevel=0.02)
    for sy in (-1, 1): st.box(mud, (0.62, 1.0, 0.3), (L - 0.3, sy * 1.6, Z0 + 0.15), bevel=0.1)
    # raked windshield + A-pillars + wipers
    rake = 14
    st.box(wind, (0.06, 2 * W - 0.4, ZT - ZW - 0.1), (L - 0.28, 0, (ZW + ZT) / 2), rot=(0, -rake, 0), bevel=0.0)
    for sy in (-1, 1): st.box(paint, (0.26, 0.24, ZT - ZW + 0.1), (L - 0.3, sy * (W - 0.12), (ZW + ZT) / 2), rot=(0, -rake, 0), bevel=0.04)
    st.box(paint, (0.3, 2 * W, 0.24), (L - 0.55, 0, ZT - 0.08), bevel=0.05)
    for y, a in ((-0.6, 28), (1.2, 22)): st.box(black, (0.06, 1.4, 0.07), (L + 0.06, y, ZW + 0.25), rot=(a, 0, 0), bevel=0.0)
    for sy in (-1, 1):   # mirrors on arms
        st.box(black, (0.1, 0.6, 0.1), (L - 0.3, sy * (W + 0.25), ZW + 0.3), bevel=0.02)
        st.box(black, (0.18, 0.32, 0.55), (L - 0.3, sy * (W + 0.55), ZW + 0.55), bevel=0.06)
        st.box(chrome, (0.04, 0.26, 0.48), (L - 0.4, sy * (W + 0.55), ZW + 0.55), bevel=0.0)
    # ---- wheels (small 13-inch, deep arches)
    for x in (-3.9, 3.5):
        for sy in (-1, 1):
            y = sy * (W - 0.25)
            st.cyl(tyre, 1.0, 0.75, (x, y, 1.0), rot=(90, 0, 0), n=24)
            st.cyl(rim, 0.5, 0.8, (x, y, 1.0), rot=(90, 0, 0), n=16)
            st.cyl(black, 0.16, 0.84, (x, y, 1.0), rot=(90, 0, 0), n=10)
            st.box(black, (2.5, 0.3, 0.9), (x, sy * (W - 0.08), Z0 + 0.4), bevel=0.25)
    # ---- interior: benches facing each other, front seats, dashboard, ceiling tube, hanging charm
    for sy in (-1, 1):
        st.box(seat, (6.4, 1.1, 0.38), (-2.4, sy * 1.6, 2.6), bevel=0.12)
        st.box(seat, (6.4, 0.3, 1.2), (-2.4, sy * 2.1, 3.35), bevel=0.1)
        st.box(inner, (2 * L - 0.6, 0.06, ZT - ZW), (0, sy * (W - 0.27), (ZW + ZT) / 2), bevel=0.0)
    for y in (-1.15, 1.15):
        st.box(seat, (1.3, 1.5, 0.38), (3.35, y, 2.8), bevel=0.12)
        st.box(seat, (0.3, 1.5, 1.7), (2.65, y, 3.75), bevel=0.1)
    st.box(dash, (0.9, 2 * W - 0.6, 0.8), (5.25, 0, 3.75), bevel=0.1)
    st.cyl(black, 0.5, 0.1, (4.6, -1.15, 4.35), rot=(0, 60, 0), n=20)
    st.box(tube, (3.6, 0.22, 0.12), (-2.0, 0, ZT - 0.08), bevel=0.03)
    st.cyl(black, 0.02, 0.9, (5.1, 0.3, 5.6), n=6); st.ball(M("ak_charm", (200, 30, 40), rough=0.4), 0.18, (5.1, 0.3, 5.1))
    st.done("ak")
    return L, W


# ---------------------------------------------------------------- the pocong (faces -Y before yaw)
def pocong(name, coll, s=1.0):
    """A pocong: a dirty burial shroud tied at the top of the head, the neck and the feet, the cloth tails of the top
    knot sticking up; a pale grey-green dead face in an oval opening, sunken black eye sockets with small glowing
    eyes, cotton in the nostrils, a slack open mouth."""
    root = E.empty(name, coll)
    cloth = M("pc_cloth", (206, 202, 186), rough=0.95, tex="fabric", ts=0.6, emit=(180, 196, 214), emit_k=0.05)
    dirty = M("pc_dirty", (150, 138, 116), rough=1.0, tex="noise", ts=2.5, amt=0.5)
    mudm = M("pc_mud", (78, 62, 48), rough=1.0, tex="noise", ts=3.0, amt=0.5)
    tie = M("pc_tie", (176, 168, 146), rough=0.95, tex="fabric", ts=1.0)
    skin = M("pc_skin", (150, 158, 146), rough=0.75, tex="noise", ts=3.5, amt=0.35)
    sunk = M("pc_sunk", (64, 66, 64), rough=0.85, tex="noise", ts=3.0, amt=0.4)
    hole = M("pc_hole", (8, 6, 8), rough=1.0)
    eyeg = M("pc_eye", (255, 236, 220), emit=(255, 230, 210), emit_k=6.0)
    cotton = M("pc_cotton", (246, 246, 242), rough=0.95, tex="fabric", ts=2.0)
    lip = M("pc_lip", (96, 86, 92), rough=0.7)
    ms = {k: Mesher() for k in ("cl", "dt", "md", "ti", "sk", "su", "ho", "ey", "co", "li")}
    cl = ms["cl"]
    cl.blob(1.0, (0, 0, 1.25), (0.58, 0.52, 1.3), sub=3)        # the bound feet
    cl.blob(1.0, (0, 0, 3.0), (0.9, 0.8, 1.9), sub=3)          # body
    cl.blob(1.0, (0, 0.05, 4.5), (1.02, 0.86, 0.85), sub=3)    # hunched shoulders
    cl.blob(1.0, (0, -0.06, 5.55), (0.74, 0.72, 0.86), sub=3)  # head
    cl.blob(0.4, (0, 0.0, 6.45), (0.9, 0.85, 0.8), sub=2)      # top knot
    for ang, lean in ((-30, 24), (35, -26), (0, 8)):           # the knot's cloth tails flaring up
        cl.blob(0.22, (0.22 * math.sin(math.radians(ang)) * 2, 0.0, 6.95), (0.7, 0.5, 2.0), sub=2, rot=(0, lean, ang))
    # folds: shallow wraps hugging the body (flattened, so they read as cloth layers, not bumps)
    for z, r, sc in ((1.75, 0.6, 0.56), (2.55, 0.86, 0.84), (3.35, 0.9, 0.86), (4.05, 0.93, 0.84)):
        cl.blob(1.0, (0.02, 0.0, z), (r, sc, 0.22), sub=3, rot=(0, 6 if z > 3 else -5, 0))
    # dirt: soft stains lying on the cloth
    dt = ms["dt"]
    for (x, y, z, sx, sz) in ((0.32, -0.74, 2.5, 0.42, 0.62), (-0.42, -0.7, 3.5, 0.36, 0.48), (0.15, -0.6, 1.4, 0.36, 0.44)):
        dt.blob(0.5, (x, y, z), (sx, 0.12, sz), sub=2)
    ms["md"].blob(1.0, (0, 0, 0.45), (0.66, 0.6, 0.45), sub=2)
    # three ties: feet, neck, top of the head
    ti = ms["ti"]
    for z, r in ((0.95, 0.56), (4.95, 0.66), (6.18, 0.44)):
        ti.cyl(r, 0.16, (0, 0, z), n=28)
        ti.blob(0.16, (0.0, -r - 0.05, z), (1.4, 0.8, 1.0), sub=1)            # the knot
    # the face in its opening
    ms["su"].blob(0.56, (0, -0.52, 5.52), (0.9, 0.5, 1.12), sub=2)            # shadowed opening
    sk = ms["sk"]
    sk.blob(0.48, (0, -0.6, 5.5), (0.92, 0.48, 1.12), sub=3)                  # the dead face
    sk.blob(0.1, (0, -0.86, 5.46), (0.8, 1.2, 1.3), sub=1)                    # nose
    for sx in (-1, 1):
        ms["su"].blob(0.15, (sx * 0.27, -0.78, 5.26), (1.0, 0.5, 1.4), sub=1)  # sunken cheeks
        ms["ho"].blob(0.15, (sx * 0.19, -0.86, 5.7), (1.15, 0.55, 1.05), sub=2)  # black eye sockets
        ms["ey"].ball(0.045, (sx * 0.19, -0.97, 5.68))                          # small glowing eyes
        ms["co"].blob(0.07, (sx * 0.05, -0.93, 5.32), (1.0, 1.0, 0.9), sub=1)   # cotton in the nostrils
    ms["ho"].blob(0.11, (0, -0.84, 5.1), (1.25, 0.5, 1.0), sub=1)             # slack open mouth
    ms["li"].blob(0.12, (0, -0.83, 5.01), (1.25, 0.5, 0.35), sub=1)
    mats = {"cl": cloth, "dt": dirty, "md": mudm, "ti": tie, "sk": skin, "su": sunk, "ho": hole, "ey": eyeg, "co": cotton, "li": lip}
    for k, m in ms.items():
        if m.v: m.make(f"{name}_{k}", mats[k], coll, True, root)
    root.scale = (s,) * 3
    return root


def build():
    scn = E.new_scene(1920, 1080, 30, SAMPLES)
    fog(0.011)
    c = E.coll("ak_set"); st = Static(c); rnd = random.Random(5)
    # ---- the road: asphalt strips along the winding centre line, edge + centre lines, dirt shoulders
    asphalt = M("ak_asphalt", (46, 46, 52), rough=0.85, tex="asphalt", ts=0.6)
    line = M("ak_line", (196, 186, 150), rough=0.7, tex="noise", ts=3, amt=0.5)
    dirt = M("ak_dirt", (74, 62, 50), rough=0.95, tex="noise", ts=0.8)
    for x0 in range(-320, 120, 4):
        x1 = x0 + 4; y0, y1 = road_y(x0), road_y(x1); ang = math.degrees(math.atan2(y1 - y0, 4)); xm, ym = x0 + 2, (y0 + y1) / 2
        st.box(asphalt, (4.4, 14, 0.3), (xm, ym, 0.0), rot=(0, 0, ang), bevel=0)
        st.box(dirt, (4.4, 6, 0.3), (xm - math.sin(math.radians(ang)) * -10, ym - 10 * math.cos(math.radians(ang)), -0.05), rot=(0, 0, ang), bevel=0)
        if x0 % 12 == 0: st.box(line, (2.6, 0.22, 0.05), (xm, ym, 0.17), rot=(0, 0, ang), bevel=0)
        for side in (-1, 1): st.box(line, (4.4, 0.2, 0.05), (xm - math.sin(math.radians(ang)) * side * 6.4, ym + side * 6.4 * math.cos(math.radians(ang)), 0.17), rot=(0, 0, ang), bevel=0)
    # ---- guardrail on the ravine edge, with a broken, bent gap near the pocong
    post = M("ak_post", (120, 120, 124), rough=0.6, tex="noise", ts=3); railm = M("ak_rail", (150, 152, 158), rough=0.35, spec=0.8, tex="noise", ts=2, amt=0.3)
    stripe = M("ak_post_stripe", (230, 230, 230), rough=0.5)
    for x0 in range(-200, 110, 4):
        y = road_y(x0) + RAIL_Y; y1 = road_y(x0 + 4) + RAIL_Y; ang = math.degrees(math.atan2(y1 - y, 4))
        if 20 <= x0 < 30: continue
        st.box(post, (0.3, 0.3, 2.2), (x0, y, 1.0), bevel=0.04); st.box(stripe, (0.32, 0.32, 0.3), (x0, y, 1.8), bevel=0.02)
        st.box(railm, (4.1, 0.16, 0.6), (x0 + 2, (y + y1) / 2, 1.6), rot=(0, 0, ang), bevel=0.04)
    st.box(railm, (4.0, 0.16, 0.6), (31.5, RAIL_Y + 1.2, 0.9), rot=(18, -14, 32), bevel=0.04)   # a bent piece hanging over the edge
    st.box(post, (0.3, 0.3, 2.2), (30.0, RAIL_Y + 0.2, 0.7), rot=(0, 24, 0), bevel=0.04)
    # ---- the ravine: nothing under the edge for a long drop, a dark jungle floor far below
    below = M("ak_below", (14, 22, 18), rough=1.0, tex="grass", ts=0.2)
    st.box(dirt, (420, 4, 40), (-100, RAIL_Y + 2.5, -20), bevel=0)
    st.box(below, (900, 900, 2), (0, 470, -90), bevel=0)
    leaves = [M(f"ak_leaf{i}", col, rough=0.9, tex="noise", ts=2.2, amt=0.4) for i, col in enumerate(((20, 44, 30), (28, 56, 34), (16, 36, 28)))]
    trunk = M("ak_trunk", (50, 40, 34), rough=0.9, tex="noise")
    for k in range(160):   # treetops of the ravine below
        x = rnd.uniform(-300, 260); y = rnd.uniform(30, 420); s = rnd.uniform(6, 14)
        st.blob(leaves[k % 3], s, (x, y, -86 + s * 0.6), (1.2, 1.2, 0.8), sub=1)
    # ---- the jungle hillside on the -Y side, and the trees along the road
    hill = M("ak_hill", (24, 38, 28), rough=1.0, tex="grass", ts=0.25)
    for x in range(-320, 140, 40):
        st.blob(hill, 1.0, (x, road_y(x) - 60, -10), (34, 46, 44 + (x * 7 % 30)), sub=2)
    for k in range(150):
        x = rnd.uniform(-300, 110); y = road_y(x) - rnd.uniform(11, 60); s = rnd.uniform(0.8, 1.5)
        hgt = 14 * s; st.box(trunk, (0.9 * s, 0.9 * s, hgt), (x, y, hgt / 2), bevel=0.1)
        for j in range(3):
            st.blob(leaves[(k + j) % 3], 4.2 * s, (x + rnd.uniform(-2, 2), y + rnd.uniform(-2, 2), hgt + j * 2.2 * s), (1.3, 1.3, 0.75), sub=1)
        if k % 3 == 0:   # banana-like fans
            for q in range(5):
                a = q * 72 + k
                st.box(leaves[1], (5.0 * s, 1.2 * s, 0.15), (x + math.cos(math.radians(a)) * 2.5 * s, y + math.sin(math.radians(a)) * 2.5 * s, hgt * 0.55), rot=(0, -25, a), bevel=0.05)
    # ---- far mountains on the ravine side and behind
    mtn = [M("ak_mtn0", (26, 32, 50), rough=1.0), M("ak_mtn1", (18, 22, 38), rough=1.0)]
    for k in range(10):
        st.blob(mtn[k % 2], 1.0, (-500 + k * 140, 620 + (k % 3) * 70, -40), (150, 110, 170 + (k * 41) % 120), sub=2)
    for k in range(6):
        st.blob(mtn[1], 1.0, (-760 - (k % 2) * 80, -300 + k * 160, -40), (110, 140, 180 + (k * 37) % 90), sub=2)
    st.done("ak_set")
    # ---- moon behind the fog
    moon = M("ak_moon", (240, 240, 226), emit=(235, 240, 255), emit_k=9.0)
    part("ak_moonball", moon, c, ball=34.0, loc=(-900, -20, 190)).visible_shadow = False

    # ---- the angkot, its lights and its passengers
    ca = E.coll("angkot"); L, W = angkot(ca)
    for y in (-1.75, 1.75):
        spot(f"ak_beam{y}", ca, (L + 0.3, y, 2.75), (0, -86, 0), (255, 236, 196), 14000, size=46, blend=0.55)
    E.point_light("ak_inside", ca, (-1.0, 0, 5.9), (200, 236, 140), 900, radius=1.5)
    E.point_light("ak_inside2", ca, (3.2, 0, 5.6), (200, 236, 140), 260, radius=0.8)
    E.point_light("ak_tailglow", ca, (-L - 1.0, 0, 2.6), (255, 40, 30), 220, radius=0.6, shadow=False)
    drv = person("drv", (70, 96, 150), (40, 40, 48), (196, 150, 110), "buzz", (26, 22, 20), scale=0.86)
    pas = person("pas", (196, 120, 60), (60, 50, 44), (226, 182, 150), "pony", (40, 28, 26), scale=0.82)
    for p, (x, y, yaw) in ((drv, (3.2, -0.55, 90)), (pas, (-3.6, 1.45, 0))):
        s = p.scale; p.at(x, y, 3.15 - 2.0 * s, yaw=yaw); p.face("scared"); p.pose(head=(4, 0, 0), aL=(62, -8), aR=(62, -8), lL=88, lR=88)
    pas.pose(head=(0, -34, 6), aL=(70, 20), aR=(70, -10), lL=88, lR=88)   # looking out of the window, hands up
    # ---- rim + key lights for the pictures
    cl = E.coll("ak_lights")
    E.point_light("rim_moon", cl, (-40, 60, 40), (150, 170, 240), 60000, radius=10.0, shadow=False)
    cp = E.coll("pocong"); pc = pocong("pc", cp, 1.0)
    pc_key = E.point_light("pc_key", cp, (0, 0, 0), (150, 200, 170), 300, radius=1.0, shadow=False)
    front = E.point_light("ak_front_fill", cl, (0, 0, 0), (130, 160, 220), 4200, radius=4.0, shadow=False)
    return scn, pc, pc_key, front


def render(scn, name, w, h, cam_pos, target, fov):
    scn.render.resolution_x, scn.render.resolution_y = w, h; scn.render.resolution_percentage = SCALE
    scn.render.image_settings.file_format = "PNG"
    E.cam(cam_pos, target, fov)
    scn.render.filepath = os.path.join(OUT, f"angkot_{name}.png"); bpy.ops.render.render(write_still=True)
    print("[art] wrote", scn.render.filepath, flush=True)


def yaw_to(dx, dy): return math.degrees(math.atan2(dx, -dy))


scn, pc, pc_key, front = build()
for cc in E.G.colls.values(): cc.hide_render = False
E.mood("angkot_fog")
scn.render.resolution_percentage = 10; E.cam((40, -4, 3), (0, 0, 3), 30)
scn.render.filepath = os.path.join(OUT, "_warm.png"); bpy.ops.render.render(write_still=True); bpy.ops.render.render(write_still=True)

if "banner" in ONLY:
    cam_pos = (30.0, -9.0, 2.2)
    px, py = 12.5, 5.0
    front.location = (20.0, -6.0, 6.0)
    pc.location = (px, py, 0.2); pc.rotation_euler = (D(-5), D(4), D(yaw_to(cam_pos[0] - px, cam_pos[1] - py)))
    pc_key.location = (px + 3.0, py - 3.0, 5.2)
    render(scn, "banner", 1920, 1080, cam_pos, (3.0, 1.4, 3.6), 30)

if "icon" in ONLY:
    cam_pos = (17.0, -7.5, 2.0)
    # the pocong stands right by the angkot's front corner, looking at us
    px, py = 8.2, -6.6
    pc.location = (px, py, 0.15); pc.scale = (0.86,) * 3
    pc.rotation_euler = (D(-6), D(-3), D(yaw_to(cam_pos[0] - px, cam_pos[1] - py)))
    pc_key.location = (px + 3.0, py - 2.5, 5.4)
    front.location = (14.0, -10.0, 6.0)
    render(scn, "icon", 1024, 1024, cam_pos, (3.4, -1.9, 3.7), 44)
