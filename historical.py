"""Past charts. Already done once; you only need this to rebuild them.

    .venv/bin/python historical.py

GitHub -> data/historical/ -> S3 historical/. Files already in S3 are kept.
"""
from helpers import github_history, tables
from helpers.s3 import S3

FOLDER = tables.DATA / "historical"


def main():
    # 1. Download the past charts.
    charts = github_history.download()
    if not charts:
        raise SystemExit("No chart files found in the archive")
    raw = FOLDER / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    for name, content in charts.items():
        (raw / name).write_bytes(content)

    # 2. Turn them into the two tables.
    entries = [entry for name in sorted(charts) for entry in github_history.parse(charts[name])]
    chart_entries, tracks = tables.build_tables(entries)
    tables.save_table(FOLDER / "chart_entries.parquet", chart_entries, tables.CHART_ENTRY_SCHEMA)
    tables.save_table(FOLDER / "tracks.parquet", tracks, tables.TRACK_SCHEMA)
    tables.save_csv(FOLDER / "tracks.csv", tracks)
    print(f"{len(charts)} charts: {len(chart_entries)} entries, {len(tracks)} unique tracks")

    # 3. Upload to S3.
    s3 = S3()
    for name in ("tracks.parquet", "chart_entries.parquet"):
        s3.put_new(FOLDER / name, f"historical/{name}")


if __name__ == "__main__":
    main()
