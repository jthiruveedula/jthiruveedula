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
PIPE = 19
LAYOUTS = {
    "wide": dict(h=800, ground=500, x0=542, k=1.12, label=21, tag=20, span=24),
    "narrow": dict(h=1100, ground=700, x0=20, k=1.0, label=23, tag=22, span=23),
}
BOOKS = ("coral", "marigold", "pink", "cream", "blue", "plum")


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
    sheet.style(
        ".flow{fill:none;stroke-dasharray:12 12;animation:flow 1.6s linear infinite}"
        "@keyframes flow{to{stroke-dashoffset:-48}}"
        ".drift{animation:drift 38s ease-in-out infinite alternate}"
        "@keyframes drift{to{transform:translateX(34px)}}"
        ".blink{animation:blink 9s steps(1) infinite}"
        "@keyframes blink{45%,70%{opacity:.15}}")


def sky(pen, ground):
    sheet = pen.s
    fill = sheet.gradient("sky", [(0, "sky_top", 1), (.55, "sky_mid", 1), (1, "sky_low", 1)])
    pen.box(0, 0, sheet.w, ground, fill)


def cloud(pen, x, y, k, op):
    pen.shape(f"M{x} {y}a{16 * k} {16 * k} 0 0 1 {24 * k} {-15 * k}a{25 * k} {25 * k} 0 0 1 "
              f"{46 * k} {-4 * k}a{19 * k} {19 * k} 0 0 1 {31 * k} {9 * k}a{11 * k} {11 * k} 0 0 1 "
              f"{14 * k} {10 * k}Z", "cloud", op)


