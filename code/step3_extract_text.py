"""Step 3. Pull the essay out of each archived page.

The old site used three page designs between 2010 and 2025. In all of
them the essay is the run of plain <p> paragraphs between the page
heading (<h1>) and the "Provided by" credit. Paragraphs with a class
attribute are page furniture (menus, notices) and are skipped.

    python code/step3_extract_text.py   ->  data/versions.csv
"""
import csv
import re

from bs4 import BeautifulSoup

from common import DATA, PAGES

CREDIT = re.compile("Provided by")


def extract_essay(raw_bytes):
    """Return the essay's name, awardee and text from one page."""
    soup = BeautifulSoup(raw_bytes, "html.parser")  # reads the charset
    for tag in soup(["script", "style"]):
        tag.decompose()
    heading = soup.find("h1", class_="oneline") or soup.find("h1")
    name = heading.get_text(" ", strip=True) if heading else ""
    credit = soup.find(string=CREDIT)
    awardee = ""
    if credit is not None and credit.parent is not None:
        link = credit.parent.find("a")
        awardee = link.get_text(" ", strip=True) if link else ""
    paragraphs = []
    if heading is not None:
        for para in heading.find_all_next("p"):
            if credit is not None and credit in para.descendants:
                break
            if para.get("class"):
                continue
            words = para.get_text(" ", strip=True)
            if "Provided by" in words:
                break
            if words:
                paragraphs.append(words)
    text = re.sub(r"\s+", " ", " ".join(paragraphs)).strip()
    return {"name": name, "awardee": awardee, "text": text}


def main():
    rows = []
    for path in sorted(PAGES.glob("*.html")):
        essay_id, stamp = path.stem.split("_")
        essay = extract_essay(path.read_bytes())
        rows.append({"essay_id": int(essay_id), "timestamp": stamp,
                     **essay})
    rows.sort(key=lambda row: (row["essay_id"], row["timestamp"]))
    fields = ["essay_id", "timestamp", "name", "awardee", "text"]
    with open(DATA / "versions.csv", "w", newline="",
              encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    empty = sum(1 for row in rows if not row["text"])
    print(len(rows), "versions written to data/versions.csv,",
          empty, "with no text found")


if __name__ == "__main__":
    main()
