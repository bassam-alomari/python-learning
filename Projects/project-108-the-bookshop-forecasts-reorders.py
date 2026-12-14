# ============================================================
# Project 108 - the bookshop forecasts demand and reorder points
# ============================================================
# What this project teaches:
#   rolling demand         calculate average weekly sales
#   lead-time coverage     estimate stock needed before delivery
#   safety stock           buffer uncertainty with an explicit rule
#   reorder point           combine lead-time demand and safety units
#   order sizing           restock to a declared target cover
#   explanations            show why each title needs attention
#   CSV export              save a deterministic replenishment plan
#   validation              reject invalid histories and stock values
#
# All fixtures are fixed. No input(), random, network or clock.
#
# Run it:  python project-108-the-bookshop-forecasts-reorders.py
# ============================================================

import csv
import os
import shutil
import tempfile
from decimal import Decimal, InvalidOperation, ROUND_CEILING

CHECKS = []


def check(name, condition):
    """A claim this project is willing to be wrong about."""
    CHECKS.append((name, bool(condition)))
    return bool(condition)


class ForecastError(ValueError):
    """Raised when demand or inventory data are invalid."""


def positive_number(value, label, allow_zero=False):
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ForecastError(label + " must be numeric")
    if not result.is_finite() or result < 0 or (not allow_zero and result == 0):
        qualifier = "non-negative" if allow_zero else "positive"
        raise ForecastError(label + " must be a finite " + qualifier + " number")
    return result


class ReorderPlanner:
    """Recommend order quantities from recent demand and replenishment lead time."""

    def __init__(self, products, lead_time_weeks, safety_weeks, target_cover_weeks):
        self.lead_time = positive_number(lead_time_weeks, "lead time")
        self.safety_weeks = positive_number(safety_weeks, "safety weeks", allow_zero=True)
        self.target_cover = positive_number(target_cover_weeks, "target cover")
        if self.target_cover < self.lead_time + self.safety_weeks:
            raise ForecastError("target cover must cover lead time and safety weeks")
        if not products:
            raise ForecastError("product list cannot be empty")
        self.products = []
        seen = set()
        for product in products:
            title = str(product.get("title", "")).strip()
            key = title.casefold()
            if not title or key in seen:
                raise ForecastError("product titles must be unique and non-empty")
            seen.add(key)
            stock = product.get("stock")
            if type(stock) is not int or stock < 0:
                raise ForecastError("stock must be a non-negative integer")
            sales = product.get("weekly_sales")
            if not isinstance(sales, (list, tuple)) or not sales:
                raise ForecastError("weekly sales history cannot be empty")
            history = [positive_number(value, "weekly sales", allow_zero=True) for value in sales]
            self.products.append({"title": title, "stock": stock, "weekly_sales": history})

    def plan(self):
        recommendations = []
        for product in self.products:
            history = product["weekly_sales"]
            average = sum(history, Decimal("0")) / Decimal(len(history))
            lead_demand = average * self.lead_time
            safety_units = average * self.safety_weeks
            reorder_point = int((lead_demand + safety_units).to_integral_value(rounding=ROUND_CEILING))
            target_stock = int((average * self.target_cover).to_integral_value(rounding=ROUND_CEILING))
            order_qty = max(0, target_stock - product["stock"]) if product["stock"] <= reorder_point else 0
            if order_qty:
                reason = "at or below reorder point"
            elif average == 0:
                reason = "no recent demand"
            else:
                reason = "stock above reorder point"
            recommendations.append({
                "title": product["title"],
                "stock": product["stock"],
                "weeks_observed": len(history),
                "average_weekly_sales": average.quantize(Decimal("0.01")),
                "lead_time_weeks": self.lead_time,
                "lead_time_demand": lead_demand.quantize(Decimal("0.01")),
                "safety_stock": int(safety_units.to_integral_value(rounding=ROUND_CEILING)),
                "reorder_point": reorder_point,
                "target_stock": target_stock,
                "order_quantity": order_qty,
                "reason": reason,
            })
        return sorted(recommendations, key=lambda row: (row["order_quantity"] == 0,
                                                        -row["order_quantity"], row["title"].casefold()))


