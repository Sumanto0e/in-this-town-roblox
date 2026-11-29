"""A carnival / amusement-park set in warm golden-hour light: a big Ferris wheel and a carousel that really turn,
striped circus tents, food stalls with awnings, string lights between poles, trees and a fence round the park.
Nothing here is story-specific.

    import rt_carnival as CV
    park = CV.Carnival()        # collections "carnival" (static) and "carnival_rides" (the moving parts)
    E.mood("golden")            # warm late afternoon; "stratos" = high up, deep blue; "space" = black with stars lit
    park.spin(t)                # turn the Ferris wheel and the carousel to time t (call once per frame)

Layout: main walkway along X for |y| < 6 (x -80..120, top z 0.2); stalls and tents at |y| 10..20; Ferris wheel
centred at WHEEL (axis along Y, so it faces a camera on the walkway); carousel at CAROUSEL. Cameras on the walkway
(|y| < 7) see everything without hitting a stall."""
import math, random
import rt_engine as E
from rt_engine import M, Mesher, Static, part

E.MOODS["golden"] = ((255, 198, 150), (88, 150, 240), 1.1, (255, 228, 204), 0.56, 4.4, (255, 212, 160), (18, 250), 0.34, (230, 200, 240))
E.MOODS["stratos"] = ((140, 170, 240), (18, 40, 130), 1.0, (210, 220, 255), 0.5, 4.0, (255, 230, 200), (25, 250), 0.3, (200, 210, 255))
E.MOODS["space"] = ((30, 40, 90), (2, 3, 12), 1.0, (160, 170, 230), 0.32, 3.0, (255, 240, 220), (30, 250), 0.2, (150, 160, 230))

WZ = 0.2
WHEEL = (30.0, 34.0, 26.0)      # centre of the Ferris wheel (x, y, z)
CAROUSEL = (-34.0, 18.0)
STRIPES = [((240, 60, 70), (255, 250, 240)), ((60, 120, 220), (255, 250, 240)), ((250, 190, 50), (230, 70, 120)), ((80, 190, 140), (255, 250, 240))]


