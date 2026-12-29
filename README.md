# Music Intelligence

An independent music data platform designed to discover, understand, and connect songs through multi-source data, analytics, and AI.

## Overview

The goal is to build a large, continuously expanding music dataset by combining information from freely and legitimately accessible music sources.

This dataset will serve as the foundation for music intelligence, feature engineering, multidimensional song similarity, and ultimately personalized music discovery.

Rather than relying on existing recommendation algorithms, the project aims to explore what makes songs musically and emotionally similar and why certain songs resonate with individual listeners.

## Start here

To get new charts, run this from the project folder:

```
.venv/bin/python weekly.py
```

That is the only command you need week to week. It is safe to run any time; if there is nothing new, it says so.

## What is in this folder

```
weekly.py          RUN THIS: gets new charts and uploads them
historical.py      past charts; already done
helpers/           the parts those two use
  scraper.py         reads billboard.com
  github_history.py  downloads the past charts
  tables.py          checks charts and builds the tables
  s3.py              uploads (bucket name is at the top)
data/              your copy of the data
tests/             checks that the code still works
```

## How it works

The dataset is the **Billboard Global 200**: the top 200 songs worldwide, each week.

```mermaid
flowchart LR
    G[GitHub archive<br/>past charts] -->|historical.py, once| H[historical/]
    B[billboard.com<br/>newest chart] -->|weekly.py| W[weekly/]
    H --> S[(S3: music-intelligence-nicole)]
    W --> S
```

The historical and weekly datasets are **kept separate**. Combining them, matching tracks across deliveries and feature engineering happen later, downstream.

### How the historical dataset was built (once)

1. Downloaded every chart from [adjorno/billibdata](https://github.com/adjorno/billibdata), pinned to one commit: 328 weeks, 2020-09-19 to 2026-12-26.
2. Checked each chart: dated a Saturday, ranks 1-200, no blank title or artist.
3. Matched repeat appearances of a song into one track: 65,600 chart entries, 4,791 unique tracks.
4. Uploaded the two tables to `historical/`.

### What happens now (every week)

1. The scraper asks billboard.com which chart week is newest.
2. For each week from 2026-12-26 that S3 does not have yet, it downloads the page and reads rank, title and artist.
3. It runs the same checks and builds the same tables, for that week only.
4. It uploads three files named by chart date. Files already in S3 are never overwritten.

It runs only when you start it; no schedule is set up yet.

### How the scraper works

The code is in [scraper.py](helpers/scraper.py). Billboard has no free official API, so it reads the public chart page.

1. **Download.** It requests `https://www.billboard.com/charts/billboard-global-200/` for the newest chart, or the same address followed by a date (`.../2027-01-02/`) for a specific week. It identifies itself as `music-intelligence-research` and waits 5 seconds before each request.
2. **Find the week.** It reads the "Week of ..." label and stops if it is not the week it asked for.
3. **Read the rows.** Using BeautifulSoup, it takes each row's rank, song title and artist credit. Featured and joint artists stay together in one `artist` string, as Billboard writes them.
4. **Check.** The chart must be dated a Saturday, have ranks 1-200 and have no blank title or artist. Otherwise nothing is saved for that week.

An unpublished week returns a page with no chart, so the scraper only requests weeks up to the newest one.

**If it fails:**

- *"No chart date on the page"*, *"unreadable row"* or *"expected ranks 1-200"*: Billboard probably changed its page layout, and the parsing needs updating.
- *An HTTP error such as 402, 403 or 429*: Billboard refused the request. The scraper stops, and it should not be disguised to get around this.

### What is in S3

```
historical/
  tracks.parquet
  chart_entries.parquet
weekly/
  raw/<chart date>.html.gz          the page as downloaded
  tracks/<chart date>.parquet
  chart_entries/<chart date>.parquet
```

The local [data/](data/) folder has the same layout, plus the historical source files and a `tracks.csv`. It is not stored in git.

| Table | One row per | Columns |
| --- | --- | --- |
| `tracks` | unique song | `track_id`, `title`, `artist`, `first_chart_date`, `last_chart_date`, `weeks_on_chart`, `best_rank`, `sources` |
| `chart_entries` | song per week | `chart_date`, `rank`, `title`, `artist`, `source`, `track_id` |

`track_id` comes from title plus artist, ignoring case and extra spaces, so the same song gets the same ID in both datasets.

When combining them later:

- A weekly `tracks` file describes only its week, so `weeks_on_chart` is 1. Count totals from `chart_entries`.
- The week of 2026-12-26 is in both datasets. Count it once.

## Other commands

Needs Python 3.9 or later and the AWS CLI.

```
python3 -m venv .venv                              # first-time setup
.venv/bin/pip install -r requirements.txt          # first-time setup
.venv/bin/python weekly.py --no-upload             # try it without S3
.venv/bin/python historical.py                     # rebuild past charts
.venv/bin/python -m unittest discover -s tests -t .
```

The AWS user needs `s3:ListBucket`, `s3:GetObject` and `s3:PutObject` on the bucket.

## Data use

Both datasets originate from Billboard. Neither source grants rights to that data, and Billboard's terms have not been reviewed for this project. Keep the data private and do not redistribute it. The scraper identifies itself honestly, pauses between requests and stops if Billboard refuses it.

## Potential Data Sources

| Source | Potential contribution |
| --- | --- |
| Billboard | Historical and current charts |
| Spotify New Music Friday | New releases |
| MusicBrainz | Track identities and historical catalogs |
| Last.fm | Track discovery and community data |
| ListenBrainz | Release and listening data |
| Bandcamp | Independent music releases |
| Discogs | Historical releases |
| Music publications | New music coverage and discovery |

Sources are candidates subject to availability, licensing, and permitted usage.

## Technology Stack

- Python — ingestion and processing
- Parquet — dataset storage
- Amazon S3 — persistent storage
- SQL / DuckDB — local exploration and transformations (proposed)
- GitHub — version control

## Roadmap

- [x] Identify a Billboard Global 200 data source (no free official API was found)
- [x] Implement historical backfill
- [ ] Combine historical and weekly data into a master track dataset
- [x] Establish S3 storage
- [x] Implement weekly incremental ingestion
- [ ] Schedule it to run automatically
- [ ] Expand to additional music sources
- [ ] Develop track enrichment pipelines for lyrics, musical characteristics, credits, and contextual data
- [ ] Experiment with custom metrics, embeddings, and similarity formulas
- [ ] Build a personal taste model using Spotify recent/top tracks where permitted and direct listener feedback
- [ ] Develop a personalized music discovery application

## Principles

- Build the data foundation first.
- Keep pipelines modular, reusable, and extensible.
- Prioritize free, authorized data sources.
- Preserve source provenance and data quality.
- Let the available data guide feature engineering and experimentation.
- Respect source licensing, API limits, privacy, and storage restrictions.

## Status

The Billboard Global 200 historical load and weekly update work, with data in Amazon S3. Nothing is scheduled yet, and no other sources are integrated.
