"""The career as one street elevation: five eras, five ways of building.

Each building is drawn in its own coordinates (x to the right, y negative going up,
ground at y = 0) so the wide street and the narrow climb share the same drawings.
"""
from kit import Sheet, build

PROFILE, OBJECT, DETAIL = 2.5, 1.5, 1
DEPTH = 22  # the data main runs this far below every ground line

ERAS = (
    ("warehouses", "2015–19", ("Data & ETL Engineer",), "DSO MCS Group, InnoMinds"),
    ("towers", "2019–22", ("Senior Data Engineer",), "Charles Schwab"),
    ("hospital", "2022–24", ("Lead Data Engineer",), "HCA Healthcare"),
    ("bridge", "2024–25", ("Forward Deployed", "Data Architect"), "Definity · NRG Energy"),
    ("spire", "2025–now", ("Forward Deployed", "AI Architect"), "UnitedHealth Group\nJohn Wiley & Sons"),
)


class Pen:
    """Short forms for the four marks the drawing is made of."""

    def __init__(self, c):
        self.c, self.out = c, []

    def path(self, d, w=OBJECT, color="ink", fill="none", extra=""):
        paint = self.c[fill] if fill != "none" else "none"
        stroke = f'stroke="{self.c[color]}" stroke-width="{w}"' if w else 'stroke="none"'
        self.out.append(f'<path d="{d}" fill="{paint}" {stroke} stroke-linejoin="round" '
                        f'stroke-linecap="round"{extra}/>')

    def line(self, x1, y1, x2, y2, w=DETAIL, color="mid"):
        self.path(f"M{x1:g} {y1:g}L{x2:g} {y2:g}", w, color)

    def box(self, x, y, width, height, w=OBJECT, color="ink", fill="bg"):
        self.path(f"M{x:g} {y:g}h{width:g}v{height:g}h{-width:g}Z", w, color, fill)

    def lines(self, segments, w=DETAIL, color="line"):
        d = "".join(f"M{a:g} {b:g}L{c:g} {e:g}" for a, b, c, e in segments)
        self.path(d, w, color)


# ---------- 2015: warehouses ----------

def sawtooth_shed(p, x, width, wall, rise, teeth):
    span = width / teeth
    roof = "".join(f"V{-wall - rise}L{x + span * (i + 1):g} {-wall}" for i in range(teeth))
    p.path(f"M{x} 0V{-wall}{roof}V0Z", PROFILE, fill="bg")
    for i in range(teeth):
        left = x + span * i
        p.box(left + 2, -wall - rise + 6, 5, rise - 8, DETAIL, "mid", "fill")
        p.line(left + 11, -wall - rise + 10, left + span - 3, -wall - 2, color="line")
    p.line(x, -wall, x + width, -wall, OBJECT, "ink")


def dock_door(p, x):
    p.box(x, -36, 26, 28, OBJECT, "ink", "fill")
    p.lines([(x + 2, -y, x + 24, -y) for y in range(13, 34, 5)])
    p.box(x - 2, -41, 30, 4, DETAIL, "mid")
    p.line(x + 3, -8, x + 3, -3, OBJECT, "ink")
    p.line(x + 23, -8, x + 23, -3, OBJECT, "ink")


def water_tank(p, x):
    p.lines([(x + 5, -66, x, 0), (x + 33, -66, x + 38, 0)], OBJECT, "ink")
    p.lines([(x + 4, -46, x + 36, -23), (x + 34, -46, x + 2, -23),
             (x + 2, -23, x + 37, 0), (x + 36, -23, x + 1, 0), (x + 3, -46, x + 35, -46),
             (x + 1.5, -23, x + 36.5, -23)], DETAIL, "mid")
    p.box(x + 2, -92, 34, 26, PROFILE)
    p.path(f"M{x + 2} -92L{x + 19} -103L{x + 36} -92", PROFILE, fill="bg")
    p.lines([(x + 2, -84, x + 36, -84), (x + 2, -74, x + 36, -74)], DETAIL, "mid")
    p.line(x + 19, -103, x + 19, -109, OBJECT, "ink")


def hopper_and_conveyor(p):
    """Extract at the hopper, carry it up, load it into the shed."""
    p.path("M150 -20L146 0M166 -20L170 0", OBJECT)
    p.path("M146 -34H172L164 -18H152Z", PROFILE, fill="bg")
    p.path("M130 -58L157 -40L154 -34L130 -50", OBJECT, fill="bg")
    p.lines([(x, y, x + 5, y + 3.3) for x, y in ((133, -61), (142, -55), (151, -49))], 4, "mid")
    p.line(141, -43, 141, 0, DETAIL, "mid")


