"""Six project posters for the README's "Selected work": one place each in the same city.

Every poster is 600 x 400 units in two themes. The art fills the top, the project name
sits on a band of coloured earth below, and the same beacon tower stands on every horizon.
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


def flow(s, d, width=5):
    """A track with data moving along it."""
    s.add(path(s.c, d, stroke="live", width=width, extra='opacity=".35"'),
          path(s.c, d, stroke="live", width=width, extra='class="flow" stroke-dasharray="3 17"'))


def glow(s, x, y, r, strength=.55):
    """A pool of lamp light, at night only."""
    if not is_night(s):
        return
    fill = s.gradient("glow", [(0, "window", 1), (1, "window", 0)], kind="radial")
    s.add(circle(s.c, x, y, r, fill, op(strength)))


# --- shared city -----------------------------------------------------------

def sky(s, top, mid, low, tint=None):
    """Sky wash in the poster's own hue, plus sun or moon and stars."""
    fill = s.gradient("sky", [(0, top, 1), (.6, mid, 1), (1, low, 1)])
    s.add(rect(s.c, 0, 0, WIDTH, BAND, fill))
    if tint:
        s.add(rect(s.c, 0, 0, WIDTH, BAND, tint[0], extra=op(tint[1])))


def heavens(s, x, y, seed):
    if not is_night(s):
        s.add(circle(s.c, x, y, 30, "sun"), circle(s.c, x, y, 42, "sun", op(".25")))
        return
    rnd = random.Random(seed)
    for _ in range(34):
        s.add(circle(s.c, rnd.randint(10, 590), rnd.randint(8, 150), rnd.choice((1, 1.4, 2.1)),
                     "cream", op(rnd.choice((".35", ".6", ".9")))))
    s.add(circle(s.c, x, y, 25, "sun"), circle(s.c, x - 8, y - 5, 6, "shade", op(".25")),
          circle(s.c, x + 7, y + 8, 4, "shade", op(".25")))


def cloud(s, x, y, k=1.0, opacity=".9", cls="drift"):
    d = (f"M{x} {y}a{18*k:g} {18*k:g} 0 0 1 {24*k:g} {-16*k:g}"
         f"a{24*k:g} {24*k:g} 0 0 1 {44*k:g} {-2*k:g}"
         f"a{17*k:g} {17*k:g} 0 0 1 {26*k:g} {18*k:g}z")
    s.add(f'<g class="{cls}">' + path(s.c, d, "cloud", extra=op(opacity)) + "</g>")


def skyline(s, tower_x, base=GROUND):
    """Far rooftops and the beacon tower that every poster shares."""
    rnd = random.Random(7)
    x, parts = -10, []
    while x < WIDTH:
        w, h = rnd.randint(26, 52), rnd.randint(16, 50)
        parts.append(rect(s.c, x, base - h, w, h + 14, "far"))
        if is_night(s) and rnd.random() < .7:
            parts.append(rect(s.c, x + 8, base - h + 8, 5, 7, "window", extra=op(".8")))
        x += w + rnd.randint(-4, 8)
    t = tower_x
    parts += [poly(s.c, [(t - 9, base), (t - 6, base - 96), (t + 6, base - 96), (t + 9, base)], "far"),
              rect(s.c, t - 12, base - 102, 24, 8, "far", 2),
              circle(s.c, t, base - 112, 11, "far"),
              circle(s.c, t, base - 112, 5, "window" if is_night(s) else "cream"),
              path(s.c, f"M{t} {base - 123}v-14", stroke="far", width=3)]
    s.add(f'<g opacity="{".75" if not is_night(s) else ".9"}">' + "".join(parts) + "</g>")


def ground(s, fill="ground", top=GROUND):
    s.add(rect(s.c, 0, top, WIDTH, BAND - top, fill))


def person(s, x, y, k, shirt, arm=0):
    """A small figure standing with feet at (x, y)."""
    c = s.c
    s.add(path(c, f"M{x - 4*k:g} {y}l{3*k:g} {-18*k:g}M{x + 5*k:g} {y}l{-4*k:g} {-18*k:g}",
               stroke="night", width=4 * k),
          path(c, f"M{x - 8*k:g} {y - 16*k:g}q{0} {-22*k:g} {8*k:g} {-22*k:g}t{8*k:g} {22*k:g}z", shirt),
          circle(c, x, y - 45 * k, 7 * k, "shade" if not is_night(s) else "pink"),
          path(c, f"M{x + 4*k:g} {y - 31*k:g}l{14*k:g} {arm*k:g}", stroke=shirt, width=4 * k))


