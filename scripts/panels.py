"""Full-width panels: banner, section headers, system scan, stack, activity, footer."""
import math
from datetime import timedelta

from svgkit import (
    BLACK, BODY, BOLD, DIM, GREY, HEAVY, MINCHO, RED, WHITE,
    arrow, document, line, rect, series_title, star, text, text_width,
)

WIDTH = 1600
MARGIN = 64

BANNER_HEIGHT = 640
# A large invisible circle around the name; arrows bounce off its right edge.
FIELD_CENTRE = (620, 320)
FIELD_RADIUS = 650
RIPPLE_HALF_ANGLE = math.radians(5)
# (angle in degrees around the field centre, start delay in seconds)
INCOMING_VECTORS = [
    (-18, 2.9), (-12, 4.4), (-6, 1.5), (0, 3.5), (6, 0.0), (12, 2.2), (18, 4.9), (24, 1.1),
]

BANNER_CSS = f"""
.in,.out,.hit{{animation:5.4s linear infinite both}}
.in{{animation-name:in}}.out{{animation-name:out}}.hit{{animation-name:hit}}
@keyframes in{{0%{{transform:translateX({FIELD_RADIUS + 480}px)}}40%{{transform:translateX({FIELD_RADIUS}px);opacity:1}}41%,100%{{transform:translateX({FIELD_RADIUS}px);opacity:0}}}}
@keyframes out{{0%,40%{{transform:translateX({FIELD_RADIUS}px);opacity:0}}41%{{transform:translateX({FIELD_RADIUS}px);opacity:1}}72%,100%{{transform:translateX({FIELD_RADIUS + 480}px);opacity:1}}}}
@keyframes hit{{0%,39%{{opacity:0}}41%{{opacity:1}}66%,100%{{opacity:0}}}}
"""


def ripple(radius, colour, width):
    x, y = radius * math.cos(RIPPLE_HALF_ANGLE), radius * math.sin(RIPPLE_HALF_ANGLE)
    return (
        f'<path d="M{x:.0f} {-y:.0f}A{radius} {radius} 0 0 1 {x:.0f} {y:.0f}" '
        f'fill="none" stroke="{colour}" stroke-width="{width}"/>'
    )


def reflected_vector(angle, delay):
    """A white arrow flies in, hits the field, and leaves red the way it came."""
    style = f'style="animation-delay:-{delay}s"'
    incoming = f'<g transform="scale(-1,1) translate(-150,0)">{arrow(0, 0, 150, 11, WHITE)}</g>'
    x, y = FIELD_CENTRE
    return (
        f'<g transform="translate({x},{y}) rotate({angle})">'
        f'<g class="in" {style}>{incoming}</g>'
        f'<g class="out" {style}>{arrow(0, 0, 190, 16, RED)}</g>'
        f'<g class="hit" {style}>{ripple(FIELD_RADIUS, WHITE, 5)}{ripple(FIELD_RADIUS - 18, RED, 3)}</g></g>'
    )


def banner():
    body = [
        *(reflected_vector(angle, delay) for angle, delay in INCOMING_VECTORS),
        text("PHIALITY", MARGIN - 10, 330, 340, HEAVY),
        series_title("一方通行", MARGIN, 452, 84),
        text("Reverse engineering, Linux, and software running", MARGIN, 536, 42, BODY, WHITE),
        text("where it was never meant to.", MARGIN, 586, 42, BODY, WHITE),
    ]
    return document(WIDTH, BANNER_HEIGHT, "".join(body), BANNER_CSS)


def section_header(japanese, english):
    """Lockup on the left, English on the right, chevrons marching one way between them."""
    height, step = 132, 44
    left = MARGIN + 74 * 0.62 * 7 + 74 * (len(japanese) + 0.7)
    right = WIDTH - MARGIN - text_width(english, 72, HEAVY) - 40
    chevrons = "".join(
        line([(x, 46), (x + 20, 66), (x, 86)], DIM, 9) for x in range(int(left) - step, int(right), step)
    )
    body = [
        f'<clipPath id="lane"><rect x="{left:.0f}" y="0" width="{right - left:.0f}" height="{height}"/></clipPath>',
        f'<g clip-path="url(#lane)"><g class="march">{chevrons}</g></g>',
        series_title(japanese, MARGIN, 92, 74),
        text(english, WIDTH - MARGIN, 92, 72, HEAVY, WHITE, "end"),
    ]
    css = f".march{{animation:march 1.4s linear infinite}}@keyframes march{{to{{transform:translateX({step}px)}}}}"
    return document(WIDTH, height, "".join(body), css)


