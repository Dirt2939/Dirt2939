"""Shared drawing kit for the profile art: palette, outlined type and hexagonal pins.

Standard library only, so the GitHub Action can run it without installing anything.
Type is drawn as paths (from glyphs.json) because SVGs shown in a README cannot load fonts.
"""
import json
import math
import re
from pathlib import Path
from xml.sax.saxutils import escape

FONTS = json.loads((Path(__file__).with_name("glyphs.json")).read_text(encoding="utf-8"))

ACCENT = "#ff3d14"

THEMES = {
    "light": dict(bg="#dfddd6", ink="#161513", soft="#47453f", ghost="#c9c6be", wall="#cbc8c0",
                  accent_text="#cc2c08", face="#161513", on_face="#dfddd6", dot="#2b2a27",
                  levels=("#cbc8c0", "#9b978e", "#65625b", "#161513", ACCENT)),
    "dark": dict(bg="#1b1a18", ink="#eceae3", soft="#b4b1a8", ghost="#34322e", wall="#2a2925",
                 accent_text=ACCENT, face="#eceae3", on_face="#161513", dot="#d6d3cb",
                 levels=("#2f2d29", "#66635c", "#a19e95", "#eceae3", ACCENT)),
}


def n(value):
    """Compact number formatting."""
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


# ------------------------------------------------------------------ type

def measure(text, font, size, tracking=0):
    f = FONTS[font]
    k = size / f["upm"]
    return sum(f["glyphs"][c][0] * k + tracking for c in text) - (tracking if text else 0)


def cap_height(font, size):
    return FONTS[font]["cap"] * size / FONTS[font]["upm"]


def wrap(text, font, size, width):
    lines, line = [], ""
    for word in text.split():
        attempt = f"{line} {word}".strip()
        if line and measure(attempt, font, size) > width:
            lines.append(line)
            line = word
        else:
            line = attempt
    return lines + [line]


class Doc:
    """An SVG document that defines each glyph once and reuses it."""

    def __init__(self, width, height, title):
        self.w, self.h, self.title = width, height, title
        self.defs, self.css, self.body = {}, [], []

    def add(self, markup):
        self.body.append(markup)

    def define(self, key, markup):
        self.defs[key] = markup
        return key

    def text(self, text, x, y, font, size, fill, anchor="start", tracking=0):
        f = FONTS[font]
        k = size / f["upm"]
        width = measure(text, font, size, tracking)
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        cursor, uses = 0, []
        for char in text:
            advance, d = f["glyphs"][char]
            if d:
                key = f"{font[0]}{ord(char)}"
                self.defs.setdefault(key, f'<path id="{key}" d="{d}"/>')
                uses.append(f'<use href="#{key}" x="{round(cursor)}"/>')
            cursor += advance + tracking / k
        return (f'<g fill="{fill}" transform="translate({n(x)} {n(y)}) scale({k:.5f} {-k:.5f})">'
                f'{"".join(uses)}</g>')

    def render(self):
        style = "".join(self.css)
        if style:
            style += "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
            style = f"<style>{style}</style>"
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{n(self.w)}" height="{n(self.h)}" '
                f'viewBox="0 0 {n(self.w)} {n(self.h)}" role="img" aria-label="{escape(self.title)}">'
                f'<title>{escape(self.title)}</title>{style}'
                f'<defs>{"".join(self.defs.values())}</defs>{"".join(self.body)}</svg>\n')


# ------------------------------------------------------------------ pins

def hex_points(cx, cy, r):
    return [(cx + r * math.cos(math.radians(60 * i - 90)), cy + r * math.sin(math.radians(60 * i - 90)))
            for i in range(6)]


def path_of(points):
    return "M" + "L".join(f"{n(x)} {n(y)}" for x, y in points) + "Z"


def hex_path(cx, cy, r):
    return path_of(hex_points(cx, cy, r))


def hull(points):
    points = sorted(set(points))
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    halves = []
    for sequence in (points, points[::-1]):
        half = []
        for p in sequence:
            while len(half) > 1 and cross(half[-2], half[-1], p) <= 0:
                half.pop()
            half.append(p)
        halves += half[:-1]
    return halves


