"""Get new charts. This is the one you run each week.

    .venv/bin/python weekly.py

billboard.com -> data/weekly/ -> S3 weekly/. Safe to run any time.
Add --no-upload to keep everything on this computer.
"""
import gzip
import sys

from helpers import scraper, tables
from helpers.s3 import S3


def delivery(week):
    """The three files of one week, relative to data/ and to the bucket."""
    return {
        "raw": f"weekly/raw/{week}.html.gz",
        "tracks": f"weekly/tracks/{week}.parquet",
        "chart_entries": f"weekly/chart_entries/{week}.parquet",
    }


def update(s3):
    """Deliver each published week that is not stored yet. Earlier deliveries are not touched."""
    if s3:
        stored = s3.keys("weekly/")
    else:
        stored = {p.relative_to(tables.DATA).as_posix() for p in (tables.DATA / "weekly").rglob("*") if p.is_file()}

    current = scraper.fetch()
    latest = scraper.parse(current)[0]["chart_date"]
    complete = {week for week in scraper.missing_weeks(set(), latest)
                if set(delivery(week).values()) <= stored}

    new = list(scraper.missing_weeks(complete, latest))
    for week in new:
        keys = delivery(week)
        raw = tables.DATA / keys["raw"]
        # A half-finished delivery is completed from the page already stored.
        if s3 and keys["raw"] in stored:
            s3.download(keys["raw"], raw)
        if raw.exists():
            page = gzip.decompress(raw.read_bytes())
        else:
            page = current if week == latest else scraper.fetch(week)
        entries, track_rows = tables.build_tables(scraper.parse(page, expected=week))
        if not raw.exists():
            raw.parent.mkdir(parents=True, exist_ok=True)
            raw.write_bytes(gzip.compress(page))
        tables.save_table(tables.DATA / keys["tracks"], track_rows, tables.TRACK_SCHEMA)
        tables.save_table(tables.DATA / keys["chart_entries"], entries, tables.CHART_ENTRY_SCHEMA)
        if s3:
            for key in keys.values():
                s3.put_new(tables.DATA / key, key)
    print(f"Latest published chart: {latest}. Delivered: {', '.join(map(str, new)) or 'nothing new'}")


if __name__ == "__main__":
    unknown = set(sys.argv[1:]) - {"--no-upload"}
    if unknown:
        raise SystemExit(f"Unknown option: {' '.join(sorted(unknown))}. The only option is --no-upload.")
    update(None if "--no-upload" in sys.argv else S3())
