import json
from pathlib import Path
from collections import defaultdict

feeds = defaultdict(list)

for path in sorted(Path("data/raw/feeds").glob("*.json")):
    snapshot = json.loads(path.read_text())
    feeds[snapshot["feed"]].append(snapshot)


def identifiers(snapshot, key):
    return {
        article[key]
        for article in snapshot["articles"]
        if not article["promoted"]
    }


for feed, snapshots in feeds.items():
    print(f"\n{feed.upper()}")

    for previous, current in zip(snapshots, snapshots[1:]):
        print(f"\n{previous['source_file']}")
        print(f"-> {current['source_file']}")

        for key in ("article_id", "author_id"):
            before = identifiers(previous, key)
            after = identifiers(current, key)

            retained = before & after
            new = after - before
            removed = before - after

            retention = len(retained) / len(before) if before else 0

            print(
                f"{key}: "
                f"retained={len(retained)}, "
                f"new={len(new)}, "
                f"removed={len(removed)}, "
                f"retention={retention:.1%}"
            )
