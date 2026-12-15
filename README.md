# Python Learning — 142 lessons, 112 projects

A course in Python that never asks you to type anything in. Every file runs to
completion on its own, prints its own result, and gives the same output on every
run, on every machine.

**Run anything:**

```bash
python Projects/project-38-the-bookshop.py          # a lesson
python Projects/project-39-the-bookshop-cli.py add-book Dune "Frank Herbert" --copies 3
python Projects/project-39-the-bookshop-cli.py report
python Projects/project-40-pytest-and-coverage.py   # runs pytest inside itself
python Projects/project-41-packaging-a-wheel.py      # builds a wheel, pip installs it
python Projects/project-42-sqlite-the-bookshop-db.py # a real database, in one file
python Projects/project-43-threading-concurrent-customers.py # the shop serves many at once
python Projects/project-44-http-the-bookshop-gets-a-web-api.py # the shop speaks HTTP
python Projects/project-45-argparse-the-bookshop-cli.py # a CLI you can test without a keyboard
python Projects/project-46-subprocess-the-bookshop-calls-out.py # calling out to other programs
python Projects/project-47-re-the-bookshop-finds-things.py # patterns over the data
python Projects/project-48-pathlib-the-bookshop-organises-its-shelf.py # paths as objects
python Projects/project-49-dataclasses-the-bookshop-makes-records.py # records that validate themselves
python Projects/project-50-logging-the-bookshop-keeps-a-log.py # a log that never touches stderr
python Projects/project-51-contextlib-the-bookshop-opens-and-closes.py # with-statements you write yourself
python Projects/project-52-csv-the-bookshop-keeps-inventory.py # CSV inventory: DictReader/DictWriter, validation, stock reports, lookup, round-trip save and cleanup
python Projects/project-53-json-the-bookshop-backs-up-inventory.py # versioned JSON backup and restore, UTF-8, schema validation, atomic replace, round-trip checks and safe rejection of corrupt data
python Projects/project-54-the-bookshop-sells-and-snapshots-safely.py # integrate CSV inventory and JSON backups: validated sales, receipts, atomic snapshots, safe restore and rollback checks
python Projects/project-55-the-bookshop-reserves-and-commits-sales.py # reserve stock, prevent overbooking, cancel or confirm holds, issue receipts and persist transaction states atomically
python Projects/project-56-the-bookshop-reorders-low-stock.py # low-stock report, supplier purchase orders, duplicate-order guard, receive deliveries, export CSV and cleanup
python Projects/project-57-the-bookshop-closes-and-reconciles-sales.py # end-of-day receipt reconciliation, cash/card totals, best sellers, stock audit, validation and CSV report export
python Projects/project-58-the-bookshop-rewards-loyal-customers.py # earn/redeem loyalty points, cap discounts, prevent duplicate receipts, create customer statements and export CSV
python Projects/project-59-the-bookshop-applies-coupons.py # percentage/fixed coupons, minimum spend, usage caps, stacking policy, safe discounts and CSV receipt export
python Projects/project-60-the-bookshop-imports-supplier-csv.py # validate supplier CSV rows, normalize titles, merge inventory, reject duplicates/bad data and export an error report
python Projects/project-61-the-bookshop-analyses-margins.py # calculate unit margins and stock profit, classify low-margin/loss books, validate input and export a CSV analysis
python Projects/project-62-the-bookshop-reconciles-stocktake.py # compare expected and counted stock, value variances with Decimal, require adjustment reasons, reject invalid counts and export an audit CSV
python Projects/project-63-the-bookshop-forecasts-reorder-points.py # estimate daily demand, supplier lead-time reorder points, safety stock, suggested order quantities and CSV recommendations
python Projects/project-64-the-bookshop-tracks-loans-and-due-dates.py # track member loans, calculate due dates, return copies, charge overdue fines and export loan history
python Projects/project-65-the-bookshop-renews-loans-safely.py # renew due dates, enforce renewal limits and waitlists, reject closed loans and export loan status
python Projects/project-66-the-bookshop-manages-reservation-queues.py # FIFO waitlists, duplicate guards, pickup-ready promotion, cancellation, collection and CSV history
python Projects/project-67-the-bookshop-renews-memberships.py # classify expiry, renew memberships from the right base date, guard duplicates and export status CSV
python Projects/project-68-the-bookshop-follows-up-overdue-loans.py # detect overdue loans, calculate per-day fees, summarize by member, prioritize follow-up and export CSV
python Projects/project-69-the-bookshop-manages-members.py # validate active members, enforce loan limits, release slots on return and export eligibility status
python Projects/project-70-the-bookshop-records-copy-condition.py # track each copy condition, assess repair/replacement fees, update availability, guard state changes and export audit CSV
python Projects/project-71-the-bookshop-books-study-rooms.py # reserve study rooms with capacity and time-overlap checks, FIFO-independent cancellation and CSV schedule export
python Projects/project-72-the-bookshop-manages-event-attendance.py # capacity-limited events, duplicate guards, FIFO waitlists, cancellation/promotion and attendance CSV export
python Projects/project-73-the-bookshop-collects-and-waives-fines.py # calculate overdue fines, accept partial payments, prevent overpayment, record authorized waivers and export a reconciled CSV ledger
python Projects/project-74-the-bookshop-tracks-expenses-and-budget.py # validate expense records, summarize spending by category, flag over-budget amounts and export CSV reports
python Projects/project-75-the-bookshop-returns-stock-to-suppliers.py # create supplier RMAs, enforce purchased-quantity limits, calculate refunds, audit reasons and export a return ledger
python Projects/project-76-the-bookshop-processes-customer-returns.py # validate returns against receipts, calculate refunds/store credit, prevent over-returns and duplicate IDs, export CSV
python Projects/project-77-the-bookshop-runs-a-reading-club.py # ordered reading lists, member progress, completion percentages, validation and CSV progress export
python Projects/project-78-the-bookshop-members-exchange-books.py # list books for exchange, request/accept/cancel transfers, guard ownership and export the exchange audit CSV
python Projects/project-79-the-bookshop-finds-borrowing-trends.py # aggregate checkout history by period, rank popular titles, compare changes safely and export a CSV trend report
python Projects/project-80-the-bookshop-measures-event-attendance.py # analyze check-ins, attendance rates, cancellations, no-shows and ticket revenue; validate records and export CSV
python Projects/project-81-the-bookshop-replays-inventory-events.py # rebuild copy state from checkout/return events, validate transitions, compare snapshots and export an audit trail
python Projects/project-82-the-bookshop-keeps-versioned-snapshots.py # save and restore versioned JSON inventory snapshots, compare title/field changes, validate data and export a diff CSV
python Projects/project-83-the-bookshop-manages-acquisition-requests.py # merge member book requests, rank distinct votes, plan purchases within budget and export the acquisition ledger
python Projects/project-84-the-bookshop-finds-slow-moving-stock.py # estimate title activity and carrying cost, classify slow/dormant stock and export actionable CSV
python Projects/project-85-the-bookshop-cleans-member-imports.py # normalize member data, validate email/IDs, detect duplicate records, export clean rows and rejection reasons
python Projects/project-86-the-bookshop-builds-kpi-report.py # combine stock, checkout and event metrics; calculate turnover/attendance rates safely and export KPI CSV
python Projects/project-87-the-bookshop-prioritizes-acquisitions.py # score acquisition demand, rank value per cost, plan within budget and export selection reasons to CSV
python Projects/project-88-the-bookshop-balances-branch-stock.py # calculate branch shortages/surpluses, plan stock transfers, preserve donor reserves and export CSV manifest
python Projects/project-89-the-bookshop-maps-shelf-locations.py # validate shelf codes/capacity, look up titles, print copy labels and export the location map CSV
python Projects/project-90-the-bookshop-recommends-by-interest.py # match reader interest tags, exclude read titles, rank recommendations, explain matches and export CSV
python Projects/project-91-the-bookshop-receives-donations.py # screen donated books by condition, update stock only for accepted copies, issue receipts and export an audit CSV
python Projects/project-92-the-bookshop-tracks-title-requests.py # FIFO requests for unavailable titles, ready notifications on arrival, cancellation, fulfillment guards and CSV history
python Projects/project-93-the-bookshop-gift-cards.py # issue gift cards, redeem partial balances, cap spending, disable/deplete cards and export transaction CSV
python Projects/project-94-the-bookshop-receives-partial-shipments.py # receive partial supplier deliveries, track remaining purchase-order quantities, block duplicates/overages and export shipment CSV
python Projects/project-95-the-bookshop-compares-supplier-quotes.py # compare landed prices, lead times and quality, rank supplier offers and export recommendations to CSV
python Projects/project-96-the-bookshop-tracks-preorders.py # pre-order upcoming titles, take deposits, allocate arrivals FIFO, validate payments and export the order ledger
python Projects/project-97-the-bookshop-routes-interbranch-loans.py # route copy requests between branches, track dispatch/arrival/cancellation and export transfer history
python Projects/project-98-the-bookshop-tracks-copy-maintenance.py # log copy damage, take copies out of circulation, assess repair cost, restore availability and export a CSV audit
python Projects/project-99-the-bookshop-assigns-loyalty-tiers.py # classify members by spend, apply tier discounts, test inclusive thresholds and export CSV statements
python Projects/project-100-the-bookshop-analyzes-return-patterns.py # compute title return rates, summarize reasons, flag high-return books and export CSV
python Projects/project-101-the-bookshop-plans-seasonal-purchases.py # aggregate demand by fixed periods, calculate growth and peak-season reorder buffers, export CSV
python Projects/project-102-the-bookshop-plans-shelf-capacity.py # group inventory by category, calculate shelves and slots, validate capacity and export a loading plan
python Projects/project-103-the-bookshop-builds-reading-lists.py # recommend age/level-appropriate books from reader interests, exclude completed titles, explain matches and export CSV
python Projects/project-104-the-bookshop-prioritizes-waitlists.py # priority-tier waitlists, FIFO tie-breaking, arrival promotion, guarded transitions and CSV queue export
python Projects/project-105-the-bookshop-balances-branch-stock.py # calculate branch surplus, plan deterministic stock transfers, preserve totals and export an audit ledger
python Projects/project-106-the-bookshop-reconciles-invoices.py # compare supplier invoices with orders, flag quantity and price differences, calculate totals and export an audit CSV
python Projects/project-107-the-bookshop-analyzes-profitability.py # calculate book revenue, gross profit and margin, estimate target pricing, and export a ranked report
python Projects/project-108-the-bookshop-forecasts-reorders.py # estimate weekly demand, calculate safety stock and reorder points, size purchase recommendations and export CSV
python Projects/project-109-the-bookshop-plans-safe-discounts.py # calculate campaign prices and savings, enforce cost and margin limits, and export approved offers
python Projects/project-110-the-bookshop-tracks-supplier-returns.py # validate return eligibility, calculate supplier credits, reconcile inventory and export a return ledger
python Projects/project-111-the-bookshop-schedules-library-events.py # assign library events to rooms by capacity, prevent overlapping bookings and export a schedule
python Projects/project-112-the-bookshop-manages-memberships.py # enroll and renew members by tier, validate grace periods and fees, and export an audit ledger
python python-learning-course/52-for-loop-on-dictionaries.py # looping over keys, values, items()
python python-learning-course/53-nested-loops.py  # for inside for: people and their skills
python python-learning-course/54-loop-control-continue-break-pass.py # skip, stop, and the placeholder
python python-learning-course/55-advanced-dictionary-loop.py # dict inside dict, two items() loops
python python-learning-course/56-functions-and-return.py # write once, call anywhere, give values back
python python-learning-course/57-parameters-and-arguments.py # slots in the def, values in the call
python python-learning-course/58-packing-and-unpacking-arguments.py # star gathers in the def, spreads at the call
python python-learning-course/59-default-parameters.py  # optional slots, and the mutable-default trap
python python-learning-course/60-packing-unpacking-keyword-arguments.py # **kwargs gathers keywords into a dict, **dict spreads them back
python python-learning-course/61-packing-unpacking-in-action.py # one def with name + *skills + **progress, every call shape, and the nesting trap
python python-learning-course/62-scope-global-and-local.py # global vs local, priority, the global keyword, and mutation vs assignment
python python-learning-course/63-recursion-collapse-consecutive-duplicates.py # base case + smaller step, tracing every frame, and depth == len(word)
python python-learning-course/64-lambda-anonymous-function.py  # one expression, no def, and temporary functions passed around
python python-learning-course/65-file-handling-open-and-modes.py # open() with r, w, a; relative vs absolute paths; os; raw strings
python python-learning-course/66-file-reading-read-readline-readlines.py # the file object, read()/readline()/readlines(), the for loop, and close()
python python-learning-course/67-file-writing-write-writelines.py # write() and writelines(), the newline you add yourself, and the write cursor in w vs a
python python-learning-course/68-file-tell-seek-and-os-remove.py # tell(), seek(offset), read(size) with the cursor climbing, in-place edits with r+, and os.remove()
python python-learning-course/69-built-in-functions-all-any-bin-id.py # all() and any() truth checks, bin()'s 0b prefix, and id() for identity -- comparisons only, never raw addresses
python python-learning-course/70-built-in-functions-sum-round-range-print.py # sum(), round() with half-to-even, range(start, stop, step), and print()'s sep and end
python python-learning-course/71-built-in-functions-abs-pow-min-max-slice.py # abs(), pow() with the optional modulo, min()/max() on numbers and text, and slice() as a reusable object
python python-learning-course/72-map-function.py # map(function, iterable) -- the lazy map object, def or lambda inside it, and the one-liner that replaces the long loop
python python-learning-course/73-filter-function.py # filter(function, iterable) -- keep what passes the test, drop the falsy, startswith() name filtering, and filter(None)
python python-learning-course/74-reduce-function.py # reduce() from functools -- fold a list into one value, two elements at a time, with lambda rules and an optional start
python python-learning-course/75-enumerate-help-reversed.py # enumerate()'s automatic counter with start=, help()'s on-the-spot manual, and reversed()'s backwards iterator
python python-learning-course/76-modules-import-basics.py # what a module is, the standard library (math/os/random/sys), and the four import styles: import, from, as, and star
python python-learning-course/77-create-your-own-module.py # write your own .py module (elzero.py), import it from main, call through the dot, and alias around name collisions
python python-learning-course/78-install-external-packages.py # module vs package (file vs folder), the three pip commands, and the termcolor practical: colored ANSI text in the terminal
python python-learning-course/79-date-and-time-datetime.py # now() checked by shape never by value, extracting fields, MINYEAR/MAXYEAR, datetime.time, building 1980-10-10 10:45:55, and spans with timedelta
python python-learning-course/80-format-date-strftime.py # strftime() with the %Y %y %m %d %B %b %A %a directives, custom human/ISO/date-time recipes, and the reverse trip with strptime
python python-learning-course/81-iterable-vs-iterator.py # __iter__ vs __next__, iter() as the bridge, next() stepping, StopIteration, and the for loop's five-line recipe exposed
python python-learning-course/82-generators-yield.py # yield instead of return, call → generator object, resume-where-it-left-off state, lazy body proof, for-draining, and the one-line genexp
python python-learning-course/83-decorators.py # first-class functions, the nested wrapper build, manual vs @ application, *args/**kwargs pass-through, functools.wraps, and a stateful call counter
python python-learning-course/84-decorators-with-parameters.py # the TypeError mismatch on argument-taking functions, the *args/**kwargs forwarding fix, keyword calls, any-signature decorators, and stacked @ layers with bottom-up order
python python-learning-course/85-speed-test-decorator.py # time.time() start/end measurement inside a decorator, the five-step recipe, boolean-only timing reports, and a 20,000-iteration loop timed end to end
python python-learning-course/86-zip-parallel-iterables.py # pairing several iterables into tuples, the golden shortest-list rule, one-loop unpacking over nums/names/skills, dict rebuilding, and unzip with zip(*)
python python-learning-course/87-image-processing-pillow.py # Pillow from a sandbox-made 200x120 red PNG: crop box math, convert("L") luminance, resize/rotate, ImageFilter, ImageEnhance brightness, save and reopen
python python-learning-course/88-docstrings-vs-comments.py # triple-quote docstrings vs # comments, __doc__ as stored data, captured help(), the summary/Parameters/Returns layout, and class plus module docstrings
python python-learning-course/89-pylint-code-quality.py # Pylint as a Linter: pip install, pylint my_file.py, the rating out of 10, the detailed report (unused variables, bad names, missing docstrings), and the fix-until-10/10 workflow on sandbox files
python python-learning-course/90-errors-and-exceptions-raising.py # Syntax Errors vs runtime Exceptions, the raise keyword with custom messages, ValueError and TypeError, the type-check pattern, and proof that raise stops the function
python python-learning-course/91-exceptions-handling-try-except-else-finally.py # the full handling structure: catch without crashing, specific except blocks per error type, else on success only, finally always, and file cleanup in finally
python python-learning-course/92-exceptions-handling-advanced-example.py # the file-open program with 5 tries: while + try/except/else/finally, FileNotFoundError caught and decremented, read on success, close in finally, All Tries Done on exhaustion
python python-learning-course/93-debugging-code.py # debugging step by step: breakpoint inspection, F10 Step Over, F11 Step Into, F5 Continue, trace a calculation bug and verify the fix
python python-learning-course/94-type-hinting.py # parameter types with : and return types with ->, annotations as metadata, Python's dynamic runtime, editor help, and explicit validation
python python-learning-course/95-regular-expressions.py # RegEx search, validation and extraction; metacharacters and repetition; email, phone, card/IP shapes; groups, substitution, and tester workflow
python python-learning-course/96-regex-quantifiers.py # quantifiers *, +, ?, {n}, {n,m}; grouped and greedy/lazy repetition; practical phone pattern, part-by-part explanation, and tester cases
python python-learning-course/97-regex-character-classes-practice.py # character classes and ranges, negation with ^, custom hyphen/space, pause-and-solve challenge then [A-Z0-9-]+ solution explained step by step
python python-learning-course/98-regex-assertions-email-pattern.py # ^ and $ anchors, whole-string and multiline behavior, an explained email-shape regex with boundary tests, captures, and validation limits
python python-learning-course/99-regex-or-escaping-groups-urls.py # RegEx OR with |, escaping metacharacters, capturing/non-capturing groups, optional http/https and www URL shapes, and tester cases
python python-learning-course/100-re-search-findall-finditer.py # Python's re module: search Match objects and spans, email-shaped search, findall/finditer, group behavior, and filtering entries
python python-learning-course/101-re-split-and-sub.py # re.split on whitespace/punctuation with maxsplit; re.sub replacements with count; captured delimiters and cleanup pipeline
python python-learning-course/102-regex-groups-flags-final.py # URL capture groups for protocol/host/port/path; IGNORECASE, MULTILINE and DOTALL flags; final Regex lesson
python python-learning-course/103-oop-introduction-classes-objects.py # OOP as a programming paradigm; classes as blueprints, objects with attributes and methods, and multiple independent instances
python python-learning-course/104-class-syntax-init-self.py # define PascalCase classes, initialize instances with __init__, use self for attributes/methods, compare structured classes and flexible dictionaries
python python-learning-course/105-instance-attributes.py # per-instance attributes bound with self in __init__, pass member data at instantiation, access by dot, combine full names, prove independent object state
python python-learning-course/106-instance-methods.py # instance methods use self, combine full names, select Mr/Mrs by gender, and call full_name from greeting
python python-learning-course/107-class-attributes.py # shared class attributes vs instance data, blocked first-name validation, class-level users counter, shadowing, and decrement on object finalization
python python-learning-course/108-class-and-static-methods.py # compare instance self, @classmethod cls for shared state, and @staticmethod independent helpers
python python-learning-course/109-magic-methods-str-len.py # dunder methods called automatically; customize object text with __str__ and len() with __len__; inspect built-in objects
python python-learning-course/110-inheritance-super-overriding.py # inherit parent attributes and methods, add child data with super(), override behavior, inspect the inheritance chain
python python-learning-course/111-multiple-inheritance-mro.py # method overriding, MRO with __mro__/mro(), multiple and multilevel inheritance, cooperative super() order
python python-learning-course/112-polymorphism.py # same +/len()/method interface, different behavior by type; parent interface and child overrides; uniform mixed-object processing
python python-learning-course/113-encapsulation-access-control.py # public, protected and private-style attributes, name mangling, getters/setters, and validated updates
python python-learning-course/114-getters-and-setters.py # get_name/set_name for private-style data, validation before assignment, rejected updates preserve the previous value
python python-learning-course/115-property-decorator.py # @property turns computed methods into attribute-style access; compare method/property syntax, read-only and validated setters
python python-learning-course/116-abstract-base-classes.py # ABC, @abstractmethod contracts, abstract instantiation blocked, concrete child implementations, and ABCMeta
python python-learning-course/117-databases-introduction.py # database concepts and persistence; temporary SQLite demo performs create/read/update/delete, reconnects and cleans up
python python-learning-course/118-sqlite-connect-cursor-create-table.py # import sqlite3, connect to .db, create cursor, CREATE TABLE IF NOT EXISTS users(user_id/name/age), close and clean up
python python-learning-course/119-sqlite-insert-commit-loop.py # INSERT INTO with cursor and parameters, commit persistence, batch insert list with for/enumerate, query saved rows and cleanup
python python-learning-course/120-sqlite-select-fetch-methods.py # SELECT all/named fields; fetchall, fetchone, fetchmany; loop through, filter, and close database
python python-learning-course/121-sqlite-safe-fetch-application.py # integrated SQLite app: safe SELECT/fetch, formatted loop, friendly error handling, finally-close on success/error
python python-learning-course/122-sqlite-update-delete.py # UPDATE and DELETE with precise WHERE/user_id, commit, verify persistence after reconnect, and avoid unintended whole-table changes
python python-learning-course/123-skills-app-console-skeleton.py # Skills App console skeleton: s/a/u/d/q menu, normalized inputs, validated dispatch, action functions prepared for SQLite
python python-learning-course/124-skills-app-sqlite-crud.py # connect Skills App commands to SQLite helpers; user-scoped show/add/update/delete, commits, duplicate/missing handling, scripted run
python python-learning-course/125-skills-app-reports-and-finale.py # polished per-user skill/progress display, empty-state message, CRUD completion, progress validation and summary reports
python python-learning-course/126-skills-app-upsert-confirmation.py # find skill by user/name, confirm updates, offer add when missing, prevent duplicates, isolate users and verify persistence
python python-learning-course/127-sqlite-order-limit-where-in.py # ORDER BY ASC/DESC, LIMIT/OFFSET, WHERE comparisons, IN/NOT IN, parameterized filtering to prevent injection
python python-learning-course/128-running-python-files-from-terminal.py # run scripts with python file.py, paths/cwd, sys.argv arguments, direct-execution caveats, capture failures
python python-learning-course/129-timeit-benchmarking.py # timeit repeated timings, repeat batches, compare equivalent code, interpret min/median/spread and measurement noise
python python-learning-course/130-logging-to-file.py # logging to a file, read the whole log or its tail, severity levels and thresholds, custom name/level/message format, deterministic date/time formatting
python python-learning-course/131-unit-testing-unittest-basics.py # unittest.TestCase, expected vs actual, passing and deliberately failing assertions, comparison checks, subTest case table, and a separate sandbox test module
python python-learning-course/132-random-letters-ascii-and-indexing.py # string.ascii_letters, 52 letters plus digits for 62 symbols, zero-based valid indexes 0..61, seeded randint selection, random strings and the safer secrets reminder
python python-learning-course/133-flask-web-app-routes.py # Flask install and app creation, @app.route paths, text/JSON responses, query parameters, development vs production, and local test_client checks
python python-learning-course/134-flask-render-template.py # Flask templates/ folder, render_template, route data in Jinja placeholders, dynamic page values, loops, escaping and local test_client checks
python python-learning-course/135-flask-template-inheritance.py # shared base.html, Jinja extends/block body, homepage and about child templates, centralized CSS links, and local rendered-page checks
python python-learning-course/136-flask-static-files-url-for.py # Flask static/ assets, url_for static URLs, create and request CSS files, filesystem versus URL paths, and the 404 for a missing asset
python python-learning-course/137-flask-template-inheritance-homepage-exception.py # child pages extend base.html, but homepage renders directly without a child template; shared blocks and CSS links remain in the base
python python-learning-course/138-flask-template-list-loop.py # pass a Python list to render_template, loop through values with Jinja, display indexes, handle empty lists and records, and verify rendered HTML locally
python python-learning-course/139-css-box-model-and-positioning.py # shared main.css/master.css, box-sizing:border-box, margin vs padding, centered text, absolute positioning, percentage sizes and offsets
python python-learning-course/140-css-keyframes-animations.py # shared CSS @keyframes, from/to and percentage stages, duration/easing, moving/fading elements, group selectors and transitions
python python-learning-course/141-web-search-automation-and-pacing.py # model a search workflow with local result fixtures, sequential visits, paced waits, and extracting fields without accessing a real website
python python-learning-course/142-numpy-arrays-introduction.py # NumPy ndarray vs lists, shape and dtype, elementwise arithmetic, homogeneous types, two-dimensional arrays and reductions
echo $?
```

