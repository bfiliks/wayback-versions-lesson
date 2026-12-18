# Detecting and dating changes to archived web pages

Sample code and data for a proposed [Programming Historian](https://programminghistorian.org/) lesson, *Detecting and Dating Changes to Archived Web Pages with the Wayback Machine and Python*. The lesson is at the proposal stage. Nothing here has been reviewed yet.

It builds on a forthcoming Programming Historian lesson by Richard Lewei Huang and Yufeng Zhao, *Scraping Media Resources on Archived Web Pages on the Wayback Machine*, which covers the CDX API and downloading in detail. This lesson focuses on how one page changes from capture to capture.

The lesson shows how to:

1. list every capture of a set of web pages with the Wayback Machine's [CDX API](https://github.com/internetarchive/wayback/tree/master/wayback-cdx-server);
2. download one copy of each distinct version;
3. extract the text of interest from pages whose design changed over the years;
4. compare versions with Python's `difflib`, separate edits to the text from changes to the page around it, and date each edit to the window between two captures.

## The case study

The examples are the title essays of [Chronicling America](https://chroniclingamerica.loc.gov/), the Library of Congress's collection of digitized historic newspapers. Most newspapers in the collection carry a short essay on the paper's history. Until August 2025 each essay had its own page on the old site, `chroniclingamerica.loc.gov/essays/<id>/`, and the Wayback Machine captured these pages many times between 2010 and 2025. The essays carry no date or version, so the archive is the only public record of how they changed.

`sample/sample_ids.csv` lists 30 essay pages. They were chosen from the published dataset so that each kind of change appears at least three times:

| Kind of change | What it means | Essays in the sample |
|---|---|---|
| page only | Text and name identical, only the page around them changed | 8 |
| text edit | The words of the essay changed | 8 |
| encoding only | Same words, characters encoded differently | 6 |
| name only | Same text, the essay's heading changed | 5 |
| microfilm note only | The text gained or lost a stock note about microfilm | 3 |

## Running the code

Python 3.10 or later.

```bash
pip install -r requirements.txt
python code/step1_list_captures.py     # -> data/captures.csv
python code/step2_fetch_versions.py    # -> data/pages/*.html (cached)
python code/step3_extract_text.py      # -> data/versions.csv
python code/step4_compare_versions.py  # -> data/changes.csv
```

Steps 1 and 2 query the Wayback Machine one request at a time, with a two-second pause between requests. Step 2 caches every page it downloads, so it can be stopped and run again. Steps 3 and 4 work offline.

`data/` holds the output of a run in December 2026: the CSV files (`captures.csv`, `versions.csv`, `changes.csv`) and the 66 archived pages that step 2 downloaded (`data/pages/`, about 1 MB). With these, steps 3 and 4 can be followed without the network. Run steps 1 and 2 again to fetch the pages yourself.

## The full dataset and the research behind it

The lesson uses a small sample. The full dataset (4,847 captures of 1,930 essay pages, 3,057 dated versions of 1,913 essays) and its build code are on Zenodo:

- Oke, F. (2026). Archived Title Essays from Chronicling America, 2010–2025: A Dataset of Essay Versions Recovered from the Wayback Machine. *Journal of Open Humanities Data*, 12: 154. https://doi.org/10.5334/johd.691
- Dataset and code: https://doi.org/10.5281/zenodo.24097556

The method's precision (how many recorded changes are real edits, and how closely an edit can be dated) is examined in a methods paper presented at the Computational Archival Science workshop, IEEE Big Data 2026.

## Licences

- Code: MIT License (see `LICENSE`).
- Essay texts: public domain, as published in Chronicling America.
- Derived data in `data/` and `sample/`: CC BY 4.0.

## Author

Felix Oke, School of Information Sciences, University of Illinois Urbana-Champaign. ORCID [0000-0002-8577-224X](https://orcid.org/0000-0002-8577-224X).
