"""How I work: one small building in four stages along one quiet hillside.

Each stage is drawn in the same local coordinates: origin at the middle of the
building on the ground line, y negative upward, so the structure lines up.

One yellow marker travels the ground line and each stage comes alive as it
arrives: the plan is traced, the roof lifts into place, the load gauge swings,
the door lamp comes on. With motion off, everything is drawn finished.
"""
import random

from kit import Sheet, build

POSTS = (-70, -24, 24, 70)                  # survey stakes become these posts
HALF, EAVE, RIDGE = 70, 96, 148             # half width, wall height, ridge height
DOOR_HEAD = 68

STAGES = (
    ("Embed", "On-site with your team"),
    ("Prototype", "Working demo in days"),
    ("Evaluate", "Grounded accuracy, eval harness"),
    ("Harden", "Governed, cost-controlled"),
)
LAST = len(STAGES) - 1
CYCLE = 8                                   # seconds; each stage is live for a quarter of it
QUIET = .55                                 # opacity of a scene waiting its turn

WIDE_H, WIDE_GROUND, BAY = 520, 356, 300
WIDE_SCALE = 1.12
PANEL, NARROW_GROUND, NARROW_SCALE, STRATA_H = 446, 320, 1.36, 44
RADIUS = 14

# Skin and hair as (base, overlay, overlay opacity): the palette has no skin tones.
SKINS = {"peach": ("cream", "coral", .36), "tan": ("marigold", "night", .36),
         "rose": ("coral", "cream", .38), "deep": ("marigold", "night", .58)}


# ---- motion -------------------------------------------------------------

def live(cls, stage):
    """Class and delay that run an animation in one stage's share of the cycle."""
    return f'class="{cls}" style="animation-delay:{stage * CYCLE / len(STAGES) - CYCLE:g}s"'


def keyframes(name, frames):
    return f"@keyframes {name}{{" + "".join(f"{at.replace(',', '%,')}%{{{what}}}" for at, what in frames) + "}"


def motion(marks):
    """All CSS. marks holds the marker's (dx, dy) from its parking place, per stage."""
    rules = [f".scene,.glow,.plan,.roof,.needle,.load,.lamp,.packet{{animation:{CYCLE}s ease-in-out infinite}}",
             f".marker{{animation:march {CYCLE}s ease-in-out infinite}}"]
    for cls in ("scene", "glow", "plan", "roof", "needle", "load", "lamp", "packet"):
        rules.append(f".{cls}{{animation-name:{cls}}}")
    rules += [
        keyframes("scene", (("0", f"opacity:{QUIET}"), ("3", "opacity:1"), ("25", "opacity:1"),
                            ("29", f"opacity:{QUIET}"), ("100", f"opacity:{QUIET}"))),
        keyframes("glow", (("0", "opacity:0"), ("3", "opacity:1"), ("25", "opacity:1"),
                           ("29", "opacity:0"), ("100", "opacity:0"))),
        # The outline of the future house is traced over the stakes.
        keyframes("plan", (("0,3", "stroke-dashoffset:100"), ("19,99", "stroke-dashoffset:0"),
                           ("100", "stroke-dashoffset:100"))),
        keyframes("roof", (("0,4", "transform:translateY(42px)"), ("15", "transform:translateY(-5px)"),
                           ("19,99", "transform:translateY(0)"), ("100", "transform:translateY(42px)"))),
        keyframes("needle", (("0,4", "transform:rotate(-105deg)"), ("12", "transform:rotate(62deg)"),
                             ("16", "transform:rotate(30deg)"), ("20,99", "transform:rotate(45deg)"),
                             ("100", "transform:rotate(-105deg)"))),
        keyframes("load", (("0,4", "transform:translateY(-16px)"), ("12", "transform:translateY(3px)"),
                           ("17,99", "transform:translateY(0)"), ("100", "transform:translateY(-16px)"))),
        keyframes("lamp", (("0,7", "opacity:0"), ("11,25", "opacity:1"), ("29,100", "opacity:0"))),
        # A packet goes in at one rack, over the door and down to the other.
        keyframes("packet", (("0,5", "transform:translate(-108px,39px)"), ("10", "transform:translate(-108px,0)"),
                             ("18", "transform:translate(0,0)"), ("23,95", "transform:translate(0,39px)"),
                             ("100", "transform:translate(-108px,39px)"))),
    ]
    stops = [("0", marks[0], 0), ("3", marks[0], 1)]
    for i in range(1, len(marks)):
        stops += [(f"{i * 25 - 6}", marks[i - 1], 1), (f"{i * 25 + 1}", marks[i], 1)]
    stops += [("95", marks[-1], 1), ("99", marks[-1], 0), ("100", marks[0], 0)]
    rules.append(keyframes("march", [(at, f"transform:translate({dx:g}px,{dy:g}px);opacity:{op}")
                                     for at, (dx, dy), op in stops]))
    return "".join(rules)


