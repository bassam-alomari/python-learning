# ============================================================
# Project 89 - the bookshop maps books to shelf locations
# ============================================================
# What this project teaches:
#   location codes      map each title to branch/section/shelf
#   lookup              find where a title is stored
#   capacity checks     prevent more books than shelf capacity
#   code validation     require a consistent location-code shape
#   duplicate handling reject duplicate copy IDs and titles
#   shelf labels        format a compact printable location label
#   CSV export          create a searchable location directory
#   cleanup             generated map/labels are temporary
#
# Everything uses the standard library and fixed fixtures. No input(),
# random, network or clock.
#
# Run it:  python project-89-the-bookshop-maps-shelf-locations.py
# ============================================================

import csv
import os
import re
import shutil
import tempfile

CHECKS = []
LOCATION_RE = re.compile(r"^[A-Z]-[0-9]{2}-[A-Z][0-9]{2}$")


def check(name, condition):
    """A claim this project is willing to be wrong about."""
    CHECKS.append((name, bool(condition)))
    return bool(condition)


class LocationError(ValueError):
    """Raised when book location data is invalid."""


def validate_locations(records, shelf_capacities):
    seen_copy_ids = set()
    seen_titles = set()
    per_shelf = {}
    clean = []
    for record in records:
        for field in ("copy_id", "title", "location"):
            if field not in record:
                raise LocationError("missing field: " + field)
        copy_id = str(record["copy_id"]).strip()
        title = " ".join(str(record["title"]).split())
        location = str(record["location"]).strip().upper()
        if not copy_id or not title:
            raise LocationError("copy ID and title are required")
        if copy_id in seen_copy_ids:
            raise LocationError("duplicate copy ID")
        title_key = title.casefold()
        if title_key in seen_titles:
            raise LocationError("duplicate title record")
        seen_copy_ids.add(copy_id)
        seen_titles.add(title_key)
        if not LOCATION_RE.fullmatch(location):
            raise LocationError("location code format is invalid")
        if location not in shelf_capacities:
            raise LocationError("location shelf is unknown")
        per_shelf[location] = per_shelf.get(location, 0) + 1
        if per_shelf[location] > shelf_capacities[location]:
            raise LocationError("shelf capacity exceeded")
        clean.append({"copy_id": copy_id, "title": title, "location": location})
    return sorted(clean, key=lambda row: (row["location"], row["title"].casefold()))


def find_location(records, title):
    """Return the location row for a title, case-insensitively."""
    wanted = " ".join(title.split()).casefold()
    return next((row for row in records if row["title"].casefold() == wanted), None)


def shelf_label(record):
    """Create a compact label for a physical copy."""
    return "{0} | {1} | {2}".format(record["location"], record["copy_id"], record["title"])


def export_location_map(path, records):
    fields = ("copy_id", "title", "location")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    return fields


# ============================================================
# PART A - the questions
# ============================================================

print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  how can staff locate a particular book quickly")
print("Q2  what information belongs in a shelf location code")
print("Q3  how can a copy label be formatted")
print("Q4  why should shelf capacity be validated")
print("Q5  how should duplicate titles or copy IDs be handled")
print("Q6  how can the location map be exported")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  search a normalized title-to-location directory")
print("Q2  section, aisle and shelf")
print("Q3  combine location, copy ID and title")
print("Q4  a shelf cannot hold more copies than its limit")
print("Q5  reject ambiguous records")
print("Q6  write the map to CSV")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================

print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - define shelf capacities and copy locations")
print("TASK 2 - validate location codes and capacity")
print("TASK 3 - find a title with case-insensitive lookup")
print("TASK 4 - print a shelf label")
print("TASK 5 - reject malformed, duplicate and unknown locations")
print("TASK 6 - export the location map CSV")
print("TASK 7 - clean up the temporary file")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project89_")
REPORT = os.path.join(WORK, "book-locations.csv")
shelf_capacities = {"A-01-A01": 2, "B-02-B01": 3, "C-03-C02": 2}
raw_records = [
    {"copy_id": "C001", "title": "Dune", "location": "A-01-A01"},
    {"copy_id": "C005", "title": "The Hobbit", "location": "A-01-A01"},
    {"copy_id": "C002", "title": "Neuromancer", "location": "B-02-B01"},
    {"copy_id": "C003", "title": "Kindred", "location": "C-03-C02"},
]

print("=" * 60)
print("TASK 1 - shelf directory")
print("=" * 60)
locations = validate_locations(raw_records, shelf_capacities)
print("copies indexed ->", len(locations))
print("location code pattern -> section-aisle-shelf")
print("all shelf codes valid ->", check("codes follow format", all(LOCATION_RE.fullmatch(row["location"]) for row in locations)))
print()

print("=" * 60)
print("TASK 2 - title lookup")
print("=" * 60)
found = find_location(locations, "  dUnE ")
missing = find_location(locations, "Foundation")
print("Dune location ->", found["location"] if found else "not found")
print("unknown title ->", "not found" if missing is None else missing["location"])
check("lookup normalizes case and spaces", found is not None and found["copy_id"] == "C001")
print()

print("=" * 60)
print("TASK 3 - print a shelf label")
print("=" * 60)
label = shelf_label(found)
print("label ->", label)
print("label carries all identifiers ->", all(value in label for value in ("Dune", "C001", "A-01-A01")))
check("label content", label == "A-01-A01 | C001 | Dune")
print()

print("=" * 60)
print("TASK 4 - enforce shelf capacity")
print("=" * 60)
capacity_error = ""
try:
    validate_locations(raw_records + [{"copy_id": "C004", "title": "Extra", "location": "A-01-A01"}], shelf_capacities)
except LocationError as error:
    capacity_error = str(error)
print("full shelf ->", capacity_error)
check("shelf capacity enforced", capacity_error == "shelf capacity exceeded")
print()

print("=" * 60)
print("TASK 5 - reject invalid location records")
print("=" * 60)
invalid_records = [
    [{"copy_id": "C001", "title": "Dune", "location": "bad-code"}],
    [{"copy_id": "C099", "title": "Elsewhere", "location": "Z-99-Z99"}],
    raw_records + [{"copy_id": "C001", "title": "Other Copy", "location": "B-02-B01"}],
]
invalid_messages = []
for case in invalid_records:
    try:
        validate_locations(case, shelf_capacities)
    except LocationError as error:
        invalid_messages.append(str(error))
    else:
        invalid_messages.append("accepted")
print("invalid cases ->", invalid_messages)
check("malformed, unknown and duplicate records rejected", all(message != "accepted" for message in invalid_messages))
print()

print("=" * 60)
print("TASK 6 - export location map")
print("=" * 60)
fields = export_location_map(REPORT, locations)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    map_text = handle.read()
print("CSV header ->", map_text.splitlines()[0])
print("map rows ->", len(map_text.splitlines()) - 1)
print("copy ID field present ->", "copy_id" in fields)
print("Dune appears in map ->", "Dune" in map_text)
check("map exports all copies", len(map_text.splitlines()) == len(locations) + 1)
print()

print("=" * 60)
print("TASK 7 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary location map removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