class Carnival:
    def __init__(self, seed=4):
        rnd = random.Random(seed); c = E.coll("carnival"); self.c = c; st = Static(c)
        grass = M("cv_grass", (120, 190, 90), rough=0.95, tex="grass", ts=0.25)
        pave = M("cv_pave", (222, 200, 176), rough=0.8, tex="tiles", ts=0.6)
        st.box(grass, (2000, 1400, 1), (0, 0, -0.5), bevel=0)
        st.box(pave, (220, 14, WZ), (20, 0, WZ / 2), bevel=0)
        st.box(pave, (40, 40, WZ), (WHEEL[0], 26, WZ / 2), bevel=0); st.box(pave, (30, 30, WZ), (CAROUSEL[0], CAROUSEL[1], WZ / 2), bevel=0)
        # striped tents (cones of alternating colour wedges) and food stalls
        for k, x in enumerate(range(-80, 120, 26)):
            for sy in (-1, 1):
                if sy > 0 and (abs(x - WHEEL[0]) < 26 or abs(x - CAROUSEL[0]) < 18): continue
                a, b = STRIPES[(k + (sy > 0)) % 4]; y = sy * rnd.uniform(14, 19)
                if (k + (sy > 0)) % 2 == 0: self._tent(st, x + rnd.uniform(-3, 3), y, rnd.uniform(5, 7), a, b, k)
                else: self._stall(st, x, sy * 11.5, a, b, k, sy)
        # Ferris wheel legs (static)
        legm = M("cv_leg", (240, 240, 244), rough=0.4, spec=0.7)
        wx, wy, wz = WHEEL
        for sx in (-1, 1):
            for sy in (-1, 1): st.box(legm, (1.0, 1.0, wz + 4), (wx + sx * 9, wy + sy * 3.2, (wz + 4) / 2 - 1), rot=(0, sx * -18, 0), bevel=0.1)
        st.cyl(legm, 0.9, 8, (wx, wy, wz), rot=(90, 0, 0), n=16)
        # carousel base + pole (static)
        cx, cy = CAROUSEL
        st.cyl(M("cv_cbase", (250, 240, 220), rough=0.5), 9, 1.0, (cx, cy, 0.5), n=28)
        st.cyl(M("cv_cpole", (236, 190, 70), rough=0.25, spec=1.0), 0.8, 10, (cx, cy, 5), n=12)
        # string lights along the walkway
        pole = M("cv_pole", (90, 70, 60), rough=0.7, tex="planks"); self.bulb = M("cv_bulb", (255, 236, 180), emit=(255, 214, 140), emit_k=2.5)
        cols = [M(f"cv_bulb{i}", col, emit=col, emit_k=2.5) for i, col in enumerate(((255, 220, 140), (255, 140, 170), (140, 210, 255)))]
        for x in range(-80, 121, 20):
            for sy in (-1, 1): st.box(pole, (0.4, 0.4, 9), (x, sy * 7.5, 4.5), bevel=0.05)
            for k in range(1, 20):
                u = k / 20; sag = 1.6 * math.sin(math.pi * u)
                st.ball(cols[k % 3], 0.22, (x, -7.5 + 15 * u, 8.8 - sag))
                if x + 20 <= 120: st.ball(cols[(k + 1) % 3], 0.22, (x + 20 * u, 7.5, 8.8 - sag)); st.ball(cols[(k + 2) % 3], 0.22, (x + 20 * u, -7.5, 8.8 - sag))
        # trees and a fence round the park
        leaf = [M(f"cv_leaf{i}", col, rough=0.85, tex="noise", ts=2.0, amt=0.3) for i, col in enumerate(((90, 160, 70), (130, 180, 70)))]
        trunk = M("cv_trunk", (130, 90, 60), rough=0.9, tex="noise")
        for k in range(40):
            x = rnd.uniform(-120, 160); y = rnd.choice((-1, 1)) * rnd.uniform(24, 60)
            if abs(x - WHEEL[0]) < 16 and y > 0: continue
            s = rnd.uniform(0.9, 1.4); st.box(trunk, (0.6, 0.6, 4 * s), (x, y, 2 * s), bevel=0.08); st.blob(leaf[k % 2], 2.4 * s, (x, y, 5.0 * s), (1, 1, 0.95), sub=1)
        fence = M("cv_fence", (250, 250, 250), rough=0.5)
        for x in range(-120, 161, 3): st.box(fence, (0.25, 0.25, 1.6), (x, -64, 0.8), bevel=0.03)
        st.done("carnival")
        # moving parts
        rc = E.coll("carnival_rides"); self.rides = rc
        self.wheel = E.empty("cv_wheel", rc); self.wheel.location = WHEEL
        rim = M("cv_rim", (250, 250, 252), rough=0.35, spec=0.8); spoke = M("cv_spoke", (230, 232, 240), rough=0.4)
        R = 20.0; w = Mesher()
        for k in range(36):
            a0 = k * 10; a1 = a0 + 10; xm = R * math.cos(math.radians(a0 + 5)); zm = R * math.sin(math.radians(a0 + 5))
            for oy in (-1.6, 1.6): w.box((0.6, 0.6, 2 * R * math.sin(math.radians(5)) + 0.4), (xm, oy, zm), rot=(0, -(a0 + 5), 0), bevel=0.05)
        w.make("cv_wheel_rim", rim, rc, True, self.wheel)
        sp = Mesher()
        for k in range(12):
            a = k * 30; sp.box((0.3, 0.3, R), ((R / 2) * math.cos(math.radians(a)), 0, (R / 2) * math.sin(math.radians(a))), rot=(0, 90 - a, 0), bevel=0.03)
        sp.make("cv_wheel_sp", spoke, rc, True, self.wheel)
        lamps = Mesher()
        for k in range(36): lamps.ball(0.35, (R * math.cos(math.radians(k * 10)), -1.9, R * math.sin(math.radians(k * 10))))
        lamps.make("cv_wheel_l", cols[1], rc, False, self.wheel)
        self.gondolas = []
        for k in range(12):
            a, b = STRIPES[k % 4]; g = E.empty(f"cv_gon{k}", rc, self.wheel, (R * math.cos(math.radians(k * 30)), 0, R * math.sin(math.radians(k * 30))))
            gm = Mesher(); gm.box((2.6, 2.4, 2.2), (0, 0, -2.0), bevel=0.3); gm.make(f"cv_gon{k}_b", M(f"cv_gonm{k % 4}", a, rough=0.5), rc, True, g)
            Mesher().box((2.8, 2.6, 0.4), (0, 0, -0.6), bevel=0.15).make(f"cv_gon{k}_r", M(f"cv_gonr{k % 4}", b, rough=0.5), rc, True, g)
            self.gondolas.append(g)
        self.carousel = E.empty("cv_carousel", rc); self.carousel.location = (cx, cy, 0)
        roof = Mesher(); roof.cyl(10, 3.2, (0, 0, 11.6), n=24, r2=1.0); roof.make("cv_croof", M("cv_croofm", (240, 70, 90), rough=0.5, tex="fabric"), rc, True, self.carousel)
        trim = Mesher(); trim.cyl(10.2, 0.8, (0, 0, 9.9), n=24); trim.make("cv_ctrim", M("cv_ctrimm", (250, 220, 90), rough=0.4), rc, True, self.carousel)
        self.horses = []
        for k in range(8):
            a = math.radians(k * 45); hx, hy = 6.4 * math.cos(a), 6.4 * math.sin(a)
            h = E.empty(f"cv_horse{k}", rc, self.carousel, (hx, hy, 0))
            hm = Mesher(); hm.box((2.6, 0.8, 1.0), (0, 0, 2.6), bevel=0.2); hm.box((0.8, 0.7, 1.4), (1.3, 0, 3.4), rot=(0, -30, 0), bevel=0.15)
            for lx in (-0.9, 0.9): hm.box((0.25, 0.25, 1.4), (lx, 0, 1.6), bevel=0.05)
            hm.make(f"cv_horse{k}_m", M(f"cv_horsem{k % 3}", ((255, 250, 240), (250, 200, 210), (200, 220, 255))[k % 3], rough=0.4), rc, True, h)
            Mesher().cyl(0.12, 9.5, (0, 0, 4.9), n=8).make(f"cv_horse{k}_p", M("cv_cpole", (236, 190, 70)), rc, True, h)
            h.rotation_euler = (0, 0, a + math.pi / 2); self.horses.append(h)

    def _tent(self, st, x, y, h, a, b, k):
        ma, mb = M(f"cv_tenta{a[0]}", a, rough=0.7, tex="fabric", ts=0.8), M(f"cv_tentb{b[0]}_{b[1]}", b, rough=0.7, tex="fabric", ts=0.8)
        r = 4.4
        for j in range(12):
            ang = j * 30; (st.box(ma if j % 2 else mb, (2.4, 0.2, h), (x + r * math.cos(math.radians(ang)), y + r * math.sin(math.radians(ang)), h / 2), rot=(0, 0, ang + 90), bevel=0.03))
        st.cyl(ma, r + 0.6, 3.6, (x, y, h + 1.8), n=12, r2=0.15)
        st.ball(M("cv_flagball", (250, 220, 90)), 0.35, (x, y, h + 3.8))

    def _stall(self, st, x, y, a, b, k, sy):
        wood = M("cv_stallw", (190, 140, 96), rough=0.7, tex="planks", ts=0.4)
        st.box(wood, (7, 4, 3.2), (x, y, 1.6), bevel=0.08)
        for j in range(7):
            st.box(M(f"cv_awn{(a if j % 2 else b)[0]}", a if j % 2 else b, rough=0.7, tex="fabric"), (1.0, 4.6, 0.25), (x - 3 + j, y - sy * 0.4, 6.0), rot=(sy * 18, 0, 0), bevel=0.03)
        for dx in (-3.3, 3.3): st.box(wood, (0.3, 0.3, 6), (x + dx, y - sy * 1.8, 3), bevel=0.03)

    def spin(self, t, k=1.0):
        self.wheel.rotation_euler = (0, math.radians(-6 * t * k), 0)
        for g in self.gondolas: g.rotation_euler = (0, -self.wheel.rotation_euler[1], 0)
        self.carousel.rotation_euler = (0, 0, math.radians(30 * t * k))
        for j, h in enumerate(self.horses): h.location.z = 0.6 * math.sin(t * 3 + j)
