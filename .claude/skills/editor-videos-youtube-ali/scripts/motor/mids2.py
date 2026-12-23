"""Middle frame of every shot, 6x6 per sheet at 480x270, with the words spoken during the shot."""
import sys, json, traceback
sys.path.insert(0, '.')
from PIL import Image, ImageDraw, ImageFont
import render
import timeline
out = sys.argv[1]
lo = int(sys.argv[2]) if len(sys.argv) > 2 else 0
hi = int(sys.argv[3]) if len(sys.argv) > 3 else 10 ** 6
shots = render.build(timeline.TOTAL)
W_ = json.load(open('../work/words.json'))
words = [dict(word=w['w'], start=w['s']) for seg in W_ for w in seg.get('words', [])]
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
small = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
for k in range(lo, min(hi, len(shots)), 36):
    sh = Image.new('RGB', (480 * 6, 330 * 6), (20, 20, 20))
    for j, i in enumerate(range(k, min(k + 36, hi, len(shots)))):
        s = shots[i]
        T = s.start + (s.end - s.start) * 0.62
        try:
            fr = render.frame_at(shots, T, int(T * 30), set())
            im = Image.fromarray(fr).resize((480, 270))
        except Exception as e:
            print('ERR shot', i, round(s.start, 2), repr(e)[:200]); traceback.print_exc(limit=3)
            im = Image.new('RGB', (480, 270), (120, 0, 0))
        s.base.close()
        d = ImageDraw.Draw(im); d.rectangle([0, 0, 130, 20], fill=(0, 0, 0))
        d.text((3, 2), f"{i} {s.start:.1f}-{s.end:.1f}", fill=(255, 220, 0), font=font)
        x, y = (j % 6) * 480, (j // 6) * 330
        sh.paste(im, (x, y))
        txt = " ".join(w.get('word', w.get('w', '')).strip() for w in words if s.start - 0.2 <= w.get('start', w.get('s', 0)) < s.end)
        dd = ImageDraw.Draw(sh)
        line, lines = "", []
        for wd in txt.split():
            if len(line) + len(wd) > 62:
                lines.append(line); line = wd
            else:
                line = (line + " " + wd).strip()
        lines.append(line)
        for q, l in enumerate(lines[:4]):
            dd.text((x + 4, y + 272 + q * 14), l, fill=(220, 220, 220), font=small)
    sh.save(f"{out}/m_{k // 36:02d}.jpg", quality=80)
    print('sheet', k // 36, flush=True)
print('done', len(shots))
