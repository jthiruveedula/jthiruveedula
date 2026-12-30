"""The contribution terrain: a year of GitHub activity drawn as a mountain range.

The ridge is the weekly total on a linear scale. It holds two strata: Monday to Friday
is the rock below, tinted by height like a relief map, and the weekend is the snow on
top, so each one's thickness is what those days added that week. The core sample splits
the same year into all seven days. Scenery stays out of the plot, where it could be
read as data.

    GITHUB_TOKEN=... python3 studio/terrain.py
    python3 studio/terrain.py --sample /some/dir --shape zero

A real run also rewrites the alt text of the drawing's <img> in README.md, because
screen readers cannot reach an SVG's own description through it.

The same data always redraws the same bytes, so the daily workflow only commits when
the rolling year of data has changed.
"""
import argparse
import datetime as dt
import html
import itertools
import json
import math
import os
import pathlib
import random
import re
import sys
import tempfile
import urllib.request

from kit import MARGIN, OUT, ROOT, THEMES, WIDTHS, Sheet, build, measure

NAME = "terrain"
README = ROOT / "README.md"
ALT_IMAGE = f"assets/{NAME}-light.svg"  # the README <img> whose alt text carries the figures
LOGIN = os.environ.get("PROFILE_LOGIN") or "jthiruveedula"
API = "https://api.github.com/graphql"
QUERY = """query($login:String!){user(login:$login){contributionsCollection{
contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}"""

# Sunday first, matching GitHub's week; index equals the API's `weekday`.
DAYS = ("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat")
WEEKEND = (0, 6)  # Sunday and Saturday, as indexes into DAYS
WORKDAYS = (1, 2, 3, 4, 5)
SCALE_STEPS = (5, 10, 25, 50, 100, 200, 250, 500, 1000, 2500, 5000)
SLOPE = .85  # ridge gradient at a surveyed week: 1 is a straight line, 0 a flat top
MIN_PEAK = 10  # keeps the scale meaningful for a quiet or empty year
BAND_STEPS = (2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000)
PROMINENCE = .12  # a summit needs this much drop, as a share of the peak, to cast a shade
# Rock colours from the foot upward, one per contour band.
RELIEF = {"light": ("strata3", "strata2", "strata1", "plum", "blue", "leaf", "hill"),
          "dark": ("plum", "blue", "teal", "mid", "mid", "mid", "mid")}

# The one lead motion: a light walks the ridge to the current week, which answers with a ring.
CYCLE = 7  # seconds
ARRIVE = 72  # percent of the cycle spent walking
SAMPLES = 6  # points taken along each week of ridge
TRAIL = 140  # lit tail behind the light, in thousandths of the ridge
LIGHT = {"wide": dict(core=11, halo=19, trail=7), "narrow": dict(core=9, halo=17, trail=6)}

# top and datum bound the plot. Below datum come the meadow, then the lake, then the near bank.
LAYOUTS = {
    "wide": dict(height=560, left=62, right=926, top=172, datum=450, small=17, total=40,
                 lake=506, bank=540, sun=(792, 56, 26)),
    "narrow": dict(height=726, left=50, right=586, top=214, datum=446, small=19, total=38,
                   lake=506, bank=560, sun=(540, 82, 24)),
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


# ---------------------------------------------------------------- scenery

def ink(sheet):
    """The text and line colour that reads against this theme's sky."""
    return "cream" if sheet.theme == "dark" else "night"


def rect(sheet, x, y, w, h, color, extra=""):
    sheet.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
              f'fill="{sheet.c[color]}"{extra}/>')


def shape(sheet, d, color, extra=""):
    sheet.add(f'<path d="{d}" fill="{sheet.c[color]}"{extra}/>')


def circle(sheet, x, y, r, color, extra=""):
    sheet.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{sheet.c[color]}"{extra}/>')


def line(sheet, x1, y1, x2, y2, color, width=1, extra=""):
    sheet.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
              f'stroke="{sheet.c[color]}" stroke-width="{width}"{extra}/>')