def warehouses(p):
    sawtooth_shed(p, 0, 130, 50, 26, 4)
    p.lines([(x, -46, x, 0) for x in (6, 45, 85, 124)], DETAIL, "mid")
    for x in (12, 52, 92):
        dock_door(p, x)
    p.box(4, -8, 122, 8, OBJECT, "ink", "bg")
    hopper_and_conveyor(p)
    water_tank(p, 178)


# ---------- 2019: the tower group ----------

def curtain_tower(p, x, width, height, bays):
    p.box(x, -height, width, height, PROFILE)
    p.box(x, -height * .6 - 4, width, 8, DETAIL, "mid", "fill")  # plant floor
    step = width / bays
    p.lines([(x + step * i, -height + 8, x + step * i, -22) for i in range(1, bays)])
    p.lines([(x, -y, x + width, -y) for y in range(32, height - 4, 10)])
    p.line(x, -height + 8, x + width, -height + 8, OBJECT, "ink")
    p.line(x, -22, x + width, -22, OBJECT, "ink")
    p.lines([(x + step * i, -22, x + step * i, 0) for i in range(1, bays)], OBJECT, "mid")


def sky_link(p, x, y, width):
    p.box(x, y, width, 11, OBJECT, "ink", "fill")
    p.line(x, y + 5.5, x + width, y + 5.5)


def towers(p):
    curtain_tower(p, 6, 54, 130, 5)
    curtain_tower(p, 72, 66, 176, 6)
    curtain_tower(p, 150, 54, 152, 5)
    p.box(90, -12, 30, 12, OBJECT)
    p.line(84, -14, 126, -14, PROFILE, "ink")
    p.line(105, -12, 105, 0, DETAIL, "mid")
    sky_link(p, 60, -103, 12)
    sky_link(p, 138, -123, 12)
    p.box(83, -189, 44, 13, OBJECT)
    p.lines([(x, -186, x, -179) for x in range(89, 124, 6)], DETAIL, "mid")
    p.line(105, -189, 105, -202, OBJECT, "ink")
    for x, top in ((14, 130), (36, 130), (158, 152), (180, 152)):
        p.box(x, -top - 8, 15, 8, DETAIL, "ink")
        p.line(x + 3, -top - 4, x + 12, -top - 4)


# ---------- 2022: the hospital block and its new crown ----------

def hospital_slab(p):
    p.box(34, -126, 122, 126, PROFILE)
    for floor in range(5):
        y = -118 + floor * 19
        p.box(40, y, 110, 9, DETAIL, "mid", "fill")
        p.lines([(x, y, x, y + 9) for x in range(51, 150, 11)])
    p.box(88, -126, 14, 126, OBJECT)
    p.lines([(88, -y, 102, -y) for y in range(12, 120, 12)])
    p.line(30, -126, 160, -126, PROFILE, "ink")


def low_wing(p):
    """The lower wing: helicopter deck on the roof, ambulance bay underneath."""
    p.box(156, -58, 60, 58, PROFILE)
    for y in (-50, -36):
        p.box(161, y, 50, 7, DETAIL, "mid", "fill")
        p.lines([(x, y, x, y + 7) for x in range(171, 210, 10)])
    p.lines([(166, -58, 166, -66), (206, -58, 206, -66)], OBJECT, "ink")
    p.box(154, -71, 64, 5, OBJECT, "ink", "fill")
    p.lines([(x, -71, x, -75) for x in (157, 171, 201, 215)], OBJECT, "mid")
    p.line(152, -24, 222, -24, PROFILE, "ink")
    p.path("M180 -5V-18H199L208 -11H213V-5Z", OBJECT, fill="bg")  # ambulance
    p.path("M198 -16V-11H205Z", DETAIL, "mid")
    for x in (187, 206):
        p.path(f"M{x - 3.5} -3.5a3.5 3.5 0 1 0 7 0a3.5 3.5 0 1 0 -7 0", OBJECT, fill="bg")
    p.line(219, -24, 219, 0, OBJECT, "ink")


def new_crown(p):
    posts = (40, 64, 88, 112, 136, 164)
    p.lines([(x, -126, x, -162) for x in posts], OBJECT, "ink")
    p.lines([(40, -144, 164, -144), (40, -162, 164, -162)], OBJECT, "ink")
    braces = []
    for a, b in zip(posts[2:], posts[3:]):
        braces += [(a, -126, b, -144), (b, -144, a, -162)]
    p.lines(braces, DETAIL, "mid")
    p.box(40, -162, 48, 36, OBJECT, "ink", "fill")
    p.lines([(x, -159, x, -129) for x in range(46, 88, 6)], DETAIL, "mid")


