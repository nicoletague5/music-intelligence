import datetime as dt
import unittest

from helpers.tables import build_tables, track_id


def entry(day, rank, title, artist):
    return {"chart_date": dt.date(2026, 1, day), "rank": rank, "title": title,
            "artist": artist, "source": "test"}


class DedupeTest(unittest.TestCase):
    def test_case_and_spacing_are_ignored(self):
        self.assertEqual(track_id("Jingle Bells", "Frank  Sinatra"), track_id("jingle bells ", "frank sinatra"))

    def test_same_title_by_another_artist_is_separate(self):
        self.assertNotEqual(track_id("Santa Baby", "Laufey"), track_id("Santa Baby", "Eartha Kitt"))

    def test_weeks_and_best_rank_are_combined(self):
        entries, tracks = build_tables([entry(10, 3, "Seven", "Jung Kook"), entry(3, 9, "SEVEN", "Jung Kook")])
        self.assertEqual(len(entries), 2)
        self.assertEqual((tracks[0]["weeks_on_chart"], tracks[0]["best_rank"], tracks[0]["title"]), (2, 3, "Seven"))


if __name__ == "__main__":
    unittest.main()