def name_band(s, lines, fill, text_color, stripes):
    """Coloured earth under the scene, carrying the project name."""
    c = s.c
    s.add(rect(c, 0, BAND, WIDTH, HEIGHT - BAND, fill))
    for i, key in enumerate(stripes):
        s.add(rect(c, 0, BAND + i * 6, WIDTH, 6, key))
    if len(lines) == 1:
        size = min(ONE_LINE_MAX, int(NAME_ROOM / measure(lines[0], 1, "display")))
        rows = [(lines[0], 340 + size * .35, size)]
    else:
        size = min(TWO_LINE_SIZE, int(NAME_ROOM / max(measure(line, 1, "display") for line in lines)))
        rows = [(line, 334 + i * 52, size) for i, line in enumerate(lines)]
    for line, y, size in rows:
        s.text(WIDTH / 2, round(y), line, size, "display", text_color, "middle", on=fill)


# --- 1. agentkit: the tool workshop ---------------------------------------

def big_tools(s):
    """A hammer, wrench and saw standing up out of the toolbox."""
    c = s.c
    s.add('<g transform="rotate(-17 215 150)">',
          rect(c, 204, 46, 22, 112, "marigold", 6), rect(c, 215, 46, 11, 112, "night", 4, op(".18")),
          path(c, "M170 26h76q10 0 10 10v22q0 6-6 6h-58q-4-20-22-30z", "night" if not is_night(s) else "cream"),
          "</g>")
    s.add(path(c, "M283 160V92c-24-8-32-36-18-56q6-9 14-12v32l21 12 21-12V24q10 4 16 13c13 20 4 47-18 55v68z",
               "cream"),
          path(c, "M300 68v92h17V92c22-8 31-35 18-55q-6-9-14-13v32z", "shade"))
    s.add('<g transform="rotate(16 390 140)">',
          path(c, "M368 30l44-6 4 112h-40z", "cream" if not is_night(s) else "glass"),
          path(c, "M368 30l-9 10 9 8-9 10 9 8-9 10 9 8-9 10 9 8-9 10 9 8-9 10 9 8z",
               "cream" if not is_night(s) else "glass"),
          path(c, "M366 128h58q8 0 6 9l-8 36h-44q-14-22-12-45z", "teal"),
          rect(c, 387, 141, 22, 18, "night", 8, op(".55")),
          "</g>")


def toolbox(s):
    c = s.c
    s.add(path(c, "M150 116l18-20h264l18 20z", "night"))
    s.add(rect(c, 150, 112, 300, 72, "teal", 10), rect(c, 372, 112, 78, 72, "night", 8, op(".25")),
          rect(c, 150, 112, 300, 18, "marigold", 6),
          rect(c, 264, 123, 72, 24, "cream", 6), rect(c, 286, 132, 28, 6, "night", 3))


def benches(s):
    """Four benches, each fed by its own line from the one box."""
    c = s.c
    shades = ("marigold", "blue", "pink", "plum")
    for i, key in enumerate(shades):
        x = 78 + i * 148
        start = 198 + i * 68
        flow(s, f"M{start} 184C{start} 214 {x} 184 {x} 214", 6)
        glow(s, x, 222, 52, .55)
        s.add(rect(c, x - 34, 208, 68, 26, key, 6), rect(c, x - 22, 215, 44, 5, "cream", 2),
              rect(c, x - 62, 234, 124, 15, "cream", 4),
              rect(c, x - 54, 249, 12, 24, "night"), rect(c, x + 42, 249, 12, 24, "night"))


