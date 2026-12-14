"""YouTube thumbnail (1280x720) for the registration tutorial."""
import os, sys
os.environ['FMT'] = 'h'
import numpy as np, cv2
from PIL import Image
import reel8 as R
from reel8 import *

def thumb(out):
    ph = photo_bg('verde_ext.jpg', 0)
    c = ph * 0.85
    x = np.arange(W, dtype=np.float32)
    a = (np.clip((1150 - x) / 520, 0, 1) ** 0.9 * 0.96)[None, :, None]
    c = c * (1 - a) + grad_bg('dark') * a
    blobs(c, 0.0, BLOBS)
    # filled-in host panel, tilted in 3D on the right
    arr = ui('u8', 'host_panel', 1, False, False, len(ui8.NAME), len(ui8.LOC), sum(len(s) for s in ui8.DESC), True, len(ui8.PRICE),
             7, 4, len(ui8.AV_DAYS), 'price', 0, False)
    card(c, arr, (1490, 600, 1000, 8, -22, 4, 0.5, 0.5), shadow=0.6)
    # headline
    bd = badge('TUTORIAL PASO A PASO', 30)
    paste(c, bd, 90 + bd.shape[1] / 2, 205, 1.0, 0, 1.0)
    put(c, get('Registra tu', 'wb', 118), 84, 395, 1.0, 1.0, 0)
    put(c, get('negocio', 'g', 230), 70, 640, 1.0, 1.0, 0)
    put(c, get('en Cabany', 'wb', 118), 84, 800, 1.0, 1.0, 0)
    st = stamp()
    paste(c, st, 1640, 175, 0.72, -8, 1.0)
    paste(c, logo_arr('white', 300), 240, 960, 1.0, 0, 0.95)
    im = Image.fromarray((np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((1280, 720), Image.LANCZOS)
    im.save(out, quality=95)

if __name__ == '__main__':
    thumb(sys.argv[1])
