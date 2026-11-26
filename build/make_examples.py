"""Invented example images for the page's examples, written into examples.js as data URLs (a private Hugging Face
Space can't fetch its own files, so they travel inside a plain script).

  python3 build/make_examples.py path/to/osint-visuals/skills/shadow-diagram/scripts/shadow.py   (needs Pillow)

- a "photo" with invented Exif metadata: Nairobi, camera clock 2026-08-10 16:31:05 +03:00, GPS fix at the same moment;
- a side-on London scene with a post and its shadow, for the shadow-length example;
- a straight-down scene whose shadow is drawn from the real sun position at 08:30 (UTC+03:00) on 10 Aug 2026 in Nairobi,
  with the image rotated so that north is not at the top.
Both are drawings, not photographs."""
import base64, importlib.util, io, json, math, os, sys
from datetime import datetime, timezone, timedelta
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
spec = importlib.util.spec_from_file_location("shadow", sys.argv[1]); sh = importlib.util.module_from_spec(spec); spec.loader.exec_module(sh)
LAT, LON = -1.2864, 36.8172

def data_url(im, fmt="JPEG", **kw):
    b = io.BytesIO(); im.save(b, fmt, **kw); return f"data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}"

# ---- 1. a side-on scene with invented metadata
W, H = 900, 600
im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
for y in range(380):                                   # sky
    t = y / 380; d.line([(0, y), (W, y)], fill=(int(120 + 80 * t), int(170 + 60 * t), int(225 + 20 * t)))
d.rectangle([0, 380, W, H], fill=(150, 135, 105))       # dusty ground
d.polygon([(0, 380), (200, 330), (420, 360), (650, 320), (900, 370), (900, 380), (0, 380)], fill=(110, 125, 95))   # hills
d.rectangle([430, 170, 446, 470], fill=(70, 70, 75))    # a pole
d.polygon([(446, 470), (430, 470), (150, 540), (175, 548)], fill=(95, 85, 65))      # its shadow, falling to the left
d.text((14, H - 26), "Invented example image (a drawing, not a photo) - photo-time-check", fill=(255, 255, 255))
ex = Image.Exif()
ex[0x010F] = "Example"; ex[0x0110] = "Invented camera"
e = ex.get_ifd(0x8769); e[0x9003] = "2026:08:10 16:31:05"; e[0x9011] = "+03:00"
g = ex.get_ifd(0x8825)
dms = lambda v: (float(int(v)), float(int(v * 60 % 60)), round(v * 3600 % 60, 2))
g[1] = "S"; g[2] = dms(abs(LAT)); g[3] = "E"; g[4] = dms(LON); g[0x1D] = "2026:08:10"; g[7] = (13.0, 31.0, 5.0)
b = io.BytesIO(); im.save(b, "JPEG", quality=78, exif=ex.tobytes()); photo = "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()

# ---- 2. a straight-down scene: shadow from the real sun position, image rotated so "up" is 30 deg east of north
when = datetime(2026, 8, 10, 8, 30, tzinfo=timezone(timedelta(hours=3)))
az, el = sh.sun_position(LAT, LON, when)
shadow_az, height = (az + 180) % 360, 8.0
shadow_m = height / math.tan(math.radians(el))
UP = 30.0                                              # the compass bearing of the image's "up" direction
PX_PER_M = 6.0
def screen(bearing, metres):                           # a ground vector -> image pixels (y down)
    a = math.radians(bearing - UP); return (metres * PX_PER_M * math.sin(a), -metres * PX_PER_M * math.cos(a))
W2, H2 = 900, 600
top = Image.new("RGB", (W2, H2), (104, 128, 84)); t = ImageDraw.Draw(top)
for i in range(-300, 1300, 40):                        # field rows
    t.line([(i, 0), (i - 300, 600)], fill=(96, 120, 78), width=6)
road_bearing, road_len = 75.0, 60.0                    # the road runs 75 deg (ENE); a 60 m stretch is the reference
rx, ry = screen(road_bearing, road_len); r0 = (W2 / 2 + 40 - rx / 2, 420 - ry / 2); r1 = (r0[0] + rx, r0[1] + ry)
ux, uy = rx / math.hypot(rx, ry), ry / math.hypot(rx, ry)
t.line([(r0[0] - 900 * ux, r0[1] - 900 * uy), (r1[0] + 900 * ux, r1[1] + 900 * uy)], fill=(88, 88, 92), width=44)
base = (W2 / 2 - 60, 250)
sx, sy = screen(shadow_az, shadow_m); tip = (base[0] + sx, base[1] + sy)
t.line([base, tip], fill=(52, 62, 45), width=9)         # the pole's shadow
t.ellipse([base[0] - 7, base[1] - 7, base[0] + 7, base[1] + 7], fill=(210, 210, 200))   # the pole seen from above
t.text((14, H2 - 26), "Invented straight-down example (a drawing): the top of the image points 30 deg east of north", fill=(255, 255, 255))
topdown = data_url(top.filter(ImageFilter.SMOOTH), quality=80)

# ---- 3. the input scene for the shadow-length example (London): a 1.8 m post and its 2.4 m shadow, nothing measured on it
im = Image.new("RGB", (900, 600)); d = ImageDraw.Draw(im)
for y in range(400):
    t = y / 400; d.line([(0, y), (900, y)], fill=(int(140 + 70 * t), int(180 + 50 * t), int(230 + 15 * t)))
d.rectangle([0, 400, 900, 600], fill=(118, 150, 92))                       # grass
d.rectangle([0, 470, 900, 600], fill=(170, 170, 165))                      # a paved path
gy, x0, px = 520, 600, 110                                                  # ground level, post position, pixels per metre
d.rectangle([x0 - 6, gy - 1.8 * px, x0 + 6, gy], fill=(70, 70, 76))       # the post
sh = Image.new("L", (900, 600), 0); ImageDraw.Draw(sh).polygon([(x0 - 6, gy - 2), (x0 + 6, gy + 4), (x0 - 2.4 * px + 4, gy + 30), (x0 - 2.4 * px - 6, gy + 22)], fill=120)
im.paste((60, 60, 55), mask=sh.filter(ImageFilter.GaussianBlur(1.5)))      # its shadow on the path: darker ground, soft edge
d = ImageDraw.Draw(im); d.rectangle([x0 - 6, gy - 1.8 * px, x0 + 6, gy], fill=(70, 70, 76))   # the post, drawn over its shadow
d.text((14, 580), "Invented example image (a drawing, not a photo) - photo-time-check", fill=(255, 255, 255))
length_scene = data_url(im, quality=80)

EX = {"photo": photo, "topdown": topdown, "scenes": {"length": length_scene},
      "measure": {"shadow": [list(base), [round(tip[0], 1), round(tip[1], 1)]], "ref": [[round(r0[0], 1), round(r0[1], 1)], [round(r1[0], 1), round(r1[1], 1)]],
                  "bearing": road_bearing, "refLen": road_len, "height": height,
                  "truth": {"time": "08:30", "shadow_az": round(shadow_az, 2), "sun_el": round(el, 2), "shadow_m": round(shadow_m, 2)}}}
js = "// Generated by build/make_examples.py: invented example images (drawings, not photos). Do not edit by hand.\n(typeof window !== \"undefined\" ? window : globalThis).PTC_EXAMPLES = " + json.dumps(EX) + ";\n"
open(os.path.join(ROOT, "examples.js"), "w").write(js)
print(f"examples.js {len(js) // 1024} KB; straight-down truth: {EX['measure']['truth']}")
