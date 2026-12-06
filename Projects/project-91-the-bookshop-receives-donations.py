# ============================================================
# Project 91 - the bookshop receives and screens book donations
# ============================================================
# What this project teaches:
#   donation intake      record donor, title, condition and quantity
#   acceptance policy    accept only clean, usable copies
#   inventory update    add accepted copies, never rejected ones
#   receipt creation    create a deterministic acknowledgment ID
#   duplicate guard     prevent processing the same donation twice
#   audit CSV           export accepted/rejected donation outcomes
#   validation          reject missing donor/title and bad quantities
#   cleanup             generated donation report stays temporary
#
# All examples are local fixtures. No input(), random, network or clock.
#
# Run it:  python project-91-the-bookshop-receives-donations.py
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


class DonationError(ValueError):
    """Raised when a donation record is malformed."""


class DonationDesk:
    """Screen donations and add usable books to inventory."""

    ACCEPTABLE = {"new", "good"}

    def __init__(self, inventory):
        self.inventory = {title.casefold(): {"title": title, "copies": count}
                          for title, count in inventory.items()}
        self.records = []
        self.processed_ids = set()
        self.next_receipt = 1

    def receive(self, donation):
        """Accept usable copies, reject poor-condition copies with a reason."""
        required = ("donation_id", "donor", "title", "quantity", "condition")
        if any(key not in donation for key in required):
            raise DonationError("donation is missing required fields")
        donation_id = str(donation["donation_id"]).strip()
        donor = str(donation["donor"]).strip()
        title = " ".join(str(donation["title"]).split())
        condition = str(donation["condition"]).strip().casefold()
        quantity = donation["quantity"]
        if not donation_id or not donor or not title:
            raise DonationError("donation ID, donor and title are required")
        if donation_id in self.processed_ids:
            raise DonationError("donation already processed")
        if not isinstance(quantity, int) or quantity <= 0:
            raise DonationError("quantity must be a positive integer")
        if condition not in ("new", "good", "fair", "poor"):
            raise DonationError("unknown condition")

        accepted = condition in self.ACCEPTABLE
        if accepted:
            key = title.casefold()
            if key not in self.inventory:
                self.inventory[key] = {"title": title, "copies": 0}
            self.inventory[key]["copies"] += quantity
            status = "accepted"
            reason = "added to inventory"
        else:
            status = "rejected"
            reason = "condition is below acceptance standard"

        receipt_id = "DN{0:03d}".format(self.next_receipt)
        self.next_receipt += 1
        self.processed_ids.add(donation_id)
        record = {
            "donation_id": donation_id,
            "receipt_id": receipt_id,
            "donor": donor,
            "title": title,
            "quantity": quantity,
            "condition": condition,
            "status": status,
            "reason": reason,
        }
        self.records.append(record)
        return dict(record)

    def stock(self, title):
        row = self.inventory.get(title.casefold())
        return 0 if row is None else row["copies"]


def export_donations(path, records):
    fields = ("donation_id", "receipt_id", "donor", "title", "quantity", "condition", "status", "reason")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    return fields


# ============================================================
# PART A - the questions
# ============================================================

print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  what information should a donation record contain")
print("Q2  should every donated copy enter inventory")
print("Q3  how should a rejected donation be explained")
print("Q4  why issue a donation receipt")
print("Q5  how do we prevent processing the same donation twice")
print("Q6  how can accepted and rejected donations be audited")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  donor, book, quantity, condition and unique donation ID")
print("Q2  only copies that meet the acceptance condition standard")
print("Q3  retain a clear rejection reason")
print("Q4  acknowledge the donor and make the intake traceable")
print("Q5  remember processed donation IDs")
print("Q6  export each outcome and its receipt to CSV")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================

print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - define the starting inventory")
print("TASK 2 - accept good and new donations")
print("TASK 3 - reject fair/poor condition from inventory")
print("TASK 4 - issue a receipt for every processed donation")
print("TASK 5 - block duplicate and malformed donations")
print("TASK 6 - export the donation audit CSV")
print("TASK 7 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project91_")
REPORT = os.path.join(WORK, "donations.csv")
desk = DonationDesk({"Dune": 3, "Kindred": 1})
donations = [
    {"donation_id": "G001", "donor": "Amina", "title": "Dune", "quantity": 2, "condition": "good"},
    {"donation_id": "G002", "donor": "Omar", "title": "The Hobbit", "quantity": 1, "condition": "new"},
    {"donation_id": "G003", "donor": "Lina", "title": "Old Atlas", "quantity": 4, "condition": "poor"},
    {"donation_id": "G004", "donor": "Samir", "title": "Kindred", "quantity": 1, "condition": "fair"},
]

print("=" * 60)
print("TASK 1 - starting inventory")
print("=" * 60)
print("titles already stocked ->", len(desk.inventory))
print("Dune starting copies ->", desk.stock("Dune"))
print()

print("=" * 60)
print("TASK 2 - screen donations")
print("=" * 60)
processed = [desk.receive(donation) for donation in donations]
for row in processed:
    print("{0}: {1} x{2} -> {3}".format(row["title"], row["quantity"], row["condition"], row["status"]))
print("Dune copies after intake ->", desk.stock("Dune"))
print("new title added ->", desk.stock("The Hobbit"))
print("rejected title excluded ->", desk.stock("Old Atlas"))
check("only eligible donations change inventory", desk.stock("Dune") == 5 and desk.stock("The Hobbit") == 1 and desk.stock("Old Atlas") == 0 and desk.stock("Kindred") == 1)
print()

print("=" * 60)
print("TASK 3 - receipts and rejection reason")
print("=" * 60)
print("receipt IDs ->", ", ".join(row["receipt_id"] for row in processed))
print("poor-condition reason ->", processed[2]["reason"])
print("every donation acknowledged ->", check("receipt per donation", len({row["receipt_id"] for row in processed}) == len(donations)))
print()

print("=" * 60)
print("TASK 4 - reject duplicates and malformed data")
print("=" * 60)
try:
    desk.receive(donations[0])
except DonationError as error:
    duplicate_message = str(error)
else:
    duplicate_message = "accepted"
try:
    desk.receive({"donation_id": "G005", "donor": "", "title": "Book", "quantity": 1, "condition": "good"})
except DonationError as error:
    malformed_message = str(error)
else:
    malformed_message = "accepted"
print("duplicate donation ->", duplicate_message)
print("malformed donation ->", malformed_message)
check("bad donations refused", duplicate_message == "donation already processed" and malformed_message == "donation ID, donor and title are required")
print()

print("=" * 60)
print("TASK 5 - donation audit CSV")
print("=" * 60)
fields = export_donations(REPORT, desk.records)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    audit_text = handle.read()
print("CSV header ->", audit_text.splitlines()[0])
print("donation rows ->", len(audit_text.splitlines()) - 1)
print("accepted and rejected statuses recorded ->", "accepted" in audit_text and "rejected" in audit_text)
print("receipt field present ->", "receipt_id" in fields)
check("audit exports all processed donations", len(audit_text.splitlines()) == len(donations) + 1)
print()

print("=" * 60)
print("TASK 6 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary donation report removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
