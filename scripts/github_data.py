"""Public GitHub numbers shown on the profile."""
import json
import os
import re
import urllib.request
from dataclasses import dataclass
from datetime import date

USER = "PhialsBasement"
TIMEOUT_SECONDS = 30
REPOS_PER_PAGE = 100


@dataclass
class Profile:
    followers: int
    repo_count: int
    stars_by_repo: dict[str, int]  # forks excluded
    contribution_total: str
    contribution_levels: dict[date, int]  # 0 (none) to 4 (busiest)


def fetch(url):
    headers = {"User-Agent": "profile-readme"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return response.read().decode()


def fetch_repos():
    repos, page = [], 1
    while True:
        url = f"https://api.github.com/users/{USER}/repos?per_page={REPOS_PER_PAGE}&page={page}"
        batch = json.loads(fetch(url))
        repos += batch
        if len(batch) < REPOS_PER_PAGE:
            return repos
        page += 1


def parse_contributions(html):
    """Return (total, level per day) from the public contribution calendar."""
    total = re.search(r"([\d,]+)\s+contributions?\s+in the last year", html)
    levels = {}
    for cell in re.findall(r"<td[^>]*data-date[^>]*>", html):
        day = re.search(r'data-date="([\d-]+)"', cell)
        level = re.search(r'data-level="([0-4])"', cell)
        if day and level:
            levels[date.fromisoformat(day[1])] = int(level[1])
    if not total or not levels:
        raise ValueError("GitHub's contribution calendar markup has changed")
    return total[1], levels


def fetch_profile():
    user = json.loads(fetch(f"https://api.github.com/users/{USER}"))
    total, levels = parse_contributions(fetch(f"https://github.com/users/{USER}/contributions"))
    stars = {repo["name"]: repo["stargazers_count"] for repo in fetch_repos() if not repo["fork"]}
    return Profile(user["followers"], user["public_repos"], stars, total, levels)
