"""usage: python3 clipsheet.py OUT.jpg N clip1.mp4 clip2.mp4 ...  (N frames per clip, one row per clip)"""
import subprocess, sys, numpy as np
from PIL import Image, ImageDraw
out, n, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
tw, th = 240, 135
rows = []
for f in files:
    d = float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout or 0)
    tiles = []
    for i in range(n):
        t = d * (i + 0.5) / n
        r = subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.2f}','-i',f,'-frames:v','1','-vf',f'scale={tw}:{th}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True)
        im = Image.fromarray(np.frombuffer(r.stdout,np.uint8).reshape(th,tw,3)).copy() if len(r.stdout)==tw*th*3 else Image.new('RGB',(tw,th))
        ImageDraw.Draw(im).text((3,3), f"{f.split('/')[-1][:-4]} {t:.1f}", fill=(255,255,0)); tiles.append(im)
    rows.append(tiles)
sh = Image.new('RGB', (tw*n, th*len(rows)))
for i, r in enumerate(rows):
    for j, t in enumerate(r): sh.paste(t, (j*tw, i*th))
sh.save(out, quality=82)
