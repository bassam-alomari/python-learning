# ============================================================
# Project 93 - the bookshop issues and redeems gift cards
# ============================================================
# What this project teaches:
#   gift-card issuance  create a card with a positive starting balance
#   partial redemption  spend part of a balance over several purchases
#   balance safety     reject overspending and invalid amounts
#   card states         active, disabled or depleted
#   transaction ledger record issue/redeem events with before/after balance
#   CSV export          produce an auditable card transaction history
#   Decimal money       keep currency arithmetic exact
#   cleanup             generated ledger is temporary
#
# Everything uses fixed local examples. No input(), network, random or clock.
#
# Run it:  python project-93-the-bookshop-gift-cards.py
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


class GiftCardError(ValueError):
    """Raised when a gift-card operation is invalid."""


def to_money(value):
    try:
        amount = Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError):
        raise GiftCardError("amount must be numeric")
    if not amount.is_finite() or amount < 0:
        raise GiftCardError("amount must be finite and nonnegative")
    return amount


class GiftCardDesk:
    """Issue gift cards and apply controlled redemptions."""

    def __init__(self):
        self.cards = {}
        self.transactions = []

    def issue(self, card_id, recipient, amount):
        if not card_id.strip() or not recipient.strip():
            raise GiftCardError("card ID and recipient are required")
        if card_id in self.cards:
            raise GiftCardError("card ID already exists")
        value = to_money(amount)
        if value <= 0:
            raise GiftCardError("issued value must be positive")
        self.cards[card_id] = {"recipient": recipient.strip(), "balance": value, "status": "active"}
        self.transactions.append({
            "transaction_id": "G{0:03d}".format(len(self.transactions) + 1),
            "card_id": card_id, "kind": "issue", "amount": value,
            "balance_after": value,
        })
        return dict(self.cards[card_id])

    def redeem(self, card_id, amount):
        card = self._get_active(card_id)
        value = to_money(amount)
        if value <= 0:
            raise GiftCardError("redemption must be positive")
        if value > card["balance"]:
            raise GiftCardError("insufficient card balance")
        before = card["balance"]
        card["balance"] = (before - value).quantize(CENT)
        if card["balance"] == 0:
            card["status"] = "depleted"
        self.transactions.append({
            "transaction_id": "G{0:03d}".format(len(self.transactions) + 1),
            "card_id": card_id, "kind": "redeem", "amount": value,
            "balance_after": card["balance"],
        })
        return dict(card)

    def disable(self, card_id):
        card = self.cards.get(card_id)
        if card is None:
            raise GiftCardError("card not found")
        if card["status"] != "active":
            raise GiftCardError("only active cards can be disabled")
        card["status"] = "disabled"
        return dict(card)

    def _get_active(self, card_id):
        card = self.cards.get(card_id)
        if card is None:
            raise GiftCardError("card not found")
        if card["status"] != "active":
            raise GiftCardError("card is not active")
        return card


def export_transactions(path, transactions):
    fields = ("transaction_id", "card_id", "kind", "amount", "balance_after")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for transaction in transactions:
            row = dict(transaction)
            row["amount"] = "{0:.2f}".format(row["amount"])
            row["balance_after"] = "{0:.2f}".format(row["balance_after"])
            writer.writerow(row)
    return fields


# ============================================================
# PART A - the questions
# ============================================================

print("=" * 60)
print("PART A - the questions")
print("=" * 60)
print()
print("Q1  what information should a gift card store")
print("Q2  can one card be used across several purchases")
print("Q3  how do we stop spending more than the balance")
print("Q4  what happens when the balance reaches zero")
print("Q5  how can a card be disabled")
print("Q6  how can each balance change be audited")
print()
print("-" * 60)
print("SELF CHECK - the correct answers")
print("-" * 60)
print("Q1  card ID, recipient, balance and state")
print("Q2  yes, redemptions reduce the remaining balance")
print("Q3  reject the redemption without changing the card")
print("Q4  mark it depleted so it cannot be used again")
print("Q5  set its state to disabled")
print("Q6  append an issue/redeem transaction with balance after")
print()

# ============================================================
# PART B - WHAT YOU BUILD
# ============================================================

print("=" * 60)
print("PART B - the tasks")
print("=" * 60)
print("TASK 1 - issue gift cards with initial values")
print("TASK 2 - redeem a card more than once")
print("TASK 3 - reject over-redemption atomically")
print("TASK 4 - mark zero-balance cards depleted")
print("TASK 5 - disable a card and block further use")
print("TASK 6 - export the transaction ledger to CSV")
print("TASK 7 - clean up the report")
print()
print("-" * 60)
print("PART C - the solution")
print("-" * 60)

