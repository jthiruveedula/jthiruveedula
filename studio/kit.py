"""Shared drawing kit for the profile artwork. Standard library only.

Every sheet is drawn once per theme and layout: wide (1200 units) for desktop and
narrow (600 units) for phones. Colors come from THEMES and text goes through
Sheet.text(), which measures real glyph widths and refuses to draw text that is
too small or would run off the sheet.
"""
import json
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
WIDTHS = {"wide": 1200, "narrow": 600}
# Smallest font size, in sheet units, that stays readable once GitHub scales it.
MIN_SIZE = {"wide": 17, "narrow": 19}
MARGIN = 8


def measure(text, size, face="body", spacing=0):
    """Width of text in sheet units."""
    adv = FONTS[face]["adv"]
    missing = [c for c in text if c not in adv]
    if missing:
        raise ValueError(f"glyphs not in font subset: {missing}")
    return sum(adv[c] for c in text) * size + spacing * len(text)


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

    def text(self, x, y, s, size, face="body", color="ink", anchor="start",
             spacing=0, cls="", halo=False):
        """Draw one line of text, baseline at y. halo knocks out lines behind it."""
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
            attrs += f' stroke="{self.c["bg"]}" stroke-width="6" stroke-linejoin="round" paint-order="stroke"'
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
