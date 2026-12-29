"""Source of HISTORICAL Global 200 charts: github.com/adjorno/billibdata."""
import datetime as dt
import io
import json
import tarfile
import urllib.request

from . import tables

SOURCE = "github:adjorno/billibdata"
# Pinned so a re-run loads exactly the same files.
COMMIT = "83bc7560efb980c4290c882579b50f147af564d3"
FOLDER = "data/billboard-global-200/"


def download():
    """Return {file name: original bytes}. Nothing from the archive is written or run."""
    url = f"https://codeload.github.com/adjorno/billibdata/tar.gz/{COMMIT}"
    with urllib.request.urlopen(url, timeout=300) as response:
        archive = io.BytesIO(response.read())
    files = {}
    with tarfile.open(fileobj=archive, mode="r:gz") as tar:
        for member in tar:
            path = member.name.split("/", 1)[-1]
            name = path[len(FOLDER):]
            if member.isfile() and path.startswith(FOLDER) and name.endswith(".json") and "/" not in name:
                files[name] = tar.extractfile(member).read()
    return files


def parse(raw):
    """Turn one chart file into entries, rejecting anything incomplete."""
    chart = json.loads(raw)
    date = dt.date.fromisoformat(chart["chart_date"])
    return tables.chart_entries(date, chart["tracks"], SOURCE)