def marker(x, y, r, marks):
    """The big yellow marker, parked (when still) on the finished stage."""
    return (f'<g transform="translate({x:g} {y:g})"><g class="marker">'
            f'<circle r="{r}" fill="{marks["live"]}" stroke="{marks["night"]}" stroke-width="3"/>'
            f'<circle r="{r * .36:g}" fill="{marks["night"]}"/></g></g>')


# ---- primitives ---------------------------------------------------------

class Pen:
    """Markup helpers bound to one theme's colours."""

    def __init__(self, c, night):
        self.c, self.night = c, night

    def fill(self, d, color, op=1):
        extra = f' fill-opacity="{op:g}"' if op < 1 else ""
        return f'<path d="{d}" fill="{self.c[color]}"{extra}/>'

    def line(self, d, color, width=1.4, op=1, extra=""):
        fade = f' stroke-opacity="{op:g}"' if op < 1 else ""
        return (f'<path d="{d}" fill="none" stroke="{self.c[color]}" stroke-width="{width:g}" '
                f'stroke-linecap="round" stroke-linejoin="round"{fade}{extra}/>')

    def dot(self, x, y, r, color, op=1, extra=""):
        fade = f' fill-opacity="{op:g}"' if op < 1 else ""
        return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{self.c[color]}"{fade}{extra}/>'

    def oval(self, x, y, rx, ry, color, op=1):
        fade = f' fill-opacity="{op:g}"' if op < 1 else ""
        return f'<ellipse cx="{x:g}" cy="{y:g}" rx="{rx:g}" ry="{ry:g}" fill="{self.c[color]}"{fade}/>'

    def box(self, x, y, w, h, color, op=1):
        return self.fill(f"M{x:g} {y:g}h{w:g}v{h:g}h{-w:g}Z", color, op)


def group(x, y, parts, scale=1, flip=False):
    sx = -scale if flip else scale
    size = f" scale({sx:g} {scale:g})" if (scale != 1 or flip) else ""
    return f'<g transform="translate({x:g} {y:g}){size}">{"".join(parts)}</g>'


# ---- people -------------------------------------------------------------

def limb(p, points, color, width, shade=0):
    d = "M" + "L".join(f"{x:g} {y:g}" for x, y in points)
    out = p.line(d, color, width)
    return out + p.line(d, "night", width, shade) if shade else out


def shoe(p, x, y):
    return p.fill(f"M{x - 4:g} {y + 1:g}v-4q0-2 3-2h3q6 1 7 4v2Z", "night")


def head(p, skin, hair, style, hat):
    base, over, op = SKINS[skin]
    out = [p.box(-2.5, -60, 6, 7, base), p.box(-2.5, -60, 6, 7, over, op + .12)]
    if style == "long":
        out.append(p.fill("M-9-70q-6 14-3 24q7 3 11-2l2-16Z", hair))
    if style == "pony":
        out.append(p.fill("M-8-70q-12 1-11 17q4-1 6-7q1-4 7-5Z", hair))
    out += [p.dot(1, -67, 10, base), p.dot(1, -67, 10, over, op)]
    out.append(p.fill("M10-68q5 3 0 5Z", base) + p.fill("M10-68q5 3 0 5Z", over, op))
    if style == "curly":
        out += [p.dot(x, y, 5.2, hair) for x, y in ((-7, -68), (-6, -75), (0, -78), (6, -76), (-8, -62))]
    elif style == "bun":
        out.append(p.dot(-8, -76, 5.5, hair))
        out.append(p.fill("M-9-64q-4-14 9-15q10 0 11 8q-8 0-12-3q-2 6-8 10Z", hair))
    else:
        out.append(p.fill("M-9-63q-4-15 10-16q11 0 10 9q-7-1-10-4q-1 7-10 11Z", hair))
    out += [p.dot(5.5, -67.5, 1.4, "night"), p.line("M5-61.5q2.5 2 5-.5", "night", 1.2),
            p.dot(3, -63.5, 2.2, "pink", .65)]
    if hat:
        out += [p.fill("M-10-71q0-13 11-13t11 13Z", hat), p.fill("M-12-72h29q1 4-3 4h-26Z", hat),
                p.line("M1-83v10", "night", 1.2, .3), p.line("M-6-77q3-4 6-4.5", "cream", 1.6, .8)]
    return "".join(out)


