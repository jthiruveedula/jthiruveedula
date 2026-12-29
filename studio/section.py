"""Hero sheet: one section through the AI building and the data works beneath it."""
from kit import MIN_SIZE, Sheet, build, measure

TITLE = "Jagadeesh Thiruveedula, Forward Deployed AI Architect"
DESC = (
    "Architectural cross-section. Above ground, a building with three rooms: a library for "
    "grounded retrieval, a vault room for private LLM apps and a workshop with a guarded gate "
    "for safe agents. Below ground, streams, tanks, a cost valve, a warehouse and piles in "
    "bedrock send data up a riser into the rooms. Eleven years of data engineering underneath."
)

CUT, OBJ, DET = 2.5, 1.5, 1
HEIGHTS = {"wide": 600, "narrow": 800}
SHAFT_X = 270  # riser, in building coordinates
BUILDING_W = 540
PIPE_OUTER = 11
BELOW_NARROW = 21  # underground lettering on phones
TANK_SIZE = {"wide": MIN_SIZE["wide"], "narrow": BELOW_NARROW}


class Pen:
    """Small drawing verbs over a Sheet, colored by theme."""

    def __init__(self, sheet):
        self.s, self.c = sheet, sheet.c

    def path(self, d, w=OBJ, stroke="ink", fill="none", extra=""):
        paint = self.c[fill] if fill in self.c else fill
        self.s.add(f'<path d="{d}" stroke="{self.c[stroke]}" stroke-width="{w}" fill="{paint}" '
                   f'stroke-linejoin="round" stroke-linecap="round"{extra}/>')

    def line(self, x1, y1, x2, y2, w=OBJ, stroke="ink", extra=""):
        self.path(f"M{x1:g} {y1:g}L{x2:g} {y2:g}", w, stroke, extra=extra)

    def rect(self, x, y, w, h, sw=OBJ, stroke="ink", fill="bg"):
        self.path(f"M{x:g} {y:g}h{w:g}v{h:g}h{-w:g}Z", sw, stroke, fill)

    def circle(self, x, y, r, w=OBJ, stroke="ink", fill="bg"):
        paint = self.c[fill] if fill in self.c else fill
        self.s.add(f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" stroke="{self.c[stroke]}" '
                   f'stroke-width="{w}" fill="{paint}"/>')

    def solid(self, d, w=CUT):
        """A cut solid: paper, hatching, then the heavy profile."""
        self.path(d, 0, fill="bg")
        self.path(d, w, fill="url(#hatch)")

    def block(self, x, y, w, h):
        self.solid(f"M{x:g} {y:g}h{w:g}v{h:g}h{-w:g}Z")

    def person(self, x, foot, facing=1, seated=False, reach=None):
        """A 40-unit figure; reach is the point a hand goes to."""
        hip = foot - (13 if seated else 17)
        neck = hip - 16
        self.circle(x, neck - 6, 5, OBJ, fill="ink")
        self.path(f"M{x:g} {neck:g}L{x - facing:g} {hip:g}", 4.5)
        if seated:
            self.path(f"M{x:g} {hip:g}h{11 * facing}v{foot - hip:g}", 2.5)
        else:
            self.path(f"M{x - 6:g} {foot:g}L{x - facing:g} {hip:g}L{x + 6:g} {foot:g}", 2.5)
        hand = reach or (x + 8 * facing, hip)
        self.path(f"M{x:g} {neck + 3:g}L{x + 7 * facing:g} {neck + 11:g}L{hand[0]:g} {hand[1]:g}", OBJ)


def setup(sheet):
    ink, amber = sheet.c["ink"], sheet.c["accent_fill"]
    sheet.defs.append(
        '<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" '
        f'patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="{ink}" '
        'stroke-width="1.1"/></pattern>')
    sheet.defs.append(
        '<pattern id="rock" width="11" height="11" patternUnits="userSpaceOnUse" '
        f'patternTransform="rotate(-45)"><line x1="0" y1="0" x2="0" y2="11" stroke="{sheet.c["line"]}" '
        'stroke-width="1.2"/></pattern>')
    sheet.style(f".flow{{fill:none;stroke:{amber};stroke-width:4;stroke-dasharray:11 7;"
                "animation:flow 2.4s linear infinite}"
                "@keyframes flow{to{stroke-dashoffset:-36}}")


