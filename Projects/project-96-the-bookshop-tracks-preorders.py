# ============================================================
# Project 96 - the bookshop tracks customer pre-orders
# ============================================================
# What this project teaches:
#   pre-orders         reserve upcoming stock before it arrives
#   deposits           record partial payment against the final price
#   arrival allocation fulfill waiting orders in FIFO order
#   balance due        calculate what remains after the deposit
#   state transitions  ordered, ready, fulfilled or cancelled
#   duplicate guards   prevent repeated order IDs and invalid actions
#   CSV ledger         export pre-order status and money amounts
#   cleanup            all report files stay in a temp folder
#
# Everything uses the standard library and fixed fixtures. No input(),
# network, random or clock. Currency calculations use Decimal.
#
# Run it:  python project-96-the-bookshop-tracks-preorders.py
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


class PreorderError(ValueError):
    """Raised when a pre-order operation is invalid."""


def money(value):
    try:
        amount = Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError):
        raise PreorderError("money amount must be numeric")
    if not amount.is_finite() or amount < 0:
        raise PreorderError("money amount must be finite and nonnegative")
    return amount


class PreorderDesk:
    """Manage pre-orders and allocate arriving copies FIFO."""

    def __init__(self, known_titles):
        self.titles = {title.strip().casefold(): title.strip() for title in known_titles}
        self.orders = {}
        self.next_sequence = 1

    def place(self, order_id, member_id, title, quantity, unit_price, deposit):
        key = " ".join(title.split()).casefold()
        if order_id in self.orders:
            raise PreorderError("order ID already exists")
        if not member_id.strip():
            raise PreorderError("member ID is required")
        if key not in self.titles:
            raise PreorderError("title not in catalogue")
        if not isinstance(quantity, int) or quantity <= 0:
            raise PreorderError("quantity must be a positive integer")
        price = money(unit_price)
        paid = money(deposit)
        total = (price * quantity).quantize(CENT)
        if price <= 0:
            raise PreorderError("unit price must be positive")
        if paid > total:
            raise PreorderError("deposit exceeds order total")
        self.orders[order_id] = {
            "order_id": order_id,
            "member_id": member_id.strip(),
            "title": self.titles[key],
            "quantity": quantity,
            "unit_price": price,
            "total": total,
            "deposit": paid,
            "balance": total - paid,
            "status": "ordered",
            "sequence": self.next_sequence,
        }
        self.next_sequence += 1
        return dict(self.orders[order_id])

    def receive_copies(self, title, quantity):
        """Allocate newly arrived copies to oldest matching orders."""
        key = " ".join(title.split()).casefold()
        if key not in self.titles:
            raise PreorderError("title not in catalogue")
        if not isinstance(quantity, int) or quantity < 0:
            raise PreorderError("arrival quantity must be a nonnegative integer")
        left = quantity
        allocated = []
        for order in sorted(self.orders.values(), key=lambda row: row["sequence"]):
            if order["title"].casefold() != key or order["status"] != "ordered":
                continue
            if left <= 0:
                break
            ready_quantity = min(left, order["quantity"])
            order["status"] = "ready"
            order["ready_quantity"] = ready_quantity
            left -= ready_quantity
            allocated.append((order["order_id"], ready_quantity))
        return allocated, left

    def fulfill(self, order_id, final_payment=0):
        order = self._get(order_id)
        if order["status"] != "ready":
            raise PreorderError("order is not ready")
        payment = money(final_payment)
        if payment > order["balance"]:
            raise PreorderError("payment exceeds remaining balance")
        if payment < order["balance"]:
            raise PreorderError("remaining balance must be paid")
        order["balance"] = Decimal("0.00")
        order["status"] = "fulfilled"
        return dict(order)

    def cancel(self, order_id):
        order = self._get(order_id)
        if order["status"] not in ("ordered", "ready"):
            raise PreorderError("order cannot be cancelled in this state")
        order["status"] = "cancelled"
        return dict(order)

    def _get(self, order_id):
        if order_id not in self.orders:
            raise PreorderError("order not found")
        return self.orders[order_id]

    def report(self):
        rows = []
        for order_id in sorted(self.orders):
            order = self.orders[order_id]
            rows.append({key: value for key, value in order.items() if key != "sequence"})
        return rows


def export_preorders(path, rows):
    fields = ("order_id", "member_id", "title", "quantity", "unit_price",
              "total", "deposit", "balance", "status", "ready_quantity")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            output = dict(row)
            for field in ("unit_price", "total", "deposit", "balance"):
                output[field] = "{0:.2f}".format(row[field])
            output.setdefault("ready_quantity", "")
            writer.writerow(output)
    return fields


# ============================================================
# PART A - the questions
# ============================================================