def person(p, x, y, shirt, trousers, hands, skin="peach", hair="night", style="short",
           hat=None, vest=None, legs=None, flip=False, lean=0):
    """A worker about 80 units tall, facing right. hands = (far, near), each (elbow, hand)."""
    base, over, op = SKINS[skin]
    legs = legs or (((-3, -30), (-7, -15), (-9, -2)), ((3, -30), (6, -15), (8, -2)))
    far, near = hands

    def arm(pose, shoulder, shade):
        elbow, hand = pose
        return (limb(p, (shoulder, elbow, hand), shirt, 6.5, shade)
                + p.dot(*hand, 3.4, base) + p.dot(*hand, 3.4, over, op))

    lower = [limb(p, legs[0], trousers, 8, .25), shoe(p, *legs[0][-1]),
             limb(p, legs[1], trousers, 8), shoe(p, *legs[1][-1])]
    upper = [arm(far, (-4, -48), .28),
             p.fill("M-10-28L-11-47q1-9 11-9t11 9L9-28Z", shirt),
             p.fill("M-10-28L-11-47q1-7 7-9q-3 14-1 28Z", "night", .2)]
    if vest:
        upper += [p.fill("M-8-29L-9-50l6-4l4 10l4-10l6 4L8-29Z", vest),
                  p.line("M-8-37h16", "cream", 2.6)]
    upper += [head(p, skin, hair, style, hat), arm(near, (4, -49), 0)]
    turn = f' transform="rotate({lean:g} 0 -30)"' if lean else ""
    return group(x, y, lower + [f"<g{turn}>"] + upper + ["</g>"], flip=flip)


# ---- landscape ----------------------------------------------------------

def tree(p, x, y, s=1, leaf="leaf"):
    parts = [p.line("M0 0V-34", "strata1", 5), p.line("M0-18l9-10M0-24l-8-9", "strata1", 2.5),
             p.dot(-9, -44, 15, leaf), p.dot(9, -48, 17, leaf), p.dot(0, -62, 15, leaf),
             p.dot(-6, -58, 10, "cream", .14), p.dot(11, -41, 11, "night", .2),
             p.line("M-14-50q4-6 10-6M2-68q6-1 9 4", "cream", 1.4, .45)]
    return group(x, y, parts, s)


def cloud(p, x, y, s=1, cls=""):
    d = "M-40 8q-14 0-13-9q2-9 16-8q2-16 20-16q13 0 18 10q6-7 16-3q8 4 6 12q16-1 16 7q0 7-12 7Z"
    body = group(x, y, [p.fill(d, "cloud", .92), p.line("M-30 3h34", "sun", 2, .45)], s)
    return f'<g class="{cls}">{body}</g>' if cls else body


def stars(p, width, height, count, seed):
    rnd = random.Random(seed)
    return "".join(p.dot(round(rnd.uniform(10, width - 10)), round(rnd.uniform(10, height)),
                         rnd.choice((.8, 1, 1.5)), "cream", rnd.choice((.45, .7, .95)))
                   for _ in range(count))


def moon_or_sun(p, x, y):
    if p.night:
        return (p.dot(x, y, 44, "sun", .1) + p.dot(x, y, 27, "sun")
                + p.dot(x - 8, y - 6, 5, "marigold", .35) + p.dot(x + 7, y + 8, 7, "marigold", .3))
    return p.dot(x, y, 52, "sun", .22) + p.dot(x, y, 33, "sun")


