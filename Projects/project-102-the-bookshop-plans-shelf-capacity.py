# ============================================================
# Project 102 - the bookshop plans shelf capacity by category
# ============================================================
# What this project teaches:
#   category grouping   organize titles by shelf section
#   capacity planning   calculate shelves needed per category
#   packing             assign each book copy to a shelf slot
#   validation          reject zero capacity, negatives and unknown sections
#   deterministic order sort titles/copies consistently
#   utilization         report used and empty slots per shelf
#   CSV export          create a shelf-loading plan
#   cleanup             temporary plan file is removed
#
# All catalogue fixtures are fixed. No input(), random, network or clock.
#
# Run it:  python project-102-the-bookshop-plans-shelf-capacity.py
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


class ShelfPlanError(ValueError):
    """Raised when shelf or catalogue planning data is invalid."""


def plan_shelves(catalogue, capacities):
    """Assign book copies to category shelves in stable order."""
    if not capacities:
        raise ShelfPlanError("at least one shelf capacity is required")
    for category, capacity in capacities.items():
        if not isinstance(capacity, int) or capacity <= 0:
            raise ShelfPlanError("shelf capacity must be a positive integer")
    assigned = {category: [] for category in capacities}
    for book in catalogue:
        title = " ".join(str(book.get("title", "")).split())
        category = str(book.get("category", "")).strip()
        copies = book.get("copies")
        if not title:
            raise ShelfPlanError("book title is required")
        if category not in capacities:
            raise ShelfPlanError("unknown shelf category")
        if not isinstance(copies, int) or copies < 0:
            raise ShelfPlanError("copies must be a nonnegative integer")
        assigned[category].extend([title] * copies)

    shelves = []
    placements = []
    for category in sorted(capacities):
        titles = sorted(assigned[category], key=str.casefold)
        capacity = capacities[category]
        for offset in range(0, len(titles), capacity):
            shelf_number = offset // capacity + 1
            chunk = titles[offset:offset + capacity]
            shelves.append({"category": category, "shelf": shelf_number,
                            "capacity": capacity, "used": len(chunk),
                            "empty_slots": capacity - len(chunk)})
            for slot, title in enumerate(chunk, start=1):
                placements.append({"category": category, "shelf": shelf_number,
                                   "slot": slot, "title": title})
    return shelves, placements


def export_plan(path, placements):
    fields = ("category", "shelf", "slot", "title")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(placements)
    return fields


# ============================================================
# PART A - the questions
# ============================================================

print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  how many shelves does a category need")
print("Q2  how can copies be assigned predictably to shelf slots")
print("Q3  what happens when a shelf reaches capacity")
print("Q4  how are unused slots counted")
print("Q5  what inputs should be rejected")
print("Q6  how can staff receive a loading plan")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  ceiling of copies divided by shelf capacity")
print("Q2  sort titles and assign slots in order")
print("Q3  start the next numbered shelf")
print("Q4  capacity minus used slots on each shelf")
print("Q5  invalid capacities, categories or copy counts")
print("Q6  export shelf/category/slot/title rows to CSV")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================

print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - define shelf capacity by category")
print("TASK 2 - pack book copies into numbered shelves")
print("TASK 3 - calculate used and empty slots")
print("TASK 4 - verify all copies were placed once")
print("TASK 5 - reject malformed catalogue or capacities")
print("TASK 6 - export a slot-by-slot loading plan")
print("TASK 7 - clean up the CSV file")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project102_")
REPORT = os.path.join(WORK, "shelf-loading-plan.csv")
catalogue = [
    {"title": "Dune", "category": "fiction", "copies": 3},
    {"title": "Kindred", "category": "fiction", "copies": 2},
    {"title": "Neuromancer", "category": "fiction", "copies": 1},
    {"title": "Python Basics", "category": "computing", "copies": 4},
    {"title": "Data with Python", "category": "computing", "copies": 1},
    {"title": "Café Atlas", "category": "reference", "copies": 2},
]
capacities = {"fiction": 4, "computing": 3, "reference": 5}

print("=" * 60)
print("TASK 1 - catalogue and category capacities")
print("=" * 60)
print("book titles ->", len(catalogue))
print("categories ->", ", ".join(sorted(capacities)))
print("total copies ->", sum(book["copies"] for book in catalogue))
print()

print("=" * 60)
print("TASK 2 - pack copies into shelves")
print("=" * 60)
shelves, placements = plan_shelves(catalogue, capacities)
for shelf in shelves:
    print("{0} shelf {1}: used {2}/{3}, empty {4}".format(
        shelf["category"], shelf["shelf"], shelf["used"], shelf["capacity"], shelf["empty_slots"]
    ))
print("shelves required ->", len(shelves))
print("placement rows ->", len(placements))
check("all copies placed", len(placements) == sum(book["copies"] for book in catalogue))
print()

print("=" * 60)
print("TASK 3 - capacity and utilization")
print("=" * 60)
print("no shelf over capacity ->", check("capacity respected", all(shelf["used"] <= shelf["capacity"] for shelf in shelves)))
print("total empty slots ->", sum(shelf["empty_slots"] for shelf in shelves))
print("fiction shelf count ->", sum(shelf["category"] == "fiction" for shelf in shelves))
print()

print("=" * 60)
print("TASK 4 - every copy appears once")
print("=" * 60)
placed_titles = [row["title"] for row in placements]
print("placed copy count ->", len(placed_titles))
print("Dune copies placed ->", placed_titles.count("Dune"))
print("Café copies placed ->", placed_titles.count("Café Atlas"))
print("copy counts conserved ->", check("no copy lost or duplicated", all(placed_titles.count(book["title"]) == book["copies"] for book in catalogue)))
print()

print("=" * 60)
print("TASK 5 - reject invalid shelf plans")
print("=" * 60)
invalid_messages = []
for bad_catalogue, bad_capacities in (
    (catalogue, {"fiction": 0}),
    (catalogue + [{"title": "Mystery", "category": "unknown", "copies": 1}], capacities),
    (catalogue + [{"title": "Negative", "category": "fiction", "copies": -1}], capacities),
):
    try:
        plan_shelves(bad_catalogue, bad_capacities)
    except ShelfPlanError as error:
        invalid_messages.append(str(error))
    else:
        invalid_messages.append("accepted")
print("invalid plan errors ->", invalid_messages)
check("invalid capacity/category/count rejected", all(message != "accepted" for message in invalid_messages))
print()

print("=" * 60)
print("TASK 6 - export loading plan")
print("=" * 60)
fields = export_plan(REPORT, placements)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("CSV copy rows ->", len(report_text.splitlines()) - 1)
print("location fields included ->", "shelf" in fields and "slot" in fields)
print("UTF-8 title exported ->", "Café Atlas" in report_text)
check("report has one row per copy", len(report_text.splitlines()) == len(placements) + 1)
print()

print("=" * 60)
print("TASK 7 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary shelf plan removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
