"""How I work: one small building in four stages along one hillside, in full colour.

Each stage is drawn in the same local coordinates: origin at the middle of the
building on the ground line, y negative upward, so the structure lines up.
Each stage has its own hue (blue, marigold, coral, plum), carried by the hill
behind it and the caption block under it.
"""
import random

from kit import Sheet, build

POSTS = (-70, -24, 24, 70)                  # survey stakes become these posts
HALF, EAVE, RIDGE = 70, 96, 148             # half width, wall height, ridge height
DOOR_HEAD = 68

STAGES = (
    # name, phrase, hue, text colour on that hue
    ("Embed", "On-site with your team", "blue", "cream"),
    ("Prototype", "Working demo in days", "marigold", "night"),
    ("Evaluate", "Grounded accuracy, eval harness", "coral", "night"),
    ("Harden", "Governed, cost-controlled", "plum", "cream"),
)

WIDE_H, WIDE_GROUND, BAY = 520, 356, 300
WIDE_SCALE = 1.12
PANEL, NARROW_GROUND, NARROW_SCALE, STRATA_H = 446, 320, 1.36, 44
RADIUS = 14

# Skin and hair as (base, overlay, overlay opacity): the palette has no skin tones.
SKINS = {"peach": ("cream", "coral", .36), "tan": ("marigold", "night", .36),
         "rose": ("coral", "cream", .38), "deep": ("marigold", "night", .58)}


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


def cypress(p, x, y, s=1):
    parts = [p.fill("M0 2q-13-6-11-30Q-8-62 0-78Q8-62 11-28q2 24-11 30Z", "leaf"),
             p.fill("M0 2Q13-4 11-28Q8-62 0-78Z", "night", .25), p.line("M0-60V-8", "cream", 1, .3)]
    return group(x, y, parts, s)


def tuft(p, x, y):
    return p.line(f"M{x - 5:g} {y - 6:g}L{x:g} {y:g}l1-9M{x:g} {y:g}l6-6", "leaf", 2)


def cloud(p, x, y, s=1, cls=""):
    d = "M-40 8q-14 0-13-9q2-9 16-8q2-16 20-16q13 0 18 10q6-7 16-3q8 4 6 12q16-1 16 7q0 7-12 7Z"
    body = group(x, y, [p.fill(d, "cloud", .92), p.line("M-30 3h34", "sun", 2, .45)], s)
    return f'<g class="{cls}">{body}</g>' if cls else body


def birds(p, x, y):
    d = "".join(f"M{x + dx - 8:g} {y + dy:g}q5-6 8 0q3-6 8 0" for dx, dy in ((0, 0), (26, 9), (8, 20)))
    return p.line(d, "cream" if p.night else "night", 1.7, .75)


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


def hill(p, hue, left, right, base, crest, far=False):
    """A rounded hill in the stage hue, the big area of colour behind a scene."""
    w, rise = right - left, base - crest
    d = (f"M{left:g} {base:g}C{left + w * .17:g} {base - rise * .18:g} "
         f"{left + w * .21:g} {crest:g} {left + w * .5:g} {crest:g}"
         f"S{left + w * .83:g} {base - rise * .18:g} {right:g} {base:g}Z")
    contour = (f"M{left + w * .2:g} {base - rise * .45:g}C{left + w * .29:g} {base - rise * .82:g} "
               f"{left + w * .38:g} {base - rise * .88:g} {left + w * .52:g} {base - rise * .88:g}"
               f"S{left + w * .72:g} {base - rise * .72:g} {left + w * .8:g} {base - rise * .45:g}")
    # At night the hue is laid thinly over the dusk so it stays a shadowed hill.
    op = ((.68 if hue == "plum" else .5) if p.night else .9) * (.75 if far else 1)
    return (p.fill(d, "night" if p.night else "cream") + p.fill(d, hue, op)
            + p.line(contour, "cream", 1.3, .28 if p.night else .5))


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


def turf(p, left, right, ground):
    out = [p.box(left, ground - 2, right - left, 12, "ground"), p.box(left, ground - 2, right - left, 3, "leaf")]
    rnd = random.Random(int(left + ground))
    out += [tuft(p, round(rnd.uniform(left + 8, right - 8)), ground - 1) for _ in range(int((right - left) / 75))]
    return "".join(out)


