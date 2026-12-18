"""Step 4. Compare each version with the one before it, say what kind of change it is, and date it.

Every new digest means the archive received different bytes. Most such changes are not edits to the essay.
Each change is sorted into one kind, in this order:

  page only            the essay's text and name are identical, only the page around them changed
  microfilm note only  the text differs only by the stock note about microfilm
  encoding only        the same words, with characters encoded differently (e.g. ``Cityâ€™s`` vs ``City's``,
                       or a quotation mark lost as the replacement character ``\ufffd``)
  name only            the text is the same, the essay's name (heading) changed
  text edit            the words changed

A text edit happened after the last capture that still shows the old text and before the first capture that
shows the new one. That window is all the archive can tell us about when the edit was made.

    python code/step4_compare_versions.py   ->  data/changes.csv
"""
import csv
import datetime as dt
import difflib
import re
from collections import defaultdict

from common import DATA, SAMPLE, normalise


def similarity(a, b):
    """Share of words the two texts have in common, in order: 1.0 = identical, 0.0 = nothing shared."""
    return difflib.SequenceMatcher(None, a.split(), b.split(), autojunk=False).ratio()


def same_text(a, b):
    """True if two normalised texts are the same text. A page decoded with the wrong character set can show
    U+FFFD (the replacement character) where a quotation mark or accent was, and that loss cannot be undone.
    Where one text has U+FFFD, the texts are compared without punctuation, spacing or those characters."""
    if a == b:
        return True
    if "\ufffd" not in a + b:
        return False
    squash = lambda t: re.sub(r"[\W_]+", "", t.replace("\ufffd", ""))
    return squash(a) == squash(b)


def kind_of_change(old, new):
    plain_old, plain_new = normalise(old["text"], drop_note=False), normalise(new["text"], drop_note=False)
    same_name = old["name"].strip() == new["name"].strip()
    if old["text"] == new["text"]:
        return "page only" if same_name else "name only"
    if not same_text(normalise(old["text"]), normalise(new["text"])):
        return "text edit"
    if not same_name:
        return "name only"
    if not same_text(plain_old, plain_new):
        return "microfilm note only"
    return "encoding only"


def day(ts):
    return dt.date(int(ts[:4]), int(ts[4:6]), int(ts[6:8]))


def main():
    captures = defaultdict(list)
    for row in csv.DictReader(open(DATA / "captures.csv", encoding="utf-8")):
        captures[int(row["essay_id"])].append(row["timestamp"])
    versions = defaultdict(list)
    for row in csv.DictReader(open(DATA / "versions.csv", encoding="utf-8")):
        versions[int(row["essay_id"])].append(row)
    expected = {int(r["essay_id"]): r["change_in_published_dataset"]
                for r in csv.DictReader(open(SAMPLE, encoding="utf-8"))}

    changes = []
    for essay_id, vs in sorted(versions.items()):
        vs.sort(key=lambda v: v["timestamp"])
        stamps = sorted(captures[essay_id])
        for old, new in zip(vs, vs[1:]):
            kind = kind_of_change(old, new)
            # the last capture before the new content appeared still showed the old content
            before = max(t for t in stamps if t < new["timestamp"])
            row = {"essay_id": essay_id, "from": old["timestamp"], "to": new["timestamp"], "kind": kind,
                   "word_similarity": round(similarity(normalise(old["text"]), normalise(new["text"])), 3),
                   "changed_after": "", "changed_before": "", "window_days": ""}
            if kind == "text edit":
                row.update(changed_after=before[:8], changed_before=new["timestamp"][:8],
                           window_days=(day(new["timestamp"]) - day(before)).days)
            changes.append(row)

    with open(DATA / "changes.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(changes[0]))
        w.writeheader()
        w.writerows(changes)

    counts = defaultdict(int)
    for c in changes:
        counts[c["kind"]] += 1
    print(len(changes), "changes between versions:")
    for k, n in sorted(counts.items(), key=lambda x: -x[1]):
        print(f"  {k:20} {n}")
    windows = sorted(c["window_days"] for c in changes if c["kind"] == "text edit")
    if windows:
        print(f"text edits dated to windows of {windows[0]} to {windows[-1]} days "
              f"(median {windows[len(windows) // 2]})")
    # check against the published dataset: does each essay show the kind of change it was chosen for?
    found = defaultdict(set)
    for c in changes:
        found[c["essay_id"]].add(c["kind"])
    missing = [i for i, k in expected.items() if k not in found[i]]
    print("essays whose expected change was not found:", missing or "none")


if __name__ == "__main__":
    main()
