import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
out, step = sys.argv[1], float(sys.argv[2])
files = sys.argv[3:]
f = ImageFont.truetype("/home/user/ls/assets/fonts/JetBrainsMono.ttf", 14)
rows = []
for fn in files:
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", fn], capture_output=True, text=True).stdout.strip() or 0)
    ts = [x * step for x in range(int(d // step) + 1)][:24]
    cells = []
    for t in ts:
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", fn, "-frames:v", "1", "-vf", "scale=192:108", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
        if len(r.stdout) == 192 * 108 * 3:
            cells.append((t, Image.frombytes("RGB", (192, 108), r.stdout)))
    rows.append((os.path.basename(fn), d, cells))
W = 12 * 196
H = sum(((len(c) + 11) // 12) * 126 + 22 for _, _, c in rows)
im = Image.new("RGB", (W, H), (16, 16, 16))
dr = ImageDraw.Draw(im)
y = 0
for name, d, cells in rows:
    dr.text((4, y + 2), f"{name}  {d:.0f}s", fill=(255, 220, 80), font=f)
    y += 22
    for i, (t, c) in enumerate(cells):
        x, yy = (i % 12) * 196, y + (i // 12) * 126
        im.paste(c, (x, yy))
        dr.text((x + 3, yy + 108), f"{t:.0f}", fill=(200, 200, 200), font=f)
    y += ((len(cells) + 11) // 12) * 126
im.save(out, quality=80)
