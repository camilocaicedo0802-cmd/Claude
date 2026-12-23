"""Two thumbnails for the Eisenhower Tunnel (1280x720): python thumbs_eis.py OUT_DIR"""
import sys
sys.path.insert(0, '.')
import numpy as np
from PIL import Image
import gfx26 as G26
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


# 1: the real east portal of the tunnel (Ben Ramirez, CC BY 2.0)
img = kb_frame(load_image("f_3386497638.jpg", "doc"), 0.5, 0.56, 1.08)
img = (img.astype(np.float32) * 0.72).astype(np.uint8)
img = vignette(img, 0.55)
boxed(img, "COLORADO · I-70", 50, 24, 84, (15, 15, 15), YELLOW)
sp = text_sprite("COSTÓ 7 VIDAS", "bebas", 210, YELLOW, True, stroke=8, tracking=5)
over(img, sp, 50, 120)
sp = text_sprite("¿Y LA GASOLINA NO ENTRA?", "bebas", 92, WHITE, False, tracking=2)
boxed(img, "¿Y LA GASOLINA NO ENTRA?", 50, H - 190, 92, WHITE, RED_)
save(img, "miniatura_1.jpg")

# 2: own diagram: cars into the tunnel, the tanker sent up the mountain
import cv2
img = G26.exit_(3.6, 6.0, mode="rule", t0=0.0)
z, cx, cy = 1.5, 1100, 578
cw, ch = int(W / z), int(H / z)
x0, y0 = cx - cw // 2, cy - ch // 2
img = np.ascontiguousarray(cv2.resize(img[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_CUBIC))
img = vignette(img, 0.25)
tag = text_sprite("ESQUEMA", "bebas", 40, (200, 200, 200), True, tracking=3)
over(img, tag, W - tag.w - 30, H - tag.h - 20)
sp = text_sprite("PROHIBIDO ENTRAR", "bebas", 190, YELLOW, True, stroke=8, tracking=4)
over(img, sp, (W - sp.w) // 2, 20)
sp = text_sprite("¿POR QUÉ ELLA NO?", "bebas", 100, WHITE, False, tracking=2)
boxed(img, "¿POR QUÉ ELLA NO?", (W - sp.w) // 2, H - 200, 100, WHITE, RED_)
save(img, "miniatura_2.jpg")
print("ok")
