# ============================================================
# Project 103 - the bookshop builds age-appropriate reading lists
# ============================================================
# What this project teaches:
#   age filters          match a reader's age to a book range
#   reading level        match beginner/intermediate/advanced labels
#   topic preferences    rank eligible titles by shared interests
#   safe exclusions     omit books already read
#   stable ranking      sort by match count then title
#   validation          reject reversed ages and unknown levels
#   CSV export           write reader-specific recommendations
#   deterministic       all catalogue and reader data are fixed
#
# Run it:  python project-103-the-bookshop-builds-reading-lists.py
# ============================================================

import csv
import os
import shutil
import tempfile

CHECKS = []
LEVELS = {"beginner": 1, "intermediate": 2, "advanced": 3}


def check(name, condition):
    """A claim this project is willing to be wrong about."""
    CHECKS.append((name, bool(condition)))
    return bool(condition)


class ReadingListError(ValueError):
    """Raised when reader or catalogue filters are invalid."""


def recommend_for_reader(catalogue, reader, limit=10):
    if not isinstance(limit, int) or limit < 0:
        raise ReadingListError("limit must be a nonnegative integer")
    age = reader.get("age")
    level = reader.get("level")
    if not isinstance(age, int) or age < 0:
        raise ReadingListError("reader age must be a nonnegative integer")
    if level not in LEVELS:
        raise ReadingListError("unknown reading level")
    interests = {" ".join(str(tag).split()).casefold() for tag in reader.get("interests", ())}
    already_read = {str(title).strip().casefold() for title in reader.get("already_read", ())}
    seen = set()
    results = []
    for book in catalogue:
        title = " ".join(str(book.get("title", "")).split())
        if not title:
            raise ReadingListError("book title is required")
        key = title.casefold()
        if key in seen:
            raise ReadingListError("duplicate catalogue title")
        seen.add(key)
        min_age, max_age = book.get("min_age"), book.get("max_age")
        book_level = book.get("level")
        if not isinstance(min_age, int) or not isinstance(max_age, int) or min_age > max_age:
            raise ReadingListError("book age range is invalid")
        if book_level not in LEVELS:
            raise ReadingListError("book has unknown reading level")
        if key in already_read or not (min_age <= age <= max_age):
            continue
        if LEVELS[book_level] > LEVELS[level]:
            continue
        tags = {" ".join(str(tag).split()).casefold() for tag in book.get("tags", ())}
        matches = sorted(interests & tags)
        if not matches:
            continue
        results.append({"title": title, "level": book_level,
                        "matched_interests": matches, "match_count": len(matches)})
    results.sort(key=lambda row: (-row["match_count"], row["title"].casefold()))
    return results[:limit]


def export_reading_list(path, reader_name, recommendations):
    fields = ("reader", "title", "level", "match_count", "matched_interests")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in recommendations:
            writer.writerow({"reader": reader_name, "title": row["title"],
                             "level": row["level"], "match_count": row["match_count"],
                             "matched_interests": " | ".join(row["matched_interests"])})
    return fields


# ============================================================
# PART A - the questions
# ============================================================

print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  how can books be matched to a young reader")
print("Q2  what does a reading-level limit do")
print("Q3  how can topic interests improve the list")
print("Q4  why exclude books already completed")
print("Q5  how should equal matches be ordered")
print("Q6  what if no title meets every constraint")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  filter titles by their supported age range")
print("Q2  remove books above the reader's current level")
print("Q3  rank eligible books by shared tags")
print("Q4  avoid recommending the same title twice")
print("Q5  use a stable title tie-break")
print("Q6  return an empty list safely")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================

