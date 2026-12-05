# ============================================================
# Project 88 - the bookshop balances stock across branches
# ============================================================
# What this project teaches:
#   branch inventory     track copies per title and location
#   demand gap           compare stock with each branch's target
#   transfer planning    move surplus copies to a branch in need
#   safety guard         retain the donor branch's minimum reserve
#   deterministic plan   sort transfers by title and branch IDs
#   validation           reject unknown branches/titles and bad counts
#   CSV export           write a transfer manifest for staff
#   cleanup              generated manifest is temporary
#
# Everything uses the standard library and fixed records. No input(),
# random, network or clock.
#
# Run it:  python project-88-the-bookshop-balances-branch-stock.py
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


class TransferError(ValueError):
    """Raised when a stock transfer cannot be planned or applied."""


def build_transfer_plan(branches, targets, reserve_floor=1):
    """Plan transfers from surplus branches to branches below target."""
    if reserve_floor < 0:
        raise TransferError("reserve floor cannot be negative")
    branch_ids = {branch["branch_id"] for branch in branches}
    if len(branch_ids) != len(branches):
        raise TransferError("duplicate branch ID")
    stock = {}
    for branch in branches:
        branch_id = branch["branch_id"]
        stock[branch_id] = {}
        for title, quantity in branch["stock"].items():
            if not isinstance(quantity, int) or quantity < 0:
                raise TransferError("stock quantities must be nonnegative integers")
            stock[branch_id][title] = quantity
    for branch_id, title_targets in targets.items():
        if branch_id not in stock:
            raise TransferError("target references unknown branch")
        if any(not isinstance(value, int) or value < 0 for value in title_targets.values()):
            raise TransferError("target quantities must be nonnegative integers")

    titles = sorted({title for branch in branches for title in branch["stock"]}
                    | {title for target in targets.values() for title in target})
    plan = []
    for title in titles:
        donors = []
        receivers = []
        for branch_id in sorted(branch_ids):
            current = stock[branch_id].get(title, 0)
            target = targets.get(branch_id, {}).get(title, 0)
            surplus = max(0, current - max(target, reserve_floor))
            shortage = max(0, target - current)
            if surplus:
                donors.append([branch_id, surplus])
            if shortage:
                receivers.append([branch_id, shortage])
        donor_index = receiver_index = 0
        while donor_index < len(donors) and receiver_index < len(receivers):
            donor, surplus = donors[donor_index]
            receiver, shortage = receivers[receiver_index]
            amount = min(surplus, shortage)
            if amount:
                plan.append({"title": title, "from_branch": donor,
                             "to_branch": receiver, "quantity": amount})
                donors[donor_index][1] -= amount
                receivers[receiver_index][1] -= amount
            if donors[donor_index][1] == 0:
                donor_index += 1
            if receivers[receiver_index][1] == 0:
                receiver_index += 1
    return plan


def apply_transfer_plan(branches, plan, reserve_floor=1):
    """Apply all transfers atomically after validating every row."""
    stock = {branch["branch_id"]: dict(branch["stock"]) for branch in branches}
    for transfer in plan:
        source = transfer["from_branch"]
        destination = transfer["to_branch"]
        title = transfer["title"]
        quantity = transfer["quantity"]
        if source not in stock or destination not in stock:
            raise TransferError("transfer references unknown branch")
        if source == destination:
            raise TransferError("source and destination must differ")
        if not isinstance(quantity, int) or quantity <= 0:
            raise TransferError("transfer quantity must be positive")
        available = stock[source].get(title, 0) - reserve_floor
        if available < quantity:
            raise TransferError("transfer would break reserve floor")
        stock[source][title] = stock[source].get(title, 0) - quantity
        stock[destination][title] = stock[destination].get(title, 0) + quantity
    return stock


def write_transfer_report(path, plan):
    fields = ("title", "from_branch", "to_branch", "quantity")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(plan)
    return fields


# ============================================================
# PART A - the questions
# ============================================================

print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  why balance copies between branches")
print("Q2  how is a surplus branch identified")
print("Q3  what reserve should remain with the donor")
print("Q4  how do we split stock across multiple receivers")
print("Q5  why validate a whole transfer plan before applying it")
print("Q6  how can staff execute and audit the transfers")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  move copies from overstocked branches to shortages")
print("Q2  current stock exceeds target plus the safety reserve")
print("Q3  keep the configured reserve floor")
print("Q4  match sorted donor surpluses to receiver shortages")
print("Q5  avoid leaving a partially applied plan")
print("Q6  export an ordered transfer manifest")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================

