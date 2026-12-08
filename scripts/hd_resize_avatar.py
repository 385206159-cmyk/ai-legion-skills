import os, glob
from PIL import Image, ImageFilter
SRC = r"F:\cc\products\_dsh_home\out\screen\ps_raw"
DST = r"F:\cc\products\_dsh_home\out\screen\presenter_hd"
for sid in ("P1", "P2"):
    o = os.path.join(DST, sid)
    os.makedirs(o, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(SRC, sid, "*.jpg"))):
        im = Image.open(f).convert("RGB")
        im = im.resize((1080, 1080), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.5, percent=55, threshold=2))
        im.save(os.path.join(o, os.path.basename(f)[:-4] + ".jpg"), quality=92)
    print(sid, len(os.listdir(o)))