def draw_sky(sheet):
    fill = sheet.gradient("sky", ((0, "sky_top", 1), (.55, "sky_mid", 1), (1, "sky_low", 1)),
                          gradientUnits="userSpaceOnUse", y2=LAYOUTS[sheet.layout]["datum"])
    sheet.add(f'<rect width="{sheet.w}" height="{sheet.h}" fill="{fill}"/>')


def cloud(sheet, x, y, scale):
    sheet.add(f'<g transform="translate({x} {y}) scale({scale})"><path class="cloud" '
              f'd="M0 0h96a11 11 0 0 0-14-13 18 18 0 0 0-32-8 15 15 0 0 0-27 7A13 13 0 0 0 0 0z" '
              f'fill="{sheet.c["cloud"]}" fill-opacity=".85"/></g>')


def draw_heavens(sheet):
    """Sun or moon, with stars or drifting cloud, all above the highest possible ridge."""
    x, y, r = LAYOUTS[sheet.layout]["sun"]
    wide = sheet.layout == "wide"
    sheet.style("@keyframes drift{to{transform:translateX(70px)}}"
                ".cloud{animation:drift 8s ease-in-out infinite alternate}")
    glow = sheet.gradient("glow", ((0, "sun", .55), (1, "sun", 0)), kind="radial")
    sheet.add(f'<circle cx="{x}" cy="{y}" r="{r * 2.3:.0f}" fill="{glow}"/>')
    if sheet.theme == "dark":
        circle(sheet, x, y, r, "sun")
        for dx, dy, size in ((-8, -6, 5), (7, 9, 3.5), (9, -10, 2.5)):
            circle(sheet, x + dx, y + dy, size, "marigold", ' fill-opacity=".35"')
        stars = (((690, 66), (862, 34), (1010, 40), (1130, 28), (560, 76), (955, 16)) if wide else
                 ((582, 30), (505, 20)))
        for sx, sy in stars:
            circle(sheet, sx, sy, 1.6, "cream")
    else:
        circle(sheet, x, y, r, "sun")
    if wide:
        cloud(sheet, 806, 76, 1)
        cloud(sheet, 1050, 52, 1.15)
    else:
        cloud(sheet, 522, 108, .65)


def pine(sheet, x, base, height):
    """A two-tone fir: lit on the left, shaded on the right."""
    half = height * .3
    for level, spread_ in ((0, 1), (.3, .78), (.57, .56)):
        foot, tip = base - 4 - height * level, base - 4 - height * min(level + .5, 1)
        width = half * spread_
        shape(sheet, f"M{x - width:.1f} {foot:.1f}L{x:.1f} {tip:.1f}V{foot:.1f}Z", "leaf")
        shape(sheet, f"M{x:.1f} {tip:.1f}L{x + width:.1f} {foot:.1f}H{x:.1f}Z", "ground")
    rect(sheet, x - 1.5, base - 5, 3, 6, "strata2")


def camp(sheet, x, base):
    """A tent and a fire; after dark both give light."""
    if sheet.theme == "dark":
        glow = sheet.gradient("fireglow", ((0, "marigold", .6), (1, "marigold", 0)), kind="radial")
        sheet.add(f'<ellipse cx="{x + 30}" cy="{base - 6}" rx="52" ry="24" fill="{glow}"/>')
    shape(sheet, f"M{x - 25} {base}L{x} {base - 30}L{x + 5} {base}Z", "coral")
    shape(sheet, f"M{x} {base - 30}L{x + 24} {base - 3}L{x + 5} {base}Z", "strata1")
    shape(sheet, f"M{x - 13} {base}L{x - 4} {base - 17}L{x - 1} {base}Z",
          "window" if sheet.theme == "dark" else "night")
    fire = x + 38
    shape(sheet, f"M{fire - 6} {base - 2}q0-9 6-16q1 7 6 9q1 7-6 7z", "marigold")
    line(sheet, fire - 9, base, fire + 9, base - 3, "strata2", 3)
    line(sheet, fire - 9, base - 3, fire + 9, base, "strata2", 3)


