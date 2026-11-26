"""Invented example images for the page's examples, written into examples.js as data URLs (a private Hugging Face
Space can't fetch its own files, so they travel inside a plain script).

  python3 build/make_examples.py path/to/osint-visuals/skills/shadow-diagram/scripts/shadow.py [font.ttf] [bold.ttf]   (needs Pillow)

- a "photo" with invented Exif metadata: Nairobi, camera clock 2026-08-10 16:31:05 +03:00, GPS fix at the same moment;
- a straight-down scene whose shadow is drawn from the real sun position at 08:30 (UTC+03:00) on 10 Aug 2026 in Nairobi,
  with the image rotated so that north is not at the top.
Both are drawings, not photographs."""
import base64, importlib.util, io, json, math, os, sys
from datetime import datetime, timezone, timedelta
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
spec = importlib.util.spec_from_file_location("shadow", sys.argv[1]); sh = importlib.util.module_from_spec(spec); spec.loader.exec_module(sh)
LAT, LON = -1.2864, 36.8172
FONT, BOLD = (sys.argv[2] if len(sys.argv) > 2 else None), (sys.argv[3] if len(sys.argv) > 3 else None)
def font(n, bold=False):
    f = BOLD if bold and BOLD else FONT
    return ImageFont.truetype(f, n) if f else ImageFont.load_default()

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

# ---- 3. diagrams for the examples that use typed-in numbers (drawings that explain the inputs)
INK, MUTED, SUN, SHADOW = (28, 32, 36), (95, 104, 115), (217, 119, 6), (40, 46, 40)
def arrow(d, a, b, col, w=4, head=16):
    d.line([a, b], fill=col, width=w); ang = math.atan2(b[1] - a[1], b[0] - a[0])
    d.polygon([b, (b[0] - head * math.cos(ang - .45), b[1] - head * math.sin(ang - .45)), (b[0] - head * math.cos(ang + .45), b[1] - head * math.sin(ang + .45))], fill=col)
def compass_scene(title, lines, banner=None):
    im = Image.new("RGB", (900, 600), (236, 231, 218)); d = ImageDraw.Draw(im)
    for i in range(0, 900, 60): d.line([(i, 0), (i, 600)], fill=(226, 220, 205))
    for i in range(0, 600, 60): d.line([(0, i), (900, i)], fill=(226, 220, 205))
    c, R = (250, 330), 170
    d.ellipse([c[0] - R, c[1] - R, c[0] + R, c[1] + R], outline=(190, 182, 165), width=2)
    for lab, a in (("N", 0), ("E", 90), ("S", 180), ("W", 270)):
        x, y = c[0] + (R + 24) * math.sin(math.radians(a)), c[1] - (R + 24) * math.cos(math.radians(a))
        d.text((x, y), lab, font=font(26, True), fill=MUTED, anchor="mm")
    pt = lambda az, r: (c[0] + r * math.sin(math.radians(az)), c[1] - r * math.cos(math.radians(az)))
    d.pieslice([c[0] - R, c[1] - R, c[0] + R, c[1] + R], 250 - 90 - 6, 250 - 90 + 6, fill=(210, 203, 186))   # the +-6 deg margin
    d.line([c, pt(250, R - 10)], fill=SHADOW, width=12)                                                      # the shadow
    arrow(d, pt(70, 60), pt(70, R - 20), SUN, 5, 20)                                                         # towards the sun
    d.ellipse([c[0] - 9, c[1] - 9, c[0] + 9, c[1] + 9], fill=(250, 250, 250), outline=INK, width=2)        # the pole, from above
    sx, sy = pt(250, R * .62); d.text((sx, sy + 34), "shadow 250°", font=font(22, True), fill=INK, anchor="mm")   # below the line
    tx, ty = pt(70, R - 20); d.text((tx - 6, ty - 26), "to the sun: 70°", font=font(22, True), fill=SUN, anchor="mm")
    d.text((520, 70), title, font=font(30, True), fill=INK)
    y = 120
    for ln in lines: d.text((520, y), ln, font=font(20), fill=INK); y += 32
    arrow(d, (850, 560), (850, 480), INK, 3, 14); d.text((850, 465), "N", font=font(20, True), fill=INK, anchor="mm")
    if banner:
        d.rectangle([0, 0, 900, 44], fill=(15, 118, 110)); d.text((450, 22), banner, font=font(22, True), fill=(255, 255, 255), anchor="mm")
    d.text((14, 580), "Drawing for an invented example, not a photo · photo-time-check", font=font(15), fill=MUTED)
    return data_url(im, quality=82)
