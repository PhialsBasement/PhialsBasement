"""Run with: python -m unittest discover scripts"""
import unittest
import xml.etree.ElementTree as ElementTree
from datetime import date

from build import render_all
from cards import PROJECTS
from github_data import Profile, parse_contributions

QUIET_DAY, BUSY_DAY = date(2026, 12, 23), date(2026, 12, 24)
CALENDAR_HTML = """
<h2>1,454 contributions in the last year</h2>
<td data-date="2026-12-23" data-level="0"></td>
<td data-date="2026-12-24" data-level="4"></td>
"""


class ContributionParsing(unittest.TestCase):
    def test_reads_total_and_level_of_each_day(self):
        total, levels = parse_contributions(CALENDAR_HTML)
        self.assertEqual(total, "1,454")
        self.assertEqual(levels, {QUIET_DAY: 0, BUSY_DAY: 4})

    def test_changed_markup_is_an_error_not_an_empty_graph(self):
        with self.assertRaises(ValueError):
            parse_contributions("<html></html>")


class Rendering(unittest.TestCase):
    def test_every_image_is_well_formed_xml(self):
        stars = {project.repo: 1 for project in PROJECTS}
        profile = Profile(148, 84, stars, "1,454", {QUIET_DAY: 0, BUSY_DAY: 4})
        for name, svg in render_all(profile).items():
            with self.subTest(image=name):
                ElementTree.fromstring(svg)


if __name__ == "__main__":
    unittest.main()
