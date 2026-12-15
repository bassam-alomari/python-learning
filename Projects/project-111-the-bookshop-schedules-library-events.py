# ============================================================
# Project 111 - the bookshop schedules library events
# ============================================================
# What this project teaches:
#   time intervals          model event start and end times
#   conflict detection      prevent overlapping room bookings
#   room capacity           choose a room that fits attendance
#   deterministic assignment prefer the smallest suitable room
#   safe scheduling         do not partially reserve a failed event
#   validation              reject malformed times and duplicate IDs
#   CSV export              save an auditable room schedule
#   cleanup                 generated schedule is temporary
#
# All fixtures are fixed. No input(), random, network or clock.
#
# Run it:  python project-111-the-bookshop-schedules-library-events.py
# ============================================================

import csv
import os
import shutil
import tempfile
from datetime import datetime

CHECKS = []
TIME_FORMAT = "%H:%M"


def check(name, condition):
    """A claim this project is willing to be wrong about."""
    CHECKS.append((name, bool(condition)))
    return bool(condition)


class ScheduleError(ValueError):
    """Raised when an event cannot be scheduled safely."""


def parse_time(value, label):
    try:
        return datetime.strptime(value, TIME_FORMAT).time()
    except (TypeError, ValueError):
        raise ScheduleError(label + " must use 24-hour HH:MM time")


class EventScheduler:
    """Assign library events to available rooms without time conflicts."""

    def __init__(self, rooms):
        if not rooms:
            raise ScheduleError("at least one room is required")
        self.rooms = {}
        for name, capacity in rooms.items():
            clean_name = str(name).strip()
            if not clean_name or clean_name in self.rooms:
                raise ScheduleError("room names must be unique and non-empty")
            if type(capacity) is not int or capacity <= 0:
                raise ScheduleError("room capacity must be a positive integer")
            self.rooms[clean_name] = capacity
        self.events = []
        self.event_ids = set()

    @staticmethod
    def overlaps(start, end, other_start, other_end):
        """Adjacent bookings are allowed; a shared boundary is not overlap."""
        return start < other_end and other_start < end

    def schedule(self, event_id, title, start, end, attendees):
        event_id = str(event_id).strip()
        title = str(title).strip()
        if not event_id or event_id in self.event_ids:
            raise ScheduleError("event IDs must be unique and non-empty")
        if not title:
            raise ScheduleError("event title is required")
        start_time = parse_time(start, "start time")
        end_time = parse_time(end, "end time")
        if end_time <= start_time:
            raise ScheduleError("event end must be later than start on the same day")
        if type(attendees) is not int or attendees <= 0:
            raise ScheduleError("attendee count must be a positive integer")
        candidates = sorted((name for name, capacity in self.rooms.items() if capacity >= attendees),
                            key=lambda name: (self.rooms[name], name.casefold()))
        for room in candidates:
            conflict = any(row["room"] == room and self.overlaps(
                start_time, end_time, parse_time(row["start"], "stored start"),
                parse_time(row["end"], "stored end")) for row in self.events)
            if not conflict:
                row = {
                    "event_id": event_id,
                    "title": title,
                    "start": start_time.strftime(TIME_FORMAT),
                    "end": end_time.strftime(TIME_FORMAT),
                    "attendees": attendees,
                    "room": room,
                    "room_capacity": self.rooms[room],
                    "seats_remaining": self.rooms[room] - attendees,
                    "status": "scheduled",
                }
                self.events.append(row)
                self.event_ids.add(event_id)
                return dict(row)
        if not candidates:
            raise ScheduleError("no room has enough capacity")
        raise ScheduleError("no suitable room is free for this time")

    def room_schedule(self, room):
        if room not in self.rooms:
            raise ScheduleError("unknown room")
        return sorted((dict(row) for row in self.events if row["room"] == room),
                      key=lambda row: (row["start"], row["event_id"]))


def export_schedule(path, rows):
    fields = ("event_id", "title", "start", "end", "attendees", "room",
              "room_capacity", "seats_remaining", "status")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in sorted(rows, key=lambda item: (item["start"], item["room"].casefold(), item["event_id"])):
            writer.writerow({key: str(row[key]) for key in fields})
    return fields


