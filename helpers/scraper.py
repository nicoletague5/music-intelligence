"""Source of NEW Global 200 weeks: the scraper for billboard.com.

The scraper always says what it is. If Billboard refuses it, it stops.
"""
import datetime as dt
import time
import urllib.request

from bs4 import BeautifulSoup

from . import tables

SOURCE = "billboard.com"
URL = "https://www.billboard.com/charts/billboard-global-200/"
USER_AGENT = "music-intelligence-research/0.1 (personal project)"
DELAY_SECONDS = 5
# The last week of the historical load, repeated here as a cross-check.
FIRST_WEEK = dt.date(2026, 12, 26)


def fetch(date=None):
    """Return the page for one chart week, or the current one. HTTP errors are raised."""
    url = f"{URL}{date}/" if date else URL
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    time.sleep(DELAY_SECONDS)
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def chart_date(soup):
    label = soup.find(string=lambda text: text and text.strip().startswith("Week of "))
    if not label:
        raise ValueError("No chart date on the page; the layout may have changed")
    return dt.datetime.strptime(label.strip(), "Week of %B %d, %Y").date()


def parse(page, expected=None):
    soup = BeautifulSoup(page, "html.parser")
    date = chart_date(soup)
    if expected and date != expected:
        raise ValueError(f"Asked for {expected}, got {date}")
    tracks = []
    for row in soup.select("div.o-chart-results-list-row-container"):
        rank = row.select_one("span.c-label")
        title = row.select_one("h3#title-of-a-story")
        artist = title.find_next_sibling("span") if title else None
        if not (rank and artist):
            raise ValueError(f"{date}: unreadable row; the layout may have changed")
        # get_text() without stripping keeps the spaces between linked artist names.
        tracks.append({"rank": int(rank.get_text().strip()),
                       "title": " ".join(title.get_text().split()),
                       "artist": " ".join(artist.get_text().split())})
    return tables.chart_entries(date, tracks, SOURCE)


def missing_weeks(have, latest):
    """Published Saturdays from FIRST_WEEK to latest that we do not hold yet."""
    week = FIRST_WEEK
    while week <= latest:
        if week not in have:
            yield week
        week += dt.timedelta(days=7)
