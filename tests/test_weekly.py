import tempfile
import unittest
from pathlib import Path
from unittest import mock

import weekly
from helpers import tables
from tests.test_scraper import page


class WeeklyTest(unittest.TestCase):
    def test_delivers_three_dated_files_once(self):
        with tempfile.TemporaryDirectory() as folder, \
                mock.patch.object(tables, "DATA", Path(folder)), \
                mock.patch.object(weekly.scraper, "fetch",
                                  return_value=page(200).encode()):
            weekly.update(None)
            names = sorted(p.relative_to(folder).as_posix() for p in Path(folder).rglob("*") if p.is_file())
            self.assertEqual(names, ["weekly/chart_entries/2026-12-26.parquet",
                                     "weekly/raw/2026-12-26.html.gz",
                                     "weekly/tracks/2026-12-26.parquet"])
            before = (Path(folder) / names[0]).stat().st_mtime_ns
            weekly.update(None)
            self.assertEqual((Path(folder) / names[0]).stat().st_mtime_ns, before)


if __name__ == "__main__":
    unittest.main()