def pipes(pen, runs):
    """Draw all casings first so junctions join cleanly, then the data inside them."""
    for d in runs:
        pen.path(d, PIPE_OUTER)
    for d in runs:
        pen.path(d, PIPE_OUTER - 3.4, stroke="bg")
    for d in runs:
        pen.s.add(f'<path class="flow" d="{d}"/>')


# ---------------------------------------------------------------- above ground

def shelves(pen, x, w, levels, seed):
    """Bookshelves: one board per level, filled left to right with uneven books."""
    for row, y in enumerate(levels):
        pen.line(x, y, x + w, y, OBJ)
        at, n = x + 3, seed + row * 7
        while at < x + w - 8:
            n = (n * 31 + 17) % 97
            bw, bh = 4 + n % 3, 15 + n % 9
            if n % 11 == 0:  # a leaning book
                pen.path(f"M{at:g} {y - 1:g}l7 {-bh + 3}l4 2l-7 {bh - 3}Z", DET)
                at += 13
            else:
                pen.rect(at, y - bh, bw, bh - 1, DET, fill="fill" if n % 4 == 0 else "bg")
                at += bw + 1.5


def library(pen, X, Y):
    # tall stack on the left wall, mezzanine stack on the right
    shelves(pen, X(16), 92, [Y(h) for h in (56, 92, 128, 164, 200)], 5)
    pen.line(X(16), Y(20), X(16), Y(228), OBJ)
    pen.line(X(108), Y(20), X(108), Y(228), OBJ)
    shelves(pen, X(140), 100, [Y(h) for h in (132, 168, 204)], 29)
    pen.rect(X(124), Y(126), 126, 8, OBJ, fill="ink")
    for x in range(124, 251, 18):
        pen.line(X(x), Y(126), X(x), Y(148), DET)
    pen.line(X(124), Y(148), X(250), Y(148), OBJ)
    # rolling ladder on its rail
    pen.path(f"M{X(102)} {Y(198)}L{X(130)} {Y(0)}M{X(114)} {Y(198)}L{X(142)} {Y(0)}", OBJ)
    for i in range(1, 11):
        h = i * 18
        x = 130 - 28 * h / 198
        pen.line(X(x), Y(h), X(x + 12), Y(h), DET)
    # the cited book, and the thread that leads an answer back to it
    pen.rect(X(64), Y(188), 9, 24, OBJ, fill="ink")
    pen.path(f"M{X(72)} {Y(180)}C{X(120)} {Y(150)} {X(150)} {Y(100)} {X(183)} {Y(49)}",
             OBJ, extra=' stroke-dasharray="2 5"')
    pen.circle(X(70), Y(181), 3, fill="ink")
    # desk, lamp, open book, reader
    pen.line(X(160), Y(40), X(225), Y(40), CUT)
    pen.path(f"M{X(166)} {Y(40)}V{Y(0)}M{X(219)} {Y(40)}V{Y(0)}", OBJ)
    pen.path(f"M{X(170)} {Y(42)}q8 -9 15 -2q8 -7 15 2", OBJ)
    pen.path(f"M{X(216)} {Y(40)}V{Y(58)}Q{X(216)} {Y(70)} {X(203)} {Y(68)}", OBJ)
    pen.path(f"M{X(193)} {Y(58)}a10 10 0 0 1 20 0Z", OBJ, fill="ink")
    pen.path(f"M{X(209)} {Y(40)}h14", CUT)
    pen.person(X(147), Y(0) - 1, seated=True, reach=(X(172), Y(43)))
    pen.path(f"M{X(138)} {Y(0)}V{Y(36)}M{X(138)} {Y(13)}h16v13", DET)


