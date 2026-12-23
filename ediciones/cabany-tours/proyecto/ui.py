"""Recreation of the 'Tours' section of cabanypanama.com on a phone (no prices: none were given)."""
import functools, math
from PIL import Image, ImageDraw
import mob as M
from mob import Scr, icon, chrome, site_header, bottom_nav, S, SW, SH, G_LIGHT, G_LINE, GREY, BG
from lib import rgb, GREEN, LIME_B, WHITE, INK
TOURS = [dict(img='volcan.jpg', nm='Volcán Barú en 4x4', pl='Chiriquí, Panamá', tag=['Desayuno incluido', 'Amanecer'], ch=[('car', 'Subida en 4x4'), ('kitchen', 'Desayuno en la cima'), ('star', 'Amanecer sobre las nubes')], ds=['Sube al punto más alto de Panamá,', 've salir el sol y desayuna en la cima.']),
         dict(img='rio.jpg', nm='River Tubing', pl='Chiriquí, Panamá', tag=['Aventura', 'En grupo'], ch=[('star', 'Rápidos y adrenalina'), ('users', 'Ideal con amigos'), ('pin', 'Río de Chiriquí')], ds=['Tú, un flotador y la corriente', 'del río. ¡Pura adrenalina!']),
         dict(img='gualaca.jpg', nm='Aguas calientes', pl='Gualaca, Chiriquí', tag=['Naturaleza', 'Relax'], ch=[('star', 'Pozas naturales'), ('pin', 'Entre árboles y piedras'), ('heart', 'Para desconectarte')], ds=['Relájate en pozas de agua tibia', 'rodeadas de naturaleza.'])]
W4 = WHITE + (255,); G4 = GREEN + (255,); L4 = LIME_B + (255,); I4 = INK + (255,)

@functools.lru_cache(maxsize=30)
def s_tours(off, hl, pressed):
    c = Scr(BG)
    y = 178 - off
    c.text((18, y + 28), 'Tours', 800, 26, I4, 'lm'); c.text((18, y + 54), 'Vive Chiriquí con experiencias reales', 500, 12.5, GREY + (255,), 'lm')
    x = 18
    for k, lab in enumerate(['Todos', 'Aventura', 'Naturaleza', 'Agua']):
        w = c.tlen(lab, 700, 12) + 28; c.rr((x, y + 72, x + w, y + 102), 15, fill=G4 if k == 0 else W4, outline=None if k == 0 else G_LINE + (255,), width=1); c.text((x + w / 2, y + 87), lab, 700, 12, W4 if k == 0 else I4, 'mm'); x += w + 8
    for k, T in enumerate(TOURS):
        cy = y + 118 + k * 262
        if cy > SH or cy < -270: continue
        c.shadow_box((16, cy, SW - 16, cy + 248), 20, 9, 46, 4)
        c.rr((16, cy, SW - 16, cy + 248), 20, fill=W4, outline=L4 if k == hl else None, width=3.4)
        c.photo(T['img'], (22, cy + 6, SW - 22, cy + 146), 16, .5, .5)
        x = 32
        for g in T['tag']:
            w = c.tlen(g, 700, 10) + 18; c.rr((x, cy + 16, x + w, cy + 38), 11, fill=L4 if g == T['tag'][0] else W4); c.text((x + w / 2, cy + 27), g, 700, 10, G4, 'mm'); x += w + 6
        c.text((30, cy + 168), T['nm'], 800, 17, I4, 'lm'); icon(c, 'pin', 37, cy + 191, 11, GREY + (255,), 1.5); c.text((48, cy + 191), T['pl'], 500, 12, GREY + (255,), 'lm')
        on = k == hl and pressed; c.rr((30, cy + 206, SW - 30, cy + 238), 16, fill=(L4 if on else G4)); c.text((SW / 2, cy + 222), 'Ver tour', 700, 13, G4 if on else W4, 'mm')
    chrome(c); site_header(c); bottom_nav(c, 1)
    return c.done()
def card_pt(k, off): return (195, 178 - off + 118 + k * 262 + 222)

@functools.lru_cache(maxsize=12)
def s_tour(k, pressed):
    T = TOURS[k]; c = Scr(WHITE)
    c.photo(T['img'], (0, 96, SW, 400), 0, .5, .5); chrome(c)
    for x, ic in ((34, 'back'), (SW - 74, 'share'), (SW - 34, 'heart')):
        c.ellipse((x - 17, 108, x + 17, 142), fill=W4); icon(c, ic, x, 125, 13, I4, 1.8)
    c.rr((0, 380, SW, SH), 26, fill=W4)
    c.text((22, 414), T['nm'], 800, 23, I4, 'lm'); icon(c, 'pin', 30, 442, 13, GREY + (255,), 1.6); c.text((44, 442), T['pl'], 500, 13, GREY + (255,), 'lm')
    for i, (ic, lab) in enumerate(T['ch']):
        y = 466 + i * 54; c.rr((20, y, SW - 20, y + 46), 14, fill=G_LIGHT + (255,)); c.ellipse((30, y + 8, 60, y + 38), fill=G4); icon(c, ic, 45, y + 23, 13, W4, 1.7); c.text((74, y + 23), lab, 700, 14, G4, 'lm')
    for i, l in enumerate(T['ds']): c.text((22, 648 + i * 21), l, 500, 13.5, GREY + (255,), 'lm')
    c.line([(0, SH - 104), (SW, SH - 104)], G_LINE + (255,), 1)
    c.rr((20, SH - 88, SW - 20, SH - 34), 27, fill=L4 if pressed else G4); c.text((SW / 2, SH - 61), 'Reservar', 800, 17, G4 if pressed else W4, 'mm')
    return c.done()
RES_PT = (195, SH - 61)

@functools.lru_cache(maxsize=16)
def s_ok(k, q):
    T = TOURS[k]; c = Scr(WHITE); chrome(c); site_header(c); p = q / 8
    r = 52 * p; c.ellipse((SW / 2 - r - 12, 290 - r - 12, SW / 2 + r + 12, 290 + r + 12), fill=G_LIGHT + (255,)); c.ellipse((SW / 2 - r, 290 - r, SW / 2 + r, 290 + r), fill=L4)
    if p > .5: icon(c, 'check', SW / 2, 290, 54, G4, 7)
    c.text((SW / 2, 386), '¡Tour reservado!', 800, 25, I4, 'mm'); c.text((SW / 2, 416), 'Tu próxima aventura te espera', 500, 14, GREY + (255,), 'mm')
    c.shadow_box((20, 448, SW - 20, 560), 18, 9, 46, 4); c.rr((20, 448, SW - 20, 560), 18, fill=W4); c.photo(T['img'], (30, 458, 134, 550), 12)
    c.text((146, 486), T['nm'], 800, 15, I4, 'lm'); c.text((146, 508), T['pl'], 500, 12, GREY + (255,), 'lm'); c.rr((146, 522, 146 + 92, 544), 11, fill=L4); c.text((192, 533), 'Reservado', 700, 11, G4, 'mm')
    bottom_nav(c, 1); return c.done()
