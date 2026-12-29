"""How I work: one small building drawn four times as it gets built.

Every stage is drawn in the same local coordinates (origin at the left post foot,
on the ground line, y negative upward), so the structure lines up exactly.
"""
from kit import Sheet, build

SPAN, EAVE, RIDGE = 170, 100, 150          # building width, wall and ridge height
POSTS = (0, 56, 106, SPAN)                 # survey stakes become these posts
DOOR_HEAD = 72
MID = SPAN / 2

BAY, BAY_X = 300, 85                       # bay width, building offset inside it
LAYOUTS = {
    "wide": dict(height=300, grounds=(174,), columns=4, name=30, phrase=19, name_dy=76, phrase_dy=104),
    "narrow": dict(height=620, grounds=(176, 484), columns=2, name=34, phrase=21, name_dy=76, phrase_dy=104),
}
STAGES = (
    ("Embed", "On-site with your team"),
    ("Prototype", "Working demo in days"),
    ("Evaluate", "Grounded accuracy, eval harness"),
    ("Harden", "Governed, cost-controlled"),
)

CUT, OBJECT, DETAIL = 2.5, 1.5, 1


# ---- primitives ---------------------------------------------------------

def path(c, d, width=OBJECT, stroke="ink", fill=None, extra=""):
    paint = c[fill] if fill else "none"
    pen = c[stroke] if stroke else "none"
    return (f'<path d="{d}" fill="{paint}" stroke="{pen}" stroke-width="{width}" '
            f'stroke-linejoin="round" stroke-linecap="round"{extra}/>')


def rect(x, y, w, h):
    return f"M{x:g} {y:g}h{w:g}v{h:g}h{-w:g}Z"


def line(x1, y1, x2, y2):
    return f"M{x1:g} {y1:g}L{x2:g} {y2:g}"


def circle(c, x, y, r, width=OBJECT, stroke="ink", fill="bg"):
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{c[fill]}" '
            f'stroke="{c[stroke]}" stroke-width="{width}"/>')


def member(c, x1, y1, x2, y2, thick=6):
    """A sawn timber seen side on: a thin outlined bar between two points."""
    dx, dy = x2 - x1, y2 - y1
    length = (dx * dx + dy * dy) ** .5
    nx, ny = -dy / length * thick / 2, dx / length * thick / 2
    d = (f"M{x1 + nx:.1f} {y1 + ny:.1f}L{x2 + nx:.1f} {y2 + ny:.1f}"
         f"L{x2 - nx:.1f} {y2 - ny:.1f}L{x1 - nx:.1f} {y1 - ny:.1f}Z")
    return path(c, d, DETAIL + .2, fill="bg")


def figure(c, x, facing=1, reach=None):
    """The hero's 40-unit line figure, feet on the ground; reach is where a hand goes."""
    hip, neck = -17, -33
    torso = line(x, neck, x - facing, hip)
    legs = f"M{x - 6:g} 0L{x - facing:g} {hip}L{x + 6:g} 0"
    hand_x, hand_y = reach or (x + 8 * facing, hip)
    arm = f"M{x:g} {neck + 3}L{x + 7 * facing:g} {neck + 11}L{hand_x:g} {hand_y:g}"
    return (circle(c, x, neck - 6, 5, OBJECT, "ink", "ink") + path(c, torso, 4.5)
            + path(c, legs, CUT) + path(c, arm, OBJECT))


# ---- the shared structure -----------------------------------------------

def timber_frame(c):
    """The frame of stages 2 and 3; both call this so they cannot drift apart."""
    out = [path(c, rect(x - 7, -4, 14, 4), DETAIL, fill="fill") for x in POSTS]
    out += [member(c, x, -4, x, -EAVE) for x in POSTS]
    out += [member(c, POSTS[1], -DOOR_HEAD, POSTS[2], -DOOR_HEAD, 5)]
    out += [member(c, -10, -EAVE, SPAN + 10, -EAVE, 7)]
    out += [member(c, MID, -EAVE - 3.5, MID, -RIDGE + 2, 5)]
    out += [member(c, -12, -EAVE + 4, MID, -RIDGE), member(c, SPAN + 12, -EAVE + 4, MID, -RIDGE)]
    joints = [(x, -EAVE) for x in POSTS] + [(MID, -RIDGE + 1)]
    out += [circle(c, x, y, 1.6, 0, "ink", "ink") for x, y in joints]
    return "".join(out)


