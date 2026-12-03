"""Builds the comic-panel SVGs used by README.md.

Edit the CONTENT section below, then run:  python scripts/build_assets.py
(run scripts/make_portrait.py first if you change the photo)
"""
import base64
import hashlib
import re
import math
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

# ---------------------------------------------------------------- palette / type
INK, PAPER, PAPER2, YELLOW, RED, GREY = "#141414", "#F4EFE3", "#EAE3D2", "#F2C14E", "#D7263D", "#6B655A"
DISPLAY = "Impact, Haettenschweiler, 'Arial Narrow Bold', 'Franklin Gothic Heavy', sans-serif"
LETTER = "'Arial Black', 'Segoe UI Black', 'Helvetica Neue', Arial, sans-serif"
BODY = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
TYPE = "'Courier New', Courier, monospace"

# ---------------------------------------------------------------- CONTENT
NAME_TOP, NAME_BIG = "KERT CAIN ARVIE P.", "ABAJO"
ROLE = "IT GRADUATE  /  WEB & MOBILE DEVELOPER"
HERO_BUBBLE = ["I BUILD WEB & MOBILE SYSTEMS", "THAT SOLVE REAL, PRACTICAL PROBLEMS."]

SECTIONS = [
    ("01", "ABOUT ME", "Meanwhile, at the keyboard..."),
    ("02", "TECH STACK", "Tools of the trade."),
    ("03", "CORE SKILLS", "What I bring to every panel."),
]

# About Me: a "character file" panel + two story panels
ABOUT_FILE = [
    ("NAME", "Kert Cain Arvie P. Abajo"),
    ("DEGREE", "BS Information Technology"),
    ("SCHOOL", "University of the Immaculate Conception"),
    ("CLASS", "Web & Mobile Developer"),
]
ABOUT_PROFILE = "I build web applications, mobile apps, and digital systems that address practical needs."
ABOUT_PANELS = [
    ("APPROACH", "FRONT TO BACK.", "I work across frontend and backend development, with a focus on efficient, user-centered solutions. I use AI-assisted tools to support productivity, code quality, and problem-solving."),
    ("CAREER FOCUS", "BETTER SYSTEMS, BETTER WORK.", "I aim to apply my technical and leadership experience to improve how organizations work through useful digital systems. I keep learning and follow modern development practices."),
]

# (name, Simple Icons file in scripts/icons, or None for a lettered tile)
STACK = [
    ("FRONTEND", [("HTML", "html5"), ("CSS", "css"), ("JavaScript", "javascript"), ("React", "react"), ("TypeScript", "typescript")]),
    ("BACKEND & DATA", [("PHP", "php"), ("Laravel", "laravel"), ("MySQL", "mysql"), ("MongoDB", "mongodb")]),
    ("MOBILE & TOOLS", [("Flutter", "flutter"), ("Dart", "dart"), ("Expo Go", "expo"), ("Git", "git"), ("GitHub", "github"),
                        ("Postman", "postman"), ("phpMyAdmin", "phpmyadmin"), ("VS Code", None)]),
]

# The first SKILLS_PRIMARY entries get the large feature panel.
SKILLS_PRIMARY = 2
SKILLS = [
    "Web & application development",
    "Mobile application development",
    "AI-assisted software development",
    "System design & architecture",
    "Software testing & debugging",
    "Problem solving & analytical thinking",
    "Technical documentation & reporting",
]

QUOTE = ("Great things are done by a series of small things brought together.", "Vincent van Gogh")

# ---------------------------------------------------------------- helpers
W = 1000


def e(s):
    return escape(s, quote=True)


def wrap(text, max_chars):
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > max_chars:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    if cur:
        lines.append(cur)
    return lines


def defs():
    return f"""<defs>
  <pattern id="dots" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <circle cx="4.5" cy="4.5" r="1.5" fill="{INK}"/>
  </pattern>
  <pattern id="dotsBig" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <circle cx="7" cy="7" r="2.6" fill="{INK}"/>
  </pattern>
</defs>"""


