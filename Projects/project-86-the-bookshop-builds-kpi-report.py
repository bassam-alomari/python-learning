# ============================================================
# Project 86 - the bookshop builds a small KPI dashboard report
# ============================================================
# What this project teaches:
#   metric composition   combine borrowing, stock and event data
#   inventory turnover   checkouts divided by average stock
#   event fill rate      checked-in guests divided by capacity
#   date-window totals   compare activity in explicit periods
#   zero guards           avoid division-by-zero in ratios
#   CSV export            create a compact KPI report
#   validation            reject inconsistent counts and negatives
#   deterministic         fixed fixtures; no input, clock or network
#
# Run it:  python project-86-the-bookshop-builds-kpi-report.py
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


class KPIError(ValueError):
    """Raised when KPI inputs are inconsistent."""


def safe_ratio(numerator, denominator):
    """Return a percentage, or None when denominator is zero."""
    if denominator == 0:
        return None
    return round(numerator * 100 / denominator, 1)


def build_kpis(stock, checkouts, event):
    """Combine small data sets into named KPI rows."""
    required_stock = ("opening_units", "closing_units")
    if any(key not in stock for key in required_stock):
        raise KPIError("stock metrics missing fields")
    if any(not isinstance(stock[key], int) or stock[key] < 0 for key in required_stock):
        raise KPIError("stock counts must be nonnegative integers")
    if not isinstance(checkouts, list) or any(not isinstance(n, int) or n < 0 for n in checkouts):
        raise KPIError("checkout counts must be nonnegative integers")
    if len(checkouts) == 0:
        raise KPIError("at least one reporting period is required")

    capacity = event.get("capacity")
    registered = event.get("registered")
    attended = event.get("attended")
    if not all(isinstance(value, int) and value >= 0 for value in (capacity, registered, attended)):
        raise KPIError("event counts must be nonnegative integers")
    if capacity == 0 or registered > capacity or attended > registered:
        raise KPIError("event counts are inconsistent")

    average_stock = (stock["opening_units"] + stock["closing_units"]) / 2
    turnover = round(sum(checkouts) / average_stock, 2) if average_stock else None
    return [
        {"metric": "checkout_total", "value": sum(checkouts), "unit": "loans"},
        {"metric": "period_count", "value": len(checkouts), "unit": "periods"},
        {"metric": "inventory_turnover", "value": turnover if turnover is not None else "n/a", "unit": "times"},
        {"metric": "event_registration_rate", "value": safe_ratio(registered, capacity), "unit": "percent"},
        {"metric": "event_attendance_rate", "value": safe_ratio(attended, registered), "unit": "percent"},
    ]


def write_kpi_report(path, metrics):
    fields = ("metric", "value", "unit")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(metrics)
    return fields


# ============================================================
# PART A - the questions
# ============================================================

print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  what is a KPI")
print("Q2  how can separate reports be summarized together")
print("Q3  what does inventory turnover estimate")
print("Q4  how do event capacity and attendance become rates")
print("Q5  what should happen when a denominator is zero")
print("Q6  why validate dashboard inputs")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  a key performance indicator")
print("Q2  calculate named metrics from the source totals")
print("Q3  how often average stock turns over during the period")
print("Q4  divide registered/attended counts by their baselines")
print("Q5  return n/a rather than divide by zero")
print("Q6  inconsistent data makes the dashboard misleading")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================

print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - prepare stock, checkout and event fixtures")
print("TASK 2 - calculate combined KPIs")
print("TASK 3 - handle zero inventory safely")
print("TASK 4 - reject inconsistent event counts")
print("TASK 5 - export a concise KPI CSV")
print("TASK 6 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project86_")
REPORT = os.path.join(WORK, "bookshop-kpis.csv")
stock = {"opening_units": 80, "closing_units": 60}
checkouts = [32, 28, 40]
event = {"capacity": 50, "registered": 40, "attended": 34}

print("=" * 60)
print("TASK 1 - source data")
print("=" * 60)
print("checkout periods ->", len(checkouts))
print("opening/closing units ->", stock["opening_units"], "/", stock["closing_units"])
print("event registered/attended ->", event["registered"], "/", event["attended"])
print()

print("=" * 60)
print("TASK 2 - combined KPI values")
print("=" * 60)
metrics = build_kpis(stock, checkouts, event)
metric_map = {row["metric"]: row for row in metrics}
for row in metrics:
    print("{0} -> {1} {2}".format(row["metric"], row["value"], row["unit"]))
print("turnover calculation correct ->", check("turnover math", metric_map["inventory_turnover"]["value"] == 1.43))
print("event rates correct ->", check("event rates", metric_map["event_registration_rate"]["value"] == 80.0 and metric_map["event_attendance_rate"]["value"] == 85.0))
print()

print("=" * 60)
print("TASK 3 - zero denominators")
print("=" * 60)
zero_metrics = build_kpis({"opening_units": 0, "closing_units": 0}, [0],
                          {"capacity": 10, "registered": 0, "attended": 0})
zero_map = {row["metric"]: row for row in zero_metrics}
print("zero-stock turnover ->", zero_map["inventory_turnover"]["value"])
print("zero-registration attendance ->", zero_map["event_attendance_rate"]["value"])
print("zero cases handled safely ->", check("zero guards", zero_map["inventory_turnover"]["value"] == "n/a" and zero_map["event_attendance_rate"]["value"] is None))
print()

print("=" * 60)
print("TASK 4 - reject inconsistent inputs")
print("=" * 60)
try:
    build_kpis(stock, checkouts, {"capacity": 5, "registered": 6, "attended": 2})
except KPIError as error:
    capacity_error = str(error)
else:
    capacity_error = "accepted"
try:
    build_kpis({"opening_units": -1, "closing_units": 5}, [1], event)
except KPIError as error:
    stock_error = str(error)
else:
    stock_error = "accepted"
print("over-capacity event ->", capacity_error)
print("negative stock ->", stock_error)
print("both invalid datasets refused ->", check("input validation", capacity_error != "accepted" and stock_error != "accepted"))
print()

print("=" * 60)
print("TASK 5 - export KPI dashboard data")
print("=" * 60)
fields = write_kpi_report(REPORT, metrics)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("metric rows ->", len(report_text.splitlines()) - 1)
print("turnover exported ->", "inventory_turnover" in report_text)
print("unit column included ->", "unit" in fields)
check("all KPI rows exported", len(report_text.splitlines()) == len(metrics) + 1)
print()

print("=" * 60)
print("TASK 6 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary KPI report removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