def vault_room(pen, X, Y):
    floor = 114
    # round vault door, standing shut against the shaft wall
    cx, cy = X(326), Y(floor + 34)
    pen.circle(cx, cy, 30, CUT, fill="fill")
    pen.circle(cx, cy, 24, DET)
    for dx, dy in ((0, 1), (.87, .5), (.87, -.5)):
        pen.line(cx - 13 * dx, cy - 13 * dy, cx + 13 * dx, cy + 13 * dy, OBJ)
    pen.circle(cx, cy, 8, OBJ)
    pen.path(f"M{cx + 30:g} {cy - 14:g}h7M{cx + 30:g} {cy + 14:g}h7", CUT)
    # operator at a terminal
    pen.person(X(381), Y(floor), seated=True, reach=(X(398), Y(floor + 26)))
    pen.path(f"M{X(372)} {Y(floor)}V{Y(floor + 32)}M{X(372)} {Y(floor + 13)}h14v13", DET)
    pen.line(X(392), Y(floor + 25), X(430), Y(floor + 25), CUT)
    pen.line(X(425), Y(floor + 25), X(425), Y(floor), OBJ)
    pen.path(f"M{X(410)} {Y(floor + 26)}v-8M{X(403)} {Y(floor + 34)}h19v17h-19Z", OBJ, fill="bg")
    # the model, racked and padlocked
    pen.rect(X(446), Y(floor + 68), 54, 68, OBJ, fill="fill")
    for i in range(6):
        y = Y(floor + 58 - i * 10)
        pen.line(X(452), y, X(482), y, DET)
        pen.circle(X(491), y, 1.6, DET, fill="ink")
    pen.path(f"M{X(468)} {Y(floor + 68)}v-4a5 5 0 0 1 10 0v4", OBJ)
    pen.rect(X(466), Y(floor + 68), 14, 10, OBJ, fill="ink")
    # shutter drawn down: nothing leaves the room
    pen.rect(X(511), Y(floor + 76), 17, 50, OBJ)
    for i in range(1, 7):
        pen.line(X(511), Y(floor + 76 - i * 7), X(528), Y(floor + 76 - i * 7), DET)


def workshop(pen, X, Y):
    # tool board: the only tools the agent is allowed
    pen.rect(X(428), Y(90), 60, 26, DET)
    pen.path(f"M{X(440)} {Y(86)}v18m-4 -18v5a4 4 0 0 0 8 0v-5", OBJ)
    pen.path(f"M{X(451)} {Y(84)}h14v6h-14ZM{X(458)} {Y(78)}v11", OBJ)
    pen.path(f"M{X(476)} {Y(85)}v9M{X(473)} {Y(76)}h6v-9h-6Z", OBJ)
    # bench and arm
    pen.line(X(466), Y(28), X(530), Y(28), CUT)
    pen.path(f"M{X(472)} {Y(28)}V{Y(0)}M{X(524)} {Y(28)}V{Y(0)}", OBJ)
    pen.rect(X(498), Y(36), 20, 8, OBJ, fill="ink")
    pen.path(f"M{X(508)} {Y(36)}L{X(514)} {Y(62)}L{X(486)} {Y(56)}", 4.5)
    pen.circle(X(514), Y(62), 4)
    pen.path(f"M{X(486)} {Y(56)}l-6 7M{X(486)} {Y(56)}l-3 11", OBJ)
    pen.rect(X(478), Y(38), 11, 10, DET, fill="fill")
    # the agent works behind a gate that is latched shut
    pen.path(f"M{X(416)} {Y(0)}V{Y(62)}M{X(462)} {Y(0)}V{Y(62)}", CUT)
    pen.path(f"M{X(416)} {Y(52)}H{X(462)}M{X(416)} {Y(10)}H{X(462)}M{X(416)} {Y(10)}L{X(462)} {Y(52)}", OBJ)
    for x in (428, 440, 451):
        pen.line(X(x), Y(10), X(x), Y(52), DET)
    pen.circle(X(416), Y(66), 4, fill="ink")
    # a person keeps one hand on the lever that opens it
    pen.rect(X(378), Y(20), 22, 20, OBJ, fill="fill")
    pen.path(f"M{X(389)} {Y(20)}L{X(398)} {Y(40)}", CUT)
    pen.circle(X(398), Y(41), 4, fill="ink")
    pen.path(f"M{X(400)} {Y(10)}H{X(416)}", DET, extra=' stroke-dasharray="4 3"')
    pen.person(X(360), Y(0) - 1, reach=(X(396), Y(40)))


