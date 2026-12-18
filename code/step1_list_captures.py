"""Step 1. List every capture of each sample page with the CDX API.

Each row of the answer is one capture: when it was taken (timestamp)
and a fingerprint of the content the archive received (digest). Two
captures with the same digest hold the same bytes.

The script keeps what an earlier run found and asks only for the pages
still missing, so it can be run again after a failure.

    python code/step1_list_captures.py   ->  data/captures.csv
"""
import csv
import time

from common import CDX, DATA, PAUSE, SAMPLE, build_page_url, fetch


def list_captures(essay_id):
    """Return a list of {timestamp, digest} dicts, or None on failure."""
    params = {"url": build_page_url(essay_id), "output": "json",
              "fl": "timestamp,digest", "filter": "statuscode:200"}
    response = fetch(CDX, params)
    if response is None:
        return None
    rows = response.json()
    if not rows:
        return []
    header = rows[0]
    return [dict(zip(header, row)) for row in rows[1:]]


def main():
    with open(SAMPLE, encoding="utf-8") as fh:
        ids = [int(row["essay_id"]) for row in csv.DictReader(fh)]
    path = DATA / "captures.csv"
    found = []
    if path.exists():
        with open(path, encoding="utf-8") as fh:
            found = [{**row, "essay_id": int(row["essay_id"])}
                     for row in csv.DictReader(fh)]
    done = {row["essay_id"] for row in found}
    for number, essay_id in enumerate(ids, 1):
        if essay_id in done:
            continue
        captures = list_captures(essay_id)
        if captures is None:
            print(f"{essay_id}: no answer from the CDX API, try again")
            continue
        found += [{"essay_id": essay_id, **c} for c in captures]
        distinct = len({c["digest"] for c in captures})
        print(f"{number}/{len(ids)}  essay {essay_id}: "
              f"{len(captures)} captures, {distinct} distinct")
        time.sleep(PAUSE)
    found.sort(key=lambda row: (row["essay_id"], row["timestamp"]))
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh, fieldnames=["essay_id", "timestamp", "digest"])
        writer.writeheader()
        writer.writerows(found)
    print(len(found), "captures written to data/captures.csv")


if __name__ == "__main__":
    main()
