"""Hero sheet: a lit cutaway of the AI building, its city, and the data works beneath it."""
import random

from kit import Sheet, build, measure

TITLE = "Jagadeesh Thiruveedula, Forward Deployed AI Architect"
DESC = (
    "Poster-style cutaway of one building against a big sky and city skyline. Above ground, "
    "three inhabited rooms: a library for grounded retrieval, a vault room for private LLM "
    "apps and a workshop with a guarded gate for safe agents. Below ground, in coloured rock, "
    "a stream of one billion plus records a day, a settling tank, a cost control valve, an "
    "archive holding 500 TB under HIPAA and piles in bedrock send data up a riser into the "
    "rooms. Eleven years of data engineering underneath."
)

SEED = 11
RADIUS = 14
SPAN = "Eleven years of data engineering underneath"
RISER_X = 262  # in building coordinates
PIPE = 22
LAYOUTS = {
    "wide": dict(h=800, ground=500, x0=542, k=1.12, label=21, tag=20, span=24),
    "narrow": dict(h=1100, ground=700, x0=20, k=1.0, label=23, tag=22, span=23),
}
BOOKS = ("cream", "marigold", "shade", "cream", "shade", "teal")
CYCLE = 6  # seconds for one packet, intake to room


# ---------------------------------------------------------------- drawing verbs

