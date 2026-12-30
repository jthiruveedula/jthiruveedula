"""Project posters for the README's "Selected work": one place each in the same city.

Every poster is 600 x 400 units in two themes; learning-bytes also has a 1200 x 400 banner. The art fills the top, the project name
sits on a band of slate earth below, and the same beacon tower stands on every horizon.
"""
import math
import random

from kit import OUT, ROOT, THEMES, Sheet, measure

WIDTH, HEIGHT, RADIUS = 600, 400, 14
GROUND = 262
BAND = 276
NAME_ROOM = 530
ONE_LINE_MAX, TWO_LINE_SIZE = 80, 56


# --- small helpers ---------------------------------------------------------

def rect(c, x, y, w, h, fill, rx=0, extra=""):
    round_ = f' rx="{rx:g}"' if rx else ""
    return (f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" '
            f'fill="{c.get(fill, fill)}"{round_} {extra}/>')


def path(c, d, fill="none", stroke=None, width=2, extra=""):
    line = ""
    if stroke:
        line = (f' stroke="{c.get(stroke, stroke)}" stroke-width="{width:g}" '
                'stroke-linecap="round" stroke-linejoin="round"')
    return f'<path d="{d}" fill="{c.get(fill, fill)}"{line} {extra}/>'


def circle(c, x, y, r, fill, extra=""):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{c.get(fill, fill)}" {extra}/>'


def poly(c, points, fill, extra=""):
    pts = " ".join(f"{x:g},{y:g}" for x, y in points)
    return f'<polygon points="{pts}" fill="{c.get(fill, fill)}" {extra}/>'


def op(value):
    return f'opacity="{value}"'


def is_night(s):
    return s.theme == "dark"


def glow(s, x, y, r, strength=.55):
    """A pool of lamp light, at night only."""
    if not is_night(s):
        return
    fill = s.gradient("glow", [(0, "window", 1), (1, "window", 0)], kind="radial")
    s.add(circle(s.c, x, y, r, fill, op(strength)))


def move(s, x, y, cls, *parts):
    """Parts drawn about (0, 0), put at (x, y). The inner group is what moves."""
    s.add(f'<g transform="translate({x:g} {y:g})"><g class="{cls}">', *parts, "</g></g>")


def loop(name, seconds, frames, delay=0, ease="ease-in-out"):
    """One looping animation and its class of the same name."""
    body = "".join(f"{at}{{{rule}}}" for at, rule in frames)
    wait = f" {delay:g}s" if delay else ""
    return f".{name}{{animation:{name} {seconds:g}s {ease}{wait} infinite}}@keyframes {name}{{{body}}}"


def shift(x, y):
    return f"transform:translate({x:g}px,{y:g}px)"


# --- shared city -----------------------------------------------------------

def sky(s, floor=BAND):
    """The one quiet sky every poster shares."""
    fill = s.gradient("sky", [(0, "sky_top", 1), (.6, "sky_mid", 1), (1, "sky_low", 1)])
    s.add(rect(s.c, 0, 0, s.w, floor, fill))


