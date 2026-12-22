"""Draws the last year of GitHub contributions as a "neural pulse": every active
day is a glowing node, and a signal travels through them in date order.

    python scripts/contributions.py <github-user> <output-folder> [--html saved-page.html]

It reads the public contributions calendar (the same one shown on the profile),
so it needs no token. Only the Python standard library is used. A GitHub Action
runs it every day; see .github/workflows/contributions.yml.
"""
import argparse
import datetime as dt
import math
import re
import sys
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
LOOP, DRAW = 10.0, 6.0            # seconds: one full cycle, and the part spent drawing the line

THEMES = {
    "dark": dict(bg="#0d1526", border="#1f2b45", text="#e6edf3", muted="#93a1b8", trace="#22d3ee",
                 levels=["#1e2a44", "#155e75", "#0891b2", "#22d3ee", "#a78bfa"]),
    "light": dict(bg="#ffffff", border="#d0d7de", text="#0f172a", muted="#526077", trace="#0891b2",
                  levels=["#d8deea", "#67e8f9", "#06b6d4", "#0e7490", "#7c3aed"]),
}


def fetch(user: str) -> str:
    request = urllib.request.Request(
        f"https://github.com/users/{user}/contributions",
        headers={"X-Requested-With": "XMLHttpRequest", "User-Agent": "profile-contributions-svg"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8")


def parse(html: str) -> tuple[list[dict], int]:
    """Returns the days (date, level, count) in date order, and the yearly total."""
    tips = {}
    for target, text in re.findall(r'<tool-tip\b[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        match = re.match(r"\s*(\d[\d,]*|No) contributions?", text)
        if match:
            tips[target] = 0 if match.group(1) == "No" else int(match.group(1).replace(",", ""))
    days = []
    for tag in re.findall(r'<td\b[^>]*\bdata-date="[^"]*"[^>]*>', html):
        attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        level = int(attrs.get("data-level", "0"))
        days.append(dict(date=dt.date.fromisoformat(attrs["data-date"]), level=level,
                         count=tips.get(attrs.get("id"), 1 if level else 0)))
    if not days:
        raise ValueError("No calendar days found: GitHub may have changed the page.")
    days.sort(key=lambda d: d["date"])
    heading = re.search(r"([\d,]+)\s+contributions?\s+in the last year", html)
    total = int(heading.group(1).replace(",", "")) if heading else sum(d["count"] for d in days)
    return days, total


def longest_streak(days: list[dict]) -> int:
    best = run = 0
    for day in days:
        run = run + 1 if day["level"] else 0
        best = max(best, run)
    return best


def draw(days: list[dict], total: int, theme: str, today: dt.date) -> str:
    t = THEMES[theme]
    width, height, x0, y0 = 1000, 262, 62, 82
    first_sunday = days[0]["date"] - dt.timedelta(days=(days[0]["date"].weekday() + 1) % 7)
    columns = (days[-1]["date"] - first_sunday).days // 7 + 1
    step = min(17.0, 900 / columns)

    def place(day):
        col = (day["date"] - first_sunday).days // 7
        row = (day["date"].weekday() + 1) % 7          # Sunday is the top row, as on GitHub
        return col, x0 + col * step + step / 2, y0 + row * step + step / 2

    month_labels, last = [], None
    for day in days:
        col, x, _ = place(day)
        if day["date"].month != last and (day["date"].day <= 7 or not month_labels):
            month_labels.append((col, x, day["date"].strftime("%b")))
            last = day["date"].month
    if len(month_labels) > 1 and month_labels[1][0] - month_labels[0][0] < 3:
        month_labels.pop(0)
    months = "".join(f'<text x="{x - step / 2:.1f}" y="{y0 - 12}" font-size="12" fill="{t["muted"]}">{m}</text>'
                     for _, x, m in month_labels)
    weekdays = "".join(f'<text x="{x0 - 10}" y="{y0 + row * step + step / 2 + 4:.1f}" text-anchor="end" '
                       f'font-size="11" fill="{t["muted"]}">{name}</text>'
                       for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")))

    dots, active = [], []
    for day in days:
        _, x, y = place(day)
        if day["level"]:
            active.append((x, y, day))
        else:
            dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.8"/>')

    trace = nodes = signal = ""
    if active:
        lengths = [0.0]
        for (ax, ay, _), (bx, by, _) in zip(active, active[1:]):
            lengths.append(lengths[-1] + math.hypot(bx - ax, by - ay))
        whole = lengths[-1] or 1.0
        path = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y, _ in active)
        if len(active) > 1:
            trace = (f'<path d="{path}" fill="none" stroke="{t["trace"]}" stroke-opacity=".16" stroke-width="1.2"/>'
                     f'<path class="trace" d="{path}" pathLength="1000" fill="none" stroke="url(#trace)" '
                     f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
            signal = (f'<circle r="5" fill="url(#spark)"><animateMotion dur="{LOOP:g}s" repeatCount="indefinite" '
                      f'calcMode="linear" keyPoints="0;1;1" keyTimes="0;{DRAW / LOOP:g};1" path="{path}"/>'
                      f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{DRAW / LOOP:g};{DRAW / LOOP + .04:g};1" '
                      f'dur="{LOOP:g}s" repeatCount="indefinite"/></circle>')
        parts = []
        for (x, y, day), length in zip(active, lengths):
            level, delay = day["level"], DRAW * length / whole
            core = 2.6 + level * 0.9
            label = f'{day["count"]} contribution{"s" if day["count"] != 1 else ""} on {day["date"]:%d %b %Y}'
            parts.append(f'<g><title>{label}</title>'
                         f'<circle class="halo" style="animation-delay:{delay:.2f}s" cx="{x:.1f}" cy="{y:.1f}" '
                         f'r="{core * 2.7:.1f}" fill="url(#h{level})"/>'
                         f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{core:.1f}" fill="{t["levels"][level]}"/></g>')
        nodes = "".join(parts)
    else:
        nodes = (f'<text x="{width / 2}" y="{y0 + 3.5 * step + 5:.1f}" text-anchor="middle" font-size="15" '
                 f'fill="{t["muted"]}">A quiet year so far. Each new contribution lights up a node here.</text>')

    halos = "".join(f'<radialGradient id="h{i}"><stop offset="0" stop-color="{c}" stop-opacity=".7"/>'
                    f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
                    for i, c in enumerate(t["levels"]))
    legend_x = width - 30 - 5 * 18 - 34
    legend = "".join(f'<circle cx="{legend_x + 14 + i * 18}" cy="{height - 30}" r="{1.8 if i == 0 else 2.6 + i * 0.9:.1f}" '
                     f'fill="{c}"/>' for i, c in enumerate(t["levels"]))
    active_days = sum(1 for d in days if d["level"])
    streak = longest_streak(days)
    words = "contribution" if total == 1 else "contributions"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" font-family="{SANS}" role="img" aria-label="{total} {words} in the last year, on {active_days} active days">
<title>{total} {words} in the last year</title>
<defs>
  <linearGradient id="trace" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t['levels'][2]}"/><stop offset="1" stop-color="{t['levels'][4]}"/></linearGradient>
  <radialGradient id="spark"><stop offset="0" stop-color="#fff"/><stop offset=".45" stop-color="{t['trace']}"/><stop offset="1" stop-color="{t['trace']}" stop-opacity="0"/></radialGradient>
  {halos}
</defs>
<style>
  .trace {{ stroke-dasharray: 1000; stroke-dashoffset: 1000; animation: draw {LOOP:g}s linear infinite; }}
  .halo {{ opacity: .3; transform-box: fill-box; transform-origin: center; animation: fire {LOOP:g}s ease-out infinite; }}
  @keyframes draw {{ 0% {{ stroke-dashoffset: 1000; opacity: 1; }} {DRAW / LOOP * 100:g}% {{ stroke-dashoffset: 0; opacity: 1; }} 90% {{ stroke-dashoffset: 0; opacity: 1; }} 100% {{ stroke-dashoffset: 0; opacity: 0; }} }}
  @keyframes fire {{ 0% {{ opacity: 1; transform: scale(1.6); }} 14% {{ opacity: .3; transform: scale(1); }} 100% {{ opacity: .3; transform: scale(1); }} }}
  @media (prefers-reduced-motion: reduce) {{ .trace {{ animation: none; stroke-dashoffset: 0; }} .halo {{ animation: none; }} }}
</style>
<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="15.5" fill="{t['bg']}" stroke="{t['border']}"/>
<text x="30" y="40" font-size="19" font-weight="700" fill="{t['text']}"><tspan fill="url(#trace)">{total:,}</tspan> {words} in the last year</text>
<text x="{width - 30}" y="40" text-anchor="end" font-size="12.5" fill="{t['muted']}">Updated {today:%d %b %Y}</text>
{months}{weekdays}
<g fill="{t['levels'][0]}">{''.join(dots)}</g>
{trace}{nodes}{signal}
<text x="30" y="{height - 26}" font-size="12.5" fill="{t['muted']}">{active_days} active day{"s" if active_days != 1 else ""} · longest streak {streak} day{"s" if streak != 1 else ""} · the pulse links active days in order</text>
<text x="{legend_x}" y="{height - 26}" text-anchor="end" font-size="12" fill="{t['muted']}">Less</text>
{legend}
<text x="{legend_x + 14 + 4 * 18 + 12}" y="{height - 26}" font-size="12" fill="{t['muted']}">More</text>
</svg>
'''


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("user")
    parser.add_argument("out", type=Path)
    parser.add_argument("--html", type=Path, help="use a saved copy of the calendar page instead of fetching it")
    args = parser.parse_args()
    html = args.html.read_text(encoding="utf-8") if args.html else fetch(args.user)
    days, total = parse(html)
    args.out.mkdir(parents=True, exist_ok=True)
    today = dt.datetime.now(dt.timezone.utc).date()
    for theme in THEMES:
        (args.out / f"contributions-{theme}.svg").write_text(draw(days, total, theme, today), encoding="utf-8")
    print(f"{total} contributions on {sum(1 for d in days if d['level'])} active days -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