Nothing here uses `input()`. That is deliberate: a file you cannot run without a
keyboard is a file you cannot check automatically, and this course checks
everything it teaches.

---

## Why this course exists

Most Python tutorials stop at `print("Hello World")`. This one ends with a
program that has 50 predecessors behind it, and every earlier idea has to still
be true inside it.

The progression is deliberate, and each project is where the previous idea
becomes load-bearing:

| Projects | What is added | Why it matters later |
|---|---|---|
| 1–10 | setup, syntax, comments, variables, escape sequences | the alphabet |
| 11–19 | strings, indexing, slicing, formatting | text is most real data |
| 20–23 | arithmetic, lists, list methods | collections |
| 24–30 | tuples, sets, dictionaries | choosing the right container |
| 31–32 | functions, defaults, closures, memoisation | breaking a problem apart |
| 33 | a functional library app | composing functions into a program |
| 34 | JSON file persistence | state that survives the process |
| 35 | classes, properties, an exception hierarchy | validation that cannot be skipped |
| 36 | algorithms and Big-O | knowing what your code costs |
| 37 | edge cases, `unittest`, mocks, tracebacks, `pdb` | trusting your own code |
| 38 | the capstone: all of it at once | the ideas have to live together |
| 39 | an `argparse` CLI, exit codes, stdout vs stderr | driving it from words, and still testing it |
| 40 | `pytest` fixtures and `parametrize`, line coverage | knowing what you have not tested |
| 41 | `pyproject.toml`, a wheel built by hand, offline `pip` | shipping it, and proving it arrived intact |
| 42 | `sqlite3`, a database that is a real file | state that survives, and answers questions |
| 43 | `threading`, locks, daemons, the GIL | many customers at once, without losing an order |
| 44 | `http.server`, `http.client`, JSON over HTTP | the bookshop gets a web API |
| 45 | `argparse` subcommands, flags, exit codes | a CLI that tests itself without a keyboard |
| 46 | `subprocess`, exit codes read from the outside, `timeout=` | calling out to other programs without being hung by them |
| 47 | `re`, patterns, groups, flags, `fullmatch` | reading structure out of free text |
| 48 | `pathlib`, `Path` objects, pure paths, `glob` | paths as data instead of strings |
| 49 | `dataclasses`, defaults, `frozen`, `__post_init__` | records that validate themselves |
| 50 | `logging`, levels, handlers, `propagate` | a log you can test instead of read |
| 51 | `contextmanager`, `suppress`, `redirect_*`, `ExitStack` | cleanup you can trust, every time |