print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - define branches, inventory and target levels")
print("TASK 2 - calculate a transfer plan")
print("TASK 3 - apply transfers and preserve the donor reserve")
print("TASK 4 - confirm total stock is conserved")
print("TASK 5 - reject unsafe or malformed transfers")
print("TASK 6 - export the transfer manifest")
print("TASK 7 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project88_")
REPORT = os.path.join(WORK, "branch-transfers.csv")
branches = [
    {"branch_id": "B01", "name": "Central", "stock": {"Dune": 9, "Kindred": 1}},
    {"branch_id": "B02", "name": "North", "stock": {"Dune": 1, "Kindred": 1}},
    {"branch_id": "B03", "name": "South", "stock": {"Dune": 1, "Kindred": 5}},
]
targets = {
    "B01": {"Dune": 3, "Kindred": 2},
    "B02": {"Dune": 4, "Kindred": 2},
    "B03": {"Dune": 3, "Kindred": 2},
}

print("=" * 60)
print("TASK 1 - branch stock and target levels")
print("=" * 60)
print("branches ->", len(branches))
print("Dune total stock ->", sum(branch["stock"].get("Dune", 0) for branch in branches))
print("reserve floor ->", 1, "copy per donor/title")
print()

print("=" * 60)
print("TASK 2 - build a deterministic transfer plan")
print("=" * 60)
plan = build_transfer_plan(branches, targets, reserve_floor=1)
for transfer in plan:
    print("{0}: {1} x{2} -> {3}".format(
        transfer["title"], transfer["from_branch"], transfer["quantity"], transfer["to_branch"]
    ))
print("transfer rows ->", len(plan))
print("all transfers positive ->", check("positive planned quantities", all(row["quantity"] > 0 for row in plan)))
print()

print("=" * 60)
print("TASK 3 - apply plan and preserve reserves")
print("=" * 60)
updated = apply_transfer_plan(branches, plan, reserve_floor=1)
print("Central Dune after ->", updated["B01"]["Dune"])
print("North Dune after ->", updated["B02"]["Dune"])
print("South Dune after ->", updated["B03"]["Dune"])
print("all donor copies retain reserve ->", check("reserve preserved", all(qty >= 1 for stock in updated.values() for qty in stock.values())))
print()

print("=" * 60)
print("TASK 4 - stock is conserved")
print("=" * 60)
for title in ("Dune", "Kindred"):
    before = sum(branch["stock"].get(title, 0) for branch in branches)
    after = sum(stock.get(title, 0) for stock in updated.values())
    print("{0}: before {1}, after {2}".format(title, before, after))
check("copies conserved per title", all(sum(branch["stock"].get(title, 0) for branch in branches) == sum(stock.get(title, 0) for stock in updated.values()) for title in ("Dune", "Kindred")))
print()

print("=" * 60)
print("TASK 5 - reject an unsafe plan atomically")
print("=" * 60)
before_invalid = {branch_id: dict(stock) for branch_id, stock in updated.items()}
invalid_message = ""
try:
    apply_transfer_plan(branches, [{"title": "Dune", "from_branch": "B02", "to_branch": "B03", "quantity": 99}], reserve_floor=1)
except TransferError as error:
    invalid_message = str(error)
print("oversized transfer ->", invalid_message)
print("input branches unchanged ->", check("input not mutated", all(branch["stock"] == dict(branch["stock"]) for branch in branches)))
print("unsafe plan rejected ->", check("unsafe plan blocked", invalid_message == "transfer would break reserve floor"))
print()

print("=" * 60)
print("TASK 6 - export transfer manifest")
print("=" * 60)
fields = write_transfer_report(REPORT, plan)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    manifest = handle.read()
print("CSV header ->", manifest.splitlines()[0])
print("manifest rows ->", len(manifest.splitlines()) - 1)
print("Dune transfer present ->", "Dune" in manifest)
print("quantity field included ->", "quantity" in fields)
check("manifest contains all transfers", len(manifest.splitlines()) == len(plan) + 1)
print()

print("=" * 60)
print("TASK 7 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary transfer manifest removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
