"""Builds the comic-panel SVGs used by README.md.

Edit the CONTENT section below, then run:  python scripts/build_assets.py
(run scripts/make_portrait.py first if you change the photo)
"""
import base64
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
    ("02", "THE ARSENAL", "Tools of the trade."),
    ("03", "CORE SKILLS", "What I bring to every panel."),
    ("04", "LEADERSHIP", "Off the screen, still on duty."),
    ("05", "FEATURED PROJECTS", "Collected issues, so far."),
    ("06", "NEXT CHAPTER", "Currently exploring..."),
    ("07", "CONTRIBUTIONS", "One commit at a time."),
]

ABOUT = [
    ("PROFILE", "I am a Bachelor of Science in Information Technology graduate from the University of the Immaculate Conception. I build web applications, mobile apps, and digital systems that address practical needs."),
    ("APPROACH", "I work across frontend and backend development, with a focus on efficient, user-centered solutions. I use AI-assisted tools to support productivity, code quality, and problem-solving."),
    ("CAREER FOCUS", "I aim to apply my technical and leadership experience to improve how organizations work through useful digital systems. I keep learning and follow modern development practices."),
]

STACK = [
    ("FRONTEND", ["HTML", "CSS", "JavaScript", "React", "TypeScript"]),
    ("BACKEND & DATA", ["PHP", "Laravel", "MySQL", "MongoDB"]),
    ("MOBILE & TOOLS", ["Flutter", "Dart", "Expo Go", "Git", "GitHub", "Postman", "phpMyAdmin"]),
]

SKILLS = [
    "Web & application development",
    "Mobile application development",
    "AI-assisted software development",
    "System design & architecture",
    "Software testing & debugging",
    "Problem solving & analytical thinking",
    "Technical documentation & reporting",
]

LEADERSHIP = [
    ("CCS OFFICER / AUDITOR", "2024 - 2025", "College of Computer Studies"),
    ("SITES OFFICER / LEGISLATIVE", "2023 - 2024", "Society of Information Technology Education Students"),
]

PROJECTS = [
    ("ITSO IP MANAGEMENT SYSTEM", "Streamlines the Intellectual Property application process for the Innovation and Technology Support Office.", "DOCUMENT TRACKING / STATUS MONITORING / WORKFLOWS"),
    ("RPIC RESEARCH MANAGEMENT SYSTEM", "Organizes research workflows, defense schedules, document storage, and publication tracking.", "RESEARCH WORKFLOWS / ACCESSIBILITY / DATA"),
    ("TECHSUSTAIN", "A Flutter mobile app that encourages eco-friendly habits through tools, tips, and tracking.", "FLUTTER / MOBILE"),
    ("MECHANIC BOOKING SYSTEM", "A web platform for service selection, repair appointments, and mechanic-side scheduling.", "WEB / SCHEDULING"),
    ("CROCHET SHOP SYSTEM", "An e-commerce system for browsing handmade products, placing orders, and requesting custom work.", "E-COMMERCE / ORDERS"),
    ("GYM TIME-IN & TIME-OUT SYSTEM", "Tracks attendance and active memberships using a unique member ID.", "ATTENDANCE / MEMBERSHIPS"),
    ("ACID REFLUX TRACKER", "Logs meals, symptoms, and habits to help identify possible triggers and show pattern-based risk levels.", "HEALTH / PATTERN TRACKING"),
]

