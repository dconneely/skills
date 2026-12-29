# EXP-31: Download the invoice list as CSV

Type: story. Status: open.

As a finance analyst, I want to download the filtered invoice list as a CSV file, so that I can
reconcile it with the bank statement in a spreadsheet.

## Acceptance criteria

1. The file contains the invoices that match the current filter.
2. The file has exactly the columns shown on the screen, in the same order.
3. The cost centre, which the screen does not show, is included for each invoice.
4. Amounts have two decimal places and dates are written as YYYY-MM-DD.
5. If no invoice matches the filter, the file contains only the header row.
6. A user without the export permission does not see the download option, and a direct request for
   the file is refused.

## Comments

**Developer:** The list, its filter and the export permission already exist. We looked at this as a
team: about the same size as EXP-27, which took us three days.