def tower_crane(p):
    p.lines([(8, 0, 8, -196), (22, 0, 22, -196)], OBJECT, "ink")
    zig = "M8 0" + "".join(f"L{22 if i % 2 else 8} {-14 * i}" for i in range(1, 15))
    p.path(zig, DETAIL, "mid")
    p.path("M-10 -196H170M-10 -189H158L170 -196M8 -196L15 -214L22 -196", OBJECT)
    p.lines([(15, -214, 118, -196), (15, -214, -8, -196)], DETAIL, "mid")
    jib = "M22 -189" + "".join(f"L{x} {-196 if i % 2 == 0 else -189}"
                               for i, x in enumerate(range(30, 160, 8)))
    p.path(jib, DETAIL, "mid")
    p.box(-10, -189, 12, 11, OBJECT, "ink", "fill")
    p.box(22, -189, 9, 9, OBJECT)
    # the last crown panel, on its way up
    p.lines([(138, -189, 138, -182), (138, -182, 126, -176), (138, -182, 150, -176)], DETAIL, "ink")
    p.box(124, -176, 28, 9, OBJECT, "ink", "fill")


def hospital(p):
    hospital_slab(p)
    low_wing(p)
    new_crown(p)
    tower_crane(p)


# ---------- 2024: the bridge ----------

def stay_cables(p):
    for i, reach in enumerate((100, 80, 60, 40, 22)):
        top = -158 + i * 13
        p.lines([(115, top, 115 - reach, -16), (115, top, 115 + reach, -16)], DETAIL, "ink")


def bridge(p):
    stay_cables(p)
    p.path("M106 -8L111 -166H119L124 -8Z", PROFILE, fill="bg")
    p.line(115, -162, 115, -24, DETAIL, "line")
    p.line(108.5, -52, 121.5, -52, OBJECT, "ink")
    p.line(115, -166, 115, -175, OBJECT, "ink")
    p.box(0, -16, 230, 9, PROFILE)
    p.lines([(x, -16, x, -21) for x in range(4, 232, 9)], DETAIL, "mid")
    p.line(0, -21, 230, -21, DETAIL, "mid")


def bridge_below(p):
    """The crossing: two abutments, a pier in the water and the main hung from the deck."""
    for x, lean in ((30, 14), (200, -14)):
        p.path(f"M{x} 0L{x + lean} 46", PROFILE)
    water = "".join(f"M{x} {y}q4 -3 8 0t8 0" for x, y in
                    ((52, 36), (72, 43), (148, 36), (168, 43), (54, 49), (160, 50)))
    p.path(water, DETAIL, "mid")
    p.path("M108 -7L104 40H126L122 -7", OBJECT, fill="bg")
    p.box(97, 40, 36, 9, PROFILE, "ink", "fill")
    p.lines([(x, 49, x, 56) for x in (103, 115, 127)], OBJECT, "ink")
    p.lines([(x, -7, x, DEPTH - 6) for x in (46, 70, 94, 142, 166, 190)], DETAIL, "mid")


# ---------- 2025 to now: the spire ----------

SPIRE_X = 100
TIERS = ((54, 34, 128), (40, 128, 192), (28, 192, 234), (16, 234, 260))
TIP = 302


def diagrid(p, half, low, high):
    """One storey of crossed bracing on each face either side of the core."""
    rows = max(1, round((high - low) / 31))
    rise = (high - low) / rows
    segments = []
    for row in range(rows):
        a, b = -(low + row * rise), -(low + (row + 1) * rise)
        for near, far in ((SPIRE_X - half, SPIRE_X - 7), (SPIRE_X + 7, SPIRE_X + half)):
            segments += [(near, a, far, b), (far, a, near, b)]
        segments.append((SPIRE_X - half, b, SPIRE_X + half, b))
    p.lines(segments, DETAIL, "mid")


def podium(p):
    p.box(8, -34, 184, 34, PROFILE)
    p.line(8, -26, 192, -26, OBJECT, "ink")
    p.lines([(x, -26, x, 0) for x in range(20, 190, 14)], OBJECT, "mid")
    p.box(SPIRE_X - 13, -20, 26, 20, OBJECT)


