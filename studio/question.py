"""GenAI, end to end: one question rides a pneumatic tube through the rooms of one building."""
from math import cos, dist, radians, sin

from kit import Sheet, build
from section import Pen, cloud, setup, sky, skyline

TITLE = "One question, end to end"
DESC = (
    "A cutaway building with eight numbered rooms joined by a glass tube. A yellow capsule, the "
    "question, travels through them in order; not every question needs every room. 1 Ask: a care or business team asks. 2 Guard: access "
    "controls and model guardrails check it. 3 Find: vector search over documents. 4 Answer: an LLM writes it, with "
    "sources. 5 Decide: an ADK agent, when needed, picks a tool. 6 Act: HTTP and API calls to apps. 7 Run: Rust "
    "containers start on demand. 8 Watch: monitoring the system. In the "
    "basement, the agent harness keeps costs down. Cache: repeated prompt context is reused. Route: "
    "each task goes to a fitting model. Host: routine tasks run on rented GPUs. Limit: user quotas "
    "stop cost spikes."
)
ROOMS = (
    ("Ask", "A care or business team asks", "blue"),
    ("Guard", "Access checks, guardrails", "plum"),
    ("Find", "Vector search over docs", "blue"),
    ("Answer", "LLM writes it, with sources", "plum"),
    ("Decide", "An ADK agent, when needed", "plum"),
    ("Act", "HTTP and API calls to apps", "blue"),
    ("Run", "Rust containers on demand", "plum"),
    ("Watch", "Monitoring the system", "blue"),
)
BASEMENT = (
    ("Cache", "Repeated prompts, reused", "plum"),
    ("Route", "Each task to a fitting model", "blue"),
    ("Host", "Routine tasks, rented GPUs", "plum"),
    ("Limit", "User quotas stop cost spikes", "blue"),
)
BEAM = 58      # the harness, between the building and its basement
LAYOUTS = {
    "wide": dict(h=1046, x0=60, w=270, cols=4, top=152, name=25, line=18.5),
    "narrow": dict(h=1856, x0=40, w=260, cols=2, top=146, name=26, line=19),
}
ART = 190      # height of a room
PLATE = 72     # height of the caption under it
STOREY = ART + PLATE + 8
SHAFT = 30
TUBE = 24      # tube centre, below the ceiling
CYCLE = 16     # seconds for one question, start to finish


# ---------------------------------------------------------------- where things are

def corner(spec, i):
    """Top left of room i. Every second storey runs right to left, so the tube never doubles back."""
    row, col = divmod(i, spec["cols"])
    if row % 2:
        col = spec["cols"] - 1 - col
    return spec["x0"] + col * spec["w"], spec["top"] + row * STOREY


def route(spec):
    """Corners of the capsule's trip. The wide one is a loop; the narrow one ends in the last room."""
    left, right = spec["x0"] - SHAFT / 2, spec["x0"] + spec["cols"] * spec["w"] + SHAFT / 2
    rows = len(ROOMS) // spec["cols"]
    half = spec["w"] / 2
    points = [(spec["x0"] + half, spec["top"] + TUBE)]
    for row in range(rows):
        y = spec["top"] + row * STOREY + TUBE
        side = left if row % 2 else right
        if row < rows - 1:
            points += [(side, y), (side, y + STOREY)]
        elif rows == 2:
            points += [(side, y), (side, points[0][1]), points[0]]
        else:
            points.append((spec["x0"] + half, y))
    return points


def arrival(points, x, y):
    """Share of the trip done when the capsule passes (x, y)."""
    total = sum(dist(a, b) for a, b in zip(points, points[1:]))
    done = 0
    for a, b in zip(points, points[1:]):
        if a[1] == b[1] == y and min(a[0], b[0]) <= x <= max(a[0], b[0]):
            return 100 * (done + dist(a, (x, y))) / total
        done += dist(a, b)
    raise ValueError("the tube misses a room")


# ---------------------------------------------------------------- motion

