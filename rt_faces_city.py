"""Step 2 for the city look:  python rt_faces_city.py
Draws OUR OWN face style into build/tex/faces.png (same 4x4 layout and expression names as rt_faces.py,
so FACE_NAMES in rt_engine.py still works), plus the city's neon shop signs, the 5:59 / 6:00 clock sign
and the DAY 1,095 banner.

Face style: soft "bean" eyes (tall black capsules with two glints), small thin brows, rosy cheeks and a
small mouth. Only lines and dark fills, no skin-coloured lids, so it sits on any skin tone."""
import os, math, skia
from rt_faces import FACES, TEX, P, C

INK = skia.Color(30, 24, 34)
BLUSH = skia.Color(255, 120, 130, 120)
WHITE = skia.Color(255, 255, 255)


def bean(c, x, y, w=34, h=58, look=(0, 0), squash=1.0, glint=True):
    h = h * squash; r = skia.Rect.MakeLTRB(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    c.drawRoundRect(r, w / 2, w / 2, P(INK))
    if glint:
        gx, gy = x - w * 0.12 + look[0] * w * 0.2, y - h * 0.2 + look[1] * h * 0.1
        c.drawCircle(gx, gy, w * 0.22, P(WHITE)); c.drawCircle(x + w * 0.16, y + h * 0.18, w * 0.1, P(WHITE))


def big(c, x, y, r=46, pupil=0.2):
    c.drawCircle(x, y, r, P(WHITE)); c.drawCircle(x, y, r, P(INK, 9, False)); c.drawCircle(x, y + 3, r * pupil + 4, P(INK))


def arc(c, x, y, w, h, wd=10):
    p = skia.Path(); p.moveTo(x - w, y); p.quadTo(x, y + h, x + w, y); c.drawPath(p, P(INK, wd, False))


def line(c, x0, y0, x1, y1, wd=9): c.drawLine(x0, y0, x1, y1, P(INK, wd, False))


def blush(c, k=1.0):
    for x in (132, 380): c.drawOval(skia.Rect.MakeLTRB(x - 40, 318, x + 40, 346), P(skia.Color(255, 120, 130, int(110 * k))))


def star(c, x, y, r):
    p = skia.Path()
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.45
        (p.moveTo if i == 0 else p.lineTo)(x + math.cos(a) * rr, y + math.sin(a) * rr)
    p.close(); c.drawPath(p, P(WHITE))


def mouth_o(c, x, y, w, h):
    r = skia.Rect.MakeLTRB(x - w, y - h, x + w, y + h); c.drawOval(r, P(skia.Color(110, 34, 50))); c.drawOval(r, P(INK, 8, False))


def draw(c, name):
    L, R, EY = 186, 326, 250
    if name == "happy":
        bean(c, L, EY); bean(c, R, EY); arc(c, L, EY - 58, 24, -10, 7); arc(c, R, EY - 58, 24, -10, 7); blush(c)
        p = skia.Path(); p.moveTo(226, 352); p.quadTo(256, 392, 286, 352); p.close(); c.drawPath(p, P(skia.Color(110, 34, 50))); c.drawPath(p, P(INK, 8, False))
    elif name == "mom":      # content, eyes closed happy
        arc(c, L, EY + 8, 28, -24, 11); arc(c, R, EY + 8, 28, -24, 11); blush(c, 1.3); arc(c, 256, 356, 26, 16, 9)
    elif name == "blink":
        line(c, L - 22, EY, L + 22, EY, 11); line(c, R - 22, EY, R + 22, EY, 11); arc(c, 256, 360, 22, 10, 8)
    elif name == "scared":
        bean(c, L, EY, 26, 44); bean(c, R, EY, 26, 44); line(c, L - 30, EY - 54, L + 20, EY - 66, 7); line(c, R + 30, EY - 54, R - 20, EY - 66, 7)
        p = skia.Path(); p.moveTo(222, 368)
        for i in range(5): p.lineTo(222 + (i + 1) * 14, 368 + (8 if i % 2 == 0 else -8))
        c.drawPath(p, P(INK, 7, False))
        c.drawOval(skia.Rect.MakeLTRB(384, 170, 404, 206), P(skia.Color(140, 200, 255, 220)))
    elif name == "sleepy":
        arc(c, L, EY + 4, 24, 10, 10); arc(c, R, EY + 4, 24, 10, 10); line(c, L - 24, EY - 4, L + 24, EY - 4, 9); line(c, R - 24, EY - 4, R + 24, EY - 4, 9)
        line(c, 240, 362, 272, 362, 8)
    elif name in ("asleep", "c_asleep", "dad_asleep"):
        arc(c, L, EY + 6, 26, 18, 10); arc(c, R, EY + 6, 26, 18, 10); blush(c, 0.8); mouth_o(c, 256, 370, 12, 14)
        if name == "dad_asleep":
            m = skia.Path(); m.moveTo(256, 336); m.cubicTo(220, 318, 170, 334, 156, 366); m.cubicTo(196, 352, 228, 356, 256, 350)
            m.cubicTo(284, 356, 316, 352, 356, 366); m.cubicTo(342, 334, 292, 318, 256, 336); m.close(); c.drawPath(m, P(skia.Color(70, 46, 30)))
    elif name in ("yawn", "c_yawn"):
        arc(c, L, EY, 26, 16, 11); arc(c, R, EY, 26, 16, 11); mouth_o(c, 256, 372, 30, 40)
    elif name == "shock":
        big(c, L, EY, 44, 0.12); big(c, R, EY, 44, 0.12); line(c, L - 34, EY - 70, L + 18, EY - 80, 8); line(c, R + 34, EY - 70, R - 18, EY - 80, 8); mouth_o(c, 256, 376, 22, 30)
    elif name == "smug":
        bean(c, L, EY + 6, 34, 40, glint=False); bean(c, R, EY + 6, 34, 40, glint=False)
        c.drawRect(skia.Rect.MakeLTRB(L - 24, EY - 30, L + 24, EY - 2), P(skia.Color(0, 0, 0, 0)))
        line(c, L - 26, EY - 12, L + 22, EY - 8, 10); line(c, R - 22, EY - 8, R + 26, EY - 12, 10); blush(c, 0.7)
        p = skia.Path(); p.moveTo(228, 360); p.quadTo(266, 378, 292, 346); c.drawPath(p, P(INK, 9, False))
    elif name == "stern":
        bean(c, L, EY + 4, 32, 46); bean(c, R, EY + 4, 32, 46); line(c, L - 30, EY - 56, L + 26, EY - 40, 11); line(c, R + 30, EY - 56, R - 26, EY - 40, 11)
        line(c, 232, 372, 280, 372, 9)
    elif name == "wired":    # awe: sparkly star eyes
        for X in (L, R):
            c.drawRoundRect(skia.Rect.MakeLTRB(X - 22, EY - 34, X + 22, EY + 34), 22, 22, P(INK)); star(c, X, EY - 6, 16); c.drawCircle(X + 8, EY + 18, 4, P(WHITE))
        blush(c, 1.2); mouth_o(c, 256, 364, 16, 12)
    elif name == "c_tired":
        bean(c, L, EY + 10, 30, 30); bean(c, R, EY + 10, 30, 30); line(c, L - 26, EY - 4, L + 26, EY - 4, 9); line(c, R - 26, EY - 4, R + 26, EY - 4, 9)
        for X in (L, R): arc(c, X, EY + 36, 22, 8, 5)
        arc(c, 256, 372, 20, -8, 8)
    elif name == "c_grin":
        bean(c, L, EY); bean(c, R, EY); blush(c)
        p = skia.Path(); p.moveTo(206, 344); p.quadTo(256, 410, 306, 344); p.close(); c.drawPath(p, P(WHITE)); c.drawPath(p, P(INK, 8, False))


def faces():
    s = skia.Surface(C * 4, C * 4); c = s.getCanvas(); c.clear(skia.Color(0, 0, 0, 0))
    for i, n in enumerate(FACES):
        c.save(); c.translate((i % 4) * C, (i // 4) * C); c.clipRect(skia.Rect.MakeWH(C, C)); c.translate(256, 290); c.scale(1.55, 1.55); c.translate(-256, -290); draw(c, n); c.restore()
    s.makeImageSnapshot().save(os.path.join(TEX, "faces.png"), skia.kPNG)


def tf(size, bold=True):
    for fam in ("Inter", "DejaVu Sans", "Arial"):
        t = skia.Typeface(fam, skia.FontStyle.Bold() if bold else skia.FontStyle.Normal())
        if t: return skia.Font(t, size)


def neon(name, text, col, bg=(24, 20, 32), script=False):
    w, h = 900, 300; s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.Color(*bg))
    f = tf(150 if len(text) < 6 else 118); tw = f.measureText(text)
    glow = skia.Paint(AntiAlias=True, Color=skia.Color(*col), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22))
    c.drawString(text, w / 2 - tw / 2, h / 2 + 52, f, glow)
    c.drawString(text, w / 2 - tw / 2, h / 2 + 52, f, P(skia.Color(min(255, col[0] + 60), min(255, col[1] + 60), min(255, col[2] + 60))))
    c.drawRoundRect(skia.Rect.MakeLTRB(16, 16, w - 16, h - 16), 40, 40, P(skia.Color(*col), 10, False))
    s.makeImageSnapshot().save(os.path.join(TEX, name + ".png"), skia.kPNG)


def led(name, text, col=(255, 120, 70), w=900, h=360, sub=None):
    s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.Color(14, 12, 18))
    f = tf(210 if not sub else 170); tw = f.measureText(text); y = h / 2 + 70 if not sub else h / 2 + 30
    glow = skia.Paint(AntiAlias=True, Color=skia.Color(*col), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18))
    c.drawString(text, w / 2 - tw / 2, y, f, glow); c.drawString(text, w / 2 - tw / 2, y, f, P(skia.Color(*col)))
    if sub:
        f2 = tf(64); t2 = f2.measureText(sub); c.drawString(sub, w / 2 - t2 / 2, h - 40, f2, P(skia.Color(240, 230, 220)))
    c.drawRect(skia.Rect.MakeLTRB(10, 10, w - 10, h - 10), P(skia.Color(70, 64, 80), 14, False))
    s.makeImageSnapshot().save(os.path.join(TEX, name + ".png"), skia.kPNG)



