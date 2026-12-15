# ============================================================
# Project 112 - the bookshop manages library memberships
# ============================================================
# What this project teaches:
#   membership tiers       apply explicit duration and fee rules
#   date arithmetic        calculate expiry without using today's clock
#   eligibility checks     enforce renewal windows and account status
#   renewal history        preserve each extension as an audit event
#   safe transitions       do not renew suspended or expired-too-long accounts
#   validation             reject unknown members, tiers and dates
#   CSV export             write a deterministic membership ledger
#   cleanup                generated ledger is temporary
#
# All fixtures and dates are fixed. No input(), random, network or clock.
#
# Run it:  python project-112-the-bookshop-manages-memberships.py
# ============================================================

import csv
import os
import shutil
import tempfile
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

CHECKS = []
TIERS = {
    "basic": {"duration_days": 365, "fee": Decimal("12.00")},
    "family": {"duration_days": 365, "fee": Decimal("24.00")},
    "student": {"duration_days": 365, "fee": Decimal("6.00")},
}


def check(name, condition):
    """A claim this project is willing to be wrong about."""
    CHECKS.append((name, bool(condition)))
    return bool(condition)


class MembershipError(ValueError):
    """Raised when a membership action violates policy."""


def as_day(value, label):
    try:
        return date.fromisoformat(str(value))
    except (TypeError, ValueError):
        raise MembershipError(label + " must be an ISO date YYYY-MM-DD")


def parse_fee(value):
    try:
        fee = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise MembershipError("fee must be a valid decimal")
    if not fee.is_finite() or fee < 0:
        raise MembershipError("fee must be a finite non-negative amount")
    return fee.quantize(Decimal("0.01"))


class MembershipDesk:
    """Create and renew memberships under a fixed, auditable policy."""

    def __init__(self, renewal_grace_days=30):
        if type(renewal_grace_days) is not int or renewal_grace_days < 0:
            raise MembershipError("grace period must be a non-negative integer")
        self.renewal_grace_days = renewal_grace_days
        self.members = {}
        self.history = []

    def enroll(self, member_id, name, tier, start_date):
        member_id = str(member_id).strip()
        name = str(name).strip()
        if not member_id or member_id in self.members:
            raise MembershipError("member IDs must be unique and non-empty")
        if not name:
            raise MembershipError("member name is required")
        if tier not in TIERS:
            raise MembershipError("unknown membership tier")
        starts = as_day(start_date, "start date")
        expiry = starts + timedelta(days=TIERS[tier]["duration_days"])
        member = {
            "member_id": member_id,
            "name": name,
            "tier": tier,
            "start_date": starts.isoformat(),
            "expiry_date": expiry.isoformat(),
            "status": "active",
            "renewal_count": 0,
        }
        self.members[member_id] = member
        self.history.append({
            "member_id": member_id, "action": "enrolled", "action_date": starts.isoformat(),
            "tier": tier, "fee": TIERS[tier]["fee"], "old_expiry": "",
            "new_expiry": expiry.isoformat(), "status": "active",
        })
        return dict(member)

    def renew(self, member_id, renewal_date, fee=None):
        if member_id not in self.members:
            raise MembershipError("member not found")
        member = self.members[member_id]
        if member["status"] != "active":
            raise MembershipError("only active memberships can be renewed")
        renewed_on = as_day(renewal_date, "renewal date")
        old_expiry = date.fromisoformat(member["expiry_date"])
        if renewed_on > old_expiry + timedelta(days=self.renewal_grace_days):
            raise MembershipError("renewal grace period has expired")
        if renewed_on < date.fromisoformat(member["start_date"]):
            raise MembershipError("renewal date cannot precede membership start")
        expected_fee = TIERS[member["tier"]]["fee"]
        actual_fee = expected_fee if fee is None else parse_fee(fee)
        if actual_fee != expected_fee:
            raise MembershipError("fee does not match membership tier")
        new_start = old_expiry if renewed_on <= old_expiry else renewed_on
        new_expiry = new_start + timedelta(days=TIERS[member["tier"]]["duration_days"])
        member["expiry_date"] = new_expiry.isoformat()
        member["renewal_count"] += 1
        self.history.append({
            "member_id": member_id, "action": "renewed", "action_date": renewed_on.isoformat(),
            "tier": member["tier"], "fee": actual_fee, "old_expiry": old_expiry.isoformat(),
            "new_expiry": new_expiry.isoformat(), "status": member["status"],
        })
        return dict(member)

    def suspend(self, member_id, action_date):
        if member_id not in self.members:
            raise MembershipError("member not found")
        member = self.members[member_id]
        if member["status"] != "active":
            raise MembershipError("only active memberships can be suspended")
        action_day = as_day(action_date, "action date")
        member["status"] = "suspended"
        self.history.append({
            "member_id": member_id, "action": "suspended", "action_date": action_day.isoformat(),
            "tier": member["tier"], "fee": Decimal("0.00"), "old_expiry": member["expiry_date"],
            "new_expiry": member["expiry_date"], "status": member["status"],
        })
        return dict(member)


