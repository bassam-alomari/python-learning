# ============================================================
# Project 101 - the bookshop plans seasonal purchasing
# ============================================================
# What this project teaches:
#   period aggregation   sum title demand in named fixed periods
#   growth rate          compare current and previous demand safely
#   season labels        identify the strongest demand period
#   reorder suggestion   derive a simple buffer from observed demand
#   zero baseline        handle a title with no prior-period activity
#   validation           reject unknown titles and negative counts
#   CSV report           export period totals and recommendations
#   deterministic        periods are labels; no clock/calendar lookup
#
# All source rows are fixed fixtures. No input(), random, network or clock.
#
# Run it:  python project-101-the-bookshop-plans-seasonal-purchases.py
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


class SeasonalDataError(ValueError):
    """Raised when seasonal demand data is invalid."""


def analyze_seasons(titles, periods):
    """Aggregate per-title demand, growth and the peak period."""
    if len(titles) != len(set(title.casefold() for title in titles)):
        raise SeasonalDataError("duplicate catalogue title")
    title_keys = {title.casefold(): title for title in titles}
    period_names = [period["name"] for period in periods]
    if len(period_names) != len(set(period_names)):
        raise SeasonalDataError("duplicate period name")
    totals = {title: {name: 0 for name in period_names} for title in titles}
    for period in periods:
        if not isinstance(period.get("demand"), dict):
            raise SeasonalDataError("period demand must be a mapping")
        for raw_title, count in period["demand"].items():
            key = str(raw_title).casefold()
            if key not in title_keys:
                raise SeasonalDataError("demand references unknown title")
            if not isinstance(count, int) or count < 0:
                raise SeasonalDataError("demand counts must be nonnegative integers")
            totals[title_keys[key]][period["name"]] = count

    results = []
    for title in titles:
        counts = totals[title]
        ordered = [(period["name"], counts[period["name"]]) for period in periods]
        peak_name, peak_count = max(ordered, key=lambda item: (item[1], -period_names.index(item[0])))
        previous = ordered[-2][1] if len(ordered) > 1 else 0
        current = ordered[-1][1]
        if previous == 0:
            growth = None if current == 0 else "new"
        else:
            growth = round((current - previous) * 100 / previous, 1)
        buffer = max(1, round(peak_count * 0.20)) if peak_count else 0
        results.append({
            "title": title,
            "period_totals": counts,
            "peak_period": peak_name,
            "peak_demand": peak_count,
            "growth_percent": growth,
            "suggested_buffer": buffer,
        })
    return sorted(results, key=lambda row: (-row["peak_demand"], row["title"].casefold()))


def export_seasonal_report(path, results, period_names):
    fields = ("title",) + tuple(period_names) + (
        "peak_period", "peak_demand", "growth_percent", "suggested_buffer"
    )
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for result in results:
            row = {"title": result["title"], **result["period_totals"]}
            row.update({
                "peak_period": result["peak_period"],
                "peak_demand": result["peak_demand"],
                "growth_percent": result["growth_percent"],
                "suggested_buffer": result["suggested_buffer"],
            })
            writer.writerow(row)
    return fields


# ============================================================
# PART A - the questions
# ============================================================

print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  how can the shop compare demand across seasons")
print("Q2  how is growth between periods calculated")
print("Q3  what if a title had no previous-period demand")
print("Q4  how can the peak buying season be identified")
print("Q5  how can seasonal history guide a reorder buffer")
print("Q6  why use named fixed periods in a repeatable report")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  aggregate checkout counts per title and period")
print("Q2  (current minus previous) divided by previous")
print("Q3  mark the demand as new or unchanged, not divide by zero")
print("Q4  choose the period with the largest count")
print("Q5  base a buffer on peak observed demand")
print("Q6  no system date or calendar is needed")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================

