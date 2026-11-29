"""A sunny summer suburb set: a street with a yellow centre line, sidewalks, pastel houses with gable roofs, white
picket fences, mailboxes, palm trees, backyard pools, and a town square with a white town hall (columns + dome)
and a podium. Bright and saturated for the bright style. Nothing here is story-specific.

    import rt_suburb as SB
    sub = SB.Suburb()           # collection "suburb"
    E.mood("summer")            # hot blue-sky noon; "summer_storm" = the same street under a grey snow sky

Layout: street along X for |y| < 5 (z 0.05), sidewalks |y| 6..9 (z 0.3), fences at |y| = 10.5, houses at |y| 14..26
every 24 m from x -100 to 260 (house fronts face the street). Town square: plaza around (TOWN_X, 0) with the
town hall at y = +26 facing -Y and the podium at (TOWN_X, 14). Keep cameras inside |y| < 12 when below 12 m."""
import math, random
import rt_engine as E
from rt_engine import M, Static, part

E.MOODS["summer"] = ((196, 230, 255), (30, 126, 250), 1.2, (255, 242, 222), 0.62, 5.8, (255, 242, 214), (62, 200), 0.3, (210, 225, 255))
E.MOODS["summer_storm"] = ((210, 216, 228), (130, 140, 160), 1.0, (220, 228, 240), 0.72, 1.8, (230, 236, 250), (50, 200), 0.45, (220, 228, 245))

PY = 0.3   # sidewalk top
TOWN_X = -150.0
HOUSE_COLS = [(250, 196, 200), (190, 226, 240), (250, 232, 170), (200, 236, 200), (230, 210, 250), (250, 214, 180)]
ROOF_COLS = [(200, 80, 80), (70, 110, 170), (120, 90, 70), (60, 140, 120), (150, 90, 170)]


