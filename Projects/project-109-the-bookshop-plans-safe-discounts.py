# ============================================================
# Project 109 - the bookshop plans safe book discounts
# ============================================================
# What this project teaches:
#   decimal pricing          avoid binary float surprises
#   percentage discounts     calculate a campaign price
#   profit guardrails        reject prices below acquisition cost
#   margin thresholds        check a required minimum gross margin
#   stable campaign ranking  sort viable offers by discount then title
#   validation               reject invalid rates and book data
#   CSV export               publish an auditable campaign plan
#   cleanup                  generated campaign file is temporary
#
# All fixtures are fixed. No input(), random, network or clock.
#
# Run it:  python project-109-the-bookshop-plans-safe-discounts.py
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


class DiscountError(ValueError):
    """Raised when a discount would break campaign pricing rules."""


def amount(value, label):
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise DiscountError(label + " must be a valid decimal")
    if not result.is_finite() or result < 0:
        raise DiscountError(label + " must be a finite non-negative amount")
    return result.quantize(CENT, rounding=ROUND_HALF_UP)


class CampaignPlanner:
    """Create safe per-title campaign prices under cost and margin rules."""

    def __init__(self, books, minimum_margin=Decimal("0.20")):
        self.minimum_margin = Decimal(str(minimum_margin))
        if not self.minimum_margin.is_finite() or not Decimal("0") <= self.minimum_margin < Decimal("1"):
            raise DiscountError("minimum margin must be at least 0 and less than 1")
        if not books:
            raise DiscountError("book catalogue cannot be empty")
        self.books = {}
        for book in books:
            title = str(book.get("title", "")).strip()
            if not title or title.casefold() in {key.casefold() for key in self.books}:
                raise DiscountError("book titles must be unique and non-empty")
            cost = amount(book.get("unit_cost"), "unit cost")
            regular = amount(book.get("regular_price"), "regular price")
            if regular <= cost:
                raise DiscountError("regular price must be above unit cost")
            self.books[title] = {"unit_cost": cost, "regular_price": regular}

    def offer(self, title, discount_percent):
        if title not in self.books:
            raise DiscountError("unknown book title")
        try:
            rate = Decimal(str(discount_percent))
        except (InvalidOperation, ValueError):
            raise DiscountError("discount must be numeric")
        if not rate.is_finite() or not Decimal("0") <= rate < Decimal("100"):
            raise DiscountError("discount percent must be from 0 up to but not including 100")
        book = self.books[title]
        sale_price = (book["regular_price"] * (Decimal("100") - rate) / Decimal("100"))
        sale_price = sale_price.quantize(CENT, rounding=ROUND_HALF_UP)
        if sale_price < book["unit_cost"]:
            raise DiscountError("discount would price below unit cost")
        margin = (sale_price - book["unit_cost"]) / sale_price if sale_price else Decimal("0")
        if margin < self.minimum_margin:
            raise DiscountError("discount would fall below minimum gross margin")
        return {
            "title": title,
            "unit_cost": book["unit_cost"],
            "regular_price": book["regular_price"],
            "discount_percent": rate.quantize(Decimal("0.01")),
            "sale_price": sale_price,
            "savings": (book["regular_price"] - sale_price).quantize(CENT),
            "gross_profit": (sale_price - book["unit_cost"]).quantize(CENT),
            "margin_percent": (margin * Decimal("100")).quantize(Decimal("0.01")),
            "minimum_margin_percent": (self.minimum_margin * Decimal("100")).quantize(Decimal("0.01")),
            "status": "approved",
        }

    def campaign(self, discounts):
        offers = [self.offer(title, rate) for title, rate in discounts]
        return sorted(offers, key=lambda row: (-row["discount_percent"], row["title"].casefold()))


