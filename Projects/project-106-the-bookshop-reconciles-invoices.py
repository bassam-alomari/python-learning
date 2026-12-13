# ============================================================
# Project 106 - the bookshop reconciles supplier invoices
# ============================================================
# What this project teaches:
#   record matching       connect invoice lines to purchase orders
#   quantity checks       detect short and excess deliveries
#   price checks          compare unit prices with agreed prices
#   financial totals      calculate expected and invoiced amounts
#   line status           classify each discrepancy clearly
#   validation            reject duplicate IDs and invalid amounts
#   CSV report            export an auditable reconciliation
#   cleanup               generated report is temporary
#
# All fixtures are fixed. No input(), random, network or clock.
#
# Run it:  python project-106-the-bookshop-reconciles-invoices.py
# ============================================================

import csv
import os
import shutil
import tempfile
from decimal import Decimal, InvalidOperation

CHECKS = []


def check(name, condition):
    """A claim this project is willing to be wrong about."""
    CHECKS.append((name, bool(condition)))
    return bool(condition)


class InvoiceError(ValueError):
    """Raised when invoice or purchase-order data are invalid."""


def money(value):
    try:
        result = Decimal(str(value)).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError):
        raise InvoiceError("amount must be a valid decimal")
    if not result.is_finite() or result < 0:
        raise InvoiceError("amount must be a finite non-negative value")
    return result


class Reconciler:
    """Compare supplier invoice lines with expected purchase-order lines."""

    def __init__(self, purchase_order):
        if not purchase_order:
            raise InvoiceError("purchase order cannot be empty")
        self.order = {}
        for line in purchase_order:
            line_id = str(line.get("line_id", "")).strip()
            if not line_id or line_id in self.order:
                raise InvoiceError("purchase-order line IDs must be unique and non-empty")
            quantity = line.get("quantity")
            if type(quantity) is not int or quantity <= 0:
                raise InvoiceError("ordered quantity must be a positive integer")
            self.order[line_id] = {
                "title": str(line.get("title", "")).strip(),
                "quantity": quantity,
                "unit_price": money(line.get("unit_price")),
            }
        self.invoice_ids = set()

    def reconcile(self, invoice_lines):
        results = []
        for line in invoice_lines:
            line_id = str(line.get("line_id", "")).strip()
            if not line_id or line_id in self.invoice_ids:
                raise InvoiceError("invoice line IDs must be unique and non-empty")
            self.invoice_ids.add(line_id)
            if line_id not in self.order:
                raise InvoiceError("invoice line has no matching purchase-order line")
            quantity = line.get("quantity")
            if type(quantity) is not int or quantity <= 0:
                raise InvoiceError("invoiced quantity must be a positive integer")
            unit_price = money(line.get("unit_price"))
            expected = self.order[line_id]
            expected_total = expected["unit_price"] * expected["quantity"]
            invoiced_total = unit_price * quantity
            flags = []
            if quantity < expected["quantity"]:
                flags.append("short delivery")
            elif quantity > expected["quantity"]:
                flags.append("excess delivery")
            if unit_price != expected["unit_price"]:
                flags.append("price mismatch")
            results.append({
                "line_id": line_id,
                "title": expected["title"],
                "ordered_qty": expected["quantity"],
                "invoiced_qty": quantity,
                "qty_delta": quantity - expected["quantity"],
                "expected_unit_price": expected["unit_price"],
                "invoiced_unit_price": unit_price,
                "expected_total": expected_total,
                "invoiced_total": invoiced_total,
                "amount_delta": invoiced_total - expected_total,
                "status": "; ".join(flags) if flags else "matched",
            })
        return results


def export_report(path, rows):
    fields = ("line_id", "title", "ordered_qty", "invoiced_qty", "qty_delta",
              "expected_unit_price", "invoiced_unit_price", "expected_total",
              "invoiced_total", "amount_delta", "status")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: str(value) for key, value in row.items()})
    return fields