def draw_water(sheet):
    """The lake under the meadow, carrying the light of the sun or moon."""
    spec = LAYOUTS[sheet.layout]
    top, bank = spec["lake"], spec["bank"]
    water = "strata4" if sheet.theme == "dark" else "blue"
    shape(sheet, f"M0 {top + 4}Q{sheet.w * .25:.0f} {top - 5} {sheet.w * .5:.0f} {top + 2}"
                 f"T{sheet.w} {top}V{bank + 8}H0Z", water)
    x = spec["sun"][0] - (170 if sheet.layout == "narrow" else 40)
    halves = (34, 25, 29) if sheet.layout == "wide" else (34, 25, 29, 17, 21)
    for i, half in enumerate(halves):
        y = top + 11 + i * (bank - top - 16) / len(halves)
        line(sheet, x - half, y, x + half, y, "sun", 2.5, ' stroke-linecap="round"')

def draw_shore(sheet):
    """Meadow under the plot, then the lake and the near bank with the camp on it."""
    spec = LAYOUTS[sheet.layout]
    datum, bank, wide = spec["datum"], spec["bank"], sheet.layout == "wide"
    rect(sheet, 0, datum, sheet.w, spec["lake"] - datum + 8, "ground")
    edge = spec["lake"]
    shape(sheet, f"M0 {edge - 8}Q{sheet.w * .18:.0f} {edge - 2} {sheet.w * .36:.0f} {edge - 7}"
                 f"T{sheet.w * .72:.0f} {edge - 4}T{sheet.w} {edge - 9}V{edge + 8}H0Z", "leaf")
    draw_water(sheet)
    shape(sheet, f"M0 {bank - 6}Q{sheet.w * .2:.0f} {bank - 16} {sheet.w * .4:.0f} {bank - 3}"
                 f"T{sheet.w * .75:.0f} {bank - 2}T{sheet.w} {bank - 11}V{sheet.h}H0Z", "leaf")
    for i, color in enumerate(("strata2", "strata3", "strata4")):
        y = bank + 14 + i * 4 if wide else bank + 17 + i * 4
        shape(sheet, f"M0 {y}q{sheet.w / 4:.0f} -6 {sheet.w / 2:.0f} 0t{sheet.w / 2:.0f} 0"
                     f"V{sheet.h}H0Z", color)
    if wide:
        trees = ((24, 46), (46, 32), (392, 30), (410, 42), (1138, 34),
                 (1164, 56))
        camp(sheet, 1030, bank + 10)
    else:
        trees = ((22, 36), (42, 26), (556, 30), (578, 42), (322, 24))
        camp(sheet, 446, bank + 9)
    for x, height in trees:
        pine(sheet, x, bank + 10, height)

# ---------------------------------------------------------------- the range

def draw_header(sheet, total):
    spec = LAYOUTS[sheet.layout]
    text_color = ink(sheet)
    noun = "contribution" if total == 1 else "contributions"
    width = sheet.text(20, 46, f"{total:,} {noun}", spec["total"], "display", text_color, on="sky_top")
    if sheet.layout == "narrow":
        sheet.text(20, 74, "on GitHub in the last year", 21, color=text_color, on="sky_top")
        x, baseline = 20, 102
        x += sheet.text(x, baseline, "Weekly totals:", 19, color=text_color, on="sky_top") + 14
    else:
        sheet.text(34 + width, 46, "on GitHub in the last year", 21, color=text_color, on="sky_top")
        x, baseline = 20, 78
        x += sheet.text(x, baseline, "Weekly totals on a linear scale:", 17, color=text_color,
                        on="sky_top") + 16
    for i, color in enumerate(RELIEF[sheet.theme][1:4]):
        rect(sheet, x, baseline - 1 - 5 * (i + 1), 22, 5, color)
    x += 30 + sheet.text(x + 30, baseline, "Rock: weekdays", spec["small"], "bold", text_color,
                         on="sky_top") + 22
    rect(sheet, x, baseline - 16, 22, 15, "cream",
         f' stroke="{sheet.c["night"]}" stroke-width="1"')
    sheet.text(x + 30, baseline, "Snow: weekend", spec["small"], "bold", text_color, on="sky_top")
    sheet.text(20, baseline + 25,
               "Rock colour shows height only", spec["small"],
                   color=text_color, on="sky_top")


