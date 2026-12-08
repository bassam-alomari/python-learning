# ============================================================
# Project 97 - the bookshop routes inter-branch loan requests
# ============================================================
# What this project teaches:
#   branch lookup       locate a copy held at another branch
#   transfer request    request a copy for a member's home branch
#   status workflow     requested, in transit, arrived, cancelled
#   availability guard  do not route a copy already loaned/in transit
#   state transitions  move a request through valid steps only
#   CSV audit           export branch transfer request history
#   deterministic      fixed branch, copy and request fixtures
#   cleanup              report file is temporary
#
# Run it:  python project-97-the-bookshop-routes-interbranch-requests.py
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


class InterbranchError(ValueError):
    """Raised when an inter-branch copy request is invalid."""


class BranchDesk:
    """Track copy locations and transfer requests between branches."""

    def __init__(self, branches, copies):
        self.branches = set(branches)
        self.copies = {copy["copy_id"]: dict(copy) for copy in copies}
        self.requests = []
        self.next_id = 1

    def request_copy(self, member_id, home_branch, copy_id):
        if not member_id.strip():
            raise InterbranchError("member ID is required")
        if home_branch not in self.branches:
            raise InterbranchError("home branch not found")
        copy = self._copy(copy_id)
        if copy["status"] != "available":
            raise InterbranchError("copy is not available")
        if copy["branch"] == home_branch:
            raise InterbranchError("copy is already at the home branch")
        if any(row["member_id"] == member_id and row["copy_id"] == copy_id
               and row["status"] in ("requested", "in transit", "arrived")
               for row in self.requests):
            raise InterbranchError("active request already exists")
        request = {
            "request_id": "IB{0:03d}".format(self.next_id),
            "member_id": member_id,
            "copy_id": copy_id,
            "title": copy["title"],
            "from_branch": copy["branch"],
            "to_branch": home_branch,
            "status": "requested",
        }
        self.next_id += 1
        copy["status"] = "in transit"
        self.requests.append(request)
        return dict(request)

    def dispatch(self, request_id):
        row = self._request(request_id)
        if row["status"] != "requested":
            raise InterbranchError("request is not awaiting dispatch")
        row["status"] = "in transit"
        return dict(row)

    def arrive(self, request_id):
        row = self._request(request_id)
        if row["status"] != "in transit":
            raise InterbranchError("request is not in transit")
        row["status"] = "arrived"
        copy = self._copy(row["copy_id"])
        copy["branch"] = row["to_branch"]
        copy["status"] = "available"
        return dict(row)

    def cancel(self, request_id):
        row = self._request(request_id)
        if row["status"] not in ("requested", "in transit"):
            raise InterbranchError("request cannot be cancelled now")
        row["status"] = "cancelled"
        copy = self._copy(row["copy_id"])
        copy["status"] = "available"
        return dict(row)

    def _copy(self, copy_id):
        copy = self.copies.get(copy_id)
        if copy is None:
            raise InterbranchError("copy not found")
        return copy

    def _request(self, request_id):
        row = next((item for item in self.requests if item["request_id"] == request_id), None)
        if row is None:
            raise InterbranchError("request not found")
        return row


def export_transfers(path, requests):
    fields = ("request_id", "member_id", "copy_id", "title", "from_branch", "to_branch", "status")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(requests)
    return fields


# ============================================================
# PART A - the questions
# ============================================================

print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  what if a member needs a copy held at another branch")
print("Q2  how can the copy be moved without losing its location")
print("Q3  what are the stages of an inter-branch request")
print("Q4  why reject an already unavailable copy")
print("Q5  what should happen if a transfer is cancelled")
print("Q6  how can staff review transfer history")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  create a request from the holding branch to the home branch")
print("Q2  track state changes and update the copy only on arrival")
print("Q3  requested, in transit, arrived or cancelled")
print("Q4  one physical copy cannot serve two requests at once")
print("Q5  close the request and make the copy available again")
print("Q6  export request IDs, branches and statuses")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================

print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - define branches and copy locations")
print("TASK 2 - request a copy from another branch")
print("TASK 3 - dispatch and receive the transfer")
print("TASK 4 - reject duplicate and unavailable-copy requests")
print("TASK 5 - cancel a transfer and release its copy")
print("TASK 6 - export the transfer log to CSV")
print("TASK 7 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project97_")
REPORT = os.path.join(WORK, "interbranch-transfers.csv")
desk = BranchDesk(
    ["Central", "North", "South"],
    [
        {"copy_id": "C101", "title": "Dune", "branch": "North", "status": "available"},
        {"copy_id": "C102", "title": "Kindred", "branch": "South", "status": "available"},
        {"copy_id": "C103", "title": "Neuromancer", "branch": "Central", "status": "loaned"},
    ],
)

print("=" * 60)
print("TASK 1 - branch map")
print("=" * 60)
print("branches ->", ", ".join(sorted(desk.branches)))
print("Dune starts at ->", desk.copies["C101"]["branch"])
print("copies tracked ->", len(desk.copies))
print()

print("=" * 60)
print("TASK 2 - request a transfer")
print("=" * 60)
request = desk.request_copy("M001", "Central", "C101")
print("request ID ->", request["request_id"])
print("route ->", request["from_branch"], "to", request["to_branch"])
print("copy status ->", desk.copies["C101"]["status"])
print()

print("=" * 60)
print("TASK 3 - dispatch and arrival")
print("=" * 60)
dispatched = desk.dispatch(request["request_id"])
arrived = desk.arrive(request["request_id"])
print("dispatched status ->", dispatched["status"])
print("arrived status ->", arrived["status"])
print("copy location after arrival ->", desk.copies["C101"]["branch"])
print("copy available after arrival ->", desk.copies["C101"]["status"])
check("transfer updates location on arrival", desk.copies["C101"]["branch"] == "Central" and desk.copies["C101"]["status"] == "available")
print()

print("=" * 60)
print("TASK 4 - reject invalid requests")
print("=" * 60)
messages = []
for member, branch, copy_id in (("M002", "Central", "C101"),
                                ("M002", "Central", "C103"),
                                ("M003", "Unknown", "C102")):
    try:
        desk.request_copy(member, branch, copy_id)
    except InterbranchError as error:
        messages.append(str(error))
    else:
        messages.append("accepted")
print("already-at-home copy ->", messages[0])
print("loaned copy ->", messages[1])
print("unknown branch ->", messages[2])
check("invalid transfers rejected", messages == ["copy is already at the home branch", "copy is not available", "home branch not found"])
print()

print("=" * 60)
print("TASK 5 - cancellation releases a copy")
print("=" * 60)
cancel_request = desk.request_copy("M002", "Central", "C102")
cancelled = desk.cancel(cancel_request["request_id"])
print("cancelled status ->", cancelled["status"])
print("copy restored to available ->", desk.copies["C102"]["status"])
print("original branch retained ->", desk.copies["C102"]["branch"])
check("cancel restores source copy", cancelled["status"] == "cancelled" and desk.copies["C102"]["branch"] == "South" and desk.copies["C102"]["status"] == "available")
print()

print("=" * 60)
print("TASK 6 - export transfer history")
print("=" * 60)
fields = export_transfers(REPORT, desk.requests)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("transfer rows ->", len(report_text.splitlines()) - 1)
print("arrived state exported ->", "arrived" in report_text)
print("cancelled state exported ->", "cancelled" in report_text)
check("all transfer records exported", len(report_text.splitlines()) == len(desk.requests) + 1 and "status" in fields)
print()

print("=" * 60)
print("TASK 7 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary transfer report removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
