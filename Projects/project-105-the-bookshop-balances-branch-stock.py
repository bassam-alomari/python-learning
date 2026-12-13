# ============================================================
# Project 105 - the bookshop balances stock between branches
# ============================================================
# What this project teaches:
#   stock balancing      compare each branch with its target
#   surplus and shortage calculate what can move and what is needed
#   greedy allocation    fill the biggest shortage from nearest surplus
#   conservation         transfers never create or lose copies
#   validation           reject unknown books and impossible transfers
#   audit trail          record each transfer and resulting stock
#   CSV export           save a deterministic transfer plan
#   cleanup              generated plan is temporary
#
# All fixtures are fixed. No input(), random, network or clock.
#
# Run it:  python project-105-the-bookshop-balances-branch-stock.py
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


class StockError(ValueError):
    """Raised when branch stock data or a transfer is invalid."""


class BranchNetwork:
    """Balance one title's stock against explicit per-branch targets."""

    def __init__(self, stock, targets):
        if set(stock) != set(targets) or not stock:
            raise StockError("stock and target branches must match")
        self.stock = {}
        self.targets = {}
        for branch in sorted(stock):
            if not branch.strip():
                raise StockError("branch name is required")
            count, target = stock[branch], targets[branch]
            if type(count) is not int or type(target) is not int or count < 0 or target < 0:
                raise StockError("stock and targets must be non-negative integers")
            self.stock[branch] = count
            self.targets[branch] = target
        self.initial_total = sum(self.stock.values())
        self.transfers = []

    def needs(self):
        return {branch: max(0, self.targets[branch] - self.stock[branch])
                for branch in self.stock}

    def surpluses(self):
        return {branch: max(0, self.stock[branch] - self.targets[branch])
                for branch in self.stock}

    def plan(self):
        """Move surplus to the largest shortage; ties use branch name."""
        needs = self.needs()
        surpluses = self.surpluses()
        donors = sorted((b for b in surpluses if surpluses[b]), key=lambda b: (-surpluses[b], b))
        receivers = sorted((b for b in needs if needs[b]), key=lambda b: (-needs[b], b))
        for receiver in receivers:
            for donor in donors:
                if needs[receiver] == 0:
                    break
                if surpluses[donor] == 0:
                    continue
                amount = min(needs[receiver], surpluses[donor])
                self.transfer(donor, receiver, amount)
                needs[receiver] -= amount
                surpluses[donor] -= amount
        return list(self.transfers)

    def transfer(self, donor, receiver, amount):
        if donor not in self.stock or receiver not in self.stock:
            raise StockError("unknown branch")
        if donor == receiver:
            raise StockError("source and destination must differ")
        if type(amount) is not int or amount <= 0:
            raise StockError("transfer amount must be a positive integer")
        if self.stock[donor] - amount < self.targets[donor]:
            raise StockError("transfer would take donor below target")
        if self.stock[receiver] + amount > self.targets[receiver]:
            raise StockError("transfer would exceed receiver target")
        self.stock[donor] -= amount
        self.stock[receiver] += amount
        row = {"transfer_id": "T{0:03d}".format(len(self.transfers) + 1),
               "from_branch": donor, "to_branch": receiver, "copies": amount,
               "donor_after": self.stock[donor], "receiver_after": self.stock[receiver]}
        self.transfers.append(row)
        return dict(row)

    def unmet_needs(self):
        return {branch: max(0, self.targets[branch] - self.stock[branch])
                for branch in self.stock if self.stock[branch] < self.targets[branch]}


