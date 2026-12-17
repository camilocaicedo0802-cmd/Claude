"""Two thumbnails for Highway 17 (1280x720): python thumbs_h17.py OUT_DIR"""
import sys
sys.path.insert(0, '.')
import numpy as np
from PIL import Image
import gfx24 as G24
from engine import H, W, WHITE, YELLOW, kb_frame, load_image, over, rounded_rect_sprite, text_sprite

OUT = sys.argv[1]
RED_ = (232, 64, 56)


def vignette(img, k=0.75):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    m = np.clip(1 - k * (r - 0.4).clip(0) ** 1.5, 0.15, 1)
    return (img * m[..., None]).astype(np.uint8)


def boxed(img, txt, x, y, size, fg, bg, fname="bebas"):
    sp = text_sprite(txt, fname, size, fg, False, tracking=2)
    bx = rounded_rect_sprite(sp.w - 20, sp.h - 30, bg, 8, 255)
    over(img, bx, x + 10, y + 15)
    over(img, sp, x, y)
    return sp


def save(img, name):
    Image.fromarray(img).resize((1280, 720), Image.LANCZOS).save(f"{OUT}/{name}", quality=92)


# 1: the real median wall of Highway 17 near Summit Road (USGS, 1989)
img = kb_frame(load_image("g_usgs0068.jpg", "doc"), 0.5, 0.5, 1.06)
img = (img.astype(np.float32) * 0.62).astype(np.uint8)
img = vignette(img, 0.55)
boxed(img, "CALIFORNIA · HIGHWAY 17", 50, 24, 90, (15, 15, 15), YELLOW)
sp = text_sprite("800 CHOQUES", "bebas", 220, YELLOW, True, stroke=8, tracking=6)
over(img, sp, 50, 130)
sp = text_sprite("EN UN AÑO", "bebas", 180, WHITE, True, stroke=8, tracking=5)
over(img, sp, 56, 350)
boxed(img, "¿Y SI EL PELIGRO ERES TÚ?", 50, H - 190, 92, WHITE, RED_)
save(img, "miniatura_1.jpg")

# 2: the Valley Surprise curve (own diagram): a car scraping the wall
best = None
for t in np.arange(1.6, 4.6, 0.2):
    fr = G24.curve(float(t), 6.0, mode="scrape", t0=0.0)
    sc = (fr.astype(np.int32).sum(2) > 690).sum()  # bright pixels: sparks
    if best is None or sc > best[0]:
        best = (sc, fr.copy(), t)
img = best[1]
img = vignette(img, 0.35)
sp = text_sprite("VALLEY SURPRISE", "bebas", 170, YELLOW, True, stroke=8, tracking=4)
over(img, sp, (W - sp.w) // 2, 40)
sp = text_sprite("LA CURVA QUE CASTIGA", "bebas", 120, WHITE, True, stroke=7, tracking=3)
over(img, sp, (W - sp.w) // 2, 230)
sp = text_sprite("A LOS QUE LA CONOCEN", "bebas", 96, WHITE, False, tracking=2)
boxed(img, "A LOS QUE LA CONOCEN", (W - sp.w) // 2, H - 190, 96, WHITE, RED_)
save(img, "miniatura_2.jpg")
print("ok", best[2])
