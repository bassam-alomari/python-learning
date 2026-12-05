# ============================================================
# Project 87 - the bookshop prioritizes acquisitions by value
# ============================================================
# What this project teaches:
#   demand score       combine member votes and borrowing interest
#   unit economics     estimate per-copy margin from cost and price
#   budget planning    choose a portfolio under a fixed budget
#   greedy selection   rank by a transparent value/cost heuristic
#   reason codes       explain why each title was selected or skipped
#   validation         reject invalid costs, votes and duplicate titles
#   CSV report         export ranking and purchase decisions
#   deterministic      fixed inputs; no random, network or clock
#
# This follows project 83's acquisition requests and project 86's KPIs.
# The greedy plan is intentionally explainable; it is not a general
# proof of a globally optimal knapsack solution.
#
# Run it:  python project-87-the-bookshop-prioritizes-acquisitions.py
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


class AcquisitionPlanError(ValueError):
    """Raised when acquisition planning data is invalid."""


def validate_candidate(candidate):
    required = ("title", "author", "votes", "checkouts", "cost", "price")
    missing = [field for field in required if field not in candidate]
    if missing:
        raise AcquisitionPlanError("missing fields: " + ", ".join(missing))
    title = str(candidate["title"]).strip()
    author = str(candidate["author"]).strip()
    if not title or not author:
        raise AcquisitionPlanError("title and author are required")
    try:
        votes = int(candidate["votes"])
        checkouts = int(candidate["checkouts"])
        cost = Decimal(str(candidate["cost"])).quantize(CENT, rounding=ROUND_HALF_UP)
        price = Decimal(str(candidate["price"])).quantize(CENT, rounding=ROUND_HALF_UP)
    except (TypeError, ValueError, InvalidOperation):
        raise AcquisitionPlanError("votes, checkouts, cost and price must be numeric")
    if votes < 0 or checkouts < 0 or cost < 0 or price < 0:
        raise AcquisitionPlanError("candidate values cannot be negative")
    demand = votes * 2 + checkouts
    margin = price - cost
    score = demand + max(0, int(margin * 2))
    if cost == 0:
        efficiency = Decimal(score)
    else:
        efficiency = (Decimal(score) / cost).quantize(Decimal("0.0001"))
    return {
        "title": title,
        "author": author,
        "votes": votes,
        "checkouts": checkouts,
        "cost": cost,
        "price": price,
        "demand_score": score,
        "unit_margin": margin,
        "value_per_cost": efficiency,
    }


def rank_candidates(candidates):
    normalized = [validate_candidate(row) for row in candidates]
    folded = [row["title"].casefold() for row in normalized]
    if len(folded) != len(set(folded)):
        raise AcquisitionPlanError("duplicate candidate title")
    return sorted(normalized,
                  key=lambda row: (-row["value_per_cost"], -row["demand_score"], row["title"].casefold()))


def plan_budget(ranked, budget):
    remaining = Decimal(str(budget)).quantize(CENT, rounding=ROUND_HALF_UP)
    if remaining < 0:
        raise AcquisitionPlanError("budget cannot be negative")
    selected = []
    decisions = []
    for row in ranked:
        if row["cost"] <= remaining:
            selected.append(row)
            remaining -= row["cost"]
            reason = "fits remaining budget"
        else:
            reason = "over remaining budget"
        decisions.append({**row, "decision": "selected" if row in selected else "skipped",
                          "reason": reason, "budget_after": remaining})
    return selected, remaining, decisions


def export_plan(path, decisions):
    fields = ("title", "author", "votes", "checkouts", "cost", "price",
              "demand_score", "unit_margin", "value_per_cost", "decision", "reason", "budget_after")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in decisions:
            output = dict(row)
            for key in ("cost", "price", "unit_margin", "budget_after"):
                output[key] = "{0:.2f}".format(row[key])
            output["value_per_cost"] = "{0:.4f}".format(row["value_per_cost"])
            writer.writerow(output)
    return fields


# ============================================================
# PART A - the questions
# ============================================================

print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  how can acquisition demand combine votes and borrowing")
print("Q2  why compare demand with unit cost")
print("Q3  how can a fixed budget guide selection")
print("Q4  why record a reason for skipped titles")
print("Q5  is a greedy ranking guaranteed globally optimal")
print("Q6  how can members review the purchase decision")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  use an explicit demand score from votes and checkouts")
print("Q2  the same budget buys different amounts of different titles")
print("Q3  select ranked candidates while funds remain")
print("Q4  transparent decisions help review and adjust the plan")
print("Q5  no; the simple heuristic is understandable, not an optimizer proof")
print("Q6  export scores, costs, choices and reasons")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================

