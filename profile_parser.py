import sys
import json
import re
from pathlib import Path
from bs4 import BeautifulSoup

html = Path(sys.argv[1]).read_text(encoding="utf-8")
soup = BeautifulSoup(html, "html.parser")

details = soup.select_one(".profile-header__details[data-url]")
dropdown = soup.select_one(".profile-dropdown[data-username]")
joined = soup.select_one(".profile-header__meta time[datetime]")
bio = soup.select_one(".profile-header__bio")

badges = [
    badge["title"]
    for badge in soup.select(".js-profile-badge[title]")
]

gem_milestones = []

for badge in badges:
    match = re.fullmatch(r"Community Favorite (\d+)", badge)
    if match:
        gem_milestones.append(int(match.group(1)))

organizations = []
org_header = soup.select_one(".spec-org-titles")

if org_header:
    card = org_header.find_parent(class_="crayons-card")

    for link in card.select("a[href]"):
        name = link.select_one("h4")

        if name:
            organizations.append({
                "slug": link["href"].strip("/"),
                "name": name.get_text(strip=True),
            })

profile = {
    "author_id": int(details["data-url"].split("/")[-1]),
    "username": dropdown["data-username"],
    "joined_at": joined["datetime"] if joined else None,
    "bio": bio.get_text(strip=True) if bio else None,
    "badges": badges,
    "badge_count": len(badges),
    "highest_gem_milestone": max(gem_milestones, default=None),
    "organizations": organizations,
}

print(json.dumps(profile, indent=2, ensure_ascii=False))