def agentkit(s):
    night = is_night(s)
    if night:
        sky(s, "sky_top", "strata2", "coral")
    else:
        sky(s, "coral", "coral", "sky_low")
    heavens(s, 524, 58, 11)
    cloud(s, 36, 82, 1.1, ".85" if not night else ".6")
    skyline(s, 74)
    ground(s)
    s.add('<g transform="translate(60 2) scale(.8)">')
    big_tools(s)
    s.add("</g>")
    toolbox(s)
    benches(s)
    return ["agentkit"], "strata1", "cream", ("marigold", "coral")


# --- 2. databricks migration: the aerial cable car -------------------------

def island(s, x, y, w, k, roof, flag):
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
          rect(c, x - w / 2 - 3, y - 4, w + 6, 9, flag, 4.5), "</g>")


def gondola(s):
    c = s.c
    s.add('<g class="sway">',
          path(c, "M300 88v34", stroke="night" if not is_night(s) else "cream", width=7),
          circle(c, 300, 88, 11, "marigold"),
          rect(c, 236, 118, 128, 92, "coral", 20), rect(c, 322, 118, 42, 92, "strata1", 20, op(".75")),
          rect(c, 250, 134, 100, 44, "glass", 8),
          path(c, "M283 134v44M317 134v44", stroke="coral", width=6))
    for x, y, key in ((257, 160, "teal"), (288, 160, "marigold"), (323, 160, "blue"), (272, 144, "plum")):
        s.add(rect(c, x, y, 22, 16, key, 2))
    s.add(rect(c, 228, 208, 144, 10, "marigold", 5), "</g>")


def databricks(s):
    night = is_night(s)
    if night:
        sky(s, "strata5", "sky_top", "blue")
    else:
        sky(s, "blue", "sky_top", "sky_mid")
    heavens(s, 548, 46, 23)
    skyline(s, 418, 276)
    cloud(s, 150, 58, .8, ".8" if not night else ".55")
    cloud(s, 396, 250, 1.3, ".7" if not night else ".45")
    cable = "M88 133L300 86L510 66"
    s.add(path(s.c, cable, stroke="night" if not night else "cream", width=4))
    s.add(path(s.c, "M88 133v54M510 66v48", stroke="shade", width=9))
    flow(s, "M88 133L300 86L510 66", 7)
    island(s, 98, 198, 142, 1.22, "teal", "leaf")
    island(s, 500, 144, 142, 1.18, "marigold", "leaf")
    island(s, 446, 244, 108, 1.1, "coral", "leaf")
    gondola(s)
    return ["databricks-", "cross-cloud-migration"], "blue" if not night else "strata5", "cream", ("marigold",)


# --- 3. GenAI-quest: the boss at the gate ----------------------------------

def tower(s, x, y, w, roof):
    c = s.c
    s.add(rect(c, x, y, w, GROUND - y, "wall"), rect(c, x + w * .62, y, w * .38, GROUND - y, "shade"),
          poly(c, [(x - 10, y + 2), (x + w / 2, y - 62), (x + w + 10, y + 2)], roof),
          path(c, f"M{x + w/2} {y - 60}v-20", stroke="cream", width=3),
          path(c, f"M{x + w/2} {y - 80}l24 7-24 8z", "marigold", extra='class="wave"'))
    for wy in (y + 22, y + 74):
        s.add(path(c, f"M{x + w/2 - 9} {wy + 24}v-15a9 9 0 0 1 18 0v15z", "window"))


def castle_wall(s):
    c = s.c
    s.add(rect(c, 124, 100, 352, GROUND - 100, "wall"))
    for x in range(124, 460, 44):
        s.add(rect(c, x, 82, 26, 20, "wall"))
    for x, y in ((140, 128), (158, 200), (432, 146), (410, 224), (146, 238), (444, 100)):
        s.add(rect(c, x, y, 26, 10, "shade", 3))


BOSS_SCALE = .82


def boss(s):
    """One big friendly-fierce face filling the gateway."""
    c = s.c
    skin = "leaf" if not is_night(s) else "teal"
    s.add(path(c, "M190 262V176a110 108 0 0 1 220 0v86z", "night"))
    glow(s, 300, 178, 128, .35)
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


