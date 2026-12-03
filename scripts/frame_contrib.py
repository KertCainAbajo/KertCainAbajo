"""Wrap the Platane/snk contribution SVG in a comic panel that matches the README.

usage: python scripts/frame_contrib.py <snake.svg> <out.svg>
Run by .github/workflows/snake.yml after the snake is generated.
"""
import re
import sys

INK, PAPER, YELLOW, RED, GREY = "#141414", "#F4EFE3", "#F2C14E", "#D7263D", "#6B655A"
# empty cell, then four activity levels (light -> dark ink), snake colour, cell outline
COLORS = {"--ce": "#E3DCCB", "--c0": "#E3DCCB", "--c1": "#C9BFA6", "--c2": "#8F887A",
          "--c3": "#4A463F", "--c4": INK, "--cs": RED, "--cb": "#14141426"}
DISPLAY = "Impact, Haettenschweiler, 'Arial Narrow Bold', sans-serif"
TYPE = "'Courier New', Courier, monospace"
LETTER = "'Arial Black', 'Segoe UI Black', Arial, sans-serif"

src = open(sys.argv[1], encoding="utf-8").read()
vb = re.search(r'viewBox="([^"]+)"', src).group(1)
vx, vy, vw, vh = (float(v) for v in vb.split())
inner = re.search(r"<svg[^>]*>(.*)</svg>\s*$", src, re.S).group(1)
inner = re.sub(r"<desc>.*?</desc>", "", inner, flags=re.S)
# re-theme the colour variables, whatever colours snk was given
for var, val in COLORS.items():
    inner = re.sub(rf"{re.escape(var)}:[^;}}]+", f"{var}:{val}", inner)
# drop any dark-mode override so the panel looks the same in both GitHub themes
inner = re.sub(r"@media\s*\(prefers-color-scheme:\s*dark\)\s*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", inner)

W = 1000
gx, gy = 60, 64                      # where the graph sits inside the panel
gw = W - 2 * gx - 16
gh = gw * vh / vw
H = int(gy + gh + 56)


def text(x, y, s, size, family, fill=INK, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" {extra}>{s}</text>')


legend_x = W - 40 - 5 * 18 - 60
legend = "".join(
    f'<rect x="{legend_x + 40 + i * 18}" y="{H - 44}" width="13" height="13" rx="2" fill="{c}" stroke="#14141426"/>'
    for i, c in enumerate([COLORS["--ce"], COLORS["--c1"], COLORS["--c2"], COLORS["--c3"], COLORS["--c4"]]))

out = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Contribution graph">
<title>Contribution graph</title>
<defs><pattern id="fd" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="4.5" cy="4.5" r="1.5" fill="{INK}"/></pattern></defs>
<rect x="12" y="12" width="{W - 20}" height="{H - 20}" fill="{INK}"/>
<rect x="4" y="4" width="{W - 20}" height="{H - 20}" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>
<rect x="6" y="6" width="{W - 24}" height="{H - 24}" fill="url(#fd)" opacity="0.06"/>
<rect x="22" y="22" width="300" height="30" fill="{YELLOW}" stroke="{INK}" stroke-width="3"/>
{text(36, 42, "DAILY LOG  -  LAST 12 MONTHS", 14, TYPE, extra='font-weight="700" letter-spacing="1"')}
<g transform="rotate(4 {W - 90} 38)"><rect x="{W - 160}" y="20" width="130" height="34" fill="{INK}"/>
{text(W - 95, 45, "ON DUTY", 22, DISPLAY, YELLOW, "middle", 'letter-spacing="2"')}</g>
<svg x="{gx}" y="{gy}" width="{gw:.1f}" height="{gh:.1f}" viewBox="{vb}">{inner}</svg>
{text(30, H - 32, "@KertCainAbajo", 13, TYPE, GREY, extra='font-weight="700"')}
{text(legend_x + 32, H - 33, "LESS", 11, LETTER, GREY, "end", 'font-weight="900"')}
{legend}
{text(legend_x + 40 + 5 * 18 + 4, H - 33, "MORE", 11, LETTER, GREY, extra='font-weight="900"')}
</svg>
'''
open(sys.argv[2], "w", encoding="utf-8").write(out)
print("wrote", sys.argv[2], len(out), "bytes")
