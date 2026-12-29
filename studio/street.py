"""The career as one city panorama: five employers, five colour characters.

Each building is drawn in its own coordinates (x to the right, y negative going up,
ground at y = 0) so the wide street and the narrow climb share the same drawings.
Time of day drifts along the street, from the earliest light at 2015 to the latest
at the spire.
"""
import random

from kit import Sheet, build

DEPTH = 22  # the data main runs this far below every ground line
CORNER = 14
NIGHT_TINT = .34  # how far walls fall back after dark, so lit windows carry the picture

ERAS = (
    ("warehouses", "2015–19", ("Data & ETL Engineer",), "DSO MCS Group, InnoMinds"),
    ("towers", "2019–22", ("Senior Data Engineer",), "Charles Schwab"),
    ("hospital", "2022–24", ("Lead Data Engineer",), "HCA Healthcare"),
    ("bridge", "2024–25", ("Forward Deployed", "Data Architect"), "Definity · NRG Energy"),
    ("spire", "2025–now", ("Forward Deployed", "AI Architect"), "UnitedHealth Group\nJohn Wiley & Sons"),
)
KEY = {"warehouses": "coral", "towers": "blue", "hospital": "teal", "bridge": "marigold", "spire": "pink"}


class Pen:
    """Flat colour shapes first, fine line on top."""

    def __init__(self, c, dark, seed=0):
        self.c, self.dark, self.out = c, dark, []
        self.rng = random.Random(seed)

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
            self.line(d, "night", w, .85)

    def rect(self, x, y, width, height, color, op=1):
        self.flat(box(x, y, width, height), color, op)

    def block(self, x, y, width, height, color, w=1.4):
        """A solid with a lit left edge and a shaded right flank."""
        self.solid(box(x, y, width, height), color, 0)
        self.rect(x, y, width * .14, height, "cream", .1 if self.dark else .28)
        self.rect(x + width * .7, y, width * .3, height, "night", .24)
        self.line(box(x, y, width, height), "night", w, .85)

    def disc(self, x, y, r, color, op=1):
        alpha = f' fill-opacity="{op:g}"' if op < 1 else ""
        self.out.append(f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{self.c[color]}"{alpha}/>')

    def windows(self, cells, lit=.55):
        """Glazing: reflections by day; by night a seeded share of rooms switched on."""
        groups = {}
        for x, y, width, height in cells:
            r = self.rng.random()
            if self.dark:
                key = ("window", 1) if r < lit else ("window", .45) if r < lit + .14 else ("night", .6)
            else:
                key = ("glass", .95) if r < .24 else ("window", .9) if r < .72 else ("window", .62)
            groups[key] = groups.get(key, "") + box(x, y, width, height)
        for (color, op), d in sorted(groups.items()):
            self.flat(d, color, op)


def box(x, y, width, height):
    return f"M{x:g} {y:g}h{width:g}v{height:g}h{-width:g}Z"


def grid(x, y, cols, rows, dx, dy, width, height):
    return [(x + i * dx, y + j * dy, width, height) for j in range(rows) for i in range(cols)]


# ---------- 2015: brick warehouses with a water tank ----------

def sawtooth_shed(p, width, wall, rise, teeth):
    span = width / teeth
    for i in range(teeth):
        left = span * i
        p.solid(f"M{left:g} {-wall}V{-wall - rise}L{left + span:g} {-wall}Z", "strata2")
        p.windows([(left + 2.5, -wall - rise + 8, 6, rise - 11)], .8)
        p.line(f"M{left + 3:g} {-wall - rise + 3}L{left + span - 4:g} {-wall - 2}", "pink", 1.6, .8)
    p.block(0, -wall, width, wall, "coral")
    courses = "".join(f"M{3 + (y % 2) * 6} {-y * 5}h{width - 12}" for y in range(2, wall // 5))
    p.line(courses, "night", .8, .22)
    p.rect(-2, -wall - 3, width + 4, 4, "cream", .75)


def dock_door(p, x, open_door):
    p.rect(x - 3, -40, 32, 40, "cream", .7)
    if open_door:
        p.solid(box(x, -37, 26, 29), "night", 1, tint=False)
        p.rect(x + 2, -35, 22, 27, "window", .75 if p.dark else .15)
        p.solid(box(x + 5, -18, 9, 10), "marigold", 1)
        p.solid(box(x + 14, -22, 9, 14), "shade", 1)
    else:
        p.solid(box(x, -37, 26, 29), "teal")
        p.line("".join(f"M{x + 2} {-y}h22" for y in range(12, 36, 5)), "night", .9, .5)


def water_tank(p, x):
    p.line(f"M{x + 6} -66L{x} 0M{x + 32} -66L{x + 38} 0", "night", 3)
    p.line(f"M{x + 4} -46L{x + 36} -23M{x + 34} -46L{x + 2} -23M{x + 2} -23L{x + 37} 0"
           f"M{x + 36} -23L{x + 1} 0M{x + 3} -46h32M{x + 1.5} -23h35", "night", 1.2, .9)
    p.block(x + 1, -94, 36, 29, "marigold")
    p.line(f"M{x + 1} -85h36M{x + 1} -74h36", "night", 1, .55)
    p.line("".join(f"M{x + i} -93v27" for i in range(8, 36, 8)), "night", .7, .3)
    p.solid(f"M{x - 2} -94L{x + 19} -110L{x + 40} -94Z", "strata1")
    p.line(f"M{x + 19} -110v-9", "night", 2)
    if p.dark:
        p.flat(f"M{x + 19} -63L{x + 2} 0H{x + 36}Z", "window", .2)
        p.disc(x + 19, -62, 2.8, "window")
        p.flat(box(x + 2, -93, 12, 27), "window", .34)
        p.line(f"M{x - 2} -94L{x + 19} -110L{x + 40} -94M{x + 1} -94v29h36v-29M{x + 6} -65L{x} 0"
               f"M{x + 32} -65L{x + 38} 0", "window", 1.5, .85)


def conveyor(p):
    """Extract at the hopper, carry it up, load it into the shed."""
    p.line("M150 -20L146 0M166 -20L170 0", "night", 2)
    p.line("M141 -43V0", "night", 1.6)
    p.solid("M146 -34H172L164 -18H152Z", "marigold")
    p.solid("M129 -61L158 -41L154 -34L126 -53Z", "shade")
    for x, y in ((132, -58), (141, -52), (150, -46)):
        p.solid(f"M{x} {y - 5}l7 4l-3 4l-7 -4Z", "strata2", .8)
    if p.dark:
        p.flat("M146 -34H172L164 -18H152Z", "window", .3)
        p.line("M129 -61L158 -41M146 -34H172L164 -18H152Z", "window", 1.5, .9)
        p.disc(174, -37, 2.5, "window")


def cat(p, x, y):
    p.flat(f"M{x - 5} {y}q-1 -10 5 -10l-1 -5l3 3h3l3 -3l-1 7q1 8 -3 8Z", "night")
    p.line(f"M{x + 5} {y - 2}q8 1 6 -8", "night", 2)


def warehouses(p):
    water_tank(p, 180)
    sawtooth_shed(p, 130, 50, 28, 4)
    p.line("M6 -44V0M45 -44V0M85 -44V0M124 -44V0", "cream", 2.5, .5)
    for i, x in enumerate((12, 52, 92)):
        dock_door(p, x, i == 1)
    p.solid(box(2, -8, 128, 8), "shade")
    conveyor(p)
    cat(p, 69, -77)


# ---------- 2019: three blue glass towers, linked ----------

def curtain_tower(p, x, width, height, bays, color):
    p.block(x, -height, width, height, color)
    step, floors = width / bays, int((height - 32) // 10)
    cells = grid(x + 2, -height + 11, bays, floors, step, 10, step - 3.5, 7)
    p.windows(cells, .45)
    p.line(f"M{x + 3} {-height + 70}L{x + width * .62:g} {-height + 9}", "cream", 5, .12 if p.dark else .3)
    p.rect(x + width * .7, -height, width * .3, height, "night", .18)
    p.rect(x, -height * .6 - 4, width, 8, "cream", .55)
    p.rect(x - 2, -height - 2, width + 4, 6, "cream", .9)
    p.line(f"M{x + 1} -22h{width - 2}", "night", 1.6)
    p.line("".join(f"M{x + step * i:g} -22V0" for i in range(1, bays)), "cream", 2, .7)


def sky_link(p, x, y, width):
    p.block(x, y, width, 12, "marigold")
    p.windows(grid(x + 2, y + 3, 2, 1, 5, 0, 3, 6), .9)


def towers(p):
    curtain_tower(p, 6, 54, 132, 5, "teal")
    curtain_tower(p, 72, 66, 180, 6, "blue")
    curtain_tower(p, 150, 54, 154, 5, "teal")
    sky_link(p, 60, -104, 12)
    sky_link(p, 138, -124, 12)
    p.block(83, -194, 44, 13, "blue")
    p.solid("M93 -194L105 -206L117 -194Z", "marigold")
    p.line("M105 -206v-12", "night", 2)
    for x, top in ((12, 132), (34, 132), (156, 154), (178, 154)):
        p.solid(f"M{x} {-top - 2}v-8h18v8Z", "shade", 1)
    p.solid(box(88, -16, 34, 4), "marigold", 1)
    p.rect(98, -12, 14, 12, "cream", .85)


# ---------- 2022: the hospital, its new crown, a helicopter and a crane ----------

def hospital_slab(p):
    p.block(34, -126, 122, 126, "wall")
    for floor in range(5):
        y = -117 + floor * 19
        p.rect(38, y - 1, 114, 11, "teal")
        p.windows([(x, y + 1, 8, 7) for x in range(41, 146, 11)], .6)
    p.block(86, -126, 20, 126, "cream" if not p.dark else "wall")
    p.solid("M92 -118h8v7h7v8h-7v7h-8v-7h-7v-8h7Z", "teal", 1, tint=False)
    p.rect(91, -20, 10, 20, "window", .9)
    p.rect(30, -131, 132, 6, "teal")
    p.line(box(30, -131, 132, 6), "night", 1)


def helicopter(p, x, y):
    p.line(f"M{x - 13} {y + 10}h24M{x - 6} {y + 4}v6M{x + 5} {y + 4}v6", "night", 1.6)
    p.line(f"M{x + 10} {y - 4}L{x + 31} {y - 8}", "coral", 3.5)
    p.line(f"M{x + 31} {y - 15}v13", "night", 2)
    p.solid(f"M{x - 17} {y - 1}q1 -10 14 -10q14 0 15 9q-3 7 -14 7q-13 1 -15 -6Z", "coral", 1, tint=False)
    p.flat(f"M{x - 15} {y - 2}q2 -7 10 -7v8Z", "glass")
    p.line(f"M{x - 2} {y - 11}v-5M{x - 25} {y - 16}h47", "night", 1.8)


def low_wing(p):
    """The lower wing: helicopter deck on the roof, ambulance bay underneath."""
    p.block(156, -58, 60, 58, "shade")
    p.windows(grid(161, -50, 5, 1, 10.5, 0, 8, 8) + grid(161, -37, 5, 1, 10.5, 0, 8, 8), .6)
    p.line("M166 -58v-9M206 -58v-9", "night", 2)
    p.solid(box(152, -71, 68, 5), "teal")
    helicopter(p, 184, -81)
    p.rect(152, -26, 70, 5, "coral")
    p.solid("M177 -5V-19H198L208 -12H213V-5Z", "cream", 1.2, tint=False)
    p.flat("M197 -17V-12H205Z", "window")
    p.rect(178, -11, 34, 3, "coral")
    p.flat("M185 -17h3v3h3v3h-3v3h-3v-3h-3v-3h3Z", "teal")
    for x in (186, 206):
        p.disc(x, -4, 4, "night")
        p.disc(x, -4, 1.4, "cream")
    p.line("M219 -22V0", "night", 2)


def new_crown(p):
    """Steel still going up, one bay already clad."""
    posts = (40, 64, 88, 112, 136, 164)
    braces = "".join(f"M{a} -131L{b} -148L{a} -164" for a, b in zip(posts[2:], posts[3:]))
    p.line(braces, "marigold", 1.3)
    p.line("".join(f"M{x} -131V-166" for x in posts) + "M40 -148H164M40 -164H164", "coral", 3)
    p.block(40, -164, 48, 33, "teal")
    p.windows(grid(44, -159, 6, 2, 7, 13, 4.5, 9), .5)


def tower_crane(p):
    zig = "M8 0" + "".join(f"L{22 if i % 2 else 8} {-14 * i}" for i in range(1, 15))
    p.line("M8 0V-196M22 0V-196" + zig, "marigold", 2.2)
    jib = "M22 -189" + "".join(f"L{x} {-196 if i % 2 == 0 else -189}"
                               for i, x in enumerate(range(30, 160, 8)))
    p.line("M15 -214L118 -196M15 -214L-8 -196", "night", .9, .8)
    p.line("M-10 -196H170M-10 -189H158L170 -196M8 -196L15 -214L22 -196" + jib, "marigold", 2.2)
    p.solid(box(-10, -189, 14, 12), "strata2")
    p.block(21, -189, 12, 11, "coral")
    p.line("M138 -189v7M126 -176L138 -182L150 -176", "night", 1.2)
    p.block(122, -176, 32, 10, "teal")


def hospital(p):
    tower_crane(p)
    hospital_slab(p)
    low_wing(p)
    new_crown(p)


# ---------- 2024: the bridge ----------

def bridge(p):
    fan = "".join(f"M115 {-160 + i * 13}L{115 - r} -16M115 {-160 + i * 13}L{115 + r} -16"
                  for i, r in enumerate((110, 90, 68, 46, 24)))
    p.line(fan, "cream" if p.dark else "strata2", 1.4, .95)
    p.solid("M104 -8L110 -170H120L126 -8Z", "coral")
    p.flat("M115 -170H120L126 -8H115Z", "night", .25)
    p.flat("M113 -140h4l2 72h-8Z", "night", .5)
    p.line("M108 -56h14", "marigold", 4)
    p.solid("M108 -170h14l-3 -8h-8Z", "marigold")
    p.disc(115, -181, 3, "coral")
    if p.dark:
        p.flat("M96 -18L111 -150L112 -18ZM134 -18L119 -150L118 -18Z", "window", .22)
        p.line("M104 -18L110 -170H120L126 -18", "window", 1.5, .9)
    p.solid(box(-2, -16, 234, 10), "coral")
    p.line("M-2 -22H232" + "".join(f"M{x} -16v-6" for x in range(4, 232, 9)), "night", 1, .8)
    car(p, 42, "marigold")
    car(p, 168, "teal")
    if p.dark:
        for x in range(8, 232, 24):
            p.disc(x, -24, 1.8, "window")


def car(p, x, color):
    p.solid(f"M{x} -18v-5h4l4 -5h9l4 5h4v5Z", color, 1, tint=False)
    p.disc(x + 6, -18, 2.4, "night")
    p.disc(x + 19, -18, 2.4, "night")


def houseboat(p, x, y):
    p.solid(f"M{x} {y}h38l-6 8h-27Z", "strata1", 1)
    p.block(x + 6, y - 11, 17, 11, "marigold", 1)
    p.windows([(x + 9, y - 8, 4, 5), (x + 16, y - 8, 4, 5)], .9)
    p.line(f"M{x + 34} {y}v-13L{x + 23} {y - 11}", "cream", .9)
    for i, color in enumerate(("pink", "cream")):
        p.flat(box(x + 24 + i * 5, y - 11, 3.5, 6), color)


def river(p):
    """The crossing: banks, water, a pier and a houseboat with washing out."""
    basin = "M30 0H200Q190 44 158 48H72Q40 44 30 0Z"
    p.flat(basin, "strata2")
    water = "M33 9q10 -4 20 0t20 0t20 0t20 0t20 0t20 0t20 0t20 0l4 0Q188 44 158 48H72Q42 44 33 9Z"
    p.flat(water, "blue")
    if p.dark:
        p.flat(water, "night", .4)
    ripples = "".join(f"M{x} {y}q4 -3 8 0t8 0" for x, y in
                      ((52, 30), (70, 43), (142, 40), (164, 31), (84, 33), (150, 24)))
    p.line(ripples, "glass", 1.3, .7)
    if p.dark:
        p.line("M112 38h10M108 43h16M113 47h8", "window", 1.6, .7)
    p.solid("M108 -6L105 36H127L122 -6Z", "shade")
    p.solid(box(99, 34, 34, 7), "coral")
    houseboat(p, 52, 36)
    p.line("".join(f"M{x} -6v{DEPTH}" for x in (46, 70, 94, 142, 166, 190)), "night", 1, .7)


# ---------- 2025 to now: the spire ----------

SPIRE_X = 100
TIERS = ((54, 34, 128), (40, 128, 192), (28, 192, 234), (16, 234, 260))
TIP = 302


def diagrid(p, half, low, high):
    """One storey of crossed bracing on each face either side of the core."""
    rows = max(1, round((high - low) / 31))
    rise = (high - low) / rows
    d = ""
    for row in range(rows):
        a, b = -(low + row * rise), -(low + (row + 1) * rise)
        for near, far in ((SPIRE_X - half, SPIRE_X - 7), (SPIRE_X + 7, SPIRE_X + half)):
            d += f"M{near:g} {a:g}L{far:g} {b:g}M{far:g} {a:g}L{near:g} {b:g}"
        d += f"M{SPIRE_X - half:g} {b:g}h{half * 2:g}"
    p.line(d, "pink", 1.4, .95)


def tier(p, half, low, high):
    x, height = SPIRE_X - half, high - low
    p.block(x, -high, half * 2, height, "plum")
    cols = int((half - 9) // 7)
    rows = int((height - 6) // 10)
    cells = grid(x + 3, -high + 6, cols, rows, 7, 10, 4, 6)
    cells += grid(SPIRE_X + 9, -high + 6, cols, rows, 7, 10, 4, 6)
    p.windows(cells, .62)
    diagrid(p, half, low, high)
    p.solid(box(x - 5, -high - 3, half * 2 + 10, 6), "marigold", 1, tint=False)


def buttresses(p):
    for side in (-1, 1):
        def at(dx, y):
            return f"{SPIRE_X + side * dx:g} {y}"
        p.solid(f"M{at(86, -34)}Q{at(58, -54)} {at(54, -122)}V-34Z", "coral")
        p.line(f"M{at(62, -34)}V-60M{at(72, -34)}V-46", "cream", 1.2, .7)


def spire(p):
    buttresses(p)
    for half, low, high in TIERS:
        tier(p, half, low, high)
    p.solid(box(SPIRE_X - 7, -260, 14, 260), "night", 1, tint=False)
    p.solid(f"M{SPIRE_X - 11} -263L{SPIRE_X} {-TIP}L{SPIRE_X + 11} -263Z", "marigold", tint=False)
    p.flat(f"M{SPIRE_X} {-TIP}L{SPIRE_X + 11} -263H{SPIRE_X}Z", "coral")
    p.block(8, -34, 184, 34, "strata2")
    p.windows(grid(16, -24, 12, 1, 14.4, 0, 10, 20), .8)
    p.rect(6, -36, 188, 6, "marigold")
    p.solid(f"M{SPIRE_X - 16} 0V-18Q{SPIRE_X} -34 {SPIRE_X + 16} -18V0Z", "night", tint=False)


# ---------- street life ----------

def tree(p, x, size):
    p.line(f"M{x} 0v{-size}", "strata1", 2.5)
    p.disc(x, -size - 5, size * .62, "leaf")
    p.disc(x + size * .35, -size - 1, size * .42, "ground")
    p.disc(x - size * .2, -size - 8, size * .3, "teal", .8)


def person(p, x, color):
    p.line(f"M{x - 2.5} 0l2.5 -8l2.5 8", "night", 2)
    p.flat(f"M{x - 4} -7q0 -10 4 -10t4 10Z", color)
    p.disc(x, -20, 3, "shade" if not p.dark else "pink")


def lamp(p, x):
    if p.dark:
        p.flat(f"M{x - 2} -34L{x - 16} 0H{x + 16}L{x + 2} -34Z", "window", .18)
    p.line(f"M{x} 0v-34", "night", 2)
    p.disc(x, -36, 3.5, "window" if p.dark else "cream")


BUILDINGS = {"warehouses": warehouses, "towers": towers, "hospital": hospital,
             "bridge": bridge, "spire": spire}
OPENINGS = {"bridge": (30, 200)}
PILES = {
    "warehouses": ((7, 45, 85, 123, 151, 180, 214), 18),
    "towers": ((14, 34, 52, 82, 105, 128, 158, 176, 196), 46),
    "hospital": ((10, 22, 46, 74, 100, 130, 164, 206), 42),
    "spire": (range(30, 180, 20), 48),
}


def foundations(p, name):
    if name == "bridge":
        river(p)
        return
    columns, depth = PILES[name]
    d = "".join(f"M{x} 4V{depth - 4}" for x in columns)
    p.line(d, "cream", 2, .22)
    p.line("".join(f"M{x - 3} {depth - 4}h6" for x in columns), "cream", 2, .3)


def place(sheet, x, y, scale, draw, seed=0, squash=1):
    pen = Pen(sheet.c, sheet.theme == "dark", seed)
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


def cloud(pen, x, y, s):
    d = (f"M{x} {y}q{2 * s} {-11 * s} {16 * s} {-9 * s}q{7 * s} {-13 * s} {23 * s} {-6 * s}"
         f"q{15 * s} {-3 * s} {17 * s} {8 * s}q{14 * s} 0 {16 * s} {7 * s}Z")
    pen.flat(d, "cloud", .5 if pen.dark else .92)


def clouds(sheet, spots):
    pen = loose(sheet)
    for x, y, s in spots:
        cloud(pen, x, y, s)
    sheet.add('<g class="drift">', *pen.out, "</g>")


def birds(sheet, spots):
    pen = loose(sheet)
    for x, y, s in spots:
        pen.line(f"M{x - 8 * s} {y}q{4 * s} {-5 * s} {8 * s} 0q{4 * s} {-5 * s} {8 * s} 0", "night", 1.8)
    sheet.add(*pen.out)


def stars(sheet, x1, y1, x2, y2, count, seed):
    rng, pen = random.Random(seed), loose(sheet)
    for _ in range(count):
        pen.disc(round(rng.uniform(x1, x2)), round(rng.uniform(y1, y2)),
                 rng.choice((.8, 1, 1.5)), "cream", rng.choice((.35, .6, .95)))
    sheet.add(*pen.out)


def moon(sheet, x, y, r):
    glow(sheet, f"moonlight{y:g}", "sun", x, y, r * 4, .3)
    pen = loose(sheet)
    pen.disc(x, y, r, "sun")
    for dx, dy, part in ((-.3, -.2, .24), (.35, .25, .17), (-.05, .45, .12)):
        pen.disc(x + dx * r, y + dy * r, part * r, "coral", .25)
    sheet.add(*pen.out)


def sun(sheet, x, y, r):
    glow(sheet, f"sunlight{y:g}", "cream", x, y, r * 3, .85)
    pen = loose(sheet)
    pen.disc(x, y, r, "sun")
    sheet.add(*pen.out)


def skyline(sheet, x1, x2, ground, seed, low=22, high=74, haze=0):
    """Quiet city behind the street, lower than any landmark; haze draws a fainter, farther row."""
    rng, pen = random.Random(seed), loose(sheet, seed)
    x = x1
    while x < x2:
        width, height = rng.randint(18, 42), rng.randint(low, high)
        pen.rect(x, ground - height, width, height, "far", haze or .8)
        if haze:
            x += width + rng.randint(4, 30)
            continue
        if rng.random() < .35:
            pen.flat(f"M{x} {ground - height}l{width / 2:g} -10l{width / 2:g} 10Z", "far", .8)
        if pen.dark:
            for _ in range(3):
                pen.rect(x + rng.randint(3, width - 6), ground - rng.randint(8, height - 6), 2.5, 3.5,
                         "window", .7)
        x += width + rng.randint(0, 5)
    x = x2 if haze else x1
    while x < x2:
        width = rng.randint(60, 120)
        width = min(width, x2 - x)
        rise = rng.randint(14, 30)
        pen.flat(f"M{x} {ground}q{width / 2:g} {-rise * 2} {width} 0Z", "hill")
        x += max(width - 20, 20)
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


def pebbles(pen, y1, y2, x2, count, seed):
    rng = random.Random(seed)
    for _ in range(count):
        x, y = round(rng.uniform(8, x2 - 8)), round(rng.uniform(y1, y2))
        pen.disc(x, y, rng.choice((1.2, 1.8, 2.6)), "cream", .16)


def pavement(sheet, y, x1, x2):
    pen = loose(sheet)
    pen.rect(x1, y - 1, x2 - x1, 6, "ground")
    pen.line(f"M{x1} {y - 1}H{x2}", "cream", 1.4, .7)
    sheet.add(*pen.out)


def data_main(sheet, d, source, end):
    """The one live line: a dark duct, a steady thread and packets moving along it."""
    live, casing = sheet.c["live"], sheet.c["night"]
    common = f'd="{d}" fill="none" stroke-linejoin="round" stroke-linecap="round"'
    sheet.add(f'<path {common} stroke="{casing}" stroke-width="9"/>',
              f'<path {common} stroke="{live}" stroke-width="1.6"/>',
              f'<path {common} stroke="{live}" stroke-width="4.5" class="flow"/>')
    sheet.add(f'<circle cx="{source[0]:g}" cy="{source[1]:g}" r="6" fill="{live}" stroke="{casing}" stroke-width="2"/>')
    x, y = end
    glow(sheet, f"beacon{y:g}", "live", x, y, 34, .8)
    sheet.add(f'<circle cx="{x:g}" cy="{y:g}" r="5.5" fill="{live}" class="pulse"/>')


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
              "A colourful city street: brick warehouses for Data and ETL Engineer at DSO MCS Group and "
              "InnoMinds, 2015 to 2019; three blue glass towers "
              "for Senior Data Engineer at Charles Schwab, 2019 to 2022; a hospital gaining a new "
              "crown for Lead Data Engineer at HCA Healthcare, 2022 to 2024; a cable-stayed bridge for "
              "Forward Deployed Data Architect at Definity and NRG Energy, 2024 to 2025; and a spire for Forward "
              "Deployed AI Architect at UnitedHealth Group and John Wiley and Sons, 2025 to now. "
              "One yellow data line links them all.")
    s.style(".flow{stroke-dasharray:11 13;animation:flow 2.4s linear infinite}"
            "@keyframes flow{to{stroke-dashoffset:-24}}"
            ".drift{animation:drift 30s ease-in-out infinite alternate}"
            "@keyframes drift{to{transform:translateX(26px)}}"
            ".pulse{animation:pulse 3s ease-in-out infinite}"
            "@keyframes pulse{50%{opacity:.45}}")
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
        # The last of the sunset lingers over 2015; full night has arrived over the spire.
        wash(s, "later", ((.3, "sky_top", 0), (1, "sky_top", .85)), 0, 0, 1200, ground,
             x1=0, y1=0, x2=1, y2=0)
        glow(s, "dusk", "marigold", 30, ground, 330, .75)
        stars(s, 120, 8, 1190, 200, 110, 7)
        moon(s, 952, 62, 24)
        glow(s, "flood", "pink", 1090, ground - 150, 210, .42)
        glow(s, "span", "marigold", 860, ground - 50, 170, .34)
    else:
        # Morning over 2015, golden evening over the spire.
        wash(s, "later", ((0, "cream", .5), (.35, "cream", 0)), 0, 0, 1200, ground, x1=0, y1=0, x2=1, y2=0)
        glow(s, "evening", "coral", 1150, ground, 520, .85)
        sun(s, 1090, ground - 196, 82)
    clouds(s, ((56, 92, 1.5), (420, 62, 1.1), (706, 128, .9), (860, 70, .65)))
    if not dark:
        birds(s, ((250, 92, 1), (277, 108, .7), (640, 70, .85)))


def wide_street(s):
    ground = WIDE_GROUND
    skyline(s, 0, 1200, ground, 11, 60, 150, .34)
    skyline(s, 0, 1200, ground, 3)
    for name, *_ in ERAS:
        x = LEFTS[name]
        place(s, x, ground, WIDE[name], BUILDINGS[name], seed=len(name) * 13)
    pen = loose(s)
    for x, size in ((10, 17), (252, 20), (478, 14), (722, 18), (968, 22), (1184, 20)):
        tree(pen, x, size)
    for x in (246, 471, 958, 1176):
        lamp(pen, x)
    for x, color in ((20, "marigold"), (238, "teal"), (480, "pink"), (703, "blue"),
                     (986, "cream"), (1004, "coral"), (1150, "teal")):
        person(pen, x, color)
    s.add(f'<g transform="translate(0 {ground})">', *pen.out, "</g>")


def wide_earth(s):
    ground = WIDE_GROUND
    pen = loose(s)
    band(pen, 0, 1200, ground, 16, "strata1")
    band(pen, 0, 1200, ground + 14, 30, "strata2", 6)
    band(pen, 0, 1200, ground + 40, 30, "strata3", 8)
    band(pen, 0, 1200, ground + 66, WIDE_H - ground - 66, "strata4", 8)
    band(pen, 0, 1200, WIDE_H - 12, 12, "strata5", 7)
    pebbles(pen, ground + 6, ground + 58, 1200, 90, 5)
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
    wide_earth(s)
    wide_street(s)
    end = LEFTS["spire"] + SPIRE_X * WIDE["spire"]
    start = (LEFTS["warehouses"] + 33, ground + DEPTH)
    top = ground - TIP * WIDE["spire"]
    data_main(s, f"M{start[0]} {start[1]}H{end:g}V{top:g}", start, (end, top))
    for era, x in zip(ERAS, CAPTION_X):
        caption(s, x, ground + 98, era, (30, 19, 18), "cream", "strata4", KEY)
    s.add("</g>")
    return s


# ---------- narrow: a climb, newest on top ----------

CLIMB = {"warehouses": 1.02, "towers": 1.1, "hospital": 1.08, "bridge": 1.08, "spire": 1.14}
CLIMB_LEFT = {"warehouses": 346, "towers": 340, "hospital": 330, "bridge": 320, "spire": 354}
STOREY = {"warehouses": 208, "towers": 262, "hospital": 262, "bridge": 242, "spire": 392}
EARTH, SQUASH = 62, .88
# Dark sky per floor: upper colour, horizon colour and its strength.
NIGHTS = {"warehouses": ("strata1", "coral", 1), "towers": ("strata2", "sky_low", 1),
          "hospital": ("strata3", "plum", 1), "bridge": ("strata4", "blue", .8),
          "spire": ("sky_top", "strata4", 1)}
GUTTERS = (17, 583)


def climb_wash(s, name, top, height):
    """Each storey keeps its own hour: earliest light below, latest at the top."""
    if s.theme == "dark":
        upper, lower, strength = NIGHTS[name]
        stops = ((0, upper, 1), (.5, upper, 1), (1, lower, strength))
        wash(s, f"base-{name}", ((0, upper, 1), (1, upper, 1)), 0, top, 600, height)
        wash(s, f"sky-{name}", stops, 0, top, 600, height)
        if name == "warehouses":
            glow(s, f"hour-{name}", "marigold", 600, top + height, 330, .8)
        stars(s, 30, top + 8, 590, top + (130 if name == "spire" else 60),
              {"spire": 70, "bridge": 22, "hospital": 9}.get(name, 0), len(name))
        return
    upper, lower = {"spire": ("sky_top", "sky_low"), "bridge": ("sky_mid", "sky_low"),
                    "hospital": ("sky_mid", "sky_low"), "towers": ("sky_mid", "glass"),
                    "warehouses": ("glass", "sky_low")}[name]
    wash(s, f"sky-{name}", ((0, upper, 1), (1, lower, 1)), 0, top, 600, height)
    if name in ("spire", "bridge"):
        glow(s, f"hour-{name}", "coral", 600, top + height, 330, .6 if name == "spire" else .34)
    if name == "warehouses":
        glow(s, f"hour-{name}", "pink", 0, top + height, 300, .4)


def climb_weather(s, name, top, ground):
    dark = s.theme == "dark"
    center = CLIMB_LEFT["spire"] + SPIRE_X * CLIMB["spire"]
    if name == "spire":
        if dark:
            moon(s, 300, top + 66, 24)
            glow(s, "flood", "pink", center, ground - 165, 200, .42)
        else:
            sun(s, center, ground - 200, 80)
        clouds(s, ((150, top + 70, 1), (40, ground - 34, .8)))
    elif name == "bridge" and dark:
        glow(s, "span", "marigold", CLIMB_LEFT[name] + 124, ground - 50, 180, .34)
    elif name == "towers" and not dark:
        birds(s, ((300, top + 42, 1), (326, top + 56, .7)))
    elif name == "hospital":
        clouds(s, ((222, top + 40, .7),))


def climb_life(s, name, ground):
    pen = loose(s)
    for x, size in ((292, 18), (582, 15) if name != "bridge" else (306, 13)):
        tree(pen, x, size)
    if name != "bridge":
        lamp(pen, 322)
        person(pen, 272, KEY[name])
        person(pen, 256, "cream")
    s.add(f'<g transform="translate(0 {ground})">', *pen.out, "</g>")


def climb_earth(s, name, ground, last):
    pen = loose(s)
    band(pen, 0, 600, ground, 16, "strata1")
    band(pen, 0, 600, ground + 14, 26, "strata2", 5)
    band(pen, 0, 600, ground + 36, 20, "strata3", 6)
    band(pen, 0, 600, ground + 52, EARTH - 52 + (20 if last else 0), "strata4", 6)
    pebbles(pen, ground + 6, ground + 56, 600, 36, len(name))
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
    skyline(s, 300, 600, ground, len(name) + 2, 18, 58)
    climb_earth(s, name, ground, last)
    place(s, CLIMB_LEFT[name], ground, CLIMB[name], BUILDINGS[name], seed=len(name) * 13)
    climb_life(s, name, ground)
    return ground


def serpentine(grounds, depth):
    """One continuous main: along each storey, then up whichever margin it reached."""
    d = f"M{CLIMB_LEFT['warehouses'] + 30} {grounds[0] + depth:g}"
    for i, y in enumerate(grounds[1:]):
        d += f"H{GUTTERS[1 - i % 2]}V{y + depth:g}"
    return d


def draw_narrow(theme):
    height = sum(STOREY.values()) + EARTH * len(ERAS) + 8
    s = new_sheet(theme, "narrow", height)
    color = "cream" if theme == "dark" else "night"
    accent = KEY if theme == "dark" else dict(KEY, bridge="strata2", spire="plum")
    top, grounds, tops = 0, [], []
    for i, era in enumerate(ERAS[::-1]):
        grounds.append(climb_storey(s, era, top, i == len(ERAS) - 1))
        tops.append(top)
        top = grounds[-1] + EARTH
    grounds, tops = grounds[::-1], tops[::-1]
    depth = DEPTH * .95
    end = CLIMB_LEFT["spire"] + SPIRE_X * CLIMB["spire"]
    crown = grounds[-1] - TIP * CLIMB["spire"]
    start = (CLIMB_LEFT["warehouses"] + 30, grounds[0] + depth)
    data_main(s, serpentine(grounds, depth) + f"H{end:g}V{crown:g}", start, (end, crown))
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
