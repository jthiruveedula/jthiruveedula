"""Shared drawing kit for the profile artwork. Standard library only.

Every sheet is drawn once per theme and layout: wide (1200 units) for desktop and
narrow (600 units) for phones. Colors come from THEMES and text goes through
Sheet.text(), which measures real glyph widths and refuses to draw text that is
too small or would run off the sheet.
"""
import json
import math
import pathlib
from html import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
FONTS = json.loads((ROOT / "studio/fonts/barlow.json").read_text(encoding="utf-8"))

# bg matches GitHub's own canvas, so sheets sit on the page without a visible box.
THEMES = {
    "light": dict(bg="#ffffff", ink="#1c2733", mid="#566370", line="#9aa6b2",
                  faint="#dde3e9", fill="#f3f6f8", accent="#a85a00", accent_fill="#f2a33a"),
    "dark": dict(bg="#0d1117", ink="#e8edf2", mid="#9aa7b4", line="#566473",
                 faint="#222b35", fill="#141b23", accent="#f0a848", accent_fill="#f0a848"),
}
# Scene colors, shared by every drawing: a pale, quiet day in light mode and a slate night in
# dark mode. Most of a scene is neutral, with teal in support and coral as a small accent.
# `live` is the brightest color, kept for data on the move, so the motion is what the eye finds.
# `cream` and `night` are the text colors for deep and pale surfaces, the same in both themes.
SCENE = {
    "light": dict(sky_top="#d3e3ea", sky_mid="#e6eff0", sky_low="#f8f0e0", sun="#f5d2ae", cloud="#ffffff",
                  far="#c6d6dc", hill="#a8bfc6", leaf="#64897f", ground="#334d55",
                  strata1="#4b5e70", strata2="#405165", strata3="#354459", strata4="#2a374c", strata5="#202b40",
                  coral="#d9705a", marigold="#dcbf92", teal="#2c7a77", blue="#4d6f90", plum="#5b6681",
                  pink="#dcbcae", wall="#fbf6ec", shade="#dcd3c3", glass="#d6e6ea", window="#40607a",
                  live="#ffc22e"),
    "dark": dict(sky_top="#0f1a2a", sky_mid="#172839", sky_low="#26404f", sun="#f0e3c4", cloud="#26394c",
                 far="#1e3042", hill="#182737", leaf="#2f5c59", ground="#152830",
                 strata1="#25364a", strata2="#1f2d40", strata3="#192536", strata4="#141e2d", strata5="#101826",
                 coral="#d9745f", marigold="#b99b6c", teal="#3a9a92", blue="#4a7097", plum="#4b5876",
                 pink="#bb948c", wall="#2d3f54", shade="#202f42", glass="#dcbd82", window="#e2c07e",
                 live="#ffc83d"),
}
for _theme, _colors in SCENE.items():
    THEMES[_theme].update(_colors, cream="#fff6e6", night="#1a1a40")
WIDTHS = {"wide": 1200, "narrow": 600}
# Smallest font size, in sheet units, that stays readable once GitHub scales it.
MIN_SIZE = {"wide": 17, "narrow": 19}
MARGIN = 8
MIN_CONTRAST = 4.5


def measure(text, size, face="body", spacing=0):
    """Width of text in sheet units."""
    adv = FONTS[face]["adv"]
    missing = [c for c in text if c not in adv]
    if missing:
        raise ValueError(f"glyphs not in font subset: {missing}")
    # fsum: plain float sum() rounds differently from Python 3.12 on.
    return math.fsum(adv[c] for c in text) * size + spacing * len(text)


def contrast(a, b):
    """WCAG contrast ratio of two #rrggbb colors."""
    def luminance(color):
        parts = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = (p / 12.92 if p <= .03928 else ((p + .055) / 1.055) ** 2.4 for p in parts)
        return .2126 * r + .7152 * g + .0722 * b
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + .05) / (low + .05)


