"""Draws the contribution range from real, public GitHub data. No packages needed.

usage: python scripts/activity.py USERNAME
A GITHUB_TOKEN in the environment only raises the request limit. If anything cannot be
read, this stops with an error and the last good pictures stay in place.
"""
import json
import os
import re
import sys
import time
from collections import Counter
from datetime import date
from urllib.request import Request, urlopen

from kit import ASSETS, BLUE, EDGE, GOLD, MUTED, PANEL, ground, line, ridge, svg, text

USER = sys.argv[1]
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
SKIP = {USER.lower(), "pakistani-e-commerce-marketplace-analyzer"}  # This page; and a repo with a whole .venv uploaded.


def get(url):
    head = {"User-Agent": "profile-readme"}
    if "api.github.com" in url and os.environ.get("GITHUB_TOKEN"):
        head["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    for wait in (2, 6, None):
        try:
            return urlopen(Request(url, headers=head), timeout=20).read().decode()
        except OSError:
            if wait is None:
                raise
            time.sleep(wait)


def contributions(first_year):
    """Every day with its count, as shown on the public profile page."""
    days = {}
    for year in range(first_year, date.today().year + 1):
        page = get(f"https://github.com/users/{USER}/contributions?from={year}-01-01&to={year}-12-31")
        tips = dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)<', page))
        cells = re.findall(r"<td[^>]*data-date[^>]*>", page)
        if len(cells) < 28 or not tips:
            sys.exit(f"GitHub's contribution page for {year} could not be read")
        for cell in cells:
            day = re.search(r'data-date="([^"]+)"', cell).group(1)
            count = re.match(r"([\d,]+) contribution", tips.get(re.search(r'id="([^"]+)"', cell).group(1), ""))
            if day.startswith(str(year)):
                days[day] = int(count.group(1).replace(",", "")) if count else 0
    return dict(sorted(days.items()))


def languages(repos):
    """How many repositories really use each language: at least a tenth of that repository's code."""
    used = Counter()
    for repo in repos:
        if repo["fork"] or repo["name"].lower() in SKIP:
            continue
        sizes = json.loads(get(repo["languages_url"]))
        used.update(k for k, v in sizes.items() if v >= sum(sizes.values()) * 0.1)
    return [(k, n) for k, n in used.most_common(4) if n > 1]


def longest_streak(days):
    best = run = 0
    for count in days.values():
        run = run + 1 if count else 0
        best = max(best, run)
    return best


user = json.loads(get(f"https://api.github.com/users/{USER}"))
repos = json.loads(get(f"https://api.github.com/users/{USER}/repos?per_page=100"))
since = int(user["created_at"][:4])
days = contributions(since)
used = languages(repos)

today = date.today()
last = today.year * 12 + today.month - 1
months = [divmod(m, 12) for m in range(last - 23, last + 1)]
heights = [sum(v for d, v in days.items() if d.startswith(f"{y}-{m + 1:02}")) for y, m in months]

facts = [(f"{sum(days.values()):,}", f"contributions since {since}"), (str(user["public_repos"]), "public repositories")]
if (streak := longest_streak(days)) >= 5:
    facts.append((str(streak), "days, longest streak"))