def pin(doc, key, r, dx, dy, top, side=ACCENT):
    """A raised pin: a hexagonal cap at the origin with its side swept towards (dx, dy)."""
    body = ""
    if dx or dy:
        body = f'<path fill="{side}" d="{path_of(hull(hex_points(0, 0, r) + hex_points(dx, dy, r)))}"/>'
    return doc.define(key, f'<g id="{key}">{body}<path fill="{top}" d="{hex_path(0, 0, r)}"/></g>')


# ------------------------------------------------------------------ type rasterised into pins

def contours(d):
    """Flatten a glyph outline (absolute M L H V Q C Z commands) into polygons."""
    polys, poly, pen = [], [], (0.0, 0.0)
    for command, args in re.findall(r"([MLHVQCZ])([^MLHVQCZ]*)", d):
        v = [float(a) for a in re.findall(r"-?\d+(?:\.\d+)?", args)]
        if command == "M":
            pen = (v[0], v[1])
            poly = [pen]
            for i in range(2, len(v), 2):  # pairs after a move are implicit line-tos
                pen = (v[i], v[i + 1])
                poly.append(pen)
        elif command == "Z":
            polys.append(poly)
        elif command == "H":
            for x in v:
                pen = (x, pen[1])
                poly.append(pen)
        elif command == "V":
            for y in v:
                pen = (pen[0], y)
                poly.append(pen)
        elif command == "L":
            for i in range(0, len(v), 2):
                pen = (v[i], v[i + 1])
                poly.append(pen)
        else:
            step = 4 if command == "Q" else 6
            for i in range(0, len(v), step):
                ctrl = [pen] + [(v[j], v[j + 1]) for j in range(i, i + step, 2)]
                for s in range(1, 9):
                    t, pts = s / 8, ctrl
                    while len(pts) > 1:
                        pts = [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1])
                               for a, b in zip(pts, pts[1:])]
                    poly.append(pts[0])
                pen = ctrl[-1]
    return polys


def inside(x, y, polys):
    winding = 0
    for poly in polys:
        for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
            if (y1 <= y < y2 or y2 <= y < y1) and x1 + (y - y1) * (x2 - x1) / (y2 - y1) > x:
                winding += 1 if y2 > y1 else -1
    return winding != 0


def pin_positions(text, x, baseline, font, size, pitch):
    """Centres of the hexagonal grid cells that fall inside the text."""
    f = FONTS[font]
    k = size / f["upm"]
    shapes, cursor = [], x
    for char in text:
        advance, d = f["glyphs"][char]
        if d:
            shapes.append((cursor, cursor + advance * k,
                           [[(cursor + px * k, baseline - py * k) for px, py in poly] for poly in contours(d)]))
        cursor += advance * k
    rise = pitch * math.sqrt(3) / 2
    top = baseline - cap_height(font, size) - pitch
    points = []
    for row in range(int((baseline + pitch - top) / rise) + 1):
        py = top + row * rise
        px = x + (pitch / 2 if row % 2 else 0)
        while px < cursor:
            if any(a <= px <= b and inside(px, py, polys) for a, b, polys in shapes):
                points.append((px, py))
            px += pitch
    return points


def wall(doc, theme, pitch, radius, width, height, rx=10):
    """Panel background: a flush wall of pins."""
    rise = pitch * math.sqrt(3) / 2
    tile = "".join(hex_path(x, y, radius) for x, y in
                   ((pitch / 2, rise / 2), (0, rise * 1.5), (pitch, rise * 1.5)))
    doc.define("wall", f'<pattern id="wall" width="{n(pitch)}" height="{n(rise * 2)}" patternUnits="userSpaceOnUse">'
                       f'<path fill="{theme["wall"]}" d="{tile}"/></pattern>')
    doc.add(f'<rect width="{n(width)}" height="{n(height)}" rx="{rx}" fill="{theme["bg"]}"/>'
            f'<rect width="{n(width)}" height="{n(height)}" rx="{rx}" fill="url(#wall)" opacity=".55"/>')


def arrow(x, y, size, color, stroke=2):
    """Up-right arrow whose bottom-left corner sits at (x, y)."""
    return (f'<path d="M{n(x)} {n(y)}l{n(size)} {n(-size)}M{n(x + size * .2)} {n(y - size)}h{n(size * .8)}'
            f'v{n(size * .8)}" fill="none" stroke="{color}" stroke-width="{stroke}"/>')
