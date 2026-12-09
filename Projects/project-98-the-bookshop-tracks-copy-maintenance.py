# ============================================================
# Project 98 - the bookshop tracks copy repairs and maintenance
# ============================================================
# What this project teaches:
#   issue logging       record a copy's problem and reporter
#   availability        take damaged copies out of circulation
#   repair estimate     calculate parts/labor cost with Decimal
#   completion          return a repaired copy to available stock
#   state guards        reject repairs for unknown/closed tickets
#   audit CSV           export maintenance tickets and costs
#   validation          reject blank descriptions and negative estimates
#   cleanup             generated maintenance report is temporary
#
# Everything uses the standard library and fixed fixtures. No input(),
# random, network or system clock.
#
# Run it:  python project-98-the-bookshop-tracks-copy-maintenance.py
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


class MaintenanceError(ValueError):
    """Raised when a maintenance operation is invalid."""


class MaintenanceDesk:
    """Track physical copy condition, repairs and costs."""

    def __init__(self, copies):
        self.copies = {copy["copy_id"]: dict(copy) for copy in copies}
        self.tickets = []
        self.next_id = 1

    def open_ticket(self, copy_id, reported_by, issue, estimated_cost):
        copy = self._get_copy(copy_id)
        if copy["status"] != "available":
            raise MaintenanceError("copy is not available for maintenance")
        reporter = str(reported_by).strip()
        description = str(issue).strip()
        if not reporter or not description:
            raise MaintenanceError("reporter and issue are required")
        try:
            estimate = Decimal(str(estimated_cost)).quantize(CENT, rounding=ROUND_HALF_UP)
        except (InvalidOperation, ValueError):
            raise MaintenanceError("repair estimate must be numeric")
        if not estimate.is_finite() or estimate < 0:
            raise MaintenanceError("repair estimate cannot be negative")
        ticket = {
            "ticket_id": "MT{0:03d}".format(self.next_id),
            "copy_id": copy_id,
            "title": copy["title"],
            "reported_by": reporter,
            "issue": description,
            "estimate": estimate,
            "actual_cost": None,
            "status": "open",
        }
        self.next_id += 1
        copy["status"] = "maintenance"
        self.tickets.append(ticket)
        return dict(ticket)

    def complete(self, ticket_id, actual_cost=None):
        ticket = self._get_ticket(ticket_id)
        if ticket["status"] != "open":
            raise MaintenanceError("maintenance ticket is not open")
        if actual_cost is None:
            actual = ticket["estimate"]
        else:
            try:
                actual = Decimal(str(actual_cost)).quantize(CENT, rounding=ROUND_HALF_UP)
            except (InvalidOperation, ValueError):
                raise MaintenanceError("actual cost must be numeric")
            if not actual.is_finite() or actual < 0:
                raise MaintenanceError("actual cost cannot be negative")
        ticket["actual_cost"] = actual
        ticket["status"] = "completed"
        self.copies[ticket["copy_id"]]["status"] = "available"
        return dict(ticket)

    def _get_copy(self, copy_id):
        if copy_id not in self.copies:
            raise MaintenanceError("copy not found")
        return self.copies[copy_id]

    def _get_ticket(self, ticket_id):
        ticket = next((row for row in self.tickets if row["ticket_id"] == ticket_id), None)
        if ticket is None:
            raise MaintenanceError("maintenance ticket not found")
        return ticket


def export_maintenance(path, tickets):
    fields = ("ticket_id", "copy_id", "title", "reported_by", "issue", "estimate", "actual_cost", "status")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for ticket in tickets:
            row = dict(ticket)
            row["estimate"] = "{0:.2f}".format(row["estimate"])
            row["actual_cost"] = "" if row["actual_cost"] is None else "{0:.2f}".format(row["actual_cost"])
            writer.writerow(row)
    return fields


# ============================================================
# PART A - the questions
# ============================================================