print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - define a catalogue and named periods")
print("TASK 2 - aggregate demand and find each title's peak")
print("TASK 3 - compare the last two periods")
print("TASK 4 - calculate a simple safety buffer")
print("TASK 5 - reject invalid titles and quantities")
print("TASK 6 - export the seasonal report")
print("TASK 7 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project101_")
REPORT = os.path.join(WORK, "seasonal-purchases.csv")
TITLES = ["Dune", "Kindred", "Café Society", "New Horizons"]
PERIODS = [
    {"name": "Winter", "demand": {"Dune": 8, "Kindred": 4, "Café Society": 2}},
    {"name": "Spring", "demand": {"Dune": 5, "Kindred": 6, "Café Society": 3}},
    {"name": "Summer", "demand": {"Dune": 10, "Kindred": 3, "Café Society": 5}},
    {"name": "Autumn", "demand": {"Dune": 12, "Kindred": 9, "Café Society": 2, "New Horizons": 6}},
]

print("=" * 60)
print("TASK 1 - fixed catalogue and periods")
print("=" * 60)
print("titles ->", len(TITLES))
print("periods ->", ", ".join(period["name"] for period in PERIODS))
print("demand records ->", sum(len(period["demand"]) for period in PERIODS))
print()

print("=" * 60)
print("TASK 2 - peak season and reorder buffer")
print("=" * 60)
results = analyze_seasons(TITLES, PERIODS)
for row in results:
    print("{0}: peak {1} ({2}), buffer {3}".format(
        row["title"], row["peak_period"], row["peak_demand"], row["suggested_buffer"]
    ))
dune = next(row for row in results if row["title"] == "Dune")
print("Dune peak ->", dune["peak_period"])
print("Dune buffer ->", dune["suggested_buffer"])
check("peak and buffer calculations", dune["peak_period"] == "Autumn" and dune["peak_demand"] == 12 and dune["suggested_buffer"] == 2)
print()

print("=" * 60)
print("TASK 3 - period-over-period growth")
print("=" * 60)
for title in ("Dune", "Kindred", "New Horizons"):
    row = next(item for item in results if item["title"] == title)
    value = row["growth_percent"]
    display = "new" if value == "new" else "{0:.1f}%".format(value)
    print("{0} growth -> {1}".format(title, display))
print("Dune growth correct ->", check("growth percentage", dune["growth_percent"] == 20.0))
print()

print("=" * 60)
print("TASK 4 - zero baseline and stable ranking")
print("=" * 60)
new_title = next(row for row in results if row["title"] == "New Horizons")
print("new title growth label ->", new_title["growth_percent"])
print("ranked demand ->", [row["peak_demand"] for row in results])
print("sort order valid ->", check("ranked by peak descending", all(results[i]["peak_demand"] >= results[i + 1]["peak_demand"] for i in range(len(results) - 1))))
print("zero-baseline handled ->", check("new baseline label", new_title["growth_percent"] == "new"))
print()

print("=" * 60)
print("TASK 5 - reject malformed demand")
print("=" * 60)
invalid_messages = []
for bad_titles, bad_periods in (
    (TITLES, PERIODS + [dict(PERIODS[0])]),
    (TITLES, PERIODS + [{"name": "Bad", "demand": {"Unknown Book": 2}}]),
    (TITLES, PERIODS + [{"name": "Bad", "demand": {"Dune": -1}}]),
):
    try:
        analyze_seasons(bad_titles, bad_periods)
    except SeasonalDataError as error:
        invalid_messages.append(str(error))
    else:
        invalid_messages.append("accepted")
print("invalid cases ->", invalid_messages)
check("invalid season data rejected", all(message != "accepted" for message in invalid_messages))
print()

print("=" * 60)
print("TASK 6 - export seasonal purchase report")
print("=" * 60)
period_names = [period["name"] for period in PERIODS]
fields = export_seasonal_report(REPORT, results, period_names)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    report_text = handle.read()
print("CSV header ->", report_text.splitlines()[0])
print("title rows ->", len(report_text.splitlines()) - 1)
print("Café title exported ->", "Café Society" in report_text)
print("suggested buffer included ->", "suggested_buffer" in fields)
check("all titles exported", len(report_text.splitlines()) == len(TITLES) + 1)
print()

print("=" * 60)
print("TASK 7 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary seasonal report removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
