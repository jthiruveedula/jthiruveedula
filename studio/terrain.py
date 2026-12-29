"""The contribution terrain: a year of GitHub activity drawn as a surveyed section.

The ground surface is the weekly total on a linear scale. It holds two strata,
Monday to Friday below and the weekend above, so each one's thickness is what those
days added that week. The core sample splits the same year into all seven days.

    GITHUB_TOKEN=... python3 studio/terrain.py
    python3 studio/terrain.py --sample /some/dir --shape zero

The same data always redraws the same bytes, so the daily workflow only commits when
the rolling year of data has changed.
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import random
import sys
import urllib.request

from kit import MARGIN, OUT, THEMES, WIDTHS, Sheet, build, measure

NAME = "terrain"
LOGIN = os.environ.get("PROFILE_LOGIN") or "jthiruveedula"
API = "https://api.github.com/graphql"
QUERY = """query($login:String!){user(login:$login){contributionsCollection{
contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}"""

# Sunday first, matching GitHub's week; index equals the API's `weekday`.
DAYS = ("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat")
WEEKEND = (0, 6)  # Sunday and Saturday, as indexes into DAYS
WORKDAYS = (1, 2, 3, 4, 5)
# Share of ink mixed into the background: far enough apart to read inside a thin spike.
TONES = {"weekday": .16, "weekend": .58}
SCALE_STEPS = (5, 10, 25, 50, 100, 200, 250, 500, 1000, 2500, 5000)
SLOPE = .5  # ridge gradient at a surveyed week: 1 is a straight line, 0 a flat top
MIN_PEAK = 10  # keeps the scale meaningful for a quiet or empty year

LAYOUTS = {
    "wide": dict(height=380, left=62, right=926, top=122, datum=320, small=17, total=40),
    "narrow": dict(height=480, left=50, right=586, top=152, datum=312, small=19, total=38),
}


# ---------------------------------------------------------------- data

def fetch_weeks():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN is not set")
    body = json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode()
    request = urllib.request.Request(API, data=body, headers={
        "Authorization": f"bearer {token}", "User-Agent": "profile-terrain"})
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if payload.get("errors"):
        raise RuntimeError(f"GraphQL: {payload['errors'][0].get('message')}")
    calendar = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = parse_weeks(calendar["weeks"])
    if not weeks:
        raise RuntimeError("the calendar came back empty")
    return weeks


def parse_weeks(raw):
    """Turn API weeks into {start, days[7]}; days outside the window count zero."""
    weeks = []
    for week in raw:
        days = [0] * 7
        for day in week["contributionDays"]:
            days[day["weekday"]] = day["contributionCount"]
        first = week["contributionDays"][0]
        start = dt.date.fromisoformat(first["date"]) - dt.timedelta(days=first["weekday"])
        end = dt.date.fromisoformat(week["contributionDays"][-1]["date"])
        weeks.append({"start": start, "end": end, "days": days})
    return weeks


def sample_weeks(shape):
    """Synthetic years for checking the drawing's edge cases."""
    rng = random.Random(7)
    sunday = dt.date(2025, 3, 2)
    weeks = []
    for i in range(53):
        if shape == "zero":
            days = [0] * 7
        elif shape == "sparse":
            days = [0] * 7
            if i in (9, 31):
                days[3] = 1 + i % 3
        elif shape == "spiky":
            days = [rng.randint(0, 2) for _ in DAYS]
            if i == 52:
                days = [900, 600, 300, 0, 0, 0, 0]
        else:
            days = [rng.randint(5, 60) for _ in DAYS]
        start = sunday + dt.timedelta(weeks=i)
        weeks.append({"start": start, "end": start + dt.timedelta(6), "days": days})
    return weeks


# ---------------------------------------------------------------- geometry

def short_date(day):
    return f"{day.day} {day:%b}"


def busiest_week(totals):
    if not max(totals):
        return None
    return max(range(len(totals)), key=lambda i: (totals[i], i))


class Survey:
    """Maps week index and count to sheet coordinates for one layout."""

    def __init__(self, weeks, layout):
        self.weeks = weeks
        self.totals = [sum(w["days"]) for w in weeks]
        self.peak = max(max(self.totals), MIN_PEAK)
        # The latest of the busiest weeks, or None for an empty year.
        self.busiest = busiest_week(self.totals)
        self.spec = dict(LAYOUTS[layout])
        # Four-figure weeks need a wider margin for the scale.
        step = next((s for s in SCALE_STEPS if self.peak / s <= 3), SCALE_STEPS[-1])
        self.gridlines = range(step, self.peak + 1, step)
        widest = max(measure(f"{v:,}", self.spec["small"]) for v in self.gridlines)
        self.spec["left"] = max(self.spec["left"], widest + 8 + MARGIN)
        self.step = (self.spec["right"] - self.spec["left"]) / len(weeks)

    def x(self, i):
        return self.spec["left"] + (i + .5) * self.step

    def y(self, count):
        datum = self.spec["datum"]
        return datum - count / self.peak * (datum - self.spec["top"])

    def profile(self, values):
        """Cubic segments of a rounded ridge through every weekly value.

        The two end half weeks are level. Every layer is eased the same way between
        neighbouring weeks, so layers never cross and no hill rises above the value
        it was surveyed at.
        """
        ys = [self.y(v) for v in values]
        xs = [self.x(i) for i in range(len(values))]
        left, right = self.spec["left"], self.spec["right"]
        ridge = [((left, ys[0]), (left, ys[0]), (xs[0], ys[0]), (xs[0], ys[0]))]
        for i in range(len(values) - 1):
            third, lean = self.step / 3, (ys[i + 1] - ys[i]) * SLOPE / 3
            ridge.append(((xs[i], ys[i]), (xs[i] + third, ys[i] + lean),
                          (xs[i + 1] - third, ys[i + 1] - lean), (xs[i + 1], ys[i + 1])))
        ridge.append(((xs[-1], ys[-1]), (xs[-1], ys[-1]), (right, ys[-1]), (right, ys[-1])))
        return ridge


def pair(point):
    return f"{point[0]:.1f} {point[1]:.1f}"


def trace(ridge):
    return "".join(f"C{pair(b)} {pair(c)} {pair(d)}" for _, b, c, d in ridge)


def backwards(ridge):
    return [segment[::-1] for segment in reversed(ridge)]


# ---------------------------------------------------------------- drawing

def tone(sheet, kind):
    """A solid ink tint, opaque so gridlines do not show through the ground."""
    ink, bg = (sheet.c[name].lstrip("#") for name in ("ink", "bg"))
    share = TONES[kind]
    mixed = (round(int(ink[i:i + 2], 16) * share + int(bg[i:i + 2], 16) * (1 - share))
             for i in (0, 2, 4))
    return "#" + "".join(f"{channel:02x}" for channel in mixed)


def swatch(sheet, x, baseline, kind, label):
    """One key entry; returns the x where the next one can start."""
    size = LAYOUTS[sheet.layout]["small"]
    sheet.add(f'<rect x="{x:.1f}" y="{baseline - 13}" width="22" height="14" '
              f'fill="{tone(sheet, kind)}" stroke="{sheet.c["ink"]}" stroke-width="1"/>')
    return x + 30 + sheet.text(x + 30, baseline, label, size, "bold") + 22


def line(sheet, x1, y1, x2, y2, color="ink", width=1, extra=""):
    sheet.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
              f'stroke="{sheet.c[color]}" stroke-width="{width}"{extra}/>')


def draw_header(sheet, total, narrow):
    spec = LAYOUTS[sheet.layout]
    noun = "contribution" if total == 1 else "contributions"
    width = sheet.text(8, 42, f"{total:,} {noun}", spec["total"], "display")
    if narrow:
        sheet.text(8, 68, "on GitHub in the last year", 21, color="mid")
        x = 8 + sheet.text(8, 91, "Weekly totals:", 19, color="mid") + 14
        baseline = 91
    else:
        sheet.text(8 + width + 14, 42, "on GitHub in the last year", 21, color="mid")
        x = 8 + sheet.text(8, 70, "Weekly totals on a linear scale:", 17, color="mid") + 16
        baseline = 70
    x = swatch(sheet, x, baseline, "weekday", "Weekdays")
    swatch(sheet, x, baseline, "weekend", "Weekend")


def draw_scale(sheet, survey):
    spec = survey.spec
    for value in survey.gridlines:
        y = survey.y(value)
        line(sheet, spec["left"], y, spec["right"], y, "faint", 1, ' stroke-dasharray="2 5"')
        sheet.text(spec["left"] - 8, y + 6, f"{value:,}", spec["small"], color="mid", anchor="end")
    sheet.text(spec["left"] - 8, spec["datum"] + 6, "0", spec["small"], color="mid", anchor="end")


def draw_strata(sheet, survey):
    """Monday to Friday form the lower stratum; the weekend rests on top."""
    floor = survey.profile([0] * len(survey.weeks))
    running = [0] * len(survey.weeks)
    for kind, days in (("weekday", WORKDAYS), ("weekend", WEEKEND)):
        running = [r + sum(w["days"][d] for d in days) for r, w in zip(running, survey.weeks)]
        roof = survey.profile(running)
        crest = f"M{pair(roof[0][0])}{trace(roof)}"
        sheet.add(f'<path d="{crest}L{pair(floor[-1][3])}{trace(backwards(floor))}Z" '
                  f'fill="{tone(sheet, kind)}"/>',
                  f'<path d="{crest}" fill="none" stroke="{sheet.c["ink"]}" stroke-width=".7"/>')
        floor = roof
    sheet.add(f'<path d="M{pair(floor[0][0])}{trace(floor)}" fill="none" '
              f'stroke="{sheet.c["ink"]}" stroke-width="2.5" stroke-linejoin="round"/>')
    for i, total in enumerate(survey.totals):
        if total:
            sheet.add(f'<circle cx="{survey.x(i):.1f}" cy="{survey.y(total):.1f}" r="2" '
                      f'fill="{sheet.c["ink"]}"/>')


def draw_ground(sheet, survey):
    """The datum, the cut earth under it, and the months."""
    spec = survey.spec
    left, right, datum = spec["left"], spec["right"], spec["datum"]
    line(sheet, left - 4, datum, right + 4, datum, "ink", 2.5)
    x = left
    while x < right - 8:
        line(sheet, x + 8, datum + 3, x, datum + 11, "line")
        x += 9
    named_year = False
    last_end = 0
    for i, week in enumerate(survey.weeks):
        first = next((week["start"] + dt.timedelta(d) for d in range(7)
                      if (week["start"] + dt.timedelta(d)).day == 1
                      and week["start"] + dt.timedelta(d) <= week["end"]), None)
        if first is None:
            continue
        x = survey.x(i)
        half = measure(f"{first:%b}", spec["small"]) / 2
        if x - half < last_end + 6 or x + half > sheet.w - 8:
            continue
        line(sheet, x, datum, x, datum + 16, "mid")
        sheet.text(x, datum + 34, f"{first:%b}", spec["small"], color="mid", anchor="middle")
        if first.month == 1 or not named_year:
            sheet.text(x, datum + 52, str(first.year), spec["small"], color="mid", anchor="middle")
            named_year = True
        last_end = x + half


def clamp_centre(sheet, x, width):
    return min(max(x, 8 + width / 2), sheet.w - 8 - width / 2)


def draw_busiest(sheet, survey):
    """Label the peak, unless it is the latest week: the amber label covers that."""
    totals, spec, busiest = survey.totals, survey.spec, survey.busiest
    if busiest is None:
        sheet.text((spec["left"] + spec["right"]) / 2, spec["datum"] - 24,
                   "Level ground: nothing recorded yet", spec["small"], color="mid",
                   anchor="middle")
        return
    if busiest == len(totals) - 1:
        return
    x, y = survey.x(busiest), survey.y(totals[busiest])
    label = f"Busiest: {totals[busiest]:,}, week of {short_date(survey.weeks[busiest]['start'])}"
    width = measure(label, spec["small"], "bold")
    centre = clamp_centre(sheet, x, width)
    if centre + width / 2 > survey.x(len(totals) - 1) - 8:
        centre = survey.x(len(totals) - 1) - 8 - width / 2
    line(sheet, x, y - 4, x, y - 11, "ink")
    sheet.text(centre, y - 16, label, spec["small"], "bold", anchor="middle", halo=True)


def draw_surveyor(sheet, survey):
    """A figure with a level, for scale, on the flattest early ground there is room on."""
    spec = survey.spec
    reach = int(60 / survey.step) + 1
    flat = survey.peak * 8 / (spec["datum"] - spec["top"])
    for first in range(1, len(survey.totals) - reach - 8):
        if max(survey.totals[first - 1:first + reach + 1]) <= flat:
            break
    else:
        return
    x, base = survey.x(first) + 14, spec["datum"] - 2
    ink = sheet.c["ink"]
    figure = (f"M{x} {base}L{x + 5} {base - 16}L{x + 10} {base}"
              f"M{x + 5} {base - 16}L{x + 8} {base - 30}L{x + 18} {base - 28}")
    tripod = (f"M{x + 18} {base}L{x + 25} {base - 25}L{x + 32} {base}"
              f"M{x + 25} {base - 25}V{base}")
    sheet.add(f'<path d="{figure}{tripod}" fill="none" stroke="{ink}" stroke-width="1.5" '
              f'stroke-linecap="round" stroke-linejoin="round"/>',
              f'<circle cx="{x + 9:.1f}" cy="{base - 34}" r="4.5" fill="{ink}"/>',
              f'<path d="M{x + 18} {base - 31}h13v7h-13zM{x + 31} {base - 29.5}h5v4h-5z" '
              f'fill="{sheet.c["bg"]}" stroke="{ink}" stroke-width="1.5"/>')


def draw_latest(sheet, survey):
    """The only amber on the sheet: a staff standing on the most recent week."""
    spec = survey.spec
    last = len(survey.totals) - 1
    total = survey.totals[last]
    x, ground = survey.x(last), survey.y(total)
    head = spec["top"] - (46 if sheet.layout == "wide" else 42)
    label = f"Week of {short_date(survey.weeks[last]['start'])} so far: {total:,}"
    if survey.busiest == last:
        label = f"Busiest week, still open: {total:,}"
    sheet.style("@keyframes rise{to{stroke-dashoffset:-24}}"
                ".staff{animation:rise 3s linear infinite}")
    sheet.add(f'<line class="staff" x1="{x:.1f}" y1="{ground:.1f}" x2="{x:.1f}" y2="{head:.1f}" '
              f'stroke="{sheet.c["accent_fill"]}" stroke-width="2.5" stroke-dasharray="9 3"/>')
    sheet.add(f'<circle cx="{x:.1f}" cy="{ground:.1f}" r="4.5" fill="{sheet.c["accent_fill"]}" '
              f'stroke="{sheet.c["ink"]}" stroke-width="1"/>')
    line(sheet, x + 1, head, x - 12, head, "accent", 2.5)
    sheet.text(x - 18, head + 6, label, spec["small"], "bold", "accent", anchor="end", halo=True)


def spread(centres, gap, low, high):
    """Nudge label positions apart while keeping them in order and in range."""
    placed = []
    for c in centres:
        placed.append(max(c, placed[-1] + gap if placed else low))
    ceiling = high
    for i in reversed(range(len(placed))):
        placed[i] = min(placed[i], ceiling)
        ceiling = placed[i] - gap
    return placed


def core_segment(sheet, day, x, y, w, h):
    sheet.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
              f'fill="{tone(sheet, "weekend" if day in WEEKEND else "weekday")}" '
              f'stroke="{sheet.c["ink"]}" stroke-width="1"/>')


