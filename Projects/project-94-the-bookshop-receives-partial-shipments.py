# ============================================================
# Project 94 - the bookshop receives partial supplier shipments
# ============================================================
# What this project teaches:
#   purchase orders     track ordered quantity and supplier
#   partial receipts    accept a shipment smaller than the order
#   remaining balance   calculate units still expected
#   duplicate guard     process each shipment ID only once
#   over-receipt guard  never receive more than ordered
#   order states        open until fulfilled, then closed
#   CSV audit           export orders and receipt history
#   cleanup             report files stay in a temp folder
#
# Everything uses fixed local data. No input(), network, random or clock.
#
# Run it:  python project-94-the-bookshop-receives-partial-shipments.py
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


class ShipmentError(ValueError):
    """Raised when a supplier shipment cannot be received."""


class PurchaseOrderDesk:
    """Manage orders and receive partial supplier shipments."""

    def __init__(self, orders):
        self.orders = {}
        self.shipments = []
        self.processed_shipment_ids = set()
        for order in orders:
            order_id = order["order_id"]
            quantity = order["quantity"]
            if order_id in self.orders:
                raise ShipmentError("duplicate order ID")
            if not isinstance(quantity, int) or quantity <= 0:
                raise ShipmentError("order quantity must be positive")
            self.orders[order_id] = {
                "order_id": order_id,
                "supplier": order["supplier"],
                "title": order["title"],
                "ordered": quantity,
                "received": 0,
                "status": "open",
            }

    def remaining(self, order_id):
        order = self._get_order(order_id)
        return order["ordered"] - order["received"]

    def receive(self, shipment_id, order_id, quantity):
        """Receive a partial/full delivery and update the order state."""
        if shipment_id in self.processed_shipment_ids:
            raise ShipmentError("shipment ID already processed")
        order = self._get_order(order_id)
        if order["status"] != "open":
            raise ShipmentError("purchase order is already closed")
        if not isinstance(quantity, int) or quantity <= 0:
            raise ShipmentError("shipment quantity must be positive")
        if quantity > self.remaining(order_id):
            raise ShipmentError("shipment exceeds remaining order quantity")
        order["received"] += quantity
        if order["received"] == order["ordered"]:
            order["status"] = "closed"
        shipment = {"shipment_id": shipment_id, "order_id": order_id,
                    "supplier": order["supplier"], "title": order["title"],
                    "quantity": quantity, "order_received_total": order["received"],
                    "order_status": order["status"]}
        self.processed_shipment_ids.add(shipment_id)
        self.shipments.append(shipment)
        return dict(shipment)

    def _get_order(self, order_id):
        if order_id not in self.orders:
            raise ShipmentError("purchase order not found")
        return self.orders[order_id]


def export_shipments(path, shipments):
    fields = ("shipment_id", "order_id", "supplier", "title", "quantity",
              "order_received_total", "order_status")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(shipments)
    return fields


# ============================================================
# PART A - the questions
# ============================================================

print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  can a supplier deliver an order in multiple shipments")
print("Q2  how do we know how many copies are still expected")
print("Q3  what happens when the final ordered copy arrives")
print("Q4  how do we prevent processing one shipment twice")
print("Q5  why reject a shipment larger than the order remainder")
print("Q6  how can shipment history be audited")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  yes, receive each partial delivery against the same order")
print("Q2  ordered quantity minus cumulative received quantity")
print("Q3  close the purchase order")
print("Q4  keep unique shipment IDs")
print("Q5  it would overstate inventory")
print("Q6  export each shipment and resulting order status")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================

print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - create open purchase orders")
print("TASK 2 - receive a partial shipment")
print("TASK 3 - receive the remaining quantity")
print("TASK 4 - reject duplicate, unknown and oversized shipments")
print("TASK 5 - verify cumulative inventory quantities")
print("TASK 6 - export shipment history to CSV")
print("TASK 7 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project94_")
REPORT = os.path.join(WORK, "supplier-shipments.csv")
desk = PurchaseOrderDesk([
    {"order_id": "PO101", "supplier": "North Star Books", "title": "Dune", "quantity": 10},
    {"order_id": "PO102", "supplier": "Maple Press", "title": "Kindred", "quantity": 4},
])

print("=" * 60)
print("TASK 1 - open purchase orders")
print("=" * 60)
print("orders ->", len(desk.orders))
print("PO101 ordered ->", desk.orders["PO101"]["ordered"])
print("PO101 remaining ->", desk.remaining("PO101"))
print()

print("=" * 60)
print("TASK 2 - partial shipment")
print("=" * 60)
first = desk.receive("SH001", "PO101", 6)
print("shipment received ->", first["quantity"])
print("cumulative received ->", first["order_received_total"])
print("remaining ->", desk.remaining("PO101"))
print("order status ->", first["order_status"])
print()

print("=" * 60)
print("TASK 3 - final shipment closes order")
print("=" * 60)
second = desk.receive("SH002", "PO101", 4)
print("final shipment quantity ->", second["quantity"])
print("total received ->", desk.orders["PO101"]["received"])
print("final status ->", desk.orders["PO101"]["status"])
check("order closes at ordered quantity", desk.orders["PO101"]["received"] == 10 and desk.orders["PO101"]["status"] == "closed")
print()

print("=" * 60)
print("TASK 4 - reject duplicate and excess shipments")
print("=" * 60)
errors = []
for shipment_id, order_id, quantity in (("SH001", "PO101", 1),
                                         ("SH003", "PO101", 1),
                                         ("SH004", "PO999", 1)):
    try:
        desk.receive(shipment_id, order_id, quantity)
    except ShipmentError as error:
        errors.append(str(error))
    else:
        errors.append("accepted")
print("rejected shipment cases ->", errors)
check("duplicate/closed/unknown guarded", errors == ["shipment ID already processed", "purchase order is already closed", "purchase order not found"])
print()

print("=" * 60)
print("TASK 5 - cumulative receipt accounting")
print("=" * 60)
kindred_first = desk.receive("SH005", "PO102", 1)
kindred_second = desk.receive("SH006", "PO102", 2)
print("Kindred received total ->", desk.orders["PO102"]["received"])
print("Kindred remaining ->", desk.remaining("PO102"))
print("partial order remains open ->", desk.orders["PO102"]["status"])
check("partial deliveries accumulate", desk.orders["PO102"]["received"] == 3 and desk.remaining("PO102") == 1 and desk.orders["PO102"]["status"] == "open")
print()

print("=" * 60)
print("TASK 6 - export shipment ledger")
print("=" * 60)
fields = export_shipments(REPORT, desk.shipments)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("shipment rows ->", len(report_text.splitlines()) - 1)
print("closed order status exported ->", "closed" in report_text)
print("cumulative quantity column ->", "order_received_total" in fields)
check("shipment ledger complete", len(report_text.splitlines()) == len(desk.shipments) + 1)
print()

print("=" * 60)
print("TASK 7 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary shipment report removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
