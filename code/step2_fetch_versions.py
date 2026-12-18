"""Step 2. Download one capture per distinct digest: the first capture at which each new content appeared.

The ``id_`` flag after the timestamp asks for the page as it was captured, without the Wayback Machine's own
banner and rewritten links. Pages are cached in data/pages/, so the script can be stopped and run again.

    python code/step2_fetch_versions.py   ->  data/pages/<essay_id>_<timestamp>.html
"""
import csv
import time
from collections import defaultdict

from common import DATA, PAGES, PAUSE, get, page_url


def main():
    by_id = defaultdict(list)
    for row in csv.DictReader(open(DATA / "captures.csv", encoding="utf-8")):
        by_id[int(row["essay_id"])].append(row)
    todo = []
    for essay_id, rows in by_id.items():
        seen = set()
        for row in sorted(rows, key=lambda r: r["timestamp"]):
            if row["digest"] not in seen:  # a new digest = the page content changed
                seen.add(row["digest"])
                todo.append((essay_id, row["timestamp"]))
    print(len(todo), "distinct versions to fetch")
    for n, (essay_id, ts) in enumerate(todo, 1):
        path = PAGES / f"{essay_id}_{ts}.html"
        if path.exists():
            continue
        r = get(f"https://web.archive.org/web/{ts}id_/http://{page_url(essay_id)}")
        time.sleep(PAUSE)
        if r is None:
            print(f"{essay_id} {ts}: failed, run again later")
            continue
        path.write_bytes(r.content)  # raw bytes: decoding is a step of its own (step 3)
        print(f"{n}/{len(todo)}  {path.name}")


if __name__ == "__main__":
    main()
