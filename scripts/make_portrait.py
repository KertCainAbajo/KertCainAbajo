"""Turn profile-scan.jpg.png into a two-tone comic/halftone portrait (assets/portrait-ink.png)."""
import sys, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps, ImageFilter, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
INK, PAPER = (20, 20, 20), (244, 239, 227)

src = Image.open(ROOT / "profile-scan.jpg.png").convert("L")
# head-and-shoulders crop
src = src.crop((110, 40, 790, 940))
W, H = 340, 450
SS = 4  # supersample
img = src.resize((W, H), Image.LANCZOS)
img = ImageOps.autocontrast(img, cutoff=1)
img = img.point(lambda v: int(255 * (v / 255) ** 0.7))  # lift skin tones

out = Image.new("RGB", (W * SS, H * SS), PAPER)
d = ImageDraw.Draw(out)
cell = 4
px = img.load()
for y in range(0, H, cell):
    for x in range(0, W, cell):
        # average tone in the cell
        vals = [px[min(x + i, W - 1), min(y + j, H - 1)] for i in range(cell) for j in range(cell)]
        g = sum(vals) / len(vals)
        if g < 70:
            d.rectangle([x * SS, y * SS, (x + cell) * SS, (y + cell) * SS], fill=INK)
            continue
        if g > 215:
            continue
        dark = (215 - g) / 215
        r = cell * SS * 0.5 * math.sqrt(dark) * 1.2
        if r < 1.5:
            continue
        cx, cy = (x + cell / 2) * SS, (y + cell / 2) * SS
        # offset every other row for a classic 45deg halftone look
        if (y // cell) % 2:
            cx += cell * SS / 2
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=INK)

# ink line pass: edges drawn on top for a "inked" contour
edges = img.filter(ImageFilter.GaussianBlur(0.8)).filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 34 else 0).resize((W * SS, H * SS))
out.paste(INK, mask=edges)
out = out.resize((W, H), Image.LANCZOS).quantize(colors=8)
out.save(ROOT / "assets" / "portrait-ink.png", optimize=True)
print("ok", (ROOT / "assets" / "portrait-ink.png").stat().st_size)
