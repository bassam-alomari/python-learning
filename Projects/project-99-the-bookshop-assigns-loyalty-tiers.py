# ============================================================
# Project 99 - the bookshop assigns loyalty membership tiers
# ============================================================
# What this project teaches:
#   activity metrics    count loans and spending per member
#   tier rules          map thresholds to named member levels
#   boundary handling  define inclusive thresholds explicitly
#   benefits            calculate a tier discount without floats
#   validation          reject missing, negative or non-finite data
#   stable reporting    export each member's tier and benefits
#   deterministic data fixed activity records
#   cleanup             generated report is temporary
#
# Everything uses the standard library. No input(), network, random or clock.
#
# Run it:  python project-99-the-bookshop-assigns-loyalty-tiers.py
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


class TierError(ValueError):
    """Raised when member activity cannot be classified."""


TIERS = (
    {"name": "Platinum", "minimum_spend": Decimal("200.00"), "discount": Decimal("0.10")},
    {"name": "Gold", "minimum_spend": Decimal("100.00"), "discount": Decimal("0.05")},
    {"name": "Silver", "minimum_spend": Decimal("40.00"), "discount": Decimal("0.02")},
    {"name": "Standard", "minimum_spend": Decimal("0.00"), "discount": Decimal("0.00")},
)


def classify_member(member):
    required = ("member_id", "name", "loans", "spend")
    missing = [field for field in required if field not in member]
    if missing:
        raise TierError("missing fields: " + ", ".join(missing))
    member_id = str(member["member_id"]).strip()
    name = " ".join(str(member["name"]).split())
    try:
        loans = int(member["loans"])
        spend = Decimal(str(member["spend"])).quantize(CENT, rounding=ROUND_HALF_UP)
    except (TypeError, ValueError, InvalidOperation):
        raise TierError("loans and spend must be numeric")
    if not member_id or not name:
        raise TierError("member ID and name are required")
    if loans < 0 or not spend.is_finite() or spend < 0:
        raise TierError("loans and spend cannot be negative")
    tier = next(item for item in TIERS if spend >= item["minimum_spend"])
    discount = tier["discount"]
    return {
        "member_id": member_id,
        "name": name,
        "loans": loans,
        "spend": spend,
        "tier": tier["name"],
        "discount_percent": int(discount * 100),
        "discount_value_on_50": (Decimal("50.00") * discount).quantize(CENT),
    }


def classify_all(members):
    """Classify all members and refuse duplicate IDs."""
    rows = [classify_member(member) for member in members]
    ids = [row["member_id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise TierError("duplicate member ID")
    return sorted(rows, key=lambda row: (-row["spend"], row["member_id"]))


def export_tiers(path, rows):
    fields = ("member_id", "name", "loans", "spend", "tier", "discount_percent", "discount_value_on_50")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            output = dict(row)
            output["spend"] = "{0:.2f}".format(row["spend"])
            output["discount_value_on_50"] = "{0:.2f}".format(row["discount_value_on_50"])
            writer.writerow(output)
    return fields


# ============================================================
# PART A - the questions
# ============================================================

print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  how can a loyalty program group members by activity")
print("Q2  why should tier boundaries be explicit")
print("Q3  what benefit can a tier provide")
print("Q4  how should equal-boundary values be handled")
print("Q5  how can staff identify top members")
print("Q6  what data errors should be rejected")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  aggregate their loan counts and purchase spend")
print("Q2  so a value belongs to exactly one tier")
print("Q3  apply a stated percentage discount")
print("Q4  thresholds are inclusive: spend >= minimum")
print("Q5  sort by spend, then member ID")
print("Q6  missing, duplicate and negative data")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================

print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - define named tiers and minimum spends")
print("TASK 2 - classify members at boundary values")
print("TASK 3 - calculate tier discount benefits")
print("TASK 4 - sort members by spend")
print("TASK 5 - reject duplicate and invalid member data")
print("TASK 6 - export the tier report to CSV")
print("TASK 7 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project99_")
REPORT = os.path.join(WORK, "loyalty-tiers.csv")
members = [
    {"member_id": "M001", "name": "Amina Saleh", "loans": 12, "spend": "245.50"},
    {"member_id": "M002", "name": "Omar Nasser", "loans": 7, "spend": "100.00"},
    {"member_id": "M003", "name": "Lina Haddad", "loans": 3, "spend": "39.99"},
    {"member_id": "M004", "name": "Samir Ali", "loans": 0, "spend": "0.00"},
    {"member_id": "M005", "name": "Nour Khalil", "loans": 5, "spend": "40.00"},
]

print("=" * 60)
print("TASK 1 - tier thresholds")
print("=" * 60)
print("tier order ->", " > ".join(tier["name"] for tier in TIERS))
print("minimum spends ->", ", ".join("{0}:{1:.2f}".format(t["name"], t["minimum_spend"]) for t in TIERS))
print("thresholds descending ->", all(TIERS[i]["minimum_spend"] >= TIERS[i + 1]["minimum_spend"] for i in range(len(TIERS) - 1)))
print()

print("=" * 60)
print("TASK 2 - classify members")
print("=" * 60)
rows = classify_all(members)
for row in rows:
    print("{0}: {1} ({2:.2f})".format(row["name"], row["tier"], row["spend"]))
print("boundary 100 tier ->", next(row["tier"] for row in rows if row["member_id"] == "M002"))
print("boundary 40 tier ->", next(row["tier"] for row in rows if row["member_id"] == "M005"))
check("inclusive thresholds", next(r["tier"] for r in rows if r["member_id"] == "M002") == "Gold" and next(r["tier"] for r in rows if r["member_id"] == "M005") == "Silver")
print()

print("=" * 60)
print("TASK 3 - discount benefits")
print("=" * 60)
for row in rows:
    print("{0}: {1}% -> ${2:.2f} off $50".format(row["name"], row["discount_percent"], row["discount_value_on_50"]))
print("Platinum discount correct ->", next(r["discount_value_on_50"] for r in rows if r["member_id"] == "M001") == Decimal("5.00"))
print()

print("=" * 60)
print("TASK 4 - ranking")
print("=" * 60)
print("highest-spend member ->", rows[0]["name"])
print("spend order descending ->", check("sorted by spend", all(rows[i]["spend"] >= rows[i + 1]["spend"] for i in range(len(rows) - 1))))
print()

print("=" * 60)
print("TASK 5 - reject invalid records")
print("=" * 60)
invalid_messages = []
for data in (
    members + [dict(members[0])],
    [{"member_id": "M099", "name": "Bad", "loans": -1, "spend": "10"}],
    [{"member_id": "M098", "name": "Bad", "loans": 1, "spend": "not-money"}],
):
    try:
        classify_all(data)
    except TierError as error:
        invalid_messages.append(str(error))
    else:
        invalid_messages.append("accepted")
print("invalid cases ->", invalid_messages)
check("invalid members rejected", all(message != "accepted" for message in invalid_messages))
print()

print("=" * 60)
print("TASK 6 - export loyalty tier report")
print("=" * 60)
fields = export_tiers(REPORT, rows)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("member rows ->", len(report_text.splitlines()) - 1)
print("Platinum exported ->", "Platinum" in report_text)
print("discount column included ->", "discount_percent" in fields)
check("all members exported", len(report_text.splitlines()) == len(members) + 1)
print()

print("=" * 60)
print("TASK 7 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary tier report removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