def export_history(path, rows):
    fields = ("member_id", "action", "action_date", "tier", "fee", "old_expiry",
              "new_expiry", "status")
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
print("Q1  how can memberships apply different fee and duration policies")
print("Q2  how should renewal dates extend an existing expiry")
print("Q3  what if a member renews shortly after expiration")
print("Q4  how can the desk prevent invalid fees or suspended renewals")
print("Q5  why preserve each enrollment and renewal action")
print("Q6  how can membership changes be audited later")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  define named tiers with explicit fees and durations")
print("Q2  start the next period at the later of renewal day and expiry")
print("Q3  allow renewal only within the configured grace window")
print("Q4  validate tier fees and require active account status")
print("Q5  an append-only history explains every state change")
print("Q6  export member, action, dates, fee and status")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================
print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - enroll members in different tiers")
print("TASK 2 - renew inside the grace period")
print("TASK 3 - preserve dates and renewal history")
print("TASK 4 - suspend an account and reject invalid actions")
print("TASK 5 - export the membership audit log")
print("TASK 6 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project112_")
REPORT = os.path.join(WORK, "membership-history.csv")
desk = MembershipDesk(renewal_grace_days=30)

print("=" * 60)
print("TASK 1 - enroll members by tier")
print("=" * 60)
mina = desk.enroll("M001", "Mina Haddad", "basic", "2025-12-15")
noor = desk.enroll("M002", "Noor Saleh", "student", "2026-01-01")
print("members enrolled ->", len(desk.members))
print("M001 tier and expiry ->", mina["tier"], mina["expiry_date"])
print("M002 tier and fee ->", noor["tier"], TIERS[noor["tier"]]["fee"])
check("tier dates are deterministic", mina["expiry_date"] == "2026-12-15"
      and noor["expiry_date"] == "2027-01-01")
print()

print("=" * 60)
print("TASK 2 - renew within the grace period")
print("=" * 60)
renewed = desk.renew("M001", "2026-12-10")
print("renewal action date ->", desk.history[-1]["action_date"])
print("previous expiry ->", desk.history[-1]["old_expiry"])
print("new expiry ->", renewed["expiry_date"])
print("fee charged -> ${0}".format(desk.history[-1]["fee"]))
check("grace-period renewal extends from expiry", renewed["expiry_date"] == "2027-12-15"
      and renewed["renewal_count"] == 1)
print()

print("=" * 60)
print("TASK 3 - preserve membership history")
print("=" * 60)
print("history events ->", len(desk.history))
print("member action sequence ->", [row["action"] for row in desk.history if row["member_id"] == "M001"])
check("history records enroll and renewal", [row["action"] for row in desk.history if row["member_id"] == "M001"]
      == ["enrolled", "renewed"])
print()

print("=" * 60)
print("TASK 4 - suspend and reject invalid changes")
print("=" * 60)
desk.suspend("M002", "2026-12-15")
errors = []
for operation in (
    lambda: desk.renew("M002", "2026-12-20"),
    lambda: desk.renew("M001", "2028-02-01"),
    lambda: desk.renew("M001", "2026-12-10", "99.00"),
    lambda: desk.enroll("M003", "Sam", "vip", "2026-12-15"),
):
    try:
        operation()
    except MembershipError as error:
        errors.append(str(error))
    else:
        errors.append("accepted")
print("suspended member renewal ->", errors[0])
print("expired grace period ->", errors[1])
print("wrong tier fee ->", errors[2])
print("unknown tier ->", errors[3])
check("invalid membership actions rejected", errors == [
    "only active memberships can be renewed",
    "renewal grace period has expired",
    "fee does not match membership tier",
    "unknown membership tier",
])
check("rejected renewals did not mutate data", desk.members["M001"]["renewal_count"] == 1
      and desk.members["M001"]["expiry_date"] == "2027-12-15")
print()

print("=" * 60)
print("TASK 5 - export the membership audit log")
print("=" * 60)
fields = export_history(REPORT, desk.history)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("audit rows ->", len(report_text.splitlines()) - 1)
print("renewal CSV row ->", report_text.splitlines()[3])
check("CSV records all state changes", len(report_text.splitlines()) == len(desk.history) + 1
      and "renewed" in report_text.splitlines()[3])
check("CSV includes policy audit fields", "fee" in fields and "old_expiry" in fields and "status" in fields)
print()

print("=" * 60)
print("TASK 6 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary membership history removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