def panel(x, y, w, h, fill=PAPER, shadow=7, sw=3.5, rx=0):
    return (f'<rect x="{x + shadow}" y="{y + shadow}" width="{w}" height="{h}" rx="{rx}" fill="{INK}"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{INK}" stroke-width="{sw}"/>')


def text(x, y, s, size, family=BODY, weight="400", fill=INK, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{e(family)}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{e(s)}</text>')


def caption(x, y, label, size=15, fill=YELLOW, pad=12):
    w = len(label) * (size * 0.6 + 1) + pad * 2
    h = size + 16
    return (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{h}" fill="{fill}" stroke="{INK}" stroke-width="3"/>'
            + text(x + pad, y + h - 10, label, size, TYPE, "700", INK, extra='letter-spacing="1"')), w


def svg(w, h, body, title, style=""):
    st = f"<style>{style}</style>" if style else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{e(title)}">'
            f'<title>{e(title)}</title>{st}{defs()}{body}</svg>\n')


def write(name, content):
    """Save as <stem>-<content hash>.svg and point README.md at it.

    GitHub and browsers cache images by URL, so a new filename on every change
    makes edits show up immediately instead of after the cache expires.
    """
    stem = name[:-4]
    old = re.compile(rf"^{re.escape(stem)}(-v2|-[0-9a-f]{{8}})?\.svg$")
    final = f"{stem}-{hashlib.sha1(content.encode()).hexdigest()[:8]}.svg"
    for f in OUT.glob("*.svg"):
        if old.match(f.name) and f.name != final:
            f.unlink()
    (OUT / final).write_text(content, encoding="utf-8")
    readme = ROOT / "README.md"
    md = readme.read_text(encoding="utf-8")
    md = re.sub(rf"\./assets/{re.escape(stem)}(-v2|-[0-9a-f]{{8}})?\.svg", f"./assets/{final}", md)
    readme.write_text(md, encoding="utf-8")
    print("wrote", final, len(content.encode()), "bytes")


