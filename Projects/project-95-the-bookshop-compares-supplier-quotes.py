# ============================================================
# Project 95 - the bookshop compares supplier quotations
# ============================================================
# What this project teaches:
#   quote validation     check supplier, unit price, lead days and quality
#   landed cost          include shipping in the comparable unit cost
#   transparent scoring  rank by landed cost, lead time and quality
#   tie breaking         use stable supplier-name ordering
#   purchase decision    select the best eligible supplier per title
#   CSV comparison       export every quote with its score and rank
#   invalid data         reject malformed quote fields
#   cleanup              generated comparison file is temporary
#
# Everything is fixed local data; no input(), network, random or clock.
#
# Run it:  python project-95-the-bookshop-compares-supplier-quotes.py
# ============================================================

import csv
import os
import shutil
import tempfile
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

CHECKS = []
CENT = Decimal("0.01")


def check(name, condition):
    """A claim this project is willing to be wrong about."""
    CHECKS.append((name, bool(condition)))
    return bool(condition)


class QuoteError(ValueError):
    """Raised when a supplier quote is malformed."""


def normalize_quote(row):
    required = ("supplier", "title", "unit_price", "shipping", "lead_days", "quality")
    missing = [key for key in required if key not in row]
    if missing:
        raise QuoteError("missing fields: " + ", ".join(missing))
    supplier = str(row["supplier"]).strip()
    title = " ".join(str(row["title"]).split())
    if not supplier or not title:
        raise QuoteError("supplier and title are required")
    try:
        unit_price = Decimal(str(row["unit_price"])).quantize(CENT, rounding=ROUND_HALF_UP)
        shipping = Decimal(str(row["shipping"])).quantize(CENT, rounding=ROUND_HALF_UP)
        lead_days = int(row["lead_days"])
        quality = int(row["quality"])
    except (TypeError, ValueError, InvalidOperation):
        raise QuoteError("quote values must be numeric")
    if unit_price < 0 or shipping < 0 or lead_days < 0:
        raise QuoteError("price, shipping and lead time cannot be negative")
    if quality < 1 or quality > 5:
        raise QuoteError("quality rating must be from 1 to 5")
    landed_cost = (unit_price + shipping).quantize(CENT)
    return {"supplier": supplier, "title": title, "unit_price": unit_price,
            "shipping": shipping, "lead_days": lead_days, "quality": quality,
            "landed_cost": landed_cost}


def compare_quotes(quotes, min_quality=1):
    """Rank eligible quotes per title using transparent priorities.

    Primary: lowest landed cost. Then shortest lead time, highest quality,
    and supplier name provide deterministic tie-breakers.
    """
    clean = [normalize_quote(row) for row in quotes]
    eligible = [row for row in clean if row["quality"] >= min_quality]
    grouped = {}
    for row in eligible:
        grouped.setdefault(row["title"].casefold(), []).append(row)
    ranked = []
    for title_key in sorted(grouped):
        choices = sorted(grouped[title_key], key=lambda row: (
            row["landed_cost"], row["lead_days"], -row["quality"], row["supplier"].casefold()
        ))
        for rank, row in enumerate(choices, start=1):
            ranked.append({**row, "rank": rank, "recommended": rank == 1})
    return ranked


def write_comparison(path, rows):
    fields = ("title", "supplier", "unit_price", "shipping", "landed_cost",
              "lead_days", "quality", "rank", "recommended")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            output = dict(row)
            for field in ("unit_price", "shipping", "landed_cost"):
                output[field] = "{0:.2f}".format(row[field])
            writer.writerow(output)
    return fields


# ============================================================
# PART A - the questions
# ============================================================

print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  why compare more than the supplier's unit price")
print("Q2  what is landed cost in this project")
print("Q3  how can delivery speed and quality break a tie")
print("Q4  why keep the ranking rule visible")
print("Q5  what happens to a quote below minimum quality")
print("Q6  how can staff review the alternatives")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  shipping can change the real comparable cost")
print("Q2  unit price plus shipping")
print("Q3  shorter lead time, then higher quality")
print("Q4  purchasing decisions should be explainable")
print("Q5  exclude it from eligible offers")
print("Q6  export each quote, rank and recommendation")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================

