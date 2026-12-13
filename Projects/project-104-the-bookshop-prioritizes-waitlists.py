# ============================================================
# Project 104 - the bookshop prioritizes fair waitlists
# ============================================================
# What this project teaches:
#   priority tiers      rank requests by explicit member priority
#   FIFO within tier    preserve request order among equal priorities
#   stable sequencing   assign a monotonic queue number
#   duplicate guard     prevent a member joining the same title twice
#   promotion           offer an arriving copy to the next ranked request
#   reasons             explain priority and tie-break order
#   CSV export          save the ordered queue and status
#   cleanup             generated queue report is temporary
#
# All fixtures are fixed. No input(), random, network or clock.
#
# Run it:  python project-104-the-bookshop-prioritizes-waitlists.py
# ============================================================

import csv
import os
import shutil
import tempfile

CHECKS = []
PRIORITY_RANK = {"standard": 1, "student": 2, "staff": 3}


def check(name, condition):
    """A claim this project is willing to be wrong about."""
    CHECKS.append((name, bool(condition)))
    return bool(condition)


class WaitlistError(ValueError):
    """Raised when a waitlist operation is invalid."""


class PriorityWaitlist:
    """Maintain a priority-ordered, FIFO-within-tier title queue."""

    def __init__(self, titles):
        self.titles = {" ".join(title.split()).casefold(): " ".join(title.split()) for title in titles}
        self.entries = []
        self.next_sequence = 1

    def join(self, member_id, title, tier="standard"):
        key = " ".join(title.split()).casefold()
        if not member_id.strip():
            raise WaitlistError("member ID is required")
        if key not in self.titles:
            raise WaitlistError("title not in catalogue")
        if tier not in PRIORITY_RANK:
            raise WaitlistError("unknown priority tier")
        if any(row["member_id"] == member_id and row["title_key"] == key
               and row["status"] in ("waiting", "ready") for row in self.entries):
            raise WaitlistError("member already has an active request")
        row = {
            "request_id": "W{0:03d}".format(self.next_sequence),
            "member_id": member_id,
            "title": self.titles[key],
            "title_key": key,
            "tier": tier,
            "priority_rank": PRIORITY_RANK[tier],
            "sequence": self.next_sequence,
            "status": "waiting",
        }
        self.next_sequence += 1
        self.entries.append(row)
        return dict(row)

    def ordered(self, title):
        key = " ".join(title.split()).casefold()
        active = [row for row in self.entries if row["title_key"] == key and row["status"] == "waiting"]
        return sorted(active, key=lambda row: (-row["priority_rank"], row["sequence"]))

    def copy_arrived(self, title):
        """Promote the highest-priority, earliest request."""
        key = " ".join(title.split()).casefold()
        if key not in self.titles:
            raise WaitlistError("title not in catalogue")
        queue = self.ordered(title)
        if not queue:
            return None
        queue[0]["status"] = "ready"
        return dict(queue[0])

    def cancel(self, request_id):
        row = next((entry for entry in self.entries if entry["request_id"] == request_id), None)
        if row is None:
            raise WaitlistError("request not found")
        if row["status"] not in ("waiting", "ready"):
            raise WaitlistError("request is already closed")
        row["status"] = "cancelled"
        return dict(row)

    def report_rows(self, title):
        return [{key: value for key, value in row.items() if key != "title_key"}
                for row in self.ordered(title)]


def export_waitlist(path, rows):
    fields = ("position", "request_id", "member_id", "title", "tier", "priority_rank", "sequence", "status")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for position, row in enumerate(rows, start=1):
            writer.writerow({"position": position, **{key: row[key] for key in fields if key != "position"}})
    return fields


# ============================================================
# PART A - the questions
# ============================================================

print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  what if several members wait for one unavailable title")
print("Q2  how can staff handle priority groups fairly")
print("Q3  how are ties within one group decided")
print("Q4  who receives a returned copy first")
print("Q5  why record the priority rule")
print("Q6  how can the ordered queue be audited")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  apply a declared priority tier, then FIFO")
print("Q2  use explicit tier ranks, not ad hoc manual choices")
print("Q3  use the original queue sequence")
print("Q4  highest priority, earliest request")
print("Q5  transparent rules make service explainable")
print("Q6  export position, tier, sequence and status")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================

print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - define members, titles and priority tiers")
print("TASK 2 - add requests in mixed priority order")
print("TASK 3 - verify priority first and FIFO ties second")
print("TASK 4 - promote the next member when stock arrives")
print("TASK 5 - reject duplicate or invalid requests")
print("TASK 6 - export the ordered queue to CSV")
print("TASK 7 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project104_")
REPORT = os.path.join(WORK, "priority-waitlist.csv")
queue = PriorityWaitlist(["Dune", "Kindred"])

print("=" * 60)
print("TASK 1 - add members to a waitlist")
print("=" * 60)
standard = queue.join("M001", "Dune", "standard")
student_first = queue.join("M002", "Dune", "student")
student_second = queue.join("M003", "Dune", "student")
staff = queue.join("M004", "Dune", "staff")
print("requests added ->", len(queue.entries))
print("priority tiers ->", ", ".join(sorted(PRIORITY_RANK)))
print("first request sequence ->", standard["sequence"])
print()

print("=" * 60)
print("TASK 2 - priority rank then FIFO order")
print("=" * 60)
ordered = queue.ordered("Dune")
print("wait order ->", " > ".join(row["member_id"] for row in ordered))
print("priority ranks ->", [row["priority_rank"] for row in ordered])
print("student tie order ->", [row["member_id"] for row in ordered if row["tier"] == "student"])
check("priority and FIFO stable", [row["member_id"] for row in ordered] == ["M004", "M002", "M003", "M001"])
print()

print("=" * 60)
print("TASK 3 - arriving copy goes to the front")
print("=" * 60)
ready = queue.copy_arrived("Dune")
print("ready request ->", ready["request_id"])
print("ready member ->", ready["member_id"])
print("ready tier ->", ready["tier"])
check("highest tier promoted first", ready["member_id"] == "M004" and ready["status"] == "ready")
print()

print("=" * 60)
print("TASK 4 - request validation")
print("=" * 60)
errors = []
for member, title, tier in (("M002", "Dune", "student"),
                            ("M005", "Dune", "unknown"),
                            ("M006", "Missing Book", "standard")):
    try:
        queue.join(member, title, tier)
    except WaitlistError as error:
        errors.append(str(error))
    else:
        errors.append("accepted")
print("duplicate request ->", errors[0])
print("unknown tier ->", errors[1])
print("unknown title ->", errors[2])
check("invalid requests blocked", errors == ["member already has an active request", "unknown priority tier", "title not in catalogue"])
print()

print("=" * 60)
print("TASK 5 - report ordered waiting requests")
print("=" * 60)
rows = queue.report_rows("Dune")
print("waiting rows ->", len(rows))
print("first waiting member ->", rows[0]["member_id"])
print("ready request is not in waiting list ->", all(row["status"] == "waiting" for row in rows))
print()

print("=" * 60)
print("TASK 6 - export queue positions")
print("=" * 60)
fields = export_waitlist(REPORT, rows)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("CSV request rows ->", len(report_text.splitlines()) - 1)
print("position and tier fields ->", "position" in fields and "tier" in fields)
print("highest priority is first ->", check("CSV preserves priority order", report_text.splitlines()[1].startswith("1,W002,M002")))
check("queue report row count", len(report_text.splitlines()) == len(rows) + 1)
print()

print("=" * 60)
print("TASK 7 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary priority queue removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