def draw_scale(sheet, survey):
    spec = survey.spec
    color = ink(sheet)
    behind = "sky_mid" if sheet.theme == "dark" else "sky_low"
    for value in list(survey.gridlines) + [0]:
        y = survey.y(value)
        if value:
            line(sheet, spec["left"], y, spec["right"], y, color, 1,
                 ' stroke-dasharray="2 6" stroke-opacity=".45"')
        sheet.text(spec["left"] - 8, y + (6 if value else -3), f"{value:,}", spec["small"],
                   color=color, anchor="end", on=behind)


def area(roof, floor):
    return f"M{pair(roof[0][0])}{trace(roof)}L{pair(floor[-1][3])}{trace(backwards(floor))}Z"


def contour(peak):
    """The height of one colour band: a round number, at most seven to the summit."""
    return next((step for step in BAND_STEPS if peak / step <= 7), BAND_STEPS[-1])


def lee_sides(survey):
    """One shaded face for each summit, on the side away from the light."""
    totals, datum = survey.totals, survey.spec["datum"]
    faces = []
    for i, total in enumerate(totals[:-1]):
        if not total or (i and totals[i - 1] > total) or totals[i + 1] >= total:
            continue
        end = i + 1
        while end + 1 < len(totals) and totals[end + 1] <= totals[end]:
            end += 1
        if total - totals[end] < survey.peak * PROMINENCE:
            continue
        x, y, run = survey.x(i), survey.y(total), survey.x(end) - survey.x(i)
        slope = "".join(f"L{survey.x(k):.1f} {survey.y(totals[k]) - 3:.1f}" for k in range(i + 1, end + 1))
        high = datum - y
        # A spur that tapers from the slope, bent once like a rock face.
        faces.append(f"M{x:.1f} {y - 3:.1f}{slope}L{x + run * .45:.1f} {y + high * .62:.1f}"
                     f"L{x + run * .05:.1f} {y + high * .86:.1f}L{x + run * .24:.1f} {y + high * .48:.1f}Z")
    return "".join(faces)


def draw_range(sheet, survey):
    """Weekday rock banded by height, weekend snow on it, then light and surveyed points."""
    spec = survey.spec
    floor = survey.profile([0] * len(survey.weeks))
    work = survey.profile([sum(w["days"][d] for d in WORKDAYS) for w in survey.weeks])
    crest = survey.profile(survey.totals)
    sheet.defs.append(f'<clipPath id="rock"><path d="{area(work, floor)}"/></clipPath>'
                      f'<clipPath id="snow"><path d="{area(crest, work)}"/></clipPath>')
    if not max(survey.totals):
        return
    shape(sheet, area(crest, work), "cream")
    band = contour(survey.peak)
    colors = RELIEF[sheet.theme]
    sheet.add('<g clip-path="url(#rock)">')
    for k in range(int(survey.peak / band) + 1):
        y = survey.y((k + 1) * band)
        rect(sheet, spec["left"], y, spec["right"] - spec["left"], survey.y(k * band) - y + .5,
             colors[min(k, len(colors) - 1)])
    sheet.add('</g>')
    faces = lee_sides(survey)
    for clip, color, strength in (("rock", "night", .26), ("snow", "blue", .3)):
        if faces:
            sheet.add(f'<g clip-path="url(#{clip})"><path d="{faces}" fill="{sheet.c[color]}" '
                      f'fill-opacity="{strength}"/></g>')
    sheet.add(f'<path d="M{pair(crest[0][0])}{trace(crest)}" fill="none" '
              f'stroke="{sheet.c["mid" if sheet.theme == "dark" else "night"]}" '
              f'stroke-width="1.8" stroke-linejoin="round"/>')
    for i, total in enumerate(survey.totals):
        if total:
            circle(sheet, survey.x(i), survey.y(total), 1.9, "cream" if sheet.theme == "dark" else "night")