# ============================================================
# PART A - the questions
# ============================================================
print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  how can several events share library space safely")
print("Q2  what counts as overlapping room reservations")
print("Q3  how can a room fit the expected audience")
print("Q4  what if the best-fit room is already booked")
print("Q5  how can failed requests avoid leaving partial reservations")
print("Q6  how can staff review the final day schedule")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  compare each event interval with room bookings")
print("Q2  two intervals overlap when each starts before the other ends")
print("Q3  only consider rooms whose capacity meets attendance")
print("Q4  try the next suitable room in deterministic order")
print("Q5  reserve only after a free suitable room is found")
print("Q6  export sorted events with room and capacity details")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================
print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - define rooms and capacities")
print("TASK 2 - schedule a mixture of events")
print("TASK 3 - detect overlap and use room capacity")
print("TASK 4 - reject invalid event details safely")
print("TASK 5 - export the event schedule")
print("TASK 6 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project111_")
REPORT = os.path.join(WORK, "library-events.csv")
scheduler = EventScheduler({"Reading Room": 12, "Community Hall": 40, "Study Room": 20})

print("=" * 60)
print("TASK 1 - rooms and capacities")
print("=" * 60)
print("rooms ->", scheduler.rooms)
print("room count ->", len(scheduler.rooms))
print()

print("=" * 60)
print("TASK 2 - schedule events")
print("=" * 60)
events = [
    scheduler.schedule("E001", "Story Time", "09:00", "10:00", 10),
    scheduler.schedule("E002", "Book Club", "09:30", "10:30", 18),
    scheduler.schedule("E003", "Author Talk", "10:00", "11:00", 35),
    scheduler.schedule("E004", "Writing Workshop", "11:00", "12:30", 20),
]
for row in events:
    print("{0} {1} {2}-{3} -> {4}; {5} seats left".format(
        row["event_id"], row["title"], row["start"], row["end"], row["room"], row["seats_remaining"]))
check("best-fit room assignment", [row["room"] for row in events]
      == ["Reading Room", "Study Room", "Community Hall", "Study Room"])
print()

print("=" * 60)
print("TASK 3 - intervals and room schedule")
print("=" * 60)
print("Study Room bookings ->", [(row["title"], row["start"], row["end"])
      for row in scheduler.room_schedule("Study Room")])
print("adjacent end/start counts as conflict ->",
      scheduler.overlaps(parse_time("10:00", "start"), parse_time("11:00", "end"),
                         parse_time("11:00", "start"), parse_time("12:00", "end")))
check("adjacent bookings are allowed", not scheduler.overlaps(
    parse_time("10:00", "start"), parse_time("11:00", "end"),
    parse_time("11:00", "start"), parse_time("12:00", "end")))
check("room capacities respected", all(row["attendees"] <= row["room_capacity"] for row in events))
print()

print("=" * 60)
print("TASK 4 - reject conflicts and invalid requests")
print("=" * 60)
errors = []
for event_id, title, start, end, attendees in (
    ("E005", "Overlapping Club", "09:15", "10:15", 10),
    ("E006", "Oversized Group", "13:00", "14:00", 50),
    ("E007", "Backwards Time", "15:00", "14:00", 5),
    ("E002", "Duplicate ID", "13:00", "14:00", 5),
):
    try:
        scheduler.schedule(event_id, title, start, end, attendees)
    except ScheduleError as error:
        errors.append(str(error))
    else:
        errors.append("accepted")
print("time overlap ->", errors[0])
print("room capacity ->", errors[1])
print("invalid duration ->", errors[2])
print("duplicate event ID ->", errors[3])
check("invalid events rejected", errors == [
    "no suitable room is free for this time",
    "no room has enough capacity",
    "event end must be later than start on the same day",
    "event IDs must be unique and non-empty",
])
check("failed requests leave schedule untouched", len(scheduler.events) == 4)
print()

print("=" * 60)
print("TASK 5 - export the schedule")
print("=" * 60)
fields = export_schedule(REPORT, scheduler.events)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("scheduled event rows ->", len(report_text.splitlines()) - 1)
print("first schedule row ->", report_text.splitlines()[1])
check("CSV row count and first event", len(report_text.splitlines()) == len(events) + 1
      and report_text.splitlines()[1].startswith("E001,Story Time,09:00,10:00,10,Reading Room"))
check("CSV includes room audit fields", "room_capacity" in fields and "seats_remaining" in fields)
print()

print("=" * 60)
print("TASK 6 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary library event schedule removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
