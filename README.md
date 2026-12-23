# Month-End Bank Reconciliation

A Python tool that matches a bank statement to the cash ledger, explains every difference and proposes the correcting journals.

## Result

The bank and ledger balances start $1,983.10 apart and reconcile to zero. See [results/reconciliation.md](results/reconciliation.md).

- 40 lines match, including 3 that arrived without a reference.
- 3 timing items need no entry: two outstanding payments and one deposit in transit.
- 4 items need a journal: bank charges, interest, an unrecorded customer receipt, and a payment entered as $1,890 that cleared as $1,980.

## How it matches

1. **By reference.** If the amounts differ, the pair is reported instead of being accepted.
2. **By amount and date**, only when the bank line has no reference. The date must be within 3 days and there must be exactly one candidate. If two could fit, a person decides.

Unknown bank items go to "Suspense: investigate". The journals are proposals and still need review and approval.

## Run it

Python 3 only, with no packages to install.

```
python reconcile.py
python test_reconcile.py
```

`make_data.py` recreates the sample data.

## Limits

It does not match one bank deposit to several ledger lines, and it handles one account in one currency.

## About this project

This is a portfolio sample, not client or employer work. The transactions are invented, and the problems were added on purpose. Prepared with AI assistance.

## Author

Mary Odere, CFA charterholder, ACCA member, MBA
