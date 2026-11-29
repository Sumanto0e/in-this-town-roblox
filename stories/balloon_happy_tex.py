"""Textures for balloon_happy: the city sheet, plus the COTTON CANDY stall sign and Grandpa's BINGO card.
    python stories/balloon_happy_tex.py"""
import os, sys, runpy, random
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); os.chdir(HERE)
runpy.run_path(os.path.join(HERE, "rt_faces_city.py"), run_name="__main__")
import skia
from rt_faces import TEX, P
from rt_faces_city import tf


def save(s, name): s.makeImageSnapshot().save(os.path.join(TEX, name + ".png"), skia.kPNG)


def text_c(c, t, x, y, size, col):
    f = tf(size); c.drawString(t, x - f.measureText(t) / 2, y, f, P(skia.Color(*col)))


def candy_sign(name):
    w, h = 1200, 340; s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.Color(255, 170, 210))
    for k in range(0, w, 60): c.drawCircle(k + 30, 24, 14, P(skia.Color(255, 255, 255)))
    text_c(c, "COTTON CANDY", w / 2, 230, 150, (255, 255, 255)); save(s, name)


def bingo(name):
    w = 600; s = skia.Surface(w, w); c = s.getCanvas(); c.clear(skia.Color(255, 250, 236)); r = random.Random(2)
    text_c(c, "BINGO!", w / 2, 110, 100, (220, 40, 60))
    for i in range(5):
        for j in range(4):
            x, y = 40 + i * 106, 150 + j * 106
            c.drawRect(skia.Rect.MakeLTRB(x, y, x + 100, y + 100), P(skia.Color(40, 40, 60), 4, False))
            text_c(c, str(r.randint(1, 75)), x + 50, y + 68, 44, (40, 40, 60))
            if j == 2 or (i == 2): c.drawCircle(x + 50, y + 50, 38, P(skia.Color(250, 80, 120, 170)))
    save(s, name)


if __name__ == "__main__":
    candy_sign("candy_sign"); bingo("bingo_card")
    print("balloon_happy textures in", TEX)