print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - prepare a small age/level-aware catalogue")
print("TASK 2 - recommend titles for a young beginner")
print("TASK 3 - respect completed titles and topic interests")
print("TASK 4 - handle no matches and a result limit")
print("TASK 5 - reject invalid reader/catalogue constraints")
print("TASK 6 - export a reader-specific list to CSV")
print("TASK 7 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project103_")
REPORT = os.path.join(WORK, "reading-list.csv")
catalogue = [
    {"title": "Dune", "min_age": 14, "max_age": 99, "level": "advanced", "tags": ["science fiction", "politics"]},
    {"title": "The Hobbit", "min_age": 10, "max_age": 99, "level": "beginner", "tags": ["fantasy", "adventure"]},
    {"title": "A Wrinkle in Time", "min_age": 9, "max_age": 14, "level": "beginner", "tags": ["science fiction", "adventure"]},
    {"title": "Planet Lab", "min_age": 8, "max_age": 12, "level": "beginner", "tags": ["science", "space"]},
    {"title": "Short Stories", "min_age": 12, "max_age": 18, "level": "intermediate", "tags": ["fiction", "adventure"]},
]
reader = {"name": "Maya", "age": 11, "level": "beginner",
          "interests": ["science fiction", "adventure"], "already_read": ["The Hobbit"]}

print("=" * 60)
print("TASK 1 - reader and catalogue")
print("=" * 60)
print("catalogue titles ->", len(catalogue))
print("reader -> {0}, age {1}, level {2}".format(reader["name"], reader["age"], reader["level"]))
print("interests ->", ", ".join(reader["interests"]))
print()

print("=" * 60)
print("TASK 2 - recommend age-appropriate books")
print("=" * 60)
recommendations = recommend_for_reader(catalogue, reader)
for row in recommendations:
    print("{0}: {1}, {2} interest match(es)".format(row["title"], row["level"], row["match_count"]))
print("recommended count ->", len(recommendations))
print("first recommendation ->", recommendations[0]["title"])
check("all recommendations fit age/level", all(
    next(book for book in catalogue if book["title"] == row["title"])["min_age"] <= reader["age"]
    and LEVELS[row["level"]] <= LEVELS[reader["level"]] for row in recommendations))
print()

print("=" * 60)
print("TASK 3 - exclusions and explanations")
print("=" * 60)
print("already-read title excluded ->", all(row["title"] != "The Hobbit" for row in recommendations))
print("topic match for first result ->", ", ".join(recommendations[0]["matched_interests"]))
print("stable ranking ->", check("ordered by matches then title", recommendations[0]["title"] == "A Wrinkle in Time"))
print()

print("=" * 60)
print("TASK 4 - empty list and result limit")
print("=" * 60)
no_match_reader = dict(reader, interests=["underwater robotics"], already_read=[])
no_matches = recommend_for_reader(catalogue, no_match_reader)
limited = recommend_for_reader(catalogue, reader, limit=1)
print("no-match result count ->", len(no_matches))
print("limited result count ->", len(limited))
check("empty/limit behavior", len(no_matches) == 0 and len(limited) == 1)
print()

print("=" * 60)
print("TASK 5 - reject invalid reader and catalogue")
print("=" * 60)
errors = []
for bad_reader, bad_catalogue in (
    (dict(reader, level="expert"), catalogue),
    (dict(reader, age=-1), catalogue),
    (reader, catalogue + [dict(catalogue[0])]),
):
    try:
        recommend_for_reader(bad_catalogue, bad_reader)
    except ReadingListError as error:
        errors.append(str(error))
    else:
        errors.append("accepted")
print("invalid cases ->", errors)
check("invalid constraints refused", all(message != "accepted" for message in errors))
print()

print("=" * 60)
print("TASK 6 - export recommendations")
print("=" * 60)
fields = export_reading_list(REPORT, reader["name"], recommendations)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("recommendation rows ->", len(report_text.splitlines()) - 1)
print("reader name exported ->", "Maya" in report_text)
print("matched interests exported ->", "science fiction" in report_text)
check("CSV includes every recommendation", len(report_text.splitlines()) == len(recommendations) + 1)
print()

print("=" * 60)
print("TASK 7 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary reading list removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
