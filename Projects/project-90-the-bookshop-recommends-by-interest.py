# ============================================================
# Project 90 - the bookshop recommends books by shared interests
# ============================================================
# What this project teaches:
#   reader preferences  represent interests as normalized tag sets
#   book metadata       attach genres/topics to catalogue titles
#   recommendations    rank unread books by matching interests
#   explanations        show which tags caused each recommendation
#   exclusions          never recommend a book already read
#   empty results       handle readers with no matching interests
#   CSV export          write an explainable recommendation list
#   deterministic      fixed records; no network or random
#
# Run it:  python project-90-the-bookshop-recommends-by-interest.py
# ============================================================

import csv
import os
import shutil
import tempfile

CHECKS = []


def check(name, condition):
    """A claim this project is willing to be wrong about."""
    CHECKS.append((name, bool(condition)))
    return bool(condition)


def normalize_tags(tags):
    return {" ".join(str(tag).split()).casefold() for tag in tags if str(tag).strip()}


def recommend_books(catalogue, interests, already_read=(), limit=5):
    """Rank unread books by count of matching reader-interest tags."""
    if not isinstance(limit, int) or limit < 0:
        raise ValueError("limit must be a nonnegative integer")
    wanted = normalize_tags(interests)
    read_titles = {str(title).strip().casefold() for title in already_read}
    seen_titles = set()
    ranked = []
    for book in catalogue:
        title = str(book.get("title", "")).strip()
        if not title:
            raise ValueError("book title is required")
        key = title.casefold()
        if key in seen_titles:
            raise ValueError("duplicate catalogue title")
        seen_titles.add(key)
        if key in read_titles:
            continue
        matching = sorted(wanted & normalize_tags(book.get("tags", ())))
        if matching:
            ranked.append({"title": title, "match_count": len(matching), "matched_tags": matching})
    ranked.sort(key=lambda row: (-row["match_count"], row["title"].casefold()))
    return ranked[:limit]


def export_recommendations(path, rows):
    fields = ("title", "match_count", "matched_tags")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({"title": row["title"], "match_count": row["match_count"],
                             "matched_tags": " | ".join(row["matched_tags"])})
    return fields


# ============================================================
# PART A - the questions
# ============================================================

print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  how can reader interests be represented")
print("Q2  how do we find relevant books")
print("Q3  why exclude books the reader already finished")
print("Q4  how can recommendations be explained")
print("Q5  what if no catalogue tags match")
print("Q6  how can a recommendation list be shared")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  as normalized genre/topic tags")
print("Q2  rank unread books by matching tags")
print("Q3  repeated recommendations are not useful")
print("Q4  include the exact tags that matched")
print("Q5  return an empty list cleanly")
print("Q6  export titles, match counts and reasons to CSV")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================

print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - define a fixed catalogue and reader interests")
print("TASK 2 - match tags and rank books")
print("TASK 3 - exclude already-read titles")
print("TASK 4 - show reasons for each recommendation")
print("TASK 5 - handle empty results and invalid limits")
print("TASK 6 - export recommendations as CSV")
print("TASK 7 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project90_")
REPORT = os.path.join(WORK, "recommendations.csv")
catalogue = [
    {"title": "Dune", "tags": ["science fiction", "politics", "desert"]},
    {"title": "Kindred", "tags": ["science fiction", "history", "family"]},
    {"title": "The Dispossessed", "tags": ["science fiction", "politics", "society"]},
    {"title": "Pride and Prejudice", "tags": ["classic", "romance", "society"]},
    {"title": "The Hobbit", "tags": ["fantasy", "adventure"]},
    {"title": "Invisible Cities", "tags": ["literary", "travel", "imagination"]},
]
reader_interests = ["Science Fiction", "politics", "society"]
already_read = ["Dune"]

print("=" * 60)
print("TASK 1 - reader profile and catalogue")
print("=" * 60)
print("catalogue titles ->", len(catalogue))
print("reader interests ->", ", ".join(reader_interests))
print("already read ->", ", ".join(already_read))
print()

print("=" * 60)
print("TASK 2 - rank matching unread books")
print("=" * 60)
recommendations = recommend_books(catalogue, reader_interests, already_read)
for item in recommendations:
    print("{0}: {1} match(es)".format(item["title"], item["match_count"]))
print("top recommendation ->", recommendations[0]["title"])
print("top matched tags ->", ", ".join(recommendations[0]["matched_tags"]))
print("rank order correct ->", check("descending relevance", [row["match_count"] for row in recommendations] == sorted((row["match_count"] for row in recommendations), reverse=True)))
print()

print("=" * 60)
print("TASK 3 - exclude books already read")
print("=" * 60)
print("Dune excluded ->", all(row["title"] != "Dune" for row in recommendations))
print("unread relevant titles ->", len(recommendations))
check("read title filtered", all(row["title"].casefold() not in {title.casefold() for title in already_read} for row in recommendations))
print()

print("=" * 60)
print("TASK 4 - recommendations explain themselves")
print("=" * 60)
kindred = next(row for row in recommendations if row["title"] == "Kindred")
print("Kindred reason ->", ", ".join(kindred["matched_tags"]))
print("all recommendations have reasons ->", all(row["matched_tags"] for row in recommendations))
check("matching tags retained", "science fiction" in kindred["matched_tags"] and "society" not in kindred["matched_tags"])
print()

print("=" * 60)
print("TASK 5 - no-match and invalid-input cases")
print("=" * 60)
no_matches = recommend_books(catalogue, ["biography"], already_read)
try:
    recommend_books(catalogue, reader_interests, already_read, limit=-1)
except ValueError as error:
    bad_limit = str(error)
else:
    bad_limit = "accepted"
print("no matching books ->", len(no_matches))
print("negative limit ->", bad_limit)
check("edge cases handled", not no_matches and bad_limit == "limit must be a nonnegative integer")
print()

print("=" * 60)
print("TASK 6 - export recommendation CSV")
print("=" * 60)
fields = export_recommendations(REPORT, recommendations)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("recommendation rows ->", len(report_text.splitlines()) - 1)
print("reason tags exported ->", "science fiction" in report_text)
print("match count field included ->", "match_count" in fields)
check("all recommendations exported", len(report_text.splitlines()) == len(recommendations) + 1)
print()

print("=" * 60)
print("TASK 7 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary recommendation report removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
