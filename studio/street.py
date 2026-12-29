"""The career as one city panorama: five employers, one quiet family of buildings.

Each building is drawn in its own coordinates (x to the right, y negative going up,
ground at y = 0) so the wide street and the narrow climb share the same drawings.
Time of day drifts along the street, from the earliest light at 2015 to the latest
at the spire.
One yellow pulse runs the data main from 2015 to today, lighting each building as it
passes; the hospital crane works alongside.
"""
import random

from kit import Sheet, build

DEPTH = 22  # the data main runs this far below every ground line
CORNER = 14
NIGHT_TINT = .18  # how far walls fall back after dark, so lit windows carry the picture
START, ARRIVE, LEAVE = 3, 80, 94  # per cent of a cycle: pulse sets off, reaches the top, fades
# Middle and height of each building in its own coordinates, for the light that blooms behind it.
MIDDLE = {"warehouses": 108, "towers": 105, "hospital": 105, "bridge": 115, "spire": 100}
HEIGHTS = {"warehouses": 110, "towers": 200, "hospital": 190, "bridge": 170, "spire": 300}

ERAS = (
    ("warehouses", "2015–19", ("Data & ETL Engineer",), "DSO MCS Group, InnoMinds"),
    ("towers", "2019–22", ("Senior Data Engineer",), "Charles Schwab"),
    ("hospital", "2022–24", ("Lead Data Engineer",), "HCA Healthcare"),
    ("bridge", "2024–25", ("Forward Deployed", "Data Architect"), "Definity · NRG Energy"),
    ("spire", "2025–now", ("Forward Deployed", "AI Architect"), "UnitedHealth Group\nJohn Wiley & Sons"),
)
KEY = {"warehouses": "coral", "towers": "teal", "hospital": "teal", "bridge": "marigold", "spire": "coral"}


