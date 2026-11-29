import sys, numpy as np, cv2
sys.path.insert(0, '.')
import gfx18 as G
from PIL import Image
tests = [
 ("pond 2", lambda: G.lake(2.0, 6, "pond")), ("pond 4.6", lambda: G.lake(4.6, 6, "pond")),
 ("brakes 1.6", lambda: G.lake(1.6, 8, "brakes", fall_t=3.0)), ("brakes 3.5", lambda: G.lake(3.5, 8, "brakes", fall_t=3.0)),
 ("brakes 4.2", lambda: G.lake(4.2, 8, "brakes", fall_t=3.0)), ("sink 6", lambda: G.lake(6.0, 8, "brakes", fall_t=3.0)),
 ("layers 3", lambda: G.lake(3.0, 8, "layers")), ("layers 7", lambda: G.lake(7.0, 8, "layers")),
 ("kid 2", lambda: G.lake(2.0, 6, "kid")), ("kid 4", lambda: G.lake(4.0, 6, "kid")),
 ("divers 2", lambda: G.lake(2.0, 6, "divers")), ("divers 4", lambda: G.lake(4.0, 6, "divers")),
 ("probe 3", lambda: G.lake(3.0, 5, "probe")), ("depth 3", lambda: G.lake(3.0, 5, "depth")),
 ("recover 3", lambda: G.lake(3.5, 5, "recover")), ("oxygen 2", lambda: G.lake(2.5, 5, "oxygen")),
 ("today 2", lambda: G.lake(2.0, 5, "today")), ("shay 3", lambda: G.shay(3.0, 5)),
 ("sonar p 3", lambda: G.sonar(3.0, 8, "passes")), ("sonar p 7", lambda: G.sonar(7.5, 8, "passes")),
 ("sonar s 4", lambda: G.sonar(4.0, 6, "screen")),
 ("cove", lambda: G.cove(2.0, 4, cams=((0, -122.075, 48.003, 9.0),), mill=0.5, pond=0.8, spur=1.0, ditch=1.2)),
 ("cove close", lambda: G.cove(3.0, 4, cams=((0, -122.068, 48.0145, 2.2),), mill=0.5, pond=0.8, spur=1.0, ditch=1.2)),
 ("doors", lambda: G.doors(4.0, 5)), ("whose", lambda: G.whose(3.0, 4)), ("oregon", lambda: G.oregon(3.0, 4)),
 ("money", lambda: G.money(3.0, 4)), ("two", lambda: G.two_sides(3.0, 4)),
]
sel = sys.argv[2:] if len(sys.argv) > 2 else None
ims = []
for name, f in tests:
    if sel and not any(s in name for s in sel):
        continue
    im = f()
    im = cv2.resize(im, (640, 360), interpolation=cv2.INTER_AREA)
    cv2.putText(im, name, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
    ims.append(im)
cols = 4
rows = (len(ims) + cols - 1) // cols
sheet = np.zeros((rows * 360, cols * 640, 3), np.uint8)
for i, im in enumerate(ims):
    sheet[(i // cols) * 360:(i // cols + 1) * 360, (i % cols) * 640:(i % cols + 1) * 640] = im
Image.fromarray(sheet).save(sys.argv[1], quality=85)
print("ok", len(ims))