def draw_months(sheet, survey):
    """The shoreline the range stands on, and the months under it."""
    spec = survey.spec
    datum = spec["datum"]
    line(sheet, spec["left"] - 4, datum, spec["right"] + 4, datum, "cream", 2.5)
    named_year = False
    last_end = year_end = 0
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
        line(sheet, x, datum, x, datum + 8, "cream", 1.5)
        sheet.text(x, datum + 27, f"{first:%b}", spec["small"], color="cream", anchor="middle",
                   on="ground")
        room = measure(str(first.year), spec["small"]) / 2
        if ((first.month == 1 or not named_year) and x - room >= year_end + 6
                and x + room <= sheet.w - 8):
            sheet.text(x, datum + 48, str(first.year), spec["small"], color="cream",
                       anchor="middle", on="ground")
            named_year = True
            year_end = x + room
        last_end = x + half


def clamp_centre(sheet, x, width):
    return min(max(x, 8 + width / 2), sheet.w - 8 - width / 2)


def tag(sheet, centre, baseline, label, fill, color, edge=None):
    """A label on its own solid plate, so whatever is behind it cannot spoil it."""
    size = LAYOUTS[sheet.layout]["small"]
    width = measure(label, size, "bold")
    rect(sheet, centre - width / 2 - 9, baseline - 19, width + 18, 27, fill,
         ' rx="6"' + (f' stroke="{sheet.c[edge]}" stroke-width="1.5"' if edge else ""))
    sheet.text(centre, baseline, label, size, "bold", color, anchor="middle", on=fill)


def walk(ridge):
    """Points along the ridge from the first week to the current one, with their share of the way."""
    points = [ridge[1][0]]
    for a, b, c, d in ridge[1:-1]:
        for k in range(1, SAMPLES + 1):
            t = k / SAMPLES
            u = 1 - t
            points.append(tuple(u ** 3 * a[n] + 3 * u * u * t * b[n] + 3 * u * t * t * c[n]
                                + t ** 3 * d[n] for n in (0, 1)))
    gone = list(itertools.accumulate(
        (math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(points, points[1:])), initial=0))
    return [(p, g / (gone[-1] or 1)) for p, g in zip(points, gone)]


