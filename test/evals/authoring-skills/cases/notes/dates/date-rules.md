# Date rules

1. Write a date as `YYYY-MM-DD`, and a time as `YYYY-MM-DDThh:mm:ssZ`, always in UTC.
2. Name a field that holds a date `..._on`, and one that holds a time `..._at`.
3. Refuse a date without a day. Do not assume the first of the month.
4. Return a date in the form in which it was accepted.