def heavens(s, x, y, seed):
    if not is_night(s):
        s.add(circle(s.c, x, y, 28, "sun"))
        return
    rnd = random.Random(seed)
    for _ in range(14 * s.w // WIDTH):
        s.add(circle(s.c, rnd.randint(10, s.w - 10), rnd.randint(8, 130), rnd.choice((1, 1.4, 2)),
                     "cream", op(rnd.choice((".35", ".6")))))
    s.add(circle(s.c, x, y, 24, "sun"))


def cloud(s, x, y, k=1.0, opacity=".9"):
    d = (f"M{x} {y}a{18*k:g} {18*k:g} 0 0 1 {24*k:g} {-16*k:g}"
         f"a{24*k:g} {24*k:g} 0 0 1 {44*k:g} {-2*k:g}"
         f"a{17*k:g} {17*k:g} 0 0 1 {26*k:g} {18*k:g}z")
    s.add(path(s.c, d, "cloud", extra=op(opacity)))


def skyline(s, tower_x, base=GROUND):
    """Far rooftops and the beacon tower that every poster shares."""
    rnd = random.Random(7)
    x, parts = -10, []
    while x < s.w:
        w, h = rnd.randint(34, 62), rnd.randint(16, 46)
        parts.append(rect(s.c, x, base - h, w, h + 14, "far"))
        if is_night(s) and rnd.random() < .3:
            parts.append(rect(s.c, x + 8, base - h + 8, 5, 7, "window", extra=op(".55")))
        x += w + rnd.randint(-4, 8)
    t = tower_x
    parts += [poly(s.c, [(t - 9, base), (t - 6, base - 96), (t + 6, base - 96), (t + 9, base)], "far"),
              rect(s.c, t - 12, base - 102, 24, 8, "far", 2),
              circle(s.c, t, base - 112, 11, "far"),
              circle(s.c, t, base - 112, 5, "window" if is_night(s) else "cream")]
    s.add(f'<g opacity="{".75" if not is_night(s) else ".9"}">' + "".join(parts) + "</g>")


def ground(s, fill="hill", top=GROUND):
    s.add(rect(s.c, 0, top, WIDTH, BAND - top, fill))


def person(s, x, y, k, shirt, arm=0):
    """A small figure standing with feet at (x, y)."""
    c = s.c
    legs = "night" if not is_night(s) else "shade"
    s.add(path(c, f"M{x - 4*k:g} {y}l{3*k:g} {-18*k:g}M{x + 5*k:g} {y}l{-4*k:g} {-18*k:g}",
               stroke=legs, width=4 * k),
          path(c, f"M{x - 8*k:g} {y - 16*k:g}q{0} {-22*k:g} {8*k:g} {-22*k:g}t{8*k:g} {22*k:g}z", shirt),
          circle(c, x, y - 45 * k, 7 * k, "shade" if not is_night(s) else "pink"),
          path(c, f"M{x + 4*k:g} {y - 31*k:g}l{14*k:g} {arm*k:g}", stroke=shirt, width=4 * k))


def name_band(s, lines, top=BAND, biggest=ONE_LINE_MAX):
    """Slate earth under the scene, carrying the project name. The same on every poster."""
    c = s.c
    fill = "strata3"
    s.add(rect(c, 0, top, s.w, HEIGHT - top, fill), rect(c, 0, top, s.w, 6, "teal"))
    if len(lines) == 1:
        size = min(biggest, int(NAME_ROOM / measure(lines[0], 1, "display")))
        rows = [(lines[0], (top + HEIGHT) // 2 + 2 + size * .35, size)]
    else:
        size = min(TWO_LINE_SIZE, int(NAME_ROOM / max(measure(line, 1, "display") for line in lines)))
        rows = [(line, 334 + i * 52, size) for i, line in enumerate(lines)]
    for line, y, size in rows:
        s.text(s.w / 2, round(y), line, size, "display", "cream", "middle", on=fill)


# --- 1. agentkit: the tool workshop ---------------------------------------

def big_tools(s):
    """A hammer, wrench and saw standing up out of the toolbox."""
    c = s.c
    metal = "strata1" if not is_night(s) else "cream"
    s.add('<g transform="rotate(-17 215 150)">',
          rect(c, 204, 46, 22, 112, "marigold", 6),
          path(c, "M170 26h76q10 0 10 10v22q0 6-6 6h-58q-4-20-22-30z", metal), "</g>")
    s.add(path(c, "M283 160V92c-24-8-32-36-18-56q6-9 14-12v32l21 12 21-12V24q10 4 16 13c13 20 4 47-18 55v68z",
               metal))
    s.add('<g transform="rotate(16 390 140)">',
          path(c, "M368 30l44-6 4 112h-40zM368 30l-9 10 9 8-9 10 9 8-9 10 9 8-9 10 9 8-9 10 9 8-9 10 9 8z",
               metal),
          path(c, "M366 128h58q8 0 6 9l-8 36h-44q-14-22-12-45z", "teal"), "</g>")


def toolbox(s):
    c = s.c
    s.add(path(c, "M150 116l18-20h264l18 20z", "night"),
          rect(c, 150, 112, 300, 72, "teal", 10), rect(c, 372, 112, 78, 72, "night", 8, op(".18")),
          rect(c, 150, 112, 300, 16, "marigold", 6),
          rect(c, 264, 126, 72, 24, "cream", 6), rect(c, 286, 135, 28, 6, "coral", 3))


def agentkit(s):
    """One kit leaves the box and lands on all four benches."""
    c = s.c
    s.style(loop("tools", 6, (("0%,6%", shift(0, 0)), ("18%", shift(0, -18)), ("40%,100%", shift(0, 0)))))
    sky(s)
    heavens(s, 524, 58, 11)
    cloud(s, 36, 82, 1.1, ".8" if not is_night(s) else ".5")
    skyline(s, 74)
    ground(s)
    s.add('<g class="tools"><g transform="translate(60 2) scale(.8)">')
    big_tools(s)
    s.add("</g></g>")
    benches = [78 + i * 148 for i in range(4)]
    s.style(loop("hoses", 6, (("0%,8%", "opacity:0"), ("30%,86%", "opacity:1"), ("94%,100%", "opacity:0"))))
    s.add('<g class="hoses">')
    for i, x in enumerate(benches):
        start = 198 + i * 68
        s.add(path(c, f"M{start} 184C{start} 214 {x} 184 {x} 214", stroke="teal", width=5))
    s.add("</g>")
    wood = "wall" if not is_night(s) else "plum"
    for x in benches:
        s.add(rect(c, x - 62, 234, 124, 15, wood, 4),
              rect(c, x - 54, 249, 12, 24, "night"), rect(c, x + 42, 249, 12, 24, "night"))
    for i, x in enumerate(benches):
        away = shift(300 - x, -60)
        s.style(loop(f"kit{i}", 6, (("0%,8%", away + ";opacity:1"), ("42%,86%", shift(0, 0) + ";opacity:1"),
                                    ("94%", shift(0, 0) + ";opacity:0"), ("95%", away + ";opacity:0"),
                                    ("100%", away + ";opacity:1"))))
        move(s, x, 234, f"kit{i}",
             path(c, "M-12-40v-9h24v9", stroke="cream", width=5),
             rect(c, -34, -42, 68, 42, "teal", 7), rect(c, -34, -42, 68, 13, "marigold", 5),
             rect(c, -10, -31, 20, 11, "cream", 3))
    toolbox(s)
    return ["agentkit"]


# --- 2. databricks migration: the aerial cable car -------------------------

def island(s, x, y, w, k, roof):
    """A cloud island with a little depot on it."""
    c = s.c
    house_x = x - w * .24
    s.add(f'<g transform="translate({x} {y}) scale({k}) translate({-x} {-y})">')
    s.add(rect(c, house_x, y - 38, w * .48, 40, "wall"), rect(c, x, y - 38, w * .24, 40, "shade"),
          poly(c, [(house_x - 7, y - 36), (x, y - 62), (x + w * .24 + 7, y - 36)], roof),
          rect(c, x - 26, y - 26, 12, 14, "window"), rect(c, x + 12, y - 26, 12, 14, "window"))
    d = (f"M{x - w/2} {y}h{w}q22 10 0 24q-6 24-{w*.24:g} 18q-{w*.14:g} 22-{w*.32:g} 4"
         f"q-{w*.24:g} 8-{w*.3:g}-14q-{w*.26:g}-4-{w*.14:g}-32z")
    s.add(path(c, d, "cloud" if not is_night(s) else "plum"),
          rect(c, x - w / 2 - 3, y - 4, w + 6, 9, "leaf", 4.5), "</g>")


def gondola(s):
    """The car, hung from its grip at (0, 0)."""
    c = s.c
    parts = [path(c, "M0 0v34", stroke="night" if not is_night(s) else "cream", width=8),
             circle(c, 0, 0, 12, "marigold"),
             rect(c, -64, 30, 128, 92, "coral", 20), rect(c, -50, 46, 100, 46, "cream", 8)]
    for x, key in ((-42, "teal"), (-12, "blue"), (18, "teal")):
        parts.append(rect(c, x, 64, 26, 24, key, 3))
    parts.append(rect(c, -72, 120, 144, 10, "marigold", 5))
    return '<g transform="scale(.76)">' + "".join(parts) + "</g>"


def databricks(s):
    """The loaded car rides from one cloud to the next and back."""
    left, mid, right = shift(-150, 33), shift(0, 0), shift(140, -13)
    s.style(loop("ride", 8, (("0%,10%", left), ("30%", mid), ("50%,60%", right), ("80%", mid),
                             ("100%", left)), -1.5, "linear"))
    sky(s)
    heavens(s, 548, 46, 23)
    skyline(s, 418, 276)
    cloud(s, 150, 58, .8, ".8" if not is_night(s) else ".45")
    ink = "night" if not is_night(s) else "cream"
    s.add(path(s.c, "M88 133v54M510 66v48", stroke="shade" if not is_night(s) else "plum", width=9),
          path(s.c, "M88 133L300 86L510 66", stroke=ink, width=5))
    island(s, 98, 198, 142, 1.22, "teal")
    island(s, 500, 144, 142, 1.18, "teal")
    island(s, 446, 244, 108, 1.1, "strata1" if not is_night(s) else "teal")
    move(s, 300, 86, "ride", gondola(s))
    return ["databricks-", "cross-cloud-migration"]


# --- 3. GenAI-quest: the boss at the gate ----------------------------------

GATE = "M190 262V176a110 108 0 0 1 220 0v86z"


def tower(s, x, y, w, flag):
    c = s.c
    s.add(rect(c, x, y, w, GROUND - y, "wall"), rect(c, x + w * .62, y, w * .38, GROUND - y, "shade"),
          poly(c, [(x - 10, y + 2), (x + w / 2, y - 62), (x + w + 10, y + 2)], "teal"),
          path(c, f"M{x + w/2} {y - 60}v-20", stroke="cream", width=3),
          path(c, f"M{x + w/2} {y - 80}l24 7-24 8z", flag))
    for wy in (y + 22, y + 74):
        s.add(path(c, f"M{x + w/2 - 9} {wy + 24}v-15a9 9 0 0 1 18 0v15z", "window"))


def castle_wall(s):
    c = s.c
    s.add(rect(c, 124, 100, 352, GROUND - 100, "wall"))
    for x in range(124, 460, 44):
        s.add(rect(c, x, 82, 26, 20, "wall"))


BOSS_SCALE = .82


def boss(s):
    """One big friendly-fierce face filling the gateway."""
    c = s.c
    skin = "leaf" if not is_night(s) else "teal"
    s.add(f'<g transform="translate(300 262) scale({BOSS_SCALE}) translate(-300 -262)">')
    s.add(path(c, "M238 140q-44-6-42-66q18 30 62 36zM362 140q44-6 42-66q-18 30-62 36z", "cream"),
          path(c, "M206 262v-84c0-50 40-82 94-82s94 32 94 82v84z", skin),
          path(c, "M350 110c28 14 44 38 44 68v84h-34z", "night", extra=op(".22")))
    for x in (260, 340):
        s.add('<g class="blink">', circle(c, x, 166, 27, "cream"), circle(c, x, 171, 13, "night"),
              circle(c, x + 5, 165, 5, "cream"), "</g>")
    s.add(path(c, "M224 130l66 22M376 130l-66 22", stroke="night", width=11),
          path(c, "M232 208q68 22 136 0q-8 46-68 46t-68-46z", "night"),
          path(c, "M244 212l13 24 14-19zM356 212l-13 24-14-19zM286 219l14 16 14-16z", "cream"),
          "</g>")


def portcullis(s):
    """Drawn raised, its spikes showing under the arch; it drops to the ground."""
    c = s.c
    parts = [rect(c, x - 5, -90, 10, 196, "marigold") for x in range(208, 408, 37)]
    parts += [rect(c, 190, y, 220, 10, "marigold") for y in (-40, 14, 68)]
    parts += [poly(c, [(x - 9, 104), (x + 9, 104), (x, 124)], "marigold") for x in range(208, 408, 37)]
    s.defs.append(f'<clipPath id="gate"><path d="{GATE}"/></clipPath>')
    s.add('<g clip-path="url(#gate)"><g class="gate">', *parts, "</g></g>")


def quest(s):
    """The gate goes up, the boss is there; the gate slams down again."""
    s.style(loop("gate", 7, (("0%,18%", shift(0, 138)), ("36%,80%", shift(0, 0)), ("90%,100%", shift(0, 138))),
                 -5.2)
            + loop("blink", 7, (("0%,55%,63%,100%", "transform:none"), ("59%", "transform:scaleY(.1)")), -5.2)
            + ".blink{transform-box:fill-box;transform-origin:center}")
    sky(s)
    heavens(s, 540, 50, 31)
    cloud(s, 396, 46, .9, ".7" if not is_night(s) else ".45")
    skyline(s, 30)
    ground(s)
    castle_wall(s)
    tower(s, 76, 104, 68, "coral")
    tower(s, 456, 104, 68, "teal")
    s.add(path(s.c, GATE, "night"))
    glow(s, 300, 178, 128, .35)
    boss(s)
    portcullis(s)
    s.add(path(s.c, "M262 262h76l40 14H222z", "shade"))
    person(s, 160, 272, 1.45, "teal", -14)
    s.add(path(s.c, "M187 250l24-60", stroke="cream" if is_night(s) else "strata1", width=7),
          path(s.c, "M181 240l19 8", stroke="marigold", width=6))
    return ["GenAI-quest"]


# --- 4. agent-memory-mcp: the threaded archive -----------------------------

DRAWER_X, DRAWER_Y, DRAWER_W, DRAWER_H = 130, 72, 85, 60
LINKED = ((0, 0), (2, 1), (1, 2), (3, 0), (3, 2))
EDGES = ((0, 1), (1, 2), (0, 2), (1, 3), (1, 4))
TOUR = (0, 1, 3, 1, 4, 1, 2)  # along the threads, then home


def drawer_knob(col, row):
    return DRAWER_X + col * DRAWER_W + DRAWER_W / 2, DRAWER_Y + row * DRAWER_H + DRAWER_H / 2 + 6


def cabinet(s):
    c = s.c
    s.add(rect(c, 116, 56, 368, 212, "strata1", 10),
          rect(c, 104, 46, 392, 18, "leaf", 6))
    for col in range(4):
        for row in range(3):
            x, y = DRAWER_X + col * DRAWER_W, DRAWER_Y + row * DRAWER_H
            s.add(rect(c, x + 4, y + 4, DRAWER_W - 8, DRAWER_H - 8, "wall", 5),
                  rect(c, x + 24, y + 12, DRAWER_W - 48, 10, "teal" if (col, row) in LINKED else "shade", 2))
    s.add(rect(c, 128, 266, 18, 10, "night"), rect(c, 454, 266, 18, 10, "night"))


def threads(s):
    """The knowledge graph: drawers joined knob to knob, and one memory travelling it."""
    c = s.c
    nodes = [drawer_knob(*cell) for cell in LINKED]
    for a, b in EDGES:
        (ax, ay), (bx, by) = nodes[a], nodes[b]
        s.add(path(c, f"M{ax:g} {ay:g}L{bx:g} {by:g}", stroke="teal", width=6))
    for x, y in nodes:
        s.add(circle(c, x, y, 12, "teal"), circle(c, x, y, 5, "cream"))
    hx, hy = nodes[0]
    frames = []
    for i, n in enumerate(TOUR):
        at = i * 100 / len(TOUR)
        x, y = nodes[n]
        frames.append((f"{at:.1f}%,{at + 4:.1f}%", shift(x - hx, y - hy)))
    frames.append(("100%", shift(0, 0)))
    s.style(loop("recall", 8, frames, -3))
    move(s, hx, hy, "recall", circle(c, 0, 0, 24, "live", op(".3")), circle(c, 0, 0, 17, "live"),
         path(c, "M-7-4h14M-7 4h9", stroke="night", width=3))


def cat(s, x, y):
    """A cat lying in a loaf, low enough to keep its ears inside the card."""
    c = s.c
    coat = "night" if not is_night(s) else "blue"
    s.add(path(c, f"M{x + 22} {y - 5}q32 4 28-22", stroke=coat, width=7, extra='class="tail"'),
          path(c, f"M{x - 18} {y}q-2-24 24-24t26 24z", coat),
          circle(c, x - 12, y - 17, 11, coat),
          path(c, f"M{x - 22} {y - 21}l1-14 10 9zM{x - 2} {y - 21}l-1-14-10 9z", coat),
          circle(c, x - 16, y - 18, 2.2, "cream"), circle(c, x - 8, y - 18, 2.2, "cream"))


def database(s, x, y):
    """Stacked discs on the cabinet: the store underneath it all."""
    c = s.c
    for i, key in enumerate(("teal", "leaf", "teal")):
        top = y - i * 10
        s.add(path(c, f"M{x - 30} {top - 9}v9a30 6 0 0 0 60 0v-9z", key),
              f'<ellipse cx="{x}" cy="{top - 9}" rx="30" ry="6" fill="{c["cream"]}"/>')


def memory(s):
    """One memory runs the threads from drawer to drawer."""
    s.style(loop("tail", 4, (("0%,100%", "transform:none"), ("50%", "transform:rotate(16deg)")))
            + ".tail{transform-box:fill-box;transform-origin:0 100%}")
    sky(s)
    heavens(s, 546, 50, 41)
    cloud(s, 22, 62, .9, ".75" if not is_night(s) else ".4")
    skyline(s, 552)
    ground(s)
    cabinet(s)
    threads(s)
    database(s, 222, 46)
    cat(s, 414, 46)
    return ["agent-memory-mcp"]


# --- 5. genai-data-platform: the school over the pipes ---------------------

def school(s):
    c = s.c
    front, side = ("wall", "shade")
    s.add(rect(c, 132, 92, 336, 92, front), rect(c, 394, 92, 74, 92, side, extra=op(".8")),
          rect(c, 118, 84, 364, 14, "cream", 3),
          poly(c, [(212, 86), (300, 26), (388, 86)], "teal"),
          circle(c, 300, 63, 15, "cream"), path(c, "M300 54v9h8", stroke="night", width=3),
          path(c, "M300 26V8", stroke="night" if not is_night(s) else "cream", width=3),
          path(c, "M300 8l30 8-30 9z", "coral"))
    lit = "window" if is_night(s) else "sun"
    for i, x in enumerate((148, 200, 366, 418)):
        arch = f"M{x} 168v-42a17 17 0 0 1 34 0v42z"
        s.add(path(c, arch, "strata3" if is_night(s) else "window"),
              path(c, arch, lit, extra=f'class="lesson" style="animation-delay:{i * .9 - 6:g}s"'),
              path(c, f"M{x + 17} 110v58M{x} 140h34", stroke="cream", width=3))
    s.add(path(c, "M266 184v-48a34 34 0 0 1 68 0v48z", "night"),
          path(c, "M272 184v-47a28 28 0 0 1 25-28v75z", "teal"),
          path(c, "M328 184v-47a28 28 0 0 0-25-28v75z", "teal"),
          rect(c, 120, 182, 360, 10, "cream", 2))


def pipes(s):
    """Cutaway ground: the pipes the school stands on, data moving through the big one."""
    c = s.c
    s.add(rect(c, 0, 192, WIDTH, BAND - 192, "strata5" if is_night(s) else "strata2"),
          rect(c, 0, 186, WIDTH, 8, "leaf"))
    for x in (178, 300, 422):
        s.add(path(c, f"M{x} 190V222", stroke="teal", width=34), rect(c, x - 24, 196, 48, 10, "cream", 3))
    s.add(rect(c, -10, 216, WIDTH + 20, 52, "teal"), rect(c, -10, 256, WIDTH + 20, 12, "night", extra=op(".2")))
    s.add('<g class="haul">')
    for i in range(6):
        x = -135 + i * 150
        s.add(rect(c, x, 224, 58, 34, "live", 7), rect(c, x + 12, 237, 34, 8, "night", 3, op(".55")))
    s.add("</g>")
    for x in (92, 508):
        s.add(rect(c, x - 9, 210, 18, 64, "cream", 4))


def platform(s):
    """Blocks of data ride the pipe under the school while its lessons light up."""
    s.style(loop("haul", 3, (("0%", shift(0, 0)), ("100%", shift(150, 0))), 0, "linear")
            + loop("lesson", 6, (("0%,55%", "opacity:1"), ("68%,86%", "opacity:.12"), ("100%", "opacity:1"))))
    sky(s)
    heavens(s, 74, 54, 53)
    cloud(s, 448, 60, 1.1, ".9" if not is_night(s) else ".5")
    skyline(s, 540, 188)
    pipes(s)
    glow(s, 300, 150, 190, .25)
    school(s)
    return ["genai-data-platform"]


# --- 6. kids-memory-games: the card playground -----------------------------

CARD_W, CARD_H = 112, 156


def star(cx, cy, r):
    pts = []
    for i in range(10):
        a = math.pi * i / 5 - math.pi / 2
        k = r if i % 2 == 0 else r * .48
        pts.append((round(cx + k * math.cos(a), 1), round(cy + k * math.sin(a), 1)))
    return pts


def card_face(c):
    """A star face, drawn standing on (0, 0)."""
    mid = -CARD_H / 2
    return "".join((
        card_shadow(c),
        rect(c, -CARD_W / 2, -CARD_H, CARD_W, CARD_H, "cream", 14),
        poly(c, star(0, mid + 3, 45), "coral"),
        circle(c, -11, mid, 4, "night"), circle(c, 11, mid, 4, "night"),
        path(c, f"M-11 {mid + 12}q11 10 22 0", stroke="night", width=3.5)))


def card_back(c):
    mid = -CARD_H / 2
    return "".join((
        card_shadow(c),
        rect(c, -CARD_W / 2, -CARD_H, CARD_W, CARD_H, "cream", 14),
        rect(c, 9 - CARD_W / 2, 9 - CARD_H, CARD_W - 18, CARD_H - 18, "teal", 9),
        poly(c, [(0, mid - 38), (30, mid), (0, mid + 38), (-30, mid)], "cream", op(".9")),
        circle(c, 0, mid, 13, "teal")))


def card_shadow(c):
    return rect(c, 8 - CARD_W / 2, 6 - CARD_H, CARD_W, CARD_H, "night", 14, op(".2"))


def card(s, x, tilt, inner, y=250):
    s.add(f'<g transform="translate({x} {y}) rotate({tilt})">', *inner, "</g>")


def games(s):
    """One card turns over, then its partner: a match. Then both turn back."""
    up, edge = "transform:translateY(0) scaleX(1)", "transform:translateY(-22px) scaleX(0)"
    down = "transform:translateY(0) scaleX(0)"
    high = "transform:translateY(-22px) scaleX(1)"
    s.style(loop("face", 6.5, (("0%,34%", up), ("41%", edge), ("42%,78%", down), ("79%", edge),
                               ("86%,100%", up)))
            + loop("turn", 6.5, (("0%,40%", down), ("41%", edge), ("48%,72%", high), ("79%", edge),
                                 ("80%,100%", down)))
            + ".turn{transform:scaleX(0)}.late{animation-delay:-5.9s}"
            + loop("ball", 3.2, (("0%,100%", shift(0, 0)), ("50%", shift(0, -20)))))
    sky(s)
    heavens(s, 536, 46, 61)
    cloud(s, 246, 52, 1.1, ".9" if not is_night(s) else ".5")
    skyline(s, 566)
    ground(s, "hill", 236)
    s.add(path(s.c, "M0 258q150-20 300 0t300 0v18H0z", "leaf"))
    glow(s, 300, 160, 190, .3)
    c = s.c
    card(s, 120, -10, [card_back(c)], 256)
    for x, tilt, late in ((238, -3, ""), (362, 4, " late")):
        card(s, x, tilt, [f'<g class="face{late}">', card_face(c), "</g>",
                          f'<g class="turn{late}">', card_back(c), "</g>"], 238)
    card(s, 480, 11, [card_back(c)], 256)
    person(s, 36, 272, 1.25, "teal", -12)
    person(s, 566, 272, 1.25, "marigold", 2)
    move(s, 300, 256, "ball", circle(c, 0, 0, 16, "teal"), path(c, "M-14-6q14 9 28 0", stroke="cream", width=4))
    return ["kids-memory-games"]


# --- learning-bytes: the open-air learning lab ------------------------------

BANNER_BAND, BANNER_NAME = 312, 68


def gear(s, x, y, r, teeth, fill, cls):
    """A cog drawn about its own centre, so it turns in place."""
    pts = []
    for i in range(teeth * 4):
        a = math.tau * (i + .5) / (teeth * 4)
        k = r if i % 4 < 2 else r * .8
        pts.append((round(k * math.cos(a), 1), round(k * math.sin(a), 1)))
    move(s, x, y, cls, poly(s.c, pts, fill), circle(s.c, 0, 0, r * .42, "night", op(".8")),
         path(s.c, f"M{-r * .42:g} 0h{r * .84:g}M0 {-r * .42:g}v{r * .84:g}", stroke=fill, width=r * .12),
         circle(s.c, 0, 0, r * .14, fill))


def silo(s, x, base, w, h):
    """Storage: a tank cut open to show the blocks stacked inside."""
    c = s.c
    top = base - h
    s.add(rect(c, x, top, w, h, "wall", 8), rect(c, x + w * .7, top, w * .3, h, "shade", 8),
          path(c, f"M{x - 6} {top + 6}q{w / 2 + 6} {-42} {w + 12} 0z", "teal"),
          rect(c, x + 12, top + 18, w - 24, h - 32, "night", 6))
    rows = int((h - 40) // 34)
    cell = (w - 32) / 2
    for row in range(rows):
        for col in range(2):
            s.add(rect(c, x + 18 + col * cell, base - 48 - row * 34, cell - 4, 27,
                       ("teal", "blue", "leaf")[(row + col) % 3], 4))


def machine(s, x, base, w, h):
    """The engine: a housing cut open so the belt can run through its cogs."""
    c = s.c
    top = base - h
    s.add(rect(c, x, top, w, h, "strata1", 14), rect(c, x - 8, top - 6, w + 16, 14, "teal", 7),
          rect(c, x + 18, top + 20, w - 36, h - 34, "night", 10))


def jambs(s, x, base, w, h, mouth_top, mouth_bottom):
    """The housing's two sides, in front of the belt, so blocks pass in and out."""
    c = s.c
    top = base - h
    for side in (x, x + w - 18):
        s.add(rect(c, side, top + 8, 18, mouth_top - top - 8, "strata1"),
              rect(c, side, mouth_bottom, 18, base - mouth_bottom, "strata1"),
              rect(c, side - 3, mouth_top - 8, 24, 8, "teal", 3))


def belt(s, x0, x1, y, size, spacing, first, count, floor):
    """Big blocks on a belt. Each pull of the lever carries them one place along."""
    c = s.c
    w, h = size
    metal = "plum" if is_night(s) else "strata1"
    s.add(rect(c, x0, y, x1 - x0, 16, metal, 8))
    for x in range(x0 + 40, x1, 170):
        s.add(rect(c, x - 4, y + 14, 8, floor - y - 14, metal), circle(c, x, y + 8, 4, "cream"))
    s.defs.append(f'<clipPath id="run"><rect x="{x0}" y="0" width="{x1 - x0}" height="{y}"/></clipPath>')
    s.add('<g clip-path="url(#run)"><g class="ride">')
    for i in range(count):
        x = first + i * spacing
        s.add(rect(c, x, y - h, w, h, "live", 7), rect(c, x + 10, y - h + 11, w - 20, 7, "night", 3, op(".55")),
              rect(c, x + 10, y - h + 25, (w - 20) * .6, 7, "night", 3, op(".55")))
    s.add("</g></g>")


def lever(s, x, base, arm):
    c = s.c
    ink = "strata1" if not is_night(s) else "cream"
    move(s, x, base - 12, "pull", path(c, f"M0 0v{-arm}", stroke=ink, width=10),
         circle(c, 0, -arm, 15, "coral"))
    s.add(path(c, f"M{x - 26} {base}q0-26 26-26t26 26z", "night"), circle(c, x, base - 12, 5, "marigold"))


def helper(s, x, base, k):
    """A small AI helper that jumps for joy when a block reaches it."""
    c = s.c
    glow(s, x, base - 60 * k, 70 * k, .4)
    s.add(f'<g transform="translate({x} {base}) scale({k})">',
          rect(c, -22, -16, 14, 16, "night", 4), rect(c, 8, -16, 14, 16, "night", 4),
          '<g class="cheer">',
          path(c, "M-28-58l-18 24", stroke="cream", width=10), circle(c, -46, -32, 9, "marigold"),
          '<g transform="translate(28 -58)"><g class="wave">',
          path(c, "M0 0q24-4 22-34", stroke="cream", width=10), circle(c, 22, -38, 9, "marigold"),
          "</g></g>",
          rect(c, -30, -70, 60, 58, "cream", 18), rect(c, 8, -70, 22, 58, "shade", 14, op(".5")),
          circle(c, 0, -40, 11, "teal"), circle(c, 0, -40, 11, "live", 'class="got"'),
          path(c, "M0-132v-16", stroke="cream", width=4), circle(c, 0, -152, 8, "coral"),
          rect(c, -38, -134, 76, 60, "cream", 22), rect(c, -29, -125, 58, 40, "night", 14),
          circle(c, -13, -108, 7, "window" if is_night(s) else "glass"),
          circle(c, 13, -108, 7, "window" if is_night(s) else "glass"),
          path(c, "M-10-95q10 8 20 0", stroke="cream", width=3.5),
          "</g></g>")


def lab_motion(s, spacing):
    """Eight seconds: pull, carry, cheer, reset."""
    back, pulled = "transform:rotate(-34deg)", "transform:rotate(34deg)"
    s.style(loop("pull", 8, (("0%,6%", back), ("16%,70%", pulled), ("84%,100%", back)))
            + ".pull{transform:rotate(-34deg)}"
            + loop("ride", 8, (("0%,16%", shift(0, 0)), ("68%,100%", shift(spacing, 0))))
            + loop("cheer", 8, (("0%,66%", shift(0, 0)), ("72%", shift(0, -22)), ("77%", shift(0, 0)),
                                ("82%", shift(0, -14)), ("87%,100%", shift(0, 0))))
            + loop("wave", 8, (("0%,66%", "transform:none"), ("74%,86%", "transform:rotate(-32deg)"),
                               ("94%,100%", "transform:none")))
            + loop("got", 8, (("0%,64%", "opacity:0"), ("70%,88%", "opacity:1"), ("96%,100%", "opacity:0")))
            + ".got{opacity:0}"
            + loop("turning", 8, (("to", "transform:rotate(360deg)"),), 0, "linear")
            + loop("counter", 8, (("to", "transform:rotate(-360deg)"),), 0, "linear"))


def lab_sky(s, floor, seed, sun_x):
    sky(s, floor)
    heavens(s, sun_x, 52, seed)


def lawn(s, top, floor):
    s.add(rect(s.c, 0, top, s.w, floor - top, "ground"), rect(s.c, 0, top, s.w, 6, "leaf"))


def lab_banner(s):
    """1200 wide: storage, the lever, the belt through the cogs, the helper."""
    base = 290
    lab_motion(s, 240)
    lab_sky(s, BANNER_BAND, 71, 900)
    cloud(s, 250, 70, 1.1, ".85" if not is_night(s) else ".4")
    skyline(s, 1160, base)
    lawn(s, base, BANNER_BAND)
    machine(s, 460, base, 290, 248)
    gear(s, 564, 122, 62, 12, "cream", "turning")
    gear(s, 670, 130, 42, 8, "marigold", "counter")
    gear(s, 606, 252, 30, 8, "teal", "counter")
    belt(s, 172, 1012, 214, (64, 48), 240, -50, 5, base)
    jambs(s, 460, base, 290, 248, 158, 236)
    silo(s, 40, base, 140, 222)
    person(s, 230, base + 14, 1.65, "teal", -10)
    lever(s, 308, base + 8, 72)
    person(s, 900, base + 14, 1.55, "teal", -18)
    helper(s, 1068, base, 1.35)


def lab_card(s):
    """600 wide: the same run, closer together."""
    base = 256
    lab_motion(s, 130)
    lab_sky(s, BAND, 73, 424)
    cloud(s, 112, 58, .9, ".85" if not is_night(s) else ".4")
    skyline(s, 572, base)
    lawn(s, base, BAND)
    machine(s, 214, base, 182, 214)
    gear(s, 284, 106, 46, 12, "cream", "turning")
    gear(s, 355, 112, 29, 8, "marigold", "counter")
    gear(s, 305, 227, 22, 8, "teal", "counter")
    belt(s, 100, 462, 192, (52, 42), 130, 8, 4, base)
    jambs(s, 214, base, 182, 214, 142, 214)
    silo(s, 18, base, 96, 182)
    person(s, 120, base + 16, 1.5, "teal", -10)
    lever(s, 180, base + 12, 62)
    helper(s, 508, base + 8, 1.2)


def learning(s):
    if s.layout == "wide":
        lab_banner(s)
    else:
        lab_card(s)
    return ["learning-bytes"]


# --- assembly --------------------------------------------------------------

POSTERS = {
    "learning-bytes": (
        learning, "An open-air learning lab where a visitor works a lever on a giant cutaway machine, "
                  "with data storage at one end and a small AI helper at the other."),
    "agentkit": (agentkit, "A workshop: one giant toolbox of tools feeding four work benches."),
    "databricks-cross-cloud-migration": (
        databricks, "A cable car carrying crates between three islands floating on clouds."),
    "genai-quest": (quest, "A castle with a huge horned boss filling the gate and a small hero facing it."),
    "agent-memory-mcp": (
        memory, "An archive cabinet whose drawers are joined by threads, with a small database on top."),
    "genai-data-platform": (platform, "A school building standing over a cutaway of large data pipes."),
    "kids-memory-games": (games, "A playground of giant memory cards, two of them turned to a matching star."),
}
TITLES = {"genai-quest": "GenAI-quest"}
BANNERS = ("learning-bytes",)


def draw(slug, theme, layout="narrow"):
    scene, desc = POSTERS[slug]
    name = TITLES.get(slug, slug)
    suffix = "-wide" if layout == "wide" else ""
    s = Sheet(f"poster-{slug}{suffix}", theme, layout, HEIGHT, name, desc)
    s.defs.append(f'<clipPath id="card"><rect width="{s.w}" height="{HEIGHT}" rx="{RADIUS}"/></clipPath>')
    s.add('<g clip-path="url(#card)">')
    lines = scene(s)
    wide = {"top": BANNER_BAND, "biggest": BANNER_NAME} if suffix else {}
    name_band(s, lines, **wide)
    s.add("</g>")
    return s


def save(sheet):
    """Unlike the kit's save(), narrow files get no suffix; a banner's sheet name already ends in "-wide"."""
    out = OUT / f"{sheet.name}-{sheet.theme}.svg"
    out.write_text(sheet.render(), encoding="utf-8")
    return out


def main():
    jobs = [(slug, "narrow") for slug in POSTERS] + [(slug, "wide") for slug in BANNERS]
    for slug, layout in jobs:
        for theme in THEMES:
            out = save(draw(slug, theme, layout))
            print(f"{out.relative_to(ROOT)}  {out.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
