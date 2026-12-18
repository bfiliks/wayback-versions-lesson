"""Step 4. Compare each version with the one before it and date edits.

Every new digest means the archive received different bytes. Most such
changes are not edits to the essay. Each change is sorted into one
kind, in this order:

  page only            text and name identical, only the page changed
  microfilm note only  the text differs only by the stock microfilm note
  encoding only        the same words, characters encoded differently,
                       e.g. 'Cityâ€™s' for "City's", or a quotation mark
                       lost as the replacement character U+FFFD
  name only            same text, the essay's name (heading) changed
  text edit            the words changed

A text edit happened after the last capture that still shows the old
text and before the first capture that shows the new one. That window
is all the archive can tell us about when the edit was made.

    python code/step4_compare_versions.py   ->  data/changes.csv
"""
import csv
import datetime as dt
import difflib
import re
from collections import defaultdict

from common import DATA, SAMPLE, normalise_text

# Compare by "words" (the default) or by "characters". Use characters
# for languages written without spaces between words, such as Chinese
# or Japanese, where splitting on spaces does not find words.
COMPARE_BY = "words"


def measure_similarity(a, b, unit=COMPARE_BY):
    """Return the share of two texts that matches, in order.

    The texts are compared as sequences of words or of characters.
    1.0 means identical, 0.0 means nothing shared.
    """
    if unit == "words":
        a, b = a.split(), b.split()
    matcher = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return matcher.ratio()


def is_same_text(a, b):
    """Return True if two normalised texts are the same text.

    A page decoded with the wrong character set can show U+FFFD (the
    replacement character) where a quotation mark or accent was, and
    that loss cannot be undone. Where one text has U+FFFD, the texts
    are compared without punctuation, spacing or those characters.
    """
    if a == b:
        return True
    if "�" not in a + b:
        return False

    def squash(text):
        return re.sub(r"[\W_]+", "", text.replace("�", ""))

    return squash(a) == squash(b)


def classify_change(old, new):
    """Return the kind of change between two versions of a page."""
    same_name = old["name"].strip() == new["name"].strip()
    if old["text"] == new["text"]:
        return "page only" if same_name else "name only"
    if not is_same_text(normalise_text(old["text"]),
                        normalise_text(new["text"])):
        return "text edit"
    if not same_name:
        return "name only"
    if not is_same_text(normalise_text(old["text"], drop_note=False),
                        normalise_text(new["text"], drop_note=False)):
        return "microfilm note only"
    return "encoding only"


def convert_to_date(stamp):
    """Turn a Wayback timestamp (YYYYMMDDhhmmss) into a date."""
    return dt.date(int(stamp[:4]), int(stamp[4:6]), int(stamp[6:8]))


def read_rows(path):
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def main():
    stamps_by_id = defaultdict(list)
    for row in read_rows(DATA / "captures.csv"):
        stamps_by_id[int(row["essay_id"])].append(row["timestamp"])
    versions_by_id = defaultdict(list)
    for row in read_rows(DATA / "versions.csv"):
        versions_by_id[int(row["essay_id"])].append(row)
    expected = {int(row["essay_id"]): row["change_in_published_dataset"]
                for row in read_rows(SAMPLE)}

    changes = []
    for essay_id, versions in sorted(versions_by_id.items()):
        versions.sort(key=lambda v: v["timestamp"])
        stamps = sorted(stamps_by_id[essay_id])
        for old, new in zip(versions, versions[1:]):
            kind = classify_change(old, new)
            score = measure_similarity(normalise_text(old["text"]),
                                       normalise_text(new["text"]))
            row = {"essay_id": essay_id, "from": old["timestamp"],
                   "to": new["timestamp"], "kind": kind,
                   "word_similarity": round(score, 3),
                   "changed_after": "", "changed_before": "",
                   "window_days": ""}
            if kind == "text edit":
                # the last capture before the new content appeared
                # still showed the old content
                before = max(s for s in stamps if s < new["timestamp"])
                days = (convert_to_date(new["timestamp"])
                        - convert_to_date(before)).days
                row.update(changed_after=before[:8],
                           changed_before=new["timestamp"][:8],
                           window_days=days)
            changes.append(row)

    with open(DATA / "changes.csv", "w", newline="",
              encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(changes[0]))
        writer.writeheader()
        writer.writerows(changes)

    counts = defaultdict(int)
    for change in changes:
        counts[change["kind"]] += 1
    print(len(changes), "changes between versions:")
    for kind, number in sorted(counts.items(), key=lambda x: -x[1]):
        print(f"  {kind:20} {number}")
    windows = sorted(c["window_days"] for c in changes
                     if c["kind"] == "text edit")
    if windows:
        median = windows[len(windows) // 2]
        print(f"text edits dated to windows of {windows[0]} to "
              f"{windows[-1]} days (median {median})")
    # check against the published dataset
    found = defaultdict(set)
    for change in changes:
        found[change["essay_id"]].add(change["kind"])
    missing = [i for i, kind in expected.items() if kind not in found[i]]
    print("essays whose expected change was not found:",
          missing or "none")


if __name__ == "__main__":
    main()