def shell(pen, X, Y):
    """Walls, floors and roofs: everything the section plane cuts."""
    # barrel vault over the library
    pen.solid(f"M{X(-6)} {Y(246)}Q{X(130)} {Y(344)} {X(266)} {Y(246)}H{X(252)}"
              f"Q{X(130)} {Y(326)} {X(8)} {Y(246)}Z")
    pen.block(X(0), Y(246), 10, 182)
    pen.block(X(-6), Y(252), 22, 6)
    # shaft walls, broken where pipes leave
    for x, spans in ((250, ((270, 34),)), (284, ((270, 206), (172, 108), (88, 0)))):
        for top, bottom in spans:
            pen.block(X(x), Y(top), 6, top - bottom)
    pen.block(X(530), Y(226), 10, 226)
    pen.block(X(284), Y(114), 256, 8)
    pen.block(X(284), Y(226), 256, 8)
    # sawtooth roof: north lights over the two work rooms
    for i in range(3):
        x = 290 + i * 83.3
        pen.path(f"M{X(x)} {Y(226)}V{Y(268)}L{X(x + 83.3)} {Y(226)}", CUT)
        pen.path(f"M{X(x + 6)} {Y(230)}V{Y(258)}M{X(x)} {Y(247)}h6", DET)
    # riser cap
    pen.path(f"M{X(244)} {Y(270)}L{X(270)} {Y(288)}L{X(296)} {Y(270)}Z", CUT, fill="bg")


def room_labels(sheet, X, Y):
    size = 19
    sheet.text(X(130), Y(256), "Grounded retrieval", size, "bold", anchor="middle", halo=True)
    sheet.text(X(300), Y(200), "Private LLM apps", size, "bold", halo=True)
    sheet.text(X(300), Y(74), "Safe agents", size, "bold", halo=True)


def branches(X, Y):
    """Pipes from the head of the riser into the three rooms."""
    return [
        f"M{X(SHAFT_X)} {Y(18)}H{X(190)}V{Y(38)}",
        f"M{X(SHAFT_X)} {Y(186)}H{X(490)}V{Y(182)}",
        f"M{X(SHAFT_X)} {Y(100)}H{X(492)}Q{X(514)} {Y(100)} {X(514)} {Y(66)}",
    ]


def mapper(x0, ground):
    return (lambda x: round(x0 + x, 1)), (lambda h: round(ground - h, 1))


def building(pen, X, Y, supply):
    shell(pen, X, Y)
    library(pen, X, Y)
    # One network from intake to rooms, so no junction shows a seam.
    pipes(pen, supply + branches(X, Y))
    vault_room(pen, X, Y)
    workshop(pen, X, Y)
    room_labels(pen.s, X, Y)


# ---------------------------------------------------------------- below ground

def soil(pen, ground, skip_from, skip_to):
    for x in range(8, pen.s.w - 8, 13):
        if not skip_from - 8 < x < skip_to:
            pen.line(x, ground + 2, x - 6, ground + 10, DET, "mid")


def bedrock(pen, top):
    jag = (0, 5, -3, 7, 1, -5, 4, -2, 8, 0, -4, 3)
    step = pen.s.w / 24
    pts = " ".join(f"L{i * step:g} {top + jag[i % len(jag)]:g}" for i in range(25))
    pen.path(f"M0 {top + 26}{pts}V{top + 26}Z", 0, fill="url(#rock)")
    pen.path("M" + pts[1:], CUT)


def foundations(pen, x0, ground, piles, rock_top):
    for x in piles:
        px, foot = x0 + x, rock_top + 16
        pen.path(f"M{px - 6} {ground + 14}V{foot - 9}L{px} {foot}L{px + 6} {foot - 9}V{ground + 14}",
                 OBJ, fill="bg")
        pen.line(px, ground + 18, px, foot - 12, DET, "mid", ' stroke-dasharray="10 4 2 4"')
        pen.rect(px - 11, ground + 14, 22, 9, OBJ, fill="fill")
    pen.block(x0 - 12, ground, BUILDING_W + 24, 14)


