import sys
sys.path.insert(0, '.')
from PIL import Image, ImageDraw, ImageFont
import render
shots = render.build(1109.29)
ts = [float(x) for x in sys.argv[2:]]
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
tiles = []
for T in ts:
    fr = render.frame_at(shots, T, int(T * 30), set())
    im = Image.fromarray(fr).resize((480, 270))
    ImageDraw.Draw(im).text((4, 4), f"{T:.1f}", fill=(255, 220, 0), font=font)
    tiles.append(im)
cols = 4
sh = Image.new('RGB', (480 * cols, 270 * ((len(tiles) + cols - 1) // cols)))
for i, t in enumerate(tiles):
    sh.paste(t, ((i % cols) * 480, (i // cols) * 270))
sh.save(sys.argv[1], quality=82)
