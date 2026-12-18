"""Step 1. Ask the Wayback Machine's CDX API for every capture of each sample page.

Each row of the answer is one capture: when it was taken (timestamp) and a fingerprint of the content the
archive received (digest). Two captures with the same digest hold the same bytes.

    python code/step1_list_captures.py   ->  data/captures.csv
"""
import csv
import time

from common import CDX, DATA, PAUSE, SAMPLE, get, page_url


def captures(essay_id):
    params = {"url": page_url(essay_id), "output": "json",
              "fl": "timestamp,digest", "filter": "statuscode:200"}
    r = get(CDX, params)
    if r is None:
        return None
    rows = r.json()
    return [dict(zip(rows[0], row)) for row in rows[1:]] if rows else []


def main():
    ids = [int(row["essay_id"]) for row in csv.DictReader(open(SAMPLE, encoding="utf-8"))]
    out, path = [], DATA / "captures.csv"
    if path.exists():  # keep what an earlier run found, and ask only for the pages still missing
        out = [{**r, "essay_id": int(r["essay_id"])} for r in csv.DictReader(open(path, encoding="utf-8"))]
    done = {r["essay_id"] for r in out}
    for n, essay_id in enumerate(ids, 1):
        if essay_id in done:
            continue
        caps = captures(essay_id)
        if caps is None:
            print(f"{essay_id}: no answer from the CDX API, run again later")
            continue
        out += [{"essay_id": essay_id, **c} for c in caps]
        print(f"{n}/{len(ids)}  essay {essay_id}: {len(caps)} captures, "
              f"{len({c['digest'] for c in caps})} distinct")
        time.sleep(PAUSE)
    out.sort(key=lambda r: (r["essay_id"], r["timestamp"]))
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["essay_id", "timestamp", "digest"])
        w.writeheader()
        w.writerows(out)
    print(len(out), "captures written to data/captures.csv")


if __name__ == "__main__":
    main()