def export_campaign(path, rows):
    fields = ("title", "unit_cost", "regular_price", "discount_percent", "sale_price",
              "savings", "gross_profit", "margin_percent", "minimum_margin_percent", "status")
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
print("Q1  how can a percentage discount become a sale price")
print("Q2  why must a campaign protect the book's acquisition cost")
print("Q3  how can the shop preserve a minimum gross margin")
print("Q4  how can multiple approved offers be ordered consistently")
print("Q5  what should happen when a price violates a campaign rule")
print("Q6  how can approved campaign prices be reviewed later")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  multiply the regular price by one minus the discount rate")
print("Q2  below-cost selling loses money on every copy")
print("Q3  reject offers below an explicit margin threshold")
print("Q4  rank by discount descending, then title")
print("Q5  raise a clear validation error and do not approve it")
print("Q6  export price, savings and margin fields to CSV")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================
print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - define costs, list prices and a margin guardrail")
print("TASK 2 - price and rank safe campaign offers")
print("TASK 3 - inspect savings and gross margins")
print("TASK 4 - reject discounts that violate the rules")
print("TASK 5 - export the approved campaign plan")
print("TASK 6 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project109_")
REPORT = os.path.join(WORK, "safe-discount-campaign.csv")
planner = CampaignPlanner([
    {"title": "Dune", "unit_cost": "8.00", "regular_price": "16.00"},
    {"title": "Kindred", "unit_cost": "6.00", "regular_price": "12.00"},
    {"title": "The Left Hand of Darkness", "unit_cost": "9.00", "regular_price": "15.00"},
    {"title": "A Wizard of Earthsea", "unit_cost": "5.00", "regular_price": "10.00"},
], minimum_margin=Decimal("0.20"))
offers = planner.campaign([("Dune", 25), ("Kindred", 30), ("The Left Hand of Darkness", 20), ("A Wizard of Earthsea", 25)])

print("=" * 60)
print("TASK 1 - campaign rules")
print("=" * 60)
print("titles ->", len(planner.books))
print("minimum gross margin ->", planner.minimum_margin * 100, "%")
print("all regular prices above cost ->", all(b["regular_price"] > b["unit_cost"] for b in planner.books.values()))
print()

print("=" * 60)
print("TASK 2 - approved campaign offers")
print("=" * 60)
for row in offers:
    print("{0} -> {1}% off; sale ${2}; save ${3}; margin {4}%".format(
        row["title"], row["discount_percent"], row["sale_price"], row["savings"], row["margin_percent"]))
check("campaign sorted by discount then title", [r["title"] for r in offers]
      == ["Kindred", "A Wizard of Earthsea", "Dune", "The Left Hand of Darkness"])
check("all offers meet guardrail", all(r["status"] == "approved" and r["margin_percent"] >= Decimal("20.00") for r in offers))
print()

print("=" * 60)
print("TASK 3 - check sale prices and savings")
print("=" * 60)
dune = next(row for row in offers if row["title"] == "Dune")
kindred = next(row for row in offers if row["title"] == "Kindred")
print("Dune discounted price -> ${0}".format(dune["sale_price"]))
print("Dune savings -> ${0}".format(dune["savings"]))
print("Kindred gross profit per copy -> ${0}".format(kindred["gross_profit"]))
check("discount arithmetic", dune["sale_price"] == Decimal("12.00")
      and dune["savings"] == Decimal("4.00") and dune["margin_percent"] == Decimal("33.33"))
check("profit arithmetic", kindred["gross_profit"] == Decimal("2.40"))
print()

print("=" * 60)
print("TASK 4 - reject unsafe offers")
print("=" * 60)
errors = []
for title, rate in (("Dune", 60), ("The Left Hand of Darkness", 40), ("Unknown", 10), ("Kindred", 100)):
    try:
        planner.offer(title, rate)
    except DiscountError as error:
        errors.append(str(error))
    else:
        errors.append("accepted")
print("below cost ->", errors[0])
print("below minimum margin ->", errors[1])
print("unknown title ->", errors[2])
print("invalid discount percent ->", errors[3])
check("unsafe offers blocked", errors == [
    "discount would price below unit cost",
    "discount would fall below minimum gross margin",
    "unknown book title",
    "discount percent must be from 0 up to but not including 100",
])
print()

print("=" * 60)
print("TASK 5 - export the campaign")
print("=" * 60)
fields = export_campaign(REPORT, offers)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("approved offer rows ->", len(report_text.splitlines()) - 1)
print("top offer row ->", report_text.splitlines()[1])
check("CSV preserves offers", len(report_text.splitlines()) == len(offers) + 1
      and report_text.splitlines()[1].startswith("Kindred,6.00,12.00,30.00,8.40"))
check("CSV includes guardrail fields", "margin_percent" in fields and "minimum_margin_percent" in fields)
print()

print("=" * 60)
print("TASK 6 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary campaign report removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
