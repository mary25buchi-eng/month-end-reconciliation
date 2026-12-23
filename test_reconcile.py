"""Check the reconciliation against the problems placed in the data."""
from decimal import Decimal

from reconcile import reconcile

r = reconcile()
checks = {
    "all 40 ordinary items match": len(r["matched"]) == 40,
    "3 of them matched without a reference": sum(not b["reference"] for b, _ in r["matched"]) == 3,
    "swapped digits found (PY2001)": [b["reference"] for b, _ in r["differences"]] == ["PY2001"],
    "3 bank-only items found": len(r["bank_only"]) == 3,
    "3 timing items found": sorted(x["reference"] for x in r["ledger_only"]) == ["PY2002", "PY2003", "RC2004"],
    "corrections total 2,377.50": r["corrections"] == Decimal("2377.50"),
    "nothing left unexplained": r["adjusted_bank"] == r["adjusted_ledger"],
}
for name, ok in checks.items():
    print("PASS" if ok else "FAIL", "", name)
raise SystemExit(0 if all(checks.values()) else 1)
