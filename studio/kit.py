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
# Scene colors, shared by every drawing: a bright day in light mode, the same place lit up
# at night in dark mode. `live` always means data on the move. `cream` and `night` are the
# text colors for deep and pale surfaces, and are the same in both themes.
SCENE = {
    "light": dict(sky_top="#3f9fc4", sky_mid="#a5dbdd", sky_low="#ffe3b0", sun="#ff8a5c", cloud="#fff6e6",
                  far="#8cc3c9", hill="#5aa79b", leaf="#2f8068", ground="#24594f",
                  strata1="#b5442f", strata2="#8e3350", strata3="#5f2c62", strata4="#3b2a66", strata5="#23204f",
                  coral="#f0644a", marigold="#f7b030", teal="#17897f", blue="#2c6fbb", plum="#7b3f86",
                  pink="#f49aa6", wall="#fff1d9", shade="#e3c9a4", glass="#bfe6ea", window="#2f5f86",
                  live="#ffc83d"),
    "dark": dict(sky_top="#14133d", sky_mid="#40246b", sky_low="#b8456d", sun="#ffe2a8", cloud="#5a3a80",
                 far="#3a2a6b", hill="#2a2458", leaf="#1f6b63", ground="#17383f",
                 strata1="#6b2742", strata2="#4f2356", strata3="#38205c", strata4="#251c52", strata5="#17163f",
                 coral="#e8604f", marigold="#f2a634", teal="#1f9c93", blue="#3672c4", plum="#8a4a9c",
                 pink="#e88aa3", wall="#3d3672", shade="#2a2656", glass="#ffd98a", window="#ffd166",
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
        calm = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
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