# ============================================================
# PART A - the questions
# ============================================================
print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  how can the shop check whether each billed line was ordered")
print("Q2  what reveals a short or excess delivery")
print("Q3  how do we detect a price that differs from the agreement")
print("Q4  how can expected and billed totals be compared safely")
print("Q5  how should discrepancies be summarized for follow-up")
print("Q6  how can the review be exported for an audit")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  match each invoice line ID to its purchase-order line")
print("Q2  compare invoiced quantity with ordered quantity")
print("Q3  compare both unit prices")
print("Q4  use Decimal and calculate line totals")
print("Q5  attach clear status flags to every line")
print("Q6  export every comparison field to CSV")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================
print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - define a purchase order")
print("TASK 2 - reconcile matching and mismatched invoice lines")
print("TASK 3 - summarize discrepancies and total amounts")
print("TASK 4 - reject invalid invoice data")
print("TASK 5 - export the reconciliation report")
print("TASK 6 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project106_")
REPORT = os.path.join(WORK, "invoice-reconciliation.csv")
order = [
    {"line_id": "L01", "title": "Dune", "quantity": 4, "unit_price": "12.50"},
    {"line_id": "L02", "title": "Kindred", "quantity": 3, "unit_price": "9.00"},
    {"line_id": "L03", "title": "The Left Hand of Darkness", "quantity": 2, "unit_price": "11.00"},
]
invoice = [
    {"line_id": "L01", "quantity": 4, "unit_price": "12.50"},
    {"line_id": "L02", "quantity": 2, "unit_price": "9.00"},
    {"line_id": "L03", "quantity": 3, "unit_price": "12.00"},
]

print("=" * 60)
print("TASK 1 - purchase order and supplier invoice")
print("=" * 60)
print("purchase-order lines ->", len(order))
print("invoice lines ->", len(invoice))
print("order IDs ->", [line["line_id"] for line in order])
print()

print("=" * 60)
print("TASK 2 - reconcile each line")
print("=" * 60)
results = Reconciler(order).reconcile(invoice)
for row in results:
    print("{0} {1} -> {2}; quantity delta {3}; amount delta ${4}".format(
        row["line_id"], row["title"], row["status"], row["qty_delta"], row["amount_delta"]))
check("line statuses", [r["status"] for r in results]
      == ["matched", "short delivery", "excess delivery; price mismatch"])
check("quantity differences", [r["qty_delta"] for r in results] == [0, -1, 1])
check("decimal totals", [r["expected_total"] for r in results]
      == [Decimal("50.00"), Decimal("27.00"), Decimal("22.00")])
print()

print("=" * 60)
print("TASK 3 - summarize invoice totals")
print("=" * 60)
expected_total = sum((r["expected_total"] for r in results), Decimal("0.00"))
invoiced_total = sum((r["invoiced_total"] for r in results), Decimal("0.00"))
amount_delta = invoiced_total - expected_total
exceptions = [r for r in results if r["status"] != "matched"]
print("expected total -> ${0}".format(expected_total))
print("invoiced total -> ${0}".format(invoiced_total))
print("amount difference -> ${0}".format(amount_delta))
print("lines needing review ->", len(exceptions))
check("invoice total arithmetic", expected_total == Decimal("99.00")
      and invoiced_total == Decimal("104.00") and amount_delta == Decimal("5.00"))
check("exception count", len(exceptions) == 2)
print()

print("=" * 60)
print("TASK 4 - reject invalid invoice entries")
print("=" * 60)
errors = []
for bad_line in (
    {"line_id": "UNKNOWN", "quantity": 1, "unit_price": "1.00"},
    {"line_id": "L01", "quantity": 0, "unit_price": "12.50"},
    {"line_id": "L02", "quantity": 1, "unit_price": "NaN"},
):
    try:
        Reconciler(order).reconcile([bad_line])
    except InvoiceError as error:
        errors.append(str(error))
    else:
        errors.append("accepted")
print("unknown order line ->", errors[0])
print("zero quantity ->", errors[1])
print("invalid amount ->", errors[2])
check("invalid invoice data rejected", errors == [
    "invoice line has no matching purchase-order line",
    "invoiced quantity must be a positive integer",
    "amount must be a finite non-negative value",
])
print()

print("=" * 60)
print("TASK 5 - export the audit report")
print("=" * 60)
fields = export_report(REPORT, results)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("CSV line count ->", len(report_text.splitlines()) - 1)
print("CSV discrepancy row ->", report_text.splitlines()[2])
check("CSV contains all reconciled rows", len(report_text.splitlines()) == len(results) + 1
      and report_text.splitlines()[2].endswith("short delivery"))
check("audit fields included", "expected_total" in fields and "amount_delta" in fields
      and "status" in fields)
print()

print("=" * 60)
print("TASK 6 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary reconciliation report removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
