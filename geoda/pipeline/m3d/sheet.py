import sys, glob, os
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]; fs = sorted(glob.glob(f'{d}/*.jpg'), key=os.path.getmtime)
ims = [Image.open(f).convert('RGB').resize((270, 480)) for f in fs]; n = len(ims); cols = min(n, 7); rows = (n + cols - 1) // cols
c = Image.new('RGB', (cols * 270, rows * 480), (0, 0, 0)); dr = ImageDraw.Draw(c)
for i, (im, f) in enumerate(zip(ims, fs)):
    x, y = (i % cols) * 270, (i // cols) * 480; c.paste(im, (x, y)); dr.rectangle([x, y, x + 120, y + 18], fill=(0, 0, 0)); dr.text((x + 3, y + 3), os.path.basename(f)[:-4], fill=(255, 255, 0))
    for yy in (250 / 4, 1250 / 4): dr.line([x, y + yy, x + 270, y + yy], fill=(255, 0, 255))
c.save(out)
