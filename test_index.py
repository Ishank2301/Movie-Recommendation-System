import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from fastapi.testclient import TestClient
from src.recommender import recommend, catalog, tokens


class Index(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        with patch.dict(os.environ, APP_DB=str(Path(tmp.name)/"movies.db")):
            import service
        self.api = service
        self.api.DB = Path(tmp.name)/"movies.db"
        self.api.populate()
        self.client = TestClient(self.api.app)

    def test_validation(self):
        first = catalog()[0]
        for bad in ([], [first, first], [["", 1, "", "", ""]], [["test", -1, "", "", ""]]):
            with self.assertRaises(ValueError):
                self.api.validate(bad)
        self.assertFalse(tokens(["No director", 5, "genre", None, ""], "director"))
        self.assertEqual(self.client.get("/api/films/-1/matches").status_code, 404)
        with patch.object(self.api, "catalog", return_value=[["Solo", 8, "", "", ""]]):
            self.api.populate()
            for mode in ("all", "director", "genres"):
                self.assertEqual(self.client.get("/api/films/8/matches?mode="+mode).json(), [])

    def test_paging_and_ids(self):
        def page(n):
            return self.client.get("/api/films?page="+str(n)).json()
        first, second = page(0), page(1)
        self.assertEqual(len(first), 100)
        self.assertEqual(len({x["id"] for x in first+second}), 200)
        rows = [["! Intro", 910000000, "", "", ""]] + catalog()[::-1]
        with patch.object(self.api, "catalog", return_value=rows):
            self.api.populate()
        self.assertEqual(page(0)[1:],first[:-1])

    def test_collisions(self):
        from build_catalog import build
        row = dict(id="31", vote_count="NaN", title="Remake", genres="Drama",
                   release_date="", director="", keywords="")
        items, report = build([row,dict(row,id="32")])
        self.assertEqual(len(items), 2)
        self.assertEqual(report["title_collisions"], [31,32])
        self.assertEqual(report["missing_year"], report["invalid_votes"])

    def test_optional_poster(self):
        import requests
        from src.tmdb import fetch_poster
        with patch.dict(os.environ, clear=True):
            self.assertIsNone(fetch_poster(42))
        with patch.dict(os.environ, TMDB_API_KEY="fixture"), patch("requests.get",side_effect=requests.Timeout):
            self.assertIsNone(fetch_poster(42))