def lamp(p, x, y, height=92):
    """A site work lamp, set out at night, with its pool of light."""
    if not p.night:
        return ""
    pool = (f'<circle cx="{x:g}" cy="{y - height + 8:g}" r="74" fill="url(#pool)"/>'
                        + p.oval(x, y, 46, 6, "window", .28))
    head_fill, ink = "window", "cream"
    return (pool + p.line(f"M{x:g} {y:g}V{y - height:g}M{x - 9:g} {y:g}L{x:g} {y - 14:g}L{x + 9:g} {y:g}", ink, 2)
            + p.fill(f"M{x - 9:g} {y - height:g}h18l-3 10h-12Z", head_fill)
            + p.line(f"M{x - 9:g} {y - height:g}h18", ink, 2.4))


def ridge(p, width, base, top, color, op=1):
    """A long low hill line, the same quiet slate behind every stage."""
    w, rise = width / 4, base - top
    d = (f"M0 {base:g}V{top + rise * .55:g}q{w / 2:g} {-rise * .5:g} {w:g} {-rise * .25:g}"
         f"t{w:g} {rise * .05:g}t{w:g} {-rise * .15:g}t{w:g} {rise * .2:g}V{base:g}Z")
    return p.fill(d, color, op)


def turf(p, width, ground):
    return p.box(0, ground - 2, width, 12, "ground")


def strata(p, width, top, height):
    """Quiet bands of earth, strata1 on top."""
    step = height / 3
    return "".join(p.box(0, top + n * step, width, height - n * step, f"strata{n * 2 + 1}") for n in range(3))


# ---- scene 1: embed -----------------------------------------------------

def old_shop(p):
    """The client's own building, already there."""
    wall = "wall"
    pane = "window" if p.night else "glass"
    out = [p.box(-136, -112, 74, 112, wall), p.box(-78, -112, 16, 112, "night", .2),
           p.fill("M-142-112L-99-142L-56-112Z", "blue"), p.fill("M-99-142L-56-112H-80Z", "night", .25),
           p.line("M-126-120h52M-112-129h24", "cream", 1.2, .5)]
    for x in (-128, -96):
        out += [p.box(x, -100, 22, 24, pane), p.line(f"M{x + 11} -100v24M{x} -88h22", "night", 1.2, .5),
                p.box(x - 3, -76, 28, 4, "shade")]
    out += [p.box(-130, -42, 30, 42, "teal"), p.dot(-105, -22, 1.8, "cream"),
            p.fill("M-140-54h56l7 14h-70Z", "cream"),
            p.fill("M-133-54h11l-1 14h-12ZM-111-54h11v14h-11ZM-89-54h5l7 14h-12Z", "teal"),
            p.box(-94, -36, 24, 26, pane), p.line("M-82-36v26", "night", 1.2, .5)]
    return "".join(out)


def stake(p, x, flag="teal"):
    return (p.line(f"M{x} 1V-30", "cream", 3.4) + p.line(f"M{x} -18V-12", "night", 3.4)
            + p.fill(f"M{x} -31l15 5l-15 6Z", flag))


def theodolite(p, x):
    ink = "cream" if p.night else "night"
    return (p.line(f"M{x - 14} 0L{x} -40L{x + 14} 0M{x} -40V-4", ink, 2.6)
            + p.box(x - 7, -52, 14, 13, "marigold") + p.box(x - 14, -58, 26, 8, "marigold")
            + p.box(x - 19, -57, 6, 6, ink) + p.dot(x, -46, 3, "night") + p.box(x + 2, -52, 5, 13, "night", .25))


def survey(p):
    out = [group(14, 0, [old_shop(p)])]
    out += [p.line(f"M{POSTS[0]} -20H{POSTS[-1]}", "cream", 1.5, .9, ' stroke-dasharray="5 4"')]
    out += [stake(p, x) for x in POSTS]
    outline = f"M{POSTS[0]} -2V{-EAVE}H-84L0 {-RIDGE}L84 {-EAVE}H{POSTS[-1]}V-2"
    out.append(p.line(outline, "teal", 5, 1, ' pathLength="100" stroke-dasharray="100" ' + live("plan", 0)))
    # The client, holding the drawing open and pointing to where it will stand.
    out.append(person(p, -24, 0, "blue", "night", (((8, -38), (17, -42)), ((17, -52), (31, -57))),
                      skin="deep", style="curly"))
    out.append(group(-10, -43, [p.fill("M-4-7l22-3l3 16l-22 3Z", "cream"),
                                p.line("M1-4h12v7H1ZM7-4v7", "teal", 1.3)]))
    out.append(theodolite(p, 62))
    # Me, bent to the eyepiece.
    out.append(person(p, 96, 0, "teal", "night",
                      (((10, -42), (22, -50)), ((14, -38), (27, -50))), skin="tan", hat="cream",
                      vest="marigold", flip=True, lean=14))
    return "".join(out)