class Pen:
    """Flat colour shapes first, fine line on top."""

    def __init__(self, c, dark, seed=0, stop=""):
        self.c, self.dark, self.stop, self.out = c, dark, stop, []
        self.rng = random.Random(seed)

    def tone(self, light, dark):
        """The same part of a building in its day and its night neutral."""
        return dark if self.dark else light

    def flat(self, d, color, op=1):
        alpha = f' fill-opacity="{op:g}"' if op < 1 else ""
        self.out.append(f'<path d="{d}" fill="{self.c[color]}"{alpha}/>')

    def line(self, d, color="night", w=1, op=1):
        alpha = f' stroke-opacity="{op:g}"' if op < 1 else ""
        self.out.append(f'<path d="{d}" fill="none" stroke="{self.c[color]}" stroke-width="{w:g}" '
                        f'stroke-linecap="round" stroke-linejoin="round"{alpha}/>')

    def solid(self, d, color, w=1.4, tint=True):
        """A coloured shape with its outline, dimmed at night."""
        self.flat(d, color)
        if tint and self.dark:
            self.flat(d, "night", NIGHT_TINT)
        if w:
            self.line(d, "night", w, .7)

    def rect(self, x, y, width, height, color, op=1):
        self.flat(box(x, y, width, height), color, op)

    def block(self, x, y, width, height, color, w=1.4):
        """A solid with a shaded right flank."""
        self.solid(box(x, y, width, height), color, 0)
        self.rect(x + width * .7, y, width * .3, height, "night", .18)
        self.line(box(x, y, width, height), "night", w, .7)

    def disc(self, x, y, r, color, op=1):
        alpha = f' fill-opacity="{op:g}"' if op < 1 else ""
        self.out.append(f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{self.c[color]}"{alpha}/>')

    def lights_up(self, draw):
        """Whatever draw() adds switches on when the pulse reaches this building."""
        self.out.append(f'<g class="on-{self.stop}">')
        draw()
        self.out.append("</g>")

    def windows(self, cells, lit=.55):
        """Dark glazing, then the rooms that switch on as the pulse passes."""
        rest = "".join(box(*cell) for cell in cells)
        self.flat(rest, *self.tone(("window", .55), ("night", .5)))
        on = "".join(box(*cell) for cell in cells if self.rng.random() < lit)
        if on:
            self.lights_up(lambda: self.flat(on, self.tone("live", "window")))


def box(x, y, width, height):
    return f"M{x:g} {y:g}h{width:g}v{height:g}h{-width:g}Z"


def grid(x, y, cols, rows, dx, dy, width, height):
    return [(x + i * dx, y + j * dy, width, height) for j in range(rows) for i in range(cols)]


# ---------- 2015: warehouses with a water tank ----------

def sawtooth_shed(p, width, wall, rise, teeth):
    span = width / teeth
    for i in range(teeth):
        left = span * i
        p.solid(f"M{left:g} {-wall}V{-wall - rise}L{left + span:g} {-wall}Z", p.tone("strata1", "blue"))
        p.windows([(left + 2.5, -wall - rise + 8, 7, rise - 11)], 1)
    p.block(0, -wall, width, wall, p.tone("shade", "wall"))


def dock_door(p, x):
    p.solid(box(x, -36, 26, 28), "coral", 1)


def water_tank(p, x):
    steel = p.tone("night", "hill")
    p.line(f"M{x + 6} -66L{x} 0M{x + 32} -66L{x + 38} 0M{x + 4} -46L{x + 36} -23M{x + 34} -46L{x + 2} -23",
           steel if not p.dark else "cream", 2.5, 1 if not p.dark else .4)
    p.block(x + 1, -94, 36, 29, p.tone("hill", "blue"))
    p.solid(f"M{x - 2} -94L{x + 19} -110L{x + 40} -94Z", "strata1")
    if p.dark:
        p.line(f"M{x - 2} -94L{x + 19} -110L{x + 40} -94M{x + 1} -94v29h36v-29", "cream", 1.5, .45)


def warehouses(p):
    water_tank(p, 180)
    sawtooth_shed(p, 130, 50, 28, 4)
    p.windows(grid(13, -46, 8, 1, 14, 0, 9, 6), .9)
    for x in (12, 52, 92):
        dock_door(p, x)
    p.solid(box(2, -8, 128, 8), "strata1")


# ---------- 2019: three blue glass towers, linked ----------

def curtain_tower(p, x, width, height, bays, color):
    p.block(x, -height, width, height, color)
    step, floors = width / bays, int((height - 32) // 16)
    p.windows(grid(x + 3, -height + 11, bays, floors, step, 16, step - 5, 9), .5)
    p.rect(x - 2, -height - 2, width + 4, 6, p.tone("wall", "hill"), p.tone(1, .9))


def sky_link(p, x, y, width):
    p.block(x, y, width, 12, "teal")


def towers(p):
    curtain_tower(p, 6, 54, 132, 4, "blue")
    curtain_tower(p, 72, 66, 180, 5, "plum")
    curtain_tower(p, 150, 54, 154, 4, "blue")
    sky_link(p, 60, -104, 12)
    sky_link(p, 138, -124, 12)
    p.block(83, -194, 44, 13, "plum")
    p.solid("M93 -194L105 -206L117 -194Z", "blue")
    p.line("M105 -206v-12", p.tone("night", "blue"), 2)


# ---------- 2022: the hospital, its new crown and a working crane ----------

def hospital_slab(p):
    p.block(34, -126, 122, 126, p.tone("wall", "blue"))
    for floor in range(5):
        y = -117 + floor * 19
        p.windows([(x, y, 10, 9) for x in range(41, 146, 15)], .6)
    p.block(84, -126, 24, 126, p.tone("shade", "wall"))
    p.solid("M92 -118h8v7h7v8h-7v7h-8v-7h-7v-8h7Z", "teal", 1, tint=False)
    p.rect(90, -22, 12, 22, "night", .7)
    p.rect(30, -131, 132, 6, p.tone("hill", "wall"))


def low_wing(p):
    """The lower wing, with the helicopter deck on its roof."""
    p.block(156, -58, 60, 58, p.tone("shade", "wall"))
    p.windows(grid(162, -48, 4, 2, 13, 17, 9, 9), .6)
    p.line("M166 -58v-9M206 -58v-9", p.tone("night", "blue"), 2)
    p.solid(box(152, -71, 68, 5), p.tone("hill", "blue"))


def new_crown(p):
    """Steel still going up, one bay already clad."""
    p.line("".join(f"M{x} -131V-164" for x in (40, 64, 88, 112, 136, 164)) + "M40 -164H164",
           p.tone("strata1", "blue"), 3)
    p.block(40, -158, 72, 27, p.tone("hill", "wall"))
    p.windows(grid(45, -152, 5, 1, 13, 0, 8, 13), .6)


def tower_crane(p):
    steel = p.tone("strata1", "blue")
    zig = "M8 0" + "".join(f"L{22 if i % 2 else 8} {-28 * i}" for i in range(1, 8))
    p.line("M8 0V-196M22 0V-196" + zig, steel, 2.4)
    p.line("M15 -214L118 -196M15 -214L-8 -196", steel, 1.2)
    p.line("M-10 -196H170M-10 -189H170V-196M8 -196L15 -214L22 -196", steel, 2.4)
    p.solid(box(-10, -189, 14, 12), "strata2")
    p.block(21, -189, 12, 11, p.tone("shade", "wall"))
    p.out.append('<g class="hoist">')
    p.line("M140 -189v8M128 -168L140 -181L152 -168", p.tone("night", "cream"), 1.4)
    p.block(122, -180, 36, 13, "teal")
    p.out.append("</g>")


def hospital(p):
    tower_crane(p)
    hospital_slab(p)
    low_wing(p)
    new_crown(p)


# ---------- 2024: the bridge ----------

def bridge(p):
    fan = "".join(f"M115 {-160 + i * 16}L{115 - r} -16M115 {-160 + i * 16}L{115 + r} -16"
                  for i, r in enumerate((110, 82, 54, 28)))
    p.line(fan, p.tone("strata1", "blue"), 1.6)
    p.lights_up(lambda: p.line(fan, p.tone("live", "window"), 2.2))
    p.solid("M104 -8L110 -170H120L126 -8Z", p.tone("shade", "blue"))
    p.flat("M115 -170H120L126 -8H115Z", "night", .2)
    p.solid("M108 -170h14l-3 -9h-8Z", "marigold", tint=False)
    if p.dark:
        p.line("M104 -18L110 -170H120L126 -18", "cream", 1.5, .45)
    p.solid(box(-2, -16, 234, 10), p.tone("strata2", "wall"))
    p.lights_up(lambda: [p.disc(x, -22, 3.2, p.tone("live", "window")) for x in range(8, 232, 24)])


def river(p):
    """The crossing: banks, water and a pier."""
    p.flat("M30 0H200Q190 44 158 48H72Q40 44 30 0Z", "strata2")
    water = "M33 9q10 -4 20 0t20 0t20 0t20 0t20 0t20 0t20 0t20 0l4 0Q188 44 158 48H72Q42 44 33 9Z"
    p.flat(water, "blue")
    if p.dark:
        p.flat(water, "night", .4)
    p.solid("M108 -6L105 36H127L122 -6Z", p.tone("shade", "wall"))


# ---------- 2025 to now: the spire ----------

SPIRE_X = 100
TIERS = ((54, 34, 128), (40, 128, 192), (28, 192, 234), (16, 234, 260))
TIP = 302


def diagrid(p, half, low, high):
    """One storey of crossed bracing on each face either side of the core."""
    rows = max(1, round((high - low) / 46))
    rise = (high - low) / rows
    d = ""
    for row in range(rows):
        a, b = -(low + row * rise), -(low + (row + 1) * rise)
        for near, far in ((SPIRE_X - half, SPIRE_X - 7), (SPIRE_X + 7, SPIRE_X + half)):
            d += f"M{near:g} {a:g}L{far:g} {b:g}M{far:g} {a:g}L{near:g} {b:g}"
    p.line(d, "pink", 1.2, .45)


def tier(p, half, low, high):
    x, height = SPIRE_X - half, high - low
    p.block(x, -high, half * 2, height, "plum")
    cols = int((half - 9) // 9)
    rows = int((height - 6) // 14)
    cells = grid(x + 4, -high + 8, cols, rows, 9, 14, 6, 8)
    cells += grid(SPIRE_X + 10, -high + 8, cols, rows, 9, 14, 6, 8)
    if cells:
        p.windows(cells, .75)
    diagrid(p, half, low, high)
    p.solid(box(x - 5, -high - 3, half * 2 + 10, 6), p.tone("shade", "blue"), 1, tint=False)


def buttresses(p):
    for side in (-1, 1):
        def at(dx, y):
            return f"{SPIRE_X + side * dx:g} {y}"
        p.solid(f"M{at(86, -34)}Q{at(58, -54)} {at(54, -122)}V-34Z", p.tone("hill", "wall"))


def spire(p):
    buttresses(p)
    for half, low, high in TIERS:
        tier(p, half, low, high)
    p.solid(box(SPIRE_X - 7, -260, 14, 260), "night", 1, tint=False)
    p.solid(f"M{SPIRE_X - 11} -263L{SPIRE_X} {-TIP}L{SPIRE_X + 11} -263Z", "coral", tint=False)
    p.block(8, -34, 184, 34, p.tone("strata2", "strata1"))
    p.windows(grid(18, -24, 10, 1, 17, 0, 11, 16), .9)
    p.solid(f"M{SPIRE_X - 16} 0V-18Q{SPIRE_X} -34 {SPIRE_X + 16} -18V0Z", "night", tint=False)


# ---------- street life ----------

def tree(p, x, size):
    p.line(f"M{x} 0v{-size}", "strata1", 2.5)
    p.disc(x, -size - 5, size * .62, "leaf")


BUILDINGS = {"warehouses": warehouses, "towers": towers, "hospital": hospital,
             "bridge": bridge, "spire": spire}
OPENINGS = {"bridge": (30, 200)}


def foundations(p, name):
    if name == "bridge":
        river(p)


def place(sheet, x, y, scale, draw, seed=0, squash=1, stop=""):
    pen = Pen(sheet.c, sheet.theme == "dark", seed, stop)
    draw(pen)
    sheet.add(f'<g transform="translate({x:g} {y:g}) scale({scale:g} {scale * squash:g})">', *pen.out, "</g>")


def loose(sheet, seed=0):
    """A pen working straight in sheet coordinates."""
    return Pen(sheet.c, sheet.theme == "dark", seed)


# ---------- sky ----------

def wash(sheet, name, stops, x, y, width, height, kind="linear", **attrs):
    fill = sheet.gradient(name, stops, kind, **attrs)
    sheet.add(f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" fill="{fill}"/>')


def glow(sheet, name, color, x, y, r, strength):
    wash(sheet, name, ((0, color, strength), (.45, color, strength * .45), (1, color, 0)),
         x - r, y - r, r * 2, r * 2, "radial")


def halo(sheet, name, x, ground, height, limit):
    """The light that blooms behind a building as the pulse arrives."""
    y = ground - height * .55
    r = min(limit, ground - y + 20)
    sheet.add(f'<g class="halo-{name}" opacity=".35">')
    glow(sheet, f"halo-{name}", "live", x, y, r, .85 if sheet.theme == "light" else .6)
    sheet.add("</g>")


def cloud(pen, x, y, s):
    d = (f"M{x} {y}q{2 * s} {-11 * s} {16 * s} {-9 * s}q{7 * s} {-13 * s} {23 * s} {-6 * s}"
         f"q{15 * s} {-3 * s} {17 * s} {8 * s}q{14 * s} 0 {16 * s} {7 * s}Z")
    pen.flat(d, "cloud", .5 if pen.dark else .92)


def clouds(sheet, spots):
    pen = loose(sheet)
    for x, y, s in spots:
        cloud(pen, x, y, s)
    sheet.add(*pen.out)


def stars(sheet, x1, y1, x2, y2, count, seed):
    rng, pen = random.Random(seed), loose(sheet)
    for _ in range(count):
        pen.disc(round(rng.uniform(x1, x2)), round(rng.uniform(y1, y2)),
                 rng.choice((.8, 1, 1.5)), "cream", rng.choice((.3, .5)))
    sheet.add(*pen.out)


def moon(sheet, x, y, r):
    pen = loose(sheet)
    pen.disc(x, y, r, "sun", .85)
    sheet.add(*pen.out)


def sun(sheet, x, y, r):
    pen = loose(sheet)
    pen.disc(x, y, r, "sun", .8)
    sheet.add(*pen.out)


def skyline(sheet, x1, x2, ground, seed, low=22, high=74):
    """Quiet city behind the street, lower than any landmark."""
    rng, pen = random.Random(seed), loose(sheet, seed)
    x = x1
    while x < x2:
        width, height = rng.randint(34, 70), rng.randint(low, high)
        pen.rect(x, ground - height, width, height, "far", .7)
        x += width + rng.randint(4, 26)
    sheet.add(*pen.out)


# ---------- ground ----------

def band(pen, x1, x2, y, height, color, wave=0):
    if not wave:
        pen.rect(x1, y, x2 - x1, height, color)
        return
    d, x, up = f"M{x1} {y}", x1, 1
    while x < x2:
        step = min(120, x2 - x)
        d += f"q{step / 2:g} {wave * up:g} {step:g} 0"
        x, up = x + step, -up
    pen.flat(f"{d}V{y + height}H{x1}Z", color)


def pavement(sheet, y, x1, x2):
    pen = loose(sheet)
    pen.rect(x1, y - 1, x2 - x1, 6, "ground")
    pen.line(f"M{x1} {y - 1}H{x2}", "cream", 1.4, .45)
    sheet.add(*pen.out)


# ---------- motion ----------

def lengths(points):
    """Distance travelled at each corner of the data main."""
    total = [0]
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        total.append(total[-1] + abs(x2 - x1) + abs(y2 - y1))
    return total


def timeline(points, climb):
    """Return a function giving the moment (per cent of a cycle) a distance is reached.

    The street is run at one speed; the last leg, up the spire, takes `climb` per cent.
    """
    total = lengths(points)
    foot = total[-2]

    def when(distance):
        if distance <= foot:
            return START + (ARRIVE - climb - START) * distance / foot
        return ARRIVE - climb + climb * (distance - foot) / (total[-1] - foot)
    return when


TAIL = ((.16, .45, .4), (.08, .7, .65))  # seconds behind the head, size, opacity


def pulse_css(points, when, period):
    frames = [f"0%{{transform:translate({points[0][0]:g}px,{points[0][1]:g}px);opacity:0}}"]
    for (x, y), distance in zip(points, lengths(points)):
        frames.append(f"{when(distance):.2f}%{{transform:translate({x:g}px,{y:g}px);opacity:1}}")
    x, y = points[-1]
    frames.append(f"{LEAVE}%{{transform:translate({x:g}px,{y:g}px);opacity:1}}")
    frames.append(f"100%{{transform:translate({x:g}px,{y:g}px);opacity:0}}")
    tail = "".join(f".tail{i}{{animation-delay:{lag - period:.2f}s}}" for i, (lag, _, _) in enumerate(TAIL))
    return (f".pulse{{animation:pulse {period}s linear infinite both}}{tail}"
            f"@keyframes pulse{{{''.join(frames)}}}")


def light_css(name, start, full, period):
    """One building: dark until the pulse arrives, then lit until the cycle ends."""
    off = f"0%,{start:.2f}%{{opacity:0}}"
    end = "100%{opacity:0}"
    settle = min(full + 10, LEAVE - 1)
    return (f".on-{name}{{animation:on-{name} {period}s linear infinite both}}"
            f"@keyframes on-{name}{{{off}{full:.2f}%,{LEAVE}%{{opacity:1}}{end}}}"
            f".halo-{name}{{animation:halo-{name} {period}s linear infinite both}}"
            f"@keyframes halo-{name}{{{off}{full:.2f}%{{opacity:1}}{settle:.2f}%,{LEAVE}%{{opacity:.35}}{end}}}")


def motion(sheet, points, arrivals, climb, period):
    """arrivals maps each street building to the distance at which the pulse reaches it."""
    when = timeline(points, climb)
    css = pulse_css(points, when, period)
    for name, distance in arrivals.items():
        css += light_css(name, when(distance), when(distance) + 4, period)
    css += light_css("spire", ARRIVE - climb, ARRIVE, period)
    sheet.style(css)


def data_main(sheet, points, radius):
    """The one live line, and the pulse that runs it from 2015 to today."""
    live, casing = sheet.c["live"], sheet.c["night" if sheet.theme == "dark" else "strata3"]
    d = f"M{points[0][0]:g} {points[0][1]:g}" + "".join(f"L{x:g} {y:g}" for x, y in points[1:])
    common = f'd="{d}" fill="none" stroke-linejoin="round" stroke-linecap="round"'
    sheet.add(f'<path {common} stroke="{casing}" stroke-width="7"/>',
              f'<path {common} stroke="{live}" stroke-width="2" stroke-opacity=".45"/>')
    sheet.add(f'<circle cx="{points[0][0]:g}" cy="{points[0][1]:g}" r="6" fill="{sheet.c["teal"]}" '
              f'stroke="{casing}" stroke-width="2"/>')
    x, y = points[-1]
    for i, (_, size, opacity) in enumerate(TAIL):
        sheet.add(f'<g class="pulse tail{i}" transform="translate({x:g} {y:g})">'
                  f'<circle r="{radius * size:g}" fill="{live}" fill-opacity="{opacity}"/></g>')
    sheet.add(f'<g class="pulse" transform="translate({x:g} {y:g})">')
    glow(sheet, "comet", "live", 0, 0, radius * 1.55, .95)
    sheet.add(f'<circle r="{radius}" fill="{live}" stroke="{casing}" stroke-width="2.5"/>'
              f'<circle r="{radius * .4:g}" fill="{sheet.c["cream"]}"/></g>')


def caption(sheet, x, y, era, sizes, color, on, accent):
    """Year, role and company, baselines stepping down from y."""
    name, years, role, company = era
    year_size, role_size, company_size = sizes
    sheet.add(f'<rect x="{x:g}" y="{y - year_size - 9:g}" width="38" height="6" rx="3" '
              f'fill="{sheet.c[accent[name]]}"/>')
    sheet.text(x, y, years, year_size, "display", color, on=on)
    y += role_size * 1.55
    for part in role:
        sheet.text(x, y, part, role_size, "bold", color, on=on)
        y += role_size * 1.18
    for part in company.split("\n"):
        sheet.text(x, y + 3, part, company_size, color=color, on=on)
        y += company_size * 1.25


def new_sheet(theme, layout, height):
    s = Sheet("street", theme, layout, height, "A career drawn as one street",
              "A city street: warehouses for Data and ETL Engineer at DSO MCS Group and "
              "InnoMinds, 2015 to 2019; three blue glass towers "
              "for Senior Data Engineer at Charles Schwab, 2019 to 2022; a hospital gaining a new "
              "crown for Lead Data Engineer at HCA Healthcare, 2022 to 2024; a cable-stayed bridge for "
              "Forward Deployed Data Architect at Definity and NRG Energy, 2024 to 2025; and a spire for Forward "
              "Deployed AI Architect at UnitedHealth Group and John Wiley and Sons, 2025 to now. "
              "One yellow data line links them all.")
    s.style(".hoist{animation:hoist 3.25s ease-in-out infinite alternate}"
            "@keyframes hoist{0%,8%{transform:translateX(0)}92%,100%{transform:translateX(-84px)}}")
    s.defs.append(f'<clipPath id="sheet"><rect width="{s.w}" height="{height}" rx="{CORNER}"/></clipPath>')
    s.add('<g clip-path="url(#sheet)">')
    return s


# ---------- wide: one panorama ----------

WIDE_H, WIDE_GROUND = 612, 384
WIDE = {"warehouses": 1.1, "towers": 1.1, "hospital": 1.07, "bridge": 1.06, "spire": 1.18}
LEFTS = {"warehouses": 20, "towers": 263, "hospital": 500, "bridge": 738, "spire": 972}
CAPTION_X = (26, 266, 500, 738, 982)


def wide_sky(s):
    ground, dark = WIDE_GROUND, s.theme == "dark"
    stops = ((0, "sky_top", 1), (.55, "sky_mid", 1), (1, "sky_low", 1))
    wash(s, "sky", stops, 0, 0, 1200, ground)
    if dark:
        # Full night has arrived over the spire.
        wash(s, "later", ((.3, "sky_top", 0), (1, "sky_top", .85)), 0, 0, 1200, ground,
             x1=0, y1=0, x2=1, y2=0)
        stars(s, 120, 8, 1190, 180, 40, 7)
        moon(s, 952, 62, 22)
    else:
        sun(s, 952, 70, 30)
    clouds(s, ((56, 92, 1.5), (706, 118, 1)))


def wide_street(s):
    ground = WIDE_GROUND
    skyline(s, 0, 1200, ground, 3, 30, 100)
    for name, *_ in ERAS:
        x = LEFTS[name]
        place(s, x, ground, WIDE[name], BUILDINGS[name], seed=len(name) * 13, stop=name)
    pen = loose(s)
    for x, size in ((10, 17), (252, 20), (722, 18), (968, 22)):
        tree(pen, x, size)
    s.add(f'<g transform="translate(0 {ground})">', *pen.out, "</g>")


def wide_earth(s):
    ground = WIDE_GROUND
    pen = loose(s)
    band(pen, 0, 1200, ground, 44, "strata1")
    band(pen, 0, 1200, ground + 40, WIDE_H - ground - 40, "strata4", 8)
    s.add(*pen.out)
    for name, *_ in ERAS:
        place(s, LEFTS[name], ground, WIDE[name], lambda p, n=name: foundations(p, n), seed=4)
    low, high = OPENINGS["bridge"]
    pavement(s, ground, 0, LEFTS["bridge"] + low * WIDE["bridge"])
    pavement(s, ground, LEFTS["bridge"] + high * WIDE["bridge"], 1200)


def draw_wide(theme):
    ground = WIDE_GROUND
    s = new_sheet(theme, "wide", WIDE_H)
    wide_sky(s)
    centres = {name: LEFTS[name] + MIDDLE[name] * WIDE[name] for name in LEFTS}
    for name, *_ in ERAS:
        halo(s, name, centres[name], ground, HEIGHTS[name] * WIDE[name], 170)
    wide_earth(s)
    wide_street(s)
    end = LEFTS["spire"] + SPIRE_X * WIDE["spire"]
    start = (LEFTS["warehouses"] + 6, ground + DEPTH)
    top = ground - TIP * WIDE["spire"]
    points = [start, (end, ground + DEPTH), (end, top)]
    arrivals = {name: centres[name] - start[0] for name in LEFTS if name != "spire"}
    motion(s, points, arrivals, climb=18, period=6.5)
    data_main(s, points, 16)
    for era, x in zip(ERAS, CAPTION_X):
        caption(s, x, ground + 98, era, (30, 19, 18), "cream", "strata4", KEY)
    s.add("</g>")
    return s


# ---------- narrow: a climb, newest on top ----------

CLIMB = {"warehouses": 1.02, "towers": 1.1, "hospital": 1.08, "bridge": 1.08, "spire": 1.14}
CLIMB_LEFT = {"warehouses": 346, "towers": 340, "hospital": 330, "bridge": 320, "spire": 354}
STOREY = {"warehouses": 208, "towers": 262, "hospital": 262, "bridge": 242, "spire": 392}
EARTH, SQUASH = 62, .88
# Dark sky per floor, all quiet navies: upper colour and horizon colour.
NIGHTS = {"warehouses": ("strata1", "sky_low"), "towers": ("strata2", "sky_low"),
          "hospital": ("strata3", "sky_mid"), "bridge": ("strata4", "sky_mid"),
          "spire": ("sky_top", "strata4")}
GUTTERS = (17, 583)


def climb_wash(s, name, top, height):
    """Each storey keeps its own hour: earliest light below, latest at the top."""
    if s.theme == "dark":
        upper, lower = NIGHTS[name]
        wash(s, f"sky-{name}", ((0, upper, 1), (.5, upper, 1), (1, lower, 1)), 0, top, 600, height)
        stars(s, 30, top + 8, 590, top + (130 if name == "spire" else 60),
              {"spire": 30, "bridge": 10, "hospital": 5}.get(name, 0), len(name))
        return
    upper, lower = {"spire": ("sky_top", "sky_low"), "bridge": ("sky_mid", "sky_low"),
                    "hospital": ("sky_mid", "sky_low"), "towers": ("sky_mid", "glass"),
                    "warehouses": ("glass", "sky_low")}[name]
    wash(s, f"sky-{name}", ((0, upper, 1), (1, lower, 1)), 0, top, 600, height)


def climb_weather(s, name, top, ground):
    dark = s.theme == "dark"
    if name == "spire":
        if dark:
            moon(s, 300, top + 66, 22)
        else:
            sun(s, 300, top + 66, 28)
        clouds(s, ((150, top + 90, 1),))
    elif name == "hospital":
        clouds(s, ((222, top + 40, .7),))


def climb_life(s, name, ground):
    pen = loose(s)
    tree(pen, *((306, 13) if name == "bridge" else (292, 18)))
    s.add(f'<g transform="translate(0 {ground})">', *pen.out, "</g>")


def climb_earth(s, name, ground, last):
    pen = loose(s)
    band(pen, 0, 600, ground, 40, "strata1")
    band(pen, 0, 600, ground + 36, EARTH - 36 + (20 if last else 0), "strata4", 6)
    s.add(*pen.out)
    scale, x = CLIMB[name], CLIMB_LEFT[name]
    place(s, x, ground, scale, lambda p: foundations(p, name), seed=4, squash=SQUASH)
    if name in OPENINGS:
        low, high = OPENINGS[name]
        pavement(s, ground, 0, x + low * scale)
        pavement(s, ground, x + high * scale, 600)
    else:
        pavement(s, ground, 0, 600)


def climb_storey(s, era, top, last):
    name = era[0]
    ground = top + STOREY[name]
    climb_wash(s, name, top, STOREY[name])
    climb_weather(s, name, top, ground)
    halo(s, name, CLIMB_LEFT[name] + MIDDLE[name] * CLIMB[name], ground, HEIGHTS[name] * CLIMB[name], 130)
    skyline(s, 300, 600, ground, len(name) + 2, 18, 58)
    climb_earth(s, name, ground, last)
    place(s, CLIMB_LEFT[name], ground, CLIMB[name], BUILDINGS[name], seed=len(name) * 13, stop=name)
    climb_life(s, name, ground)
    return ground


def serpentine(grounds, depth, end, crown):
    """Corners of one continuous main: along each storey, then up whichever margin it reached."""
    points = [(CLIMB_LEFT["warehouses"] + 6, grounds[0] + depth)]
    for i, y in enumerate(grounds[1:]):
        x = GUTTERS[1 - i % 2]
        points += [(x, points[-1][1]), (x, y + depth)]
    return points + [(end, points[-1][1]), (end, crown)]


def draw_narrow(theme):
    height = sum(STOREY.values()) + EARTH * len(ERAS) + 8
    s = new_sheet(theme, "narrow", height)
    color = "cream" if theme == "dark" else "night"
    accent = KEY if theme == "dark" else dict(KEY, bridge="strata2")
    top, grounds, tops = 0, [], []
    for i, era in enumerate(ERAS[::-1]):
        grounds.append(climb_storey(s, era, top, i == len(ERAS) - 1))
        tops.append(top)
        top = grounds[-1] + EARTH
    grounds, tops = grounds[::-1], tops[::-1]
    end = CLIMB_LEFT["spire"] + SPIRE_X * CLIMB["spire"]
    crown = grounds[-1] - TIP * CLIMB["spire"]
    points = serpentine(grounds, DEPTH * .95, end, crown)
    total = lengths(points)
    # Storey i runs between corners 2i and 2i+1; the pulse reaches its building part way along.
    arrivals = {}
    for i, (name, *_) in enumerate(ERAS[:-1]):
        centre = CLIMB_LEFT[name] + MIDDLE[name] * CLIMB[name]
        arrivals[name] = total[2 * i] + abs(centre - points[2 * i][0])
    motion(s, points, arrivals, climb=10, period=7.6)
    data_main(s, points, 16)
    for era, ground, top in zip(ERAS, grounds, tops):
        extra = 31 * len(era[2]) + 27 * era[3].count("\n")
        y = ground - 92 - extra if era[0] != "spire" else ground - 232
        on = NIGHTS[era[0]][0] if theme == "dark" else "sky_mid"
        caption(s, 38, y, era, (40, 26, 22), color, on, accent)
    s.add("</g>")
    return s


def draw(theme, layout):
    return draw_wide(theme) if layout == "wide" else draw_narrow(theme)


if __name__ == "__main__":
    build(draw)