def phone_screen(name, kind):
    """Phone screens: a shy face with a heart, a love message bubble, or a 2% battery warning."""
    w, h = 540, 1000; s = skia.Surface(w, h); c = s.getCanvas()
    c.clear(skia.Color(255, 214, 228) if kind != "battery" else skia.Color(40, 22, 30))
    if kind == "love":
        c.save(); c.translate(270 - 256, 380 - 290); c.translate(256, 290); c.scale(1.4, 1.4); c.translate(-256, -290); draw(c, "mom"); c.restore()
        hp = skia.Path(); hp.moveTo(270, 840); hp.cubicTo(120, 730, 170, 610, 270, 680); hp.cubicTo(370, 610, 420, 730, 270, 840)
        c.drawPath(hp, P(skia.Color(255, 70, 130)))
    elif kind == "msg":
        c.drawRoundRect(skia.Rect.MakeLTRB(40, 300, 500, 640), 60, 60, P(skia.Color(255, 255, 255)))
        f = tf(64); y = 410
        for t in ("I've loved", "you for", "years ♥"):
            tw = f.measureText(t); c.drawString(t, 270 - tw / 2, y, f, P(skia.Color(230, 40, 110))); y += 84
        f2 = tf(40, False); c.drawString("Phone · now", 60, 270, f2, P(skia.Color(120, 70, 90)))
    else:
        c.drawRoundRect(skia.Rect.MakeLTRB(120, 300, 400, 460), 24, 24, P(skia.Color(255, 255, 255), 14, False))
        c.drawRect(skia.Rect.MakeLTRB(400, 350, 424, 410), P(skia.Color(255, 255, 255)))
        c.drawRect(skia.Rect.MakeLTRB(140, 320, 156, 440), P(skia.Color(255, 50, 60)))
        f = tf(150); t = "2%"; tw = f.measureText(t); c.drawString(t, 270 - tw / 2, 680, f, P(skia.Color(255, 60, 70)))
    c.drawRoundRect(skia.Rect.MakeLTRB(6, 6, w - 6, h - 6), 50, 50, P(skia.Color(20, 20, 26), 12, False))
    s.makeImageSnapshot().save(os.path.join(TEX, name + ".png"), skia.kPNG)


