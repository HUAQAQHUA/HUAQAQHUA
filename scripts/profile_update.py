"""Daily refresh. Only the profile repository's Actions token is needed."""
from __future__ import annotations

import json
import os
import re
from collections import Counter
from html import escape
from pathlib import Path
from urllib.parse import quote, urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

from calendar_svg import render

ROOT = Path(__file__).resolve().parents[1]
OWNER = "HUAQAQHUA"
QUERY = """
query Profile($login: String!) {
  user(login: $login) {
    login
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date weekday contributionCount contributionLevel } }
      }
    }
    starredRepositories { totalCount }
    repositories(privacy: PUBLIC, isFork: false, ownerAffiliations: [OWNER], first: 100,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes { name primaryLanguage { name } }
    }
  }
}
"""


def section(readme, name, text):
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    if readme.count(start) != 1 or readme.count(end) != 1:
        raise ValueError(f"Check README markers for {name}")
    left, middle = readme.split(start)
    _, right = middle.split(end)
    return left + start + "\n" + (text.strip() + "\n" if text.strip() else "") + end + right


def get_profile():
    # Never run the calendar query using a local personal token.
    if os.getenv("GITHUB_REPOSITORY") != f"{OWNER}/{OWNER}" or os.getenv("GITHUB_ACTIONS") != "true":
        raise RuntimeError("Use the profile workflow with its built-in repository token.")
    request = Request("https://api.github.com/graphql",
                      data=json.dumps({"query": QUERY, "variables": {"login": OWNER}}).encode(),
                      headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"],
                               "Content-Type": "application/json"})
    with urlopen(request, timeout=25) as response:
        result = json.load(response)
    if result.get("errors"):
        raise RuntimeError([e["message"] for e in result["errors"]])
    return result["data"]["user"]


def activity(profile):
    weeks = [week["contributionDays"] for week in
             profile["contributionsCollection"]["contributionCalendar"]["weeks"]]
    days = [d["contributionCount"] for week in weeks for d in week if d["contributionCount"]]
    repos = profile["repositories"]
    stars = profile["starredRepositories"]["totalCount"]
    stats = [f"公开仓库 **{repos['totalCount']}** 个",
             f"[收藏 **{stars}** 个项目](https://github.com/{OWNER}?tab=stars)"]
    if days:
        stats.insert(0, f"近一年 **{len(days)}** 天有贡献，累计 **{sum(days)}** 次")
    languages = Counter(repo["primaryLanguage"]["name"] for repo in repos["nodes"]
                        if repo["name"].lower() != OWNER.lower() and repo["primaryLanguage"])
    description = "　·　".join(stats)
    if languages:
        description += "\n\n公开项目里常用的语言　" + " · ".join(
            escape(name) for name, _ in languages.most_common(4))
    description += '\n\n<img src="./assets/activity.svg" width="100%" alt="蓝色像素小蛇游过过去一年的公开贡献日历">'
    return description, render(weeks)


def public_url(url):
    parsed = urlsplit(url)
    return (parsed.scheme == "https" and parsed.hostname and "." in parsed.hostname
            and not parsed.username and not parsed.password
            and not re.search(r"[\x00-\x20<>]", url))


def posts(feed):
    if len(feed) > 2_000_000 or b"<!DOCTYPE" in feed.upper():
        raise ValueError("Expected a small, public RSS 2.0 feed")
    root = ET.fromstring(feed)
    channel = root.find("channel")
    if channel is None:
        raise ValueError("Expected an RSS channel")
    homepage = urlsplit(channel.findtext("link", ""))
    lines = []
    for item in channel.findall("item"):
        link = item.findtext("link", "").strip()
        title = " ".join(item.findtext("title", "").split())[:100]
        if not title or not public_url(link) or urlsplit(link).netloc != homepage.netloc:
            continue
        label = re.sub(r"([\\\x60*_\[\]~!|@])", r"\\\1", escape(title))
        lines.append(f"- [{label}]({quote(link, safe=':/%-._~')})")
        if len(lines) == 3:
            break
    return "### 最近文章\n\n" + "\n".join(lines) if lines else ""


def main():
    path = ROOT / "README.md"
    stats, svg = activity(get_profile())
    readme = section(path.read_text(encoding="utf-8"), "activity", stats)
    feed_url = os.getenv("BLOG_RSS_URL", "").strip()
    if feed_url:
        try:
            if not public_url(feed_url):
                raise ValueError("Expected a public HTTPS feed")
            with urlopen(feed_url, timeout=15) as response:
                articles = posts(response.read(2_000_001))
            readme = section(readme, "posts", articles)
        except (OSError, ValueError, ET.ParseError):
            print("::warning::RSS unavailable. Keeping the previous posts.")
    else:
        readme = section(readme, "posts", "")
    (ROOT / "assets/activity.svg").write_text(svg, encoding="utf-8")
    path.write_text(readme, encoding="utf-8")


if __name__ == "__main__":
    main()