def outline():
    return (f"M0 0V{-EAVE}H-12L{MID} {-RIDGE}L{SPAN + 12} {-EAVE}H{SPAN}V0"
            f"M0 {-EAVE}H{SPAN}")


# ---- stage 1: site survey -----------------------------------------------

def existing_building(c):
    """The client's own building: already there, so drawn quietly."""
    left, width, top = -77, 54, -124
    out = [path(c, rect(left, top, width, -top), OBJECT, "mid", "fill"),
           path(c, rect(left - 3, top - 6, width + 6, 6), OBJECT, "mid", "bg"),
           path(c, rect(left + 10, top - 15, 14, 9), DETAIL, "mid", "bg")]
    for floor in (-108, -78, -48):
        for x in (left + 8, left + 31):
            out.append(path(c, rect(x, floor, 15, 17), DETAIL, "mid", "bg"))
            out.append(path(c, line(x + 7.5, floor, x + 7.5, floor + 17), DETAIL, "line"))
    out.append(path(c, rect(left + 19, -22, 16, 22), DETAIL, "mid", "bg"))
    return "".join(out)


def theodolite(c, x):
    legs = line(x, -40, x - 12, 0) + line(x, -40, x + 12, 0) + line(x, -40, x + 2, 0)
    return (path(c, legs, OBJECT) + path(c, rect(x - 7, -45, 14, 5), OBJECT, fill="bg")
            + path(c, rect(x - 12, -55, 20, 9), OBJECT, fill="bg")
            + path(c, line(x - 12, -50.5, x - 17, -50.5), CUT + 1))


def survey(c):
    ghost = path(c, outline(), DETAIL, "line", extra=' stroke-dasharray="2 5"')
    stakes = "".join(
        path(c, f"M{x - 2.5} -20h5V2l-2.5 6l-2.5 -6Z", DETAIL + .2, fill="bg") for x in POSTS)
    string = path(c, line(-14, -15, SPAN + 14, -15), DETAIL)
    pegs = path(c, line(-14, -15, -14, 0) + line(SPAN + 14, -15, SPAN + 14, 0), OBJECT)
    knots = "".join(path(c, line(x - 3, -18, x + 3, -12) + line(x + 3, -18, x - 3, -12), DETAIL)
                    for x in POSTS)
    sight = path(c, line(MID + 41, -50.5, SPAN + 2, -50.5), DETAIL, "mid",
                 extra=' stroke-dasharray="7 4 1 4"')
    rod = path(c, rect(SPAN - 2.5, -68, 5, 48), DETAIL, fill="bg") + "".join(
        path(c, rect(SPAN - 2.5, y, 5, 8), 0, None, "ink") for y in (-68, -52, -36))
    return (existing_building(c) + ghost + pegs + string + stakes + knots + sight + rod
            + theodolite(c, MID + 24) + figure(c, MID - 6, reach=(MID + 11, -42)))


# ---- stage 2: prototype -------------------------------------------------

def timber_stack(c, x):
    """Lengths still waiting to be fixed: the job is not finished."""
    out = [path(c, rect(x + dx, -5, 7, 5), DETAIL, fill="fill") for dx in (-22, 15)]
    for dx, y, length in ((-30, -8, 62), (-26, -14, 56), (-18, -20, 46)):
        out.append(member(c, x + dx, y, x + dx + length, y, 6))
    return "".join(out)


def prototype(c):
    braces = member(c, 2, -6, POSTS[1] - 2, -EAVE + 8, 4) + member(c, SPAN - 2, -6, POSTS[2] + 2, -EAVE + 8, 4)
    ladder_rails = line(SPAN + 34, 0, SPAN + 5, -EAVE - 12) + line(SPAN + 47, 0, SPAN + 18, -EAVE - 12)
    rungs = "".join(
        line(SPAN + 34 - 29 * t, -112 * t, SPAN + 47 - 29 * t, -112 * t)
        for t in (i / 8 for i in range(1, 8)))
    ladder = path(c, ladder_rails, OBJECT, "mid") + path(c, rungs, DETAIL, "mid")
    return timber_frame(c) + braces + ladder + timber_stack(c, -40) + figure(c, MID - 4)


# ---- stage 3: load test -------------------------------------------------