def draw_core_upright(sheet, by_day):
    """Wide layout: a borehole standing beside the section."""
    spec = LAYOUTS["wide"]
    x, width, top, datum = 972, 46, spec["top"], spec["datum"]
    sheet.text(x, top - 24, "The year by weekday", 17, "bold")
    total = sum(by_day)
    centres, y = [], top
    for day, count in enumerate(by_day):
        height = (datum - top) * count / total if total else (datum - top) / 7
        if total:
            core_segment(sheet, day, x, y, width, height)
        centres.append(y + height / 2)
        y += height
    sheet.add(f'<rect x="{x}" y="{top}" width="{width}" height="{datum - top}" fill="none" '
              f'stroke="{sheet.c["ink"]}" stroke-width="1.5"/>')
    for day, at in enumerate(spread(centres, 28, top + 6, datum - 2)):
        sheet.add(f'<polyline points="{x + width},{centres[day]:.1f} {x + width + 9},{centres[day]:.1f} '
                  f'{x + width + 18},{at:.1f} {x + width + 25},{at:.1f}" fill="none" '
                  f'stroke="{sheet.c["line"]}" stroke-width="1"/>')
        sheet.text(x + width + 31, at + 6, DAYS[day], 17, color="mid")
        sheet.text(sheet.w - 36, at + 6, f"{by_day[day]:,}", 17, "bold", anchor="end")


