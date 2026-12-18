"""Step 3. Pull the essay out of each archived page.

The old site used three page designs between 2010 and 2025, but in all of them the essay is the run of plain
<p> paragraphs between the page heading (<h1>) and the "Provided by" credit. Paragraphs with a class
attribute are page furniture (menus, notices) and are skipped.

    python code/step3_extract_text.py   ->  data/versions.csv
"""
import csv
import re

from bs4 import BeautifulSoup

from common import DATA, PAGES


def extract(raw_bytes):
    soup = BeautifulSoup(raw_bytes, "html.parser")  # reads the page's declared encoding
    for tag in soup(["script", "style"]):
        tag.decompose()
    h1 = soup.find("h1", class_="oneline") or soup.find("h1")
    name = h1.get_text(" ", strip=True) if h1 else ""
    credit = soup.find(string=re.compile("Provided by"))
    awardee = ""
    if credit is not None and credit.parent is not None:
        link = credit.parent.find("a")
        awardee = link.get_text(" ", strip=True) if link else ""
    paras = []
    if h1 is not None:
        for el in h1.find_all_next(["p"]):
            if credit is not None and (el is credit.parent or credit in el.descendants):
                break
            if el.get("class"):
                continue
            words = el.get_text(" ", strip=True)
            if "Provided by" in words:
                break
            if words:
                paras.append(words)
    text = re.sub(r"\s+", " ", " ".join(paras)).strip()
    return {"name": name, "awardee": awardee, "text": text}


def main():
    rows = []
    for path in sorted(PAGES.glob("*.html")):
        essay_id, ts = path.stem.split("_")
        rows.append({"essay_id": int(essay_id), "timestamp": ts, **extract(path.read_bytes())})
    rows.sort(key=lambda r: (r["essay_id"], r["timestamp"]))
    with open(DATA / "versions.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["essay_id", "timestamp", "name", "awardee", "text"])
        w.writeheader()
        w.writerows(rows)
    empty = sum(1 for r in rows if not r["text"])
    print(len(rows), "versions written to data/versions.csv,", empty, "with no text found")


if __name__ == "__main__":
    main()
