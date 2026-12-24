"""Regenerate every SVG in assets/. Needs fonttools."""
from pathlib import Path

import panels
from cards import PROJECTS, card
from github_data import fetch_profile

ASSETS = Path(__file__).parent.parent / "assets"


def render_all(profile):
    images = {
        "banner": panels.banner(),
        "header-scan": panels.section_header("身体検査", "SYSTEM SCAN"),
        "scan": panels.system_scan(profile),
        "header-projects": panels.section_header("実験記録", "PROJECTS"),
        "header-stack": panels.section_header("演算領域", "STACK"),
        "stack": panels.stack(),
        "header-activity": panels.section_header("活動観測", "ACTIVITY"),
        "activity": panels.activity(profile),
        "footer": panels.footer(),
    }
    for project in PROJECTS:
        images[f"card-{project.repo}"] = card(project, profile.stars_by_repo[project.repo])
    return images


def main():
    images = render_all(fetch_profile())
    ASSETS.mkdir(exist_ok=True)
    for name, svg in images.items():
        (ASSETS / f"{name}.svg").write_text(svg)


if __name__ == "__main__":
    main()
