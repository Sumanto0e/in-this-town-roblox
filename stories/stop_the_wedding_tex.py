"""Textures for stop_the_wedding: the city face sheet, with four slots redrawn as the bride's own faces
(long lashes, lilac lids, glossy rose lips), plus a wooden wedding welcome sign.
Slot aliases used by the scene file:  c_tired = rest (mouth closed), c_yawn = sing, c_asleep = shout (angry brows),
dad_asleep = AAAA (the huge open mouth for the scream / held notes).
    python stories/stop_the_wedding_tex.py"""
import os, sys, runpy
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); os.chdir(HERE)
runpy.run_path(os.path.join(HERE, "rt_faces_city.py"), run_name="__main__")
import skia
from rt_faces import TEX, P, C, FACES
import rt_faces_city as FC
from rt_faces_city import tf, bean, arc, line, blush, draw

INK = skia.Color(30, 24, 34); LIP = skia.Color(232, 92, 128); DARK = skia.Color(70, 14, 34); TONGUE = skia.Color(236, 110, 130)
LID = skia.Color(186, 150, 230, 150); WHITE = skia.Color(255, 255, 255)
L, R, EY = 186, 326, 250


def lashes(c, x, y, side, n=4):
    for k in range(n):
        dx = side * (6 + k * 7); c.drawLine(x + side * 10 + dx * 0.6, y - 22 + k * 6, x + side * 30 + dx, y - 34 + k * 7, P(INK, 6, False))


def eyes(c, angry=False, squint=False):
    for X, s in ((L, -1), (R, 1)):
        c.drawOval(skia.Rect.MakeLTRB(X - 30, EY - 44, X + 30, EY - 8), P(LID))
        if squint:
            arc(c, X, EY, 26, -14, 11)
        else:
            bean(c, X, EY + 4, 36, 54)
        lashes(c, X, EY + 4, s)
        if angry: line(c, X - s * 34, EY - 62, X + s * 22, EY - 44, 12)
        else: arc(c, X, EY - 62, 24, -10, 7)
    blush(c, 1.2)


def lips(c, w, h, y=372, open_=True):
    r = skia.Rect.MakeLTRB(256 - w, y - h, 256 + w, y + h)
    if not open_:
        p = skia.Path(); p.moveTo(256 - w, y); p.quadTo(256, y - h * 1.6, 256 + w, y); p.quadTo(256, y + h * 2.2, 256 - w, y); p.close()
        c.drawPath(p, P(LIP)); c.drawLine(256 - w * 0.8, y + 1, 256 + w * 0.8, y + 1, P(DARK, 4, False)); return
    c.drawOval(r, P(LIP))
    inner = skia.Rect.MakeLTRB(256 - w * 0.78, y - h * 0.62, 256 + w * 0.78, y + h * 0.7); c.drawOval(inner, P(DARK))
    c.drawOval(skia.Rect.MakeLTRB(256 - w * 0.5, y + h * 0.15, 256 + w * 0.5, y + h * 0.66), P(TONGUE))
    c.drawOval(skia.Rect.MakeLTRB(256 - w * 0.55, y - h * 0.9, 256 - w * 0.1, y - h * 0.72), P(skia.Color(255, 200, 215, 200)))


def bride(c, name):
    if name == "c_tired": eyes(c); lips(c, 26, 9, 366, open_=False)
    elif name == "c_yawn": eyes(c); lips(c, 30, 26, 372)
    elif name == "c_asleep": eyes(c, angry=True); lips(c, 38, 32, 376)
    elif name == "dad_asleep": eyes(c, angry=True); lips(c, 66, 52, 372)
    else: draw(c, name)


s = skia.Surface(C * 4, C * 4); c = s.getCanvas(); c.clear(skia.Color(0, 0, 0, 0))
for i, n in enumerate(FACES):
    c.save(); c.translate((i % 4) * C, (i // 4) * C); c.clipRect(skia.Rect.MakeWH(C, C)); c.translate(256, 290); c.scale(1.55, 1.55); c.translate(-256, -290); bride(c, n); c.restore()
s.makeImageSnapshot().save(os.path.join(TEX, "faces.png"), skia.kPNG)

# wooden welcome sign
w, h = 900, 1200; s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.Color(178, 128, 84))
for k in range(9): c.drawRect(skia.Rect.MakeLTRB(0, k * h / 9, w, k * h / 9 + 7), P(skia.Color(132, 90, 56)))
c.drawRoundRect(skia.Rect.MakeLTRB(60, 80, w - 60, h - 80), 40, 40, P(skia.Color(250, 244, 236)))
c.drawRoundRect(skia.Rect.MakeLTRB(80, 100, w - 80, h - 100), 30, 30, P(skia.Color(200, 170, 230), 10, False))
for y, txt, sz, col in ((300, "WELCOME", 130, (120, 80, 160)), (430, "to the wedding of", 62, (110, 100, 120)),
                        (640, "REX", 170, (60, 50, 70)), (760, "&", 90, (230, 100, 140)), (930, "MIRA", 170, (60, 50, 70))):
    f = tf(sz); c.drawString(txt, w / 2 - f.measureText(txt) / 2, y, f, P(skia.Color(*col)))
for x in (200, 700):
    for k in range(5):
        import math
        a = k * 1.2566; c.drawCircle(x + math.cos(a) * 26, 1040 + math.sin(a) * 26, 22, P(skia.Color(255, 150, 190)))
    c.drawCircle(x, 1040, 16, P(skia.Color(255, 220, 120)))
s.makeImageSnapshot().save(os.path.join(TEX, "wed_sign.png"), skia.kPNG)
print("stop_the_wedding textures in", TEX)
