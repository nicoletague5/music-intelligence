import datetime as dt
import unittest

from helpers import scraper as web


def page(rows, date="December 26, 2026"):
    row = ('<div class="o-chart-results-list-row-container"><span class="c-label">\n {0}\n </span>'
           '<h3 id="title-of-a-story">\n Song {0} </h3><span>\n A, <a>B</a> &amp; C </span></div>')
    return f"<p>Week of {date}</p>" + "".join(row.format(i) for i in range(1, rows + 1))


class WebTest(unittest.TestCase):
    def test_parses_a_full_chart_and_keeps_artist_spacing(self):
        entries = web.parse(page(200))
        self.assertEqual(entries[0]["artist"], "A, B & C")
        self.assertEqual((entries[-1]["rank"], entries[-1]["chart_date"]), (200, dt.date(2026, 12, 26)))

    def test_rejects_short_chart_wrong_week_and_empty_page(self):
        for bad, expected in ((page(199), None), (page(200), dt.date(2027, 1, 2)), ("<html></html>", None)):
            with self.assertRaises(ValueError):
                web.parse(bad, expected)

    def test_only_published_missing_weeks_are_requested(self):
        first = web.FIRST_WEEK
        later = first + dt.timedelta(days=14)
        self.assertEqual(list(web.missing_weeks({first}, later)), [first + dt.timedelta(days=7), later])


if __name__ == "__main__":
    unittest.main()