def tank(pen, x, y, w, h):
    """A cut tank in three layers, settling from raw at the top to served at the bottom."""
    third = h / 3
    pen.path(f"M{x} {y}Q{x + w / 2} {y - 22} {x + w} {y}", CUT)
    pen.rect(x, y, w, h, CUT)
    for i, name in enumerate(("raw", "clean", "served")):
        top = y + third * i
        if i:
            pen.path(f"M{x} {top}q{w / 8} -5 {w / 4} 0t{w / 4} 0t{w / 4} 0t{w / 4} 0", OBJ)
        # grain gets finer and more ordered with each layer
        gap = 9
        for k in range(int((w - 16) / gap) + 1):
            gx = x + 8 + k * gap
            dy = (k * 7) % 5 - 2 if i == 0 else ((k % 2) * 2 - 1 if i == 1 else 0)
            pen.circle(gx, top + third - 7 + dy, 2.4 - .5 * i, DET, fill="ink" if i == 2 else "bg")
        pen.s.text(x + w / 2, top + 19, name, TANK_SIZE[pen.s.layout], "body", "mid", "middle", halo=True)
    pen.block(x - 6, y + h, w + 12, 8)


def warehouse(pen, x, y, bays, bay_w, h):
    """Vaulted bays stacked with crates, each row squared off."""
    for i in range(bays):
        bx = x + i * bay_w
        pen.path(f"M{bx} {y + h}V{y + 18}Q{bx + bay_w / 2} {y - 14} {bx + bay_w} {y + 18}V{y + h}",
                 CUT, fill="bg")
        cell = (bay_w - 14) / 3
        for row in range(3):
            count = 3 if row < 2 or i % 2 == 0 else 2
            for col in range(count):
                cx, cy = bx + 7 + col * cell, y + h - (row + 1) * 17
                pen.rect(cx + 1, cy, cell - 2, 16, DET, fill="fill")
                pen.line(cx + 4, cy + 5, cx + cell - 4, cy + 5, DET)
    pen.block(x - 6, y + h, bays * bay_w + 12, 8)


def valve(pen, x, y):
    """A gate valve with a hand wheel, and a gauge for what the flow costs."""
    pen.path(f"M{x - 13} {y - 11}L{x + 13} {y + 11}V{y - 11}L{x - 13} {y + 11}Z", CUT, fill="bg")
    pen.line(x, y, x, y - 30, CUT)
    pen.path(f"M{x - 17} {y - 30}H{x + 17}", 4.5)
    for dx in (-17, 0, 17):
        pen.circle(x + dx, y - 30, 3, fill="ink")
    gx, gy = x + 42, y - 33
    pen.path(f"M{gx} {y - 6}V{gy + 14}", OBJ)
    pen.circle(gx, gy, 15, OBJ)
    pen.path(f"M{gx - 9} {gy + 2}a9 9 0 0 1 18 0", DET)
    pen.line(gx, gy + 2, gx - 7, gy - 5, OBJ)


def pump(pen, x, y):
    pen.circle(x, y, 18, CUT)
    for dx, dy in ((0, -1), (.87, .5), (-.87, .5)):
        pen.path(f"M{x} {y}q{9 * dx - 6 * dy:g} {9 * dy + 6 * dx:g} {14 * dx:g} {14 * dy:g}", OBJ)
    pen.circle(x, y, 3.5, fill="ink")
    pen.path(f"M{x - 16} {y + 27}H{x + 16}L{x + 9} {y + 16}M{x - 16} {y + 27}L{x - 9} {y + 16}", OBJ)


def dimension(pen, x1, x2, y, size):
    words = "Eleven years of data engineering underneath"
    half = measure(words, size, "bold") / 2 + 14
    mid = (x1 + x2) / 2
    for a, b in ((x1, mid - half), (mid + half, x2)):
        pen.line(a, y, b, y, DET)
    for x in (x1, x2):
        pen.line(x, y - 11, x, y + 11, DET)
        pen.line(x - 5, y + 5, x + 5, y - 5, CUT)
    pen.s.text(mid, y + size * .34, words, size, "bold", anchor="middle")


# ---------------------------------------------------------------- composition