def quest(s):
    night = is_night(s)
    if night:
        sky(s, "sky_top", "strata3", "plum")
    else:
        sky(s, "plum", "plum", "pink")
    heavens(s, 540, 50, 31)
    cloud(s, 396, 46, .9, ".7" if not night else ".45")
    skyline(s, 30)
    ground(s)
    castle_wall(s)
    tower(s, 76, 104, 68, "coral")
    tower(s, 456, 104, 68, "coral")
    boss(s)
    s.add(path(s.c, "M262 262h76l40 14H222z", "shade"))
    person(s, 160, 272, 1.45, "marigold", -14)
    s.add(path(s.c, "M187 250l24-60", stroke="cream", width=7),
          path(s.c, "M181 240l19 8", stroke="marigold", width=6))
    return ["GenAI-quest"], "plum" if not night else "strata3", "cream", ("coral", "marigold")


# --- 4. agent-memory-mcp: the threaded archive -----------------------------

DRAWER_X, DRAWER_Y, DRAWER_W, DRAWER_H = 130, 72, 85, 60
LINKED = ((0, 0), (2, 1), (1, 2), (3, 0), (3, 2))


def drawer_knob(col, row):
    return DRAWER_X + col * DRAWER_W + DRAWER_W / 2, DRAWER_Y + row * DRAWER_H + DRAWER_H / 2 + 6


def cabinet(s):
    c = s.c
    s.add(rect(c, 116, 56, 368, 212, "strata1", 10),
          rect(c, 104, 46, 392, 18, "marigold", 6))
    for col in range(4):
        for row in range(3):
            x, y = DRAWER_X + col * DRAWER_W, DRAWER_Y + row * DRAWER_H
            lit = (col, row) in LINKED
            s.add(rect(c, x + 4, y + 4, DRAWER_W - 8, DRAWER_H - 8, "wall", 5),
                  rect(c, x + 24, y + 12, DRAWER_W - 48, 10, "window" if lit else "shade", 2))
    s.add(rect(c, 128, 266, 18, 10, "night"), rect(c, 454, 266, 18, 10, "night"))


def threads(s):
    """The knowledge graph: drawers joined knob to knob."""
    c = s.c
    nodes = [drawer_knob(*cell) for cell in LINKED]
    edges = ((0, 1), (1, 2), (0, 2), (1, 3), (1, 4))
    ink = "coral" if not is_night(s) else "cream"
    for a, b in edges:
        (ax, ay), (bx, by) = nodes[a], nodes[b]
        d = f"M{ax:g} {ay:g}L{bx:g} {by:g}"
        s.add(path(c, d, stroke=ink, width=5),
              path(c, d, stroke="live", width=5, extra='class="flow" stroke-dasharray="6 16"'))
    for x, y in nodes:
        glow(s, x, y, 28, .7)
        s.add(circle(c, x, y, 13, ink), circle(c, x, y, 6, "cream" if ink == "coral" else "coral"))


def cat(s, x, y):
    c = s.c
    coat = "night" if not is_night(s) else "wall"
    s.add(path(c, f"M{x + 24} {y - 6}q30 2 24-28", stroke=coat, width=7, extra='class="wave"'),
          path(c, f"M{x - 16} {y}q-4-30 20-30t24 30z", coat),
          circle(c, x - 8, y - 32, 13, coat),
          path(c, f"M{x - 20} {y - 36}l1-18 12 11zM{x + 3} {y - 36}l-2-18-11 11z", coat),
          circle(c, x - 13, y - 33, 2.4, "live" if is_night(s) else "cream"),
          circle(c, x - 3, y - 33, 2.4, "live" if is_night(s) else "cream"))


def database(s, x, y):
    """Stacked discs on the cabinet: the store underneath it all."""
    c = s.c
    for i, key in enumerate(("blue", "marigold", "coral")):
        top = y - i * 13
        s.add(path(c, f"M{x - 30} {top - 12}v12a30 7 0 0 0 60 0v-12z", key),
              f'<ellipse cx="{x}" cy="{top - 12}" rx="30" ry="7" fill="{c["cream"]}"/>')


