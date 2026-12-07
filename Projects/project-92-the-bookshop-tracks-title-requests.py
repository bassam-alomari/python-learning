# ============================================================
# Project 92 - the bookshop tracks requests for unavailable books
# ============================================================
# What this project teaches:
#   title requests      capture a member's request for a missing title
#   normalized matching treat spacing/case consistently
#   FIFO queue          serve requests in arrival order
#   availability check  notify the next member when a copy arrives
#   status lifecycle    waiting, ready, fulfilled or cancelled
#   duplicate guard     one active request per member/title
#   CSV audit           export the full request history
#   cleanup             temporary report is removed
#
# Everything uses local fixed data. No input(), network, random or clock.
#
# Run it:  python project-92-the-bookshop-tracks-title-requests.py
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


class TitleRequestError(ValueError):
    """Raised when a title request transition is invalid."""


class TitleRequestDesk:
    """Maintain a FIFO request list for titles not currently in stock."""

    def __init__(self, known_titles, available_copies=None):
        self.known_titles = {" ".join(title.split()).casefold(): " ".join(title.split())
                             for title in known_titles}
        self.available = {key: int(value) for key, value in (available_copies or {}).items()}
        self.requests = []
        self.next_id = 1

    def request(self, member_id, title):
        key = " ".join(title.split()).casefold()
        if not member_id.strip():
            raise TitleRequestError("member ID is required")
        if key not in self.known_titles:
            raise TitleRequestError("title not in catalogue")
        duplicate = any(row["member_id"] == member_id and row["title_key"] == key
                        and row["status"] in ("waiting", "ready") for row in self.requests)
        if duplicate:
            raise TitleRequestError("member already has an active request")
        if self.available.get(key, 0) > 0:
            raise TitleRequestError("title is currently available; use checkout")
        row = {
            "request_id": "T{0:03d}".format(self.next_id),
            "member_id": member_id,
            "title": self.known_titles[key],
            "title_key": key,
            "status": "waiting",
            "sequence": self.next_id,
        }
        self.next_id += 1
        self.requests.append(row)
        return dict(row)

    def copy_arrived(self, title):
        """Increase stock and mark the oldest waiting request ready."""
        key = " ".join(title.split()).casefold()
        if key not in self.known_titles:
            raise TitleRequestError("title not in catalogue")
        self.available[key] = self.available.get(key, 0) + 1
        waiting = next((row for row in self.requests
                        if row["title_key"] == key and row["status"] == "waiting"), None)
        if waiting is None:
            return None
        waiting["status"] = "ready"
        return dict(waiting)

    def collect(self, request_id):
        row = self._get(request_id)
        if row["status"] != "ready":
            raise TitleRequestError("request is not ready for pickup")
        key = row["title_key"]
        if self.available.get(key, 0) <= 0:
            raise TitleRequestError("no available copy to collect")
        self.available[key] -= 1
        row["status"] = "fulfilled"
        return dict(row)

    def cancel(self, request_id):
        row = self._get(request_id)
        if row["status"] not in ("waiting", "ready"):
            raise TitleRequestError("request is already closed")
        if row["status"] == "ready":
            key = row["title_key"]
            self.available[key] = self.available.get(key, 0) + 1
        row["status"] = "cancelled"
        return dict(row)

    def _get(self, request_id):
        row = next((item for item in self.requests if item["request_id"] == request_id), None)
        if row is None:
            raise TitleRequestError("request not found")
        return row

    def history(self):
        return [{key: value for key, value in row.items() if key not in ("title_key", "sequence")}
                for row in self.requests]


def export_requests(path, rows):
    fields = ("request_id", "member_id", "title", "status")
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
print("Q1  what can a member do when a title is unavailable")
print("Q2  who is notified when a copy arrives")
print("Q3  how do we avoid duplicate requests")
print("Q4  what happens when the first member collects the book")
print("Q5  can a ready member cancel and release the copy")
print("Q6  how can staff audit request outcomes")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  join the title's waiting list")
print("Q2  the earliest active request in FIFO order")
print("Q3  allow only one active member/title request")
print("Q4  reduce available stock and mark the request fulfilled")
print("Q5  yes, cancellation releases the held copy")
print("Q6  export the status history to CSV")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================