class Suburb:
    def __init__(self, seed=8):
        rnd = random.Random(seed); c = E.coll("suburb"); self.c = c; st = Static(c)
        lawn = M("sb_lawn", (110, 196, 90), rough=0.95, tex="grass", ts=0.25)
        road = M("sb_road", (78, 80, 88), rough=0.8, tex="asphalt"); walk = M("sb_walk", (226, 222, 214), rough=0.8, tex="tiles", ts=0.7)
        yel = M("sb_yellow", (250, 210, 50), rough=0.6); curb = M("sb_curb", (240, 238, 232), rough=0.6)
        st.box(lawn, (2000, 1400, 1), (100, 0, -0.5), bevel=0)
        st.box(road, (900, 10, 0.1), (100, 0, 0.05), bevel=0)
        for x in range(-340, 540, 8): st.box(yel, (4.0, 0.3, 0.04), (x, 0, 0.11), bevel=0)
        for sy in (-1, 1):
            st.box(walk, (900, 4, PY), (100, sy * 7.5, PY / 2), bevel=0)
            st.box(curb, (900, 0.4, PY + 0.05), (100, sy * 5.4, (PY + 0.05) / 2), bevel=0.03)
        fence = M("sb_fence", (252, 252, 250), rough=0.5)
        trunk = M("sb_palm", (170, 130, 90), rough=0.9, tex="noise"); frond = M("sb_frond", (70, 170, 80), rough=0.8, tex="noise", ts=2.0)
        door_m = [M(f"sb_door{i}", col, rough=0.5, tex="planks") for i, col in enumerate(((180, 60, 60), (60, 90, 150), (250, 250, 250)))]
        win = M("sb_win", (170, 214, 245), rough=0.08, spec=0.9, emit=(220, 240, 255), emit_k=0.25)
        pool = M("sb_pool", (60, 200, 240), rough=0.05, spec=1.0, emit=(80, 210, 250), emit_k=0.15)
        mail = M("sb_mail", (60, 90, 180), rough=0.4); post = M("sb_post", (250, 250, 250), rough=0.6)
        self.houses = []
        for sy in (-1, 1):
            for k, x in enumerate(range(-100, 270, 24)):
                if abs(x - TOWN_X) < 40: continue
                xx = x + (6 if sy > 0 else 0); col = HOUSE_COLS[(k + (sy > 0) * 2) % len(HOUSE_COLS)]
                wall = M(f"sb_wall{col[0]}_{col[1]}", col, rough=0.8, tex="siding", ts=0.5)
                rc = ROOF_COLS[(k * 3 + (sy > 0)) % len(ROOF_COLS)]; roof = M(f"sb_roof{rc[0]}", rc, rough=0.8, tex="shingle", ts=0.6)
                yc = sy * 20.0; st.box(wall, (13, 10, 7), (xx, yc, 3.5), bevel=0.1)
                st.prism(roof, 14.4, 11.4, 4.2, (xx, yc, 9.1), (0, 0, 0 if sy < 0 else 180))
                fy = yc - sy * 5.05
                st.box(door_m[k % 3], (2.2, 0.3, 4.2), (xx - 2.5, fy, 2.1), bevel=0.05)
                for dx in (1.2, 4.2): st.box(win, (2.2, 0.3, 2.0), (xx + dx, fy, 4.2), bevel=0.05)
                st.box(M("sb_garage", (236, 236, 232), rough=0.6, tex="siding"), (6, 0.3, 4.4), (xx + 9.0, yc - sy * 3.0, 2.2), bevel=0.05)
                st.box(M("sb_garwall", col, rough=0.8, tex="siding"), (7, 6, 5), (xx + 9.0, yc, 2.5), bevel=0.08)
                st.box(walk, (2.6, 5.0, 0.32), (xx - 2.5, sy * 12.0, 0.16), bevel=0)   # front path
                for fx in range(-7, 13, 1):   # picket fence with a gap for the path
                    if -4 <= fx <= -1: continue
                    st.box(fence, (0.22, 0.12, 1.4), (xx + fx, sy * 10.5, 0.7), bevel=0.03)
                st.box(fence, (20, 0.12, 0.18), (xx + 2.5, sy * 10.5, 1.0), bevel=0.02)
                st.box(post, (0.2, 0.2, 1.6), (xx - 5.2, sy * 9.6, 0.8), bevel=0.02); st.box(mail, (0.8, 1.1, 0.7), (xx - 5.2, sy * 9.6, 1.8), bevel=0.15)
                if k % 2 == 0:   # palm in the front yard
                    px, py = xx + 6.5, sy * 12.8; s = rnd.uniform(0.9, 1.2)
                    st.box(trunk, (0.7, 0.7, 11 * s), (px, py, 5.5 * s), rot=(0, 5, 0), bevel=0.12)
                    for j in range(7):
                        a = j * 51; st.box(frond, (5.0, 1.2, 0.25), (px + 0.5 + 2.3 * math.cos(math.radians(a)), py + 2.3 * math.sin(math.radians(a)), 11.0 * s), rot=(0, 20, a), bevel=0.08)
                if k % 3 == 1: st.box(pool, (8, 5, 0.3), (xx, sy * 30.5, 0.15), bevel=0.2)
                self.houses.append((xx, yc, sy))
        # town square
        tx = TOWN_X; plaza = M("sb_plaza", (236, 226, 206), rough=0.7, tex="tiles", ts=1.0)
        st.box(plaza, (60, 40, 0.35), (tx, 25, 0.17), bevel=0)
        hall = M("sb_hall", (250, 248, 240), rough=0.5, tex="noise", ts=3.0); gold = M("sb_gold", (236, 190, 70), rough=0.25, spec=1.0)
        st.box(hall, (34, 14, 12), (tx, 34, 6), bevel=0.15); st.box(hall, (38, 18, 1.2), (tx, 32, 12.6), bevel=0.1)
        for k in range(8): st.cyl(hall, 0.8, 11, (tx - 14 + k * 4, 25.6, 5.8), n=14)
        st.blob(M("sb_dome", (120, 190, 230), rough=0.3, spec=0.8), 7.0, (tx, 34, 14), (1, 1, 0.9), sub=2)
        st.cyl(gold, 0.3, 4, (tx, 34, 22.5), n=8)
        for k in range(3): st.box(hall, (30 - k * 3, 2.0, 0.6), (tx, 23.6 - k * 1.2, 0.4 + k * 0.6), bevel=0.05)
        st.box(M("sb_podium", (120, 70, 50), rough=0.6, tex="planks"), (2.4, 1.4, 2.6), (tx, 14.0, 1.6), bevel=0.08)
        st.box(gold, (1.0, 0.1, 0.8), (tx, 13.28, 2.2), bevel=0.04)
        st.done("suburb")
