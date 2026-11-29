"""Textures for soulmate_distance: the city sheet, plus the monster's face, the SCHOOL sign, a plane window,
the bedroom door sign and a beach towel.
    python stories/soulmate_distance_tex.py"""
import os, sys, runpy, math, random
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); os.chdir(HERE)
runpy.run_path(os.path.join(HERE, "rt_faces_city.py"), run_name="__main__")
import skia
from rt_faces import TEX, P
from rt_faces_city import tf


def save(s, name): s.makeImageSnapshot().save(os.path.join(TEX, name + ".png"), skia.kPNG)


def text_c(c, t, x, y, size, col):
    f = tf(size); c.drawString(t, x - f.measureText(t) / 2, y, f, P(skia.Color(*col)))


def monster_face(name):
    w = 512; s = skia.Surface(w, w); c = s.getCanvas(); c.clear(skia.Color(14, 10, 18))
    for ex in (150, 362):
        glow = skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 230), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18))
        c.drawOval(skia.Rect.MakeLTRB(ex - 78, 110, ex + 78, 250), glow)
        c.drawOval(skia.Rect.MakeLTRB(ex - 70, 118, ex + 70, 242), P(skia.Color(255, 255, 240)))
        c.drawCircle(ex + (8 if ex < 256 else -8), 186, 14, P(skia.Color(10, 6, 10)))
    m = skia.Path(); m.moveTo(70, 320); m.quadTo(256, 470, 442, 320); m.quadTo(256, 520, 70, 320); c.drawPath(m, P(skia.Color(150, 10, 30)))
    for k in range(13):
        x = 92 + k * 27; y = 320 + 70 * math.sin(math.pi * (x - 70) / 372) * 0.75
        t = skia.Path(); t.moveTo(x - 12, y - 10); t.lineTo(x + 12, y - 10); t.lineTo(x, y + 30); t.close(); c.drawPath(t, P(skia.Color(250, 250, 236)))
    save(s, name)


def school_sign(name):
    w, h = 1200, 360; s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.Color(30, 70, 140))
    c.drawRoundRect(skia.Rect.MakeLTRB(16, 16, w - 16, h - 16), 30, 30, P(skia.Color(255, 220, 80), 14, False))
    text_c(c, "SCHOOL", w / 2, 240, 190, (255, 255, 255)); save(s, name)


def plane_window(name):
    w, h = 400, 560; s = skia.Surface(w, h); c = s.getCanvas()
    g = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, h)], [skia.Color(60, 130, 240), skia.Color(190, 220, 255)])
    c.drawPaint(skia.Paint(Shader=g)); r = random.Random(3)
    for k in range(14): c.drawCircle(r.uniform(0, w), r.uniform(h * 0.55, h), r.uniform(40, 90), P(skia.Color(255, 255, 255)))
    save(s, name)


def door_sign(name):
    w, h = 600, 260; s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.Color(250, 236, 210))
    c.drawRoundRect(skia.Rect.MakeLTRB(10, 10, w - 10, h - 10), 30, 30, P(skia.Color(120, 70, 40), 10, False))
    text_c(c, "NIA'S ROOM", w / 2, 150, 84, (200, 60, 90)); text_c(c, "keep out", w / 2, 220, 44, (120, 70, 40)); save(s, name)


def towel(name):
    w, h = 400, 800; s = skia.Surface(w, h); c = s.getCanvas()
    for k in range(8): c.drawRect(skia.Rect.MakeLTRB(0, k * 100, w, k * 100 + 100), P(skia.Color(*((240, 90, 120) if k % 2 else (255, 240, 220)))))
    save(s, name)


if __name__ == "__main__":
    monster_face("monster_face"); school_sign("school_sign"); plane_window("plane_window"); door_sign("door_sign"); towel("towel")
    print("soulmate_distance textures in", TEX)