class Pen:
    """Flat colour shapes first, fine line on top. Colours are kit keys."""

    def __init__(self, sheet):
        self.s, self.c = sheet, sheet.c
        self.night = sheet.theme == "dark"

    def paint(self, key):
        return self.c.get(key, key)

    def add(self, *markup):
        self.s.add(*markup)

    def shape(self, d, fill, op=1, extra=""):
        fade = f' fill-opacity="{op}"' if op != 1 else ""
        self.add(f'<path d="{d}" fill="{self.paint(fill)}"{fade}{extra}/>')

    def line(self, d, stroke="night", w=1.5, op=1, extra=""):
        fade = f' stroke-opacity="{op}"' if op != 1 else ""
        self.add(f'<path d="{d}" fill="none" stroke="{self.paint(stroke)}" stroke-width="{w}" '
                 f'stroke-linecap="round" stroke-linejoin="round"{fade}{extra}/>')

    def box(self, x, y, w, h, fill, op=1, rx=0, extra=""):
        fade = f' fill-opacity="{op}"' if op != 1 else ""
        round_ = f' rx="{rx}"' if rx else ""
        self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"{round_} '
                 f'fill="{self.paint(fill)}"{fade}{extra}/>')

    def dot(self, x, y, r, fill, op=1, extra=""):
        fade = f' fill-opacity="{op}"' if op != 1 else ""
        self.add(f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{self.paint(fill)}"{fade}{extra}/>')

    def open(self, transform="", cls=""):
        attrs = f' transform="{transform}"' if transform else ""
        attrs += f' class="{cls}"' if cls else ""
        self.add(f"<g{attrs}>")

    def close(self):
        self.add("</g>")

    def person(self, x, foot, shirt, facing=1, seated=False, reach=None, size=1.0):
        """A small figure with a coloured shirt; reach is where the near hand goes."""
        hip = foot - (14 if seated else 19) * size
        neck = hip - 17 * size
        if seated:
            self.line(f"M{x} {hip}h{12 * facing}V{foot}", "night", 4.5 * size)
        else:
            self.line(f"M{x - 6 * size} {foot}L{x} {hip}L{x + 6 * size} {foot}", "night", 4.5 * size)
        hand = reach or (x + 8 * facing * size, hip + 1)
        self.line(f"M{x} {neck + 1}L{x - facing} {hip}", shirt, 10 * size)
        self.line(f"M{x} {neck + 4 * size}L{x + 7 * facing * size} {neck + 11 * size}"
                  f"L{hand[0]} {hand[1]}", shirt, 4 * size)
        self.dot(x + facing, neck - 7 * size, 5.6 * size, "pink")
        self.shape(f"M{x + facing - 6 * size} {neck - 7 * size}a{6 * size} {6.5 * size} 0 0 1 "
                   f"{12 * size} -1q{-6 * size} {-1 * size} {-12 * size} {1 * size}Z", "night")

    def cat(self, x, y, fill="night"):
        """Curled up and asleep, resting on y."""
        self.shape(f"M{x} {y}q-2 -13 13 -13q14 0 14 13Z", fill)
        self.dot(x + 25, y - 8, 6, fill)
        self.shape(f"M{x + 20} {y - 11}l1 -8l5 5ZM{x + 27} {y - 13}l4 -6l1 8Z", fill)
        self.line(f"M{x + 2} {y - 2}q-9 1 -7 -9", fill, 3.4)


# ---------------------------------------------------------------- sky and city

def setup(sheet):
    sheet.defs.append(f'<clipPath id="frame"><rect width="{sheet.w}" height="{sheet.h}" '
                      f'rx="{RADIUS}"/></clipPath>')
    sheet.style(".spin{animation:spin 4s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}")


def sky(pen, ground):
    sheet = pen.s
    fill = sheet.gradient("sky", [(0, "sky_top", 1), (.55, "sky_mid", 1), (1, "sky_low", 1)])
    pen.box(0, 0, sheet.w, ground, fill)


def cloud(pen, x, y, k, op):
    pen.shape(f"M{x} {y}a{16 * k} {16 * k} 0 0 1 {24 * k} {-15 * k}a{25 * k} {25 * k} 0 0 1 "
              f"{46 * k} {-4 * k}a{19 * k} {19 * k} 0 0 1 {31 * k} {9 * k}a{11 * k} {11 * k} 0 0 1 "
              f"{14 * k} {10 * k}Z", "cloud", op)


def heavens(pen, sun_x, sun_y, r, clouds, star_floor):
    """A low sun by day; moon and a few stars by night."""
    sheet = pen.s
    if pen.night:
        rng = random.Random(SEED)
        for _ in range(sheet.w // 40):
            pen.dot(rng.randrange(8, sheet.w - 8), rng.randrange(8, star_floor),
                    rng.choice((1.1, 1.5)), "cream", .35)
        pen.dot(sheet.w - 66, 66, 22, "sun", .4)
    else:
        pen.dot(sun_x, sun_y, r, "sun", .55)
    for x, y, k in clouds:
        cloud(pen, x, y, k, .4 if pen.night else .8)


def skyline(pen, ground, colour, seed, heights, lit):
    """One layer of city blocks, each with a shaded side and a few windows."""
    rng = random.Random(seed)
    x = -10
    while x < pen.s.w:
        w, h = rng.randrange(44, 92), rng.randrange(*heights)
        top = ground - h
        pen.box(x, top, w, h, colour)
        pen.box(x + w * .68, top, w * .32, h, "night", .12)
        for wy in range(int(top) + 14, ground - 16, 22):
            for wx in range(x + 9, x + w - 10, 16):
                if rng.random() < lit:
                    pen.box(wx, wy, 5, 8, "window" if pen.night else "cream", .4 if pen.night else .5)
        x += w + rng.randrange(-4, 14)


def city(pen, ground, far, near):
    skyline(pen, ground, "far", SEED + 1, far, .16 if pen.night else .1)
    skyline(pen, ground, "hill", SEED + 5, near, .24 if pen.night else .12)


def crane(pen, mast, top, reach, ground, travel):
    """Tower crane behind the building, carrying one more crate along its jib."""
    ink = "plum" if pen.night else "window"
    pen.line(f"M{mast - 7} {ground}V{top}M{mast + 7} {ground}V{top}", ink, 3)
    lattice = "".join(f"M{mast - 7} {y}l14 18l-14 18" for y in range(top, ground - 36, 36))
    pen.line(lattice, ink, 1.5)
    pen.line(f"M{mast - reach} {top}H{mast + 14}M{mast - reach} {top + 10}H{mast}", ink, 3)
    pen.line("".join(f"M{x} {top + 10}l10 -10l10 10" for x in range(mast - reach, mast - 20, 20)), ink, 1.5)
    pen.line(f"M{mast} {top - 26}L{mast - reach * .7} {top}M{mast} {top - 26}V{top}", ink, 1.5)
    hook = mast - reach + 24
    pen.s.style(".haul{animation:haul 7s ease-in-out infinite}"
                f"@keyframes haul{{0%,8%,100%{{transform:translateX(0)}}50%,58%{{transform:translateX({travel}px)}}}}")
    cable = "cream" if pen.night else "night"
    pen.open(cls="haul")
    pen.box(hook - 10, top + 7, 20, 9, cable)
    pen.line(f"M{hook} {top + 14}v18l-16 12m16 -12l16 12", cable, 2)
    pen.box(hook - 20, top + 43, 40, 24, "marigold", rx=2)
    pen.box(hook + 6, top + 43, 14, 24, "night", .2)
    pen.close()


# ---------------------------------------------------------------- the building

def lamp(pen, x, y, drop, spread):
    """A hanging shade and the pool of light under it."""
    name = f"beam{int(x)}{int(-y)}"
    beam = pen.s.gradient(name, [(0, "marigold", .4 if pen.night else .3), (1, "marigold", 0)])
    pen.shape(f"M{x - 7} {y}L{x - spread} {y + drop}H{x + spread}L{x + 7} {y}Z", beam)
    pen.line(f"M{x} {y - 22}V{y - 8}", "night", 2)
    pen.shape(f"M{x - 12} {y}a12 11 0 0 1 24 0Z", "night")
    pen.dot(x, y + 1, 4, "cream")


def books(pen, x, w, board, seed):
    rng = random.Random(seed)
    at = x + 3
    while at < x + w - 9:
        bw, bh = rng.randrange(5, 9), rng.randrange(17, 29)
        colour = rng.choice(BOOKS)
        if rng.random() < .08:
            pen.shape(f"M{at} {board}l9 {-bh + 3}l5 2l-9 {bh - 2}Z", colour)
            at += 16
        else:
            pen.box(at, board - bh, bw, bh, colour)
            pen.box(at, board - bh + 5, bw, 2, "night", .45)
            at += bw + 1.5
    pen.box(x - 2, board, w + 4, 5, "night")


def library(pen):
    """Barrel-vaulted stacks: the cited book, the thread back to it, and a reader."""
    pen.shape("M10 0V-268Q124 -392 238 -268V0Z", "plum")
    pen.shape("M10 0V-268Q34 -294 56 -307V0Z", "night", .2)
    for i, h in enumerate((54, 94, 134, 174, 214)):
        books(pen, 16, 80, -h, 5 + i)
    for i, h in enumerate((140, 180)):
        books(pen, 136, 96, -h, 29 + i)
    pen.box(122, -134, 116, 9, "night")
    pen.line("".join(f"M{x} -134v-4" for x in range(128, 240, 14)), "cream", 1.5, .6)
    # rolling ladder
    pen.line("M90 -2L122 -236M106 -2L138 -236", "cream", 3)
    pen.line("".join(f"M{90 + i * 2.6:g} {-2 - i * 19}h16" for i in range(1, 12)), "cream", 2)
    lamp(pen, 188, -108, 108, 52)
    # desk, open book, reader
    pen.box(148, -40, 80, 7, "marigold")
    pen.line("M155 -33V0M221 -33V0", "night", 4)
    pen.shape("M168 -41q11 -12 20 -3q9 -9 20 3Z", "cream")
    pen.person(128, -1, "teal", seated=True, reach=(168, -44))
    pen.line("M118 0v-36M118 -14h18v14", "night", 2)
    # the cited book and its thread
    pen.box(56, -122, 11, 28, "marigold")
    pen.line("M63 -112C100 -86 130 -108 184 -48", "cream", 2.5, 1, ' stroke-dasharray="1 7"')
    pen.dot(63, -112, 4.5, "cream")
    pen.cat(196, -134, "cream")
    pen.person(152, -134, "cream", reach=(166, -166), size=.9)


def vault_room(pen):
    """Private apps: a shut vault door, one operator, the model racked and locked."""
    pen.box(286, -286, 260, 140, "blue")
    pen.box(286, -286, 260, 16, "night", .25)
    lamp(pen, 405, -246, 100, 56)
    pen.dot(328, -189, 41, "night", .35)
    pen.dot(325, -192, 39, "shade")
    pen.dot(325, -192, 28, "cream")
    pen.line("M325 -214v44M306 -203l38 22M306 -181l38 -22", "night", 4)
    pen.dot(325, -192, 9, "coral")
    pen.person(380, -146, "teal", seated=True, reach=(402, -174))
    pen.line("M370 -146v-34M370 -160h16v14", "night", 2)
    pen.box(392, -176, 48, 6, "cream")
    pen.line("M434 -170V-146", "cream", 4)
    pen.box(406, -204, 28, 22, "night", rx=2)
    pen.box(409, -201, 22, 16, "glass")
    pen.line("M413 -196h12M413 -191h8", "night", 2)
    pen.line("M420 -182v6", "night", 3)
    pen.box(450, -238, 56, 92, "night", rx=3)
    for i in range(6):
        y = -226 + i * 13
        pen.box(456, y, 34, 7, "blue")
        pen.dot(498, y + 3.5, 2.5, "window" if i % 3 else "cream")
    pen.line("M470 -186v-8a8 8 0 0 1 16 0v8", "cream", 4)
    pen.box(465, -188, 26, 20, "cream", rx=3)
    pen.dot(478, -179, 3.5, "night")
    pen.box(514, -226, 26, 72, "shade")
    pen.line("".join(f"M514 {y}h26" for y in range(-216, -156, 9)), "night", 2, .6)


def arm(pen):
    """The agent's arm, working on a bench behind the gate."""
    pen.box(478, -36, 66, 7, "cream")
    pen.line("M485 -29V0M537 -29V0", "night", 4)
    pen.box(506, -46, 24, 11, "night")
    pen.line("M518 -46L528 -78L497 -68", "cream", 9)
    pen.dot(518, -46, 6, "marigold")
    pen.dot(528, -78, 7, "marigold")
    pen.line("M497 -68l-9 7M497 -68l-3 13", "cream", 3)
    pen.box(482, -50, 13, 14, "teal")


def workshop(pen):
    """Safe agents: allowed tools on a board, a latched gate, a hand on the lever."""
    pen.box(286, -136, 260, 136, "plum")
    pen.box(286, -136, 260, 15, "night", .25)
    lamp(pen, 524, -106, 72, 22)
    pen.box(442, -122, 62, 36, "marigold", rx=3)
    pen.open("translate(16 0)")
    pen.line("M438 -116v24m-5 -24v7a5 5 0 0 0 10 0v-7", "night", 3)
    pen.line("M450 -115h15v7h-15ZM457 -108v16", "night", 3)
    pen.line("M476 -92v-12M472 -104h8v-12h-8Z", "night", 3)
    pen.close()
    arm(pen)
    bars = "".join(f"M{x} -6V-60" for x in range(428, 468, 10))
    pen.line(bars, "cream", 3)
    pen.line("M418 0V-66M468 0V-66", "night", 5)
    pen.line("M418 -58H468M418 -10H468M418 -10L468 -58", "cream", 4)
    pen.dot(418, -70, 5.5, "coral")
    pen.box(380, -24, 24, 24, "night", rx=3)
    pen.line("M392 -24L401 -45", "cream", 5)
    pen.line("M403 -10H418", "cream", 2, 1, ' stroke-dasharray="4 4"')
    pen.person(360, -1, "teal", reach=(399, -43))
    pen.dot(402, -47, 6, "coral")
    pen.line("M304 0v-22h24v22", "cream", 3)
    pen.line("M316 -22q-12 -20 -4 -34M316 -22q10 -16 18 -22", "teal", 5)


def roofs(pen, stone):
    pen.shape("M-8 -266Q124 -418 256 -266H240Q124 -386 8 -266Z", "plum")
    pen.shape("M-12 -270h24v10h-24Z", stone)
    for i in range(3):
        x = 288 + i * 90
        pen.shape(f"M{x} -296V-346L{x + 90} -296Z", "plum")
        pen.shape(f"M{x + 6} -302V-336L{x + 34} -320V-302Z", "glass", .45 if pen.night else .9)


def riser_house(pen, stone):
    """The shaft that carries data from the ground up to every room."""
    pen.box(236, -330, 52, 330, "night")
    pen.box(230, -336, 64, 10, stone)
    pen.box(244, -362, 36, 26, "glass" if pen.night else "cream", .5 if pen.night else 1)
    pen.line("M256 -362v26M268 -362v26", "night", 2, .6)
    pen.shape("M236 -362L262 -386L288 -362Z", "plum")
    pen.line("M262 -386v-20", stone, 2)
    pen.shape("M263 -406l22 6l-22 7Z", "coral")


def frame(pen):
    """Cut walls and slabs, with the far side wall seen in shade."""
    stone = "wall" if pen.night else "cream"
    edge = "plum" if pen.night else "shade"
    pen.shape("M560 0V-296l18 10V0Z", "shade" if not pen.night else "night")
    pen.box(0, -268, 12, 268, stone)
    pen.box(546, -296, 14, 296, stone)
    pen.box(286, -296, 274, 12, stone)
    pen.box(286, -148, 260, 12, stone)
    pen.box(-4, -2, 568, 10, stone)
    pen.line("M286 -284H546M286 -136H546M12 -268V-2M546 -284V-2", edge, 2)
    riser_house(pen, stone)
    roofs(pen, stone)


def tube(pen, d):
    pen.line(d, "night", PIPE)
    pen.line(d, "plum", PIPE - 9)


def room_pipes(pen):
    """Branches run inside the floor slabs, then rise into the desk, the rack and the bench."""
    for d in (f"M{RISER_X} 3H188V-32", f"M{RISER_X} -142H478V-147", f"M{RISER_X} 3H494V-30",
              f"M{RISER_X} 6V-318"):
        tube(pen, d)


def building(pen, spec):
    pen.open(f"translate({spec['x0']} {spec['ground']}) scale({spec['k']})")
    library(pen)
    vault_room(pen)
    workshop(pen)
    frame(pen)
    room_pipes(pen)
    pen.cat(512, -296, "night")
    pen.close()


# ---------------------------------------------------------------- street

def tree(pen, x, ground, k):
    pen.line(f"M{x} {ground}v{-44 * k}", "night", 5 * k)
    for dx, dy, r in ((-13, -54, 20), (13, -58, 22), (0, -76, 22)):
        pen.dot(x + dx * k, ground + dy * k, r * k, "leaf")


def architect(pen, x, ground):
    """Arriving on site, drawing tube on the back."""
    pen.person(x, ground, "teal", size=1.25)
    pen.line(f"M{x - 13} {ground - 22}L{x + 3} {ground - 48}", "night", 8)


def streetlamp(pen, x, ground):
    if pen.night:
        pool = pen.s.gradient("street", [(0, "marigold", .35), (1, "marigold", 0)], "radial")
        pen.dot(x + 14, ground - 86, 46, pool)
    pen.line(f"M{x} {ground}V{ground - 86}q0 -12 14 -10", "night", 4)
    pen.shape(f"M{x + 7} {ground - 94}h16l-3 10h-10Z", "marigold" if pen.night else "cream")


def street(pen, ground):
    pen.box(0, ground, pen.s.w, 9, "leaf")
    pen.box(0, ground + 9, pen.s.w, 7, "ground")


# ---------------------------------------------------------------- below ground

def band(pen, top, colour, seed):
    """One bed of rock: a wavy top edge, filled to the foot of the sheet."""
    rng = random.Random(seed)
    w, step = pen.s.w, pen.s.w / 8
    d = f"M0 {top}"
    for i in range(8):
        d += f"Q{i * step + step / 2:g} {top + rng.randrange(-11, 12)} {(i + 1) * step:g} {top + rng.randrange(-4, 5)}"
    pen.shape(d + f"V{pen.s.h}H0Z", colour)
    pen.line(d, "pink", 1.2, .15)


def strata(pen, ground, tops):
    for i, (depth, colour) in enumerate(zip(tops, ("strata1", "strata2", "strata3", "strata4", "strata5"))):
        band(pen, ground + depth, colour, SEED + i)


def piles(pen, spec, feet, bottom):
    ground, x0, k = spec["ground"], spec["x0"], spec["k"]
    for local in feet:
        x = x0 + local * k
        pen.shape(f"M{x - 9} {ground + 12}V{bottom - 14}L{x} {bottom}L{x + 9} {bottom - 14}V{ground + 12}Z",
                  "shade" if not pen.night else "wall")
        pen.box(x + 2, ground + 12, 7, bottom - ground - 26, "night", .25)
        pen.box(x - 15, ground + 14, 30, 11, "cream", .9 if not pen.night else .6)


def tank(pen, x, y, w, h):
    """Three settled layers: raw at the top, served at the bottom. Returns label points."""
    third = h / 3
    pen.shape(f"M{x - 8} {y}Q{x + w / 2} {y - 40} {x + w + 8} {y}Z", "shade")
    pen.box(x + w / 2 - 7, y - 30, 14, 10, "night")
    pen.box(x - 6, y, w + 12, h + 6, "shade", rx=4)
    for i, colour in enumerate(("plum", "blue", "teal")):
        top = y + third * i
        pen.box(x, top, w, third, colour)
        q = w / 4
        pen.line(f"M{x} {top}q{q / 2} -7 {q} 0t{q} 0t{q} 0t{q} 0", "shade", 2.5)
    pen.box(x + w * .82, y, w * .18, h, "night", .18)
    pen.box(x - 14, y + h + 6, w + 28, 10, "night")
    return [(x + w / 2, y + third * i + third / 2 + 1, name)
            for i, name in enumerate(("raw", "clean", "served"))]


def crates(pen, x, floor, cell, full, seed):
    rng = random.Random(seed)
    for row in range(3):
        for col in range(3 if row < 2 or full else 2):
            cx, cy = x + col * cell, floor - (row + 1) * 21
            pen.box(cx + 1, cy + 1, cell - 2, 20, rng.choice(("marigold", "shade", "shade", "teal")), rx=2)


def archive(pen, x, y, bays, bay_w, h):
    """Lit vaulted rooms of squared-off records."""
    floor = y + h
    for i in range(bays):
        bx = x + i * bay_w
        arch = f"M{bx} {floor}V{y + 26}Q{bx + bay_w / 2} {y - 22} {bx + bay_w} {y + 26}V{floor}Z"
        pen.shape(arch, "night")
        pen.line(arch, "shade", 4)
        glow = pen.s.gradient(f"vault{i}", [(0, "marigold", .3), (1, "marigold", 0)])
        pen.shape(arch, glow)
        pen.line(f"M{bx + bay_w / 2} {y + 2}v10", "cream", 1.5)
        pen.dot(bx + bay_w / 2, y + 15, 4.5, "marigold" if pen.night else "cream")
        crates(pen, bx + 6, floor, (bay_w - 12) / 3, i % 2 == 0, SEED + i)
    pen.box(x - 10, floor, bays * bay_w + 20, 10, "shade")


def valve(pen, x, y):
    """Gate valve with a hand wheel, and a gauge for what the flow costs."""
    pen.shape(f"M{x - 20} {y - 16}L{x + 20} {y + 16}V{y - 16}L{x - 20} {y + 16}Z", "plum" if pen.night else "shade",
              extra=f' stroke="{pen.c["night"]}" stroke-width="3" stroke-linejoin="round"')
    pen.line(f"M{x} {y}V{y - 36}", "cream", 5)
    pen.line(f"M{x - 20} {y - 36}H{x + 20}", "coral", 7)
    for dx in (-20, 0, 20):
        pen.dot(x + dx, y - 36, 5, "shade")
    gx, gy = x + 50, y - 36
    pen.line(f"M{gx} {y - 6}V{gy}", "night", 5)
    pen.dot(gx, gy, 19, "night")
    pen.dot(gx, gy, 15, "cream")
    pen.line(f"M{gx - 10} {gy + 3}a10 10 0 0 1 20 0", "teal", 4)
    pen.line(f"M{gx} {gy + 3}l-7 -7", "night", 2.5)
    pen.dot(gx, gy + 3, 2.5, "night")


def pump(pen, x, y):
    pen.shape(f"M{x - 22} {y + 34}H{x + 22}L{x + 11} {y + 14}H{x - 11}Z", "night")
    pen.dot(x, y, 28, "night")
    pen.dot(x, y, 23, "plum" if pen.night else "shade")
    vane = "cream" if pen.night else "night"
    pen.open(f"translate({x:g} {y:g})")
    pen.open(cls="spin")
    for dx, dy in ((0, -1), (.87, .5), (-.87, .5)):
        pen.line(f"M0 0q{11 * dx - 8 * dy:g} {11 * dy + 8 * dx:g} {18 * dx:g} {18 * dy:g}", vane, 6)
    pen.close()
    pen.close()
    pen.dot(x, y, 5, "cream")


# ---------------------------------------------------------------- data on the move

def along(points, distance):
    """The point that far along a path of straight, upright or level runs."""
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        run = abs(bx - ax) + abs(by - ay)
        if distance <= run:
            return ax + (bx - ax) * distance / run, ay + (by - ay) * distance / run
        distance -= run
    return points[-1]


def answer(pen, spec, room):
    """What lights up when a packet reaches a room."""
    x0, ground, k = spec["x0"], spec["ground"], spec["k"]
    cx, cy = ((188, -62), (428, -192), (502, -56))[room]
    glow = pen.s.gradient(f"answer{room}", [(0, "live", .95), (.5, "live", .5), (1, "live", 0)], "radial")
    pen.open(cls=f"a{room}")
    pen.open(f"translate({x0:g} {ground:g}) scale({k:g})")
    pen.dot(cx, cy, 88, glow)
    if room == 0:
        pen.shape("M164 -41q13 -18 24 -5q11 -13 24 5Z", "live")
    elif room == 1:
        pen.box(407, -203, 26, 20, "live", rx=2)
        pen.line("M413 -196h13M413 -190h9", "night", 2)
    else:
        pen.box(479, -55, 19, 19, "live", rx=3)
    pen.close()
    pen.close()


def packets(pen, spec, trunk, parked):
    """Three packets share the trunk, then each turns off into its own room."""
    x0, ground, k = spec["x0"], spec["ground"], spec["k"]
    riser = x0 + RISER_X * k
    routes = []
    for floor, door, rise in ((3, 188, -32), (-142, 478, -150), (3, 494, -40)):
        routes.append(trunk + [(riser, ground + floor * k), (x0 + door * k, ground + floor * k),
                               (x0 + door * k, ground + rise * k)])
    runs = [[abs(b[0] - a[0]) + abs(b[1] - a[1]) for a, b in zip(r, r[1:])] for r in routes]
    longest = max(sum(r) for r in runs)
    css = []
    for i, (route, run) in enumerate(zip(routes, runs)):
        end = 76 * sum(run) / longest
        done, stops = 0, []
        for (x, y), step in zip(route, [0] + run):
            done += step
            stops.append(f"{end * done / sum(run):.2f}%{{transform:translate({x:.1f}px,{y:.1f}px);opacity:1}}")
        last = f"transform:translate({route[-1][0]:.1f}px,{route[-1][1]:.1f}px);opacity:0"
        px, py = along(route, parked[i])
        timing = f"{CYCLE}s linear {-i * CYCLE / 3:g}s infinite"
        css.append(
            f".p{i}{{transform:translate({px:.1f}px,{py:.1f}px);animation:p{i} {timing}}}"
            f"@keyframes p{i}{{{''.join(stops)}{end + 4:.2f}%,100%{{{last}}}}}"
            f".a{i}{{opacity:0;animation:a{i} {timing}}}"
            f"@keyframes a{i}{{0%,{end - 3:.2f}%{{opacity:0}}{end + 3:.2f}%{{opacity:1}}"
            f"{end + 9:.2f}%{{opacity:.8}}{end + 22:.2f}%,100%{{opacity:0}}}}")
    pen.s.style("".join(css))
    for i in range(3):
        answer(pen, spec, i)
    halo = pen.s.gradient("packet", [(0, "live", .9), (.45, "live", .45), (1, "live", 0)], "radial")
    for i in range(3):
        pen.open(cls=f"p{i}")
        pen.dot(0, 0, 36, halo)
        pen.box(-21, -18, 42, 36, "live", rx=11)
        pen.line("M-10 -6H10M-10 5H5", "night", 4.5)
        pen.close()


# ---------------------------------------------------------------- lettering

def plate(pen, cx, cy, words, size):
    """A plain sign, the one calm seat for every label."""
    w = measure(words, size, "bold") + size * 1.1
    h = size * 1.55
    fill, ink = ("wall", "cream") if pen.night else ("cream", "night")
    pen.box(cx - w / 2, cy - h / 2, w, h, fill, rx=5)
    pen.s.text(cx, cy + size * .35, words, size, "bold", ink, "middle", on=fill)


def room_signs(pen, spec):
    def at(x, y):
        return spec["x0"] + x * spec["k"], spec["ground"] + y * spec["k"]
    for x, y, words in ((124, -262, "Grounded retrieval"), (422, -266, "Private LLM apps"),
                        (364, -103, "Safe agents")):
        plate(pen, *at(x, y), words, spec["label"])


def name_line(pen, x, y, words, size):
    """Screen-print lettering: an offset second colour under the first."""
    sheet = pen.s
    colour, under, seat = ("cream", "night", "sky_top") if pen.night else ("night", "cream", "sky_top")
    sheet.text(x, y, words, size, "display", colour, on=seat)
    top = sheet.body.pop()
    offset = max(3, round(size * .045))
    pen.open(f"translate({offset} {offset})")
    pen.add(top.replace(f'fill="{pen.c[colour]}"', f'fill="{pen.c[under]}"'))
    pen.close()
    pen.add(top)


def name_block(pen, x, size, first, gap, role_size, role_y):
    name_line(pen, x, first, "Jagadeesh", size)
    name_line(pen, x, first + gap, "Thiruveedula", size)
    words = "Forward Deployed AI Architect"
    fill, ink = ("wall", "cream") if pen.night else ("night", "cream")
    w = measure(words, role_size, "bold") + 36
    top = role_y - role_size * 1.12
    h = role_size * 1.62
    pen.shape(f"M{x} {top}h{w}l-14 {h / 2}l14 {h / 2}h{-w}Z", fill)
    pen.s.text(x + 14, role_y, words, role_size, "bold", ink, on=fill)


def dimension(pen, y, size):
    half = measure(SPAN, size, "bold") / 2 + 12
    mid, w = pen.s.w / 2, pen.s.w
    pen.box(mid - half, y - size, half * 2, size * 1.8, "strata5", rx=5)
    if mid - half > 40:
        pen.line(f"M24 {y}H{mid - half - 6}M{mid + half + 6} {y}H{w - 24}", "pink", 2)
        pen.line(f"M24 {y - 10}v20M{w - 24} {y - 10}v20", "pink", 3)
    else:
        pen.line(f"M24 {y - size - 9}H{w - 24}M24 {y - size - 17}v16M{w - 24} {y - size - 17}v16",
                 "pink", 2.5)
    pen.s.text(mid, y + size * .32, SPAN, size, "bold", "cream", "middle", on="strata5")


# ---------------------------------------------------------------- composition

def wide(pen):
    spec = LAYOUTS["wide"]
    ground, x0, k = spec["ground"], spec["x0"], spec["k"]
    sky(pen, ground)
    heavens(pen, 850, 270, 232, ((60, 300, 1.0), (430, 66, .8), (640, 120, .55)), 330)
    city(pen, ground, (60, 140), (26, 82))
    crane(pen, 1176, 40, 250, ground, 190)
    name_block(pen, 40, 102, 122, 100, 31, 286)
    building(pen, spec)
    street(pen, ground)
    tree(pen, 66, ground, 1.15)
    streetlamp(pen, 132, ground)
    architect(pen, 478, ground)
    underground_wide(pen, spec)
    room_signs(pen, spec)


def underground_wide(pen, spec):
    g, riser = spec["ground"], spec["x0"] + RISER_X * spec["k"]
    strata(pen, g + 16, (0, 52, 110, 170, 220))
    piles(pen, spec, (8, 118, 222, 320, 548), g + 244)
    feed, main = g + 72, g + 180
    for d in (f"M-10 {feed}H280V{g + 80}", f"M374 {main - 14}H392V{main}H{riser}V{g - 8}",
              f"M{riser} {g + 146}H892"):
        tube(pen, d)
    trunk = [(-40, feed), (280, feed), (280, main - 14), (392, main - 14), (392, main), (riser, main)]
    packets(pen, spec, trunk, (130, 660, 1090))
    labels = tank(pen, 214, g + 76, 160, 132)
    valve(pen, 436, main)
    pump(pen, 614, main)
    archive(pen, 888, g + 66, 3, 92, 108)
    for x, y, words in labels:
        plate(pen, x, y, words, 18)
    plate(pen, 104, feed - 40, "1B+ records a day", spec["tag"])
    plate(pen, 448, main + 38, "cost control", spec["tag"])
    plate(pen, 1026, g + 210, "500 TB under HIPAA", spec["tag"])
    dimension(pen, spec["h"] - 30, spec["span"])


def narrow(pen):
    spec = LAYOUTS["narrow"]
    ground = spec["ground"]
    sky(pen, ground)
    heavens(pen, 330, 480, 222, ((390, 58, .7), (40, 320, .65)), 460)
    city(pen, ground, (270, 400), (170, 320))
    name_block(pen, 30, 100, 112, 96, 29, 266)
    crane(pen, 582, 292, 170, ground, 120)
    building(pen, spec)
    street(pen, ground)
    underground_narrow(pen, spec)
    room_signs(pen, spec)


def underground_narrow(pen, spec):
    g, riser = spec["ground"], spec["x0"] + RISER_X * spec["k"]
    strata(pen, g + 16, (0, 66, 140, 220, 318))
    piles(pen, spec, (8, 122, 548), g + 326)
    feed, main = g + 68, g + 282
    for d in (f"M-10 {feed}H147V{g + 92}", f"M147 {g + 236}V{main}H{riser}V{g - 8}",
              f"M{riser} {g + 168}H336"):
        tube(pen, d)
    trunk = [(-40, feed), (147, feed), (147, main), (riser, main)]
    packets(pen, spec, trunk, (80, 390, 650))
    labels = tank(pen, 72, g + 92, 150, 144)
    valve(pen, 202, main)
    archive(pen, 332, g + 84, 3, 80, 112)
    for x, y, words in labels:
        plate(pen, x, y, words, 20)
    plate(pen, 118, feed - 46, "1B+ records a day", spec["tag"])
    plate(pen, 205, main + 40, "cost control", spec["tag"])
    plate(pen, 452, g + 232, "500 TB under HIPAA", spec["tag"])
    dimension(pen, spec["h"] - 30, spec["span"])


def draw(theme, layout):
    sheet = Sheet("section", theme, layout, LAYOUTS[layout]["h"], TITLE, DESC)
    setup(sheet)
    pen = Pen(sheet)
    pen.add('<g clip-path="url(#frame)">')
    (wide if layout == "wide" else narrow)(pen)
    pen.close()
    return sheet


if __name__ == "__main__":
    build(draw)
