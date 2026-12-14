# ============================================================
# Project 107 - the bookshop analyzes book profitability
# ============================================================
# What this project teaches:
#   decimal arithmetic     calculate money without float rounding
#   gross profit           compare selling and acquisition costs
#   margin analysis        compute the share of revenue kept
#   break-even pricing     find the minimum price for a target margin
#   stable ranking         order items by profit then title
#   validation             reject missing, negative and invalid data
#   CSV export             save an auditable profitability report
#   cleanup                generated report is temporary
#
# All fixtures are fixed. No input(), random, network or clock.
#
# Run it:  python project-107-the-bookshop-analyzes-profitability.py
# ============================================================

import csv
import os
import shutil
import tempfile
from decimal import Decimal, InvalidOperation, ROUND_CEILING

CHECKS = []
CENT = Decimal("0.01")


def check(name, condition):
    """A claim this project is willing to be wrong about."""
    CHECKS.append((name, bool(condition)))
    return bool(condition)


class ProfitError(ValueError):
    """Raised when book or pricing data are invalid."""


def decimal_amount(value, label):
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ProfitError(label + " must be a valid decimal")
    if not number.is_finite() or number < 0:
        raise ProfitError(label + " must be a finite non-negative amount")
    return number.quantize(CENT)


class ProfitAnalyzer:
    """Calculate revenue, gross profit, margin and target-margin pricing."""

    def __init__(self, books):
        if not books:
            raise ProfitError("book catalogue cannot be empty")
        self.books = {}
        for book in books:
            title = str(book.get("title", "")).strip()
            if not title or title.casefold() in {name.casefold() for name in self.books}:
                raise ProfitError("book titles must be unique and non-empty")
            cost = decimal_amount(book.get("unit_cost"), "unit cost")
            price = decimal_amount(book.get("selling_price"), "selling price")
            units = book.get("units_sold")
            if type(units) is not int or units < 0:
                raise ProfitError("units sold must be a non-negative integer")
            self.books[title] = {"unit_cost": cost, "selling_price": price, "units_sold": units}

    @staticmethod
    def target_price(unit_cost, target_margin):
        cost = decimal_amount(unit_cost, "unit cost")
        margin = Decimal(str(target_margin))
        if not margin.is_finite() or margin < 0 or margin >= 1:
            raise ProfitError("target margin must be at least 0 and less than 1")
        if cost == 0:
            return Decimal("0.00")
        return (cost / (Decimal("1") - margin)).quantize(CENT, rounding=ROUND_CEILING)

    def report(self, target_margin=Decimal("0.40")):
        rows = []
        for title, book in self.books.items():
            cost, price, units = book["unit_cost"], book["selling_price"], book["units_sold"]
            revenue = price * units
            total_cost = cost * units
            profit = revenue - total_cost
            margin = (profit / revenue * Decimal("100")) if revenue else Decimal("0")
            rows.append({
                "title": title,
                "units_sold": units,
                "unit_cost": cost,
                "selling_price": price,
                "revenue": revenue.quantize(CENT),
                "total_cost": total_cost.quantize(CENT),
                "gross_profit": profit.quantize(CENT),
                "margin_percent": margin.quantize(CENT),
                "target_margin": (Decimal(str(target_margin)) * 100).quantize(CENT),
                "target_price": self.target_price(cost, target_margin),
                "price_gap": (self.target_price(cost, target_margin) - price).quantize(CENT),
            })
        return sorted(rows, key=lambda row: (-row["gross_profit"], row["title"].casefold()))


def export_report(path, rows):
    fields = ("title", "units_sold", "unit_cost", "selling_price", "revenue", "total_cost",
              "gross_profit", "margin_percent", "target_margin", "target_price", "price_gap")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: str(row[key]) for key in fields})
    return fields