def draw_core_lying(sheet, by_day):
    """Narrow layout: the same core laid flat in its tray under the section."""
    left, right, top, height = 8, 592, 402, 24
    sheet.text(left, top - 10, "Core sample: the whole year by weekday", 19, "bold")
    total = sum(by_day)
    widths = [(right - left) * (c / total if total else 1 / 7) for c in by_day]
    centres, x = [], left
    for day, width in enumerate(widths):
        if total:
            core_segment(sheet, day, x, top, width, height)
        centres.append(x + width / 2)
        x += width
    sheet.add(f'<rect x="{left}" y="{top}" width="{right - left}" height="{height}" fill="none" '
              f'stroke="{sheet.c["ink"]}" stroke-width="1.5"/>')
    for day, at in enumerate(spread(centres, 70, 34, 566)):
        line(sheet, centres[day], top + height, at, top + height + 7, "line")
        sheet.text(at, top + height + 26, DAYS[day], 19, color="mid", anchor="middle")
        sheet.text(at, top + height + 48, f"{by_day[day]:,}", 19, "bold", anchor="middle")


def describe(weeks):
    totals = [sum(w["days"]) for w in weeks]
    by_day = [sum(w["days"][d] for w in weeks) for d in range(7)]
    text = (f"{sum(totals):,} contributions on GitHub in the last year, drawn as weekly "
            f"totals split into weekdays and weekend. Weekdays: "
            f"{sum(by_day[d] for d in WORKDAYS):,}, weekend: {sum(by_day[d] for d in WEEKEND):,}. ")
    busiest = busiest_week(totals)
    if busiest is not None:
        text += (f"Busiest week: {totals[busiest]:,}, from "
                 f"{short_date(weeks[busiest]['start'])} {weeks[busiest]['start'].year}. ")
    text += f"Week of {short_date(weeks[-1]['start'])} so far: {totals[-1]:,}. "
    text += "By weekday: " + ", ".join(f"{d} {c:,}" for d, c in zip(DAYS, by_day)) + "."
    return text


