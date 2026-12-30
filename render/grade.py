# Grades the renders like a cheap home security camera: wide-lens bulge, faded colour, noise, compression; IR at night.
import os, sys, glob, io
import numpy as np, cv2
from PIL import Image
SRC, DST = sys.argv[1], sys.argv[2]
os.makedirs(DST + "/w", exist_ok=True); os.makedirs(DST + "/s", exist_ok=True)
SQ = {"c1": 0.50, "c2": 0.50, "c3": 0.66, "c4": 0.55, "c5": 0.45, "c6": 0.55}   # where the square crop centres, as a share of the width
H, W = 364, 768
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
nx, ny = (xx - W / 2) / (W / 2), (yy - H / 2) / (W / 2)
r2 = nx * nx + ny * ny; k = 0.06
MAPX = (W / 2 + nx * (1 - k * r2) * (W / 2) * 1.02).astype(np.float32)
MAPY = (H / 2 + ny * (1 - k * r2) * (W / 2) * 1.02).astype(np.float32)
VIG = (1 - 0.28 * r2)[..., None].clip(0, 1)
def jpeg_crush(img, q):
    ok, enc = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, q]); return cv2.imdecode(enc, cv2.IMREAD_COLOR)
def wdr(a, top=255.0):   # 夜のベランダのカメラ。暗い所だけを自動で増感し、明るい部屋の中は白く飛ばさない。灯りは足さない。返り値は (写真, 増感で目立つざらつき)
    y = np.maximum(cv2.GaussianBlur(a.max(2), (0, 0), 1.2) / top, 1e-4); g = 1 + 6.5 / (1 + (y / .055) ** 1.5); g = g[..., None]
    b = a / top * 255; m = b.mean(2, keepdims=True); t = ((g - 1) / 6.5).clip(0, 1) * .5   # 増感した所は、色も薄くなる
    return (b * (1 - t) + m * t) * g, 1 + (g - 1) * .22
rng = np.random.default_rng(5)
for f in sorted(glob.glob(SRC + "/*.png")):
    n = os.path.basename(f)[:-4]; light = n.split("~")[0].rsplit("_", 1)[1]
    raw = cv2.imread(f, cv2.IMREAD_ANYDEPTH | cv2.IMREAD_COLOR)                 # 夜のベランダだけ16ビット（shoot.py）
    a, grain = raw.astype(np.float32) / (257 if raw.dtype == np.uint16 else 1), 1
    if n.startswith("c3_") and light in ("lit", "glow"): a, grain = wdr(a); grain = cv2.remap(grain.astype(np.float32), MAPX, MAPY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)[..., None]
    a = cv2.remap(a, MAPX, MAPY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if light == "dark":
        g = a @ np.array([.11, .59, .3], np.float32)
        g = np.clip(g / max(np.percentile(g, 99.5), 1), 0, 1) ** 0.8 * 235
        g = g[..., None] * (1 - 0.55 * r2)[..., None].clip(0, 1)
        g = cv2.GaussianBlur(g, (0, 0), 0.7)[..., None] + rng.normal(0, 9, (H, W, 1))
        out = np.concatenate([g * 0.97, g, g * 0.95], 2)
    else:
        if light == "glow": a = 255 * (a / 255) ** 0.78   # 暗い部屋で増感したカメラ
        m = a.mean(2, keepdims=True); sat = 0.82 if light == "day" else 0.75
        a = (a * sat + m * (1 - sat))
        if light == "day": a = np.clip((a - 6) * 1.06, 0, 255)                  # a little crushed
        else: a = np.clip(a * 1.15 + np.array([4, 2, -2], np.float32), 0, 255)  # fluorescent, slightly green
        a = cv2.GaussianBlur(a, (0, 0), 0.6) * 1.0
        out = a * VIG + rng.normal(0, 4 if light == "day" else 6, (H, W, 1)) * grain
    out = jpeg_crush(np.clip(out, 0, 255).astype(np.uint8), 38)                # cheap camera stream
    out = cv2.cvtColor(out, cv2.COLOR_BGR2RGB); im = Image.fromarray(out)
    im.save(f"{DST}/w/{n}.jpg", quality=80)
    cx = int(SQ[n[:2]] * W); x0 = max(0, min(W - H, cx - H // 2)); im.crop((x0, 0, x0 + H, H)).save(f"{DST}/s/{n}.jpg", quality=82)
print(len(glob.glob(DST + "/w/*.jpg")))