# ============================================================
# PART A - the questions
# ============================================================
print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  how can the shop compare book revenue with acquisition cost")
print("Q2  what share of sales revenue remains as gross profit")
print("Q3  what price achieves a desired gross margin")
print("Q4  which titles contribute most gross profit")
print("Q5  how can poor or invalid pricing data be caught")
print("Q6  how can the analysis be shared for review")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  subtract unit cost from selling price, then multiply by units")
print("Q2  divide gross profit by revenue and express it as a percent")
print("Q3  divide cost by one minus the target margin")
print("Q4  rank by gross profit with title as a stable tie-break")
print("Q5  validate money, titles and unit counts before calculating")
print("Q6  export the figures and target-price gap as CSV")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================
print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - define the fixed sales and cost catalogue")
print("TASK 2 - calculate revenue, cost, profit and margin")
print("TASK 3 - rank books and calculate target-margin prices")
print("TASK 4 - reject invalid titles, costs and sales counts")
print("TASK 5 - export and inspect the report")
print("TASK 6 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project107_")
REPORT = os.path.join(WORK, "book-profitability.csv")
books = [
    {"title": "Dune", "unit_cost": "8.00", "selling_price": "14.00", "units_sold": 12},
    {"title": "Kindred", "unit_cost": "6.00", "selling_price": "10.00", "units_sold": 10},
    {"title": "The Left Hand of Darkness", "unit_cost": "9.50", "selling_price": "15.00", "units_sold": 8},
    {"title": "A Wizard of Earthsea", "unit_cost": "5.00", "selling_price": "7.00", "units_sold": 6},
]
analyzer = ProfitAnalyzer(books)
rows = analyzer.report(Decimal("0.40"))

print("=" * 60)
print("TASK 1 - fixed book sales and cost data")
print("=" * 60)
print("catalogue titles ->", len(books))
print("target gross margin -> 40%")
print("title names ->", ", ".join(book["title"] for book in books))
print()

print("=" * 60)
print("TASK 2 - calculate profitability")
print("=" * 60)
for row in rows:
    print("{0} -> revenue ${1}; gross profit ${2}; margin {3}%".format(
        row["title"], row["revenue"], row["gross_profit"], row["margin_percent"]))
check("profit and revenue", rows[0]["title"] == "Dune" and rows[0]["revenue"] == Decimal("168.00")
      and rows[0]["gross_profit"] == Decimal("72.00"))
check("margin calculation", rows[0]["margin_percent"] == Decimal("42.86"))
check("stable profit ranking", [r["title"] for r in rows]
      == ["Dune", "The Left Hand of Darkness", "Kindred", "A Wizard of Earthsea"])
print()

print("=" * 60)
print("TASK 3 - target prices and totals")
print("=" * 60)
for row in rows:
    print("{0} -> target price ${1}; current-price gap ${2}".format(
        row["title"], row["target_price"], row["price_gap"]))
total_profit = sum((row["gross_profit"] for row in rows), Decimal("0.00"))
print("catalogue gross profit -> ${0}".format(total_profit))
check("target margin price", ProfitAnalyzer.target_price("8.00", Decimal("0.40")) == Decimal("13.34"))
check("aggregate profit", total_profit == Decimal("168.00"))
print()

print("=" * 60)
print("TASK 4 - reject invalid data")
print("=" * 60)
errors = []
for invalid in (
    [{"title": "Dune", "unit_cost": "8", "selling_price": "14", "units_sold": 1},
     {"title": "dUne", "unit_cost": "7", "selling_price": "13", "units_sold": 1}],
    [{"title": "Unknown cost", "unit_cost": "-1", "selling_price": "8", "units_sold": 1}],
    [{"title": "Invalid units", "unit_cost": "2", "selling_price": "4", "units_sold": True}],
):
    try:
        ProfitAnalyzer(invalid)
    except ProfitError as error:
        errors.append(str(error))
    else:
        errors.append("accepted")
print("duplicate title ->", errors[0])
print("negative cost ->", errors[1])
print("invalid unit count ->", errors[2])
check("invalid catalogue rejected", errors == [
    "book titles must be unique and non-empty",
    "unit cost must be a finite non-negative amount",
    "units sold must be a non-negative integer",
])
margin_errors = []
for bad_margin in ("-0.1", "1", "not-a-margin"):
    try:
        ProfitAnalyzer.target_price("2.00", bad_margin)
    except (ProfitError, InvalidOperation):
        margin_errors.append(True)
    else:
        margin_errors.append(False)
check("invalid target margins rejected", all(margin_errors))
print("invalid margins rejected ->", all(margin_errors))
print()

print("=" * 60)
print("TASK 5 - export the profitability report")
print("=" * 60)
fields = export_report(REPORT, rows)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("CSV book rows ->", len(report_text.splitlines()) - 1)
print("top CSV row ->", report_text.splitlines()[1])
check("CSV row count and ranking", len(report_text.splitlines()) == len(rows) + 1
      and report_text.splitlines()[1].startswith("Dune,12,8.00,14.00"))
check("CSV contains margin and price gap", "margin_percent" in fields and "price_gap" in fields)
print()

print("=" * 60)
print("TASK 6 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary profitability report removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