def sandbags(c):
    """Tied bags heaped along both rafters."""
    slope = (RIDGE - EAVE) / (MID + 12)
    bag = "M-11 5C-15 5 -14.5 -4 -10 -5Q0 -7 10 -5C14.5 -4 15 5 11 5Z"
    out = []
    for side in (1, -1):
        for t, lift in ((17, 0), (43, 0), (69, 0), (30, 9.5), (56, 9.5)):
            x = -12 + t if side > 0 else SPAN + 12 - t
            y = -EAVE + 4 - t * slope - 9.5 - lift
            out.append(f'<g transform="translate({x:g} {y:.1f}) scale({side} 1) rotate(-30.3)">'
                       f'{path(c, bag, OBJECT, fill="fill")}{path(c, "M7 -4.5Q9 0 7 4.5", DETAIL, "mid")}</g>')
    return "".join(out)


def hung_weights(c, x):
    hanger = path(c, line(x, -EAVE, x, -52) + line(x - 16, -20, x + 16, -20), OBJECT)
    plates = "".join(path(c, rect(x - w / 2, y, w, 10), OBJECT, fill="fill")
                     for w, y in ((26, -52), (32, -42), (38, -32)))
    pointer = path(c, f"M{x - 5} -16l5 9l5 -9M{x} -19v10", DETAIL)
    return hanger + plates + pointer


def dial_gauge(c, x):
    """Deflection gauge on a stand, its plunger touching the tie beam."""
    y = -56
    stand = path(c, line(x, y + 16, x, -3), OBJECT) + path(c, rect(x - 14, -4, 28, 4), OBJECT, fill="fill")
    plunger = path(c, line(x, y - 17, x, -EAVE + 4), OBJECT) + path(c, line(x - 5, -EAVE + 5, x + 5, -EAVE + 5), CUT)
    ticks = "".join(
        f'<path d="M0 -13.5v3.5" transform="translate({x} {y}) rotate({a})" '
        f'stroke="{c["ink"]}" stroke-width="{DETAIL}"/>' for a in range(-120, 121, 40))
    needle = path(c, line(x, y, x + 9, y - 6), OBJECT)
    return (stand + plunger + circle(c, x, y, 17, CUT) + ticks + needle
            + circle(c, x, y, 2, 0, "ink", "ink"))


def raking_props(c):
    out = []
    for side, x in ((-1, 0), (1, SPAN)):
        foot = x + side * 36
        out.append(member(c, foot, -5, x + side * 3, -EAVE + 14, 5))
        out.append(path(c, rect(foot - 10, -5, 20, 5), OBJECT, fill="fill"))
        out.append(circle(c, foot - side * 9, -26, 3.5, DETAIL))
    return "".join(out)


def load_test(c):
    deflected = path(c, f"M0 {-EAVE + 4}Q{MID} {-EAVE + 30} {SPAN} {-EAVE + 4}", DETAIL, "mid",
                     extra=' stroke-dasharray="5 4"')
    return (timber_frame(c) + raking_props(c) + deflected + sandbags(c)
            + hung_weights(c, 79) + dial_gauge(c, 134) + figure(c, SPAN + 50, -1))


# ---- stage 4: finished building -----------------------------------------

WALL = 12
FOOTING = 30


def footings(c):
    out = []
    for x in (0, SPAN - WALL):
        stem = x + WALL / 2
        out.append(cut_solid(c, f"M{x} 0V{FOOTING - 10}H{stem - 14}V{FOOTING}H{stem + 14}"
                                f"V{FOOTING - 10}H{x + WALL}V0Z"))
    return "".join(out)


def cut_solid(c, d):
    """A cut element: opaque, hatched, heavy outline."""
    return path(c, d, 0, None, "bg") + path(c, d, CUT, extra=' style="fill:url(#hatch)"')


def shell(c):
    roof = (f"M-14 {-EAVE}L{MID} {-RIDGE}L{SPAN + 14} {-EAVE}L{SPAN + 14} {-EAVE + 9}"
            f"L{SPAN - WALL} {-EAVE + 9}L{SPAN - WALL} {-EAVE + 2}L{MID} {-RIDGE + 13}"
            f"L{WALL} {-EAVE + 2}L{WALL} {-EAVE + 9}L-14 {-EAVE + 9}Z")
    walls = rect(0, -EAVE + 9, WALL, EAVE - 9) + rect(SPAN - WALL, -EAVE + 9, WALL, EAVE - 9)
    tie = path(c, rect(WALL, -EAVE + 2, SPAN - 2 * WALL, 6), OBJECT, fill="fill")
    vent = path(c, "".join(line(MID - 9, y, MID + 9, y) for y in (-126, -121, -116)), DETAIL)
    return tie + cut_solid(c, roof) + cut_solid(c, walls) + vent