def tree(pen, x, ground):
    pen.line(x, ground, x, ground - 46, CUT)
    pen.path(f"M{x} {ground - 30}l-9 -11M{x} {ground - 37}l8 -10", OBJ)
    pen.path(f"M{x - 14} {ground - 40}a11 11 0 0 1 -5 -19a12 12 0 0 1 11 -15a12 12 0 0 1 19 1"
             f"a12 12 0 0 1 10 16a11 11 0 0 1 -8 18a11 11 0 0 1 -13 1a10 10 0 0 1 -14 -2Z", DET)


def visitor(pen, x, ground):
    """The architect arriving on site, drawing tube on the back."""
    pen.person(x, ground - 1)
    pen.path(f"M{x - 12} {ground - 17}L{x + 3} {ground - 37}", 6)
    pen.path(f"M{x - 12} {ground - 17}L{x + 3} {ground - 37}", 3, stroke="bg")


def name_block(sheet, x, size, first, gap, role_size, role_y):
    sheet.text(x - 4, first, "Jagadeesh", size, "display")
    sheet.text(x - 4, first + gap, "Thiruveedula", size, "display")
    sheet.text(x, role_y, "Forward Deployed AI Architect", role_size, "body", "mid")


def wide(pen):
    sheet, ground = pen.s, 340
    X, Y = mapper(626, ground)
    name_block(sheet, 44, 104, 142, 98, 30, 292)
    soil(pen, ground, 612, 626 + BUILDING_W + 14)
    bedrock(pen, 526)
    foundations(pen, 626, ground, (22, 112, 202, 344, 522), 526)
    warehouse(pen, 987, 398, 2, 72, 82)
    feed, main, riser = 390, 488, X(SHAFT_X)
    supply = [f"M0 {feed}H196V424",
              f"M300 {main - 14}H330V{main}H{riser}V{Y(186)}",
              f"M{riser} {main - 44}H987"]
    building(pen, X, Y, supply)
    tank(pen, 156, 404, 144, 108)
    valve(pen, 400, main)
    pump(pen, 556, main)
    pen.line(0, ground, X(-12), ground, CUT)
    pen.line(X(BUILDING_W + 12), ground, sheet.w, ground, CUT)
    tree(pen, 500, ground)
    visitor(pen, 586, ground)
    sheet.text(20, feed - 13, "1B+ events a day", 18, "bold")
    sheet.text(400, main + 30, "cost control", 18, "bold", anchor="middle", halo=True)
    sheet.text(1059, 510, "500 TB under HIPAA", 18, "bold", anchor="middle", halo=True)
    dimension(pen, 24, sheet.w - 24, 576, 22)


def narrow(pen):
    sheet, ground = pen.s, 544
    X, Y = mapper(30, ground)
    name_block(sheet, 30, 108, 92, 96, 30, 234)
    soil(pen, ground, 16, 30 + BUILDING_W + 14)
    bedrock(pen, 744)
    foundations(pen, 30, ground, (20, 315, 522), 744)
    warehouse(pen, 363, 626, 2, 86, 80)
    feed, main, riser = 595, 710, X(SHAFT_X)
    supply = [f"M0 {feed}H148V636",
              f"M164 {main - 12}H188V{main}H{riser}V{Y(186)}",
              f"M{riser} {main - 44}H363"]
    building(pen, X, Y, supply)
    tank(pen, 26, 622, 132, 108)
    valve(pen, 227, main)
    pen.line(0, ground, X(-12), ground, CUT)
    pen.line(X(BUILDING_W + 12), ground, sheet.w, ground, CUT)
    sheet.text(66, feed - 12, "1B+ events a day", BELOW_NARROW, "bold", halo=True)
    sheet.text(236, main + 28, "cost control", BELOW_NARROW, "bold", anchor="middle", halo=True)
    sheet.text(449, 736, "500 TB under HIPAA", BELOW_NARROW, "bold", anchor="middle", halo=True)
    dimension(pen, 16, sheet.w - 16, 787, 21)


def draw(theme, layout):
    sheet = Sheet("section", theme, layout, HEIGHTS[layout], TITLE, DESC)
    setup(sheet)
    (wide if layout == "wide" else narrow)(Pen(sheet))
    return sheet


if __name__ == "__main__":
    build(draw)
