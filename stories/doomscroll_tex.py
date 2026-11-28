"""Textures for doomscroll: the city sheet, plus phone screens (feed, job offer, pay, boss chat), the rainy window view,
a wall clock, a pizza box lid, an OBJECTION! bubble and the crane's banner.
    python stories/doomscroll_tex.py"""
import os, sys, runpy, random
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); os.chdir(HERE)
runpy.run_path(os.path.join(HERE, "rt_faces_city.py"), run_name="__main__")
import skia
from rt_faces import TEX, P
from rt_faces_city import tf, draw

W = (255, 255, 255); INK = (28, 24, 34)


def save(s, name): s.makeImageSnapshot().save(os.path.join(TEX, name + ".png"), skia.kPNG)


def text_c(c, t, x, y, size, col, bold=True):
    f = tf(size, bold); c.drawString(t, x - f.measureText(t) / 2, y, f, P(skia.Color(*col)))


def frame(c, w, h): c.drawRoundRect(skia.Rect.MakeLTRB(6, 6, w - 6, h - 6), 50, 50, P(skia.Color(20, 20, 26), 12, False))


def feed(name, seed, top):
    """A short-video feed: a big colourful clip with a laughing face, like/comment icons, a caption bar."""
    w, h = 540, 1000; s = skia.Surface(w, h); c = s.getCanvas(); r = random.Random(seed)
    c.clear(skia.Color(16, 16, 22))
    for k in range(2):
        y0 = top + k * 520
        col = [(255, 120, 90), (90, 170, 255), (140, 220, 120), (250, 200, 70)][(seed + k) % 4]
        c.drawRect(skia.Rect.MakeLTRB(0, y0, w, y0 + 500), P(skia.Color(*col)))
        c.save(); c.translate(270 - 256 * 0.9, y0 + 250 - 290 * 0.9); c.scale(0.9, 0.9); draw(c, ["c_grin", "wired", "shock", "smug"][(seed + k) % 4]); c.restore()
        text_c(c, ["LOL", "WAIT FOR IT", "NO WAY", "POV: ME"][(seed + k) % 4], 270, y0 + 80, 64, W)
        for j, ic in enumerate(("♥", "●", "➤")):
            c.drawCircle(480, y0 + 230 + j * 80, 28, P(skia.Color(255, 255, 255, 200)))
    frame(c, w, h); save(s, name)


def phone_screen(name, kind):
    w, h = 540, 1000; s = skia.Surface(w, h); c = s.getCanvas()
    if kind == "offer":
        c.clear(skia.Color(240, 244, 255))
        c.drawRoundRect(skia.Rect.MakeLTRB(40, 220, 500, 760), 40, 40, P(skia.Color(*W)))
        c.drawRoundRect(skia.Rect.MakeLTRB(40, 220, 500, 760), 40, 40, P(skia.Color(70, 110, 230), 8, False))
        text_c(c, "JOB OFFER", 270, 320, 70, (70, 110, 230))
        text_c(c, "Professional", 270, 440, 62, INK); text_c(c, "Doomscroller", 270, 520, 62, INK)
        c.drawRoundRect(skia.Rect.MakeLTRB(110, 600, 430, 710), 54, 54, P(skia.Color(40, 190, 110)))
        text_c(c, "ACCEPT", 270, 675, 60, W)
    elif kind == "pay":
        c.clear(skia.Color(30, 150, 90))
        text_c(c, "SALARY", 270, 300, 76, (220, 255, 230))
        text_c(c, "$1,000,000", 270, 500, 92, W); text_c(c, "/ month", 270, 590, 56, (220, 255, 230))
        for k in range(6): text_c(c, "$", 70 + k * 80, 820 + (k % 2) * 40, 80, (255, 230, 90))
    else:   # boss chat
        c.clear(skia.Color(250, 236, 236))
        text_c(c, "BOSS", 270, 120, 54, (200, 40, 50))
        c.drawRoundRect(skia.Rect.MakeLTRB(40, 200, 470, 380), 40, 40, P(skia.Color(230, 50, 60)))
        text_c(c, "SCROLL", 255, 275, 66, W); text_c(c, "FASTER!!!", 255, 350, 66, W)
        c.drawRoundRect(skia.Rect.MakeLTRB(40, 420, 400, 540), 40, 40, P(skia.Color(230, 50, 60)))
        text_c(c, "faster", 220, 500, 56, W)
        c.drawRoundRect(skia.Rect.MakeLTRB(150, 600, 500, 720), 40, 40, P(skia.Color(70, 110, 230)))
        text_c(c, "ok boss", 325, 680, 56, W)
    frame(c, w, h); save(s, name)