---

## The projects worth reading

If you only read eighteen files, read these.

### 33 — `library-management-system.py`
Functions only: defaults, immutability, boundary checks. The discipline of
refusing bad input before it spreads.

### 34 — `json-file-persistence.py`
The real lesson: **an exception does not stop you.** A `try` block that catches
the error and then falls through to the next line will happily save a corrupted
state to disk. Use `try/except/else`, and write atomically.

### 35 — `oop-library-classes.py`
Validation in `property` setters, so an invalid object cannot be constructed at
all. Plus a small exception hierarchy, so one `except` catches a whole family of
problems without swallowing unrelated ones.

### 36 — `algorithms-and-big-o.py`
Timing is noise on a modern laptop; **operation counts are not.** This project
measures work by counting steps, and it is the only kind of benchmark you should
trust on your own machine.

### 38 — `the-bookshop.py`
The capstone. Classes, atomic JSON, CSV, a context manager, a memoised lookup,
and a 36-test suite — in one file, working together.

### 39 — `the-bookshop-cli.py`
The same shop, driven from a terminal. Seven subcommands, three exit codes, data
on stdout and complaints on stderr — and a 25-test suite that runs in-process,
because `argv` is a list and a list is an ordinary argument.

### 40 — `pytest-and-coverage.py`
The file that runs the test runner. Fixtures, `parametrize`, and the four exit
codes that matter — then `ast` and `trace` measure what actually ran, using
nothing but the standard library. The answer comes back `100%` for a function
that still crashes, which is the whole point.