def buttresses(p):
    for side in (-1, 1):
        def at(dx, y):
            return f"{SPIRE_X + side * dx:g} {y}"
        p.path(f"M{at(84, -34)}Q{at(58, -54)} {at(54, -116)}V-34Z", OBJECT, fill="fill")
        p.lines([(SPIRE_X + side * d, -34, SPIRE_X + side * d, y)
                 for d, y in ((62, -58), (70, -46))], DETAIL, "mid")


def spire(p):
    podium(p)
    buttresses(p)
    for half, low, high in TIERS:
        p.box(SPIRE_X - half, -high, half * 2, high - low, PROFILE)
        diagrid(p, half, low, high)
        p.box(SPIRE_X - half - 5, -high - 3, half * 2 + 10, 5, OBJECT, "ink", "fill")
    p.box(SPIRE_X - 7, -260, 14, 260, OBJECT)
    p.path(f"M{SPIRE_X - 9} -263L{SPIRE_X} {-TIP}L{SPIRE_X + 9} -263Z", PROFILE, fill="bg")


# ---------- foundations ----------

def pads(p, columns, depth=9):
    for x in columns:
        p.line(x, 0, x, depth, OBJECT, "mid")
        p.box(x - 7, depth, 14, 5, OBJECT, "ink", "fill")


def piles(p, left, right, columns, depth):
    p.box(left, 7, right - left, 6, OBJECT, "ink", "fill")
    p.path("".join(f"M{x - 2.5} 13V{depth - 4}L{x} {depth}L{x + 2.5} {depth - 4}V13"
                   for x in columns), DETAIL, "mid")


FOUNDATIONS = {
    "warehouses": lambda p: pads(p, (7, 45, 85, 123, 151, 163, 180, 214)),
    "towers": lambda p: piles(p, 2, 208, (14, 34, 52, 82, 105, 128, 158, 176, 196), 42),
    "hospital": lambda p: piles(p, 2, 216, (10, 22, 46, 74, 100, 130, 164, 206), 38),
    "bridge": bridge_below,
    "spire": lambda p: piles(p, 14, 186, range(30, 180, 20), 54),
}
# Narrow layout: buildings drawn a little smaller and their foundations squashed.
CLIMB_SCALE, SQUASH, STOREY_GAP = .84, .84, 48
CLIMB_LEFT = {"warehouses": 368, "towers": 378, "hospital": 368, "bridge": 366, "spire": 378}
HEIGHTS = (134, 204, 216, 178, TIP)  # per era, oldest first
GUTTERS = (16, 586)
BUILDINGS = {"warehouses": warehouses, "towers": towers, "hospital": hospital,
             "bridge": bridge, "spire": spire}
# Stretch of each drawing where the ground is open (no earth to hatch).
OPENINGS = {"bridge": (30, 200)}


def place(sheet, x, y, scale, draw, squash=1):
    pen = Pen(sheet.c)
    draw(pen)
    sheet.add(f'<g transform="translate({x:g} {y:g}) scale({scale:g} {scale * squash:g})">', *pen.out, "</g>")


def earth(sheet, y, x1, x2):
    """A cut through the ground: heavy surface line with a thin hatched skin."""
    pen = Pen(sheet.c)
    pen.line(x1, y, x2, y, PROFILE, "ink")
    pen.path(f"M{x1} {y + 1}H{x2}v7H{x1}Z", 0, fill="bg")
    sheet.add(*pen.out, f'<rect x="{x1:g}" y="{y + 1:g}" width="{x2 - x1:g}" height="7" fill="url(#cut)"/>')


def data_main(sheet, d, source=None):
    """The one amber line: a clear duct, a steady thread and dashes moving along it."""
    accent, bg = sheet.c["accent"], sheet.c["bg"]
    common = f'd="{d}" fill="none" stroke-linejoin="round"'
    sheet.add(f'<path {common} stroke="{bg}" stroke-width="11"/>',
              f'<path {common} stroke="{accent}" stroke-width="1.5"/>',
              f'<path {common} stroke="{accent}" stroke-width="4.5" class="flow"/>')
    if source:
        x, y = source
        sheet.add(f'<circle cx="{x:g}" cy="{y:g}" r="5.5" fill="{accent}"/>')


def caption(sheet, x, y, era, sizes):
    """Year, role and company, baselines stepping down from y."""
    _, years, role, company = era
    year_size, role_size, company_size = sizes
    sheet.text(x, y, years, year_size, "display")
    y += role_size * 1.55
    for part in role:
        sheet.text(x, y, part, role_size, "bold")
        y += role_size * 1.18
    for part in company.split("\n"):
        sheet.text(x, y + 3, part, company_size, color="mid")
        y += company_size * 1.25


