"""Create an invented bank statement and cash ledger for November 2025.

Problems are placed on purpose so the reconciliation has something to find.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(11)
DATA = Path(__file__).parent / "data"
DATA.mkdir(exist_ok=True)
bank, ledger = [], []

for n in range(1, 41):
    receipt = n % 2 == 1
    amount = round(random.uniform(800, 9000), 2) * (1 if receipt else -1)
    reference = f"{'RC' if receipt else 'PY'}{1000 + n}"
    day = date(2025, 11, random.randint(1, 25))
    text = "Customer receipt" if receipt else "Supplier payment"
    ledger.append([day, reference, text, f"{amount:.2f}"])
    # Three bank lines arrive without a reference
    bank.append([day + timedelta(days=random.randint(0, 3)), "" if n in (7, 18, 33) else reference, text, f"{amount:.2f}"])

ledger += [
    [date(2025, 11, 12), "PY2001", "Supplier payment", "-1890.00"],   # digits swapped, bank shows 1,980
    [date(2025, 11, 27), "PY2002", "Supplier payment", "-3250.00"],   # not yet cleared
    [date(2025, 11, 28), "PY2003", "Supplier payment", "-1475.60"],   # not yet cleared
    [date(2025, 11, 30), "RC2004", "Customer receipt", "5120.00"],    # not yet credited
]
bank += [
    [date(2025, 11, 13), "PY2001", "Supplier payment", "-1980.00"],
    [date(2025, 11, 19), "RC2005", "Customer receipt", "2400.00"],    # missing from the ledger
    [date(2025, 11, 30), "", "Bank charges", "-45.00"],
    [date(2025, 11, 30), "", "Interest received", "112.50"],
]

for name, rows in (("bank_statement.csv", bank), ("cash_ledger.csv", ledger)):
    with open(DATA / name, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "reference", "description", "amount"])
        writer.writerows(sorted(rows, key=lambda r: (r[0], r[1])))