class Sheet:
    def __init__(self, name, theme, layout, height, title, desc):
        self.name, self.theme, self.layout = name, theme, layout
        self.w, self.h = WIDTHS[layout], height
        self.c = THEMES[theme]
        self.title, self.desc = title, desc
        self.body, self.css, self.defs, self.faces = [], [], [], set()

    def add(self, *markup):
        self.body.extend(markup)

    def style(self, css):
        """Add CSS. All motion belongs here so the reduced-motion rule stops it."""
        self.css.append(css)

    def gradient(self, name, stops, kind="linear", **attrs):
        """Define a gradient from (offset, color, opacity) stops and return its fill value.

        Linear gradients run top to bottom unless x1, y1, x2, y2 say otherwise.
        """
        if kind == "linear":
            attrs = {"x1": 0, "y1": 0, "x2": 0, "y2": 1, **attrs}
        given = "".join(f' {k}="{v}"' for k, v in attrs.items())
        marks = "".join(f'<stop offset="{o}" stop-color="{self.c[c]}" stop-opacity="{a}"/>' for o, c, a in stops)
        self.defs.append(f'<{kind}Gradient id="{name}"{given}>{marks}</{kind}Gradient>')
        return f"url(#{name})"

    def text(self, x, y, s, size, face="body", color="ink", anchor="start",
             spacing=0, cls="", halo=False, on=None):
        """Draw one line of text, baseline at y. halo knocks out lines behind it.

        on names the color behind the text; too little contrast is refused.
        """
        if on and contrast(self.c[color], self.c[on]) < MIN_CONTRAST:
            raise ValueError(f"{self.name}/{self.theme}: {s!r} in {color} is hard to read on {on}")
        if size < MIN_SIZE[self.layout]:
            raise ValueError(f"{self.name}/{self.layout}: {s!r} is {size}, min {MIN_SIZE[self.layout]}")
        w = measure(s, size, face, spacing)
        left = {"start": x, "middle": x - w / 2, "end": x - w}[anchor]
        if left < MARGIN - .01 or left + w > self.w - MARGIN + .01 or y - size * .75 < 0 or y + size * .25 > self.h:
            raise ValueError(f"{self.name}/{self.layout}: {s!r} runs off the sheet")
        self.faces.add(face)
        attrs = f' letter-spacing="{spacing}"' if spacing else ""
        if cls:
            attrs += f' class="{cls}"'
        if halo:
            attrs += f' stroke="{self.c[on or "bg"]}" stroke-width="6" stroke-linejoin="round" paint-order="stroke"'
        self.add(f'<text x="{x:g}" y="{y:g}" font-family="{face}" font-size="{size:g}" '
                 f'fill="{self.c[color]}" text-anchor="{anchor}"{attrs}>{escape(s)}</text>')
        return w

    def render(self):
        fonts = "".join(
            f'@font-face{{font-family:{f};src:url(data:font/woff2;base64,{FONTS[f]["woff2"]}) format("woff2")}}'
            for f in sorted(self.faces))
        # Safari ignores the media query inside <img>, so README asks for file.svg#still instead.
        calm = ("@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
                "#still:target *{animation:none!important}")
        return (
            f'<svg id="still" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}" role="img" aria-labelledby="t d">'
            f'<title id="t">{escape(self.title)}</title><desc id="d">{escape(self.desc)}</desc>'
            f'<style>{fonts}{"".join(self.css)}{calm}</style><defs>{"".join(self.defs)}</defs>'
            f'<rect width="100%" height="100%" fill="{self.c["bg"]}"/>{"".join(self.body)}</svg>\n')

    def save(self):
        suffix = "" if self.layout == "wide" else "-narrow"
        path = OUT / f"{self.name}{suffix}-{self.theme}.svg"
        path.write_text(self.render(), encoding="utf-8")
        return path


def build(draw):
    """Call draw(theme, layout) for all four variants; it must return a Sheet."""
    for theme in THEMES:
        for layout in WIDTHS:
            path = draw(theme, layout).save()
            print(f"{path.relative_to(ROOT)}  {path.stat().st_size / 1024:.0f} KB")
