"""Drawing primitives. Text becomes outlines because GitHub blocks web fonts in SVGs."""
import base64
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

SCRIPTS = Path(__file__).parent
SOURCE = SCRIPTS / "source"

BLACK = "#0a0a0a"
PANEL = "#141414"
GREY = "#9a9a9a"
DIM = "#3a3a3a"
WHITE = "#f4f4f4"
RED = "#e3102c"


def load_font(filename):
    return TTFont(SCRIPTS / "fonts" / filename)


HEAVY = load_font("BarlowCondensed-Black.ttf")
BOLD = load_font("BarlowCondensed-Bold.ttf")
BODY = load_font("BarlowCondensed-Medium.ttf")
MINCHO = load_font("NotoSerifJP-Black-subset.otf")


def text_width(content, size, font):
    glyph_names = font.getBestCmap()
    units = sum(font["hmtx"][glyph_names[ord(char)]][0] for char in content)
    return units * size / font["head"].unitsPerEm


def text(content, x, y, size, font=BODY, fill=WHITE, anchor="start"):
    """Outlined text with its baseline at y."""
    offsets = {"start": 0, "middle": 0.5, "end": 1}
    x -= text_width(content, size, font) * offsets[anchor]
    scale = size / font["head"].unitsPerEm
    glyphs, glyph_names = font.getGlyphSet(), font.getBestCmap()
    pen = SVGPathPen(glyphs, ntos=lambda value: f"{value:.1f}".removesuffix(".0"))
    for char in content:
        name = glyph_names[ord(char)]
        glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        x += font["hmtx"][name][0] * scale
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def rect(x, y, width, height, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{fill}" {extra}/>'


def line(points, stroke, width=3, extra=""):
    path = " ".join(f"{x},{y}" for x, y in points)
    return f'<polyline points="{path}" fill="none" stroke="{stroke}" stroke-width="{width}" {extra}/>'


def arrow(x, y, length, thickness, fill):
    """One-way-sign arrow pointing right, its tail centred on (x, y)."""
    half, head = thickness / 2, thickness * 1.5
    neck, tip = x + length - head, x + length
    return (
        f'<path fill="{fill}" d="M{x:.1f} {y - half:.1f}H{neck:.1f}V{y - head:.1f}'
        f'L{tip:.1f} {y:.1f}L{neck:.1f} {y + head:.1f}V{y + half:.1f}H{x:.1f}Z"/>'
    )


def star(x, y, radius, fill):
    ten_points = "0,-1 .24,-.32 .95,-.31 .38,.12 .59,.81 0,.4 -.59,.81 -.38,.12 -.95,-.31 -.24,-.32"
    return f'<polygon transform="translate({x},{y}) scale({radius})" fill="{fill}" points="{ten_points}"/>'


def jpeg(filename, x, y, width, height):
    data = base64.b64encode((SOURCE / filename).read_bytes()).decode()
    return f'<image x="{x}" y="{y}" width="{width}" height="{height}" href="data:image/jpeg;base64,{data}"/>'


def series_title(ending, x, y, size):
    """The show's logo lockup: "A Certain Developer's ...", first kanji in a red block."""
    lead = "とある開発者の"
    lead_size = size * 0.62
    block_x = x + text_width(lead, lead_size, MINCHO) + size * 0.15
    block = size * 1.16
    return "".join([
        text(lead, x, y, lead_size, MINCHO),
        rect(round(block_x, 1), round(y - size * 0.96, 1), round(block, 1), round(block, 1), RED),
        text(ending[0], block_x + size * 0.08, y, size, MINCHO),
        text(ending[1:], block_x + block + size * 0.1, y, size, MINCHO),
    ])


def document(width, height, body, css=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">'
        f"<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
        f"{rect(0, 0, width, height, BLACK)}{body}</svg>\n"
    )