def heavens(pen, sun_x, sun_y, r, clouds, star_floor):
    """A striped late sun by day; moon, stars and a warm halo by night."""
    sheet = pen.s
    if pen.night:
        rng = random.Random(SEED)
        for _ in range(sheet.w // 9):
            pen.dot(rng.randrange(8, sheet.w - 8), rng.randrange(8, star_floor),
                    rng.choice((.8, 1.1, 1.6)), "cream", rng.choice((.35, .6, .9)))
        glow = sheet.gradient("halo", [(0, "coral", .7), (.55, "pink", .28), (1, "pink", 0)], "radial")
        pen.dot(sun_x, sun_y + 60, r * 2.1, glow)
        mx, my = sheet.w - 74, 74
        pen.dot(mx, my, 62, "sun", .12)
        pen.dot(mx, my, 34, "sun")
        pen.dot(mx - 9, my - 7, 8, "marigold", .35)
        pen.dot(mx + 11, my + 10, 5, "marigold", .35)
    else:
        pen.dot(sun_x, sun_y, r + 34, "sun", .22)
        pen.dot(sun_x, sun_y, r, "sun")
        for i in range(7):
            pen.box(sun_x - r - 4, sun_y - 6 + i * 26, 2 * r + 8, 2 + i * 1.5, "sky_low", .85)
    pen.open(cls="drift")
    for x, y, k in clouds:
        cloud(pen, x, y, k, .55 if pen.night else .9)
    pen.close()


def birds(pen, flock):
    for x, y, k in flock:
        pen.line(f"M{x - 11 * k} {y - 3 * k}q{6 * k} {-6 * k} {11 * k} {3 * k}"
                 f"q{5 * k} {-9 * k} {11 * k} {-3 * k}", "cream" if pen.night else "night", 2)


def skyline(pen, ground, colour, seed, heights, lit):
    """One layer of city blocks, each with a shaded side and a few windows."""
    rng = random.Random(seed)
    x = -10
    while x < pen.s.w:
        w, h = rng.randrange(36, 78), rng.randrange(*heights)
        top = ground - h
        cap = rng.randrange(4)
        pen.box(x, top, w, h, colour)
        pen.box(x + w * .68, top, w * .32, h, "night", .16)
        if cap == 0:
            pen.shape(f"M{x} {top}L{x + w / 2} {top - 20}L{x + w} {top}Z", colour)
        elif cap == 1:
            pen.box(x + w * .2, top - 12, w * .35, 12, colour)
            pen.line(f"M{x + w * .37} {top - 12}v-16", colour, 2)
        elif cap == 2:
            pen.shape(f"M{x} {top}a{w / 2} {w / 4} 0 0 1 {w} 0Z", colour)
        for wy in range(int(top) + 12, ground - 16, 17):
            for wx in range(x + 8, x + w - 10, 13):
                if rng.random() < lit:
                    blink = ' class="blink"' if rng.random() < .02 else ""
                    pen.box(wx, wy, 5, 8, "window" if pen.night else "cream",
                            .9 if pen.night else .55, extra=blink)
        x += w + rng.randrange(-4, 14)


def city(pen, ground, far, near):
    skyline(pen, ground, "far", SEED + 1, far, .16 if pen.night else .1)
    skyline(pen, ground, "hill", SEED + 5, near, .24 if pen.night else .12)


def crane(pen, mast, top, reach, ground):
    """Tower crane behind the building, lowering one more crate."""
    ink = "marigold" if pen.night else "coral"
    pen.line(f"M{mast - 7} {ground}V{top}M{mast + 7} {ground}V{top}", ink, 3)
    lattice = "".join(f"M{mast - 7} {y}l14 18l-14 18" for y in range(top, ground - 36, 36))
    pen.line(lattice, ink, 1.5)
    pen.line(f"M{mast - reach} {top}H{mast + 14}M{mast - reach} {top + 10}H{mast}", ink, 3)
    pen.line("".join(f"M{x} {top + 10}l10 -10l10 10" for x in range(mast - reach, mast - 20, 20)), ink, 1.5)
    pen.line(f"M{mast} {top - 26}L{mast - reach * .7} {top}M{mast} {top - 26}V{top}", ink, 1.5)
    hook = mast - reach + 24
    pen.line(f"M{hook} {top + 10}v30l-11 9m11 -9l11 9", "cream" if pen.night else "night", 1.5)
    pen.box(hook - 13, top + 49, 26, 18, "teal")
    pen.box(hook + 3, top + 49, 10, 18, "night", .25)


# ---------------------------------------------------------------- the building

def lamp(pen, x, y, drop, spread):
    """A hanging shade and the pool of light under it."""
    name = f"beam{int(x)}{int(-y)}"
    beam = pen.s.gradient(name, [(0, "marigold", .75 if pen.night else .45), (1, "marigold", 0)])
    pen.shape(f"M{x - 7} {y}L{x - spread} {y + drop}H{x + spread}L{x + 7} {y}Z", beam)
    pen.line(f"M{x} {y - 22}V{y - 8}", "night", 2)
    pen.shape(f"M{x - 12} {y}a12 11 0 0 1 24 0Z", "coral")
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
    pen.box(x - 2, board, w + 4, 5, "shade" if not pen.night else "marigold")


def library(pen):
    """Barrel-vaulted stacks: the cited book, the thread back to it, and a reader."""
    pen.shape("M10 0V-268Q124 -392 238 -268V0Z", "teal")
    pen.shape("M10 0V-268Q34 -294 56 -307V0Z", "night", .2)
    pen.line("M24 -268Q124 -370 224 -268", "cream", 1.5, .45)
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
    pen.person(128, -1, "coral", seated=True, reach=(168, -44))
    pen.line("M118 0v-36M118 -14h18v14", "night", 2)
    # the cited book and its thread
    pen.box(56, -122, 11, 28, "marigold")
    pen.line("M63 -112C100 -86 130 -108 184 -48", "cream", 2.5, 1, ' stroke-dasharray="1 7"')
    pen.dot(63, -112, 4.5, "cream")
    pen.cat(196, -134, "cream")
    pen.person(152, -134, "marigold", reach=(166, -166), size=.9)


def vault_room(pen):
    """Private apps: a shut vault door, one operator, the model racked and locked."""
    pen.box(286, -286, 260, 140, "plum")
    pen.box(286, -286, 260, 16, "night", .25)
    lamp(pen, 405, -246, 100, 56)
    pen.dot(328, -189, 41, "night", .35)
    pen.dot(325, -192, 39, "marigold")
    pen.shape("M325 -231a39 39 0 0 1 0 78a50 50 0 0 0 0 -78Z", "coral")
    pen.dot(325, -192, 28, "shade")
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
    pen.box(465, -188, 26, 20, "marigold", rx=3)
    pen.dot(478, -179, 3.5, "night")
    pen.box(514, -226, 26, 72, "shade")
    pen.line("".join(f"M514 {y}h26" for y in range(-216, -156, 9)), "night", 2, .6)


def arm(pen):
    """The agent's arm, working on a bench behind the gate."""
    pen.box(478, -36, 66, 7, "cream")
    pen.line("M485 -29V0M537 -29V0", "night", 4)
    pen.box(506, -46, 24, 11, "night")
    pen.line("M518 -46L528 -78L497 -68", "coral", 9)
    pen.dot(518, -46, 6, "marigold")
    pen.dot(528, -78, 7, "marigold")
    pen.line("M497 -68l-9 7M497 -68l-3 13", "cream", 3)
    pen.box(482, -50, 13, 14, "teal")


def workshop(pen):
    """Safe agents: allowed tools on a board, a latched gate, a hand on the lever."""
    pen.box(286, -136, 260, 136, "blue")
    pen.box(286, -136, 260, 15, "night", .25)
    lamp(pen, 512, -106, 72, 30)
    pen.box(426, -122, 62, 36, "marigold", rx=3)
    pen.line("M438 -116v24m-5 -24v7a5 5 0 0 0 10 0v-7", "night", 3)
    pen.line("M450 -115h15v7h-15ZM457 -108v16", "night", 3)
    pen.line("M476 -92v-12M472 -104h8v-12h-8Z", "night", 3)
    arm(pen)
    bars = "".join(f"M{x} -6V-60" for x in range(428, 468, 10))
    pen.line(bars, "cream", 3)
    pen.line("M418 0V-66M468 0V-66", "night", 5)
    pen.line("M418 -58H468M418 -10H468M418 -10L468 -58", "marigold", 5)
    pen.dot(418, -70, 5.5, "coral")
    pen.box(380, -24, 24, 24, "night", rx=3)
    pen.line("M392 -24L401 -45", "cream", 5)
    pen.line("M403 -10H418", "cream", 2, 1, ' stroke-dasharray="4 4"')
    pen.person(360, -1, "pink", reach=(399, -43))
    pen.dot(402, -47, 6, "coral")
    pen.line("M304 0v-22h24v22", "cream", 3)
    pen.line("M316 -22q-12 -20 -4 -34M316 -22q10 -16 18 -22", "leaf", 5)


def roofs(pen, stone):
    tile = "plum" if pen.night else "coral"
    pen.shape("M-8 -266Q124 -418 256 -266H240Q124 -386 8 -266Z", tile)
    pen.line("M2 -276Q124 -400 246 -276", "pink" if pen.night else "cream", 2, .8)
    pen.shape("M-12 -270h24v10h-24Z", stone)
    for i in range(3):
        x = 288 + i * 90
        pen.shape(f"M{x} -296V-346L{x + 90} -296Z", tile)
        pen.shape(f"M{x + 6} -302V-336L{x + 34} -320V-302Z", "glass", 1 if pen.night else .9)
        pen.line(f"M{x + 6} -318h28M{x + 20} -327v25", "night", 1.5, .5)
        pen.line(f"M{x} -346L{x + 90} -296", "pink" if pen.night else "cream", 2, .8)


def riser_house(pen, stone):
    """The shaft that carries data from the ground up to every room."""
    pen.box(236, -330, 52, 330, "night")
    pen.box(230, -336, 64, 10, stone)
    pen.box(244, -362, 36, 26, "glass" if pen.night else "cream")
    pen.line("M256 -362v26M268 -362v26", "night", 2, .6)
    pen.shape("M236 -362L262 -386L288 -362Z", "marigold")
    pen.line("M262 -386v-20", stone, 2)
    pen.shape("M263 -406l22 6l-22 7Z", "coral")


def frame(pen):
    """Cut walls and slabs, with the far side wall seen in shade."""
    stone = "wall" if pen.night else "cream"
    edge = "pink" if pen.night else "coral"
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
    pen.line(d, "teal", PIPE - 6)
    pen.line(d, "live", 6, 1, ' class="flow"')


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
    pen.line(f"M{x} {ground}v{-44 * k}m0 {14 * k}l{-10 * k} {-12 * k}", "night", 5 * k)
    for dx, dy, r, colour in ((-15, -52, 19, "leaf"), (14, -56, 21, "leaf"), (0, -76, 24, "leaf"),
                              (8, -80, 15, "teal"), (-8, -60, 11, "teal")):
        pen.dot(x + dx * k, ground + dy * k, r * k, colour)


def laundry(pen, x1, x2, y, ground):
    pen.line(f"M{x1} {ground}V{y - 4}", "night", 4)
    pen.line(f"M{x1} {y}Q{(x1 + x2) / 2} {y + 16} {x2} {y}", "night", 1.5)
    step = (x2 - x1) / 4
    for i, colour in enumerate(("coral", "cream", "marigold")):
        x = x1 + step * (i + .55)
        top = y + (6, 8, 6)[i]
        pen.shape(f"M{x} {top}h20l5 8l-5 3v17h-20v-17l-5 -3Z", colour)


def cyclist(pen, x, ground):
    y = ground - 13
    wheel = "cream" if pen.night else "night"
    for wx in (x, x + 40):
        pen.line(f"M{wx - 12} {y}a12 12 0 1 0 24 0a12 12 0 1 0 -24 0", wheel, 2.5)
    pen.line(f"M{x} {y}L{x + 14} {y - 16}H{x + 33}L{x + 20} {y}H{x}M{x + 33} {y - 16}L{x + 40} {y}"
             f"M{x + 33} {y - 16}l-2 -8h8", "coral", 3)
    pen.line(f"M{x + 15} {y - 19}L{x + 24} {y - 9}L{x + 20} {y}", "night", 4.5)
    pen.line(f"M{x + 15} {y - 20}L{x + 24} {y - 36}", "teal", 10)
    pen.line(f"M{x + 23} {y - 33}L{x + 35} {y - 23}", "teal", 4)
    pen.dot(x + 27, y - 45, 6, "pink")
    pen.shape(f"M{x + 20} {y - 46}a7 8 0 0 1 14 -2Z", "marigold")


def architect(pen, x, ground):
    """Arriving on site, drawing tube on the back."""
    pen.person(x, ground, "marigold", size=1.25)
    pen.line(f"M{x - 13} {ground - 22}L{x + 3} {ground - 48}", "coral", 8)


def streetlamp(pen, x, ground):
    if pen.night:
        pool = pen.s.gradient("street", [(0, "marigold", .7), (1, "marigold", 0)], "radial")
        pen.dot(x + 14, ground - 86, 46, pool)
    pen.line(f"M{x} {ground}V{ground - 86}q0 -12 14 -10", "night", 4)
    pen.shape(f"M{x + 7} {ground - 94}h16l-3 10h-10Z", "window" if pen.night else "cream")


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
    pen.line(d, "pink", 1.2, .3)
    for _ in range(w // 26):
        x, y = rng.randrange(0, w), top + rng.randrange(14, 46)
        pen.shape(f"M{x} {y}q4 -5 9 -1q-2 6 -9 1Z", "cream", .16)


def strata(pen, ground, tops):
    for i, (depth, colour) in enumerate(zip(tops, ("strata1", "strata2", "strata3", "strata4", "strata5"))):
        band(pen, ground + depth, colour, SEED + i)


def ammonite(pen, x, y):
    d = f"M{x} {y}"
    for i, r in enumerate((3, 6, 9, 13, 17)):
        d += f"a{r} {r} 0 0 1 {r * 2 if i % 2 == 0 else -r * 2} 0"
    pen.line(d, "pink", 3, .7)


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
    pen.shape(f"M{x - 8} {y}Q{x + w / 2} {y - 40} {x + w + 8} {y}Z", "marigold")
    pen.box(x + w / 2 - 7, y - 30, 14, 10, "coral")
    pen.box(x - 6, y, w + 12, h + 6, "cream", rx=4)
    for i, colour in enumerate(("coral", "blue", "teal")):
        top = y + third * i
        pen.box(x, top, w, third, colour)
        q = w / 4
        pen.line(f"M{x} {top}q{q / 2} -7 {q} 0t{q} 0t{q} 0t{q} 0", "cream", 2.5)
        rng = random.Random(SEED + i)
        for n in range(int(w / 13)):
            gx = x + 9 + n * 13
            if abs(gx - x - w / 2) > 40:
                jitter = rng.randrange(-9, 10) if i == 0 else (n % 2) * 5 - 2 if i == 1 else 0
                pen.dot(gx, top + third / 2 + jitter, 4 - i * .7, "cream", .85)
    pen.box(x + w * .82, y, w * .18, h, "night", .18)
    pen.box(x - 14, y + h + 6, w + 28, 10, "night")
    return [(x + w / 2, y + third * i + third / 2 + 1, name)
            for i, name in enumerate(("raw", "clean", "served"))]


def crates(pen, x, floor, cell, full, seed):
    rng = random.Random(seed)
    for row in range(3):
        for col in range(3 if row < 2 or full else 2):
            cx, cy = x + col * cell, floor - (row + 1) * 21
            pen.box(cx + 1, cy + 1, cell - 2, 20, rng.choice(("coral", "marigold", "teal", "blue", "pink")), rx=2)
            pen.box(cx + cell * .3, cy + 7, cell * .4, 6, "cream")


def archive(pen, x, y, bays, bay_w, h):
    """Lit vaulted rooms of squared-off records."""
    floor = y + h
    for i in range(bays):
        bx = x + i * bay_w
        arch = f"M{bx} {floor}V{y + 26}Q{bx + bay_w / 2} {y - 22} {bx + bay_w} {y + 26}V{floor}Z"
        pen.shape(arch, "night")
        pen.line(arch, "cream", 4)
        glow = pen.s.gradient(f"vault{i}", [(0, "marigold", .65), (1, "marigold", 0)])
        pen.shape(arch, glow)
        pen.line(f"M{bx + bay_w / 2} {y + 2}v10", "cream", 1.5)
        pen.dot(bx + bay_w / 2, y + 15, 4.5, "window" if pen.night else "cream")
        crates(pen, bx + 6, floor, (bay_w - 12) / 3, i % 2 == 0, SEED + i)
    pen.box(x - 10, floor, bays * bay_w + 20, 10, "cream")


def valve(pen, x, y):
    """Gate valve with a hand wheel, and a gauge for what the flow costs."""
    pen.shape(f"M{x - 20} {y - 16}L{x + 20} {y + 16}V{y - 16}L{x - 20} {y + 16}Z", "coral",
              extra=f' stroke="{pen.c["night"]}" stroke-width="3" stroke-linejoin="round"')
    pen.line(f"M{x} {y}V{y - 36}", "cream", 5)
    pen.line(f"M{x - 20} {y - 36}H{x + 20}", "marigold", 7)
    for dx in (-20, 0, 20):
        pen.dot(x + dx, y - 36, 5, "coral")
    gx, gy = x + 50, y - 36
    pen.line(f"M{gx} {y - 6}V{gy}", "night", 5)
    pen.dot(gx, gy, 19, "night")
    pen.dot(gx, gy, 15, "cream")
    pen.line(f"M{gx - 10} {gy + 3}a10 10 0 0 1 20 0", "teal", 4)
    pen.line(f"M{gx} {gy + 3}l-7 -7", "night", 2.5)
    pen.dot(gx, gy + 3, 2.5, "night")


def pump(pen, x, y):
    pen.shape(f"M{x - 22} {y + 32}H{x + 22}L{x + 11} {y + 12}H{x - 11}Z", "night")
    pen.dot(x, y, 24, "night")
    pen.dot(x, y, 19, "marigold")
    for dx, dy in ((0, -1), (.87, .5), (-.87, .5)):
        pen.line(f"M{x} {y}q{9 * dx - 7 * dy:g} {9 * dy + 7 * dx:g} {15 * dx:g} {15 * dy:g}", "night", 4)
    pen.dot(x, y, 5, "cream")


def tunnel(pen, x, floor, w):
    """A service gallery cut into the rock."""
    pen.shape(f"M{x} {floor + 5}V{floor - 34}q0 -26 30 -26h{w - 60}q30 0 30 26V{floor + 5}Z", "night", .7)
    pen.line(f"M{x} {floor + 5}V{floor - 34}q0 -26 30 -26h{w - 60}q30 0 30 26V{floor + 5}", "shade", 3, .8)


def miner(pen, x, floor):
    """Somebody on the night shift with a head torch, checking the pipes."""
    beam = pen.s.gradient("torch", [(0, "cream", .55), (1, "cream", 0)], x1=0, y1=0, x2=1, y2=0)
    pen.shape(f"M{x + 7} {floor - 40}l52 -12v34Z", beam)
    pen.person(x, floor, "marigold", reach=(x + 16, floor - 24))
    pen.shape(f"M{x - 6} {floor - 44}a7 8 0 0 1 14 0Z", "coral")
    pen.line(f"M{x - 26} {floor + 1}h52", "cream", 3)


# ---------------------------------------------------------------- lettering

def plate(pen, cx, cy, words, size, fill="cream", ink="night"):
    """An enamel sign, the one calm seat for every label."""
    w = measure(words, size, "bold") + size * 1.1
    h = size * 1.55
    pen.box(cx - w / 2 + 3, cy - h / 2 + 3, w, h, "night", .4, rx=5)
    pen.box(cx - w / 2, cy - h / 2, w, h, fill, rx=5)
    pen.s.text(cx, cy + size * .35, words, size, "bold", ink, "middle", on=fill)


def room_signs(pen, spec):
    def at(x, y):
        return spec["x0"] + x * spec["k"], spec["ground"] + y * spec["k"]
    for x, y, words in ((124, -262, "Grounded retrieval"), (422, -266, "Private LLM apps"),
                        (352, -112, "Safe agents")):
        plate(pen, *at(x, y), words, spec["label"])


def name_line(pen, x, y, words, size):
    """Screen-print lettering: an offset second colour under the first."""
    sheet = pen.s
    colour, under, seat = ("cream", "coral", "sky_top") if pen.night else ("night", "cream", "sky_top")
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
    fill, ink = ("marigold", "night") if pen.night else ("night", "cream")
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
        pen.line(f"M24 {y}H{mid - half - 6}M{mid + half + 6} {y}H{w - 24}", "marigold", 2)
        pen.line(f"M24 {y - 10}v20M{w - 24} {y - 10}v20", "marigold", 3)
    else:
        pen.line(f"M24 {y - size - 9}H{w - 24}M24 {y - size - 17}v16M{w - 24} {y - size - 17}v16",
                 "marigold", 2.5)
    pen.s.text(mid, y + size * .32, SPAN, size, "bold", "cream", "middle", on="strata5")


# ---------------------------------------------------------------- composition

def wide(pen):
    spec = LAYOUTS["wide"]
    ground, x0, k = spec["ground"], spec["x0"], spec["k"]
    sky(pen, ground)
    heavens(pen, 850, 270, 232, ((60, 300, 1.0), (430, 66, .8), (640, 120, .55)), 330)
    birds(pen, ((588, 176, 1.1), (622, 158, .8), (556, 150, .65)))
    city(pen, ground, (60, 140), (26, 82))
    crane(pen, 1176, 40, 250, ground)
    name_block(pen, 40, 102, 122, 100, 31, 286)
    building(pen, spec)
    street(pen, ground)
    tree(pen, 66, ground, 1.15)
    streetlamp(pen, 132, ground)
    cyclist(pen, 190, ground)
    tree(pen, 300, ground, .8)
    pen.cat(338, ground, "marigold" if pen.night else "night")
    laundry(pen, 392, x0, ground - 90, ground)
    architect(pen, 478, ground)
    underground_wide(pen, spec)
    room_signs(pen, spec)


def underground_wide(pen, spec):
    g, riser = spec["ground"], spec["x0"] + RISER_X * spec["k"]
    strata(pen, g + 16, (0, 52, 110, 170, 220))
    ammonite(pen, 62, g + 190)
    ammonite(pen, 420, g + 100)
    piles(pen, spec, (8, 118, 222, 320, 548), g + 244)
    feed, main = g + 72, g + 180
    for d in (f"M-10 {feed}H222V{g + 80}", f"M316 {main - 14}H350V{main}H{riser}V{g - 8}",
              f"M{riser} {g + 146}H892"):
        tube(pen, d)
    labels = tank(pen, 156, g + 76, 160, 132)
    valve(pen, 436, main)
    pump(pen, 614, main)
    tunnel(pen, 668, g + 134, 150)
    miner(pen, 706, g + 134)
    archive(pen, 888, g + 66, 3, 92, 108)
    for x, y, words in labels:
        plate(pen, x, y, words, 18)
    plate(pen, 90, feed - 30, "1B+ records a day", spec["tag"], "marigold")
    plate(pen, 448, main + 38, "cost control", spec["tag"])
    plate(pen, 1026, g + 210, "500 TB under HIPAA", spec["tag"])
    dimension(pen, spec["h"] - 30, spec["span"])


def narrow(pen):
    spec = LAYOUTS["narrow"]
    ground = spec["ground"]
    sky(pen, ground)
    heavens(pen, 330, 480, 222, ((390, 58, .7), (40, 320, .65)), 460)
    birds(pen, ((520, 318, 1.0), (490, 334, .7)) if pen.night else ((530, 52, 1.0), (500, 70, .7)))
    city(pen, ground, (270, 400), (170, 320))
    name_block(pen, 30, 100, 112, 96, 29, 266)
    crane(pen, 582, 300, 150, ground)
    building(pen, spec)
    street(pen, ground)
    underground_narrow(pen, spec)
    room_signs(pen, spec)


def underground_narrow(pen, spec):
    g, riser = spec["ground"], spec["x0"] + RISER_X * spec["k"]
    strata(pen, g + 16, (0, 66, 140, 220, 318))
    ammonite(pen, 62, g + 322)
    piles(pen, spec, (8, 122, 548), g + 326)
    feed, main = g + 68, g + 282
    for d in (f"M-10 {feed}H112V{g + 92}", f"M112 {g + 236}V{main}H{riser}V{g - 8}",
              f"M{riser} {g + 168}H336"):
        tube(pen, d)
    labels = tank(pen, 32, g + 92, 164, 144)
    valve(pen, 186, main)
    archive(pen, 332, g + 84, 3, 80, 112)
    tunnel(pen, 366, g + 312, 130)
    miner(pen, 396, g + 312)
    for x, y, words in labels:
        plate(pen, x, y, words, 20)
    plate(pen, 118, feed - 30, "1B+ records a day", spec["tag"], "marigold")
    plate(pen, 205, main + 38, "cost control", spec["tag"])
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
