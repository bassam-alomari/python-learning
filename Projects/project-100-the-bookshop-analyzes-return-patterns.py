# ============================================================
# Project 100 - the bookshop analyzes return patterns
# ============================================================
# What this project teaches:
#   return ledger       connect return rows to sold quantities
#   return rate         calculate returned / sold per title
#   reason analysis    group damage, wrong-item and unwanted reasons
#   risk flagging       identify titles above a return-rate threshold
#   validation          reject unknown titles, duplicate IDs and bad counts
#   stable reporting    sort titles and reason counts deterministically
#   CSV export          create a title-level return analysis
#   cleanup             generated reports are temporary
#
# All data is fixed and local. No input(), network, random or clock.
#
# Run it:  python project-100-the-bookshop-analyzes-return-patterns.py
# ============================================================

import csv
import os
import shutil
import tempfile

CHECKS = []
VALID_REASONS = {"damaged", "wrong item", "unwanted"}


def check(name, condition):
    """A claim this project is willing to be wrong about."""
    CHECKS.append((name, bool(condition)))
    return bool(condition)


class ReturnAnalysisError(ValueError):
    """Raised when sales/return data cannot be analyzed."""


def analyze_returns(sales, returns, high_rate=0.25):
    """Calculate title return rates and group reason counts."""
    sold = {}
    for row in sales:
        if not all(key in row for key in ("title", "quantity")):
            raise ReturnAnalysisError("sale row is missing fields")
        title = " ".join(str(row["title"]).split())
        quantity = row["quantity"]
        if not title or not isinstance(quantity, int) or quantity <= 0:
            raise ReturnAnalysisError("sale title/quantity is invalid")
        key = title.casefold()
        sold[key] = {"title": title, "quantity": sold.get(key, {}).get("quantity", 0) + quantity}

    reason_counts = {reason: 0 for reason in sorted(VALID_REASONS)}
    returned = {key: 0 for key in sold}
    seen_ids = set()
    for row in returns:
        if not all(key in row for key in ("return_id", "title", "quantity", "reason")):
            raise ReturnAnalysisError("return row is missing fields")
        return_id = row["return_id"]
        if return_id in seen_ids:
            raise ReturnAnalysisError("duplicate return ID")
        seen_ids.add(return_id)
        key = " ".join(str(row["title"]).split()).casefold()
        quantity = row["quantity"]
        reason = row["reason"]
        if key not in sold:
            raise ReturnAnalysisError("return references unknown title")
        if reason not in VALID_REASONS:
            raise ReturnAnalysisError("unknown return reason")
        if not isinstance(quantity, int) or quantity <= 0:
            raise ReturnAnalysisError("return quantity must be positive")
        returned[key] += quantity
        if returned[key] > sold[key]["quantity"]:
            raise ReturnAnalysisError("returned quantity exceeds sold quantity")
        reason_counts[reason] += quantity

    report = []
    for key in sorted(sold, key=lambda item: sold[item]["title"].casefold()):
        title = sold[key]["title"]
        sold_count = sold[key]["quantity"]
        return_count = returned[key]
        rate = round(return_count * 100 / sold_count, 1)
        report.append({
            "title": title,
            "sold": sold_count,
            "returned": return_count,
            "return_rate": rate,
            "risk": "review" if rate >= high_rate * 100 else "normal",
        })
    return report, reason_counts


def write_return_analysis(path, rows):
    fields = ("title", "sold", "returned", "return_rate", "risk")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return fields


# ============================================================
# PART A - the questions
# ============================================================

print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  how can we identify titles with many returns")
print("Q2  why compare returns with the number sold")
print("Q3  what can return reasons reveal")
print("Q4  how should an unusual return rate be flagged")
print("Q5  what data errors must be rejected")
print("Q6  how can results be saved for review")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  calculate a per-title return rate")
print("Q2  a raw count ignores sales volume")
print("Q3  damage, wrong item and preference patterns")
print("Q4  compare the rate with a stated threshold")
print("Q5  duplicate IDs, unknown titles, invalid reasons and impossible counts")
print("Q6  export a sorted CSV report")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================

print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - prepare sold quantities by title")
print("TASK 2 - record return quantities and reasons")
print("TASK 3 - calculate title-level rates and risk flags")
print("TASK 4 - summarize reasons by returned copy count")
print("TASK 5 - reject inconsistent return histories")
print("TASK 6 - export the analysis CSV")
print("TASK 7 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project100_")
REPORT = os.path.join(WORK, "return-patterns.csv")
sales = [
    {"title": "Dune", "quantity": 20},
    {"title": "Neuromancer", "quantity": 10},
    {"title": "Kindred", "quantity": 4},
]
returns = [
    {"return_id": "RT01", "title": "Dune", "quantity": 1, "reason": "damaged"},
    {"return_id": "RT02", "title": "Dune", "quantity": 1, "reason": "unwanted"},
    {"return_id": "RT03", "title": "Neuromancer", "quantity": 1, "reason": "wrong item"},
    {"return_id": "RT04", "title": "Kindred", "quantity": 2, "reason": "damaged"},
]

print("=" * 60)
print("TASK 1 - sold and returned quantities")
print("=" * 60)
print("sales titles ->", len(sales))
print("returns recorded ->", len(returns))
print("copies returned ->", sum(row["quantity"] for row in returns))
print()

print("=" * 60)
print("TASK 2 - return rate and risk flags")
print("=" * 60)
analysis, reasons = analyze_returns(sales, returns, high_rate=0.25)
for row in analysis:
    print("{0}: {1}/{2}, {3:.1f}%, {4}".format(
        row["title"], row["returned"], row["sold"], row["return_rate"], row["risk"]
    ))
kindred = next(row for row in analysis if row["title"] == "Kindred")
print("Kindred rate ->", kindred["return_rate"], "%")
print("Kindred flagged ->", kindred["risk"])
check("high return-rate title flagged", kindred["return_rate"] == 50.0 and kindred["risk"] == "review")
print()

print("=" * 60)
print("TASK 3 - analyze return reasons")
print("=" * 60)
for reason, count in sorted(reasons.items()):
    print("{0} -> {1}".format(reason, count))
print("most common reason ->", max(reasons, key=lambda reason: (reasons[reason], reason)))
check("reason totals equal returned copies", sum(reasons.values()) == 5)
print()

print("=" * 60)
print("TASK 4 - invalid return data is rejected")
print("=" * 60)
invalid_histories = [
    returns + [dict(returns[0])],
    returns + [{"return_id": "RT99", "title": "Unknown", "quantity": 1, "reason": "damaged"}],
    returns + [{"return_id": "RT98", "title": "Dune", "quantity": 99, "reason": "damaged"}],
]
errors = []
for history in invalid_histories:
    try:
        analyze_returns(sales, history)
    except ReturnAnalysisError as error:
        errors.append(str(error))
    else:
        errors.append("accepted")
print("validation outcomes ->", errors)
check("bad return histories rejected", all(error != "accepted" for error in errors))
print()

print("=" * 60)
print("TASK 5 - export pattern report")
print("=" * 60)
fields = write_return_analysis(REPORT, analysis)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("title rows ->", len(report_text.splitlines()) - 1)
print("review flag exported ->", "review" in report_text)
print("return-rate field ->", "return_rate" in fields)
check("all title rows exported", len(report_text.splitlines()) == len(analysis) + 1)
print()

print("=" * 60)
print("TASK 6 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary return analysis removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
