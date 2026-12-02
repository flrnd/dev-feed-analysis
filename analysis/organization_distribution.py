import json
from pathlib import Path

TARGET_ORGS = {
    "startupcafe",
    "necoz",
    "thethirdcup",
    "gde",
    "devengers",
}

profiles = {}

for path in Path("data/parsed/profiles").glob("*.json"):
    profile = json.loads(path.read_text())
    profiles[profile["author_id"]] = profile


def classify(author_id):
    profile = profiles.get(author_id)

    if profile is None:
        return "unknown"

    orgs = {org["slug"] for org in profile["organizations"]}

    if orgs & TARGET_ORGS:
        return "top_five"

    return "other" if orgs else "unaffiliated"


from collections import Counter

for path in sorted(Path("data/raw/feeds").glob("*.json")):
    snapshot = json.loads(path.read_text())

    articles = [
        a for a in snapshot["articles"]
        if not a["promoted"]
    ]

    authors = {a["author_id"] for a in articles}

    print(f"\n{snapshot['feed'].upper()}")
    print(f"Articles: {len(articles)}")
    print(f"Unique authors: {len(authors)}")

    print("Author distribution:")
    print(Counter(classify(a) for a in authors))

    print("Placement distribution:")
    print(Counter(classify(a["author_id"]) for a in articles))