def export_plan(path, rows):
    fields = ("title", "stock", "weeks_observed", "average_weekly_sales", "lead_time_weeks",
              "lead_time_demand", "safety_stock", "reorder_point", "target_stock",
              "order_quantity", "reason")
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
print("Q1  how can recent sales become an estimate of weekly demand")
print("Q2  how much stock is needed while a supplier order is in transit")
print("Q3  why keep extra units beyond average lead-time demand")
print("Q4  when should a title be reordered")
print("Q5  how large should a replenishment order be")
print("Q6  how can a staff member understand each recommendation")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  use the mean of a fixed recent sales history")
print("Q2  average weekly demand multiplied by lead time")
print("Q3  safety stock provides a declared uncertainty buffer")
print("Q4  when on-hand stock reaches the reorder point")
print("Q5  replenish up to the target stock level")
print("Q6  include calculations, thresholds and a plain-language reason")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================
print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - define weekly sales history and current stock")
print("TASK 2 - calculate average demand and reorder point")
print("TASK 3 - create and rank order recommendations")
print("TASK 4 - reject invalid history, stock and planning settings")
print("TASK 5 - export the replenishment plan")
print("TASK 6 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project108_")
REPORT = os.path.join(WORK, "replenishment-plan.csv")
products = [
    {"title": "Dune", "weekly_sales": [8, 10, 9, 11], "stock": 20},
    {"title": "Kindred", "weekly_sales": [5, 4, 6, 5], "stock": 8},
    {"title": "The Left Hand of Darkness", "weekly_sales": [3, 2, 4, 3], "stock": 30},
    {"title": "A Wizard of Earthsea", "weekly_sales": [0, 0, 0, 0], "stock": 0},
]
planner = ReorderPlanner(products, lead_time_weeks=2, safety_weeks=1, target_cover_weeks=4)
rows = planner.plan()

print("=" * 60)
print("TASK 1 - recent sales and inventory")
print("=" * 60)
print("titles ->", len(products))
print("observed weeks ->", len(products[0]["weekly_sales"]))
print("lead time ->", planner.lead_time, "weeks")
print("safety buffer ->", planner.safety_weeks, "weeks")
print("target cover ->", planner.target_cover, "weeks")
print()

print("=" * 60)
print("TASK 2 - demand and reorder thresholds")
print("=" * 60)
for row in sorted(rows, key=lambda item: item["title"].casefold()):
    print("{0} -> average {1}/week; lead demand {2}; safety {3}; reorder at {4}".format(
        row["title"], row["average_weekly_sales"], row["lead_time_demand"],
        row["safety_stock"], row["reorder_point"]))
dune = next(row for row in rows if row["title"] == "Dune")
check("Dune demand and point", dune["average_weekly_sales"] == Decimal("9.50")
      and dune["lead_time_demand"] == Decimal("19.00") and dune["reorder_point"] == 29)
print()

print("=" * 60)
print("TASK 3 - recommended order quantities")
print("=" * 60)
for row in rows:
    print("{0} -> order {1}; stock {2}; target {3}; {4}".format(
        row["title"], row["order_quantity"], row["stock"], row["target_stock"], row["reason"]))
orders = {row["title"]: row["order_quantity"] for row in rows}
check("correct replenishment quantities", orders == {
    "Dune": 18, "Kindred": 12, "The Left Hand of Darkness": 0, "A Wizard of Earthsea": 0})
check("reorder recommendations ranked first", [r["title"] for r in rows][:2] == ["Dune", "Kindred"])
check("zero demand does not create order", next(r for r in rows if r["title"] == "A Wizard of Earthsea")["reason"] == "no recent demand")
print()

print("=" * 60)
print("TASK 4 - reject invalid planning data")
print("=" * 60)
errors = []
invalid_cases = [
    (products, 2, 0, 1),
    ([{"title": "Bad stock", "weekly_sales": [1], "stock": -1}], 1, 0, 2),
    ([{"title": "Bad demand", "weekly_sales": ["NaN"], "stock": 2}], 1, 0, 2),
    ([{"title": "Duplicate", "weekly_sales": [1], "stock": 1},
      {"title": "duplicate", "weekly_sales": [1], "stock": 1}], 1, 0, 2),
]
for items, lead, safety, cover in invalid_cases:
    try:
        ReorderPlanner(items, lead, safety, cover)
    except ForecastError as error:
        errors.append(str(error))
    else:
        errors.append("accepted")
print("insufficient target cover ->", errors[0])
print("negative stock ->", errors[1])
print("non-finite demand ->", errors[2])
print("duplicate titles ->", errors[3])
check("invalid inputs rejected", errors == [
    "target cover must cover lead time and safety weeks",
    "stock must be a non-negative integer",
    "weekly sales must be a finite non-negative number",
    "product titles must be unique and non-empty",
])
print()

print("=" * 60)
print("TASK 5 - export the replenishment plan")
print("=" * 60)
fields = export_plan(REPORT, rows)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("CSV product rows ->", len(report_text.splitlines()) - 1)
print("first recommendation ->", report_text.splitlines()[1])
check("CSV row count and first recommendation", len(report_text.splitlines()) == len(rows) + 1
      and report_text.splitlines()[1].startswith("Dune,20,4,9.50"))
check("report includes reorder explanation", "reorder_point" in fields and "reason" in fields)
print()

print("=" * 60)
print("TASK 6 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary replenishment plan removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
