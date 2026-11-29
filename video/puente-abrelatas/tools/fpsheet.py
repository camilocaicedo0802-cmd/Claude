"""Contact sheets of Freepik video candidates: 3 frames from each watermark-free preview, grouped by query."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
W = '/home/user/pa/work'
items = json.load(open(f'{W}/fp_all.json'))
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)

def tile(o):
    fn = f"{W}/fpprev/{o['id']}.jpg"
    if os.path.exists(fn):
        return fn
    mp = f"{W}/fpprev/{o['id']}.mp4"
    r = subprocess.run(['curl', '-sS', '-L', '-m', '90', '-A', 'DocResearchBot/1.0', '-o', mp, o['prev']], capture_output=True)
    if r.returncode or not os.path.exists(mp):
        return None
    try:
        d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp], capture_output=True, text=True).stdout.strip())
    except ValueError:
        return None
    ims = []
    for k in (0.15, 0.5, 0.85):
        p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(d * k), '-i', mp, '-frames:v', '1', '-vf', 'scale=256:144:force_original_aspect_ratio=decrease,pad=256:144:(ow-iw)/2:(oh-ih)/2', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
        try:
            from io import BytesIO
            ims.append(Image.open(BytesIO(p.stdout)).convert('RGB'))
        except Exception:
            ims.append(Image.new('RGB', (256, 144)))
    t = Image.new('RGB', (768, 164), (20, 20, 20))
    for i, im in enumerate(ims):
        t.paste(im, (i * 256, 20))
    dr = ImageDraw.Draw(t)
    dr.text((4, 2), f"{o['id']}  {d:.0f}s  {o['title'][:70]}", fill=(255, 220, 0), font=font)
    t.save(fn, quality=80)
    os.remove(mp)
    o['dur'] = d
    return fn

with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(tile, items))
ok = [(o, f) for o, f in zip(items, res) if f]
print('tiles', len(ok), 'of', len(items))
json.dump(items, open(f'{W}/fp_all.json', 'w'), ensure_ascii=False, indent=0)
# sheets: 2 columns x 14 rows = 28 clips, ordered by query
ok.sort(key=lambda x: x[0]['q'])
for s in range(0, len(ok), 28):
    chunk = ok[s:s + 28]
    sh = Image.new('RGB', (768 * 2 + 10, 164 * 14), (0, 0, 0))
    for j, (o, f) in enumerate(chunk):
        sh.paste(Image.open(f), ((j % 2) * 778, (j // 2) * 164))
    sh.save(f'{W}/fpsheets/fp_{s // 28:02d}.jpg', quality=72)
print('sheets', (len(ok) + 27) // 28)
