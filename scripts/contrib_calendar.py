"""Draw the GitHub contribution calendar as a comic panel.

usage: python scripts/contrib_calendar.py <github-user> <out.svg>

Reads the same public calendar GitHub shows on the profile page, so the panel
always matches it (private contributions appear only if "Include private
contributions on my profile" is turned on). Run by .github/workflows/contributions.yml.
"""
import datetime as dt
import re
import sys
import urllib.request
from html import escape, unescape

INK, PAPER, YELLOW, RED, GREY = "#141414", "#F4EFE3", "#F2C14E", "#D7263D", "#6B655A"
# GitHub's levels 0-4 as a comic heat ramp: paper -> pale yellow -> yellow -> red -> ink
LEVELS = ["#E3DCCB", "#F7DE95", "#F2C14E", "#D7263D", INK]
DISPLAY = "Impact, Haettenschweiler, 'Arial Narrow Bold', sans-serif"
TYPE = "'Courier New', Courier, monospace"
LETTER = "'Arial Black', 'Segoe UI Black', Arial, sans-serif"


def fetch(user):
    req = urllib.request.Request(f"https://github.com/users/{user}/contributions",
                                 headers={"User-Agent": "contrib-calendar"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def parse(page):
    tips = {k: unescape(v).strip() for k, v in
            re.findall(r'for="(contribution-day-component-\d+-\d+)"[^>]*>([^<]+)</tool-tip>', page)}
    days = []
    for td in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", page):
        date = re.search(r'data-date="([\d-]+)"', td)
        level = re.search(r'data-level="(\d)"', td)
        cid = re.search(r'id="(contribution-day-component-\d+-\d+)"', td)
        if not (date and level):
            continue
        tip = tips.get(cid.group(1), "") if cid else ""
        m = re.match(r"([\d,]+) contribution", tip)
        days.append((dt.date.fromisoformat(date.group(1)), int(level.group(1)),
                     int(m.group(1).replace(",", "")) if m else 0, tip))
    total = re.search(r'id="js-contribution-activity-description"[^>]*>\s*([\d,]+)', page)
    days.sort()
    return days, (int(total.group(1).replace(",", "")) if total else sum(d[2] for d in days))


def text(x, y, s, size, family, fill=INK, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def render(user, days, total):
    W, cell, gap = 1000, 13, 3
    step = cell + gap
    first = days[0][0] - dt.timedelta(days=(days[0][0].weekday() + 1) % 7)  # back to Sunday
    weeks = (days[-1][0] - first).days // 7 + 1
    gx = (W - 16 - weeks * step) / 2 + 14
    gy = 104
    H = gy + 7 * step + 64
    best = max(days, key=lambda d: d[2])
    active = sum(1 for d in days if d[2] > 0)

    b = [f'<rect x="12" y="12" width="{W - 20}" height="{H - 20}" fill="{INK}"/>',
         f'<rect x="4" y="4" width="{W - 20}" height="{H - 20}" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>',
         f'<rect x="6" y="6" width="{W - 24}" height="{H - 24}" fill="url(#fd)" opacity="0.06"/>',
         f'<rect x="22" y="22" width="300" height="30" fill="{YELLOW}" stroke="{INK}" stroke-width="3"/>',
         text(36, 42, "DAILY LOG  -  LAST 12 MONTHS", 14, TYPE, extra='font-weight="700" letter-spacing="1"')]
    # headline total in an ink box
    label = f"{total:,} CONTRIBUTION{'S' if total != 1 else ''}"
    bw = len(label) * 15 + 40
    b.append(f'<g transform="rotate(-2 {W - 40 - bw / 2} 38)"><rect x="{W - 40 - bw}" y="18" width="{bw}" height="40" fill="{INK}"/>'
             + text(W - 40 - bw / 2, 48, label, 26, DISPLAY, YELLOW, "middle", 'letter-spacing="1.5"') + "</g>")
    stats = f"{active} ACTIVE DAY{'S' if active != 1 else ''}"
    if best[2]:
        stats += f"  /  BEST DAY: {best[2]} ON {best[0].strftime('%b %d').upper()}"
    b.append(text(36, 78, stats, 12, TYPE, GREY, extra='font-weight="700" letter-spacing="1"'))

    # month labels where a month starts
    last_month = None
    for w in range(weeks):
        d = first + dt.timedelta(weeks=w)
        mid_week = d + dt.timedelta(days=6)
        month = mid_week.month if mid_week.day <= 7 else None
        if month and month != last_month and w < weeks - 1:
            b.append(text(gx + w * step, gy - 8, mid_week.strftime("%b").upper(), 11, LETTER, GREY, extra='font-weight="900"'))
            last_month = month
    for r, name in ((1, "MON"), (3, "WED"), (5, "FRI")):
        b.append(text(gx - 8, gy + r * step + 10, name, 10, LETTER, GREY, "end", 'font-weight="900"'))

    today = days[-1][0]
    for date, level, count, tip in days:
        w, r = (date - first).days // 7, (date.weekday() + 1) % 7
        x, y = gx + w * step, gy + r * step
        b.append(f'<rect x="{x:.1f}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{LEVELS[level]}" '
                 f'stroke="{INK}" stroke-opacity="{0.55 if level else 0.12}" stroke-width="1.2"><title>{escape(tip)}</title></rect>')
        if date == today:
            b.append(f'<rect x="{x - 2.5:.1f}" y="{y - 2.5}" width="{cell + 5}" height="{cell + 5}" rx="4" fill="none" stroke="{RED}" stroke-width="2"/>')

    # footer: handle, legend
    b.append(text(30, H - 30, f"@{user}", 13, TYPE, GREY, extra='font-weight="700"'))
    b.append(text(W / 2, H - 30, f"UPDATED {dt.datetime.now(dt.timezone.utc).strftime('%b %d, %Y %H:%M').upper()} UTC", 11, TYPE, GREY, "middle", 'font-weight="700"'))
    lx = W - 40 - 5 * 18 - 40
    b.append(text(lx - 6, H - 30, "LESS", 11, LETTER, GREY, "end", 'font-weight="900"'))
    for i, c in enumerate(LEVELS):
        b.append(f'<rect x="{lx + i * 18}" y="{H - 41}" width="13" height="13" rx="2.5" fill="{c}" stroke="{INK}" stroke-opacity="0.4"/>')
    b.append(text(lx + 5 * 18 + 4, H - 30, "MORE", 11, LETTER, GREY, extra='font-weight="900"'))

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="{escape(label.lower())} in the last year"><title>{escape(label.title())} in the last year</title>'
            f'<defs><pattern id="fd" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<circle cx="4.5" cy="4.5" r="1.5" fill="{INK}"/></pattern></defs>{"".join(b)}</svg>\n')


if __name__ == "__main__":
    user, out = sys.argv[1], sys.argv[2]
    days, total = parse(fetch(user))
    if len(days) < 300:  # page layout changed or fetch failed: keep the last good image
        sys.exit(f"only parsed {len(days)} days; not publishing")
    open(out, "w", encoding="utf-8").write(render(user, days, total))
    print(f"wrote {out}: {total} contributions over {len(days)} days")