print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - prepare competing supplier quotes")
print("TASK 2 - calculate landed cost")
print("TASK 3 - rank quotes per title")
print("TASK 4 - filter quotes by minimum quality")
print("TASK 5 - reject malformed or negative quote data")
print("TASK 6 - export the comparison table")
print("TASK 7 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project95_")
REPORT = os.path.join(WORK, "supplier-quote-comparison.csv")
quotes = [
    {"supplier": "North Star", "title": "Dune", "unit_price": "8.00", "shipping": "6.00", "lead_days": 3, "quality": 5},
    {"supplier": "Maple Press", "title": "Dune", "unit_price": "12.00", "shipping": "0.00", "lead_days": 5, "quality": 4},
    {"supplier": "PageTurner", "title": "Dune", "unit_price": "11.00", "shipping": "1.00", "lead_days": 2, "quality": 5},
    {"supplier": "North Star", "title": "Kindred", "unit_price": "7.00", "shipping": "2.00", "lead_days": 4, "quality": 2},
    {"supplier": "Maple Press", "title": "Kindred", "unit_price": "8.50", "shipping": "0.50", "lead_days": 3, "quality": 5},
]

print("=" * 60)
print("TASK 1 - incoming supplier quotes")
print("=" * 60)
print("quote rows ->", len(quotes))
print("titles quoted ->", len({row["title"] for row in quotes}))
print("suppliers ->", len({row["supplier"] for row in quotes}))
print()

print("=" * 60)
print("TASK 2 - landed cost calculation")
print("=" * 60)
ranked = compare_quotes(quotes)
dune_quotes = [row for row in ranked if row["title"] == "Dune"]
for row in dune_quotes:
    print("{0}: ${1:.2f} + ${2:.2f} shipping = ${3:.2f}".format(
        row["supplier"], row["unit_price"], row["shipping"], row["landed_cost"]
    ))
print("North Star landed cost -> ${0:.2f}".format(dune_quotes[0]["landed_cost"]))
print()

print("=" * 60)
print("TASK 3 - deterministic ranking and recommendation")
print("=" * 60)
for row in ranked:
    print("{0} / {1}: rank {2}, recommended {3}".format(
        row["title"], row["supplier"], row["rank"], row["recommended"]
    ))
dune_recommended = next(row for row in dune_quotes if row["recommended"])
print("Dune recommended supplier ->", dune_recommended["supplier"])
check("lowest landed Dune quote selected", dune_recommended["landed_cost"] == min(row["landed_cost"] for row in dune_quotes))
print()

print("=" * 60)
print("TASK 4 - minimum quality filter")
print("=" * 60)
quality_ranked = compare_quotes(quotes, min_quality=4)
kindred_quality = [row for row in quality_ranked if row["title"] == "Kindred"]
print("Kindred eligible suppliers ->", ", ".join(row["supplier"] for row in kindred_quality))
print("low-quality quote excluded ->", check("quality filter", all(row["quality"] >= 4 for row in quality_ranked)))
print()

print("=" * 60)
print("TASK 5 - invalid quote data is rejected")
print("=" * 60)
invalid_quotes = [
    dict(quotes[0], unit_price="bad"),
    dict(quotes[0], shipping="-1"),
    dict(quotes[0], quality=8),
]
errors = []
for quote in invalid_quotes:
    try:
        normalize_quote(quote)
    except QuoteError as error:
        errors.append(str(error))
    else:
        errors.append("accepted")
print("invalid quote cases ->", errors)
check("invalid values rejected", all(error != "accepted" for error in errors))
print()

print("=" * 60)
print("TASK 6 - export comparison report")
print("=" * 60)
fields = write_comparison(REPORT, ranked)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("comparison rows ->", len(report_text.splitlines()) - 1)
print("recommendation flags ->", report_text.count("True"))
print("landed cost field ->", "landed_cost" in fields)
check("all quotes exported", len(report_text.splitlines()) == len(ranked) + 1)
print()

print("=" * 60)
print("TASK 7 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary quote report removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
