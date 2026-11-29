"""Two thumbnails for La locomotora de Lake Stevens (1280x720): python thumbs_ls.py OUT_DIR"""
import sys
sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from engine import H, W, WHITE, YELLOW, kb_frame, load_image, over, rounded_rect_sprite, text_sprite
import gfx18 as G18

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


# 1: the cove in section, the engine buried in the mud, divers swimming above (recreation)
img = np.zeros((H, W, 3), np.uint8)
G18._sky_water(img, 2.0, G18.BOT0, murk=0.35)
ry = G18._rest_y(G18.BOT0)
G18.loco_lying(img, 1260, ry, rust=0.2)
mud = img.copy()
G18._mud(mud, G18.BOT1, G18.BOT0, 2.0)
img = (img.astype(np.float32) * 0.35 + mud.astype(np.float32) * 0.65).astype(np.uint8)
G18.loco_lying(img, 1260, ry, ghost=True, col=(236, 196, 110), rust=0)
G18._diver(img, 980, G18.BOT1 - 80, ang=0.0, s=1.3, torch=True, t=0.4)
img = kb_frame(img, 0.6, 0.66, 1.45)
G18._tag(img, "RECREACIÓN")
img = vignette(img, 0.4)
boxed(img, "¿POR QUÉ NADIE LA SACA?", 50, 24, 100, (15, 15, 15), YELLOW)
sp = text_sprite("UN TREN BAJO EL LAGO", "bebas", 170, WHITE, True, stroke=8, tracking=4)
over(img, sp, 40, 190)
boxed(img, "60 TONELADAS · 14 PIES DE LODO", 50, H - 190, 84, WHITE, RED_)
save(img, "miniatura_1.jpg")

# 2: archival geared locomotive + the legend
img = kb_frame(load_image("w_Shay_locomotive_No_5_Mud_Bay_Logging_Company_Olympia.jpg", "archival"), 0.55, 0.5, 1.08)
img = (img.astype(np.float32) * 0.72).astype(np.uint8)
img = vignette(img, 0.6)
sp = text_sprite("80 AÑOS", "bebas", 230, YELLOW, True, stroke=8, tracking=6)
over(img, sp, 60, 20)
sp2 = text_sprite("NADIE LES CREÍA", "bebas", 140, WHITE, True, stroke=6, tracking=4)
over(img, sp2, 70, 270)
boxed(img, "HASTA QUE LLEGÓ LA MARINA", 70, 800, 96, (15, 15, 15), YELLOW)
save(img, "miniatura_2.jpg")
print("ok")