def pulse(name, at, rest, busy, loop):
    """Keyframes that hold `busy` while the capsule is in the room, `rest` otherwise."""
    if at < 1:  # the first room; on a loop the capsule also comes back to it
        steps = ((0, busy), (6, busy), (9, rest), (96, rest), (100, busy if loop else rest))
    else:
        steps = ((0, rest), (at - 5, rest), (at - 1, busy), (min(at + 5, 97), busy),
                 (min(at + 8, 99), rest), (100, rest))
    return f"@keyframes {name}{{" + "".join(f"{p:.1f}%{{{what}}}" for p, what in steps) + "}"


def motion(sheet, spec, points):
    css = [f".q{{animation:{CYCLE}s linear infinite}}"]
    moves = {1: ("gate", "rotate(0deg)", "rotate(-30deg)"),
             2: ("drawer", "translateX(0)", "translateX(16px)"),
             5: ("plug", "translateX(0)", "translateX(13px)"),
             6: ("load", "translateY(0)", "translateY(-30px)"),
             7: ("needle", "rotate(0deg)", "rotate(78deg)")}
    loop = points[0] == points[-1]
    ride = 1 if loop else .9  # a one-way trip ends early, so the last room has time to light up
    for i in range(len(ROOMS)):
        x, y = corner(spec, i)
        at = ride * arrival(points, x + spec["w"] / 2, y + TUBE)
        css.append(pulse(f"lit{i}", at, "opacity:0", "opacity:1", loop) + f".lit{i}{{animation-name:lit{i}}}")
        if i in moves:
            name, rest, busy = moves[i]
            css.append(pulse(name, at, f"transform:{rest}", f"transform:{busy}", loop) +
                       f".{name}{{animation-name:{name}}}")
    total = sum(dist(a, b) for a, b in zip(points, points[1:]))
    done, steps, last = 0, [], points[0]
    for p in points:
        done += dist(last, p)
        last = p
        steps.append(f"{100 * ride * done / total:.2f}%{{transform:translate({p[0]:g}px,{p[1]:g}px)}}")
    if not loop:
        steps.append(f"100%{{transform:translate({last[0]:g}px,{last[1]:g}px)}}")
    css.append(f"@keyframes ride{{{''.join(steps)}}}.ride{{animation-name:ride}}")
    if not loop:
        css.append("@keyframes fade{0%,98%{opacity:1}99.5%,100%{opacity:0}}.fade{animation-name:fade}")
    css.append(
        "@keyframes card{0%,20%,90%,100%{transform:translateY(0)}35%,75%{transform:translateY(34px)}}"
        ".card{animation-name:card;animation-duration:6s}"
        "@keyframes task{0%{transform:translate(0,0);opacity:1}15%{transform:translate(76px,0)}"
        "38%{transform:translate(150px,-42px);opacity:1}44%{transform:translate(150px,-42px);opacity:0}"
        "49%{transform:translate(0,0);opacity:0}50%{transform:translate(0,0);opacity:1}"
        "65%{transform:translate(76px,0)}88%{transform:translate(150px,42px);opacity:1}"
        "94%,100%{transform:translate(150px,42px);opacity:0}}"
        ".task{animation-name:task;animation-duration:8s}"
        "@keyframes fan{to{transform:rotate(360deg)}}.fan{animation-name:fan;animation-duration:4s}"
        "@keyframes use{0%{transform:scaleY(.25)}55%,92%{transform:scaleY(1)}100%{transform:scaleY(.25)}}"
        ".use{animation-name:use;animation-duration:7s}")
    sheet.style("".join(css))


# ---------------------------------------------------------------- props (room corner is 0,0; floor is ART)

def moving(pen, name, x=0, y=0):
    pen.open(f"translate({x} {y})")
    pen.open(cls=f"q {name}")


def done(pen):
    pen.close()
    pen.close()


def desk(pen, x, w, top=140):
    pen.box(x + 8, top, 6, ART - top, "night")
    pen.box(x + w - 14, top, 6, ART - top, "night")
    pen.box(x, top - 7, w, 8, "marigold", rx=2)


