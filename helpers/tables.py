"""Turns chart rows into the two tables: checks them, matches songs, saves the files.

Used by both historical.py and weekly.py.
"""
import csv
import hashlib
import unicodedata
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

DATA = Path(__file__).resolve().parent.parent / "data"

# Fixed schemas, so every delivery matches the others and the history.
CHART_ENTRY_SCHEMA = pa.schema([
    ("chart_date", pa.date32()), ("rank", pa.int64()), ("title", pa.string()),
    ("artist", pa.string()), ("source", pa.string()), ("track_id", pa.string()),
])
TRACK_SCHEMA = pa.schema([
    ("track_id", pa.string()), ("title", pa.string()), ("artist", pa.string()),
    ("first_chart_date", pa.date32()), ("last_chart_date", pa.date32()),
    ("weeks_on_chart", pa.int64()), ("best_rank", pa.int64()),
    ("sources", pa.list_(pa.string())),
])


def save_raw(folder, files):
    folder.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        (folder / name).write_bytes(content)


def save_table(path, rows, schema):
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pylist(rows, schema=schema), path)


def save_csv(path, tracks):
    """A spreadsheet-friendly copy of a tracks table."""
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=TRACK_SCHEMA.names)
        writer.writeheader()
        writer.writerows({**t, "sources": ";".join(t["sources"])} for t in tracks)


# --- Checking a chart ---

def chart_entries(date, tracks, source):
    """tracks: dicts with rank, title, artist. Rejects anything incomplete."""
    if date.weekday() != 5:
        raise ValueError(f"{date}: chart date is not a Saturday")
    if sorted(t["rank"] for t in tracks) != list(range(1, 201)):
        raise ValueError(f"{date}: expected ranks 1-200, got {len(tracks)} entries")
    if not all(t["title"].strip() and t["artist"].strip() for t in tracks):
        raise ValueError(f"{date}: empty title or artist")
    return [
        {"chart_date": date, "rank": t["rank"], "title": t["title"],
         "artist": t["artist"], "source": source}
        for t in tracks
    ]


# --- Matching songs ---

def _normalize(text):
    return " ".join(unicodedata.normalize("NFKC", text).split()).casefold()


def track_id(title, artist):
    """Same title AND artist, ignoring case and extra spacing."""
    key = f"{_normalize(title)}\x1f{_normalize(artist)}"
    return hashlib.sha1(key.encode()).hexdigest()[:16]


def build_tables(entries):
    """Return (chart_entries, tracks). Original strings are kept."""
    rows = sorted(entries, key=lambda e: (e["chart_date"], e["rank"]))
    tracks = {}
    for row in rows:
        row["track_id"] = track_id(row["title"], row["artist"])
        track = tracks.setdefault(row["track_id"], {
            "track_id": row["track_id"], "first_chart_date": row["chart_date"],
            "weeks_on_chart": 0, "best_rank": row["rank"], "sources": set(),
        })
        # Rows are in date order, so the newest spelling wins.
        track.update(title=row["title"], artist=row["artist"], last_chart_date=row["chart_date"])
        track["weeks_on_chart"] += 1
        track["best_rank"] = min(track["best_rank"], row["rank"])
        track["sources"].add(row["source"])
    for track in tracks.values():
        track["sources"] = sorted(track["sources"])
    return rows, list(tracks.values())