# ---- the shared structure -----------------------------------------------

def timber(p):
    return "marigold" if p.night else "strata3"


def beam(p, x1, y1, x2, y2, width=6.5):
    d = f"M{x1} {y1}L{x2} {y2}"
    return p.line(d, timber(p), width) + p.line(d, "cream", 1.2, .55)


def posts(p):
    out = [p.box(x - 9, -5, 18, 7, "shade") for x in POSTS]
    out += [beam(p, x, -5, x, -EAVE) for x in POSTS]
    out += [beam(p, POSTS[1], -DOOR_HEAD, POSTS[2], -DOOR_HEAD, 5),
            beam(p, POSTS[0], -48, POSTS[1], -DOOR_HEAD, 4), beam(p, POSTS[3], -48, POSTS[2], -DOOR_HEAD, 4)]
    return "".join(out)


def roof(p):
    return "".join([beam(p, -82, -EAVE, 82, -EAVE, 8), beam(p, 0, -EAVE, 0, -RIDGE + 4, 5),
                    beam(p, -84, -EAVE + 4, 0, -RIDGE), beam(p, 84, -EAVE + 4, 0, -RIDGE),
                    beam(p, -37, -122, 0, -EAVE - 2, 4), beam(p, 37, -122, 0, -EAVE - 2, 4)])


def frame(p):
    """The frame of stages 2 and 3; both use these parts so they cannot drift apart."""
    return posts(p) + roof(p)


def ladder(p, x1, x2, top):
    ink = "cream" if p.night else "night"
    out = [p.line(f"M{x1} 0L{x2} {top}M{x1 + 15} 0L{x2 + 15} {top}", ink, 2.6)]
    steps = int(-top / 13)
    for n in range(1, steps):
        x = x1 + (x2 - x1) * n / steps
        out.append(p.line(f"M{x:g} {top * n / steps:g}h15", ink, 2))
    return "".join(out)


# ---- scene 2: prototype -------------------------------------------------

def prototype(p):
    out = [lamp(p, -130, 0, 104), posts(p), f"<g {live('roof', 1)}>{roof(p)}</g>"]
    # Up the ladder, hammering the rafter.
    out.append(ladder(p, -112, -86, -78))
    out.append(person(p, -94, -36, "blue", "night", (((10, -46), (20, -58)), ((10, -66), (19, -78))),
                      skin="rose", hair="strata3", style="pony", hat="cream",
                      legs=(((-3, -30), (7, -18), (0, -4)), ((3, -30), (10, -28), (6, -14)))))
    out.append(group(-75, -114, [p.line("M0 0l9-12", "night", 3), p.box(3, -18, 14, 7, "night")]))
    # Two carrying the next length of timber.
    stride = (((-3, -30), (-10, -17), (-16, -2)), ((3, -30), (10, -16), (11, -2)))
    out.append(person(p, 16, 0, "teal", "night", (((8, -40), (14, -48)), ((-4, -36), (5, -47))),
                      skin="tan", vest="marigold", hat="cream", legs=stride))
    out.append(person(p, 104, 0, "blue", "night", (((8, -40), (14, -48)), ((-2, -36), (8, -47))),
                      skin="deep", style="bun", legs=stride, flip=True))
    out.append(beam(p, -4, -46, 132, -50, 9))
    out.append(p.dot(132, -50, 4.5, "cream") + p.dot(132, -50, 2, "strata1"))
    return "".join(out)


# ---- scene 3: evaluate --------------------------------------------------

def sandbag(p, x, y, angle=0, scale=1):
    parts = [p.fill("M-11 7q-3-11 8-12l-2-6q6 2 10 0l-2 6q11 2 8 12q-11 3-22 0Z", "shade" if not p.night else "cream"),
             p.fill("M3-6q12 1 7 13l-6 1q3-8-1-14Z", "night", .25), p.line("M-4-5q4 2 8 0", "strata1", 2), p.line("M-6 2h9", "night", 1, .3)]
    return f'<g transform="translate({x:g} {y:g}) rotate({angle:g}) scale({scale:g})">{"".join(parts)}</g>'