def system_scan(profile):
    counts = [
        (f"{sum(profile.stars_by_repo.values()):,}", "stars"),
        (f"{profile.repo_count:,}", "public repos"),
        (f"{profile.followers:,}", "followers"),
    ]
    rows = [
        ("Based in", "Sydney, Australia"),
        ("On GitHub since", "January 2024"),
        ("Site", "phiality.com"),
    ]
    body = []
    x = MARGIN
    for number, label in counts:
        body.append(text(number, x, 176, 158, HEAVY))
        body.append(text(label, x + 4, 236, 40, BODY, GREY))
        x += max(text_width(number, 158, HEAVY), text_width(label, 40, BODY)) + 52
    left, right = 1000, WIDTH - MARGIN
    for index, (label, value) in enumerate(rows):
        y = 84 + index * 76
        body.append(text(label, left, y, 40, BODY, GREY))
        body.append(text(value, right, y, 48, BOLD, WHITE, "end"))
        if index < len(rows) - 1:
            body.append(rect(left, y + 24, right - left, 2, DIM))
    return document(WIDTH, 290, "".join(body))


def marquee_row(words, y, size, fill, seconds):
    """Words scrolling rightwards forever; the strip repeats so the loop is seamless."""
    gap, strip, x = 150, [], 0
    for word in words:
        strip.append(text(word, x, y, size, HEAVY, fill))
        x += text_width(word, size, HEAVY) + 30
        strip.append(arrow(x, y - size * 0.35, gap - 60, 12, RED))
        x += gap - 30
    period = x
    copies = "".join(f'<g transform="translate({period * n:.1f},0)">{"".join(strip)}</g>' for n in (-1, 0, 1))
    css = f".row{y}{{animation:row{y} {seconds}s linear infinite}}@keyframes row{y}{{to{{transform:translateX({period:.1f}px)}}}}"
    return f'<g class="row{y}">{copies}</g>', css


def stack():
    languages = ["PYTHON", "C", "C++", "JAVASCRIPT", "TYPESCRIPT", "C#"]
    tools = ["GHIDRA", "WINE", "PROTON", "GODOT", "OPENXR", "MODEMMANAGER", "MCP"]
    first, first_css = marquee_row(languages, 118, 110, WHITE, 38)
    second, second_css = marquee_row(tools, 238, 110, GREY, 54)
    return document(WIDTH, 280, first + second, first_css + second_css)


def activity(profile):
    """The contribution calendar as a vector field: busier day, longer arrow."""
    cell, top = 27.6, 150
    # level: (length, thickness, colour)
    styles = {1: (13, 3, GREY), 2: (18, 4.5, WHITE), 3: (22, 6, WHITE), 4: (25, 7.5, RED)}
    first_day = min(profile.contribution_levels)
    first_sunday = first_day - timedelta(days=(first_day.weekday() + 1) % 7)
    body = [
        text(profile.contribution_total, MARGIN, 104, 100, HEAVY),
        text("contributions in the last year", MARGIN + text_width(profile.contribution_total, 100, HEAVY) + 20, 104, 44, BODY, GREY),
    ]
    for day, level in sorted(profile.contribution_levels.items()):
        week, weekday = divmod((day - first_sunday).days, 7)
        x, y = MARGIN + week * cell, top + weekday * cell + cell / 2
        if day.day == 1:
            body.append(text(day.strftime("%b"), x, top + 7 * cell + 40, 30, BODY, GREY))
        if level == 0:
            body.append(rect(round(x + 9, 1), round(y - 2, 1), 4, 4, DIM))
            continue
        body.append(arrow(x, y, *styles[level]))
    return document(WIDTH, 410, "".join(body))


def footer():
    """Every arrow goes right except one."""
    height, lane_y, step = 330, 276, 92
    lane = "".join(arrow(x, lane_y, 56, 9, DIM) for x in range(-step, WIDTH, step))
    wrong_way = (
        rect(-20, lane_y - 24, 220, 48, BLACK)
        + f'<g transform="translate(180,{lane_y}) scale(-1,1)">{arrow(0, 0, 180, 16, RED)}</g>'
    )
    body = [
        text("規則違反の", MARGIN, 90, 52, MINCHO),
        rect(MARGIN, 112, 104, 104, RED),
        text("常", MARGIN + 7, 198, 90, MINCHO),
        text("習犯", MARGIN + 118, 198, 90, MINCHO),
        text("SERIAL RULE-BREAKING BEHAVIOR", WIDTH - MARGIN, 198, 90, HEAVY, WHITE, "end"),
        f'<g class="traffic">{lane}</g><g class="wrong-way">{wrong_way}</g>',
    ]
    css = (
        f".traffic{{animation:traffic 1.6s linear infinite}}@keyframes traffic{{to{{transform:translateX({step}px)}}}}"
        f".wrong-way{{transform:translateX({WIDTH // 2}px);animation:wrong-way 7s linear infinite}}"
        f"@keyframes wrong-way{{from{{transform:translateX({WIDTH + 40}px)}}to{{transform:translateX(-240px)}}}}"
    )
    return document(WIDTH, height, "".join(body), css)
