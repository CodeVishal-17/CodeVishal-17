"""Render the profile's GitHub calendar. No fonts, packages or personal token required."""

import json
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen

DAY = timedelta(days=1)
LOGIN = "CodeVishal-17"
QUERY = """
query($login: String!, $start: DateTime!, $end: DateTime!) {
  user(login: $login) {
    createdAt
    contributionsCollection(from: $start, to: $end) {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}
"""


class DayLabels(HTMLParser):
    """Join calendar cells to the public labels that visitors see on hover."""

    def __init__(self):
        super().__init__()
        self.cells = {}
        self.labels = {}
        self.key = None

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "td" and "data-date" in attr:
            self.cells[attr["id"]] = date.fromisoformat(attr["data-date"])
        if tag == "tool-tip":
            self.key = attr.get("for")

    def handle_data(self, data):
        if self.key:
            self.labels[self.key] = self.labels.get(self.key, "") + data

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.key = None

    def values(self, start, end):
        result = {}
        for key, d in self.cells.items():
            if start <= d <= end:
                first = self.labels[key].strip().split()[0].replace(",", "")
                result[d] = 0 if first == "No" else int(first)
        if len(result) != (end - start).days + 1:
            raise ValueError("Incomplete public contribution calendar")
        return result


def published_days(start, end):
    # No credentials. This includes only the totals visible on the public profile.
    url = (f"https://github.com/users/{LOGIN}/contributions"
           f"?tab=overview&from={end:%Y-%m}-01&to={end}")
    request = Request(url, headers={"Accept-Language": "en", "User-Agent": "CodeVishal-17-profile"})
    parser = DayLabels()
    with urlopen(request, timeout=15) as page:
        parser.feed(page.read().decode("utf-8"))
    parser.close()
    return parser.values(start, end)


def calendar(today):
    """Query one year at a time, keeping cross-year runs intact."""
    counts = {}
    year = today.year
    while True:
        start = date(year, 1, 1)
        end = min(date(year, 12, 31), today)
        raw = subprocess.check_output([
            "gh", "api", "graphql", "-f", f"query={QUERY}", "-f", f"login={LOGIN}",
            "-f", f"start={start}T00:00:00Z", "-f", f"end={end}T23:59:59Z",
        ], timeout=45)
        result = json.loads(raw)
        if result.get("errors"):
            raise ValueError(result["errors"])
        user = result["data"]["user"]
        joined = date.fromisoformat(user["createdAt"][:10])
        # The API can omit anonymised contributions shown on the public profile.
        # Prefer complete public calendar years. Fall back to GraphQL if the
        # HTML changes or the public calendar is temporarily unavailable.
        try:
            visible = published_days(start, end)
        except (OSError, ValueError, KeyError, IndexError) as exc:
            print(f"{year}: using API counts ({type(exc).__name__})")
            visible = {}
            for week in user["contributionsCollection"]["contributionCalendar"]["weeks"]:
                for entry in week["contributionDays"]:
                    d = date.fromisoformat(entry["date"])
                    if start <= d <= end:
                        visible[d] = int(entry["contributionCount"])
            first = max(joined, start)
            if len(visible) < (end - first).days + 1:
                raise ValueError(f"Incomplete calendar for {year}")
        else:
            print(f"{year}: public profile calendar")
        counts.update(visible)
        if year <= joined.year:
            return counts
        year -= 1


def summarize(counts, today):
    active = sorted(d for d, n in counts.items() if n > 0 and d <= today)
    previous = None
    best = run = 0
    for d in active:
        run = run + 1 if previous and d == previous + DAY else 1
        best = max(best, run)
        previous = d
    # An unfinished day with no activity yet doesn't break yesterday's streak.
    current = run if previous and previous >= today - DAY else 0
    return sum(counts[d] for d in active), current, best


def render(counts, today, dark):
    total, current, best = summarize(counts, today)
    ink, blue, orange, muted = (
        ("#f1eee4", "#91cddd", "#ff865c", "#a9b9c5") if dark
        else ("#152331", "#185779", "#bd431f", "#445968")
    )
    parts = []
    add = parts.append
    add('<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="208" '
        'viewBox="0 0 1000 208" role="img" aria-labelledby="title desc">')
    add(f'<title id="title">{total:,} contributions · Current streak {current} days · '
        f'Longest streak {best} days</title>')
    add(f'<desc id="desc">All-time figures as of {today}. Each bar shows contributions '
        'in one of the last 52 weeks. The final bar covers the most recent seven days.</desc>')
    add("""<style>
text{text-anchor:middle}
.label,.date{font-family:ui-monospace,"SFMono-Regular",Consolas,"Liberation Mono",monospace}
.label{font-size:20px;letter-spacing:1.25px}
.date{font-size:16px}
.value{font:56px Georgia,"Times New Roman",serif}
.unit{font-size:37px;font-style:italic}
@keyframes blink{0%,100%{opacity:.45}50%{opacity:1}}
.now{animation:blink 3.5s ease-in-out infinite}
@media(max-width:520px){.label{font-size:25px;letter-spacing:0}.date{font-size:21px}}
@media(prefers-reduced-motion:reduce){.now{animation:none}}
</style>""")
    add(f'<path d="M333 12v73M667 12v73" stroke="{blue}" stroke-opacity=".32" stroke-width="1.4"/>')
    for x, title, value, color in (
        (161, "CONTRIBUTIONS", total, ink),
        (500, "CURRENT STREAK", current, orange),
        (839, "LONGEST STREAK", best, ink),
    ):
        unit = ""
        if title.endswith("STREAK"):
            unit = '<tspan class="unit" dx="10">day' + ('' if value == 1 else 's') + '</tspan>'
        add(f'<text class="label" x="{x}" y="27" fill="{muted}">{title}</text>')
        add(f'<text class="value" x="{x}" y="85" fill="{color}">{value:,}{unit}</text>')

    first = today - DAY * 363
    weeks = [sum(counts.get(first + DAY * (7 * i + j), 0) for j in range(7))
             for i in range(52)]
    top = max(max(weeks), 1)
    for i, value in enumerate(weeks):
        x = 12 + i * 976 / 51
        height = value / top * 48
        accent = ' class="now"' if i == 51 else ''
        color = orange if i == 51 else blue
        end = first + DAY * (i * 7 + 6)
        add(f'<g{accent}><title>{end - DAY * 6} – {end} · {value}</title>')
        if value:
            add(f'<path d="M{x:.1f} 168v-{height:.2f}" stroke="{color}" '
                'stroke-width="7.8" stroke-linecap="round"/>')
        else:
            add(f'<circle cx="{x:.1f}" cy="168" r="2.35" fill="{muted}" opacity=".5"/>')
        add('</g>')
    for x, text, align in (
        (7, first.strftime("%d %b %Y"), "start"),
        (500, "Weekly contributions", "middle"),
        (993, today.strftime("%d %b %Y"), "end"),
    ):
        add(f'<text class="date" x="{x}" y="200" fill="{muted}" '
            f'style="text-anchor:{align}">{text}</text>')
    add("</svg>\n")
    return "\n".join(parts)


if __name__ == "__main__":
    today = datetime.now(timezone.utc).date()
    days = calendar(today)
    for theme in ("light", "dark"):
        dest = Path(sys.argv[1]) / f"activity-{theme}.svg"
        dest.write_text(render(days, today, theme == "dark"), encoding="utf-8")
    print("Contributions, current streak, best streak:", *summarize(days, today))
