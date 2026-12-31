"""Build stable TMDB records and a deterministic source-quality report."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import json
import re

base = Path(__file__).resolve().parent


def build(rows):
    grouped = defaultdict(list)
    report = dict(rejected=[], missing_year=[], invalid_votes=[], title_collisions=[], duplicate_ids=[])
    for row in rows:
        key = row["id"].strip()
        title = row["title"].strip()
        if not key.isdecimal() or not 0 < int(key) <= 2**53 - 1 or not title or not row["genres"].strip():
            report["rejected"].append(dict(id=key, title=title, reason="Missing title, genres or valid numeric ID"))
            continue
        film = int(key)
        year = row["release_date"][:4]
        if not re.fullmatch("[0-9]{4}", year):
            report["missing_year"].append(film)
            year = "?"
        votes = row.get("vote_count", "").strip()
        if not votes.isdecimal():
            report["invalid_votes"].append(film)
            votes = "0"
        grouped[film].append((-int(votes), f"{title} ({year})", row["genres"], row["director"], row["keywords"]))
    items = []
    for film, candidates in sorted(grouped.items()):
        # Prefer the most-voted row, breaking equal counts lexicographically.
        _, title, genres, director, keywords = min(candidates)
        if len(candidates) > 1:
            report["duplicate_ids"].append(dict(id=film, kept=title, removed=len(candidates)-1))
        items.append([title, film, genres, director, keywords])
    titles = Counter(item[0].casefold() for item in items)
    for item in items:
        if titles[item[0].casefold()] > 1:
            report["title_collisions"].append(item[1])
            item[0] += f" [TMDB {item[1]}]"
    for key in report:
        report[key].sort(key=lambda row: json.dumps(row, sort_keys=True))
    report["published"] = len(items)
    return sorted(items), report


def main():
    with (base / "dataset/movies (2).csv").open(encoding="utf8") as source:
        items, report = build(csv.DictReader(source))
    if not items:
        raise ValueError("Empty catalog")
    payload = json.dumps(items, ensure_ascii=False, separators=(",", ":"))
    (base / "demo/data.js").write_text("const data = " + payload + ";\n", encoding="utf8")
    (base / "catalog-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