def draw_walk(sheet, survey):
    """The lead motion. The still frame is the light parked on the current week.

    It is drawn before the labels, so it passes behind them, and clipped so that it
    never crosses the figures beside and below the plot.
    """
    spec, size = survey.spec, LIGHT[sheet.layout]
    ridge = survey.profile(survey.totals)
    steps = walk(ridge)
    end_x, end_y = steps[-1][0]
    frames = "".join(f"{ARRIVE * share:.2f}%{{transform:translate({x:.1f}px,{y:.1f}px)}}"
                     for (x, y), share in steps)
    live, night = sheet.c["live"], sheet.c["night"]
    timing = f"{CYCLE}s linear infinite"
    sheet.style(
        f"@keyframes walk{{{frames}100%{{transform:translate({end_x:.1f}px,{end_y:.1f}px)}}}}"
        f".walker{{transform:translate({end_x:.1f}px,{end_y:.1f}px);animation:walk {timing}}}"
        f"@keyframes lamp{{0%{{opacity:0}}3%,93%{{opacity:1}}99%,100%{{opacity:0}}}}"
        f".lamp{{animation:lamp {timing}}}"
        f"@keyframes trail{{0%{{stroke-dashoffset:{TRAIL}}}{ARRIVE}%,100%{{stroke-dashoffset:{TRAIL - 1000}}}}}"
        f"@keyframes wake{{0%,{ARRIVE}%{{opacity:1}}{ARRIVE + 10}%,100%{{opacity:0}}}}"
        f".trail{{opacity:0;animation:trail {timing},wake {timing}}}"
        f"@keyframes ring{{0%,{ARRIVE - 1}%{{transform:scale(1);opacity:0}}"
        f"{ARRIVE}%{{transform:scale(1);opacity:1}}96%,100%{{transform:scale(3.4);opacity:0}}}}"
        f".ring{{opacity:0;animation:ring {CYCLE}s ease-out infinite}}")
    sheet.defs.append(f'<clipPath id="walk"><rect x="{spec["left"] - 6:.1f}" y="0" '
                      f'width="{sheet.w}" height="{spec["datum"] + 10}"/></clipPath>')
    sheet.add('<g clip-path="url(#walk)">',
              f'<path class="trail" d="M{pair(ridge[1][0])}{trace(ridge[1:-1])}" pathLength="1000" '
              f'fill="none" stroke="{live}" stroke-width="{size["trail"]}" stroke-linecap="round" '
              f'stroke-dasharray="{TRAIL} 2000"/>',
              f'<g transform="translate({end_x:.1f} {end_y:.1f})"><circle class="ring" r="12" '
              f'fill="{live}" fill-opacity=".3" stroke="{live}" stroke-width="3.5"/></g>',
              f'<g class="walker"><g class="lamp"><circle r="{size["halo"]}" fill="{live}" '
              f'fill-opacity=".35"/><circle r="{size["core"]}" fill="{live}" stroke="{night}" '
              f'stroke-width="2"/></g></g></g>')


def draw_busiest(sheet, survey):
    """Label the peak, unless it is the latest week: the yellow label covers that.

    Nothing is higher than the busiest week, so a plate just above it hides no data.
    """
    totals, spec, busiest = survey.totals, survey.spec, survey.busiest
    if busiest is None:
        tag(sheet, (spec["left"] + spec["right"]) / 2, spec["datum"] - 30,
            "Level ground: nothing recorded yet", "cream", "night")
        return
    if busiest == len(totals) - 1:
        return
    x, y = survey.x(busiest), survey.y(totals[busiest])
    label = f"Busiest: {totals[busiest]:,}, week of {short_date(survey.weeks[busiest]['start'])}"
    width = measure(label, spec["small"], "bold") + 18
    edge = survey.x(len(totals) - 1) - 8
    centre = min(clamp_centre(sheet, x, width), edge - width / 2)
    line(sheet, x, y - 3, x, y - 19, "night", 2)
    tag(sheet, centre, y - 26, label, "cream", "night")


def draw_latest(sheet, survey):
    """The only still yellow on the sheet: a marked staff standing on the most recent week."""
    spec = survey.spec
    last = len(survey.totals) - 1
    total = survey.totals[last]
    x, ground = survey.x(last), survey.y(total)
    head = spec["top"] - 60
    label = f"Week of {short_date(survey.weeks[last]['start'])} so far: {total:,}"
    if survey.busiest == last:
        label = f"Busiest week, still open: {total:,}"
    line(sheet, x, ground, x, head, "night", 5.5, ' stroke-linecap="round"')
    line(sheet, x, ground, x, head, "live", 2.5, ' stroke-dasharray="9 3"')
    circle(sheet, x, ground, 5.5, "live", f' stroke="{sheet.c["night"]}" stroke-width="2"')
    width = measure(label, spec["small"], "bold")
    line(sheet, x - 8, head, x, head, "night", 5)
    line(sheet, x - 8, head, x, head, "live", 2.5)
    tag(sheet, x - 17 - width / 2, head + 6, label, "night", "live", edge="live")
    circle(sheet, x, head, 4.5, "live", f' stroke="{sheet.c["night"]}" stroke-width="2"')


# ---------------------------------------------------------------- core sample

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


def day_color(day):
    """Weekend days are snow, as in the range; weekdays share one rock colour."""
    return "cream" if day in WEEKEND else "teal"