print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - combine votes and checkouts into demand")
print("TASK 2 - calculate unit margin and value-per-cost")
print("TASK 3 - rank acquisition candidates deterministically")
print("TASK 4 - choose candidates within the purchasing budget")
print("TASK 5 - explain selected and skipped decisions")
print("TASK 6 - reject duplicate or invalid candidates")
print("TASK 7 - export the acquisition plan")
print("TASK 8 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project87_")
REPORT = os.path.join(WORK, "acquisition-plan.csv")
candidates = [
    {"title": "Dune Companion", "author": "M. Reed", "votes": 8, "checkouts": 12, "cost": "14.00", "price": "24.00"},
    {"title": "Python Patterns", "author": "J. Vale", "votes": 5, "checkouts": 20, "cost": "10.00", "price": "18.00"},
    {"title": "Quiet Gardens", "author": "L. Moss", "votes": 3, "checkouts": 4, "cost": "6.00", "price": "11.00"},
    {"title": "Rare Atlas", "author": "A. North", "votes": 2, "checkouts": 1, "cost": "40.00", "price": "55.00"},
]

print("=" * 60)
print("TASK 1 - demand inputs")
print("=" * 60)
print("candidates ->", len(candidates))
print("total member votes ->", sum(row["votes"] for row in candidates))
print("total historical checkouts ->", sum(row["checkouts"] for row in candidates))
print()

print("=" * 60)
print("TASK 2 - score candidates")
print("=" * 60)
ranked = rank_candidates(candidates)
for row in ranked:
    print("{0}: demand {1}, margin ${2:.2f}, value/cost {3:.4f}".format(
        row["title"], row["demand_score"], row["unit_margin"], row["value_per_cost"]
    ))
print("scores include votes and checkouts ->", check("demand formula", ranked[0]["demand_score"] == ranked[0]["votes"] * 2 + ranked[0]["checkouts"] + int(max(Decimal("0"), ranked[0]["unit_margin"]) * 2)))
print()

print("=" * 60)
print("TASK 3 - plan a fixed budget")
print("=" * 60)
selected, remaining, decisions = plan_budget(ranked, "30.00")
print("selected titles ->", ", ".join(row["title"] for row in selected))
print("purchase total -> ${0:.2f}".format(sum((row["cost"] for row in selected), Decimal("0.00"))))
print("remaining budget -> ${0:.2f}".format(remaining))
print("within budget ->", check("budget respected", sum((row["cost"] for row in selected), Decimal("0.00")) <= Decimal("30.00")))
print()

print("=" * 60)
print("TASK 4 - explain the decision")
print("=" * 60)
for row in decisions:
    print("{0}: {1} ({2})".format(row["title"], row["decision"], row["reason"]))
print("selected/skipped explained ->", check("decision reasons", all(row["reason"] for row in decisions)))
print("at least one skipped ->", check("budget constrains plan", any(row["decision"] == "skipped" for row in decisions)))
print()

print("=" * 60)
print("TASK 5 - reject invalid candidates")
print("=" * 60)
try:
    rank_candidates(candidates + [dict(candidates[0])])
except AcquisitionPlanError as error:
    duplicate_message = str(error)
else:
    duplicate_message = "accepted"
try:
    plan_budget(ranked, -1)
except AcquisitionPlanError as error:
    budget_message = str(error)
else:
    budget_message = "accepted"
print("duplicate title ->", duplicate_message)
print("negative budget ->", budget_message)
print("bad planning inputs refused ->", check("plan validation", duplicate_message == "duplicate candidate title" and budget_message == "budget cannot be negative"))
print()

print("=" * 60)
print("TASK 6 - export the plan")
print("=" * 60)
fields = export_plan(REPORT, decisions)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("candidate rows ->", len(report_text.splitlines()) - 1)
print("decision reason exported ->", "over remaining budget" in report_text or "fits remaining budget" in report_text)
print("unit margin exported ->", "unit_margin" in fields)
check("every candidate exported", len(report_text.splitlines()) == len(candidates) + 1)
print()

print("=" * 60)
print("TASK 7 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary acquisition plan removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
