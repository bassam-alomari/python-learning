# ============================================================
# Project 110 - the bookshop tracks supplier returns
# ============================================================
# What this project teaches:
#   return eligibility      check supplier rules before accepting stock
#   return windows          compare purchase and return dates
#   quantity limits         prevent returning more than received
#   refund calculations     calculate credit using the agreed unit cost
#   inventory accounting    report returned units and remaining stock
#   validation              reject invalid dates, IDs and quantities
#   CSV export              write an auditable supplier return ledger
#   cleanup                 generated ledger is temporary
#
# All fixtures are fixed. No input(), random, network or clock.
#
# Run it:  python project-110-the-bookshop-tracks-supplier-returns.py
# ============================================================

import csv
import os
import shutil
import tempfile
from datetime import date
from decimal import Decimal, InvalidOperation

CHECKS = []


def check(name, condition):
    """A claim this project is willing to be wrong about."""
    CHECKS.append((name, bool(condition)))
    return bool(condition)


class ReturnError(ValueError):
    """Raised when a supplier return request or policy is invalid."""


def parse_day(value, label):
    try:
        return date.fromisoformat(str(value))
    except (TypeError, ValueError):
        raise ReturnError(label + " must be an ISO date YYYY-MM-DD")


def parse_cost(value):
    try:
        cost = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ReturnError("unit cost must be a valid decimal")
    if not cost.is_finite() or cost <= 0:
        raise ReturnError("unit cost must be a finite positive amount")
    return cost.quantize(Decimal("0.01"))


class SupplierReturns:
    """Track purchased stock and approve eligible supplier return requests."""

    def __init__(self, return_window_days):
        if type(return_window_days) is not int or return_window_days < 0:
            raise ReturnError("return window must be a non-negative integer")
        self.return_window_days = return_window_days
        self.purchases = {}
        self.returns = []

    def add_purchase(self, purchase_id, title, purchased_on, quantity, unit_cost):
        purchase_id = str(purchase_id).strip()
        title = str(title).strip()
        if not purchase_id or purchase_id in self.purchases:
            raise ReturnError("purchase IDs must be unique and non-empty")
        if not title:
            raise ReturnError("title is required")
        if type(quantity) is not int or quantity <= 0:
            raise ReturnError("purchase quantity must be a positive integer")
        self.purchases[purchase_id] = {
            "purchase_id": purchase_id,
            "title": title,
            "purchased_on": parse_day(purchased_on, "purchase date"),
            "quantity": quantity,
            "unit_cost": parse_cost(unit_cost),
            "returned_quantity": 0,
        }

    def return_stock(self, return_id, purchase_id, quantity, returned_on, reason):
        return_id = str(return_id).strip()
        if not return_id or any(row["return_id"] == return_id for row in self.returns):
            raise ReturnError("return IDs must be unique and non-empty")
        if purchase_id not in self.purchases:
            raise ReturnError("purchase record not found")
        if type(quantity) is not int or quantity <= 0:
            raise ReturnError("return quantity must be a positive integer")
        purchase = self.purchases[purchase_id]
        returned_day = parse_day(returned_on, "return date")
        age_days = (returned_day - purchase["purchased_on"]).days
        if age_days < 0:
            raise ReturnError("return date cannot precede purchase date")
        if age_days > self.return_window_days:
            raise ReturnError("return window has expired")
        available = purchase["quantity"] - purchase["returned_quantity"]
        if quantity > available:
            raise ReturnError("return quantity exceeds unreturned purchase quantity")
        reason = str(reason).strip()
        if not reason:
            raise ReturnError("return reason is required")
        credit = (purchase["unit_cost"] * quantity).quantize(Decimal("0.01"))
        purchase["returned_quantity"] += quantity
        row = {
            "return_id": return_id,
            "purchase_id": purchase_id,
            "title": purchase["title"],
            "returned_on": returned_day.isoformat(),
            "age_days": age_days,
            "quantity": quantity,
            "unit_cost": purchase["unit_cost"],
            "credit_amount": credit,
            "reason": reason,
            "remaining_quantity": purchase["quantity"] - purchase["returned_quantity"],
            "status": "approved",
        }
        self.returns.append(row)
        return dict(row)

    def remaining_stock(self, purchase_id):
        if purchase_id not in self.purchases:
            raise ReturnError("purchase record not found")
        purchase = self.purchases[purchase_id]
        return purchase["quantity"] - purchase["returned_quantity"]

    def total_credit(self):
        return sum((row["credit_amount"] for row in self.returns), Decimal("0.00"))