def memory(s):
    night = is_night(s)
    if night:
        sky(s, "sky_top", "ground", "teal")
    else:
        sky(s, "teal", "teal", "sky_mid")
    heavens(s, 546, 50, 41)
    cloud(s, 22, 62, .9, ".75" if not night else ".4")
    skyline(s, 552)
    ground(s)
    cabinet(s)
    threads(s)
    database(s, 222, 46)
    cat(s, 414, 46)
    person(s, 66, 270, 1.5, "marigold", -16)
    s.add(rect(s.c, 88, 196, 24, 18, "cream", 2, 'transform="rotate(-12 100 205)"'))
    return ["agent-memory-mcp"], "ground", "cream", ("marigold", "teal")


# --- 5. genai-data-platform: the school over the pipes ---------------------

def school(s):
    c = s.c
    front, side = ("marigold", "coral") if is_night(s) else ("wall", "shade")
    s.add(rect(c, 132, 92, 336, 92, front), rect(c, 394, 92, 74, 92, side, extra=op(".8")),
          rect(c, 118, 84, 364, 14, "cream", 3),
          poly(c, [(212, 86), (300, 26), (388, 86)], "coral"),
          poly(c, [(234, 82), (300, 38), (366, 82)], "marigold"),
          circle(c, 300, 66, 14, "cream"), path(c, "M300 57v9h8", stroke="night", width=3),
          path(c, "M300 26V8", stroke="night", width=3),
          path(c, "M300 8l30 8-30 9z", "coral", extra='class="wave"'))
    for i, x in enumerate((148, 200, 366, 418)):
        lamp = "blue" if is_night(s) and i == 2 else "window"
        s.add(path(c, f"M{x} 168v-42a17 17 0 0 1 34 0v42z", lamp),
              path(c, f"M{x + 17} 110v58M{x} 140h34", stroke="cream", width=3))
    s.add(path(c, "M266 184v-48a34 34 0 0 1 68 0v48z", "night"),
          path(c, "M272 184v-47a28 28 0 0 1 25-28v75z", "blue"),
          path(c, "M328 184v-47a28 28 0 0 0-25-28v75z", "blue"),
          rect(c, 120, 182, 360, 10, "cream", 2))


def pipes(s):
    """Cutaway ground: the pipes the school stands on."""
    c = s.c
    s.add(rect(c, 0, 192, WIDTH, BAND - 192, "strata5" if is_night(s) else "strata4"),
          rect(c, 0, 186, WIDTH, 8, "leaf"))
    for x, key in ((178, "teal"), (300, "coral"), (422, "blue")):
        s.add(path(c, f"M{x} 190V242", stroke=key, width=34),
              rect(c, x - 24, 196, 48, 10, "cream", 3))
        flow(s, f"M{x} 192V240", 8)
    s.add(rect(c, -10, 224, WIDTH + 20, 40, "coral"), rect(c, -10, 252, WIDTH + 20, 12, "night", extra=op(".2")))
    flow(s, "M-10 243H610", 9)
    for x in (58, 242, 362, 542):
        s.add(rect(c, x - 8, 218, 16, 52, "cream", 4))


def platform(s):
    night = is_night(s)
    if night:
        sky(s, "sky_top", "sky_mid", "marigold")
    else:
        sky(s, "marigold", "marigold", "sky_low", ("cream", ".12"))
    heavens(s, 74, 54, 53)
    cloud(s, 448, 60, 1.1, ".9" if not night else ".55")
    skyline(s, 540, 188)
    pipes(s)
    glow(s, 300, 150, 190, .3)
    school(s)
    person(s, 76, 188, 1.15, "blue", -6)
    person(s, 520, 188, .95, "coral", -10)
    if night:
        return ["genai-data-platform"], "strata4", "cream", ("marigold", "coral")
    return ["genai-data-platform"], "marigold", "night", ("coral", "cream")


# --- 6. kids-memory-games: the card playground -----------------------------

def star(cx, cy, r):
    pts = []
    for i in range(10):
        a = math.pi * i / 5 - math.pi / 2
        k = r if i % 2 == 0 else r * .48
        pts.append((round(cx + k * math.cos(a), 1), round(cy + k * math.sin(a), 1)))
    return pts