# ---------------------------------------------------------------- hero
def hero():
    H = 430
    img = base64.b64encode((OUT / "portrait-ink.png").read_bytes()).decode()
    b = [panel(4, 4, W - 16, H - 16, PAPER, shadow=8, sw=4)]
    # speed lines + halftone in the right area
    b.append('<clipPath id="right"><rect x="322" y="8" width="660" height="406"/></clipPath><g clip-path="url(#right)">')
    for i in range(30):
        a = math.radians(180 + i * 3.2)
        b.append(f'<line x1="1060" y1="470" x2="{1060 + 1400 * math.cos(a):.0f}" y2="{470 + 1400 * math.sin(a):.0f}" '
                 f'stroke="{INK}" stroke-opacity="0.05" stroke-width="{3 + (i % 3) * 3}"/>')
    b.append('<radialGradient id="fade" cx="1" cy="1" r="0.9"><stop offset="0" stop-color="#fff" stop-opacity="0.55"/>'
             '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
             '<mask id="m"><rect x="322" y="8" width="660" height="406" fill="url(#fade)"/></mask>'
             '<rect x="322" y="8" width="660" height="406" fill="url(#dots)" mask="url(#m)"/></g>')
    # portrait
    b.append(f'<rect x="30" y="30" width="276" height="364" fill="{INK}"/>'
             f'<image x="30" y="30" width="276" height="364" preserveAspectRatio="xMidYMid slice" '
             f'href="data:image/png;base64,{img}" xlink:href="data:image/png;base64,{img}"/>'
             f'<rect x="30" y="30" width="276" height="364" fill="none" stroke="{INK}" stroke-width="5"/>')
    c, _ = caption(18, 18, "FIG. 01 - THE DEV", 13)
    b.append(f'<g transform="rotate(-3 18 18)">{c}</g>')
    # title block
    c, _ = caption(340, 34, "ISSUE #01  -  THE ORIGIN STORY", 14)
    b.append(c)
    b.append(text(340, 122, NAME_TOP, 50, DISPLAY, "400", INK, extra='letter-spacing="1"'))
    b.append(text(347, 249, NAME_BIG, 134, DISPLAY, "400", RED, extra='letter-spacing="3"'))
    b.append(text(340, 242, NAME_BIG, 134, DISPLAY, "400", INK, extra=f'letter-spacing="3" stroke="{INK}" stroke-width="1"'))
    # stamp
    b.append(f'<g transform="rotate(10 880 92)" opacity="0.9"><circle cx="880" cy="92" r="54" fill="none" stroke="{RED}" stroke-width="4"/>'
             f'<circle cx="880" cy="92" r="45" fill="none" stroke="{RED}" stroke-width="1.5" stroke-dasharray="3 4"/>'
             + text(880, 86, "BS", 16, LETTER, "900", RED, "middle")
             + text(880, 108, "INFO TECH", 13, LETTER, "900", RED, "middle", 'letter-spacing="1"') + '</g>')
    # role strip
    b.append(f'<rect x="340" y="262" width="600" height="38" fill="{INK}"/>'
             + text(640, 287, ROLE, 16, LETTER, "900", PAPER, "middle", 'letter-spacing="2.5"'))
    # speech bubble (tail points at the portrait)
    b.append('<g class="pop">'
             f'<path d="M352 318 H928 Q944 318 944 334 V376 Q944 392 928 392 H352 Q336 392 336 376 V362 L300 352 L336 344 V334 Q336 318 352 318 Z" '
             f'fill="#FFFFFF" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
    for i, line in enumerate(HERO_BUBBLE):
        b.append(text(640, 348 + i * 26, line, 18, LETTER, "900", INK, "middle", 'letter-spacing="0.5"'))
    b.append('</g>')
    style = (".pop{transform-box:fill-box;transform-origin:0% 50%;animation:pop .7s cubic-bezier(.2,1.4,.4,1) .3s backwards}"
             "@keyframes pop{0%{opacity:0;transform:scale(.6)}100%{opacity:1;transform:scale(1)}}"
             "@media (prefers-reduced-motion:reduce){.pop{animation:none}}")
    write("hero.svg", svg(W, H, "".join(b), f"{NAME_TOP} {NAME_BIG} - {ROLE}. {' '.join(HERO_BUBBLE)}", style))


# ---------------------------------------------------------------- section headers
def section(num, title, kicker):
    H = 74
    tw = max(300, len(title) * 21 + 48)
    b = [f'<rect x="11" y="11" width="{W - 22}" height="56" fill="{INK}"/>',
         f'<rect x="4" y="4" width="78" height="56" fill="{INK}" stroke="{INK}" stroke-width="3.5"/>',
         text(43, 47, num, 36, DISPLAY, "400", YELLOW, "middle"),
         f'<rect x="82" y="4" width="{tw}" height="56" fill="{YELLOW}" stroke="{INK}" stroke-width="3.5"/>',
         text(104, 46, title, 34, DISPLAY, "400", INK, extra='letter-spacing="1.5"'),
         f'<rect x="{82 + tw}" y="4" width="{W - 22 - 78 - tw}" height="56" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/>',
         f'<rect x="{84 + tw}" y="6" width="{W - 26 - 78 - tw}" height="52" fill="url(#dots)" opacity="0.08"/>',
         text(W - 36, 39, kicker, 17, TYPE, "700", INK, "end", 'font-style="italic"')]
    write(f"sec-{num}.svg", svg(W, H, "".join(b), f"{num} / {title}"))


# ---------------------------------------------------------------- multi-panel rows
def columns(n, gutter=22, shadow=7):
    w = (W - 8 - shadow - gutter * (n - 1)) / n
    return [(4 + i * (w + gutter), w) for i in range(n)]


def poly(points, fill=PAPER, shadow=7, sw=3.5):
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    sh = " ".join(f"{x + shadow:.1f},{y + shadow:.1f}" for x, y in points)
    return (f'<polygon points="{sh}" fill="{INK}"/>'
            f'<polygon points="{pts}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="miter"/>')


def panel_no(x, y, n):
    return (f'<circle cx="{x}" cy="{y}" r="13" fill="{INK}"/>'
            + text(x, y + 5, str(n), 14, DISPLAY, "400", PAPER, "middle"))


def about():
    H, top, bot = 440, 4, 440 - 12
    split_top, split_bot, gutter = 572, 532, 22  # slanted gutter between left and right
    def edge(y):  # x of the slanted gutter's left side at height y
        return split_top + (split_bot - split_top) * (y - top) / (bot - top)
    mid = 4 + (bot - 4) / 2
    b = ['<clipPath id="pA"><polygon points="4,4 %.1f,4 %.1f,%d 4,%d"/></clipPath>' % (split_top, split_bot, bot, bot)]

    # ---- panel 1: character file
    b.append(poly([(4, top), (split_top, top), (split_bot, bot), (4, bot)]))
    b.append(f'<g clip-path="url(#pA)"><rect x="4" y="{bot - 150}" width="600" height="150" fill="url(#dots)" opacity="0.10"/>'
             f'<circle cx="{split_bot - 10}" cy="{bot}" r="150" fill="url(#dotsBig)" opacity="0.18"/></g>')
    c, cw = caption(22, 22, "CHARACTER FILE  /  KCA-01", 14, INK)
    b.append(c.replace(f'fill="{INK}" text-anchor', f'fill="{YELLOW}" text-anchor'))
    b.append(panel_no(split_top - 34, 37, 1))
    # dossier rows
    y = 98
    for label, value in ABOUT_FILE:
        b.append(text(26, y, label, 12, TYPE, "700", GREY, extra='letter-spacing="2"'))
        size = 19 if len(value) < 30 else 16.5
        b.append(text(120, y, value, size, BODY, "700"))
        b.append(f'<line x1="26" y1="{y + 14}" x2="{edge(y + 14) - 24:.0f}" y2="{y + 14}" stroke="{INK}" stroke-opacity="0.25" stroke-width="1.5" stroke-dasharray="1 5" stroke-linecap="round"/>')
        y += 52
    # profile line as a narration box
    lines = wrap(ABOUT_PROFILE, 46)
    bh = 30 + len(lines) * 24
    by = y + 8
    b.append(f'<rect x="31" y="{by + 5}" width="460" height="{bh}" fill="{INK}"/>'
             f'<rect x="26" y="{by}" width="460" height="{bh}" fill="{YELLOW}" stroke="{INK}" stroke-width="3"/>')
    for i, line in enumerate(lines):
        b.append(text(44, by + 30 + i * 24, line, 16.5, BODY, "700"))

    # ---- panels 2 and 3: stacked on the right, sharing the slanted gutter
    for k, (label, lead, body) in enumerate(ABOUT_PANELS):
        y0 = top if k == 0 else mid + gutter / 2
        y1 = mid - gutter / 2 if k == 0 else bot
        x0t, x0b = edge(y0) + gutter, edge(y1) + gutter
        b.append(poly([(x0t, y0), (W - 16, y0), (W - 16, y1), (x0b, y1)], PAPER if k == 0 else "#FFFFFF"))
        if k == 0:  # faint speed lines
            b.append(f'<clipPath id="pB"><polygon points="{x0t:.1f},{y0} {W - 16},{y0} {W - 16},{y1} {x0b:.1f},{y1}"/></clipPath><g clip-path="url(#pB)">')
            for i in range(14):
                yy = y0 + 10 + i * 14
                b.append(f'<line x1="{W - 260 + (i % 3) * 40}" y1="{yy}" x2="{W}" y2="{yy}" stroke="{INK}" stroke-opacity="0.06" stroke-width="{2 + i % 3}"/>')
            b.append('</g>')
        else:
            b.append(f'<path d="M{W - 16} {y1 - 120} L{W - 16} {y1} L{W - 136} {y1} Z" fill="url(#dotsBig)" opacity="0.22"/>')
        tx = max(x0t, x0b) + 20
        c, _ = caption(tx - 2, y0 + 16, label, 13)
        b.append(c)
        b.append(panel_no(W - 40, y0 + 30, k + 2))
        b.append(text(tx, y0 + 82, lead, 25, DISPLAY, "400", RED if k == 0 else INK, extra='letter-spacing="0.5"'))
        for i, line in enumerate(wrap(body, 50)):
            b.append(text(tx, y0 + 110 + i * 21, line, 14.5, BODY, "500"))

    alt = ("Character file: " + "; ".join(f"{l}: {v}" for l, v in ABOUT_FILE) + ". " + ABOUT_PROFILE + " "
           + " ".join(f"{l}: {d}" for l, _, d in ABOUT_PANELS))
    write("about.svg", svg(W, H, "".join(b), alt))


def icon(slug, x, y, size, fill=INK):
    if slug is None:
        return ""
    d = (ROOT / "scripts" / "icons" / f"{slug}.path").read_text().strip()
    return f'<path transform="translate({x:.1f} {y:.1f}) scale({size / 24:.3f})" d="{d}" fill="{fill}"/>'


def stack():
    tier_h, gap, drop = 128, 20, 12  # drop: how much each gutter slopes from left to right
    H = len(STACK) * (tier_h + gap) - gap + drop + 12
    right = W - 16
    b = []
    for k, (label, items) in enumerate(STACK):
        y0 = 4 + k * (tier_h + gap)
        pts = [(4, y0), (right, y0 + drop), (right, y0 + drop + tier_h), (4, y0 + tier_h)]
        b.append(poly(pts, PAPER))
        cid = f"t{k}"
        b.append(f'<clipPath id="{cid}"><polygon points="{" ".join(f"{x},{y}" for x, y in pts)}"/></clipPath>'
                 f'<g clip-path="url(#{cid})">'
                 f'<rect x="{right - 260}" y="{y0}" width="260" height="{tier_h + drop}" fill="url(#dotsBig)" opacity="0.14"/>'
                 f'<rect x="4" y="{y0 - 2}" width="96" height="{tier_h + 20}" fill="{INK}"/></g>')
        # spine: tier number + rotated label
        b.append(text(52, y0 + 40, f"0{k + 1}", 30, DISPLAY, "400", YELLOW, "middle"))
        b.append(f'<line x1="30" y1="{y0 + 52}" x2="74" y2="{y0 + 52}" stroke="{YELLOW}" stroke-width="2"/>')
        for i, word in enumerate(label.replace(" & ", " &|").split("|")):
            b.append(text(52, y0 + 74 + i * 17, word, 12.5, LETTER, "900", PAPER, "middle", 'letter-spacing="0.5"'))
        # tiles
        x = 124
        for name, slug in items:
            ty = y0 + 18 + drop * (x / W)
            b.append(f'<rect x="{x + 18 + 5}" y="{ty + 5}" width="62" height="62" fill="{INK}"/>'
                     f'<rect x="{x + 18}" y="{ty}" width="62" height="62" fill="#FFFFFF" stroke="{INK}" stroke-width="3"/>')
            if slug:
                b.append(icon(slug, x + 18 + 15, ty + 15, 32))
            else:
                b.append(text(x + 49, ty + 41, name.replace(" ", "")[:2].upper(), 24, DISPLAY, "400", INK, "middle"))
            b.append(text(x + 49, ty + 88, name.upper(), 11.5, LETTER, "900", INK, "middle", 'letter-spacing="0.5"'))
            x += 100
    alt = " | ".join(f"{l}: {', '.join(n for n, _ in i)}" for l, i in STACK)
    write("stack.svg", svg(W, H, "".join(b), alt))


def skills():
    H, top, bot = 350, 4, 350 - 12
    split_top, split_bot, gutter = 372, 342, 22
    def edge(y):
        return split_top + (split_bot - split_top) * (y - top) / (bot - top)
    right = W - 16
    b = []
    # feature panel (primary skills)
    b.append(poly([(4, top), (split_top, top), (split_bot, bot), (4, bot)], YELLOW))
    b.append(f'<clipPath id="pf"><polygon points="4,{top} {split_top},{top} {split_bot},{bot} 4,{bot}"/></clipPath>'
             f'<g clip-path="url(#pf)"><circle cx="40" cy="{bot}" r="170" fill="url(#dotsBig)" opacity="0.18"/></g>')
    c, _ = caption(22, 22, "PRIMARY CLASS", 13, INK)
    b.append(c.replace(f'fill="{INK}" text-anchor', f'fill="{YELLOW}" text-anchor'))
    y = 104
    for i, s in enumerate(SKILLS[:SKILLS_PRIMARY]):
        b.append(text(26, y, f"{i + 1:02d}", 18, TYPE, "700", INK))
        for j, line in enumerate(wrap(s.upper(), 22)):
            b.append(text(26, y + 34 + j * 34, line, 32, DISPLAY, "400", INK, extra='letter-spacing="0.5"'))
            last = y + 34 + j * 34
        y = last + 46
    # supporting skills: 3 on top, 2 below, left edges follow the slanted gutter
    rest = SKILLS[SKILLS_PRIMARY:]
    rows = [rest[:3], rest[3:]]
    mid = top + (bot - top) / 2
    n = SKILLS_PRIMARY
    for r, row in enumerate(rows):
        y0 = top if r == 0 else mid + gutter / 2
        y1 = mid - gutter / 2 if r == 0 else bot
        xl_t, xl_b = edge(y0) + gutter, edge(y1) + gutter
        inner = right - max(xl_t, xl_b)
        w = (inner - gutter * (len(row) - 1)) / len(row)
        for c_, s in enumerate(row):
            n += 1
            x_r = right - (len(row) - 1 - c_) * (w + gutter)
            x_l = x_r - w
            if c_ == 0:
                pts = [(xl_t, y0), (x_r, y0), (x_r, y1), (xl_b, y1)]
            else:
                pts = [(x_l, y0), (x_r, y0), (x_r, y1), (x_l, y1)]
            fill = "#FFFFFF" if (r + c_) % 2 else PAPER
            b.append(poly(pts, fill))
            tx = max(pts[0][0], pts[3][0]) + 16
            b.append(text(x_r - 12, y0 + 62, f"{n:02d}", 64, DISPLAY, "400", "none", "end",
                          f'stroke="{INK}" stroke-width="1.5" stroke-opacity="0.35"'))
            b.append(f'<rect x="{tx}" y="{y0 + 18}" width="28" height="5" fill="{RED}"/>')
            for j, line in enumerate(wrap(s.upper(), 14 if len(row) == 3 else 22)):
                b.append(text(tx, y0 + 80 + j * 24, line, 20.5, DISPLAY, "400", INK, extra='letter-spacing="0.4"'))
    write("skills.svg", svg(W, H, "".join(b), "Core skills: " + "; ".join(SKILLS)))


# ---------------------------------------------------------------- 3D cubes
# Each cube is real 3D math: for every keyframe the faces are rotated, lit and
# projected, and each face's 2D affine matrix is baked into CSS keyframes.
CUBES = [
    ("FRONTEND", [("HTML", "html5"), ("CSS", "css"), ("JS", "javascript"), ("REACT", "react"), ("TS", "typescript"), ("UI", None)]),
    ("BACKEND", [("PHP", "php"), ("LARAVEL", "laravel"), ("MYSQL", "mysql"), ("MONGODB", "mongodb"), ("API", None), ("DB", None)]),
    ("MOBILE", [("FLUTTER", "flutter"), ("DART", "dart"), ("EXPO", "expo"), ("GIT", "git"), ("GITHUB", "github"), ("POSTMAN", "postman")]),
]
CUBE_FACES = [  # (normal, u axis, v axis) - local x runs along u, local y (down) along v
    ((0, 0, 1), (1, 0, 0), (0, -1, 0)),
    ((1, 0, 0), (0, 0, -1), (0, -1, 0)),
    ((0, 0, -1), (-1, 0, 0), (0, -1, 0)),
    ((-1, 0, 0), (0, 0, 1), (0, -1, 0)),
    ((0, 1, 0), (1, 0, 0), (0, 0, 1)),
    ((0, -1, 0), (1, 0, 0), (0, 0, -1)),
]


def cubes():
    H, frames, period = 330, 72, 14
    tilt = math.radians(24)
    light = (-0.45, 0.6, 0.66)
    size = 62  # half edge length on screen
    centers = [(190, 170), (500, 170), (810, 170)]

    def rot(v, th):
        x, y, z = v
        x, z = x * math.cos(th) + z * math.sin(th), -x * math.sin(th) + z * math.cos(th)  # about Y
        y, z = y * math.cos(tilt) - z * math.sin(tilt), y * math.sin(tilt) + z * math.cos(tilt)  # about X
        return x, y, z

    b = [panel(4, 4, W - 16, H - 16, PAPER, shadow=8, sw=4),
         f'<rect x="6" y="6" width="{W - 20}" height="{H - 20}" fill="url(#dots)" opacity="0.06"/>']
    c, _ = caption(22, 22, "FIG. 02 - THE STACK, IN 3D", 13)
    b.append(c)
    css = []
    for ci, ((label, faces), (cx, cy)) in enumerate(zip(CUBES, centers)):
        delay = -period * ci / 3
        # ground shadow + speed rings
        b.append(f'<ellipse cx="{cx}" cy="{cy + size * 1.75}" rx="{size * 1.35}" ry="{size * 0.22}" fill="{INK}" opacity="0.18"/>')
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{size * 1.9}" fill="none" stroke="{INK}" stroke-opacity="0.07" stroke-width="10" stroke-dasharray="4 18"/>')
        for fi, ((n, u, v), (name, slug)) in enumerate(zip(CUBE_FACES, faces)):
            mat, vis, shade = [], [], []
            for k in range(frames + 1):
                th = 2 * math.pi * k / frames
                nr, ur, vr = rot(n, th), rot(u, th), rot(v, th)
                s = size / 100  # local face coords run -100..100
                a_, b_ = ur[0] * s, -ur[1] * s
                c_, d_ = vr[0] * s, -vr[1] * s
                e_, f_ = cx + nr[0] * size, cy - nr[1] * size
                mat.append(f"matrix({a_:.4f},{b_:.4f},{c_:.4f},{d_:.4f},{e_:.2f},{f_:.2f})")
                vis.append(1 if nr[2] > 0.02 else 0)
                lit = max(0.0, nr[0] * light[0] + nr[1] * light[1] + nr[2] * light[2])
                shade.append(0.28 * (1 - lit))
            cls = f"c{ci}f{fi}"
            pct = lambda k: f"{100 * k / frames:.3f}%"
            css.append(f"@keyframes {cls}m{{" + "".join(f"{pct(k)}{{transform:{m}}}" for k, m in enumerate(mat)) + "}")
            css.append(f"@keyframes {cls}v{{" + "".join(f"{pct(k)}{{opacity:{o}}}" for k, o in enumerate(vis)) + "}")
            css.append(f"@keyframes {cls}s{{" + "".join(f"{pct(k)}{{opacity:{o:.3f}}}" for k, o in enumerate(shade)) + "}")
            css.append(f".{cls}{{transform:{mat[0]};opacity:{vis[0]};animation:{cls}m {period}s linear {delay:.2f}s infinite,"
                       f"{cls}v {period}s step-end {delay:.2f}s infinite}}"
                       f".{cls} .sh{{opacity:{shade[0]:.3f};animation:{cls}s {period}s linear {delay:.2f}s infinite}}")
            fill = YELLOW if fi % 2 == 0 else PAPER
            inner = (f'<rect x="-100" y="-100" width="200" height="200" fill="{fill}"/>'
                     f'<rect x="-100" y="-100" width="200" height="200" fill="url(#dotsBig)" opacity="0.12"/>')
            if slug:
                inner += icon(slug, -42, -78, 84)
            else:
                inner += text(0, 12, name, 84, DISPLAY, "400", INK, "middle")
            inner += text(0, 74, name, 30, DISPLAY, "400", INK, "middle", 'letter-spacing="2"') if slug else ""
            inner += (f'<rect class="sh" x="-100" y="-100" width="200" height="200" fill="{INK}"/>'
                      f'<rect x="-100" y="-100" width="200" height="200" fill="none" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>')
            b.append(f'<g class="{cls}">{inner}</g>')
        # label tag
        b.append(f'<rect x="{cx - 62}" y="{H - 56}" width="124" height="28" fill="{INK}"/>'
                 + text(cx, H - 36, label, 17, LETTER, "900", YELLOW, "middle", 'letter-spacing="2"'))
    css.append("@media (prefers-reduced-motion:reduce){g[class^=c]{animation:none!important}g[class^=c] .sh{animation:none!important}}")
    alt = "Three spinning 3D cubes: " + "; ".join(f"{l}: {', '.join(n for n, _ in f)}" for l, f in CUBES)
    write("cubes.svg", svg(W, H, "".join(b), alt, "".join(css)))


def footer():
    H = 250
    b = [panel(4, 4, W - 16, H - 16, PAPER, shadow=8, sw=4),
         f'<rect x="6" y="6" width="{W - 20}" height="{H - 20}" fill="url(#dots)" opacity="0.07"/>']
    # quote in a narration box
    b.append(f'<rect x="34" y="34" width="560" height="150" fill="#FFFFFF" stroke="{INK}" stroke-width="3"/>')
    c, _ = caption(22, 22, "A LITTLE MOTIVATION", 13)
    b.append(c)
    for i, line in enumerate(wrap(f"“{QUOTE[0]}”", 36)):
        b.append(text(58, 96 + i * 32, line, 25, DISPLAY, "400", INK, extra='letter-spacing="0.5"'))
    b.append(text(570, 168, f"- {QUOTE[1]}", 15, TYPE, "700", GREY, "end", 'font-style="italic"'))
    # to be continued
    b.append(f'<g transform="rotate(-2 790 110)"><rect x="632" y="58" width="320" height="104" fill="{INK}"/>'
             + text(792, 104, "TO BE", 30, DISPLAY, "400", YELLOW, "middle", 'letter-spacing="4"')
             + text(792, 144, "CONTINUED", 44, DISPLAY, "400", YELLOW, "middle", 'letter-spacing="3"')
             + '</g>')
    b.append(text(790, 206, "THANKS FOR VISITING MY PROFILE", 14, LETTER, "900", INK, "middle", 'letter-spacing="2"'))
    b.append(f'<line x1="34" y1="{H - 44}" x2="594" y2="{H - 44}" stroke="{INK}" stroke-width="2" stroke-dasharray="2 6"/>')
    b.append(text(34, H - 24, "KCA COMICS  /  VOL. 1", 12, TYPE, "700", GREY))
    write("footer.svg", svg(W, H, "".join(b), f"“{QUOTE[0]}” - {QUOTE[1]}. To be continued. Thanks for visiting my profile."))




if __name__ == "__main__":
    hero()
    for s in SECTIONS:
        section(*s)
    about()
    cubes()
    stack()
    skills()
    footer()