### 41 — `packaging-a-wheel.py`
The file that ships it. `pyproject.toml` parsed by `tomllib`, a `.whl` built
with `zipfile` and installed by `pip --no-index` with the network switched off,
and a `RECORD` of sha256 digests you recompute yourself — change one byte and
exactly one row breaks.

### 42 — `sqlite-the-bookshop-db.py`
The file that stops pretending. The bookshop's data finally leaves JSON for a
real database — one file, opened by the standard library. It teaches the traps
that cost real hours: a `SELECT` reports `rowcount == -1`, `SUM()` of an empty
set is `NULL` not `0`, a string you build into SQL is code while a `?` is data,
and SQLite will happily store `"not a number"` in an `INTEGER` column. Then it
shows the planner's own report — `SCAN books` becoming `SEARCH books USING
INDEX` — and closes the loop with a `LEFT JOIN` that rescues the member with no
loans via `COALESCE`.

### 43 — `threading-concurrent-customers.py`
The file that serves many customers at once. A `Thread` is a function running
in parallel, `join()` is the only way to wait for it, and threads share memory
— which is the danger. The lesson forces a real race with `Event`s: two
threads both read `0`, both write `1`, and one increment is silently lost,
because `counter += 1` is read, then write, and another thread can slip
between. A `Lock` makes the pair indivisible and the answer `2`. Daemons die
with the process — proven by a child process that starts a 5-second daemon and
finishes in under two seconds — and `ThreadPoolExecutor.map` hands results
back in submission order. The GIL means counting threads take turns, sleeping
threads overlap, and the database from project 42 serves five concurrent
customers through one locked connection.

### 44 — `http-the-bookshop-gets-a-web-api.py`
The file that makes the bookshop speak HTTP. `http.server` with
`BaseHTTPRequestHandler` answers requests: `GET /` returns plain text, `GET
/books` returns JSON, `GET /books?title=Dune` filters by query parameter, and
`POST /books` reads a JSON body to add a book. Status codes matter: `200`,
`404`, `405`, `500`. The server binds to port 0 so the OS picks a free port,
and `log_message` is redirected into a diary so stderr stays empty. Both
`urllib.request` and `http.client` are used to prove the same conversation,
and `server.shutdown()` plus `server_close()` releases the port. The diary
shows that an error request logs twice — a small but real detail of the
standard library.

### 45 — `argparse-the-bookshop-cli.py`
The file that closes the loop. `argparse` reads `sys.argv` and hands back an
object with attributes: `store_true` flips a boolean, `choices` refuses what
you did not plan for, `nargs='+'` collects a list, `type=int` turns text into
numbers, and the help text is part of the contract. Subcommands split the
verbs — `report`, `add-book`, `sell-book` — each with its own arguments. The
real lesson is the exit code: `0` worked, `1` the program refused the input,
`2` argparse did not understand it. So the CLI is tested by calling
`main(['unknown'])` with a list instead of a keyboard, and argparse's own
usage message is captured so even a failing run leaves stderr empty.

### 46 — `subprocess-the-bookshop-calls-out.py`
The file that calls out. `subprocess.run` starts a child, waits for it, and
hands back an object: `capture_output` turns **stdout and stderr into two
strings**, `returncode` is the number the shell will read, and `check=True`
turns a failure into an exception. A list is not a string — no shell parses
it, so `"Dune 1965"` arrives whole instead of split at the space. `input=`
feeds the child without a keyboard, `env=` hands it a copy of the
environment, and `stderr=subprocess.STDOUT` merges the two pipes in write
order. The lesson that matters is `timeout=`: a child that asks for five
seconds is killed at three tenths, so a hung tool **cannot hang you**. The
file closes by running project 39 as a subprocess — `report` exits `0`,
`not-a-verb` exits `2` — proving from the outside what project 39 taught from
the inside: the shell reads the exit code, not the words.

### 47 — `re-the-bookshop-finds-things.py`
The file that reads between the lines. `re.search` finds a pattern anywhere,
`re.match` anchors at the start, and `re.fullmatch` demands the whole string
— which is the difference between noticing an ISBN and validating one.
Parentheses carve the text into groups read back with `group()`, named
groups read by name instead of by number, `re.findall` returns every match
at once, `re.sub` rewrites the text, and `re.split` splits on a pattern
rather than a string. The traps are the classics: an unescaped `.` is any
character at all, so `4.99` matches `4x99`; and a pattern must be a raw
string or Python eats the backslashes first. It closes by validating a real
ISBN-13 with one compiled pattern used three ways.

### 48 — `pathlib-the-bookshop-organises-its-shelf.py`
The file that stops passing paths around as strings. A `Path` is one object
with many pieces — `name`, `stem`, `suffix`, `parent`, `parts` — and `/`
joins a child path without any concatenation. `with_suffix` and `with_name`
return a rewritten path and touch nothing on disk. Pure paths prove the
logic is separate from the machine: `PureWindowsPath` joins with a
backslash, `PurePosixPath` joins with a slash, same code, different
separator. Then it opens a real folder created and deleted inside
`tempfile`: `write_text` and `read_text` name their encoding so a round-trip
`Café` survives, `is_file`, `is_dir` and `exists` answer questions the
filesystem already knows, `glob` selects by pattern, `rename` moves the
bytes, and the shelf writes its own index. The rule the file keeps: it
never prints an absolute path, because a path on this machine is not the
same path on yours.

### 49 — `dataclasses-the-bookshop-makes-records.py`
The file that stops writing boilerplate. `@dataclass` reads the type hints
and writes `__init__`, `__repr__` and `__eq__`, so two records with the
same fields compare equal without one line of comparison code. The traps
arrive immediately: a default field cannot precede a required one, and a
plain `[]` default means one list shared by every instance —
`field(default_factory=list)` is the fix. `frozen=True` makes the record
immutable and hashable, `__post_init__` runs right after `__init__` and
refuses a zero-day loan, `order=True` makes records sortable, and
`field(repr=False)` hides a field from the repr without making it
disappear. It closes by turning a list of loans into a list of
dictionaries with `asdict`, one call per record, ready to be written out.

### 50 — `logging-the-bookshop-keeps-a-log.py`
The file that turns fifty. The shop finally keeps a log — and never
touches stderr doing it. `getLogger` hands back one object per name, so
calling it twice gives you one logger to share, and a record must pass
two gates before it lands anywhere: the logger's level, then the
handler's. A `StreamHandler` writing into a `StringIO` proves the log
can be captured and asserted on instead of eyeballed. The traps are the
ones that break determinism: the default `StreamHandler` writes to sys.stderr,
and `asctime` follows the real clock changes every run, so we pin the
time down with `formatTime`. A child logger silently propagates to its
parent until `propagate = False` stops the climb, `logger.exception`
keeps the whole traceback inside a single record, and the root logger
is left with no handlers at all — the course's rule, kept one more time.

### 51 — `contextlib-the-bookshop-opens-and-closes.py`
The file that makes cleanup a promise. `@contextmanager` turns a generator
into a with-statement: everything before `yield` runs on the way in, and
everything after runs on the way out — **even when the body raises**, the
close half still fires. `suppress` swallows only the exception types you
name, so a missing file is silence and a wrong exception still escapes.
`redirect_stdout` and `redirect_stderr` point the streams at `StringIO`
buffers, proving the course rule one more time: stderr can be captured
and asserted on instead of trusted. `ExitStack` fans one block out over
many managed resources and closes them **last-in first-out**, `closing`
gives a plain `close()` a with-statement for objects that **only have
close()** and no `__enter__`, and `nullcontext` is the no-op placeholder
that always works. The audit at the end nests redirects, a shelf and a
suppress inside one `ExitStack`, and asserts both streams are restored
before the file ends.

---

## What each project is built to teach

**Determinism is a design decision.** No `datetime.now()`, no `random`, no
`input()`. Days are numbers passed into the program, so a fine of 12 is 12
every time you run it.

**Atomic writes.** Write to a temporary file in the same folder, then
`os.replace()` the real one. A crash leaves the old file intact rather than half
of the new one. The capstone proves it: it asserts that no `.tmp` file survives.

**One text form per data set.** `json.dumps(..., sort_keys=True, indent=2)` means
the same shop always produces a byte-identical file, so `git diff` shows a real
change instead of reordering noise.

**CSV has two traps, and both are silent.**
1. It writes `\r\n` on Windows and `\n` on Linux by default, so the same data
   produces two different files. Pass `lineterminator="\n"`.
2. It hands every value back as **text**. `int()` your numbers, or your
   arithmetic quietly breaks. And a missing column is not a `KeyError` waiting
   to happen — the key is simply absent, so use `.get()`.

**`open(...).read()` is a bug waiting for a busy machine.** It relies on the
garbage collector to close the handle. Use `with`, and run `python -W error` on
your files to prove you have no leaks.

**a context manager makes "save only if nothing broke" a language feature.**
`__enter__` loads, `__exit__` saves — but only when `exc_type is None`, and it
returns `False` so the original exception still escapes. This is the `34` bug
solved structurally rather than by remembering.

**`argv` is just a list of strings.** That single fact is what makes a terminal
program testable: `main(["report", "--state", path])` is an ordinary function
call. Project 39 runs its entire suite with no subprocess, no keyboard, and no
flake. Never call `sys.exit()` inside `main()` — return the code, and let the
last line of the file do the exiting.

**The exit code is the part your shell actually reads.** Bash, `make` and every
CI system branch on it; none of them read your error message. A program that
prints an error and exits `0` is lying with a straight face. Convention here:
`0` worked, `1` your program understood the command and refused it, `2` argparse
could not understand the command at all.

**The one trap in project 39 that costs real money.** If a shared option lives
on the main parser *and* on every subparser, a value given before the command is
parsed correctly and then **silently overwritten** by the subparser's default:

```
bookshop --state given.json report   ->   exit 0, uses shop.json
```

No warning, wrong file. The fix is `default=argparse.SUPPRESS` on the shared
copy, so it only sets the attribute when it actually saw the flag. And never
golden-test argparse's help text — it re-wraps itself to the terminal width, so
assert on the exit code instead.

**`assert` is documentation, not validation.** `python -O` deletes every `assert`
in your program and your exit code becomes `0` while your check silently
disappears. Verified, not assumed:

```
plain exit: 1   → AssertionError
-O exit:    0   → ran straight past it
```

Validate user input with `raise`. Use `assert` to state an invariant.

**Money and floats do not mix.** `0.1 + 0.2 == 0.3` is `False`. For money, count
integer units. If you must use floats, compare with `assertAlmostEqual`.

**An exception does not stop you, it hands you a value.** Miss the `except` and
the variable survives the block as `None`, and your program keeps running with
it. Read what you need before the block ends.

**A test suite that has never failed has never been tested.** Project 37 kills a
deliberate test on purpose, records the red report, then repairs it and records
the green one. Otherwise you cannot tell a working harness from a broken one.

**Most of the interesting tests feed the program rubbish.** Empty input, zero,
negative numbers, duplicates, unknown names, a half-written file. What a program
*refuses* tells you more than what it accepts.

**There are two kinds of test failure.** An **assertion** failure is a bug you
were hunting. An **error** is a test that blew up before it could check anything
— far more dangerous, because it counts as neither pass nor failure.

**pytest runs inside your own process.** `pytest.main([...])` returns an exit
code instead of exiting, so one process can run a dozen suites, capture their
output, and print its own results. Four codes cover everything: `0` green, `1`
red, `5` nothing to run, `4` a flag pytest never heard of. One trap follows
from running in-process: the test modules stay imported, so rewriting a file
and running it a second time runs the *old* tests. A fresh file name per
scenario — or a `sys.modules.pop()` — is the fix.

**Line coverage counts lines, never paths.** `ast` says what *could* run,
`trace` says what *did* run, and the difference is your homework list. Project
40 computes `10 of 12 = 83%` with the standard library alone, and the same
numbers come out of `coverage.py` — verified line for line, not approximately.

**One hundred percent is still compatible with a broken function.** Every line
of `average()` runs when you hand it a happy list, so it measures `5 of 5`.
Then `average([])` dies with `ZeroDivisionError` — on a line that was already
marked covered. A percentage is a spotlight, not a scoreboard.

**A wheel is a zip you are allowed to open.** `.whl` means nothing to Python
and everything to `zipfile`: your package plus a `name-version.dist-info`
folder holding `METADATA`, `WHEEL`, `entry_points.txt` and `RECORD`. Build one
by hand and `pip install --no-index` accepts it, because pip never needed a
server — it needed a file. One rule the zip will not forgive: entry names use
`/`, and `os.path.join` hands you `\` on Windows.

**`RECORD` is the difference between a file and a promise.** Every row is a
path, a sha256 and a size. Recompute them and the wheel proves it is unchanged;
edit one byte inside it and exactly one row goes red. Integrity that only
someone else can check is not integrity.

**The version lives in three places and one of them is the truth.**
`pyproject.toml`, `__version__` in the code, and
`importlib.metadata.version()` reading the installed `.dist-info`. They agree
in this lesson — and when they do not, the installed one is what every other
tool believes.

**A database is a file with rules, and the rules are data.** `sqlite3` opens a
real file, and `PRAGMA table_info` hands the schema back as ordinary rows —
name, type, `notnull`, default, primary key — so the structure of your data is
queryable like the data itself. Three traps follow from how SQLite actually
works. First, `rowcount` counts rows *changed*: an `INSERT` reports `1`, but a
`SELECT` reports `-1`, because it changed nothing. Second, aggregates over an
empty set are `NULL` — `COUNT()` returns `0`, but `SUM()`, `AVG()` and `MIN()`
return `None`, and `COALESCE` is the rescue. Third, columns are a preference,
not a cage: store `"not a number"` in an `INTEGER` column and SQLite keeps it
as `TEXT`, which `typeof()` will happily confess.

**A value is data, and a string you build is code.** `"SELECT ... WHERE title
= '" + guess + "'"` turns `' OR 1=1 --` into a query that matches every row.
The `?` placeholder sends the value separately, so the same string matches
nothing. This is the one rule with no exception: never build SQL by
concatenation.