def core_segment(sheet, day, x, y, w, h):
    rect(sheet, x, y, w, h, day_color(day), f' stroke="{sheet.c["night"]}" stroke-width="1.5"')


def draw_core_upright(sheet, by_day):
    """Wide layout: a borehole standing beside the range."""
    spec = LAYOUTS["wide"]
    x, width, top, datum = 968, 46, spec["top"], spec["datum"]
    color = ink(sheet)
    behind = "sky_mid" if sheet.theme == "dark" else "sky_low"
    sheet.text(x, top - 24, "The year by weekday", 17, "bold", color, on=behind)
    total = sum(by_day)
    centres, y = [], top
    for day, count in enumerate(by_day):
        height = (datum - top) * count / total if total else (datum - top) / 7
        if total:
            core_segment(sheet, day, x, y, width, height)
        centres.append(y + height / 2)
        y += height
    rect(sheet, x + width * .66, top, width * .34, datum - top, "night", ' fill-opacity=".22"')
    sheet.add(f'<rect x="{x}" y="{top}" width="{width}" height="{datum - top}" fill="none" '
              f'stroke="{sheet.c["night"]}" stroke-width="1.5"/>')
    sheet.add(f'<ellipse cx="{x + width / 2}" cy="{top}" rx="{width / 2}" ry="6" '
              f'fill="{sheet.c["shade"]}" stroke="{sheet.c["night"]}" stroke-width="1.5"/>',
              f'<path d="M{x} {datum}a{width / 2} 6 0 0 0 {width} 0z" fill="{sheet.c["strata2"]}"/>')
    for day, at in enumerate(spread(centres, 27, top + 6, datum - 8)):
        sheet.add(f'<polyline points="{x + width},{centres[day]:.1f} {x + width + 9},{centres[day]:.1f} '
                  f'{x + width + 18},{at:.1f} {x + width + 25},{at:.1f}" fill="none" '
                  f'stroke="{sheet.c[color]}" stroke-width="1"/>')
        sheet.text(x + width + 31, at + 6, DAYS[day], 17, color=color, on=behind)
        sheet.text(sheet.w - 24, at + 6, f"{by_day[day]:,}", 17, "bold", color, anchor="end",
                   on=behind)


def draw_core_lying(sheet, by_day):
    """Narrow layout: the same core laid flat in the ground under the lake."""
    left, right, top, height = 16, 584, sheet.h - 98, 24
    rect(sheet, 0, top - 40, sheet.w, sheet.h - top + 40, "strata5")
    sheet.text(left, top - 13, "Core sample: the whole year by weekday", 19, "bold", "cream",
               on="strata5")
    total = sum(by_day)
    widths = [(right - left) * (c / total if total else 1 / 7) for c in by_day]
    centres, x = [], left
    for day, width in enumerate(widths):
        if total:
            core_segment(sheet, day, x, top, width, height)
        centres.append(x + width / 2)
        x += width
    sheet.add(f'<rect x="{left}" y="{top}" width="{right - left}" height="{height}" fill="none" '
              f'stroke="{sheet.c["cream"]}" stroke-width="1.5"/>')
    for day, at in enumerate(spread(centres, 76, 40, 560)):
        line(sheet, centres[day], top + height, at, top + height + 8, "cream")
        sheet.text(at, top + height + 28, DAYS[day], 19, color="cream", anchor="middle", on="strata5")
        sheet.text(at, top + height + 51, f"{by_day[day]:,}", 19, "bold", "cream", anchor="middle",
                   on="strata5")


