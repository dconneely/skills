# ledger

The accounts of a small credit union, in whole pence.

- `journal.py` holds every movement of money, and `storage.py` writes it to a file and reads it
  back.
- `bank.py` is what the counter uses: deposits, withdrawals and transfers.
- `office.py` is what the office uses: corrections, and entries for a day up to 30 days ago.
- `interest.py` pays interest on savings, worked out on the balance at the end of each day.
- `limits.py` stops a customer taking more than GBP 500.00 out of an account in a day.
- `statement.py` prints an account for a period, and `export.py` writes the journal for the auditor.

A transaction is never changed or deleted. A correction posts its opposite, and a transaction can be
corrected once.