def dial_gauge(p, x):
    ink = "cream" if p.night else "night"
    ticks = "".join(f"M{dx * 1.7:g} {dy * 1.7:g}l{dx * .3:g} {dy * .3:g}"
                    for dx, dy in ((-10, 0), (-7, -7), (0, -10), (7, -7), (10, 0)))
    needle = p.line("M0 0V-19", "coral", 5) + p.dot(0, 0, 4, "night")
    face = [p.dot(0, 0, 27, ink), p.dot(0, 0, 23, "cream"), p.line(ticks, "night", 2, .7),
            f'<g {live("needle", 2)} transform="rotate(45)">{needle}</g>']
    return p.line(f"M{x - 12} 0h24M{x} 0V-44", ink, 3) + group(x, -68, face)


def load_test(p):
    out = [lamp(p, 136, 0, 112), frame(p)]
    bags = [sandbag(p, x, y - 5, 30 if x > 0 else -30)
            for x, y in ((-66, -109), (-48, -120), (-30, -130), (30, -130), (48, -120), (66, -109))]
    bags += [p.line(f"M{x} -{EAVE}v22", "cream" if p.night else "night", 1.6) + sandbag(p, x, -66, 0, 1.35)
             for x in (-47, 47)]
    out.append(f"<g {live('load', 2)}>{''.join(bags)}</g>")
    out.append(dial_gauge(p, 0))
    # Reading the gauge and ticking the results off.
    out.append(person(p, -54, 0, "teal", "night", (((9, -38), (17, -45)), ((13, -36), (22, -48))),
                      skin="peach", hair="strata3", style="long"))
    out.append(group(-36, -49, [p.box(-7, -10, 17, 22, "cream"), p.box(-3, -13, 9, 5, "night"),
                                p.line("M-4-4l2 2l3-4M-4 3l2 2l3-4", "teal", 1.6),
                                p.line("M4-3h3M4 4h3", "night", 1.2, .6)]))
    # Hauling up one more bag.
    out.append(person(p, 102, 0, "blue", "night",
                      (((11, -40), (20, -44)), ((13, -36), (24, -42))), skin="tan", hat="cream",
                      vest="marigold", flip=True, lean=10))
    out.append(sandbag(p, 75, -34, 4, 1.3))
    out += [sandbag(p, -112, -8, 0, 1.25), sandbag(p, -88, -7, 0, 1.25), sandbag(p, -100, -22, -4, 1.25)]
    return "".join(out)


# ---- scene 4: harden ----------------------------------------------------

def house(p):
    pane = "window" if p.night else "glass"
    tiles = "teal"
    out = [p.box(38, -148, 17, 36, "strata1"), p.box(35, -153, 23, 7, "cream"),
           p.box(-HALF, -EAVE, HALF * 2, EAVE, "wall" if p.night else "cream"), p.box(46, -EAVE, 24, EAVE, "night", .16),
           p.box(-HALF - 3, -8, HALF * 2 + 6, 10, "shade"),
           p.fill(f"M-86 {-EAVE + 4}L0 {-RIDGE - 4}L86 {-EAVE + 4}Z", tiles),
           p.fill(f"M0 {-RIDGE - 4}L86 {-EAVE + 4}H36Z", "night", .24),
           p.line("M-66-103h132M-49-113h98M-32-123h64M-16-133h32", "cream", 1.2, .45),
           p.line(f"M-86 {-EAVE + 4}L0 {-RIDGE - 4}L86 {-EAVE + 4}", "cream", 3),
           p.box(-HALF, -EAVE + 4, HALF * 2, 6, "night", .2),
           p.dot(0, -118, 11, "cream"), p.dot(0, -118, 8, pane), p.line("M-8-118h16M0-126v16", "night", 1.1, .5)]
    # Two server racks, seen through the windows: data in on one side, out on the other.
    for left in (29, -61):
        out.append(p.box(left, -74, 32, 46, "night"))
        for n in range(4):
            y = -68 + n * 11
            out += [p.box(left + 4, y, 24, 7, "blue"), p.dot(left + 8, y + 3.5, 1.6, "glass"),
                    p.line(f"M{left + 14} {y + 3.5}h11", "cream", 1.2, .6)]
        out.append(p.line(f"M{left}-74h32v46h-32Z", "teal", 3))
    # The door, closed and locked.
    out += [p.fill("M-17 0V-58q0-10 17-10t17 10V0Z", "teal"), p.fill("M6 0V-67q11 2 11 9V0Z", "night", .22),
            p.line("M-8-55V-8M5-55V-8", "cream", 1.2, .35), p.line("M5-33v-4q0-6 5-6t5 6v4", "cream", 2.2),
            p.box(3, -34, 14, 11, "marigold"), p.dot(10, -29, 1.8, "night")]
    out.append(p.line("M-54-74V-82q0-10 10-10H44q10 0 10 10v8", "teal", 3.5))
    out.append(f'<g transform="translate(54 -82)"><g {live("packet", LAST)}>{p.dot(0, 0, 8, "live")}</g></g>')
    # The lamp over the door.
    glow = p.dot(0, -78, 30, "live", .28) + p.dot(0, -78, 17, "live", .4) + p.dot(0, -78, 9, "live")
    out += [p.dot(0, -78, 9, "shade"), f'<g {live("lamp", LAST)}>{glow}</g>',
            p.line("M-11-83q11-11 22 0", "night", 4)]
    return "".join(out)