def robot(pen, x, foot, facing=1, reach=None):
    """The agent: a small machine with a round head and one long arm."""
    pen.box(x - 15, foot - 9, 30, 9, "night", rx=4)
    pen.box(x - 17, foot - 48, 34, 40, "teal", rx=7)
    pen.box(x - 8, foot - 38, 16, 11, "cream", rx=2)
    pen.box(x - 3, foot - 55, 6, 8, "night")
    pen.box(x - 16, foot - 80, 32, 26, "cream", rx=9)
    pen.box(x - 11 + 2 * facing, foot - 73, 22, 11, "night", rx=5)
    pen.dot(x - 4 + 2 * facing, foot - 67.5, 2.4, "live")
    pen.dot(x + 4 + 2 * facing, foot - 67.5, 2.4, "live")
    pen.line(f"M{x} {foot - 80}v-9", "night", 2.5)
    pen.dot(x, foot - 91, 3.4, "coral")
    if reach:
        elbow = (x + reach[0]) / 2, max(foot - 40, reach[1]) + 8
        pen.line(f"M{x + 15 * facing} {foot - 40}L{elbow[0]} {elbow[1]}L{reach[0]} {reach[1]}", "night", 6)
        pen.dot(*reach, 5, "coral")


def page(pen, x, y, w, h, lines, cited=False):
    pen.box(x, y, w, h, "cream", rx=2)
    for n in range(lines):
        ly = y + 11 + n * 11
        length = w - 16 - (18 if n % 3 == 2 else 6 if n % 2 else 0) - (12 if cited else 0)
        pen.line(f"M{x + 8} {ly}h{length}", "night", 2.6, .5)
        if cited:
            pen.box(x + w - 15, ly - 4, 8, 8, "teal" if n % 2 else "coral", rx=2)


def ask(pen):
    desk(pen, 100, 128)
    pen.box(160, 98, 46, 30, "night", rx=3)
    pen.box(164, 102, 38, 22, "glass", rx=1)
    pen.box(180, 128, 6, 6, "night")
    pen.person(222, ART, "teal", -1, reach=(206, 134), size=1.35)
    pen.line("M213 133a9.5 9.5 0 0 1 18 -3", "coral", 3)
    pen.person(66, ART, "coral", 1, size=1.35)
    pen.shape("M78 62h64a9 9 0 0 1 9 9v22a9 9 0 0 1 -9 9h-44l-14 13v-13h-6a9 9 0 0 1 -9 -9v-22a9 9 0 0 1 9 -9Z", "cream")
    pen.line("M103 76q1 -8 9 -8q9 0 9 7q0 5 -8 8v4", "night", 3.6)
    pen.dot(113, 93.5, 2.3, "night")


def guard(pen):
    pen.box(28, 52, 56, 40, "cream", rx=5)          # ID badge
    pen.box(28, 52, 56, 9, "teal", rx=3)
    pen.dot(43, 72, 6, "night")
    pen.box(35, 80, 16, 7, "night", rx=3)
    pen.line("M58 71h19M58 80h13", "night", 3)
    pen.line("M196 72v-9a11 11 0 0 1 22 0v9", "night", 5)      # padlock
    pen.box(188, 70, 38, 28, "marigold", rx=4)
    pen.dot(207, 81, 4, "night")
    pen.line("M207 82v8", "night", 3.4)
    pen.shape("M135 50l27 9v18q0 21 -27 31q-27 -10 -27 -31v-18Z", "cream")
    pen.shape("M135 50v58q-27 -10 -27 -31v-18Z", "shade", .55)
    pen.line("M123 78l9 9l16 -18", "teal", 6)
    pen.box(82, 128, 20, ART - 128, "night", rx=3)
    pen.box(85, 134, 14, 9, "live", rx=2)
    moving(pen, "gate", 100, 147)
    pen.box(-6, -5, 98, 10, "cream", rx=5)
    for n in range(4):
        pen.box(10 + n * 21, -5, 10, 10, "coral")
    done(pen)
    pen.dot(100, 147, 7, "marigold")
    pen.box(188, 150, 9, 40, "night", rx=3)
    pen.person(50, ART, "marigold", 1, reach=(84, 140), size=1.35)
    pen.box(43, 124, 24, 4, "night", rx=2)
    page(pen, 212, 134, 36, 44, 3)
    page(pen, 206, 144, 36, 46, 3)