def card(s, x, y, tilt, face, back="teal"):
    """A giant playing card standing in the grass; face=None shows its back."""
    c = s.c
    w, h = 112, 156
    s.add(f'<g transform="rotate({tilt} {x + w/2} {y + h})">',
          rect(c, x + 8, y + 6, w, h, "night", 14, op(".22")),
          rect(c, x, y, w, h, "cream", 14))
    if face:
        s.add(poly(c, star(x + w / 2, y + h / 2 + 3, 45), face),
              circle(c, x + w / 2 - 11, y + h / 2, 4, "night"),
              circle(c, x + w / 2 + 11, y + h / 2, 4, "night"),
              path(c, f"M{x + w/2 - 11} {y + h/2 + 12}q11 10 22 0", stroke="night", width=3.5))
    else:
        s.add(rect(c, x + 9, y + 9, w - 18, h - 18, back, 9),
              poly(c, [(x + 56, y + 40), (x + 86, y + 78), (x + 56, y + 116), (x + 26, y + 78)], "cream",
                   op(".9")),
              circle(c, x + 56, y + 78, 13, back))
    s.add("</g>")


def kite(s):
    c = s.c
    s.add('<g class="sway">',
          path(c, "M78 66q22 60-4 118", stroke="cream", width=2),
          poly(c, [(78, 22), (102, 48), (78, 80), (54, 48)], "marigold"),
          poly(c, [(78, 22), (102, 48), (78, 80)], "coral"), "</g>")


def games(s):
    night = is_night(s)
    if night:
        sky(s, "sky_top", "plum", "pink")
    else:
        sky(s, "pink", "pink", "sky_low")
    heavens(s, 536, 46, 61)
    cloud(s, 246, 52, 1.1, ".9" if not night else ".55")
    skyline(s, 566)
    ground(s, "hill", 236)
    s.add(path(s.c, "M0 258q150-20 300 0t300 0v18H0z", "leaf"))
    kite(s)
    glow(s, 300, 160, 190, .35)
    card(s, 64, 100, -10, None, "blue")
    card(s, 182, 82, -3, "marigold")
    card(s, 306, 82, 4, "marigold")
    card(s, 424, 100, 11, None, "teal")
    person(s, 36, 272, 1.25, "coral", -12)
    person(s, 566, 272, 1.25, "marigold", 2)
    s.add(circle(s.c, 300, 254, 16, "blue"), path(s.c, "M286 248q14 9 28 0", stroke="cream", width=4))
    if night:
        return ["kids-memory-games"], "strata2", "cream", ("pink", "marigold")
    return ["kids-memory-games"], "pink", "night", ("cream", "marigold")


# --- assembly --------------------------------------------------------------

POSTERS = {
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
MOTION = (
    ".flow{animation:flow 2.4s linear infinite}@keyframes flow{to{stroke-dashoffset:-104}}"
    ".drift{animation:drift 14s ease-in-out infinite alternate}@keyframes drift{to{transform:translateX(18px)}}"
    ".sway{animation:sway 6s ease-in-out infinite alternate}@keyframes sway{to{transform:translateY(5px)}}"
    ".wave,.blink{transform-box:fill-box}"
    ".wave{transform-origin:left;animation:wave 2.8s ease-in-out infinite alternate}"
    "@keyframes wave{to{transform:scaleX(.86)}}"
    ".blink{transform-origin:center;animation:blink 6s infinite}"
    "@keyframes blink{0%,93%,100%{transform:none}96%{transform:scaleY(.1)}}"
)


def draw(slug, theme):
    scene, desc = POSTERS[slug]
    name = TITLES.get(slug, slug)
    s = Sheet(f"poster-{slug}", theme, "narrow", HEIGHT, name, desc)
    s.style(MOTION)
    s.defs.append(f'<clipPath id="card"><rect width="{WIDTH}" height="{HEIGHT}" rx="{RADIUS}"/></clipPath>')
    s.add('<g clip-path="url(#card)">')
    lines, band, text_color, stripes = scene(s)
    name_band(s, lines, band, text_color, stripes)
    s.add("</g>")
    return s


def save(sheet):
    """The kit's save() names narrow files "-narrow"; posters have one layout."""
    out = OUT / f"{sheet.name}-{sheet.theme}.svg"
    out.write_text(sheet.render(), encoding="utf-8")
    return out


def main():
    for slug in POSTERS:
        for theme in THEMES:
            out = save(draw(slug, theme))
            print(f"{out.relative_to(ROOT)}  {out.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