def harden(p):
    """Finished and lived in: the neighbour on the step and someone watering."""
    out = [tree(p, 120, 0, 1.35), house(p)]
    out.append(person(p, -34, 0, "marigold", "blue", (((8, -36), (14, -44)), ((13, -60), (12, -76))),
                      skin="deep", style="bun"))
    out.append(person(p, 108, 0, "teal", "night", (((8, -38), (18, -36)), ((12, -34), (23, -36))),
                      skin="peach", hair="strata1", style="pony", flip=True))
    out.append(group(78, -34, [p.box(0, -7, 15, 13, "blue"), p.line("M1-1l-12-8", "blue", 3.4),
                               p.line("M3-7q5-9 11 0", "blue", 2.4)]))
    return "".join(out)


SCENES = (survey, prototype, load_test, harden)


# ---- composition --------------------------------------------------------

def spot(x, y, rx, ry, stage):
    """Light on the ground behind the stage that is live."""
    still = "" if stage == LAST else ' opacity="0"'
    return (f'<g {live("glow", stage)}{still}><ellipse cx="{x:g}" cy="{y:g}" rx="{rx:g}" ry="{ry:g}" '
            f'fill="url(#spot)"/></g>')


def caption(sheet, p, stage, x, width, top, height, layout):
    name, phrase = STAGES[stage]
    size, small = (33, 19) if layout == "wide" else (44, 29)
    quiet, lit = ("strata3", "wall") if p.night else ("shade", "wall")
    still = "" if stage == LAST else ' opacity="0"'
    sheet.add(p.box(x, top, width, height, quiet),
              f'<g {live("glow", stage)}{still}>{p.box(x, top, width, height, lit)}'
              f'{p.box(x, top, width, 5, "teal")}</g>')
    if layout == "wide" and stage:
        sheet.add(p.box(x, top, 2, height, "teal", .35))
    mid = x + width / 2
    first = top + (46 if layout == "wide" else 53)    # even space above and below
    sheet.text(mid, first, name, size, "display", "ink", anchor="middle", on=lit)
    sheet.text(mid, first + (31 if layout == "wide" else 39), phrase, small, "body", "ink",
               anchor="middle", on=quiet)


def acted(x, ground, scale, stage, scene):
    """A scene that brightens when the marker reaches it."""
    return f'<g {live("scene", stage)}>{group(x, ground, [scene], scale)}</g>'


