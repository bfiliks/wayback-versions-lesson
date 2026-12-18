"""Shared settings for the lesson scripts: paths, a polite HTTP client and text normalisation."""
import re
import time
import unicodedata
from pathlib import Path

import ftfy
import requests

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "sample" / "sample_ids.csv"
DATA = ROOT / "data"
PAGES = DATA / "pages"  # one cached HTML file per distinct version
DATA.mkdir(exist_ok=True)
PAGES.mkdir(exist_ok=True)

CDX = "https://web.archive.org/cdx/search/cdx"
HEADERS = {"User-Agent": "wayback-versions-lesson (draft Programming Historian lesson; one request at a time)"}
PAUSE = 2  # seconds between requests: the Wayback Machine is a shared public service


def page_url(essay_id):
    """The address at which the old Chronicling America site served an essay (2007 to August 2025)."""
    return f"chroniclingamerica.loc.gov/essays/{essay_id}/"


def get(url, params=None, timeout=120):
    """GET with a few retries. Waits longer after HTTP 429 (too many requests). Returns None on failure."""
    for attempt in range(4):
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=timeout)
            if r.status_code == 200:
                return r
            if r.status_code == 429:
                time.sleep(60 * (attempt + 1))
                continue
        except requests.RequestException:
            pass
        time.sleep(10 * (attempt + 1))
    return None


# The stock note some essays gained, about microfilm in the Chronicling America collection.
MICROFILM_NOTE = re.compile(
    r"(Note:\s*)?(A portion of the|The) issues digitized for this newspaper were microfilmed.*?"
    r"Chronicling America collection\.?", re.S | re.I)


def repair_encoding(text):
    """Undo encoding damage that differs between captures of the same text: ``Cityâ€™s`` for ``City's``, and
    stray semicolons left by HTML entities (``&c.;`` for ``&c.``, ``A&M;`` for ``A&M``)."""
    text = ftfy.fix_text(text or "").replace(" ", " ")
    text = unicodedata.normalize("NFC", text)
    text = re.sub(r"&([A-Za-z]{1,4}\.?);", r"&\1", text)
    return re.sub(r"\s+([.,;:!?])", r"\1", text)


def normalise(text, drop_note=True):
    """Text for comparison: encoding repaired, quotes and dashes made plain, spacing collapsed."""
    text = repair_encoding(text)
    if drop_note:
        text = MICROFILM_NOTE.sub(" ", text)
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    text = re.sub("[–—]", "-", text)
    return re.sub(r"\s+", " ", text).strip()