print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  what happens when a copy is reported damaged")
print("Q2  why take it out of circulation during repair")
print("Q3  how is a repair estimate tracked")
print("Q4  what happens when maintenance is completed")
print("Q5  why record actual cost as well as estimated cost")
print("Q6  how can staff review maintenance history")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  create a maintenance ticket")
print("Q2  do not lend a copy that is being repaired")
print("Q3  record a Decimal estimate per ticket")
print("Q4  close the ticket and return the copy to available stock")
print("Q5  compare estimate with the final repair expense")
print("Q6  export tickets and costs to an audit CSV")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================

print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - prepare physical copy records")
print("TASK 2 - open a repair ticket and hold the copy")
print("TASK 3 - complete the repair with actual cost")
print("TASK 4 - reject lending/repair transitions while unavailable")
print("TASK 5 - reject invalid estimates and missing copy IDs")
print("TASK 6 - export maintenance history to CSV")
print("TASK 7 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project98_")
REPORT = os.path.join(WORK, "maintenance-log.csv")
desk = MaintenanceDesk([
    {"copy_id": "C101", "title": "Dune", "status": "available"},
    {"copy_id": "C102", "title": "Kindred", "status": "available"},
])

print("=" * 60)
print("TASK 1 - starting copy inventory")
print("=" * 60)
print("copies ->", len(desk.copies))
print("Dune state ->", desk.copies["C101"]["status"])
print()

print("=" * 60)
print("TASK 2 - open maintenance ticket")
print("=" * 60)
ticket = desk.open_ticket("C101", "Amina", "loose cover", "4.75")
print("ticket ID ->", ticket["ticket_id"])
print("issue ->", ticket["issue"])
print("estimate -> ${0:.2f}".format(ticket["estimate"]))
print("copy state during repair ->", desk.copies["C101"]["status"])
check("ticket removes copy from circulation", ticket["status"] == "open" and desk.copies["C101"]["status"] == "maintenance")
print()

print("=" * 60)
print("TASK 3 - complete maintenance")
print("=" * 60)
completed = desk.complete(ticket["ticket_id"], "5.25")
print("ticket status ->", completed["status"])
print("actual repair cost -> ${0:.2f}".format(completed["actual_cost"]))
print("copy state after repair ->", desk.copies["C101"]["status"])
print("estimate variance -> ${0:.2f}".format(completed["actual_cost"] - completed["estimate"]))
check("completed copy available", completed["status"] == "completed" and desk.copies["C101"]["status"] == "available")
print()

print("=" * 60)
print("TASK 4 - prevent invalid state changes")
print("=" * 60)
try:
    desk.complete(ticket["ticket_id"])
except MaintenanceError as error:
    repeat_message = str(error)
else:
    repeat_message = "accepted"
try:
    desk.open_ticket("C101", "Omar", "new damage", -1)
except MaintenanceError as error:
    negative_message = str(error)
else:
    negative_message = "accepted"
print("repeat completion ->", repeat_message)
print("negative estimate ->", negative_message)
check("invalid maintenance actions refused", repeat_message == "maintenance ticket is not open" and negative_message == "repair estimate cannot be negative")
print()

print("=" * 60)
print("TASK 5 - unknown copy and duplicate repair attempt")
print("=" * 60)
try:
    desk.open_ticket("C999", "Lina", "missing copy", 1)
except MaintenanceError as error:
    unknown_message = str(error)
else:
    unknown_message = "accepted"
print("unknown copy ->", unknown_message)
print("known copy restored to lending ->", desk.copies["C101"]["status"] == "available")
check("unknown copy rejected", unknown_message == "copy not found")
print()

print("=" * 60)
print("TASK 6 - export maintenance history")
print("=" * 60)
fields = export_maintenance(REPORT, desk.tickets)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("ticket rows ->", len(report_text.splitlines()) - 1)
print("actual cost exported ->", "5.25" in report_text)
print("status field included ->", "status" in fields)
check("maintenance ticket exported", len(report_text.splitlines()) == len(desk.tickets) + 1)
print()

print("=" * 60)
print("TASK 7 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary maintenance report removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
