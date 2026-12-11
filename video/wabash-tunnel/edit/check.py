import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline
from engine import IMG, VID
shots = timeline.build()
starts = [s.start for s in shots]
print("shots", len(shots))
srt = sorted(shots, key=lambda s: s.start)
bad = 0
for a, b in zip(srt, srt[1:]):
    d = b.start - a.start
    if d < 0.6:
        print(f"SHORT {a.start:8.2f} -> {b.start:8.2f} ({d:.2f}s)")
        bad += 1
print("last start", srt[-1].start)
src = open("timeline.py").read()
for f in sorted(set(re.findall(r'"([ufl]_[^"]+\.jpg)"', src))):
    if not os.path.exists(os.path.join(IMG, timeline.res(f))):
        print("MISSING IMG", f)
for f in sorted(set(re.findall(r'vid\("([^"]+)"', src))):
    if not os.path.exists(os.path.join(VID, f"mk_{f}.mp4")):
        print("MISSING VID", f)
# clips that run out before their shot ends (the last frame freezes): start + length × speed > clip length
import subprocess
_dur = {}
for i, s in enumerate(srt):
    b = s.base
    if not any(c.__name__ == "Video" for c in type(b).__mro__) or not isinstance(getattr(b, "path", None), str):
        continue
    p = b.path if os.path.isabs(b.path) else os.path.join(VID, b.path)
    if not os.path.exists(p):
        continue
    if p not in _dur:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True)
        _dur[p] = float(r.stdout.strip() or 0)
    end = srt[i + 1].start if i + 1 < len(srt) else getattr(timeline, "TOTAL", s.start + 5)
    need = getattr(b, "start", 0.0) + (end - s.start) * getattr(b, "speed", 1.0)
    if need > _dur[p] + 0.05:
        print(f"CLIP CORTO {s.start:8.2f} {os.path.basename(p)}: pide hasta {need:.1f}s y dura {_dur[p]:.1f}s")
