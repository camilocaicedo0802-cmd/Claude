"""Two thumbnails for the Beartooth Highway (1280x720): python thumbs_bt.py OUT_DIR"""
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


# 1: a motorcycle stopped at the pass, on the real highway (Ben Townsend, CC BY 2.0)
img = kb_frame(load_image("f_4887101538.jpg", "doc"), 0.5, 0.60, 1.05)
yy = np.linspace(0, 1, H)[:, None, None]
img = (img.astype(np.float32) * (0.50 + 0.45 * np.clip((yy - 0.30) / 0.25, 0, 1))).astype(np.uint8)
img = vignette(img, 0.35)
boxed(img, "BEARTOOTH HIGHWAY", 50, 24, 84, (15, 15, 15), YELLOW)
sp = text_sprite("7 CHOQUES EN UN MES", "bebas", 206, YELLOW, True, stroke=8, tracking=4)
over(img, sp, 50, 120)
boxed(img, "Y NINGUNO CON NIEVE", W - 60 - text_sprite("Y NINGUNO CON NIEVE", "bebas", 100, WHITE, False, tracking=2).w, H - 180, 100, WHITE, RED_)
save(img, "miniatura_1.jpg")

# 2: the same highway with snow (Ben Townsend, CC BY 2.0) and with flowers (Yellowstone National Park, public domain)
L_ = kb_frame(load_image("f_4886496239.jpg", "doc"), 0.60, 0.55, 1.1)
R_ = kb_frame(load_image("f_53921975547.jpg", "doc"), 0.62, 0.62, 1.1)
img = np.empty_like(L_)
q = W // 4
img[:, :W // 2] = L_[:, q:q + W // 2]
img[:, W // 2:] = R_[:, q:q + W // 2]
img = (img.astype(np.float32) * 0.80).astype(np.uint8)
img[:, W // 2 - 6:W // 2 + 6] = (240, 240, 240)
for k, (mes, num, col, sub) in enumerate((("MAYO Y JUNIO", "0", (120, 205, 255), "CON NIEVE"), ("JULIO", "7", RED_, "CON SOL Y FLORES"))):
    cx = W // 4 + k * W // 2
    sp = text_sprite(mes, "bebas", 120, WHITE, False, tracking=3)
    boxed(img, mes, cx - sp.w // 2, 130, 120, WHITE, (18, 20, 26))
    sp = text_sprite(num, "bebas", 560, col, True, stroke=14)
    over(img, sp, cx - sp.w // 2, 230)
    sp = text_sprite(sub, "bebas", 100, (15, 15, 15), False, tracking=3)
    boxed(img, sub, cx - sp.w // 2, H - 190, 100, (15, 15, 15), YELLOW)
sp = text_sprite("BEARTOOTH: CHOQUES DE MOTO EN LA ZONA", "bebas", 92, YELLOW, False, tracking=3)
boxed(img, "BEARTOOTH: CHOQUES DE MOTO EN LA ZONA", (W - sp.w) // 2, 6, 92, YELLOW, (18, 20, 26))
save(img, "miniatura_2.jpg")
print("ok")
