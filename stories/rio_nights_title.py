"""Adds the neon "RIO NIGHTS" title to the renders from stories/rio_nights_art.py.
    python stories/rio_nights_title.py   ->  build/art/rio_nights_icon_512.png, rio_nights_thumbnail_1920x1080.png"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ART = os.path.join(HERE, "build", "art")
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
if not os.path.exists(FONT): FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def neon(img, text, size, cx, cy, track=0.06):
    """Warm yellow letters with a dark outline and a pink glow, centred on (cx, cy)."""
    W, H = img.size; f = ImageFont.truetype(FONT, size)
    # letter positions with a little tracking
    widths = [f.getlength(ch) for ch in text]; gap = size * track
    total = sum(widths) + gap * (len(text) - 1); x0 = cx - total / 2
    asc, desc = f.getmetrics(); y0 = cy - (asc + desc) / 2
    def draw_on(layer, fill, stroke=0, stroke_fill=None):
        d = ImageDraw.Draw(layer); x = x0
        for ch, w in zip(text, widths):
            d.text((x, y0), ch, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill); x += w + gap
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw_on(glow, (255, 70, 170, 255), stroke=int(size * 0.10), stroke_fill=(255, 70, 170, 255))
    for r, a in ((size * 0.55, 0.9), (size * 0.22, 0.9)):
        g = glow.filter(ImageFilter.GaussianBlur(r)); g.putalpha(g.getchannel("A").point(lambda v: int(v * a)))
        img.alpha_composite(g)
    body = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw_on(body, (255, 222, 110, 255), stroke=int(size * 0.045), stroke_fill=(70, 20, 60, 255))
    img.alpha_composite(body)
    hi = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw_on(hi, (255, 250, 220, 255))
    hi = hi.filter(ImageFilter.GaussianBlur(size * 0.02)); hi.putalpha(hi.getchannel("A").point(lambda v: int(v * 0.35)))
    img.alpha_composite(hi)


def vignette(img, k=0.55):
    W, H = img.size; m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    d.ellipse((-W * 0.25, -H * 0.3, W * 1.25, H * 1.3), fill=255); m = m.filter(ImageFilter.GaussianBlur(min(W, H) * 0.18))
    dark = Image.new("RGBA", (W, H), (8, 4, 20, int(255 * k))); dark.putalpha(Image.eval(m, lambda v: int((255 - v) * k)))
    img.alpha_composite(dark)


banner = Image.open(os.path.join(ART, "banner.png")).convert("RGBA").resize((1920, 1080), Image.LANCZOS)
vignette(banner, 0.5)
neon(banner, "RIO NIGHTS", 150, 1920 * 0.27, 150)
banner.convert("RGB").save(os.path.join(ART, "rio_nights_thumbnail_1920x1080.png"))

icon = Image.open(os.path.join(ART, "icon.png")).convert("RGBA").resize((1024, 1024), Image.LANCZOS)
vignette(icon, 0.6)
neon(icon, "RIO", 210, 512, 150, track=0.04)
neon(icon, "NIGHTS", 150, 512, 320, track=0.04)
icon.convert("RGB").resize((512, 512), Image.LANCZOS).save(os.path.join(ART, "rio_nights_icon_512.png"))
icon.convert("RGB").save(os.path.join(ART, "rio_nights_icon_1024.png"))
print("titles done")
