"""Two thumbnails for the Zilwaukee Bridge (1280x720): python thumbs_zw.py OUT_DIR"""
import sys
sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from engine import H, W, WHITE, YELLOW, kb_frame, load_image, over, rounded_rect_sprite, text_sprite
import gfx21 as G21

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


# 1: the span tilting over pier 11 (recreation), without the diagram's own labels
_label = G21.label
G21.label = lambda *a, **k: None
img = G21.span(8.4, 8.5, mode="tilt", t0=0.0)
G21.label = _label
img = kb_frame(img, float(sys.argv[2]) if len(sys.argv) > 2 else 0.5, float(sys.argv[3]) if len(sys.argv) > 3 else 0.5,
               float(sys.argv[4]) if len(sys.argv) > 4 else 1.0)
img = vignette(img, 0.35)
boxed(img, "MICHIGAN · 1982", 40, 24, 90, (15, 15, 15), YELLOW)
sp = text_sprite("SE TORCIÓ", "bebas", 200, WHITE, True, stroke=8, tracking=4)
over(img, sp, 40, 150)
sp = text_sprite("DE NOCHE", "bebas", 200, RED_, True, stroke=8, tracking=4)
over(img, sp, W - sp.w - 40, 150)
boxed(img, "¿QUIÉN TENÍA QUE VERLO?", 40, H - 190, 92, WHITE, RED_)
sp = text_sprite("RECREACIÓN", "bebas", 34, (200, 200, 200), True, stroke=3, tracking=2)
over(img, sp, W - sp.w - 30, H - sp.h - 20)
save(img, "miniatura_1.jpg")

# 2: the real bridge today + the hook
img = kb_frame(load_image("w_zw_pano2.jpg", "doc"), 0.5, 0.5, 1.0)
img = (img.astype(np.float32) * 0.62).astype(np.uint8)
img = vignette(img, 0.6)
sp = text_sprite("EL PUENTE", "bebas", 210, YELLOW, True, stroke=8, tracking=6)
over(img, sp, 60, 10)
sp2 = text_sprite("QUE SE DOBLÓ ANTES DE ABRIR", "bebas", 118, WHITE, True, stroke=6, tracking=3)
over(img, sp2, 64, 240)
boxed(img, "Y NADIE DIJO QUE NO", 60, H - 200, 96, (15, 15, 15), YELLOW)
save(img, "miniatura_2.jpg")
print("ok")