def new_sheet(theme, layout, height):
    s = Sheet("street", theme, layout, height, "A career drawn as one street",
              "Elevation of a street: warehouses for Data and ETL Engineer, 2015 to 2019; a tower group "
              "for Senior Data Engineer at Charles Schwab, 2019 to 2022; a hospital block gaining a new "
              "crown for Lead Data Engineer at HCA Healthcare, 2022 to 2024; a cable-stayed bridge for "
              "Forward Deployed Data Architect at Definity and NRG Energy, 2024 to 2025; and a spire for Forward "
              "Deployed AI Architect at John Wiley and Sons and UnitedHealth Group, 2025 to now. One amber data line links them all.")
    s.defs.append(f'<pattern id="cut" width="6" height="6" patternUnits="userSpaceOnUse" '
                  f'patternTransform="rotate(45)"><path d="M0 0V6" stroke="{s.c["mid"]}" '
                  f'stroke-width="1"/></pattern>')
    s.style(".flow{stroke-dasharray:11 13;animation:flow 2.4s linear infinite}"
            "@keyframes flow{to{stroke-dashoffset:-24}}")
    return s


def draw_wide(theme):
    ground = 314
    lefts = (26, 260, 492, 732, 972)
    s = new_sheet(theme, "wide", 504)
    edges = [0]
    for (name, *_), x in zip(ERAS, lefts):
        if name in OPENINGS:
            edges += [x + OPENINGS[name][0], x + OPENINGS[name][1]]
    edges.append(1200)
    for x1, x2 in zip(edges[::2], edges[1::2]):
        earth(s, ground, x1, x2)
    for (name, *_), x in zip(ERAS, lefts):
        place(s, x, ground, 1, BUILDINGS[name])
        place(s, x, ground, 1, FOUNDATIONS[name])
    end = lefts[-1] + SPIRE_X
    start = lefts[0] + 30
    data_main(s, f"M{start} {ground + DEPTH}H{end}V{ground - TIP + 34}", (start, ground + DEPTH))
    s.add(f'<circle cx="{end}" cy="{ground - TIP + 34}" r="4" fill="{s.c["accent"]}"/>')
    for era, x in zip(ERAS, lefts):
        caption(s, x, 394, era, (30, 19, 18))
    return s


def narrow_grounds():
    """Ground line of each era, oldest first: newest sits at the top of the climb."""
    y, grounds = 8 + TIP * CLIMB_SCALE, []
    for height in (*HEIGHTS[-2::-1], 0):
        grounds.append(round(y))
        y += height * CLIMB_SCALE + STOREY_GAP
    return grounds[::-1]


def serpentine(lefts, grounds, depth):
    """One continuous main: along each storey, then up whichever margin it reached."""
    d = f"M{lefts[0] + 30} {grounds[0] + depth:g}"
    for i, y in enumerate(grounds[1:]):
        d += f"H{GUTTERS[1 - i % 2]}V{y + depth:g}"
    return d


def draw_narrow(theme):
    scale, grounds = CLIMB_SCALE, narrow_grounds()
    s = new_sheet(theme, "narrow", grounds[0] + 40)
    for (name, *_), y in zip(ERAS, grounds):
        x = CLIMB_LEFT[name]
        if name in OPENINGS:
            earth(s, y, 0, x + OPENINGS[name][0] * scale)
            earth(s, y, x + OPENINGS[name][1] * scale, 600)
        else:
            earth(s, y, 0, 600)
        place(s, x, y, scale, BUILDINGS[name])
        place(s, x, y, scale, FOUNDATIONS[name], SQUASH)
    depth = DEPTH * scale * SQUASH
    lefts = [CLIMB_LEFT[era[0]] for era in ERAS]
    end = lefts[-1] + SPIRE_X * scale
    crown = grounds[-1] - (TIP - 34) * scale
    start = (lefts[0] + 30, grounds[0] + depth)
    data_main(s, serpentine(lefts, grounds, depth) + f"H{end:g}V{crown:g}", start)
    s.add(f'<circle cx="{end:g}" cy="{crown:g}" r="4" fill="{s.c["accent"]}"/>')
    for era, y in zip(ERAS, grounds):
        caption(s, 42, y - 58 - 31 * len(era[2]) - 27 * era[3].count("\n"), era, (40, 26, 22))
    return s


def draw(theme, layout):
    return draw_wide(theme) if layout == "wide" else draw_narrow(theme)


if __name__ == "__main__":
    build(draw)
