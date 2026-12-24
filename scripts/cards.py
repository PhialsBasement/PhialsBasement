"""Project cards: an illustration of what the project does, then its name and stars."""
import math
from dataclasses import dataclass
from typing import Callable

from svgkit import (
    BLACK, BODY, DIM, GREY, HEAVY, PANEL, RED, WHITE,
    arrow, document, jpeg, line, rect, star, text, text_width,
)

WIDTH, HEIGHT = 780, 540
ART_HEIGHT = 290
CARD_CSS = """
.flow{stroke-dasharray:14 12;animation:flow 1.1s linear infinite}@keyframes flow{to{stroke-dashoffset:-26}}
.pulse{animation:pulse 2.4s ease-out infinite both}@keyframes pulse{0%,100%{opacity:.2}25%{opacity:1}}
.load{transform-origin:220px 0;animation:load 5s ease-in-out infinite}@keyframes load{0%{transform:scaleX(0)}70%,100%{transform:none}}
"""


def node(x, y, size, fill):
    return rect(x - size / 2, y - size / 2, size, size, fill)


def crawl_graph():
    """One page fans out to every page it links to; a broken link shows red."""
    pages = [(390, y) for y in (65, 145, 225)]
    links, nodes = [], []
    for index, (x, y) in enumerate(pages):
        links.append(line([(110, 145), (x, y)], WHITE, 3, 'class="flow"'))
        nodes.append(node(x, y, 30, WHITE))
        for offset in (-20, 20):
            broken = index == 1 and offset > 0
            colour = RED if broken else GREY
            links.append(line([(x, y), (670, y + offset)], colour, 3, 'class="flow"'))
            nodes.append(node(670, y + offset, 22, colour))
    return "".join(links + nodes + [node(110, 145, 54, WHITE)])


def modem_signal():
    """A phone transmitting."""
    waves = []
    for index, radius in enumerate((90, 150, 210, 270, 330)):
        dx, dy = radius * math.cos(math.radians(32)), radius * math.sin(math.radians(32))
        for side in (-1, 1):
            x, sweep = 390 + side * dx, 1 if side > 0 else 0
            waves.append(
                f'<path class="pulse" style="animation-delay:{index * 0.22:.2f}s" fill="none" stroke="{RED if index == 0 else WHITE}" '
                f'stroke-width="7" d="M{x:.0f} {145 - dy:.0f}A{radius} {radius} 0 0 {sweep} {x:.0f} {145 + dy:.0f}"/>'
            )
    phone = rect(340, 45, 100, 200, WHITE, 'rx="14"') + rect(349, 56, 82, 178, BLACK, 'rx="6"')
    bars = "".join(rect(364 + n * 14, 165 - n * 14, 9, 20 + n * 14, RED) for n in range(4))
    return "".join(waves) + phone + bars


def planet():
    return jpeg("regolith.jpg", 0, 0, WIDTH, ART_HEIGHT)


def function_hook():
    """Game code runs down the left; a detour jumps out to plugin code and back."""
    code = [rect(90, 40 + n * 27, 150 + (n * 67) % 110, 13, RED if n == 3 else DIM) for n in range(8)]
    plugin = [rect(520, 80 + n * 27, 110 + (n * 53) % 70, 13, WHITE) for n in range(5)]
    detour = [
        line([(300, 128), (410, 128), (410, 86), (470, 86)], RED, 7, 'class="flow"'),
        arrow(458, 86, 44, 10, RED),
        line([(500, 195), (410, 195), (410, 155), (330, 155)], WHITE, 7, 'class="flow"'),
        f'<g transform="translate(342,155) scale(-1,1)">{arrow(0, 0, 44, 10, WHITE)}</g>',
    ]
    return "".join(code + plugin + detour)


def recursive_rounds():
    """Each round proposes three answers and only one goes through."""
    winners = [145, 65, 225, 145]
    parts = []
    for round_index in range(3):
        x, next_x = 110 + round_index * 190, 300 + round_index * 190
        start = (x, winners[round_index])
        for y in (65, 145, 225):
            won = y == winners[round_index + 1]
            parts.append(line([start, (next_x, y)], RED if won else DIM, 6 if won else 3, 'class="flow"' if won else ""))
            parts.append(node(next_x, y, 32 if won else 18, WHITE if won else DIM))
    return "".join(parts) + node(110, 145, 46, WHITE)


def installer_window():
    """A Windows installer that finishes."""
    return "".join([
        rect(180, 40, 420, 210, WHITE),
        rect(184, 78, 412, 168, BLACK),
        *(rect(500 + n * 32, 51, 16, 16, RED if n == 2 else BLACK) for n in range(3)),
        rect(220, 112, 210, 14, WHITE),
        rect(220, 140, 140, 14, DIM),
        rect(220, 190, 340, 22, DIM),
        rect(220, 190, 340, 22, RED, 'class="load"'),
    ])


@dataclass
class Project:
    repo: str
    title: str
    description: tuple[str, str]
    language: str
    draw: Callable[[], str]


PROJECTS = [
    Project("LibreCrawl", "LIBRECRAWL", ("Free, open source SEO crawler. The alternative", "to paying for Screaming Frog."), "Python", crawl_graph),
    Project("s21-modem", "S21-MODEM", ("Native modem stack for the Galaxy S21 Ultra on", "postmarketOS: VoLTE, SMS and data, no Android."), "Python", modem_signal),
    Project("regolith", "REGOLITH", ("True-scale planets for Godot, flown from orbit", "to the ground in one take."), "C++", planet),
    Project("grw-scripthook", "GRW SCRIPTHOOK", ("ScriptHookV for Ghost Recon Wildlands, found", "function by function in Ghidra."), "C", function_hook),
    Project("Chain-of-Recursive-Thoughts", "CORT", ("Chain of Recursive Thoughts. Makes an AI argue", "with itself until the best answer survives."), "JavaScript", recursive_rounds),
    Project("wine-adobe-installers", "WINE ADOBE INSTALLERS", ("Wine and Proton builds, patched so Adobe's", "installers actually run on Linux."), "C", installer_window),
]


def card(project, stars):
    count = f"{stars:,}"
    count_x = 36 + text_width(project.language, 34, BODY) + 40
    body = [
        rect(0, 0, WIDTH, ART_HEIGHT, PANEL),
        f'<svg width="{WIDTH}" height="{ART_HEIGHT}">{project.draw()}</svg>',
        text(project.title, 34, 366, 76, HEAVY),
        text(project.description[0], 36, 412, 35, BODY, WHITE),
        text(project.description[1], 36, 452, 35, BODY, WHITE),
        text(project.language, 36, 510, 34, BODY, GREY),
        star(count_x + 12, 499, 14, RED),
        text(count, count_x + 36, 510, 34, BODY, GREY),
        arrow(620, 499, 124, 14, WHITE),
    ]
    return document(WIDTH, HEIGHT, "".join(body), CARD_CSS)
