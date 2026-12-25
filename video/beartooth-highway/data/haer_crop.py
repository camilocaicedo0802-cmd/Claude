import glob, os, shutil
import cv2, numpy as np
os.makedirs("/home/user/bt/work/haer_orig", exist_ok=True)
for p in sorted(glob.glob("/home/user/bt/assets/img/l_364*p.jpg") + glob.glob("/home/user/bt/assets/img/l_1012*p.jpg")):
    o = "/home/user/bt/work/haer_orig/" + os.path.basename(p)
    if not os.path.exists(o):
        shutil.copy(p, o)
    im = cv2.imread(o)
    h, w = im.shape[:2]
    x0, x1, y0, y1 = int(w * .065), int(w * .895), int(h * .115), int(h * .925)
    cv2.imwrite(p, im[y0:y1, x0:x1], [1, 94])