def range_(w, h, floor, top, left):
    """Two years as a skyline: one summit a month, as tall as that month was busy."""
    step = (w - left * 2) / len(months)
    peak = max(heights) or 1
    rise = [(n / peak) ** 0.6 for n in heights]
    # Busier months make taller and broader mountains; where slopes meet, the higher one is seen.
    foot = [0.9 + 1.5 * r for r in rise]
    slope = lambda t: max(r * max(0, 1 - abs(t - i) / f) ** 1.15 for i, (r, f) in enumerate(zip(rise, foot)))
    pts = [(left + step * (t + 0.5), floor - 2 - (floor - top - 2) * slope(t)) for t in [-0.5 + k / 3 for k in range(0, len(months) * 3)] + [len(months) - 0.5]]
    pts += [(left + step * (i + 0.5), floor - 2 - (floor - top - 2) * r) for i, r in enumerate(rise) if r]
    pts = sorted(set(pts))
    body = f'<defs><linearGradient id="r" x2="0" y2="1"><stop stop-color="{BLUE}" stop-opacity=".75"/><stop offset="1" stop-color="{BLUE}" stop-opacity=".08"/></linearGradient></defs>'
    sky = ridge(pts, 0.5, 6, 2)
    body += f'<path d="{ground(sky, floor)}" fill="url(#r)"/><path class="draw" pathLength="1" d="{line(sky)}" fill="none" stroke="{GOLD}" stroke-width="2" stroke-linejoin="round"/>'
    best = heights.index(max(heights))
    if heights[best]:
        x = min(max(left + step * (best + 0.5), left + 60), w - left - 60)
        body += text(f"{x:.0f}", top - 12, f"{heights[best]} in {MONTHS[months[best][1]]} {months[best][0]}", 15, "b", "middle")
    for i, (y, m) in enumerate(months):
        if i % (6 if w < 500 else 3) == 0:
            body += text(f"{left + step * (i + 0.5):.0f}", floor + 24, f"{MONTHS[m]} {y % 100:02}", 14, "m", "middle")
    return body


def bars(x, y, w):
    most = used[0][1] if used else 1
    body = text(x, y, "Languages, by number of repositories", 15, "m")
    for i, (name, n) in enumerate(used):
        yy = y + 30 + i * 28
        body += text(x, yy, name.replace("Jupyter Notebook", "Jupyter"), 15.5) + text(x + w, yy, str(n), 15.5, "b", "end")
        body += f'<rect x="{x + 96}" y="{yy - 9}" width="{w - 126}" height="7" rx="3.5" fill="{EDGE}"/><rect x="{x + 96}" y="{yy - 9}" width="{(w - 126) * n / most:.0f}" height="7" rx="3.5" fill="{GOLD}"/>'
    return body


def number(x, y, big, small):
    return text(x, y, big, 46, "d g") + text(x, y + 26, small, 15, "m")


rows = len(used) * 28
wide = range_(840, 0, 176, 52, 30) + f'<path d="M30 220H810" stroke="{EDGE}"/>'
wide += "".join(number(30 + i * 200, 292, *f) for i, f in enumerate(facts[:2])) + (text(30, 354, " ".join(facts[2]), 15, "m") if len(facts) > 2 else "")
svg("activity", 840, 268 + rows + 18, wide + bars(470, 252, 340), "Contributions and languages")

slim = range_(400, 0, 176, 52, 22) + f'<path d="M22 220H378" stroke="{EDGE}"/>'
slim += "".join(number(22 + i * 200, 278, *f) for i, f in enumerate(facts[:2]))
svg("activity-narrow", 400, 366 + rows + 12, slim + f'<path d="M22 326H378" stroke="{EDGE}"/>' + bars(22, 354, 356), "Contributions and languages")


def calendar():
    """The last year, day by day. The snake replaces this file once its workflow has run."""
    recent = list(days.items())
    recent = [(d, n) for d, n in recent if d <= today.isoformat()][-364:]
    pad = (date.fromisoformat(recent[0][0]).weekday() + 1) % 7
    tone = lambda n: "#161d42" if not n else "#7a5f22" if n < 3 else "#b98f2e" if n < 6 else GOLD
    cells = "".join(f'<rect x="{16 + (i + pad) // 7 * 15.2:.1f}" y="{16 + (i + pad) % 7 * 15}" width="12" height="12" rx="2.5" fill="{tone(n)}"/>' for i, (_, n) in enumerate(recent))
    svg("calendar", 840, 134, cells, "Contribution calendar, last twelve months")


calendar()
print(facts, used, heights)