def locked_door(c):
    left, width = POSTS[1], POSTS[2] - POSTS[1]
    frame = path(c, rect(left, -DOOR_HEAD, width, DOOR_HEAD), CUT, fill="bg")
    leaf = path(c, rect(left + 4, -DOOR_HEAD + 4, width - 8, DOOR_HEAD - 4), OBJECT, fill="fill")
    lx, ly = left + width / 2, -34
    shackle = path(c, f"M{lx - 6} {ly}v-6a6 6 0 0 1 12 0v6", CUT)
    body = path(c, rect(lx - 10, ly, 20, 16), OBJECT, fill="ink")
    keyhole = circle(c, lx, ly + 6, 2.5, 0, "bg", "bg") + path(c, line(lx, ly + 7, lx, ly + 11), OBJECT, "bg")
    return frame + leaf + shackle + body + keyhole


def rack(c, x):
    units = "".join(path(c, rect(x + 3, y, 20, 7), DETAIL) + circle(c, x + 19, y + 3.5, 1.2, 0, "ink", "ink")
                    for y in (-44, -33, -22, -11))
    return path(c, rect(x, -49, 26, 49), OBJECT, fill="bg") + units


def data_run(c):
    """In below ground, up through one rack, over the door, down the other and out."""
    left_rack, right_rack = 27, 129
    d = (f"M{-BAY_X} 41H{left_rack}V-49V-86H{right_rack}V-49V41H{BAY - BAY_X}")
    return (path(c, d, 8, "ink") + path(c, d, 5.5, "bg")
            + path(c, d, 3, "accent_fill", extra=' class="flow"'))


def harden(c):
    slab = cut_solid(c, rect(WALL, -3, SPAN - 2 * WALL, 8))
    return (footings(c) + slab + shell(c) + data_run(c) + rack(c, 14) + rack(c, 130)
            + locked_door(c) + figure(c, SPAN + 28, -1))


# ---- sheet --------------------------------------------------------------

def soil(c, width, ground, gap=None):
    """Short strokes under the ground line, left out where foundations are drawn."""
    ticks = []
    for x in range(14, width - 10, 34):
        if gap and gap[0] < x < gap[1]:
            continue
        ticks.append("".join(line(x + i * 6, ground + 4, x + i * 6 - 6, ground + 11) for i in range(3)))
    return (path(c, "".join(ticks), DETAIL, "line")
            + path(c, line(0, ground, width, ground), CUT))


def draw(theme, layout):
    spec = LAYOUTS[layout]
    sheet = Sheet("method", theme, layout, spec["height"],
                  "How I work: embed, prototype, evaluate, harden",
                  "One small building drawn four times: a site survey with stakes beside the client's "
                  "existing building, a light timber frame, the same frame under load test, and the "
                  "finished building with foundations, a locked door and data flowing through it.")
    c = sheet.c
    sheet.defs.append(
        '<pattern id="hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<path d="M0 0V5" stroke="{c["mid"]}" stroke-width="1.6"/></pattern>')
    sheet.style(".flow{stroke-dasharray:11 9;stroke-linecap:butt;animation:flow 1.6s linear infinite}"
                "@keyframes flow{to{stroke-dashoffset:-20}}")

    columns = spec["columns"]
    placed = []
    for i in range(len(STAGES)):
        row, col = divmod(i, columns)
        placed.append((col * BAY + BAY_X, spec["grounds"][row]))

    # Ground first, so stakes and footings are drawn over it.
    last_x = placed[-1][0]
    for row, ground in enumerate(spec["grounds"]):
        has_foundations = row == len(spec["grounds"]) - 1
        gap = (last_x - 40, last_x + SPAN + 20) if has_foundations else None
        sheet.add(soil(c, sheet.w, ground, gap))

    for stage, (x, ground), (name, phrase) in zip((survey, prototype, load_test, harden), placed, STAGES):
        sheet.add(f'<g transform="translate({x} {ground})">{stage(c)}</g>')
        centre = x + MID
        sheet.text(centre, ground + spec["name_dy"], name, spec["name"], "display", anchor="middle")
        lines = phrase.split(", ") if layout == "narrow" and "," in phrase else [phrase]
        if len(lines) > 1:
            lines[0] += ","
        for n, words in enumerate(lines):
            y = ground + spec["phrase_dy"] + n * spec["phrase"] * 1.2
            sheet.text(centre, y, words, spec["phrase"], "body", "mid", anchor="middle")
    return sheet


if __name__ == "__main__":
    build(draw)
