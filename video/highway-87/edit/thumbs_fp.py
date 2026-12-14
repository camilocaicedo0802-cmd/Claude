"""Two thumbnails for Foothills Parkway (1280x720): python thumbs_fp.py OUT_DIR"""
import sys
sys.path.insert(0, '.')
import numpy as np
from PIL import Image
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


# 1: the parkway curving into the clouds (NPS photo) + the question
img = kb_frame(load_image("f_31031304287.jpg", "doc"), 0.62, 0.55, 1.12)
img = vignette(img, 0.55)
dark = np.linspace(0.45, 1.0, W, dtype=np.float32)[None, :, None]
img = (img.astype(np.float32) * dark).astype(np.uint8)
boxed(img, "+80 AÑOS ESPERANDO", 50, 24, 100, (15, 15, 15), YELLOW)
sp = text_sprite("LA CARRETERA", "bebas", 190, WHITE, True, stroke=8, tracking=4)
over(img, sp, 40, 180)
sp = text_sprite("QUE NO TERMINAN", "bebas", 150, WHITE, True, stroke=8, tracking=4)
over(img, sp, 44, 370)
boxed(img, "FALTAN 33 MILLAS", 50, H - 200, 96, WHITE, RED_)
save(img, "miniatura_1.jpg")

# 2: the map from the video (built ends in yellow, the gap dashed in red) + the hook
import render
shots = render.build(1129.98)
T = 35.6
img = render.frame_at(shots, T, int(T * 30), set()).copy()
img = kb_frame(img, 0.64, 0.56, 1.32)
fade = np.ones((H, 1, 1), np.float32)
fade[:210, 0, 0] = 0.0
fade[210:340, 0, 0] = np.linspace(0.0, 0.85, 130)
fade[H - 260:, 0, 0] = np.linspace(0.85, 0.2, 260)
img = (img.astype(np.float32) * fade).astype(np.uint8)
sp = text_sprite("¿POR QUÉ NO LA TERMINAN?", "bebas", 150, YELLOW, True, stroke=8, tracking=4)
over(img, sp, (W - sp.w) // 2, 40)
boxed(img, "33 MILLAS DE BOSQUE EN MEDIO", (W - 1150) // 2, H - 220, 100, WHITE, RED_)
save(img, "miniatura_2.jpg")
print("ok")