**The planner will tell you what it did.** `EXPLAIN QUERY PLAN` reports
`SCAN books` before an index exists and `SEARCH books USING INDEX
idx_books_title (title=?)` after — the same query, a different plan, and the
proof that an index is a shortcut the planner can take, not a magic wand.

**A transaction is all-or-nothing.** Rows you `INSERT` and never `commit` are
gone after `rollback` — or after the connection closes. The file database
proves it: reopen the file and only the committed rows are there. And the
lesson's own database lives in a temporary folder that is deleted when the
file finishes, so the course still leaves nothing behind.

**A thread is a function running in parallel, and `join()` is the only way
to wait for it.** `start()` returns immediately; `is_alive()` tells you
whether the function is still running; `join()` blocks until it is done. A
thread that is never joined is a thread you cannot trust to have finished.

**Threads share memory, and that is the danger.** `counter += 1` is not one
step: it is read, then write, and another thread can slip between the two.
Project 43 forces that exact interleaving with `Event`s — both threads read
`0`, both write `1`, and one increment is silently lost. A `Lock` makes the
read-modify-write one indivisible step, and the answer becomes `2`. The race
is not a theory: it is reproduced on every run, on purpose.

**A daemon thread dies with the process.** It is a servant, not a partner:
if `main` finishes first, the daemon is killed without warning. The lesson
proves it with a child process that starts a 5-second daemon and finishes in
under two seconds — the process did not wait, because daemons are not waited
for. A daemon can still be woken and joined like any other thread, if someone
sets its event.