def find(pen):
    pen.box(20, 54, 156, ART - 54, "night", rx=3)
    found = {(0, 2), (2, 1), (3, 3)}
    for row in range(5):
        for col in range(4):
            x, y = 26 + col * 37, 60 + row * 26
            if (col, row) in found:
                continue
            pen.box(x, y, 33, 21, "shade" if (row + col) % 2 else "wall", .9, rx=2)
            pen.line(f"M{x + 12} {y + 11}h9", "marigold", 3)
    moving(pen, "drawer")
    for col, row in sorted(found):
        x, y = 26 + col * 37, 60 + row * 26
        pen.box(x + 4, y - 5, 25, 10, "cream", rx=1)
        pen.box(x, y, 33, 21, "live", rx=2)
        pen.line(f"M{x + 12} {y + 11}h9", "night", 3)
    done(pen)
    pen.person(226, ART, "teal", -1, reach=(200, 138), size=1.35)
    page(pen, 184, 112, 25, 32, 2)


def write(pen):
    page(pen, 116, 50, 116, 80, 6, cited=True)
    pen.line("M174 130v10M150 190l24 -52l24 52", "night", 5)
    robot(pen, 66, ART, 1, reach=(112, 104))
    pen.person(238, ART, "coral", -1, size=1.35)


def decide(pen):
    pen.box(112, 52, 136, 92, "cream", rx=4)
    pen.box(112, 138, 136, 6, "shade")
    for n in range(3):
        pen.dot(135 + n * 45, 62, 3, "night")
    pen.line("M135 64v34M127 66v9q0 6 8 6t8 -6v-9", "night", 5)               # fork
    pen.line("M180 66v48", "night", 6)
    pen.box(168, 64, 24, 13, "coral", rx=2)                                   # hammer
    pen.line("M225 80v36", "teal", 7)
    pen.line("M217 66v8a8 8 0 0 0 16 0v-8", "teal", 5)                        # spanner
    pen.line("M135 98v18", "night", 5)
    robot(pen, 66, ART, 1, reach=(172, 112))
    pen.box(146, 158, 74, 32, "marigold", rx=3)
    pen.box(146, 158, 74, 9, "night", .25, rx=3)
    pen.box(176, 163, 14, 8, "night", rx=2)


def act(pen):
    for n, colour in enumerate(("teal", "coral", "marigold")):
        y = 54 + n * 45
        pen.box(170, y, 82, 39, "night", rx=4)
        pen.box(174, y + 9, 74, 26, "cream", rx=1)
        pen.box(180, y + 14, 20, 16, colour, rx=2)
        pen.line(f"M207 {y + 18}h34M207 {y + 26}h22", "night", 2.6, .5)
        pen.dot(177, y + 4.7, 1.8, "coral")
        pen.box(160, y + 13, 11, 14, "shade", rx=2)
    pen.line("M78 150C104 150 96 74 118 74M78 150C108 150 100 119 118 119M78 150C104 152 100 164 118 164", "live", 4)
    moving(pen, "plug")
    for n in range(3):
        y = 54 + n * 45 + 20
        pen.line(f"M112 {y}h14", "live", 4)
        pen.box(124, y - 8, 15, 16, "cream", rx=3)
        pen.line(f"M139 {y - 4}h8M139 {y + 4}h8", "cream", 2.6)
    done(pen)
    robot(pen, 52, ART, 1, reach=(80, 150))


