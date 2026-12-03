"""Draw every year of GitHub contributions as one comic panel, with each day's count printed in its square.

usage: python scripts/contrib_calendar.py <github-user> <out.svg>

Data source:
  * CONTRIB_TOKEN env var set (a personal access token of <github-user>, scope read:user):
    GitHub GraphQL API, which includes private contributions because the viewer is you.
  * otherwise: the public calendar on the profile page (private work shows only if
    "Include private contributions on my profile" is on).
Run by .github/workflows/contributions.yml.
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request
from html import escape, unescape

INK, PAPER, YELLOW, RED, GREY = "#141414", "#F4EFE3", "#F2C14E", "#D7263D", "#6B655A"
LEVELS = ["#E3DCCB", "#F7DE95", "#F2C14E", "#D7263D", INK]   # GitHub levels 0-4
NUM_COLOR = [INK, INK, INK, "#FFFFFF", YELLOW]               # count text per level
DISPLAY = "Impact, Haettenschweiler, 'Arial Narrow Bold', sans-serif"
TYPE = "'Courier New', Courier, monospace"
LETTER = "'Arial Black', 'Segoe UI Black', Arial, sans-serif"
UA = {"User-Agent": "contrib-calendar"}
GQL_LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def get(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


# ------------------------------------------------------------------ data
def year_graphql(user, year, token):
    q = """query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){contributionsCollection(from:$f,to:$t){
           contributionCalendar{weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""
    body = json.dumps({"query": q, "variables": {"u": user, "f": f"{year}-01-01T00:00:00Z", "t": f"{year}-12-31T23:59:59Z"}})
    res = json.loads(get("https://api.github.com/graphql", body.encode(), {"Authorization": f"bearer {token}"}))
    if "errors" in res:
        sys.exit(f"GraphQL error: {res['errors']}")
    weeks = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {dt.date.fromisoformat(d["date"]): (d["contributionCount"], GQL_LEVEL[d["contributionLevel"]])
            for w in weeks for d in w["contributionDays"]}


def year_public(user, year):
    page = get(f"https://github.com/users/{user}/contributions?from={year}-01-01&to={year}-12-31")
    tips = dict(re.findall(r'for="(contribution-day-component-\d+-\d+)"[^>]*>([^<]+)</tool-tip>', page))
    out = {}
    for td in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", page):
        date, level = re.search(r'data-date="([\d-]+)"', td), re.search(r'data-level="(\d)"', td)
        cid = re.search(r'id="(contribution-day-component-\d+-\d+)"', td)
        if not (date and level):
            continue
        m = re.match(r"([\d,]+) contribution", unescape(tips.get(cid.group(1), "")).strip()) if cid else None
        out[dt.date.fromisoformat(date.group(1))] = (int(m.group(1).replace(",", "")) if m else 0, int(level.group(1)))
    return out


def collect(user):
    token = os.environ.get("CONTRIB_TOKEN", "").strip()
    if token:
        try:  # check the token once; an expired one falls back to public data instead of failing
            get("https://api.github.com/user", headers={"Authorization": f"bearer {token}"})
        except urllib.error.HTTPError as err:
            print(f"::warning::CONTRIB_TOKEN rejected ({err.code}); using public data only")
            token = ""
    joined = int(json.loads(get(f"https://api.github.com/users/{user}"))["created_at"][:4])
    today = dt.datetime.now(dt.timezone.utc).date()
    years = {}
    for y in range(joined, today.year + 1):
        days = year_graphql(user, y, token) if token else year_public(user, y)
        years[y] = {d: v for d, v in days.items() if d.year == y and d <= today}
    return years, ("private + public" if token else "public"), today


# ------------------------------------------------------------------ drawing
def text(x, y, s, size, family, fill=INK, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" {extra}>{escape(str(s))}</text>')


def render(user, years, source, today):
    W, cell, gap = 1000, 14, 2
    step = cell + gap
    gx, top = 106, 116
    block = 7 * step + 40
    order = sorted(years, reverse=True)                       # newest year first
    H = top + len(order) * block + 50

    all_days = [(d, c) for y in years.values() for d, (c, _) in y.items()]
    total = sum(c for _, c in all_days)
    active = sum(1 for _, c in all_days if c)
    best = max(all_days, key=lambda x: x[1]) if all_days else (today, 0)

    b = [f'<rect x="12" y="12" width="{W - 20}" height="{H - 20}" fill="{INK}"/>',
         f'<rect x="4" y="4" width="{W - 20}" height="{H - 20}" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>',
         f'<rect x="6" y="6" width="{W - 24}" height="{H - 24}" fill="url(#fd)" opacity="0.06"/>',
         f'<rect x="22" y="22" width="{len(order) and 330}" height="30" fill="{YELLOW}" stroke="{INK}" stroke-width="3"/>',
         text(36, 42, f"DAILY LOG  -  {min(order)} TO NOW", 14, TYPE, extra='font-weight="700" letter-spacing="1"')]
    label = f"{total:,} CONTRIBUTION{'S' if total != 1 else ''}"
    bw = len(label) * 15 + 40
    b.append(f'<g transform="rotate(-2 {W - 40 - bw / 2} 38)"><rect x="{W - 40 - bw}" y="18" width="{bw}" height="40" fill="{INK}"/>'
             + text(W - 40 - bw / 2, 48, label, 26, DISPLAY, YELLOW, "middle", 'letter-spacing="1.5"') + "</g>")
    stats = f"{active} ACTIVE DAY{'S' if active != 1 else ''}"
    if best[1]:
        stats += f"  /  BEST DAY: {best[1]} ON {best[0].strftime('%b %d, %Y').upper()}"
    b.append(text(36, 80, stats, 12, TYPE, GREY, extra='font-weight="700" letter-spacing="1"'))

    for i, y in enumerate(order):
        days = years[y]
        by = top + i * block
        jan1 = dt.date(y, 1, 1)
        first = jan1 - dt.timedelta(days=(jan1.weekday() + 1) % 7)  # Sunday on/before Jan 1
        ytotal = sum(c for c, _ in days.values())
        # year tab
        b.append(f'<rect x="22" y="{by}" width="70" height="{7 * step - gap}" fill="{INK}"/>'
                 + text(57, by + 40, y, 24, DISPLAY, YELLOW, "middle", 'letter-spacing="1"')
                 + f'<line x1="36" y1="{by + 52}" x2="78" y2="{by + 52}" stroke="{YELLOW}" stroke-width="2"/>'
                 + text(57, by + 74, f"{ytotal:,}", 18, DISPLAY, PAPER, "middle")
                 + text(57, by + 90, "CONTRIB.", 9, LETTER, PAPER, "middle", 'font-weight="900" letter-spacing="0.5"'))
        # month labels
        for m in range(1, 13):
            d1 = dt.date(y, m, 1)
            b.append(text(gx + (d1 - first).days // 7 * step, by - 6, d1.strftime("%b").upper(), 10, LETTER, GREY,
                          extra='font-weight="900"'))
        # day cells (whole year; future days left blank)
        d = jan1
        while d.year == y:
            w, r = (d - first).days // 7, (d.weekday() + 1) % 7
            x, yy = gx + w * step, by + r * step
            if d <= today:
                count, level = days.get(d, (0, 0))
                b.append(f'<rect x="{x}" y="{yy}" width="{cell}" height="{cell}" rx="2.5" fill="{LEVELS[level]}" '
                         f'stroke="{INK}" stroke-opacity="{0.6 if level else 0.12}" stroke-width="1.1">'
                         f'<title>{count} contribution{"s" if count != 1 else ""} on {d:%B %d, %Y}</title></rect>')
                if count:
                    fs = 8.5 if count < 100 else 6.5
                    b.append(text(x + cell / 2, yy + cell / 2 + fs * 0.36, count, fs, LETTER, NUM_COLOR[level], "middle",
                                  'font-weight="900"'))
                if d == today:
                    b.append(f'<rect x="{x - 2.5}" y="{yy - 2.5}" width="{cell + 5}" height="{cell + 5}" rx="4" fill="none" '
                             f'stroke="{RED}" stroke-width="2"/>')
            else:
                b.append(f'<rect x="{x}" y="{yy}" width="{cell}" height="{cell}" rx="2.5" fill="none" '
                         f'stroke="{INK}" stroke-opacity="0.12" stroke-dasharray="2 2"/>')
            d += dt.timedelta(days=1)

    b.append(text(30, H - 30, f"@{user}", 13, TYPE, GREY, extra='font-weight="700"'))
    now = dt.datetime.now(dt.timezone.utc).strftime("%b %d, %Y %H:%M").upper()
    b.append(text(W / 2, H - 30, f"UPDATED {now} UTC  /  {source.upper()}", 11, TYPE, GREY, "middle", 'font-weight="700"'))
    lx = W - 40 - 5 * 18 - 40
    b.append(text(lx - 6, H - 30, "LESS", 11, LETTER, GREY, "end", 'font-weight="900"'))
    for k, c in enumerate(LEVELS):
        b.append(f'<rect x="{lx + k * 18}" y="{H - 41}" width="13" height="13" rx="2.5" fill="{c}" stroke="{INK}" stroke-opacity="0.4"/>')
    b.append(text(lx + 5 * 18 + 4, H - 30, "MORE", 11, LETTER, GREY, extra='font-weight="900"'))

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="{escape(label.lower())} since {min(order)}"><title>{escape(label.title())} since {min(order)}</title>'
            f'<defs><pattern id="fd" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<circle cx="4.5" cy="4.5" r="1.5" fill="{INK}"/></pattern></defs>{"".join(b)}</svg>\n')


if __name__ == "__main__":
    user, out = sys.argv[1], sys.argv[2]
    years, source, today = collect(user)
    if sum(len(v) for v in years.values()) < 30:  # fetch/parse failed: keep the last good image
        sys.exit("too little calendar data parsed; not publishing")
    open(out, "w", encoding="utf-8").write(render(user, years, source, today))
    print(f"wrote {out} ({source}): {sum(c for y in years.values() for c, _ in y.values())} contributions, years {sorted(years)}")
