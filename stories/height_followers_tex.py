"""Textures for height_followers: the city sheet from rt_faces_city.py, plus follower badges, phone screens,
'+followers' pop-ups and the WELCOME TO NIGHTBAY town sign.
    python stories/height_followers_tex.py"""
import os, sys, runpy
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); os.chdir(HERE)
runpy.run_path(os.path.join(HERE, "rt_faces_city.py"), run_name="__main__")
import skia
from rt_faces import TEX, P
from rt_faces_city import tf, RAINBOW

INK = (30, 24, 34)
PINK = (255, 70, 130)


def save(s, name): s.makeImageSnapshot().save(os.path.join(TEX, name + ".png"), skia.kPNG)


def person_icon(c, cx, cy, r, col=(255, 255, 255)):
    c.drawCircle(cx, cy - r * 0.32, r * 0.3, P(skia.Color(*col)))
    c.drawRoundRect(skia.Rect.MakeLTRB(cx - r * 0.55, cy + r * 0.05, cx + r * 0.55, cy + r * 0.62), r * 0.3, r * 0.3, P(skia.Color(*col)))


def badge(name, text, accent=PINK):
    """A floating follower counter: white pill, pink person icon, big number."""
    w, h = 640, 240; s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.Color(255, 255, 255))   # boards have no alpha
    c.drawRoundRect(skia.Rect.MakeLTRB(8, 8, w - 8, h - 8), 112, 112, P(skia.Color(255, 255, 255)))
    c.drawRoundRect(skia.Rect.MakeLTRB(14, 14, w - 14, h - 14), 60, 60, P(skia.Color(*INK), 14, False))
    c.drawCircle(124, h / 2, 82, P(skia.Color(*accent))); person_icon(c, 124, h / 2, 100)
    f = tf(150); tw = f.measureText(text); x = 226 + (w - 250 - tw) / 2
    c.drawString(text, x, h / 2 + 54, f, P(skia.Color(*INK)))
    save(s, name)


def popup(name, text, col):
    w, h = 420, 200; s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.Color(*col))
    c.drawRoundRect(skia.Rect.MakeLTRB(6, 6, w - 6, h - 6), 90, 90, P(skia.Color(*col)))
    person_icon(c, 96, h / 2, 90)
    f = tf(110); c.drawString(text, 170, h / 2 + 40, f, P(skia.Color(255, 255, 255)))
    save(s, name)


def phone(name, kind):
    w, h = 540, 1000; s = skia.Surface(w, h); c = s.getCanvas()
    if kind == "upload":
        c.clear(skia.Color(22, 22, 30))
        c.drawRoundRect(skia.Rect.MakeLTRB(40, 200, 500, 620), 30, 30, P(skia.Color(70, 110, 220)))
        tri = skia.Path(); tri.moveTo(220, 330); tri.lineTo(220, 490); tri.lineTo(350, 410); tri.close(); c.drawPath(tri, P(skia.Color(255, 255, 255)))
        c.drawRoundRect(skia.Rect.MakeLTRB(110, 720, 430, 850), 64, 64, P(skia.Color(*PINK)))
        f = tf(84); t = "POST"; c.drawString(t, 270 - f.measureText(t) / 2, 815, f, P(skia.Color(255, 255, 255)))
    elif kind == "viral":
        c.clear(skia.Color(255, 90, 60))
        f = tf(130); t = "VIRAL!"; c.drawString(t, 270 - f.measureText(t) / 2, 330, f, P(skia.Color(255, 255, 255)))
        fl = skia.Path(); fl.moveTo(270, 420); fl.cubicTo(380, 520, 360, 640, 270, 700); fl.cubicTo(180, 640, 170, 540, 230, 470); fl.cubicTo(240, 530, 260, 540, 270, 420)
        c.drawPath(fl, P(skia.Color(255, 220, 60)))
        f2 = tf(92); t = "2.4M"; c.drawString(t, 270 - f2.measureText(t) / 2, 840, f2, P(skia.Color(255, 255, 255)))
        f3 = tf(48, False); t = "followers"; c.drawString(t, 270 - f3.measureText(t) / 2, 910, f3, P(skia.Color(255, 236, 220)))
    else:   # unfollow
        c.clear(skia.Color(255, 255, 255))
        f = tf(78); y = 360
        for t in ("PLEASE", "UNFOLLOW", "ME"):
            c.drawString(t, 270 - f.measureText(t) / 2, y, f, P(skia.Color(230, 40, 60))); y += 130
        c.drawCircle(270, 790, 90, P(skia.Color(230, 40, 60)))
        f2 = tf(130); c.drawString("!", 270 - f2.measureText("!") / 2, 836, f2, P(skia.Color(255, 255, 255)))
    c.drawRoundRect(skia.Rect.MakeLTRB(6, 6, w - 6, h - 6), 50, 50, P(skia.Color(20, 20, 26), 12, False))
    save(s, name)


def town_sign(name):
    """A big green highway-style town sign with a rainbow trim stripe."""
    w, h = 1200, 560; s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.Color(24, 112, 76))
    c.drawRoundRect(skia.Rect.MakeLTRB(20, 20, w - 20, h - 20), 40, 40, P(skia.Color(250, 250, 250), 14, False))
    f = tf(80); t = "WELCOME TO"; c.drawString(t, w / 2 - f.measureText(t) / 2, 170, f, P(skia.Color(250, 250, 250)))
    f2 = tf(200); t = "NIGHTBAY"; c.drawString(t, w / 2 - f2.measureText(t) / 2, 370, f2, P(skia.Color(255, 230, 90)))
    f3 = tf(56, False); t = "pop. depends on your followers"; c.drawString(t, w / 2 - f3.measureText(t) / 2, 470, f3, P(skia.Color(220, 240, 230)))
    save(s, name)


if __name__ == "__main__":
    for nm, tx in (("b_3", "3"), ("b_10", "10"), ("b_1k", "1K"), ("b_3m", "3M"), ("b_24m", "2.4M"), ("b_800k", "800K"), ("b_40k", "40K"), ("b_150", "150")):
        badge(nm, tx)
    popup("pop_plus", "+1K", (40, 190, 110)); popup("pop_minus", "-1K", (230, 60, 70))
    phone("ph_upload", "upload"); phone("ph_viral", "viral"); phone("ph_unfollow", "unfollow")
    town_sign("sign_nightbay")
    print("height_followers textures in", TEX)
