"""Generate the public metadata catalog from the local TMDB export."""
from pathlib import Path
import csv
import json

base = Path(__file__).resolve().parent
with (base / "dataset/movies (2).csv").open(encoding="utf8") as source:
    rows = sorted(csv.DictReader(source), key=lambda row: -int(row["vote_count"] or 0))
items = {}
for row in rows:
    if row["title"] and row["genres"] and row["id"].isdigit():
        title = row["title"] + " (" + (row["release_date"][:4] or "?") + ")"
        items.setdefault(title, [title, int(row["id"]), row["genres"], row["director"], row["keywords"]])
payload = json.dumps(sorted(items.values()), ensure_ascii=False, separators=(",", ":"))
(base / "demo/data.js").write_text("const data = " + payload + ";\n", encoding="utf8")