def export_plan(path, rows):
    fields = ("transfer_id", "from_branch", "to_branch", "copies", "donor_after", "receiver_after")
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
print("Q1  what if one branch has too many copies and another has too few")
print("Q2  how do we decide what stock is available to transfer")
print("Q3  how can a plan stay within both branches' targets")
print("Q4  what proves that copies were not lost or created")
print("Q5  how can staff review every movement later")
print("Q6  what if network stock cannot meet all branch targets")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  calculate surpluses and shortages against targets")
print("Q2  transfer only copies above the donor target")
print("Q3  limit each movement to donor surplus and receiver need")
print("Q4  compare total copies before and after")
print("Q5  export an ordered transfer ledger")
print("Q6  report the remaining unmet need")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================
print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - define branch stock and target counts")
print("TASK 2 - calculate surpluses and shortages")
print("TASK 3 - generate deterministic transfers")
print("TASK 4 - verify conservation and target limits")
print("TASK 5 - reject unsafe transfer requests")
print("TASK 6 - export and inspect the audit CSV")
print("TASK 7 - report shortage that stock cannot fill")
print("TASK 8 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project105_")
REPORT = os.path.join(WORK, "branch-transfer-plan.csv")
network = BranchNetwork(
    {"Central": 12, "East": 1, "North": 7, "West": 0},
    {"Central": 5, "East": 5, "North": 5, "West": 5},
)

print("=" * 60)
print("TASK 1 - branch stock and targets")
print("=" * 60)
print("starting stock ->", network.stock)
print("branch targets ->", network.targets)
print("network copies ->", network.initial_total)
print()

print("=" * 60)
print("TASK 2 - calculate surplus and shortage")
print("=" * 60)
print("surpluses ->", network.surpluses())
print("shortages ->", network.needs())
check("surplus and shortage calculated", network.surpluses() == {"Central": 7, "East": 0, "North": 2, "West": 0}
      and network.needs() == {"Central": 0, "East": 4, "North": 0, "West": 5})
print()

print("=" * 60)
print("TASK 3 - generate transfer plan")
print("=" * 60)
rows = network.plan()
print("transfer count ->", len(rows))
print("transfers ->", [(r["from_branch"], r["to_branch"], r["copies"]) for r in rows])
print("remaining shortages ->", network.unmet_needs())
check("deterministic plan", [(r["from_branch"], r["to_branch"], r["copies"]) for r in rows]
      == [("Central", "West", 5), ("Central", "East", 2), ("North", "East", 2)])
check("all targets met when feasible", not network.unmet_needs() and network.stock == network.targets)
print()

print("=" * 60)
print("TASK 4 - conservation and safe bounds")
print("=" * 60)
print("stock after transfers ->", network.stock)
print("copies conserved ->", sum(network.stock.values()) == network.initial_total)
print("no branch exceeds target ->", all(network.stock[b] <= network.targets[b] for b in network.stock))
check("copies conserved", sum(network.stock.values()) == network.initial_total)
check("targets not exceeded", all(network.stock[b] <= network.targets[b] for b in network.stock))
print()

print("=" * 60)
print("TASK 5 - reject unsafe transfers")
print("=" * 60)
errors = []
unsafe_network = BranchNetwork({"Donor": 7, "Receiver": 5}, {"Donor": 5, "Receiver": 5})
for donor, receiver, amount in (("East", "West", 1), ("Donor", "Receiver", 3), ("Donor", "Donor", 1)):
    try:
        unsafe_network.transfer(donor, receiver, amount)
    except StockError as error:
        errors.append(str(error))
    else:
        errors.append("accepted")
print("empty donor ->", errors[0])
print("full receiver ->", errors[1])
print("same branch ->", errors[2])
check("unsafe transfers rejected", errors == ["unknown branch",
      "transfer would take donor below target", "source and destination must differ"])
print()

print("=" * 60)
print("TASK 6 - export transfer ledger")
print("=" * 60)
fields = export_plan(REPORT, rows)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("CSV transfer rows ->", len(report_text.splitlines()) - 1)
print("first CSV transfer ->", report_text.splitlines()[1])
check("CSV accurately records plan", len(report_text.splitlines()) == len(rows) + 1
      and report_text.splitlines()[1].startswith("T001,Central,West,5,"))
print()

print("=" * 60)
print("TASK 7 - quantify stock that cannot move")
print("=" * 60)
short_network = BranchNetwork({"Depot": 3, "Harbor": 0}, {"Depot": 2, "Harbor": 4})
short_network.plan()
print("unmet target ->", short_network.unmet_needs())
check("unmet need reported", short_network.unmet_needs() == {"Harbor": 3})
print()

print("=" * 60)
print("TASK 8 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary transfer plan removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