def export_ledger(path, rows):
    fields = ("return_id", "purchase_id", "title", "returned_on", "age_days", "quantity",
              "unit_cost", "credit_amount", "reason", "remaining_quantity", "status")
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
print("Q1  how can the shop ensure a return is still inside the supplier window")
print("Q2  how can it avoid returning more copies than it bought")
print("Q3  how is the supplier credit calculated")
print("Q4  what record explains why stock left the shop")
print("Q5  how can repeated returns preserve the remaining quantity")
print("Q6  how can approved returns be reviewed later")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  compare return date with the purchase date and policy window")
print("Q2  subtract previous returns from the original quantity")
print("Q3  multiply returned units by the agreed purchase unit cost")
print("Q4  require a reason and preserve the original purchase reference")
print("Q5  update returned quantity only after every validation passes")
print("Q6  export a dated ledger with credit and remaining stock")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================
print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - record supplier purchases")
print("TASK 2 - approve eligible returns and calculate credits")
print("TASK 3 - keep remaining stock accurate")
print("TASK 4 - reject expired, excessive and invalid returns")
print("TASK 5 - export the return ledger")
print("TASK 6 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project110_")
REPORT = os.path.join(WORK, "supplier-return-ledger.csv")
ledger = SupplierReturns(return_window_days=30)
ledger.add_purchase("P001", "Dune", "2026-11-20", 10, "8.50")
ledger.add_purchase("P002", "Kindred", "2026-12-01", 6, "6.25")

print("=" * 60)
print("TASK 1 - purchases and return policy")
print("=" * 60)
print("purchase records ->", len(ledger.purchases))
print("return window ->", ledger.return_window_days, "days")
print("purchased titles ->", ", ".join(p["title"] for p in ledger.purchases.values()))
print()

print("=" * 60)
print("TASK 2 - approve valid returns")
print("=" * 60)
first = ledger.return_stock("R001", "P001", 3, "2026-12-10", "damaged covers")
second = ledger.return_stock("R002", "P002", 2, "2026-12-14", "supplier over-shipment")
print("approved returns ->", len(ledger.returns))
print("return credits ->", [(row["return_id"], row["credit_amount"]) for row in ledger.returns])
print("combined supplier credit -> ${0}".format(ledger.total_credit()))
check("return dates and credits", first["age_days"] == 20 and first["credit_amount"] == Decimal("25.50")
      and second["age_days"] == 13 and second["credit_amount"] == Decimal("12.50"))
print()

print("=" * 60)
print("TASK 3 - update available inventory")
print("=" * 60)
print("P001 remaining ->", ledger.remaining_stock("P001"))
print("P002 remaining ->", ledger.remaining_stock("P002"))
print("total remaining copies ->", sum(ledger.remaining_stock(key) for key in ledger.purchases))
check("inventory reconciles", ledger.remaining_stock("P001") == 7
      and ledger.remaining_stock("P002") == 4
      and sum(ledger.remaining_stock(key) for key in ledger.purchases) == 11)
print()

print("=" * 60)
print("TASK 4 - reject invalid return requests")
print("=" * 60)
errors = []
for return_id, purchase_id, quantity, day, reason in (
    ("R003", "P001", 1, "2026-12-22", "too late"),
    ("R004", "P001", 8, "2026-12-15", "over remaining quantity"),
    ("R005", "P999", 1, "2026-12-15", "unknown purchase"),
    ("R006", "P002", 1, "2026-12-14", ""),
):
    try:
        ledger.return_stock(return_id, purchase_id, quantity, day, reason)
    except ReturnError as error:
        errors.append(str(error))
    else:
        errors.append("accepted")
print("expired return ->", errors[0])
print("excess quantity ->", errors[1])
print("unknown purchase ->", errors[2])
print("missing reason ->", errors[3])
check("invalid returns rejected", errors == [
    "return window has expired",
    "return quantity exceeds unreturned purchase quantity",
    "purchase record not found",
    "return reason is required",
])
check("rejected requests do not mutate stock", ledger.remaining_stock("P001") == 7
      and ledger.remaining_stock("P002") == 4 and len(ledger.returns) == 2)
print()

print("=" * 60)
print("TASK 5 - export the audit ledger")
print("=" * 60)
fields = export_ledger(REPORT, ledger.returns)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("approved return rows ->", len(report_text.splitlines()) - 1)
print("first ledger row ->", report_text.splitlines()[1])
check("CSV preserves return record", len(report_text.splitlines()) == len(ledger.returns) + 1
      and report_text.splitlines()[1].startswith("R001,P001,Dune,2026-12-10,20,3,8.50,25.50"))
check("CSV includes reason and remaining balance", "reason" in fields and "remaining_quantity" in fields)
print()

print("=" * 60)
print("TASK 6 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary supplier return ledger removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
