"""Checks run before merge: README files exist and every drawing is safe and small."""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_KB = 200
BANNED_TAGS = {"script", "foreignObject", "image", "iframe", "a",
               "animate", "animateMotion", "animateTransform", "set"}  # reduced motion cannot stop these


def check_svg(path):
    text = path.read_text(encoding="utf-8")
    if len(text.encode()) > MAX_KB * 1024:
        yield f"larger than {MAX_KB} KB"
    if "<!DOCTYPE" in text or "<!ENTITY" in text:
        yield "declares a DOCTYPE or ENTITY"
        return
    if re.search(r"<\?(?!xml\s)", text):
        yield "has a processing instruction"
    try:
        root = ET.fromstring(text)
    except ET.ParseError as error:
        yield f"is not valid XML: {error}"
        return
    for node in root.iter():
        tag = node.tag.rsplit("}", 1)[-1]
        if tag in BANNED_TAGS:
            yield f"contains <{tag}>"
        for name, value in node.attrib.items():
            name = name.rsplit("}", 1)[-1]
            if name.lower().startswith("on"):
                yield f"has an event handler: {name}"
            if name == "href" and not value.startswith("#"):
                yield "links outside itself"
    if "@import" in text or "image-set(" in text or re.search(r"url\(\s*['\"]?(?!#|data:font/woff2)", text):
        yield "loads an outside resource"
    css = re.sub(r"<!--.*?-->|/\*.*?\*/", "", text, flags=re.S)
    if not re.search(r"@media\s*\(\s*prefers-reduced-motion", css):
        yield "ignores prefers-reduced-motion"
    if root.get("id") != "still" or "#still:target" not in css:
        yield "has no #still version"


def check_readme(path):
    text = path.read_text(encoding="utf-8")
    refs = re.findall(r"""(?:src|srcset|href)=["']([^"']+)["']""", text) + re.findall(r"""\]\(([^)\s]+)(?:\s+"[^"]*")?\)""", text)
    for ref in refs:
        if ref.startswith("http://"):
            yield f"uses plain http: {ref}"
        elif not re.match(r"https://|mailto:|#", ref) and not (ROOT / ref.partition("#")[0]).is_file():
            yield f"points at a missing file: {ref}"
    for tag in re.findall(r"<img\b[^>]*>", text):
        if not re.search(r'alt="[^"]+"', tag):
            yield f"has an image without alt text: {tag[:80]}"
    for picture in re.findall(r"<picture\b.*?</picture>", text, re.S):
        sources = re.findall(r'<source media="([^"]*)" srcset="([^"]*)"', picture)
        moving = {ref for media, ref in sources if "reduced-motion" not in media}
        moving |= set(re.findall(r'<img src="([^"]*)"', picture))
        still = {ref for media, ref in sources if "reduced-motion" in media}
        for ref in sorted(moving):
            if ref + "#still" not in still:
                yield f"has no still version for reduced motion: {ref}"
        order = ["reduced-motion" not in media for media, _ in sources]
        if order != sorted(order):  # a browser takes the first source that matches
            yield f"lists a moving source before a still one: {sources[0][1]}"
    outside = re.sub(r"<picture\b.*?</picture>", "", text, flags=re.S)
    for ref in re.findall(r'<img\b[^>]*?\ssrc="(assets/[^"#]+\.svg)"', outside):
        yield f"shows a moving drawing with no <picture> for reduced motion: {ref}"
    images = re.findall(r"""<(?:img|source)\b[^>]*?\ssrc(?:set)?=["']?((?:https?:)?//[^"'\s>]+)""", text, re.I)
    images += re.findall(r"!\[[^\]]*\]\(((?:https?:)?//[^)\s]+)", text)
    for ref in images:
        yield f"loads an image from another site: {ref}"


def main():
    drawings = sorted((ROOT / "assets").glob("*.svg"))
    problems = [f"{p.relative_to(ROOT)} {m}" for p in drawings for m in check_svg(p)]
    problems += [f"README.md {m}" for m in check_readme(ROOT / "README.md")]
    if not drawings:
        problems.append("assets/ has no drawings")
    print("\n".join(problems) or f"OK: README.md and {len(drawings)} drawings")
    return bool(problems)


if __name__ == "__main__":
    sys.exit(main())