def draw_wide(sheet, p):
    g = WIDE_GROUND
    centres = [i * BAY + BAY / 2 for i in range(len(STAGES))]
    sheet.add(moon_or_sun(p, 318, 62), cloud(p, 660, 62, .9, "drift"))
    sheet.add(ridge(p, sheet.w, g, 190, "far"), ridge(p, sheet.w, g, 262, "hill", .6))
    for i, x in enumerate(centres):
        sheet.add(spot(x, g - 80, 190, 170, i))
    sheet.add(turf(p, sheet.w, g))
    for i, scene in enumerate(SCENES):
        sheet.add(acted(centres[i], g, WIDE_SCALE, i, scene(p)))
    top = g + 10
    for i in range(len(STAGES)):
        caption(sheet, p, i, i * BAY, BAY, top, 108, "wide")
    sheet.add(strata(p, sheet.w, top + 108, WIDE_H - top - 108))
    sheet.add(p.box(centres[0], g + 3, centres[-1] - centres[0], 4, "teal"))
    sheet.add(marker(centres[-1], g + 5, 17, p.c))
    sheet.style(motion([(x - centres[-1], 0) for x in centres]))


def draw_narrow(sheet, p):
    grounds = [i * PANEL + NARROW_GROUND for i in range(len(STAGES))]
    for i, (scene, g) in enumerate(zip(SCENES, grounds)):
        top = i * PANEL
        if not i:
            sheet.add(moon_or_sun(p, 500, 72), cloud(p, 120, 66, 1.05, "drift"))
        sheet.add(ridge(p, 600, g, top + 112, "far"), ridge(p, 600, g, top + 206, "hill", .6))
        sheet.add(spot(300, g - 100, 300, 230, i))
        sheet.add(turf(p, 600, g), acted(300, g, NARROW_SCALE, i, scene(p)))
        caption(sheet, p, i, 0, 600, g + 10, PANEL - NARROW_GROUND - 10, "narrow")
    base = PANEL * len(STAGES)
    sheet.add(strata(p, 600, base, STRATA_H))
    # On a phone the stages stack, so the marker runs down a rail from ground to ground.
    rail = 30
    sheet.add(p.box(rail - 2, grounds[0], 4, grounds[-1] - grounds[0], "teal"))
    sheet.add(*(p.dot(rail, g + 4, 7, "teal") for g in grounds))
    sheet.add(marker(rail, grounds[-1] + 4, 20, p.c))
    sheet.style(motion([(0, g - grounds[-1]) for g in grounds]))


def draw(theme, layout):
    height = WIDE_H if layout == "wide" else PANEL * len(STAGES) + STRATA_H
    sheet = Sheet("method", theme, layout, height,
                  "How I work: embed, prototype, evaluate, harden",
                  "One small building in four stages on one hillside: surveying the site with the client's "
                  "team beside their existing building, raising a timber frame, load testing the same frame "
                  "with sandbags and a dial gauge, and the finished, lived-in house with a locked door and "
                  "data flowing through it.")
    p = Pen(sheet.c, theme == "dark")
    sky = sheet.gradient("sky", ((0, "sky_top", 1), (.36, "sky_mid", 1), (.66, "sky_low", 1)))
    sheet.gradient("pool", ((0, "window", .4), (1, "window", 0)), "radial")
    glow = ("teal", .5) if theme == "dark" else ("wall", 1)
    sheet.gradient("spot", ((0, *glow), (.6, glow[0], glow[1] * .6), (1, glow[0], 0)), "radial")
    sheet.defs.append(f'<clipPath id="sheet"><rect width="{sheet.w}" height="{height}" rx="{RADIUS}"/></clipPath>')
    sheet.style(".drift{animation:drift 26s ease-in-out infinite alternate}"
                "@keyframes drift{to{transform:translateX(34px)}}")
    sheet.add('<g clip-path="url(#sheet)">')
    sky_height = WIDE_GROUND if layout == "wide" else PANEL
    if layout == "wide":
        sheet.add(f'<rect width="{sheet.w}" height="{sky_height}" fill="{sky}"/>')
    else:
        # The same late sky above each terrace.
        sheet.add(*(f'<rect y="{i * PANEL}" width="600" height="{PANEL}" fill="{sky}"/>'
                    for i in range(len(STAGES))))
    if p.night:
        for i in range(1 if layout == "wide" else len(STAGES)):
            sheet.add(group(0, i * PANEL, [stars(p, sheet.w, 150 if layout == "wide" else 120,
                                                 30 if layout == "wide" else 12, 7 + i)]))
    (draw_wide if layout == "wide" else draw_narrow)(sheet, p)
    sheet.add("</g>")
    return sheet


if __name__ == "__main__":
    build(draw)
