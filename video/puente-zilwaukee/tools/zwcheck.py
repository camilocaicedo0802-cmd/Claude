import os, sys
sys.path.insert(0, "/home/user/zw/edit")
os.chdir("/home/user/zw/edit")
import timeline as T
S = T.build()
S = sorted(S, key=lambda s: s.start)
ends = [s.start for s in S[1:]] + [T.TOTAL]
miss = set()
from gfx import Still, Framed
long_ = []
for s, e in zip(S, ends):
    b = s.base
    p = getattr(b, "path", None)
    d = e - s.start
    if isinstance(b, (Still, Framed)) and p and not os.path.exists(os.path.join(T.IMG, os.path.basename(p))):
        miss.add(os.path.basename(p))
    kind = type(b).__name__
    if d > 6.5 or d < 0.8:
        long_.append((round(s.start, 2), round(d, 2), kind, os.path.basename(p or "")))
print("shots", len(S))
print("missing imgs", sorted(miss))
print("missing vids/themes", sorted(set(T.MISSING)))
intro = [e - s.start for s, e in zip(S, ends) if s.start < 120]
print("intro(<120s) shots", len(intro), "avg", round(sum(intro) / len(intro), 2), "max", round(max(intro), 2))
for x in long_:
    print("DUR", x)
print("---- intro shots > 3.1 s")
for s, e in zip(S, ends):
    if s.start < 122 and e - s.start > 3.1:
        print(round(s.start, 2), round(e - s.start, 2), type(s.base).__name__, os.path.basename(getattr(s.base, "path", "") or ""))
import words
for a, b in ((83.5, 88.5), (238.5, 248), (241, 247)):
    print([(w_["word"] if isinstance(w_, dict) else w_) for w_ in []])
