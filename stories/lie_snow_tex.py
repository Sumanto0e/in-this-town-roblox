"""Textures for lie_snow: the city sheet, plus the SUMMER FEST street banner, the FREE PIZZA banner, the ice cream
truck sign, Dad's phone message and the cookie jar label.
    python stories/lie_snow_tex.py"""
import os, sys, runpy
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); os.chdir(HERE)
runpy.run_path(os.path.join(HERE, "rt_faces_city.py"), run_name="__main__")
import skia
from rt_faces import TEX, P
from rt_faces_city import tf


def save(s, name): s.makeImageSnapshot().save(os.path.join(TEX, name + ".png"), skia.kPNG)


def text_c(c, t, x, y, size, col):
    f = tf(size); c.drawString(t, x - f.measureText(t) / 2, y, f, P(skia.Color(*col)))


def banner(name, top, sub, bg, fg, sub_col, w=1400, h=360):
    s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.Color(*bg))
    for k in range(0, w, 70): c.drawCircle(k + 35, 22, 12, P(skia.Color(255, 255, 255, 140)))
    text_c(c, top, w / 2, h * 0.58, int(h * 0.42), fg); text_c(c, sub, w / 2, h * 0.88, int(h * 0.18), sub_col); save(s, name)


def phone(name):
    w, h = 540, 1000; s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.Color(236, 240, 248))
    text_c(c, "Kids", 270, 120, 56, (60, 60, 70))
    c.drawRoundRect(skia.Rect.MakeLTRB(40, 360, 500, 560), 50, 50, P(skia.Color(70, 140, 250)))
    text_c(c, "5 min away!", 270, 485, 70, (255, 255, 255))
    c.drawRoundRect(skia.Rect.MakeLTRB(6, 6, w - 6, h - 6), 50, 50, P(skia.Color(20, 20, 26), 12, False)); save(s, name)


def label(name):
    w, h = 500, 300; s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.Color(250, 240, 220))
    c.drawRoundRect(skia.Rect.MakeLTRB(10, 10, w - 10, h - 10), 30, 30, P(skia.Color(160, 90, 50), 10, False))
    text_c(c, "COOKIES", w / 2, 180, 92, (160, 90, 50)); save(s, name)


if __name__ == "__main__":
    banner("fest_banner", "SUMMER FEST", "JULY  ~  SUN  ~  FUN", (250, 110, 90), (255, 255, 255), (255, 240, 120))
    banner("pizza_banner", "FREE PIZZA!", "PROMISED BY YOUR MAYOR", (40, 90, 170), (255, 220, 60), (255, 255, 255))
    banner("icecream_sign", "ICE CREAM", "", (250, 160, 200), (255, 255, 255), (255, 255, 255), w=1000, h=280)
    phone("dad_phone"); label("jar_label")
    print("lie_snow textures in", TEX)
