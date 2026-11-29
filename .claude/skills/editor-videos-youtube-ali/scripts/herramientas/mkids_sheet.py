import json, os, subprocess, sys, urllib.request
from PIL import Image, ImageDraw, ImageFont
d = json.load(open("work/mixkit.json"))
out = sys.argv[1]; ids = sys.argv[2:]
pv = "work/mksheets/previews"; os.makedirs(pv, exist_ok=True)
f = ImageFont.truetype("assets/fonts/JetBrainsMono.ttf", 14)
cells = []
for i in ids:
    e = d.get(i)
    if not e or not e.get("preview"):
        continue
    mp4 = os.path.join(pv, i + ".mp4")
    if not os.path.exists(mp4):
        try:
            req = urllib.request.Request(e["preview"], headers={"User-Agent": "DocResearchBot/1.0"})
            open(mp4, "wb").write(urllib.request.urlopen(req, timeout=60).read())
        except Exception:
            continue
    try:
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4], capture_output=True, text=True).stdout)
    except ValueError:
        continue
    fr = []
    for k in (0.15, 0.5, 0.85):
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{dur*k:.2f}", "-i", mp4, "-frames:v", "1", "-vf", "scale=200:112:force_original_aspect_ratio=increase,crop=200:112",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
        if len(r.stdout) == 200 * 112 * 3:
            fr.append(Image.frombytes("RGB", (200, 112), r.stdout))
    if fr:
        cells.append((i, dur, e.get("title", "")[:34], fr))
cols = 3
cw = 3 * 202 + 12
rows = (len(cells) + cols - 1) // cols
im = Image.new("RGB", (cols * cw, rows * 134), (18, 18, 18))
dr = ImageDraw.Draw(im)
for n, (i, dur, t, fr) in enumerate(cells):
    x, y = (n % cols) * cw, (n // cols) * 134
    for j, c in enumerate(fr):
        im.paste(c, (x + j * 202, y))
    dr.text((x + 2, y + 114), f"{i} {dur:.0f}s {t}", fill=(255, 220, 80), font=f)
im.save(out, quality=80)
print(len(cells))
