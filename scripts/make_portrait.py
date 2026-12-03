"""Turn profile-scan.jpg.png into a clean cel-shaded cartoon portrait (assets/portrait-ink.png).

Flat tone bands from the comic palette + inked outlines. Needs: pip install opencv-python numpy
"""
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT_W, OUT_H = 552, 728  # 2x the size shown in the header, for crisp rendering

# Tone ramp, dark -> light (BGR). Ink, shadow, skin shade, skin, paper highlight.
RAMP = [(20, 20, 20), (52, 50, 56), (110, 140, 188), (160, 196, 232), (227, 239, 244)]
CUTS = [58, 100, 140, 214]  # luminance thresholds between the bands
BACKDROP, DOT = (78, 193, 242), (52, 150, 205)  # comic yellow + darker halftone dots (BGR)

img = cv2.imread(str(ROOT / "profile-scan.jpg.png"))
img = img[40:940, 110:790]  # head-and-shoulders crop (3:4)
img = cv2.resize(img, (OUT_W, OUT_H), interpolation=cv2.INTER_AREA)

# flatten texture while keeping edges
smooth = img
for _ in range(4):
    smooth = cv2.bilateralFilter(smooth, 9, 40, 9)
gray = cv2.cvtColor(smooth, cv2.COLOR_BGR2GRAY)
gray = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX)
# lift mid-tones so the face reads clearly
gray = (255 * (gray / 255.0) ** 0.85).astype(np.uint8)
gray = cv2.medianBlur(gray, 5)

bands = np.digitize(gray, CUTS)
out = np.zeros_like(img)
for i, color in enumerate(RAMP):
    out[bands == i] = color

# inked outlines from the smoothed image
edges = cv2.adaptiveThreshold(cv2.medianBlur(cv2.cvtColor(smooth, cv2.COLOR_BGR2GRAY), 7), 255,
                              cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 11, 5)
lines = edges == 0
# drop specks
n, lab, stats, _ = cv2.connectedComponentsWithStats(lines.astype(np.uint8), 8)
keep = np.zeros(n, bool)
keep[1:] = stats[1:, cv2.CC_STAT_AREA] >= 25
out[keep[lab]] = RAMP[0]

# cut the person out of the black studio backdrop
mask = np.zeros(img.shape[:2], np.uint8)
bgm, fgm = np.zeros((1, 65)), np.zeros((1, 65))
cv2.grabCut(img, mask, (2, 8, OUT_W - 4, OUT_H - 8), bgm, fgm, 6, cv2.GC_INIT_WITH_RECT)
person = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
person = cv2.morphologyEx(person, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
person = (cv2.GaussianBlur(person, (0, 0), 3) > 127).astype(np.uint8) * 255
# shoulders down: fill each row solid between its outer edges so the suit has no notches
for y in range(int(OUT_H * 0.6), OUT_H):
    xs = np.flatnonzero(person[y])
    if xs.size:
        person[y, xs[0]:xs[-1] + 1] = 255

# yellow halftone backdrop, dots growing toward the bottom-right
back = np.full_like(out, BACKDROP)
step = 12
for y in range(0, OUT_H + step, step):
    for x in range(0, OUT_W + step, step):
        cx = x + (step // 2 if (y // step) % 2 else 0)
        r = 1.0 + 4.2 * ((cx / OUT_W) * 0.5 + (y / OUT_H) * 0.5)
        cv2.circle(back, (cx, y), int(round(r)), DOT, -1, cv2.LINE_AA)
outline = cv2.dilate(person, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
back[outline > 0] = RAMP[0]
out = np.where(person[..., None] > 0, out, back)

out = cv2.GaussianBlur(out, (0, 0), 0.6)  # soften stair-steps
cv2.imwrite(str(ROOT / "assets" / "portrait-ink.png"), out, [cv2.IMWRITE_PNG_COMPRESSION, 9])
print("ok", (ROOT / "assets" / "portrait-ink.png").stat().st_size)