print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - request an unavailable title")
print("TASK 2 - preserve FIFO order")
print("TASK 3 - arrival makes the first request ready")
print("TASK 4 - pickup fulfills the request and consumes stock")
print("TASK 5 - cancel a ready request and release the copy")
print("TASK 6 - reject duplicate and invalid transitions")
print("TASK 7 - export request history")
print("TASK 8 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project92_")
REPORT = os.path.join(WORK, "title-requests.csv")
desk = TitleRequestDesk(["Dune", "Kindred", "Neuromancer"], {"kindred": 1})

print("=" * 60)
print("TASK 1 - request a title that is out of stock")
print("=" * 60)
r1 = desk.request("M001", "  DUNE ")
r2 = desk.request("M002", "Dune")
r3 = desk.request("M003", "Dune")
r4 = desk.request("M004", "Dune")
print("request IDs ->", ", ".join(row["request_id"] for row in (r1, r2, r3, r4)))
print("queue length ->", len(desk.requests))
print("normalized title ->", r1["title"])
print()

print("=" * 60)
print("TASK 2 - duplicate and unavailable checks")
print("=" * 60)
try:
    desk.request("M001", "Dune")
except TitleRequestError as error:
    duplicate_message = str(error)
else:
    duplicate_message = "accepted"
try:
    desk.request("M005", "Kindred")
except TitleRequestError as error:
    available_message = str(error)
else:
    available_message = "accepted"
print("duplicate request ->", duplicate_message)
print("already available ->", available_message)
check("request guards", duplicate_message == "member already has an active request" and available_message == "title is currently available; use checkout")
print()

print("=" * 60)
print("TASK 3 - a copy arrives; FIFO request becomes ready")
print("=" * 60)
ready = desk.copy_arrived("Dune")
print("ready request ->", ready["request_id"])
print("ready member ->", ready["member_id"])
print("ready status ->", ready["status"])
check("oldest request promoted", ready["request_id"] == r1["request_id"] and ready["status"] == "ready")
print()

print("=" * 60)
print("TASK 4 - collect the copy")
print("=" * 60)
fulfilled = desk.collect(r1["request_id"])
print("fulfilled status ->", fulfilled["status"])
print("available copies after pickup ->", desk.available["dune"])
print("next waiting member ->", next(row["member_id"] for row in desk.requests if row["status"] == "waiting"))
check("collection consumes returned stock", fulfilled["status"] == "fulfilled" and desk.available["dune"] == 0)
print()

print("=" * 60)
print("TASK 5 - cancel ready request and release copy")
print("=" * 60)
# A copy arrives for the next member. Cancelling the ready hold
# releases it to general availability; the next person stays waiting.
second_ready = desk.copy_arrived("Dune")
print("second ready member ->", second_ready["member_id"])
cancelled = desk.cancel(second_ready["request_id"])
print("cancelled status ->", cancelled["status"])
print("copy released ->", desk.available["dune"])
next_waiter = next(row["member_id"] for row in desk.requests if row["status"] == "waiting")
print("next waiter remains ->", next_waiter)
check("cancel ready request releases copy", cancelled["status"] == "cancelled" and desk.available["dune"] == 2 and next_waiter == "M003")
print()

print("=" * 60)
print("TASK 6 - reject invalid transitions")
print("=" * 60)
try:
    desk.collect(r2["request_id"])
except TitleRequestError as error:
    premature_message = str(error)
else:
    premature_message = "accepted"
try:
    desk.cancel(cancelled["request_id"])
except TitleRequestError as error:
    closed_message = str(error)
else:
    closed_message = "accepted"
print("collect waiting request ->", premature_message)
print("cancel closed request ->", closed_message)
check("closed-state guards", premature_message == "request is not ready for pickup" and closed_message == "request is already closed")
print()

print("=" * 60)
print("TASK 7 - export request history")
print("=" * 60)
rows = desk.history()
fields = export_requests(REPORT, rows)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("history rows ->", len(report_text.splitlines()) - 1)
print("fulfilled state exported ->", "fulfilled" in report_text)
print("cancelled state exported ->", "cancelled" in report_text)
print("status field present ->", "status" in fields)
check("every request exported", len(report_text.splitlines()) == len(rows) + 1)
print()

print("=" * 60)
print("TASK 8 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary request report removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