RAINBOW = [(228, 40, 50), (255, 140, 20), (255, 222, 40), (30, 170, 70), (40, 90, 230), (130, 40, 170)]


def rainbow_sign(name, text, sub=None, w=1200, h=480):
    """A billboard: six rainbow stripes behind a dark rounded panel with big white text (and an optional sub line)."""
    s = skia.Surface(w, h); c = s.getCanvas()
    for k, col in enumerate(RAINBOW): c.drawRect(skia.Rect.MakeLTRB(0, k * h / 6, w, (k + 1) * h / 6 + 1), P(skia.Color(*col)))
    c.drawRoundRect(skia.Rect.MakeLTRB(60, 70, w - 60, h - 70), 50, 50, P(skia.Color(20, 16, 28, 225)))
    f = tf(150 if not sub else 130); tw = f.measureText(text); y = h / 2 + 52 if not sub else h / 2 + 10
    glow = skia.Paint(AntiAlias=True, Color=skia.Color(255, 160, 220), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16))
    c.drawString(text, w / 2 - tw / 2, y, f, glow); c.drawString(text, w / 2 - tw / 2, y, f, P(WHITE))
    if sub:
        f2 = tf(92); t2 = f2.measureText(sub); c.drawString(sub, w / 2 - t2 / 2, h - 110, f2, P(skia.Color(255, 222, 40)))
    s.makeImageSnapshot().save(os.path.join(TEX, name + ".png"), skia.kPNG)


if __name__ == "__main__":
    rainbow_sign("pride_sign", "PRIDE MONTH", "JAN - DEC")
    faces()
    neon("neon_boba", "BOBA", (255, 110, 200)); neon("neon_cafe", "CAFE", (255, 200, 90)); neon("neon_open", "OPEN 24/7", (90, 230, 255))
    neon("neon_ramen", "RAMEN", (255, 90, 80)); neon("neon_vinyl", "VINYL", (180, 130, 255)); neon("neon_flowers", "FLOWERS", (120, 255, 170))
    led("clock_559", "5:59"); led("clock_600", "6:00", (255, 210, 90))
    led("day_counter", "DAY 1,095", (255, 150, 90), w=1200, sub="OF SUNSET")
    led("clock_1200", "12:00", (255, 90, 120))
    phone_screen("phone_love", "love"); phone_screen("phone_msg", "msg"); phone_screen("phone_battery", "battery")
    print("city textures in", TEX)