def window_view(name):
    w, h = 900, 1100; s = skia.Surface(w, h); c = s.getCanvas(); r = random.Random(4)
    sky = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, h)], [skia.Color(120, 130, 150), skia.Color(170, 178, 192)])
    c.drawPaint(skia.Paint(Shader=sky))
    for k in range(9):
        x = k * 110 - 20; hh = r.randint(380, 820); col = (70 + r.randint(0, 20), 78 + r.randint(0, 20), 96 + r.randint(0, 20))
        c.drawRect(skia.Rect.MakeLTRB(x, h - hh, x + 96, h), P(skia.Color(*col)))
        for yy in range(h - hh + 30, h - 20, 46):
            for xx in range(x + 12, x + 90, 26):
                if r.random() < 0.35: c.drawRect(skia.Rect.MakeLTRB(xx, yy, xx + 14, yy + 22), P(skia.Color(255, 214, 150)))
    rain = skia.Paint(Color=skia.Color(220, 230, 245, 150), StrokeWidth=3, AntiAlias=True)
    for k in range(260):
        x = r.uniform(0, w); y = r.uniform(0, h); c.drawLine(x, y, x - 8, y + 44, rain)
    save(s, name)


def clock(name):
    w = 512; s = skia.Surface(w, w); c = s.getCanvas(); c.clear(skia.Color(60, 60, 70))
    c.drawCircle(256, 256, 240, P(skia.Color(250, 248, 240))); c.drawCircle(256, 256, 240, P(skia.Color(40, 40, 50), 18, False))
    import math
    for k in range(12):
        a = math.radians(k * 30); c.drawLine(256 + 190 * math.sin(a), 256 - 190 * math.cos(a), 256 + 220 * math.sin(a), 256 - 220 * math.cos(a), P(skia.Color(*INK), 14, False))
    save(s, name)


def pizza(name):
    w, h = 600, 600; s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.Color(236, 222, 196))
    c.drawCircle(300, 260, 170, P(skia.Color(220, 50, 50))); text_c(c, "PIZZA", 300, 290, 92, W)
    text_c(c, "HOT & FAST", 300, 520, 56, (200, 40, 40)); save(s, name)


def bubble(name, text, col):
    w, h = 900, 380; s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.Color(*W))
    c.drawRoundRect(skia.Rect.MakeLTRB(14, 14, w - 14, h - 14), 80, 80, P(skia.Color(*INK), 16, False))
    text_c(c, text, w / 2, h / 2 + 42, 118, col); save(s, name)


def banner(name):
    w, h = 1200, 300; s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.Color(255, 196, 30))
    for k in range(0, w, 120):
        p = skia.Path(); p.moveTo(k, h); p.lineTo(k + 60, h); p.lineTo(k + 120, h - 60); p.lineTo(k + 60, h - 60); p.close()
        c.drawPath(p, P(skia.Color(*INK)))
    text_c(c, "GRANNY CRANES CO.", w / 2, 160, 104, INK); save(s, name)


if __name__ == "__main__":
    feed("feed1", 1, -120); feed("feed2", 1, -380); feed("feed3", 1, -640)
    phone_screen("ph_offer", "offer"); phone_screen("ph_pay", "pay"); phone_screen("ph_boss", "boss")
    window_view("win_rain"); clock("wclock"); pizza("pizza_lid")
    bubble("objection", "OBJECTION!", (220, 40, 50))  # noqa; banner("crane_banner")
    print("doomscroll textures in", TEX)