WORK = tempfile.mkdtemp(prefix="project93_")
REPORT = os.path.join(WORK, "gift-card-ledger.csv")
desk = GiftCardDesk()

print("=" * 60)
print("TASK 1 - issue gift cards")
print("=" * 60)
first = desk.issue("GC001", "Amina Saleh", "25.00")
second = desk.issue("GC002", "Omar Nasser", "10.00")
print("cards issued ->", len(desk.cards))
print("GC001 initial balance -> ${0:.2f}".format(first["balance"]))
print("GC001 state ->", first["status"])
check("issued card starts active", first["status"] == "active" and first["balance"] == Decimal("25.00"))
print()

print("=" * 60)
print("TASK 2 - partial redemptions")
print("=" * 60)
after_one = desk.redeem("GC001", "7.50")
after_two = desk.redeem("GC001", "5.00")
print("balance after first purchase -> ${0:.2f}".format(Decimal("25.00") - Decimal("7.50")))
print("balance after second purchase -> ${0:.2f}".format(after_two["balance"]))
print("card remains active ->", after_two["status"])
check("partial redemptions subtract correctly", after_two["balance"] == Decimal("12.50") and after_two["status"] == "active")
print()

print("=" * 60)
print("TASK 3 - reject overspending without changing balance")
print("=" * 60)
balance_before = desk.cards["GC001"]["balance"]
try:
    desk.redeem("GC001", "20.00")
except GiftCardError as error:
    overspend_message = str(error)
else:
    overspend_message = "accepted"
print("overspend ->", overspend_message)
print("balance unchanged ->", check("failed redemption atomic", desk.cards["GC001"]["balance"] == balance_before))
print()

print("=" * 60)
print("TASK 4 - deplete a card exactly")
print("=" * 60)
last_use = desk.redeem("GC001", "12.50")
print("remaining balance -> ${0:.2f}".format(last_use["balance"]))
print("state at zero ->", last_use["status"])
try:
    desk.redeem("GC001", "1.00")
except GiftCardError as error:
    depleted_message = str(error)
else:
    depleted_message = "accepted"
print("use after depletion ->", depleted_message)
check("depleted card blocked", last_use["status"] == "depleted" and depleted_message == "card is not active")
print()

print("=" * 60)
print("TASK 5 - disable a card")
print("=" * 60)
disabled = desk.disable("GC002")
try:
    desk.redeem("GC002", "1.00")
except GiftCardError as error:
    disabled_message = str(error)
else:
    disabled_message = "accepted"
print("disabled card status ->", disabled["status"])
print("disabled redemption ->", disabled_message)
check("disabled card cannot be used", disabled["status"] == "disabled" and disabled_message == "card is not active")
print()

print("=" * 60)
print("TASK 6 - transaction ledger")
print("=" * 60)
print("transactions ->", len(desk.transactions))
print("transaction kinds ->", ", ".join(row["kind"] for row in desk.transactions))
print("all balance values nonnegative ->", check("ledger balances safe", all(row["balance_after"] >= 0 for row in desk.transactions)))
print()

print("=" * 60)
print("TASK 7 - export ledger to CSV")
print("=" * 60)
fields = export_transactions(REPORT, desk.transactions)
with open(REPORT, "r", encoding="utf-8", newline="") as handle:
    ledger_text = handle.read()
print("CSV header ->", ledger_text.splitlines()[0])
print("ledger rows ->", len(ledger_text.splitlines()) - 1)
print("redeem events exported ->", "redeem" in ledger_text)
print("balance-after field present ->", "balance_after" in fields)
check("ledger exports every transaction", len(ledger_text.splitlines()) == len(desk.transactions) + 1)
print()

print("=" * 60)
print("TASK 8 - cleanup")
print("=" * 60)
shutil.rmtree(WORK)
check("workspace removed", not os.path.exists(WORK))
print("temporary gift card ledger removed ->", not os.path.exists(WORK))
print("=" * 60)

failed = [name for name, ok in CHECKS if not ok]
if failed:
    print("FAILED CHECKS ->", ", ".join(failed))
    print("CHECKS PASSED {0} of {1}".format(len(CHECKS) - len(failed), len(CHECKS)))
    raise SystemExit(1)
print("ALL {0} CHECKS PASSED".format(len(CHECKS)))
print("=" * 60)