print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  how can a customer order a book before it arrives")
print("Q2  why collect a deposit")
print("Q3  how should limited arrivals be allocated")
print("Q4  what remains to be paid at pickup")
print("Q5  when is a pre-order complete")
print("Q6  how should an invalid payment be handled")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  create a pre-order linked to a known title")
print("Q2  record partial payment and reduce the later balance")
print("Q3  serve matching open orders in FIFO order")
print("Q4  total price minus deposit")
print("Q5  when the order is ready and the balance is paid")
print("Q6  reject it without changing the order")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================

print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - place pre-orders with a deposit")
print("TASK 2 - calculate totals and balances")
print("TASK 3 - allocate a limited arrival in FIFO order")
print("TASK 4 - reject payment errors without state changes")
print("TASK 5 - fulfill a ready order")
print("TASK 6 - cancel an order still in progress")
print("TASK 7 - export the pre-order ledger")
print("TASK 8 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project96_")
REPORT = os.path.join(WORK, "preorders.csv")
desk = PreorderDesk(["Dune Messiah", "The Last Library"])

print("=" * 60)
print("TASK 1 - place customer pre-orders")
print("=" * 60)
o1 = desk.place("P001", "M001", "Dune Messiah", 2, "15.00", "5.00")
o2 = desk.place("P002", "M002", "DUNE MESSIAH", 1, "15.00", "0.00")
o3 = desk.place("P003", "M003", "The Last Library", 1, "11.50", "2.50")
print("orders ->", len(desk.orders))
print("P001 order total -> ${0:.2f}".format(o1["total"]))
print("P001 deposit -> ${0:.2f}".format(o1["deposit"]))
print("P001 balance -> ${0:.2f}".format(o1["balance"]))
check("order money math", o1["total"] == Decimal("30.00") and o1["balance"] == Decimal("25.00"))
print()

print("=" * 60)
print("TASK 2 - allocate a limited arrival FIFO")
print("=" * 60)
allocations, unallocated = desk.receive_copies("Dune Messiah", 2)
print("allocated ->", allocations)
print("unallocated arrivals ->", unallocated)
print("P001 status ->", desk.orders["P001"]["status"])
print("P002 status ->", desk.orders["P002"]["status"])
check("FIFO allocation", allocations == [("P001", 2)] and desk.orders["P002"]["status"] == "ordered")
print()

print("=" * 60)
print("TASK 3 - reject payment errors atomically")
print("=" * 60)
balance_before = desk.orders["P001"]["balance"]
try:
    desk.fulfill("P001", "30.00")
except PreorderError as error:
    overpay_message = str(error)
else:
    overpay_message = "accepted"
print("excess final payment ->", overpay_message)
print("balance unchanged ->", check("overpayment does not mutate", desk.orders["P001"]["balance"] == balance_before))
print()

print("=" * 60)
print("TASK 4 - fulfill a ready order")
print("=" * 60)
fulfilled = desk.fulfill("P001", "25.00")
print("fulfilled status ->", fulfilled["status"])
print("balance after payment -> ${0:.2f}".format(fulfilled["balance"]))
print("deposit plus final payment -> ${0:.2f}".format(fulfilled["deposit"] + Decimal("25.00")))
check("full payment closes order", fulfilled["status"] == "fulfilled" and fulfilled["balance"] == Decimal("0.00"))
print()

print("=" * 60)
print("TASK 5 - cancel an order not yet supplied")
print("=" * 60)
cancelled = desk.cancel("P003")
print("cancelled status ->", cancelled["status"])
try:
    desk.fulfill("P003", "9.00")
except PreorderError as error:
    cancelled_fulfill_message = str(error)
else:
    cancelled_fulfill_message = "accepted"
print("fulfill cancelled order ->", cancelled_fulfill_message)
print()

print("=" * 60)
print("TASK 6 - reject malformed order requests")
print("=" * 60)
invalid_messages = []
for order_id, member, title, quantity, price, deposit in (
    ("P004", "M004", "Unknown", 1, 10, 0),
    ("P005", "M005", "Dune Messiah", 0, 10, 0),
    ("P006", "M006", "Dune Messiah", 1, 10, 12),
):
    try:
        desk.place(order_id, member, title, quantity, price, deposit)
    except PreorderError as error:
        invalid_messages.append(str(error))
    else:
        invalid_messages.append("accepted")
print("invalid requests ->", invalid_messages)
print("all invalid requests rejected ->", check("preorder validation", all(message != "accepted" for message in invalid_messages)))
print()

print("=" * 60)
print("TASK 7 - export preorder ledger")
print("=" * 60)
fields = export_preorders(REPORT, desk.report())
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("order rows ->", len(report_text.splitlines()) - 1)
print("fulfilled status exported ->", "fulfilled" in report_text)
print("cancelled status exported ->", "cancelled" in report_text)
check("ledger exports every order", len(report_text.splitlines()) == len(desk.orders) + 1)
print()

print("=" * 60)
print("TASK 8 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary preorder report removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