**`ThreadPoolExecutor.map` returns results in submission order.** The workers
finish in whatever order the scheduler chooses; the results come back in the
order you submitted them. That is the difference between a pool and a
free-for-all.

**The GIL lets exactly one thread run Python bytecode at a time.** Counting
threads take turns — which is why a `Lock` around a counter is cheap and
correct. Sleeping threads overlap, because `sleep` releases the GIL: two
0.2-second naps in parallel finish in about half the time of two in sequence.
I/O-bound threads do overlap; CPU-bound Python does not.

**A SQLite connection belongs to the thread that made it.**
`check_same_thread=False` says "I know better" — and the lock is exactly why
you do. Project 43's closing task serves five concurrent customers through
one connection, and every row lands.

**A server is a socket with manners.** `http.server` with
`BaseHTTPRequestHandler` turns a socket into an HTTP server: the request line
is `METHOD path VERSION`, status codes are the whole answer (`200`, `404`,
`405`, `500`), and JSON travels as `application/json`. Query parameters are
just text after `?`, a `POST` carries its data in the body with
`Content-Length`, and `http.client` proves the same conversation as
`urllib.request`. The server binds to port 0 so the OS picks a free port,
`log_message` is redirected into a diary to keep stderr empty, and
`server.shutdown()` plus `server_close()` releases the port. The diary also
shows that `send_error` logs twice — a real detail of the standard library.