def crab(pen, x, y):
    """A small orange crab: a nod to Rust."""
    pen.line(f"M{x - 13} {y - 5}l-8 5M{x + 13} {y - 5}l8 5M{x - 11} {y - 2}l-5 4M{x + 11} {y - 2}l5 4", "coral", 2.6)
    pen.line(f"M{x - 13} {y - 10}q-9 -2 -8 -11M{x + 13} {y - 10}q9 -2 8 -11", "coral", 3.2)
    pen.dot(x - 21, y - 22, 4, "coral")
    pen.dot(x + 21, y - 22, 4, "coral")
    pen.shape(f"M{x - 16} {y - 2}q-2 -16 16 -16q18 0 16 16Z", "coral")
    for side in (-5, 5):
        pen.dot(x + side, y - 13, 3.2, "cream")
        pen.dot(x + side, y - 13, 1.6, "night")


def container(pen, x, y, w, h, colour):
    pen.box(x, y, w, h, colour, rx=2)
    for n in range(1, w // 11):
        pen.line(f"M{x + n * 11} {y + 6}v{h - 12}", "night", 2, .35)
    pen.line(f"M{x + 2} {y + 2}h{w - 4}M{x + 2} {y + h - 2}h{w - 4}", "night", 3, .5)


def run(pen):
    pen.box(18, 46, 234, 9, "night", rx=2)
    pen.box(24, 50, 8, 140, "night")
    pen.box(238, 50, 8, 140, "night")
    container(pen, 46, 148, 88, 42, "teal")
    container(pen, 140, 148, 88, 42, "marigold")
    moving(pen, "load")
    pen.box(120, 48, 34, 9, "marigold", rx=2)
    pen.line("M137 57v28M137 85l-34 19M137 85l34 19", "cream", 2.6)
    container(pen, 93, 104, 88, 42, "cream")
    pen.dot(137, 125, 14, "night")
    pen.shape("M132 117l13 8l-13 8Z", "live")
    done(pen)
    crab(pen, 206, 147)


def watch(pen):
    pen.box(20, 52, 128, 82, "night", rx=5)
    pen.box(26, 58, 116, 70, "glass", .22, rx=2)
    pen.line("M32 112l18 -12l16 7l20 -29l18 14l16 -20l14 6", "live", 4)
    pen.line("M32 120h104", "cream", 2, .6)
    pen.dot(202, 84, 33, "night")
    pen.dot(202, 84, 28, "cream")
    for n in range(7):
        a = radians(180 + n * 30)
        pen.line(f"M{202 + 21 * cos(a):.1f} {84 + 21 * sin(a):.1f}L{202 + 25 * cos(a):.1f} "
                 f"{84 + 25 * sin(a):.1f}", "coral" if n > 4 else "night", 3)
    moving(pen, "needle", 202, 84)
    pen.line("M0 0L-14 -14", "coral", 4)
    done(pen)
    pen.dot(202, 84, 4.5, "night")
    desk(pen, 24, 128, 156)
    for n, colour in enumerate(("live", "coral", "teal", "cream")):
        pen.dot(46 + n * 27, 144, 5, colour)
    pen.person(184, ART, "teal", -1, reach=(150, 146), size=1.35)


def cache(pen):
    pen.box(24, 34, 222, 156, "night", rx=5)
    for row in range(3):
        for col in range(4):
            if (row, col) != (1, 2):
                pen.box(34 + col * 52, 44 + row * 48, 46, 40, ("teal", "cream", "glass")[(row + col) % 3], rx=3)
                pen.box(47 + col * 52, 60 + row * 48, 20, 5, "night", .6, rx=2)
    moving(pen, "card", 138, 92)
    pen.box(0, 0, 46, 40, "live", rx=3)
    pen.line("M9 13h28M9 21h28M9 29h16", "night", 3)
    done(pen)


def switch(pen):
    track = "M20 104H96L170 62M96 104L170 146"
    pen.line(track, "night", 15)
    pen.line(track, "cream", 4, .7)
    pen.dot(96, 104, 13, "marigold")
    pen.dot(96, 104, 5, "night")
    pen.box(176, 42, 42, 42, "teal", rx=8)          # small model
    pen.box(184, 56, 26, 11, "night", rx=5)
    pen.box(176, 104, 76, 76, "cream", rx=12)       # large model
    pen.box(188, 126, 52, 20, "night", rx=9)
    for x, y, r in ((191, 61.5, 2.6), (203, 61.5, 2.6), (203, 136, 4.6), (225, 136, 4.6)):
        pen.dot(x, y, r, "live")
    moving(pen, "task", 20, 104)
    pen.dot(0, 0, 10, "live")
    done(pen)


def gpu(pen):
    pen.box(30, 30, 210, 160, "night", rx=6)
    for n in range(2):
        y = 40 + n * 74
        pen.box(40, y, 190, 66, "teal" if n else "cream", rx=4)
        for x in (78, 150):
            pen.dot(x, y + 33, 27, "night")
            moving(pen, "fan", x, y + 33)
            for a in range(0, 360, 60):
                c, s = cos(radians(a)), sin(radians(a))
                pen.line(f"M{6 * c:.1f} {6 * s:.1f}L{21 * c - 6 * s:.1f} {21 * s + 6 * c:.1f}", "glass", 6)
            done(pen)
            pen.dot(x, y + 33, 6, "marigold")
        for k in range(3):
            pen.box(190, y + 15 + k * 14, 28, 7, "live" if k == n else "night", rx=3)


def limit(pen):
    pen.box(24, 34, 222, 146, "night", rx=6)
    for x, h, colour in ((48, 46, "teal"), (102, 70, "glass")):
        pen.box(x, 168 - h, 36, h, colour, rx=2)
    moving(pen, "use", 156, 168)
    pen.box(0, -94, 36, 94, "live")
    done(pen)
    pen.line("M36 72H234", "coral", 6)
    pen.dot(214, 72, 15, "coral")
    pen.box(205, 69, 18, 6, "cream", rx=1)
    pen.line("M36 168H234", "cream", 3, .7)


CELLARS = (cache, switch, gpu, limit)
PROPS = (ask, guard, find, write, decide, act, run, watch)


# ---------------------------------------------------------------- building

def room(pen, spec, x, y, words, prop, number=None):
    """One room and its caption; only the numbered ones light up as the capsule passes."""
    name, phrase, colour = words
    w = spec["w"]
    sheet = pen.s
    pen.open(f"translate({x} {y})")
    pen.box(0, 0, w, ART, colour)
    pen.box(0, 0, 9, ART, "night", .2)
    pen.box(0, ART - 5, w, 5, "night", .3)
    if number:
        pen.box(0, 0, w, ART, "url(#glow)", extra=f' class="q lit{number - 1}" opacity="0"')
    pen.open(f"translate({(w - 270) / 2:g} 0)")
    prop(pen)
    pen.close()
    pen.box(0, ART, w, PLATE, "cream")
    if number:
        pen.box(0, ART, w, 5, "live", extra=f' class="q lit{number - 1}" opacity="0"')
        pen.dot(27, ART + 27, 14.5, "night")
    pen.close()
    if number:
        sheet.text(x + 27, y + ART + 34, str(number), 20, "bold", "cream", anchor="middle", on="night")
    sheet.text(x + (50 if number else 13), y + ART + 35.5, name, spec["name"], "display", "night", on="cream")
    sheet.text(x + 13, y + ART + 60, phrase, spec["line"], "body", "night", on="cream")
    if x > spec["x0"]:
        pen.box(x - 3, y, 6, ART + PLATE, "wall")


def basement(pen, spec, ground):
    """The harness beam and, under it, the four rooms that keep costs down."""
    left, width = spec["x0"] - SHAFT, spec["cols"] * spec["w"] + 2 * SHAFT
    top = ground + BEAM
    pen.box(left, ground, width, BEAM + len(BASEMENT) // spec["cols"] * STOREY + 8, "night")
    pen.box(left, ground, width, 6, "marigold")
    size = 27 if pen.s.layout == "wide" else 25
    pen.s.text(pen.s.w / 2, ground + 40, "The agent harness keeps costs down", size, "display", "cream",
               anchor="middle", on="night")
    for i, words in enumerate(BASEMENT):
        row, col = divmod(i, spec["cols"])
        room(pen, spec, spec["x0"] + col * spec["w"], top + row * STOREY, words, CELLARS[i])


def shell(pen, spec, rows):
    """Walls, floors, roof and the sign."""
    left, top = spec["x0"] - SHAFT, spec["top"]
    width = spec["cols"] * spec["w"] + 2 * SHAFT
    height = rows * STOREY
    mid = pen.s.w / 2
    pen.shape(f"M{left + 16} {top - 8}l34 -44h{width - 100}l34 44Z", "plum")
    pen.shape(f"M{left + 16} {top - 8}l34 -44h40l-34 44Z", "night", .25)
    pen.box(left - 8, top - 12, width + 16, 12, "wall", rx=2)
    pen.box(left, top, width, height, "wall")
    for x in (left, left + width - SHAFT):
        pen.box(x, top, SHAFT, height, "night")
    size = 40 if pen.s.layout == "wide" else 38
    half = 226 if pen.s.layout == "wide" else 216
    for x in (mid - half + 40, mid + half - 46):
        pen.box(x, top - 62, 6, 20, "night")
    pen.box(mid - half, top - 122, 2 * half, 64, "night", rx=6)
    pen.s.text(mid, top - 76, TITLE, size, "display", "cream", anchor="middle", on="night")


def pipe(pen, points):
    d = "M" + "L".join(f"{x:g} {y:g}" for x, y in points)
    pen.line(d, "night", 25)
    pen.line(d, "cream" if pen.night else "glass", 18, .3 if pen.night else .85)
    pen.line(d, "cream", 2, .5, ' stroke-dasharray="26 16" transform="translate(0 -5)"')
    for a, b in zip(points, points[1:]):  # arrowheads show which way each floor runs
        if a[1] == b[1] and dist(a, b) > 200:
            way = 1 if b[0] > a[0] else -1
            x = (a[0] + b[0]) / 2
            pen.line(f"M{x - 4 * way:g} {a[1] - 6:g}l{8 * way} 6l{-8 * way} 6", "night", 3.4)


def capsule(pen, start):
    pen.open(cls="q fade")
    pen.add(f'<g class="q ride" transform="translate({start[0]:g} {start[1]:g})">')
    pen.dot(0, 0, 34, "url(#halo)")
    pen.box(-19, -13, 38, 26, "live", rx=11)
    pen.line("M-8 -4h16M-8 4h10", "night", 3.4)
    pen.close()
    pen.close()


def draw(theme, layout):
    spec = LAYOUTS[layout]
    sheet = Sheet("question", theme, layout, spec["h"], TITLE, DESC)
    pen = Pen(sheet)
    setup(sheet)
    sheet.gradient("glow", [(0, "live", .55), (.7, "live", .16), (1, "live", .05)])
    sheet.gradient("halo", [(0, "live", .8), (.5, "live", .35), (1, "live", 0)], "radial")
    rows = len(ROOMS) // spec["cols"]
    ground = spec["top"] + rows * STOREY
    points = route(spec)
    motion(sheet, spec, points)
    pen.add('<g clip-path="url(#frame)">')
    sky(pen, ground)
    pen.dot(sheet.w - 120, 90, 46, "sun", .5)
    cloud(pen, 60, 70, .9, .4 if pen.night else .85)
    cloud(pen, sheet.w - 190, 60, .7, .4 if pen.night else .85)
    skyline(pen, ground, "far", 5, (90, 210), 0)
    pen.box(0, ground, sheet.w, sheet.h - ground, "strata3")
    pen.box(0, ground, sheet.w, 10, "leaf")
    shell(pen, spec, rows)
    for i in range(len(ROOMS)):
        room(pen, spec, *corner(spec, i), ROOMS[i], PROPS[i], i + 1)
    basement(pen, spec, ground)
    pipe(pen, points)
    capsule(pen, points[0])
    pen.add("</g>")
    return sheet


if __name__ == "__main__":
    build(draw)