def make_sheet(weeks, theme, layout):
    narrow = layout == "narrow"
    sheet = Sheet(NAME, theme, layout, LAYOUTS[layout]["height"],
                  "A year of contributions, surveyed", describe(weeks))
    survey = Survey(weeks, layout)
    by_day = [sum(w["days"][d] for w in weeks) for d in range(7)]
    draw_header(sheet, sum(by_day), narrow)
    draw_scale(sheet, survey)
    draw_strata(sheet, survey)
    draw_ground(sheet, survey)
    draw_surveyor(sheet, survey)
    draw_latest(sheet, survey)
    draw_busiest(sheet, survey)
    (draw_core_lying if narrow else draw_core_upright)(sheet, by_day)
    return sheet


# ---------------------------------------------------------------- entry

def main(draw_all=build):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sample", metavar="DIR", help="draw synthetic data into DIR")
    parser.add_argument("--shape", default="dense",
                        choices=("dense", "spiky", "sparse", "zero"))
    args = parser.parse_args()
    target = pathlib.Path(args.sample).resolve() if args.sample else None
    if target and (target == OUT or OUT in target.parents):
        parser.error("--sample must not write into assets/")
    try:
        weeks = sample_weeks(args.shape) if target else fetch_weeks()
        # Every variant is drawn before any is written, so a failure changes nothing.
        sheets = {(t, size): make_sheet(weeks, t, size) for t in THEMES for size in WIDTHS}
    except Exception as error:  # one clear line in the workflow log
        sys.exit(f"terrain: {error}")
    if not target:
        draw_all(lambda theme, layout: sheets[theme, layout])
        return
    target.mkdir(parents=True, exist_ok=True)
    for (theme, layout), sheet in sheets.items():
        suffix = "" if layout == "wide" else "-narrow"
        (target / f"{NAME}{suffix}-{theme}.svg").write_text(sheet.render(), encoding="utf-8")


if __name__ == "__main__":
    main()