---

## Layout

```
python-learning-course/   142 lesson files, in order
Projects/                 51 project files, in order
```

Each project follows one shape:

```
PART A   the questions
PART B   the task, with the output it must produce
PART C   the solution, which actually produces it
```

---

## The course in one paragraph

You start by learning that `print` is a function, and you finish by shipping a
bookshop that refuses to save a corrupted state, exports a file that opens
identically on Windows and Linux, proves a lookup is one step instead of four,
holds itself to 36 tests — none of which can tell you it passed unless it also
demonstrates that it can fail — and can then be driven entirely from a command
line, where the exit code is the part that actually tells the truth. Then you
measure it line by line, get `100%`, and watch one unmeasured input break it
anyway. Finally you build the `.whl` yourself, install it with the network
switched off, and check its sha256 digests by hand — so the program that
started as `print("Hello World")` is now something other people can install.
Then you move the bookshop's data into a real database file, watch a `SELECT`
report `-1` rows changed, rescue a `NULL` sum with `COALESCE`, and read the
planner's own report as it swaps a scan for an index — so the state that
survives is no longer a text file you have to trust, but a database that
answers questions. Finally the shop serves many customers at once: threads
share memory, one increment is lost to prove the race is real, a lock makes
it indivisible, daemons die with the process, and the database from the
previous lesson takes five concurrent orders through one locked connection.
Then it learns to speak HTTP: a tiny server answers `GET /books` with JSON,
filters with query parameters, accepts `POST /books` with a body, returns the
right status codes, and shuts down cleanly — so the program that started as
`print("Hello World")` is now a web API you can talk to with nothing but the
standard library.
