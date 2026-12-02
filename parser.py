import sys
import json
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from bs4 import BeautifulSoup

html = Path(sys.argv[1]).read_text(encoding="utf-8")
soup = BeautifulSoup(html, "html.parser")

articles = []

body = soup.body
container = soup.select_one("#index-container")
last_updated = soup.select_one('meta[name="last-updated"]')

snapshot = {
   "feed": Path(sys.argv[1]).stem.split("_", 1)[1],
    "internal_feed": container.get("data-feed") if container else None,
    "source_file": Path(sys.argv[1]).name,
    "server_last_updated": last_updated.get("content") if last_updated else None,
    "user_status": body.get("data-user-status"),
    "deployed_commit": body.get("data-latest-commit-id"),
    "deployed_at": body.get("data-deployed-at"),
    "feature_flags": body.get(
        "data-global-feature-flags-enabled", ""
    ).split(),
}

for position, story in enumerate(
    soup.select(".crayons-story[data-feed-content-id]"), start=1
):
    article_id = story.get("data-feed-content-id")
    author_id = story.get("data-content-user-id")
    link = story.select_one(".crayons-story__hidden-navigation-link")

    if not author_id or not link:
        continue

    url = urlparse(link["href"])

    articles.append({
        "position": position,
        "article_id": int(article_id),
        "author_id": int(author_id),
        "username": url.path.strip("/").split("/")[0],
        "path": url.path,
        "promoted": "bb" in parse_qs(url.query),
    })

snapshot["articles"] = articles
print(json.dumps(snapshot, indent=2))
