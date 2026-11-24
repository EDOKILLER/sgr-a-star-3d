#!/usr/bin/env python3
"""Icona di Sgr A* in 3D: buco nero con anello dorato, orbite inclinate come una gabbia 3D,
stella azzurra, scritta «3D» dorata, fondo indaco stellato. © 2026 Edoardo Battistel"""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def icona(n=512):
    s = 4 * n
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    fondo = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(fondo)
    r_ang = s // 5
    d.rounded_rectangle((0, 0, s - 1, s - 1), r_ang, fill=(14, 12, 38, 255))
    rnd = random.Random(7)
    for _ in range(160):
        x, y, r = rnd.uniform(0, s), rnd.uniform(0, s), rnd.uniform(2, 7)
        a = rnd.randint(90, 230)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(220, 225, 255, a))
    img.alpha_composite(fondo)
    c = s / 2
    # alone caldo
    alone = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    da = ImageDraw.Draw(alone)
    for k in range(40, 0, -1):
        r = s * 0.12 + k * s * 0.004
        da.ellipse((c - r, c - r, c + r, c + r), fill=(255, 140, 40, int(5 + 3 * (40 - k) / 4)))
    alone = alone.filter(ImageFilter.GaussianBlur(s * 0.01))
    img.alpha_composite(alone)
    # orbite inclinate (gabbia 3D)
    orb = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    do = ImageDraw.Draw(orb)
    for ang, rx, ry, col, w in ((-25, 0.31, 0.12, (90, 160, 255, 255), 14), (145, 0.27, 0.12, (150, 190, 255, 200), 10),
                                (250, 0.24, 0.14, (255, 170, 90, 190), 9)):
        pts = []
        for k in range(361):
            t = math.radians(k)
            # il buco nero sta in un fuoco dell'ellisse, non al centro (orbite vere di Keplero)
            f = math.sqrt(rx * rx - ry * ry) * s
            x, y = rx * s * math.cos(t) + f, ry * s * math.sin(t)
            a = math.radians(ang)
            pts.append((c + x * math.cos(a) - y * math.sin(a), c + x * math.sin(a) + y * math.cos(a)))
        do.line(pts, fill=col, width=w, joint="curve")
    img.alpha_composite(orb)
    # anello di fotoni e ombra
    d = ImageDraw.Draw(img)
    r = s * 0.085
    d.ellipse((c - r * 1.18, c - r * 1.18, c + r * 1.18, c + r * 1.18), fill=(255, 196, 90, 255))
    d.ellipse((c - r * 1.06, c - r * 1.06, c + r * 1.06, c + r * 1.06), fill=(255, 236, 170, 255))
    d.ellipse((c - r, c - r, c + r, c + r), fill=(0, 0, 0, 255))
    # stella S2 vicino al pericentro della prima orbita
    a = math.radians(-25)
    x0, y0 = 0.31 * s * math.cos(math.radians(228)) + math.sqrt(0.31 ** 2 - 0.12 ** 2) * s, 0.12 * s * math.sin(math.radians(228))
    sx, sy = c + x0 * math.cos(a) - y0 * math.sin(a), c + x0 * math.sin(a) + y0 * math.cos(a)
    gl = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(gl).ellipse((sx - 70, sy - 70, sx + 70, sy + 70), fill=(150, 200, 255, 160))
    img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(img)
    d.ellipse((sx - 34, sy - 34, sx + 34, sy + 34), fill=(225, 238, 255, 255))
    # scritta 3D
    font = None
    for nome in ("DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            font = ImageFont.truetype(nome, int(s * 0.17))
            break
        except OSError:
            pass
    if font:
        d.text((s * 0.95, s * 0.95), "3D", font=font, fill=(243, 193, 75, 255), anchor="rd",
               stroke_width=int(s * 0.008), stroke_fill=(14, 12, 38, 255))
    return img.resize((n, n), Image.LANCZOS)


if __name__ == "__main__":
    qui = Path(__file__).resolve().parent
    icona(512).save(qui / "buco_nero_3d.png")
    icona(64).save(qui / "web" / "icona64.png")
    print("icone scritte")
