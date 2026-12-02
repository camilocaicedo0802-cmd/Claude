#!/bin/bash
# GEO-MOFU-A4-05 · insertos compuestos (antes de build.py). G = carpeta de trabajo (~/.geoda_work).
set -e; G=$(cat ~/.geoda_work); cd $G/a405/tmp
# 1) moño fotorrealista (g45_bow, fondo verde) -> recorte con alfa
python3 - <<'PY'
import numpy as np, os
from PIL import Image, ImageFilter
G = open(os.path.expanduser('~/.geoda_work')).read().strip()
im = np.array(Image.open(f'{G}/hf/g45_bow_0.png').convert('RGB')).astype(np.float32); r, g, b = im[..., 0], im[..., 1], im[..., 2]
a = np.clip(1 - ((g - np.maximum(r, b)) - 30) / 90, 0, 1); A = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
im[..., 1] = np.minimum(g, np.maximum(r, b) + 8); o = Image.fromarray(im.clip(0, 255).astype(np.uint8)).convert('RGBA'); o.putalpha(A); o = o.crop(o.getbbox())
o.resize((170, int(o.height * 170 / o.width)), Image.LANCZOS).save('bow170.png')
PY
# 2) cierre K8: mesa del podcast (Kling) + 3 GEODA reales (tubo, tinte cálido) + moño sobre la 1.ª y la 3.ª (pop-in)
EC_TINT=0.97,0.88,0.75 python3 $G/tools/endcard_anim.py $G/hf/k45_mesa_0.mp4 cta_k8_base.mp4 7.0 410 1150 320,540,760 tubo
ffmpeg -v error -y -i cta_k8_base.mp4 -loop 1 -i bow170.png -loop 1 -i bow170.png -filter_complex "\
[1]format=rgba,scale=w='170*max(0.01\,if(lt(t\,0.35)\,0\,min(1.15\,(t-0.35)/0.18)-if(gt(t\,0.53)\,min(0.15\,(t-0.53)/0.12)\,0)))':h=-1:eval=frame[b1];\
[2]format=rgba,hflip,scale=w='170*max(0.01\,if(lt(t\,0.6)\,0\,min(1.15\,(t-0.6)/0.18)-if(gt(t\,0.78)\,min(0.15\,(t-0.78)/0.12)\,0)))':h=-1:eval=frame[b2];\
[0][b1]overlay=x='320-w/2':y='758-h/2':eval=frame:shortest=1[v1];[v1][b2]overlay=x='760-w/2':y='758-h/2':eval=frame:shortest=1,format=yuv420p" \
  -c:v libx264 -crf 14 -preset veryfast -t 7 cta_k8_real.mp4
# 3) ducha (Kling) a 0,65x + X roja con rebote
python3 -c "import sys; sys.path.insert(0,'$G'); import builder as B; B.big_x(420).save('bigx420.png')"
ffmpeg -v error -y -i $G/hf/k45_ducha_0.mp4 -loop 1 -i bigx420.png -filter_complex "\
[0]setpts=PTS/0.65,fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[bg];\
[1]format=rgba,scale=w='420*max(0.01\,if(lt(t\,0.35)\,0\,min(1.15\,(t-0.35)/0.16)-if(gt(t\,0.51)\,min(0.15\,(t-0.51)/0.1)\,0)))':h=-1:eval=frame[x];\
[bg][x]overlay=x='540-w/2':y='820-h/2':eval=frame:shortest=1,format=yuv420p" -c:v libx264 -crf 14 -preset veryfast -t 3.5 ducha_x.mp4
# 4) caída 3D (cp m3d_a405.js $G/m3d/a405.js; jobs/a405_b6.json = {"mod":"a405","scene":"b6","dur":3.0})
cd $G/m3d && bash runjobs.sh out405 jobs_405.txt
