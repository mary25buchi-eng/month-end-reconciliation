"""Reconcile a bank statement to the cash ledger and propose correcting journals.

Matching happens in two passes:
  1. Same reference. If the amounts differ, the pair is reported as an amount difference.
  2. No bank reference: same amount and a date within 3 days, only if there is exactly one candidate.
"""
import csv
from datetime import date
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).parent
OPENING_BALANCE = Decimal("85000.00")  # agreed by both sides at 31 October 2025
MAX_DAYS = 3
# Bank-only items: text on the statement -> account on the other side of the cash entry
OTHER_ACCOUNT = {"Bank charges": "Bank charges", "Interest received": "Interest income",
                 "Customer receipt": "Accounts receivable"}


def read(name):
    with open(HERE / "data" / name, newline="") as f:
        return [{**r, "date": date.fromisoformat(r["date"]), "amount": Decimal(r["amount"])}
                for r in csv.DictReader(f)]


def match(bank, ledger):
    """Return matched pairs, amount differences, bank-only lines and ledger-only lines."""
    open_ledger, open_bank = list(ledger), []
    matched, differences = [], []
    for line in bank:
        found = next((x for x in open_ledger if line["reference"] and x["reference"] == line["reference"]), None)
        if found is None:
            open_bank.append(line)
            continue
        open_ledger.remove(found)
        (matched if found["amount"] == line["amount"] else differences).append((line, found))
    bank_only = []
    for line in open_bank:
        candidates = [] if line["reference"] else [
            x for x in open_ledger
            if x["amount"] == line["amount"] and abs((line["date"] - x["date"]).days) <= MAX_DAYS]
        if len(candidates) == 1:
            open_ledger.remove(candidates[0])
            matched.append((line, candidates[0]))
        else:
            bank_only.append(line)
    return matched, differences, bank_only, open_ledger


def journals(differences, bank_only):
    """Propose entries as (debit, credit, amount, reason)."""
    entries = []
    for bank_line, ledger_line in differences:
        change = bank_line["amount"] - ledger_line["amount"]
        other = "Accounts payable" if bank_line["amount"] < 0 else "Accounts receivable"
        pair = ("Cash", other) if change > 0 else (other, "Cash")
        entries.append((*pair, abs(change), f"Correct {bank_line['reference']} to the bank amount"))
    for line in bank_only:
        other = OTHER_ACCOUNT.get(line["description"], "Suspense: investigate")
        pair = ("Cash", other) if line["amount"] > 0 else (other, "Cash")
        reason = f"Record {line['description'].lower()} {line['reference']}".strip()
        entries.append((*pair, abs(line["amount"]), reason))
    return entries


def reconcile():
    bank, ledger = read("bank_statement.csv"), read("cash_ledger.csv")
    matched, differences, bank_only, ledger_only = match(bank, ledger)
    bank_balance = OPENING_BALANCE + sum(x["amount"] for x in bank)
    ledger_balance = OPENING_BALANCE + sum(x["amount"] for x in ledger)
    entries = journals(differences, bank_only)
    in_transit = sum((x["amount"] for x in ledger_only if x["amount"] > 0), Decimal(0))
    outstanding = -sum((x["amount"] for x in ledger_only if x["amount"] < 0), Decimal(0))
    corrections = sum((amount if debit == "Cash" else -amount for debit, _, amount, _ in entries), Decimal(0))
    return {
        "matched": matched, "differences": differences, "bank_only": bank_only, "ledger_only": ledger_only,
        "entries": entries, "bank_balance": bank_balance, "ledger_balance": ledger_balance,
        "in_transit": in_transit, "outstanding": outstanding, "corrections": corrections,
        "adjusted_bank": bank_balance + in_transit - outstanding,
        "adjusted_ledger": ledger_balance + corrections,
    }


def report(r):
    gap = r["adjusted_bank"] - r["adjusted_ledger"]
    out = ["# Bank reconciliation at 30 November 2025", "",
           "| | $ |", "|---|---:|",
           f"| Balance per bank | {r['bank_balance']:,.2f} |",
           f"| Add deposits in transit | {r['in_transit']:,.2f} |",
           f"| Less outstanding payments | ({r['outstanding']:,.2f}) |",
           f"| **Adjusted bank balance** | **{r['adjusted_bank']:,.2f}** |",
           f"| Balance per ledger | {r['ledger_balance']:,.2f} |",
           f"| Proposed corrections | {r['corrections']:,.2f} |",
           f"| **Adjusted ledger balance** | **{r['adjusted_ledger']:,.2f}** |",
           f"| **Unexplained difference** | **{gap:,.2f}** |", "",
           f"{len(r['matched'])} lines matched.", "",
           "## Timing items (no entry needed)", "", "| Date | Reference | Amount |", "|---|---|---:|"]
    out += [f"| {x['date']} | {x['reference']} | {x['amount']:,.2f} |" for x in r["ledger_only"]]
    out += ["", "## Proposed journals (for review and approval)", "",
            "| Debit | Credit | Amount | Reason |", "|---|---|---:|---|"]
    out += [f"| {d} | {c} | {a:,.2f} | {why} |" for d, c, a, why in r["entries"]]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    text = report(reconcile())
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "reconciliation.md").write_text(text)
    print(text)