INTERESTS = [
    "Scalable web and mobile applications",
    "AI-assisted development and productivity",
    "API development and integration",
    "Software quality assurance and testing",
    "Modern full-stack development workflows",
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
    (OUT / name).write_text(content, encoding="utf-8")
    print("wrote", name, len(content.encode()), "bytes")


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


def about():
    cols = columns(3)
    wrapped = [wrap(body, 34) for _, body in ABOUT]
    H = 96 + max(len(l) for l in wrapped) * 23 + 30
    b = []
    for (x, w), (label, _), lines in zip(cols, ABOUT, wrapped):
        b.append(panel(x, 4, w, H - 16))
        b.append(f'<path d="M{x + w - 70} {4} L{x + w} 4 L{x + w} 74 Z" fill="url(#dotsBig)" opacity="0.35"/>')
        c, _ = caption(x - 4, 22, label, 15)
        b.append(c)
        for i, line in enumerate(lines):
            b.append(text(x + 20, 92 + i * 23, line, 15.5, BODY, "500"))
    write("about.svg", svg(W, H, "".join(b), " ".join(f"{t}: {d}" for t, d in ABOUT)))


def chips(x, y, maxw, items, size=15):
    out, cx, cy = [], x, y
    for it in items:
        w = len(it) * size * 0.6 + 26
        if cx + w > x + maxw:
            cx, cy = x, cy + 44
        out.append(f'<rect x="{cx + 3}" y="{cy + 3}" width="{w:.0f}" height="32" rx="16" fill="{INK}"/>'
                   f'<rect x="{cx}" y="{cy}" width="{w:.0f}" height="32" rx="16" fill="#FFFFFF" stroke="{INK}" stroke-width="2.5"/>'
                   + text(cx + w / 2, cy + 21.5, it, size, BODY, "700", INK, "middle"))
        cx += w + 10
    return out, cy + 32


def stack():
    cols = columns(3)
    H = 270
    b = []
    for i, ((x, w), (label, items)) in enumerate(zip(cols, STACK)):
        b.append(panel(x, 4, w, H - 16))
        b.append(f'<rect x="{x + 2}" y="{H - 90}" width="{w - 4}" height="76" fill="url(#dots)" opacity="0.12"/>')
        c, _ = caption(x - 4, 22, f"0{i + 1} / {label}", 15)
        b.append(c)
        ch, _ = chips(x + 18, 80, w - 30, items)
        b += ch
    write("stack.svg", svg(W, H, "".join(b), " | ".join(f"{t}: {', '.join(i)}" for t, i in STACK)))


def listgrid(name, items, accent, title, numbered=True):
    cols = columns(2, gutter=24, shadow=5)
    rowh = 62
    rows = (len(items) + 1) // 2
    H = rows * rowh + 14
    b = []
    for i, it in enumerate(items):
        r, c = divmod(i, 2)
        x, w = cols[c]
        if i == len(items) - 1 and len(items) % 2:
            x, w = 4, W - 8 - 5
        y = 4 + r * rowh
        b.append(panel(x, y, w, 46, PAPER, shadow=5, sw=3))
        b.append(f'<rect x="{x}" y="{y}" width="52" height="46" fill="{accent}" stroke="{INK}" stroke-width="3"/>')
        label = f"{i + 1:02d}" if numbered else "+"
        b.append(text(x + 26, y + 34, label, 26, DISPLAY, "400", INK if accent == YELLOW else PAPER, "middle"))
        b.append(text(x + 70, y + 29, it, 17, BODY, "700"))
    write(name, svg(W, H, "".join(b), title + ": " + "; ".join(items)))


def leadership():
    cols = columns(2, gutter=24)
    H = 170
    b = []
    for (x, w), (role, years, org) in zip(cols, LEADERSHIP):
        b.append(panel(x, 4, w, H - 16))
        b.append(f'<rect x="{x + w - 120}" y="6" width="118" height="{H - 20}" fill="url(#dotsBig)" opacity="0.13"/>')
        c, _ = caption(x + 18, 22, years, 14, RED)
        b.append(c.replace(f'fill="{INK}" text-anchor', f'fill="{PAPER}" text-anchor'))
        b.append(text(x + 20, 98, role, 30, DISPLAY, "400", INK, extra='letter-spacing="0.5"'))
        for i, line in enumerate(wrap(org, 40)):
            b.append(text(x + 20, 128 + i * 20, line, 15, TYPE, "700", GREY))
    write("leadership.svg", svg(W, H, "".join(b), "; ".join(f"{r} ({y}), {o}" for r, y, o in LEADERSHIP)))


def projects():
    cols = columns(2, gutter=24)
    cardh, gap = 214, 26
    rows = (len(PROJECTS) + 1) // 2
    H = rows * (cardh + gap) + 4
    b = []
    for i, (title, desc, tags) in enumerate(PROJECTS):
        r, c = divmod(i, 2)
        x, w = cols[c]
        full = i == len(PROJECTS) - 1 and len(PROJECTS) % 2
        if full:
            x, w = 4, W - 8 - 7
        y = 4 + r * (cardh + gap)
        b.append(panel(x, y, w, cardh))
        b.append(f'<path d="M{x + w - 110} {y + cardh} L{x + w} {y + cardh - 110} L{x + w} {y + cardh} Z" fill="url(#dotsBig)" opacity="0.25"/>')
        b.append(f'<rect x="{x}" y="{y}" width="{w}" height="58" fill="{YELLOW if i % 2 == 0 else PAPER2}" stroke="{INK}" stroke-width="3.5"/>')
        b.append(f'<rect x="{x}" y="{y}" width="66" height="58" fill="{INK}"/>'
                 + text(x + 33, y + 42, f"#{i + 1:02d}", 28, DISPLAY, "400", YELLOW if i % 2 == 0 else PAPER, "middle"))
        tsize = min(26, (w - 100) / (len(title) * 0.47))
        b.append(text(x + 82, y + 29 + tsize * 0.42, title, round(tsize, 1), DISPLAY, "400", INK, extra='letter-spacing="0.5"'))
        for j, line in enumerate(wrap(desc, 98 if full else 50)):
            b.append(text(x + 22, y + 92 + j * 23, line, 15.5, BODY, "500"))
        b.append(f'<line x1="{x + 22}" y1="{y + cardh - 46}" x2="{x + 60}" y2="{y + cardh - 46}" stroke="{RED}" stroke-width="4"/>')
        b.append(text(x + 22, y + cardh - 20, tags, 13, TYPE, "700", GREY, extra='letter-spacing="0.5"'))
    write("projects.svg", svg(W, H, "".join(b), " | ".join(f"{t}: {d}" for t, d, _ in PROJECTS)))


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


def button():
    H = 60
    w = 380
    b = [panel(4, 4, w, 44, INK, shadow=5, sw=3),
         f'<path d="M24 16 L40 26 L24 36 Z" fill="{YELLOW}"/>',
         text(56, 33, "OPEN THE INTERACTIVE PORTRAIT", 16, LETTER, "900", PAPER, extra='letter-spacing="1"')]
    write("btn-portrait.svg", svg(w + 12, H, "".join(b), "Open the interactive portrait"))


if __name__ == "__main__":
    hero()
    for s in SECTIONS:
        section(*s)
    about()
    stack()
    listgrid("skills.svg", SKILLS, YELLOW, "Core skills")
    leadership()
    projects()
    listgrid("interests.svg", INTERESTS, RED, "Current interests")
    footer()
    button()