def strata(p, width, top, height):
    """Coloured bands of earth, strata1 on top."""
    out = []
    step = height / 5
    for n in range(5):
        y = top + n * step - (7 if not n else 0)
        wave = "".join(f"q30 {-5 if i % 2 else 5} 60 0" for i in range(int(width / 60) + 1))
        out.append(p.fill(f"M0 {y:g}{wave}V{top + height:g}H0Z", f"strata{n + 1}"))
    rnd = random.Random(width)
    out += [p.oval(round(rnd.uniform(8, width - 8)), round(rnd.uniform(top + 7, top + height - 5)),
                   rnd.choice((2.5, 3.5, 5)), 2, "cream", .22) for _ in range(width // 40)]
    return "".join(out)


# ---- scene 1: embed -----------------------------------------------------

def old_shop(p):
    """The client's own building, already there."""
    wall = "wall"
    pane = "window" if p.night else "glass"
    out = [p.box(-136, -112, 74, 112, wall), p.box(-78, -112, 16, 112, "night", .2),
           p.fill("M-142-112L-99-142L-56-112Z", "coral"), p.fill("M-99-142L-56-112H-80Z", "night", .25),
           p.line("M-126-120h52M-112-129h24", "cream", 1.2, .5)]
    for x in (-128, -96):
        out += [p.box(x, -100, 22, 24, pane), p.line(f"M{x + 11} -100v24M{x} -88h22", "night", 1.2, .5),
                p.box(x - 3, -76, 28, 4, "shade")]
    out += [p.box(-130, -42, 30, 42, "teal"), p.dot(-105, -22, 1.8, "cream"),
            p.fill("M-140-54h56l7 14h-70Z", "cream"),
            p.fill("M-133-54h11l-1 14h-12ZM-111-54h11v14h-11ZM-89-54h5l7 14h-12Z", "coral"),
            p.box(-94, -36, 24, 26, pane), p.line("M-82-36v26", "night", 1.2, .5)]
    # A cat asleep on the upper sill.
    out += [p.oval(-84, -81, 8, 5, "night"), p.dot(-91, -83, 4.2, "night"),
            p.fill("M-95-85l1-6l4 4ZM-90-87l4-4l0 6Z", "night"), p.line("M-77-80q5 2 3 9", "night", 2.4)]
    return "".join(out)


def stake(p, x, flag="coral"):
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
    # The client, holding the drawing open and pointing to where it will stand.
    out.append(person(p, -24, 0, "coral", "night", (((8, -38), (17, -42)), ((17, -52), (31, -57))),
                      skin="deep", style="curly"))
    out.append(group(-10, -43, [p.fill("M-4-7l22-3l3 16l-22 3Z", "cream"),
                                p.line("M1-4h12v7H1ZM7-4v7", "blue", 1.3)]))
    out.append(theodolite(p, 62))
    # Me, bent to the eyepiece.
    out.append(person(p, 96, 0, "marigold" if not p.night else "teal", "night",
                      (((10, -42), (22, -50)), ((14, -38), (27, -50))), skin="tan", hat="cream",
                      vest="coral", flip=True, lean=14))
    return "".join(out)


# ---- the shared structure -----------------------------------------------

def timber(p):
    return "marigold" if p.night else "strata3"


def beam(p, x1, y1, x2, y2, width=6.5):
    d = f"M{x1} {y1}L{x2} {y2}"
    return p.line(d, timber(p), width) + p.line(d, "cream", 1.2, .55)


def frame(p):
    """The frame of stages 2 and 3; both call this so they cannot drift apart."""
    out = [p.box(x - 9, -5, 18, 7, "shade") for x in POSTS]
    out += [beam(p, x, -5, x, -EAVE) for x in POSTS]
    out += [beam(p, POSTS[1], -DOOR_HEAD, POSTS[2], -DOOR_HEAD, 5),
            beam(p, POSTS[0], -48, POSTS[1], -DOOR_HEAD, 4), beam(p, POSTS[3], -48, POSTS[2], -DOOR_HEAD, 4),
            beam(p, -82, -EAVE, 82, -EAVE, 8), beam(p, 0, -EAVE, 0, -RIDGE + 4, 5),
            beam(p, -84, -EAVE + 4, 0, -RIDGE), beam(p, 84, -EAVE + 4, 0, -RIDGE),
            beam(p, -37, -122, 0, -EAVE - 2, 4), beam(p, 37, -122, 0, -EAVE - 2, 4)]
    return "".join(out)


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
    out = [lamp(p, -130, 0, 104), frame(p)]
    # Up the ladder, hammering the rafter.
    out.append(ladder(p, -112, -86, -78))
    out.append(person(p, -94, -36, "blue", "night", (((10, -46), (20, -58)), ((10, -66), (19, -78))),
                      skin="rose", hair="strata3", style="pony", hat="cream",
                      legs=(((-3, -30), (7, -18), (0, -4)), ((3, -30), (10, -28), (6, -14)))))
    out.append(group(-75, -114, [p.line("M0 0l9-12", "night", 3), p.box(3, -18, 14, 7, "night")]))
    # Two carrying the next length of timber.
    stride = (((-3, -30), (-10, -17), (-16, -2)), ((3, -30), (10, -16), (11, -2)))
    out.append(person(p, 16, 0, "teal", "night", (((8, -40), (14, -48)), ((-4, -36), (5, -47))),
                      skin="tan", vest="coral", hat="cream", legs=stride))
    out.append(person(p, 104, 0, "coral", "night", (((8, -40), (14, -48)), ((-2, -36), (8, -47))),
                      skin="deep", style="bun", legs=stride, flip=True))
    out.append(beam(p, -4, -46, 132, -50, 9))
    out.append(p.dot(132, -50, 4.5, "cream") + p.dot(132, -50, 2, "strata1"))
    # A bird on the ridge, watching.
    out.append(group(8, -156, [p.oval(0, 0, 8, 5.5, "blue"), p.dot(6, -5, 4, "blue"),
                               p.fill("M9-6l7 2l-7 2Z", "coral"), p.fill("M-6-1l-9-5l3 8Z", "blue"),
                               p.dot(7, -6, 1, "cream"), p.line("M-2 5v4M3 5v4", "night", 1.3)]))
    return "".join(out)


# ---- scene 3: evaluate --------------------------------------------------

def sandbag(p, x, y, angle=0, scale=1):
    parts = [p.fill("M-11 7q-3-11 8-12l-2-6q6 2 10 0l-2 6q11 2 8 12q-11 3-22 0Z", "shade" if not p.night else "cream"),
             p.fill("M3-6q12 1 7 13l-6 1q3-8-1-14Z", "night", .25), p.line("M-4-5q4 2 8 0", "strata1", 2), p.line("M-6 2h9", "night", 1, .3)]
    return f'<g transform="translate({x:g} {y:g}) rotate({angle:g}) scale({scale:g})">{"".join(parts)}</g>'


def dial_gauge(p, x):
    ink = "cream" if p.night else "night"
    out = [p.line(f"M{x - 10} 0h20M{x} 0V-62M{x} -62V-{EAVE - 6}", ink, 2.4),
           p.dot(x, -66, 15, ink), p.dot(x, -66, 12, "cream"),
           p.line(f"M{x} -66l7-6", "coral", 2.2), p.dot(x, -66, 2, "night")]
    ticks = "".join(f"M{x + dx} {-66 + dy}l{dx / 5:g} {dy / 5:g}"
                    for dx, dy in ((-10, 0), (-7, -7), (0, -10), (7, -7), (10, 0)))
    return "".join(out) + p.line(ticks, "night", 1, .7)


def load_test(p):
    out = [lamp(p, 136, 0, 112), frame(p)]
    for x, y in ((-66, -109), (-48, -120), (-30, -130), (30, -130), (48, -120), (66, -109)):
        out.append(sandbag(p, x, y - 5, 30 if x > 0 else -30))
    for x in (-47, 47):
        out.append(p.line(f"M{x} -{EAVE}v22", "cream" if p.night else "night", 1.6) + sandbag(p, x, -66, 0, 1.35))
    out.append(dial_gauge(p, 0))
    # Reading the gauge and ticking the results off.
    out.append(person(p, -30, 0, "teal", "night", (((9, -38), (17, -45)), ((13, -36), (22, -48))),
                      skin="peach", hair="strata3", style="long"))
    out.append(group(-12, -49, [p.box(-7, -10, 17, 22, "cream"), p.box(-3, -13, 9, 5, "night"),
                                p.line("M-4-4l2 2l3-4M-4 3l2 2l3-4", "teal", 1.6),
                                p.line("M4-3h3M4 4h3", "night", 1.2, .6)]))
    # Hauling up one more bag.
    out.append(person(p, 102, 0, "blue" if not p.night else "marigold", "night",
                      (((11, -40), (20, -44)), ((13, -36), (24, -42))), skin="tan", hat="cream",
                      vest="marigold" if not p.night else "coral", flip=True, lean=10))
    out.append(sandbag(p, 75, -34, 4, 1.3))
    out += [sandbag(p, -112, -8, 0, 1.25), sandbag(p, -88, -7, 0, 1.25), sandbag(p, -100, -22, -4, 1.25)]
    return "".join(out)


# ---- scene 4: harden ----------------------------------------------------

def house(p):
    pane = "window" if p.night else "glass"
    roof = "coral"
    out = [p.box(38, -148, 17, 36, "strata1"), p.box(35, -153, 23, 7, "cream"),
           p.box(-HALF, -EAVE, HALF * 2, EAVE, "wall" if p.night else "cream"), p.box(46, -EAVE, 24, EAVE, "night", .16),
           p.box(-HALF - 3, -8, HALF * 2 + 6, 10, "shade"),
           p.fill(f"M-86 {-EAVE + 4}L0 {-RIDGE - 4}L86 {-EAVE + 4}Z", roof),
           p.fill(f"M0 {-RIDGE - 4}L86 {-EAVE + 4}H36Z", "night", .24),
           p.line("M-66-103h132M-49-113h98M-32-123h64M-16-133h32", "cream", 1.2, .45),
           p.line(f"M-86 {-EAVE + 4}L0 {-RIDGE - 4}L86 {-EAVE + 4}", "cream", 3),
           p.box(-HALF, -EAVE + 4, HALF * 2, 6, "night", .2),
           p.dot(0, -118, 11, "cream"), p.dot(0, -118, 8, pane), p.line("M-8-118h16M0-126v16", "night", 1.1, .5)]
    if p.night:
        # Warm light over the door: someone is home.
        out += [p.box(-HALF, -EAVE, HALF * 2, EAVE - 8, "window", .2),
                p.dot(0, -78, 26, "window", .22), p.fill("M-12-72q0-10 12-10t12 10Z", "window"),
                p.line("M0-82v10M-7-79l5 7M7-79l-5 7", "night", 1, .5), p.box(-24, -2, 48, 3, "window", .6)]
    # Two server racks, seen through the windows: data in on one side, out on the other.
    out += [p.box(29, -74, 32, 46, "night")]
    for n in range(4):
        y = -68 + n * 11
        out += [p.box(33, y, 24, 7, "blue"), p.dot(37, y + 3.5, 1.6, "live", 1, f' class="blink b{n % 2}"'),
                p.line(f"M43 {y + 3.5}h11", "cream", 1.2, .6)]
    out.append(p.line("M29-74h32v46H29Z", "teal", 3))
    out.append(p.box(-61, -74, 32, 46, "night"))
    for n in range(4):
        y = -68 + n * 11
        out += [p.box(-57, y, 24, 7, "blue"), p.dot(-53, y + 3.5, 1.6, "live", 1, f' class="blink b{n % 2}"'),
                p.line(f"M-47 {y + 3.5}h11", "cream", 1.2, .6)]
    out.append(p.line("M-61-74h32v46h-32Z", "teal", 3))
    # The door, closed and locked.
    out += [p.fill("M-17 0V-58q0-10 17-10t17 10V0Z", "teal"), p.fill("M6 0V-67q11 2 11 9V0Z", "night", .22),
            p.line("M-8-55V-8M5-55V-8", "cream", 1.2, .35), p.line("M5-33v-4q0-6 5-6t5 6v4", "cream", 2.2),
            p.box(3, -34, 14, 11, "marigold"), p.dot(10, -29, 1.8, "night")]
    return "".join(out)


def smoke(p):
    puffs = "".join(p.dot(x, y, r, "cloud", op) for x, y, r, op in
                    ((47, -163, 6, .95), (53, -176, 8.5, .8), (64, -190, 11, .6), (79, -201, 13, .4)))
    return f'<g class="smoke">{puffs}</g>'


def harden(p):
    out = [tree(p, 120, 0, 1.35), smoke(p), house(p)]
    if p.night:
        out.append('<circle cx="-44" cy="-56" r="58" fill="url(#pool)"/>')
    # Washing on a line to the left.
    ink = "cream" if p.night else "night"
    out += [p.line("M-136 0V-70M-136-68Q-104-56-70-68", ink, 2),
            p.fill("M-130-65l8 2l-1 8l6 0l0 16l-18-3l1-15l5 1Z", "marigold"),
            p.fill("M-103-61h15l2 25l-6 1l-4-14l-3 14l-6-1Z", "blue")]
    # Lived in: a neighbour waving from the doorstep, and someone watering the beds.
    out.append(person(p, -34, 0, "marigold", "blue", (((8, -36), (14, -44)), ((13, -60), (12, -76))),
                      skin="deep", style="bun"))
    out.append(person(p, 112, 0, "teal", "night", (((8, -38), (18, -36)), ((12, -34), (23, -36))),
                      skin="peach", hair="strata1", style="pony", flip=True))
    out.append(group(82, -34, [p.box(0, -7, 15, 13, "coral"), p.line("M1-1l-12-8", "coral", 3.4),
                               p.line("M3-7q5-9 11 0", "coral", 2.4),
                               p.line("M-14-6l-3 7M-10-4l-1 9M-17-10l-6 6", "glass", 1.8)]))
    for x, c in ((56, "pink"), (68, "marigold"), (80, "coral")):
        out.append(p.line(f"M{x} 0v-11", "leaf", 2) + p.dot(x, -13, 4, c) + p.dot(x, -13, 1.4, "cream"))
    # Cat by the step.
    out.append(group(-78, -1, [p.oval(0, -8, 7, 9, "night"), p.dot(2, -20, 5.5, "night"),
                               p.fill("M-3-23l0-7l5 4ZM3-25l5-5l0 7Z", "night"),
                               p.line("M-5-2q-12 2-10-10", "night", 2.8), p.dot(4, -21, 1, "live")]))
    return "".join(out)


SCENES = (survey, prototype, load_test, harden)


# ---- composition --------------------------------------------------------

def data_run(p, points):
    """Data running through below ground, up into the rack and on out."""
    d = "M" + points
    return (p.line(d, "night", 7, .4)
            + p.line(d, "live", 3.4, 1, ' class="flow"'))


def data_house(sheet, p, x, ground, scale, depth, rise_x, width):
    """In below ground, up through one rack, over the door, down the other and out."""
    def at(dx, dy):
        return x + dx * scale, ground + dy * scale

    (in_x, _), (out_x, over_y) = at(-54, -51), at(54, -90)
    sheet.add(data_run(p, f"0 {depth:g}H{rise_x - 10:g}q10 0 10-10V{ground + 5:g}H{in_x:g}V{over_y + 8:g}"
                          f"q0-8 8-8H{out_x - 8:g}q8 0 8 8V{ground + 5:g}H{width:g}"))


def caption(sheet, p, stage, x, width, top, height, layout):
    name, phrase, hue, ink = stage
    size, small = (33, 19) if layout == "wide" else (44, 29)
    sheet.add(p.box(x, top, width, height, hue), p.box(x, top, width, 4, "night", .22))
    mid = x + width / 2
    first = top + (46 if layout == "wide" else 53)    # even space above and below
    sheet.text(mid, first, name, size, "display", ink, anchor="middle", on=hue)
    sheet.text(mid, first + (31 if layout == "wide" else 39), phrase, small, "body", ink,
               anchor="middle", on=hue)


def stages(p):
    """The stages in this theme. Night's blue is too pale for cream text, so Embed turns teal."""
    if not p.night:
        return STAGES
    return (STAGES[0][:2] + ("teal", "night"),) + STAGES[1:]


def draw_wide(sheet, p):
    g = WIDE_GROUND
    sheet.add(moon_or_sun(p, 318, 62))
    sheet.add(cloud(p, 150, 74, 1.05, "drift"), cloud(p, 640, 52, .8, "drift slow"),
              cloud(p, 1030, 96, .9, "drift"), birds(p, 455, 58), birds(p, 852, 92))
    # A far ridge, then one big hill per stage, each overlapping the one before.
    sheet.add(p.fill(f"M0 {g}V180q90-60 190-20t210-30t220 34t230-40t200 20t150-24V{g}Z", "far", .8))
    for i, crest in enumerate((166, 140, 114, 90)):
        sheet.add(hill(p, stages(p)[i][2], i * BAY - 100, (i + 1) * BAY + 100, g, crest))
    sheet.add(cypress(p, 14, g, 1.1), tree(p, 303, g, .95), cypress(p, 598, g, .9),
              cypress(p, 620, g, .65), tree(p, 897, g, .8))
    sheet.add(turf(p, 0, sheet.w, g))
    for i, scene in enumerate(SCENES):
        sheet.add(group(i * BAY + BAY / 2, g, [scene(p)], WIDE_SCALE))
    top = g + 10
    for i, stage in enumerate(stages(p)):
        caption(sheet, p, stage, i * BAY, BAY, top, 108, "wide")
    sheet.add(strata(p, sheet.w, top + 108, WIDE_H - top - 108))
    data_house(sheet, p, 3 * BAY + BAY / 2, g, WIDE_SCALE, WIDE_H - 16, 3 * BAY, sheet.w)


def draw_narrow(sheet, p):
    for i, (scene, stage) in enumerate(zip(SCENES, stages(p))):
        top = i * PANEL
        g = top + NARROW_GROUND
        sheet.add(cloud(p, (120, 500, 96, 108)[i], top + (66, 44, 40, 42)[i], 1.05, "drift"))
        if not i:
            sheet.add(moon_or_sun(p, 500, 72), birds(p, 190, 50))
        sheet.add(hill(p, stage[2], -90 if i % 2 else 0, 600 if i % 2 else 690, g, top + 40, far=True))
        sheet.add(hill(p, stage[2], 40, 560, g, top + 88))
        sheet.add(cypress(p, 44, g, 1.5), tree(p, 562, g, 1.25) if i < 3 else cypress(p, 566, g, 1.3),
                  cypress(p, 76, g, 1))
        sheet.add(turf(p, 0, 600, g), group(300, g, [scene(p)], NARROW_SCALE))
        caption(sheet, p, stage, 0, 600, g + 10, PANEL - NARROW_GROUND - 10, "narrow")
    base = PANEL * len(STAGES)
    sheet.add(strata(p, 600, base + 7, STRATA_H - 7))
    data_house(sheet, p, 300, base - PANEL + NARROW_GROUND, NARROW_SCALE, base + 24, 20, 600)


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
    sheet.gradient("pool", ((0, "window", .55), (1, "window", 0)), "radial")
    sheet.defs.append(f'<clipPath id="sheet"><rect width="{sheet.w}" height="{height}" rx="{RADIUS}"/></clipPath>')
    sheet.style(".flow{stroke-dasharray:11 9;animation:flow 1.6s linear infinite}"
                "@keyframes flow{to{stroke-dashoffset:-20}}"
                ".drift{animation:drift 26s ease-in-out infinite alternate}.slow{animation-duration:38s}"
                "@keyframes drift{to{transform:translateX(34px)}}"
                ".blink{animation:blink 2.4s steps(1) infinite}.b1{animation-delay:1.2s}"
                "@keyframes blink{50%{opacity:.35}}")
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
                                                 70 if layout == "wide" else 28, 7 + i)]))
    (draw_wide if layout == "wide" else draw_narrow)(sheet, p)
    sheet.add("</g>")
    return sheet


if __name__ == "__main__":
    build(draw)
