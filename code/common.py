"""Shared settings for the lesson scripts.

Paths, a polite HTTP client and text normalisation.
"""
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
HEADERS = {"User-Agent": "wayback-versions-lesson "
           "(draft Programming Historian lesson; one request at a time)"}
PAUSE = 2  # seconds between requests: the Wayback Machine is shared


def build_page_url(essay_id):
    """Return the address of an essay on the old Chronicling America site.

    The old site served each essay at this address from 2007 to
    August 2025.
    """
    return f"chroniclingamerica.loc.gov/essays/{essay_id}/"


def fetch(url, params=None, timeout=120):
    """GET a URL with a few retries. Return None if every try fails.

    After HTTP 429 (too many requests) the script waits longer.
    """
    for attempt in range(4):
        try:
            response = requests.get(url, params=params, headers=HEADERS,
                                    timeout=timeout)
            if response.status_code == 200:
                return response
            if response.status_code == 429:
                time.sleep(60 * (attempt + 1))
                continue
        except requests.RequestException:
            pass
        time.sleep(10 * (attempt + 1))
    return None


# The stock note some essays gained, about microfilm in the collection.
MICROFILM_NOTE = re.compile(
    r"(Note:\s*)?(A portion of the|The) issues digitized for this "
    r"newspaper were microfilmed.*?Chronicling America collection\.?",
    re.S | re.I)


def repair_encoding(text):
    """Undo encoding damage that differs between captures of a text.

    Examples: 'Cityâ€™s' for "City's", and stray semicolons left by
    HTML entities ('&c.;' for '&c.', 'A&M;' for 'A&M').
    """
    text = ftfy.fix_text(text or "").replace(" ", " ")
    text = unicodedata.normalize("NFC", text)
    text = re.sub(r"&([A-Za-z]{1,4}\.?);", r"&\1", text)
    return re.sub(r"\s+([.,;:!?])", r"\1", text)


def normalise_text(text, drop_note=True):
    """Return text ready for comparison.

    Encoding is repaired, quotes and dashes are made plain and spacing
    is collapsed. By default the stock microfilm note is removed.
    """
    text = repair_encoding(text)
    if drop_note:
        text = MICROFILM_NOTE.sub(" ", text)
    for curly, plain in (("’", "'"), ("‘", "'"),
                         ("“", '"'), ("”", '"')):
        text = text.replace(curly, plain)
    text = re.sub("[–—]", "-", text)
    return re.sub(r"\s+", " ", text).strip()
