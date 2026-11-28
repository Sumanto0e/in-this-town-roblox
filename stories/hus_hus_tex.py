"""Textures for hus_hus: the city sheet, plus a wooden NIGHTBAY BEACH sign for the promenade.
    python stories/hus_hus_tex.py"""
import os, sys, runpy
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); os.chdir(HERE)
runpy.run_path(os.path.join(HERE, "rt_faces_city.py"), run_name="__main__")
import skia
from rt_faces import TEX, P
from rt_faces_city import tf

w, h = 1200, 420; s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.Color(150, 98, 60))
for k in range(5):
    y = k * h / 5; c.drawRect(skia.Rect.MakeLTRB(0, y, w, y + 6), P(skia.Color(110, 70, 42)))
c.drawRoundRect(skia.Rect.MakeLTRB(14, 14, w - 14, h - 14), 30, 30, P(skia.Color(90, 56, 34), 16, False))
f = tf(190); t = "NIGHTBAY"; c.drawString(t, w / 2 - f.measureText(t) / 2, 230, f, P(skia.Color(255, 236, 190)))
f2 = tf(84); t = "~  BEACH  ~"; c.drawString(t, w / 2 - f2.measureText(t) / 2, 350, f2, P(skia.Color(120, 220, 230)))
s.makeImageSnapshot().save(os.path.join(TEX, "beach_sign.png"), skia.kPNG)
print("hus_hus textures in", TEX)
