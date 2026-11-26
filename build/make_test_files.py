"""Small test images with known, invented Exif fields (JPEG, PNG, WebP), for tests/exif.test.cjs.
python3 build/make_test_files.py   (needs Pillow)"""
import os
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tests", "files")
os.makedirs(OUT, exist_ok=True)
ex = Image.Exif()
ex[0x010F] = "TestCam"; ex[0x0110] = "Model X"; ex[0x0131] = "Editor 2.0"; ex[0x0132] = "2026:08:11 09:00:00"
e = ex.get_ifd(0x8769); e[0x9003] = "2026:08:10 16:31:05"; e[0x9011] = "+03:00"; e[0x9291] = "42"
g = ex.get_ifd(0x8825)
g[1] = "S"; g[2] = (1.0, 17.0, 11.04); g[3] = "E"; g[4] = (36.0, 49.0, 1.92)
g[0x1D] = "2026:08:10"; g[7] = (13.0, 31.0, 4.0); g[0x10] = "T"; g[0x11] = 250.5
img = Image.new("RGB", (64, 48), (90, 140, 200))
raw = ex.tobytes()
img.save(os.path.join(OUT, "exif.jpg"), exif=raw)
img.save(os.path.join(OUT, "exif.png"), exif=raw)
img.save(os.path.join(OUT, "exif.webp"), exif=raw)
img.save(os.path.join(OUT, "none.jpg"))
b = bytearray(open(os.path.join(OUT, "exif.jpg"), "rb").read()); b[30:60] = b"\xff" * 30
open(os.path.join(OUT, "damaged.jpg"), "wb").write(bytes(b))
print(sorted(os.listdir(OUT)))

# A big-endian ("MM") Exif block written by hand: IFD0 -> Exif IFD with DateTimeOriginal and OffsetTimeOriginal.
import struct
def be_tiff():
    taken, off = b"2025:12:31 23:59:58\x00", b"-05:00\x00"
    ifd0 = 8; exif_ifd = ifd0 + 2 + 12 + 4; data = exif_ifd + 2 + 2 * 12 + 4
    t = b"MM" + struct.pack(">HI", 42, ifd0)
    t += struct.pack(">H", 1) + struct.pack(">HHII", 0x8769, 4, 1, exif_ifd) + struct.pack(">I", 0)
    t += struct.pack(">H", 2) + struct.pack(">HHII", 0x9003, 2, len(taken), data) + struct.pack(">HHII", 0x9011, 2, len(off), data + len(taken)) + struct.pack(">I", 0)
    return t + taken + off
raw_be = b"Exif\x00\x00" + be_tiff()
jpg = open(os.path.join(OUT, "none.jpg"), "rb").read()
open(os.path.join(OUT, "bigendian.jpg"), "wb").write(jpg[:2] + b"\xff\xe1" + struct.pack(">H", len(raw_be) + 2) + raw_be + jpg[2:])

# Hostile text in the metadata: the page must show it as text, never run it.
x = Image.Exif(); x[0x010F] = '<img src=x onerror="window.__pwned=1">'; x[0x0131] = "</dd><script>window.__pwned=2</script>"
xe = x.get_ifd(0x8769); xe[0x9003] = "2026:08:10 16:31:05"; xe[0x9011] = '+03:00"><b>'
img.save(os.path.join(OUT, "hostile.jpg"), exif=x.tobytes())
