"""Step 2. Download one capture for each distinct version of a page.

For each new digest, the script downloads the first capture at which
that content appeared. The 'id_' flag after the timestamp asks for the
page as it was captured, without the Wayback Machine's banner and
rewritten links. Pages are cached in data/pages/, so the script can be
stopped and run again.

    python code/step2_fetch_versions.py
    ->  data/pages/<essay_id>_<timestamp>.html
"""
import csv
import time
from collections import defaultdict

from common import DATA, PAGES, PAUSE, build_page_url, fetch

WAYBACK = "https://web.archive.org/web"


def main():
    captures_by_id = defaultdict(list)
    with open(DATA / "captures.csv", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            captures_by_id[int(row["essay_id"])].append(row)
    todo = []
    for essay_id, rows in captures_by_id.items():
        seen = set()
        for row in sorted(rows, key=lambda r: r["timestamp"]):
            if row["digest"] not in seen:  # new digest: content changed
                seen.add(row["digest"])
                todo.append((essay_id, row["timestamp"]))
    print(len(todo), "distinct versions to fetch")
    for number, (essay_id, stamp) in enumerate(todo, 1):
        path = PAGES / f"{essay_id}_{stamp}.html"
        if path.exists():
            continue
        url = f"{WAYBACK}/{stamp}id_/http://{build_page_url(essay_id)}"
        response = fetch(url)
        time.sleep(PAUSE)
        if response is None:
            print(f"{essay_id} {stamp}: failed, run again later")
            continue
        # keep the raw bytes: decoding is a step of its own (step 3)
        path.write_bytes(response.content)
        print(f"{number}/{len(todo)}  {path.name}")


if __name__ == "__main__":
    main()