def describe(weeks):
    totals = [sum(w["days"]) for w in weeks]
    by_day = [sum(w["days"][d] for w in weeks) for d in range(7)]
    text = (f"{sum(totals):,} contributions on GitHub in the last year, drawn as a mountain range "
            f"of weekly totals on a linear scale: weekdays are the rock, the weekend is the snow "
            f"on top. Weekdays: {sum(by_day[d] for d in WORKDAYS):,}, "
            f"weekend: {sum(by_day[d] for d in WEEKEND):,}. ")
    busiest = busiest_week(totals)
    if busiest is not None:
        text += (f"Busiest week: {totals[busiest]:,}, from "
                 f"{short_date(weeks[busiest]['start'])} {weeks[busiest]['start'].year}. ")
    text += f"Week of {short_date(weeks[-1]['start'])} so far: {totals[-1]:,}. "
    text += "By weekday: " + ", ".join(f"{d} {c:,}" for d, c in zip(DAYS, by_day)) + "."
    return text


def alt_text(weeks):
    """The figures in words, for readers who get the drawing only as an <img>."""
    totals = [sum(w["days"]) for w in weeks]
    total = sum(totals)
    weekend = sum(w["days"][d] for w in weeks for d in WEEKEND)
    noun = "contribution" if total == 1 else "contributions"
    busiest = busiest_week(totals)
    peak = "no busiest week yet" if busiest is None else (
        f"the busiest week, from {short_date(weeks[busiest]['start'])} "
        f"{weeks[busiest]['start'].year}, had {totals[busiest]:,}")
    return (f"My last year on GitHub as a mountain range: {total:,} {noun}, "
            f"{total - weekend:,} on weekdays and {weekend:,} at the weekend. "
            f"So far the week of {short_date(weeks[-1]['start'])} has {totals[-1]:,}; {peak}.")


def with_alt(page, alt):
    """Return the README text with the terrain image's alt replaced, and nothing else."""
    tags = [m for m in re.finditer(r"<img\b[^>]*>", page) if f'src="{ALT_IMAGE}"' in m.group()]
    if len(tags) != 1:
        raise RuntimeError(f"README.md has {len(tags)} <img> tags for {ALT_IMAGE}, expected 1")
    tag_text, found = re.subn(r'(\salt=")[^"]*(")',
                              lambda m: m.group(1) + html.escape(alt) + m.group(2), tags[0].group())
    if found != 1:
        raise RuntimeError(f"the {ALT_IMAGE} <img> has {found} alt attributes, expected 1")
    return page[:tags[0].start()] + tag_text + page[tags[0].end():]


def replace_file(path, data):
    """Swap in new contents in one step, keeping the file's permissions."""
    handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(data)
        os.chmod(temporary, path.stat().st_mode)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def make_sheet(weeks, theme, layout):
    sheet = Sheet(NAME, theme, layout, LAYOUTS[layout]["height"],
                  "A year of contributions, surveyed", describe(weeks))
    survey = Survey(weeks, layout)
    by_day = [sum(w["days"][d] for w in weeks) for d in range(7)]
    sheet.defs.append(f'<clipPath id="page"><rect width="{sheet.w}" height="{sheet.h}" rx="14"/></clipPath>')
    sheet.add('<g clip-path="url(#page)">')
    draw_sky(sheet)
    draw_heavens(sheet)
    draw_shore(sheet)
    draw_header(sheet, sum(by_day))
    draw_scale(sheet, survey)
    draw_range(sheet, survey)
    draw_months(sheet, survey)
    draw_latest(sheet, survey)
    draw_walk(sheet, survey)
    draw_busiest(sheet, survey)
    (draw_core_lying if layout == "narrow" else draw_core_upright)(sheet, by_day)
    sheet.add('</g>')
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
        if not target:
            page = README.read_bytes().decode("utf-8")
            new_page = with_alt(page, alt_text(weeks))
    except Exception as error:  # one clear line in the workflow log
        sys.exit(f"terrain: {error}")
    if not target:
        draw_all(lambda theme, layout: sheets[theme, layout])
        if new_page != page:
            replace_file(README, new_page.encode("utf-8"))
        return
    target.mkdir(parents=True, exist_ok=True)
    for (theme, layout), sheet in sheets.items():
        suffix = "" if layout == "wide" else "-narrow"
        (target / f"{NAME}{suffix}-{theme}.svg").write_text(sheet.render(), encoding="utf-8")


if __name__ == "__main__":
    main()