direction_img = compass_scene("Nairobi, 10 Aug 2026", ["Seen from above.", "A pole's shadow points 250°", "(west-south-west), ± 6°,", "read by lining the scene", "up with a map.", "", "So the sun was in the", "opposite direction: 70°,", "east-north-east."])
range_img = compass_scene("Nairobi, August 2026", ["The same shadow: 250° ± 6°.", "", "The date is unknown,", "so every day of August", "is tested.", "", "Claimed time: 08:00."], banner="Which day? Tested every day of August")
im = Image.new("RGB", (900, 600), (232, 240, 248)); d = ImageDraw.Draw(im)
gy, x0, px = 470, 560, 110                      # ground level, post position, pixels per metre
d.rectangle([0, gy, 900, 600], fill=(214, 204, 178))
d.rectangle([x0 - 7, gy - 1.8 * px, x0 + 7, gy], fill=(80, 80, 86))                                       # the 1.8 m post
d.rectangle([x0 - 2.4 * px, gy - 3, x0, gy + 7], fill=SHADOW)                                           # its 2.4 m shadow
p_top, s_tip = (x0, gy - 1.8 * px), (x0 - 2.4 * px, gy)
d.line([(p_top[0] + 1.2 * 2.4 * px * .55, p_top[1] - 1.2 * 1.8 * px * .55), s_tip], fill=SUN, width=3)        # the sun's ray over the post's top
d.ellipse([p_top[0] + 1.32 * px - 22, p_top[1] - .99 * px - 22, p_top[0] + 1.32 * px + 22, p_top[1] - .99 * px + 22], fill=(250, 200, 60))
d.arc([s_tip[0] - 70, s_tip[1] - 70, s_tip[0] + 70, s_tip[1] + 70], -36.87, 0, fill=SUN, width=3)
d.text((s_tip[0] + 78, s_tip[1] - 26), "36.9°", font=font(22, True), fill=SUN)
d.text((x0 + 18, gy - 0.9 * px), "1.8 m", font=font(24, True), fill=INK, anchor="lm")
d.text((x0 - 1.2 * px, gy + 26), "2.4 m shadow", font=font(24, True), fill=INK, anchor="mm")
d.text((24, 40), "London, 21 June 2026", font=font(30, True), fill=INK)
for i, ln in enumerate(["Seen from the side. A 1.8 m post casts a 2.4 m shadow.", "Height ÷ length gives the sun's height: about 36.9°.", "The sun is that high twice a day: morning and afternoon."]):
    d.text((24, 88 + 30 * i), ln, font=font(20), fill=INK)
d.text((14, 580), "Drawing for an invented example, not a photo · photo-time-check", font=font(15), fill=MUTED)
length_img = data_url(im, quality=82)

EX = {"photo": photo, "topdown": topdown, "scenes": {"direction": direction_img, "length": length_img, "range": range_img},
      "measure": {"shadow": [list(base), [round(tip[0], 1), round(tip[1], 1)]], "ref": [[round(r0[0], 1), round(r0[1], 1)], [round(r1[0], 1), round(r1[1], 1)]],
                  "bearing": road_bearing, "refLen": road_len, "height": height,
                  "truth": {"time": "08:30", "shadow_az": round(shadow_az, 2), "sun_el": round(el, 2), "shadow_m": round(shadow_m, 2)}}}
js = "// Generated by build/make_examples.py: invented example images (drawings, not photos). Do not edit by hand.\n(typeof window !== \"undefined\" ? window : globalThis).PTC_EXAMPLES = " + json.dumps(EX) + ";\n"
open(os.path.join(ROOT, "examples.js"), "w").write(js)
print(f"examples.js {len(js) // 1024} KB; straight-down truth: {EX['measure']['truth']}")
